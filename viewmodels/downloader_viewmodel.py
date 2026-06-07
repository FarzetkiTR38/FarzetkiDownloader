"""
Downloader ViewModel
====================
Manages single URL download flow:
validate → fetch metadata → download.
"""

import logging
from datetime import datetime

from PySide6.QtCore import QObject, Signal

from core.downloader.engine import DownloadEngine
from core.downloader.models import DownloadItem, DownloadResult, DownloadStatus, MediaFormat, QualityPreset
from core.downloader.providers import detect_provider
from core.validators.url_validator import is_valid_url, sanitize_url
from database.connection import DatabaseConnection
from database.models import DownloadRecord
from database.repositories.download_repository import DownloadRepository
from database.repositories.history_repository import HistoryRepository
from workers.download_worker import DownloadWorker
from workers.metadata_worker import MetadataWorker

logger = logging.getLogger("farzetki.viewmodels.downloader")

# Quality display → enum mapping
_QUALITY_MAP = {
    "en iyi": QualityPreset.BEST,
    "best": QualityPreset.BEST,
    "1080p": QualityPreset.P1080,
    "720p": QualityPreset.P720,
    "480p": QualityPreset.P480,
    "360p": QualityPreset.P360,
}


class DownloaderViewModel(QObject):
    """
    ViewModel for the single download page.

    Signals:
        metadata_ready(str, str, str, str): (title, duration, size, provider)
        metadata_error(str): error message
        progress_updated(float, str): (percent, label)
        download_finished(): download completed signal
    """

    metadata_ready = Signal(str, str, str, str)
    metadata_error = Signal(str)
    progress_updated = Signal(float, str)
    download_finished = Signal()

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
        self._worker: DownloadWorker | None = None
        self._metadata_worker: MetadataWorker | None = None

    def fetch_metadata(self, url: str) -> None:
        """Fetch video metadata in background thread."""
        url = sanitize_url(url)
        if not is_valid_url(url):
            self.metadata_error.emit("Geçersiz URL")
            return

        self._metadata_worker = MetadataWorker(self._engine, url)
        self._metadata_worker.metadata_ready.connect(self._on_metadata_ready)
        self._metadata_worker.metadata_error.connect(self._on_metadata_error)
        self._metadata_worker.start()

    def _on_metadata_ready(self, url: str, metadata) -> None:
        """Handle metadata extraction success."""
        self.metadata_ready.emit(
            metadata.title,
            metadata.duration_str,
            metadata.size_str,
            metadata.provider.value,
        )

    def _on_metadata_error(self, url: str, error: str) -> None:
        """Handle metadata extraction failure."""
        self.metadata_error.emit(error)

    def start_download(self, url: str, fmt: str, quality: str, dest: str) -> None:
        """Start downloading a single URL."""
        url = sanitize_url(url)
        if not is_valid_url(url):
            self.metadata_error.emit("Geçersiz URL")
            return

        media_format = MediaFormat.MP3 if fmt == "mp3" else MediaFormat.MP4
        quality_preset = _QUALITY_MAP.get(quality.lower(), QualityPreset.BEST)
        destination = dest or self._download_dir
        provider = detect_provider(url)

        item = DownloadItem(
            url=url,
            format=media_format,
            quality=quality_preset,
            destination=destination,
            provider=provider,
        )

        # Save to database
        record = DownloadRecord(
            id=item.id,
            url=url,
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
            logger.warning("Failed to save download record: %s", e)

        # Start worker
        self._worker = DownloadWorker(self._engine, item)
        self._worker.progress_updated.connect(self._on_progress)
        self._worker.download_finished.connect(self._on_finished)
        self._worker.download_error.connect(self._on_error)
        self._worker.start()

    def _on_progress(self, item_id: str, percent: float, speed: str, eta: str) -> None:
        """Handle progress updates from worker."""
        label = ""
        if speed:
            label = f"{percent:.0f}% — {speed}"
            if eta:
                label += f" — ETA: {eta}"
        else:
            label = f"{percent:.0f}%"
        self.progress_updated.emit(percent, label)

    def _on_finished(self, result: DownloadResult) -> None:
        """Handle download completion."""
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
        except Exception as e:
            logger.warning("Failed to update download record: %s", e)

        self.download_finished.emit()

    def _on_error(self, item_id: str, error: str) -> None:
        """Handle download error."""
        try:
            self._download_repo.update_status(item_id, "failed")
        except Exception as e:
            logger.warning("Failed to update error status: %s", e)
        self.metadata_error.emit(f"İndirme hatası: {error}")
        self.download_finished.emit()

    def add_to_queue(self, url: str, fmt: str, quality: str, dest: str) -> None:
        """Add a download to the queue (saves as waiting in DB)."""
        url = sanitize_url(url)
        if not is_valid_url(url):
            return

        provider = detect_provider(url)
        record = DownloadRecord(
            id=DownloadItem(url=url).id,
            url=url,
            provider=provider.value,
            format=fmt,
            quality=quality,
            status="waiting",
            created_at=datetime.now().isoformat(),
        )
        try:
            self._download_repo.add(record)
        except Exception as e:
            logger.warning("Failed to queue download: %s", e)
