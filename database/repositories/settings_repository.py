"""
Settings Repository
===================
CRUD operations for the settings table (key-value store).
"""

import logging
from datetime import datetime
from typing import Any

from database.connection import DatabaseConnection

logger = logging.getLogger("farzetki.database.settings")


class SettingsRepository:
    """Repository for application settings stored in SQLite."""

    def __init__(self, db: DatabaseConnection) -> None:
        self._db = db

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a setting value by key.

        Args:
            key: Setting key.
            default: Default value if not found.

        Returns:
            The setting value, or default.
        """
        cursor = self._db.execute(
            "SELECT value FROM settings WHERE key = ?", (key,)
        )
        row = cursor.fetchone()
        return row["value"] if row else default

    def set(self, key: str, value: Any) -> None:
        """
        Set a setting value (insert or update).

        Args:
            key: Setting key.
            value: Setting value (will be converted to string).
        """
        self._db.execute(
            """INSERT INTO settings (key, value, updated_at)
               VALUES (?, ?, ?)
               ON CONFLICT(key)
               DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at""",
            (key, str(value), datetime.now().isoformat()),
        )
        self._db.commit()

    def get_all(self) -> dict[str, str]:
        """
        Get all settings as a dictionary.

        Returns:
            Dict of key → value.
        """
        cursor = self._db.execute("SELECT key, value FROM settings")
        return {row["key"]: row["value"] for row in cursor.fetchall()}

    def delete(self, key: str) -> None:
        """Delete a setting."""
        self._db.execute("DELETE FROM settings WHERE key = ?", (key,))
        self._db.commit()
