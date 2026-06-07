"""
History ViewModel
=================
Manages download history queries, search,
filtering, and clearing operations.
"""

import logging

from PySide6.QtCore import QObject, Signal

from database.connection import DatabaseConnection
from database.repositories.history_repository import HistoryRepository

logger = logging.getLogger("farzetki.viewmodels.history")


class HistoryViewModel(QObject):
    """
    ViewModel for the history page.

    Signals:
        history_loaded(list): List of history record dicts.
    """

    history_loaded = Signal(list)

    def __init__(self, db: DatabaseConnection, parent=None) -> None:
        super().__init__(parent)
        self._history_repo = HistoryRepository(db)
        self._current_query = ""
        self._current_filter = ""

    def load_history(self) -> None:
        """Load all history records."""
        try:
            records = self._history_repo.get_all()
            self.history_loaded.emit(records)
        except Exception as e:
            logger.error("Failed to load history: %s", e)
            self.history_loaded.emit([])

    def search(self, query: str) -> None:
        """Search history by title or URL."""
        self._current_query = query
        self._apply_filters()

    def filter_by_status(self, status: str) -> None:
        """Filter history by status."""
        self._current_filter = status
        self._apply_filters()

    def _apply_filters(self) -> None:
        """Apply both search and filter."""
        try:
            if self._current_query:
                records = self._history_repo.search(
                    self._current_query, self._current_filter
                )
            elif self._current_filter and self._current_filter.lower() != "tümü":
                records = self._history_repo.search("", self._current_filter)
            else:
                records = self._history_repo.get_all()
            self.history_loaded.emit(records)
        except Exception as e:
            logger.error("Failed to apply history filters: %s", e)
            self.history_loaded.emit([])

    def clear_history(self) -> None:
        """Clear all history records."""
        try:
            self._history_repo.clear()
            logger.info("History cleared by user")
        except Exception as e:
            logger.error("Failed to clear history: %s", e)
