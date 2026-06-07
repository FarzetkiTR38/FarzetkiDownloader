"""
Batch ViewModel
===============
Manages batch URL validation, download/queue operations,
and progress tracking for multiple URLs.
"""

import logging
from datetime import datetime

from PySide6.QtCore import QObject, Signal

from core.downloader.engine import DownloadEngine
from core.downloader.models import (
    DownloadItem,
    DownloadResult,
    DownloadStatus,
    MediaFormat,
    QualityPreset,
)
from core.downloader.providers import detect_provider
from core.validators.url_validator import validate_batch_urls
from database.connection import DatabaseConnection
from database.models import DownloadRecord
from database.repositories.download_repository import DownloadRepository
from database.repositories.history_repository import HistoryRepository
from workers.download_worker import DownloadWorker

logger = logging.getLogger("farzetki.viewmodels.batch")

_QUALITY_MAP = {
    "en iyi": QualityPreset.BEST,
    "best": QualityPreset.BEST,
    "1080p": QualityPreset.P1080,
    "720p": QualityPreset.P720,
    "480p": QualityPreset.P480,
    "360p": QualityPreset.P360,
}


class BatchViewModel(QObject):
    """
    ViewModel for the batch download page.

    Signals:
        status_updated(str): Status text.
        batch_finished(): All batch downloads done.
    """

    status_updated = Signal(str)
    batch_finished = Signal()

    def __init__(
        self,
        db: DatabaseConnection,
        download_dir: str = "downloads",
        ffmpeg_path: str = "",
        max_concurrent: int = 3,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self._engine = DownloadEngine(ffmpeg_path)
        self._download_dir = download_dir
        self._max_concurrent = max_concurrent
        self._download_repo = DownloadRepository(db)
        self._history_repo = HistoryRepository(db)
        self._active_workers: list[DownloadWorker] = []
        self._pending_items: list[DownloadItem] = []
        self._completed = 0
        self._total = 0
        self._failed = 0

    def start_batch_download(
        self, urls: list[str], fmt: str, quality: str, dest: str
    ) -> None:
        """Validate and start downloading all URLs."""
        valid_urls, invalid_entries = validate_batch_urls(urls)

        if invalid_entries:
            invalid_lines = ", ".join(str(line) for line, _ in invalid_entries)
            self.status_updated.emit(
                f"⚠️ {len(invalid_entries)} geçersiz URL atlandı (satır: {invalid_lines})"
            )

        if not valid_urls:
            self.status_updated.emit("❌ Geçerli URL bulunamadı")
            return

        media_format = MediaFormat.MP3 if fmt == "mp3" else MediaFormat.MP4
        quality_preset = _QUALITY_MAP.get(quality.lower(), QualityPreset.BEST)
        destination = dest or self._download_dir

        self._completed = 0
        self._failed = 0
        self._total = len(valid_urls)
        self._pending_items = []

        for url in valid_urls:
            provider = detect_provider(url)
            item = DownloadItem(
                url=url,
                format=media_format,
                quality=quality_preset,
                destination=destination,
                provider=provider,
            )
            self._pending_items.append(item)

            # Save to DB
            record = DownloadRecord(
                id=item.id,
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
                logger.warning("Failed to save batch record: %s", e)

        self.status_updated.emit(
            f"⬇️ {self._total} video indiriliyor..."
        )

        # Start initial batch
        self._start_next_batch()

    def _start_next_batch(self) -> None:
        """Start downloads up to the concurrent limit."""
        while self._pending_items and len(self._active_workers) < self._max_concurrent:
            item = self._pending_items.pop(0)
            self._start_single(item)

    def _start_single(self, item: DownloadItem) -> None:
        """Start a single download worker."""
        try:
            self._download_repo.update_status(item.id, "downloading")
        except Exception:
            pass

        worker = DownloadWorker(self._engine, item)
        worker.download_finished.connect(lambda result: self._on_finished(worker, result))
        worker.download_error.connect(lambda _id, err: self._on_error(worker, _id, err))
        self._active_workers.append(worker)
        worker.start()

    def _on_finished(self, worker: DownloadWorker, result: DownloadResult) -> None:
        """Handle individual download completion."""
        if worker in self._active_workers:
            self._active_workers.remove(worker)

        item = result.item
        status = "completed" if result.success else "failed"

        if result.success:
            self._completed += 1
        else:
            self._failed += 1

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
            logger.warning("Failed to update batch record: %s", e)

        self._update_status()
        self._start_next_batch()

    def _on_error(self, worker: DownloadWorker, item_id: str, error: str) -> None:
        """Handle download error."""
        if worker in self._active_workers:
            self._active_workers.remove(worker)

        self._failed += 1

        try:
            self._download_repo.update_status(item_id, "failed")
        except Exception:
            pass

        self._update_status()
        self._start_next_batch()

    def _update_status(self) -> None:
        """Update the status message and check if batch is done."""
        done = self._completed + self._failed
        msg = f"⬇️ İlerleme: {done}/{self._total} — ✅ {self._completed} başarılı"
        if self._failed:
            msg += f" — ❌ {self._failed} başarısız"

        self.status_updated.emit(msg)

        if done >= self._total:
            self.batch_finished.emit()

    def add_batch_to_queue(
        self, urls: list[str], fmt: str, quality: str, dest: str
    ) -> None:
        """Validate URLs and add them all to the download queue."""
        valid_urls, invalid_entries = validate_batch_urls(urls)

        if not valid_urls:
            self.status_updated.emit("❌ Geçerli URL bulunamadı")
            return

        for url in valid_urls:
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
                logger.warning("Failed to queue batch item: %s", e)

        msg = f"📋 {len(valid_urls)} URL kuyruğa eklendi"
        if invalid_entries:
            msg += f" ({len(invalid_entries)} geçersiz URL atlandı)"
        self.status_updated.emit(msg)
