"""
Download Worker
===============
QThread-based worker for running downloads in the background.
Emits signals for progress, completion, and errors.
"""

import logging

from PySide6.QtCore import QThread, Signal

from core.downloader.engine import DownloadEngine
from core.downloader.models import DownloadItem, DownloadResult, DownloadStatus

logger = logging.getLogger("farzetki.workers.download")


class DownloadWorker(QThread):
    """
    Background worker thread for downloading a single item.

    Signals:
        progress_updated(str, float, str, str): (id, percent, speed, eta)
        download_finished(DownloadResult): Emitted when download completes.
        download_error(str, str): (id, error_message)
    """

    progress_updated = Signal(str, float, str, str)
    download_finished = Signal(object)
    download_error = Signal(str, str)

    def __init__(
        self,
        engine: DownloadEngine,
        item: DownloadItem,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self._engine = engine
        self._item = item
        self._cancelled = False

    def run(self) -> None:
        """Execute the download in the background thread."""
        logger.info("Worker started for: %s (%s)", self._item.id, self._item.url)

        def progress_callback(percent: float, speed: str, eta: str) -> None:
            self.progress_updated.emit(self._item.id, percent, speed, eta)

        def cancelled_check() -> bool:
            return self._cancelled

        try:
            result = self._engine.download(
                item=self._item,
                progress_callback=progress_callback,
                cancelled_check=cancelled_check,
            )
            self.download_finished.emit(result)

        except Exception as e:
            error_msg = str(e)
            logger.error("Worker error for %s: %s", self._item.id, error_msg)
            self.download_error.emit(self._item.id, error_msg)

    def cancel(self) -> None:
        """Request cancellation of this download."""
        self._cancelled = True
        logger.info("Worker cancel requested: %s", self._item.id)
