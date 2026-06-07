"""
Playlist ViewModel
==================
Manages playlist metadata retrieval and download
with range selection support.
"""

import logging
from datetime import datetime

from PySide6.QtCore import QObject, Signal, QThread

from core.downloader.engine import DownloadEngine
from core.downloader.models import (
    DownloadItem,
    DownloadResult,
    MediaFormat,
    QualityPreset,
)
from core.downloader.providers import detect_provider
from core.validators.url_validator import is_valid_url, sanitize_url
from database.connection import DatabaseConnection
from database.models import DownloadRecord
from database.repositories.download_repository import DownloadRepository
from database.repositories.history_repository import HistoryRepository
from workers.download_worker import DownloadWorker

logger = logging.getLogger("farzetki.viewmodels.playlist")

_QUALITY_MAP = {
    "en iyi": QualityPreset.BEST,
    "best": QualityPreset.BEST,
    "1080p": QualityPreset.P1080,
    "720p": QualityPreset.P720,
    "480p": QualityPreset.P480,
    "360p": QualityPreset.P360,
}


class _PlaylistFetchWorker(QThread):
    """Background worker for fetching playlist metadata."""

    info_ready = Signal(dict)
    error = Signal(str)

    def __init__(self, engine: DownloadEngine, url: str, parent=None) -> None:
        super().__init__(parent)
        self._engine = engine
        self._url = url

    def run(self) -> None:
        try:
            info = self._engine.get_playlist_info(self._url)
            self.info_ready.emit(info)
        except Exception as e:
            self.error.emit(str(e))


class PlaylistViewModel(QObject):
    """
    ViewModel for the playlist download page.

    Signals:
        playlist_info_ready(str, int): (title, video_count)
        playlist_error(str): error message
        playlist_finished(): all downloads done
    """

    playlist_info_ready = Signal(str, int)
    playlist_error = Signal(str)
    playlist_finished = Signal()

    def __init__(
        self,
        db: DatabaseConnection,
        download_dir: str = "downloads",
        ffmpeg_path: str = "",
        parent=None,
    ) -> None:
        super().__init__(parent)
        self._engine = DownloadEngine(ffmpeg_path)
        self._download_dir = download_dir
        self._download_repo = DownloadRepository(db)
        self._history_repo = HistoryRepository(db)
        self._fetch_worker: _PlaylistFetchWorker | None = None
        self._playlist_entries: list[dict] = []
        self._active_workers: list[DownloadWorker] = []
        self._completed = 0
        self._total = 0

    def fetch_playlist_info(self, url: str) -> None:
        """Fetch playlist metadata in background."""
        url = sanitize_url(url)
        if not is_valid_url(url):
            self.playlist_error.emit("Geçersiz URL")
            return

        self._fetch_worker = _PlaylistFetchWorker(self._engine, url)
        self._fetch_worker.info_ready.connect(self._on_info_ready)
        self._fetch_worker.error.connect(lambda err: self.playlist_error.emit(err))
        self._fetch_worker.start()

    def _on_info_ready(self, info: dict) -> None:
        """Handle playlist info result."""
        self._playlist_entries = info.get("entries", [])
        title = info.get("title", "Bilinmeyen Playlist")
        count = info.get("video_count", len(self._playlist_entries))
        self.playlist_info_ready.emit(title, count)

    def start_playlist_download(
        self, url: str, fmt: str, quality: str, dest: str, video_range: str
    ) -> None:
        """Download playlist videos (optionally filtered by range)."""
        entries = self._playlist_entries
        if not entries:
            self.playlist_error.emit("Önce playlist bilgilerini getirin")
            return

        # Apply range filter
        if video_range:
            entries = self._apply_range(entries, video_range)

        media_format = MediaFormat.MP3 if fmt == "mp3" else MediaFormat.MP4
        quality_preset = _QUALITY_MAP.get(quality.lower(), QualityPreset.BEST)
        destination = dest or self._download_dir

        self._completed = 0
        self._total = len(entries)

        for entry in entries:
            entry_url = entry.get("url", "")
            if not entry_url:
                continue

            provider = detect_provider(entry_url)
            item = DownloadItem(
                url=entry_url,
                format=media_format,
                quality=quality_preset,
                destination=destination,
                provider=provider,
                title=entry.get("title", ""),
            )

            record = DownloadRecord(
                id=item.id,
                url=entry_url,
                title=entry.get("title", ""),
                provider=provider.value,
                format=fmt,
                quality=quality,
                status="downloading",
                created_at=datetime.now().isoformat(),
                started_at=datetime.now().isoformat(),
            )
            try:
                self._download_repo.add(record)
            except Exception as e:
                logger.warning("Failed to save playlist record: %s", e)

            worker = DownloadWorker(self._engine, item)
            worker.download_finished.connect(
                lambda result, w=worker: self._on_dl_finished(w, result)
            )
            worker.download_error.connect(
                lambda _id, err, w=worker: self._on_dl_error(w, _id, err)
            )
            self._active_workers.append(worker)
            worker.start()

    def _on_dl_finished(self, worker: DownloadWorker, result: DownloadResult) -> None:
        """Handle individual download completion."""
        if worker in self._active_workers:
            self._active_workers.remove(worker)

        self._completed += 1
        item = result.item
        status = "completed" if result.success else "failed"

        try:
            self._download_repo.update_status(item.id, status)
            if result.success:
                self._download_repo.update_file_info(
                    item.id, result.file_path, result.file_size, item.title
                )
            self._history_repo.add(
                url=item.url,
                title=item.title,
                format=item.format.value,
                status=status,
                file_path=result.file_path,
                file_size=result.file_size,
                download_id=item.id,
            )
        except Exception:
            pass

        if self._completed >= self._total:
            self.playlist_finished.emit()

    def _on_dl_error(self, worker: DownloadWorker, item_id: str, error: str) -> None:
        """Handle download error."""
        if worker in self._active_workers:
            self._active_workers.remove(worker)

        self._completed += 1
        try:
            self._download_repo.update_status(item_id, "failed")
        except Exception:
            pass

        if self._completed >= self._total:
            self.playlist_finished.emit()

    @staticmethod
    def _apply_range(entries: list[dict], range_str: str) -> list[dict]:
        """
        Filter entries by range string (e.g., "1-50", "20-end").

        Args:
            entries: Full list of playlist entries.
            range_str: Range string.

        Returns:
            Filtered entries.
        """
        try:
            parts = range_str.strip().split("-")
            start = int(parts[0]) - 1  # Convert to 0-based
            if len(parts) > 1 and parts[1].strip().lower() == "end":
                end = len(entries)
            elif len(parts) > 1:
                end = int(parts[1])
            else:
                end = len(entries)
            return entries[max(0, start):end]
        except (ValueError, IndexError):
            return entries
