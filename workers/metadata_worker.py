"""
Metadata Worker
===============
QThread-based worker for extracting video metadata
without blocking the UI thread.
"""

import logging

from PySide6.QtCore import QThread, Signal

from core.downloader.engine import DownloadEngine
from core.downloader.models import VideoMetadata

logger = logging.getLogger("farzetki.workers.metadata")


class MetadataWorker(QThread):
    """
    Background worker for metadata extraction.

    Signals:
        metadata_ready(str, VideoMetadata): (url, metadata)
        metadata_error(str, str): (url, error_message)
    """

    metadata_ready = Signal(str, object)
    metadata_error = Signal(str, str)

    def __init__(self, engine: DownloadEngine, url: str, parent=None) -> None:
        super().__init__(parent)
        self._engine = engine
        self._url = url

    def run(self) -> None:
        """Extract metadata in background thread."""
        logger.info("Metadata worker started for: %s", self._url)
        try:
            metadata = self._engine.extract_metadata(self._url)
            self.metadata_ready.emit(self._url, metadata)
        except Exception as e:
            error_msg = str(e)
            logger.error("Metadata extraction failed for %s: %s", self._url, error_msg)
            self.metadata_error.emit(self._url, error_msg)
