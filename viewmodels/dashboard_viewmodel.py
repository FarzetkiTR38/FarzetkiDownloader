"""
Dashboard ViewModel
===================
Aggregates download statistics from the queue manager
and database for the dashboard page.
"""

import logging

from PySide6.QtCore import QObject, Signal

from database.connection import DatabaseConnection
from database.repositories.download_repository import DownloadRepository
from database.repositories.history_repository import HistoryRepository

logger = logging.getLogger("farzetki.viewmodels.dashboard")


class DashboardViewModel(QObject):
    """
    ViewModel for the dashboard page.

    Signals:
        stats_updated(int, int, int, int): (active, queued, completed, failed)
    """

    stats_updated = Signal(int, int, int, int)

    def __init__(self, db: DatabaseConnection, parent=None) -> None:
        super().__init__(parent)
        self._download_repo = DownloadRepository(db)
        self._history_repo = HistoryRepository(db)

    def refresh(self) -> None:
        """Refresh statistics from the database and emit update signal."""
        try:
            counts = self._download_repo.count_by_status()
            active = counts.get("downloading", 0)
            queued = counts.get("waiting", 0)
            completed = counts.get("completed", 0)
            failed = counts.get("failed", 0)
            self.stats_updated.emit(active, queued, completed, failed)
        except Exception as e:
            logger.error("Failed to refresh dashboard stats: %s", e)
            self.stats_updated.emit(0, 0, 0, 0)
