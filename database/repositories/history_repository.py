"""
History Repository
==================
CRUD operations for the download history table.
"""

import logging
from datetime import datetime
from typing import Any

from database.connection import DatabaseConnection

logger = logging.getLogger("farzetki.database.history")


class HistoryRepository:
    """Repository for download history records."""

    def __init__(self, db: DatabaseConnection) -> None:
        self._db = db

    def add(
        self,
        url: str,
        title: str,
        format: str,
        status: str,
        file_path: str = "",
        file_size: int = 0,
        download_id: str = "",
    ) -> int:
        """
        Add a history record.

        Returns:
            The new record's ID.
        """
        cursor = self._db.execute(
            """INSERT INTO history
               (download_id, url, title, format, status, file_path, file_size, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (download_id, url, title, format, status, file_path, file_size, datetime.now().isoformat()),
        )
        self._db.commit()
        record_id = cursor.lastrowid or 0
        logger.debug("History record added: id=%d, title=%s", record_id, title)
        return record_id

    def get_all(self, limit: int = 500) -> list[dict[str, Any]]:
        """
        Get all history records, newest first.

        Args:
            limit: Maximum number of records.

        Returns:
            List of history record dicts.
        """
        cursor = self._db.execute(
            "SELECT * FROM history ORDER BY created_at DESC LIMIT ?",
            (limit,),
        )
        return [self._row_to_dict(row) for row in cursor.fetchall()]

    def search(self, query: str, status_filter: str = "") -> list[dict[str, Any]]:
        """
        Search history by title or URL.

        Args:
            query: Search text.
            status_filter: Optional status filter.

        Returns:
            Matching records.
        """
        sql = "SELECT * FROM history WHERE (title LIKE ? OR url LIKE ?)"
        params: list[Any] = [f"%{query}%", f"%{query}%"]

        if status_filter and status_filter.lower() != "tümü":
            status_map = {
                "tamamlanan": "completed",
                "başarısız": "failed",
                "iptal edilen": "cancelled",
            }
            mapped = status_map.get(status_filter.lower(), status_filter.lower())
            sql += " AND status = ?"
            params.append(mapped)

        sql += " ORDER BY created_at DESC LIMIT 500"

        cursor = self._db.execute(sql, tuple(params))
        return [self._row_to_dict(row) for row in cursor.fetchall()]

    def clear(self) -> None:
        """Delete all history records."""
        self._db.execute("DELETE FROM history")
        self._db.commit()
        logger.info("History cleared")

    def count(self) -> int:
        """Return total number of history records."""
        cursor = self._db.execute("SELECT COUNT(*) FROM history")
        row = cursor.fetchone()
        return row[0] if row else 0

    @staticmethod
    def _row_to_dict(row) -> dict[str, Any]:
        """Convert a sqlite3.Row to a dict with UI-friendly keys."""
        return {
            "id": row["id"],
            "download_id": row["download_id"],
            "url": row["url"],
            "title": row["title"],
            "format": row["format"],
            "status": row["status"],
            "file_path": row["file_path"],
            "file_size": row["file_size"],
            "date": row["created_at"][:19].replace("T", " "),
        }
