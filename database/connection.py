"""
Database Connection Manager
============================
SQLite connection singleton with WAL mode, thread safety,
and migration support.
"""

import logging
import sqlite3
import threading
from pathlib import Path

from app.constants import DATABASE_FILENAME

logger = logging.getLogger("farzetki.database")


class DatabaseConnection:
    """
    Thread-safe SQLite connection manager.

    Uses WAL mode for concurrent read/write performance.
    Provides a singleton pattern for global access.
    """

    _instance: "DatabaseConnection | None" = None
    _lock = threading.Lock()

    def __init__(self, db_path: Path | None = None) -> None:
        self._db_path = db_path or Path(DATABASE_FILENAME)
        self._local = threading.local()

    @classmethod
    def get_instance(cls, db_path: Path | None = None) -> "DatabaseConnection":
        """Get or create the singleton instance."""
        with cls._lock:
            if cls._instance is None:
                cls._instance = cls(db_path)
            return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Reset the singleton (for testing)."""
        with cls._lock:
            cls._instance = None

    def get_connection(self) -> sqlite3.Connection:
        """
        Get a thread-local SQLite connection.

        Returns:
            sqlite3.Connection configured with WAL mode.
        """
        if not hasattr(self._local, "connection") or self._local.connection is None:
            self._local.connection = sqlite3.connect(
                str(self._db_path),
                check_same_thread=False,
            )
            self._local.connection.row_factory = sqlite3.Row
            self._local.connection.execute("PRAGMA journal_mode=WAL")
            self._local.connection.execute("PRAGMA foreign_keys=ON")
            logger.debug("New DB connection for thread %s", threading.current_thread().name)

        return self._local.connection

    def execute(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        """Execute a query and return the cursor."""
        conn = self.get_connection()
        return conn.execute(query, params)

    def executemany(self, query: str, params_list: list[tuple]) -> sqlite3.Cursor:
        """Execute a query for multiple parameter sets."""
        conn = self.get_connection()
        return conn.executemany(query, params_list)

    def commit(self) -> None:
        """Commit the current transaction."""
        conn = self.get_connection()
        conn.commit()

    def close(self) -> None:
        """Close the thread-local connection."""
        if hasattr(self._local, "connection") and self._local.connection:
            self._local.connection.close()
            self._local.connection = None
            logger.debug("DB connection closed for thread %s", threading.current_thread().name)
