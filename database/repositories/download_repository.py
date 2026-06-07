"""
Download Repository
===================
CRUD operations for the downloads table.
"""

import logging
from datetime import datetime
from typing import Any

from database.connection import DatabaseConnection
from database.models import DownloadRecord

logger = logging.getLogger("farzetki.database.downloads")


class DownloadRepository:
    """Repository for active download records."""

    def __init__(self, db: DatabaseConnection) -> None:
        self._db = db

    def add(self, record: DownloadRecord) -> None:
        """
        Insert a new download record.

        Args:
            record: The DownloadRecord to insert.
        """
        self._db.execute(
            """INSERT INTO downloads
               (id, url, title, provider, format, quality, status, progress,
                file_path, file_size, duration, thumbnail_url, error_message,
                created_at, started_at, completed_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                record.id, record.url, record.title, record.provider,
                record.format, record.quality, record.status, record.progress,
                record.file_path, record.file_size, record.duration,
                record.thumbnail_url, record.error_message,
                record.created_at, record.started_at, record.completed_at,
            ),
        )
        self._db.commit()
        logger.debug("Download record added: %s", record.id)

    def update_status(self, download_id: str, status: str) -> None:
        """Update the status of a download."""
        now = datetime.now().isoformat()
        extra = ""
        params: list[Any] = [status]

        if status == "downloading":
            extra = ", started_at = ?"
            params.append(now)
        elif status in ("completed", "failed", "cancelled"):
            extra = ", completed_at = ?"
            params.append(now)

        params.append(download_id)
        self._db.execute(
            f"UPDATE downloads SET status = ?{extra} WHERE id = ?",
            tuple(params),
        )
        self._db.commit()

    def update_progress(self, download_id: str, progress: float) -> None:
        """Update the progress percentage of a download."""
        self._db.execute(
            "UPDATE downloads SET progress = ? WHERE id = ?",
            (progress, download_id),
        )
        self._db.commit()

    def update_file_info(
        self, download_id: str, file_path: str, file_size: int, title: str = ""
    ) -> None:
        """Update the file path and size after download completion."""
        if title:
            self._db.execute(
                "UPDATE downloads SET file_path = ?, file_size = ?, title = ? WHERE id = ?",
                (file_path, file_size, title, download_id),
            )
        else:
            self._db.execute(
                "UPDATE downloads SET file_path = ?, file_size = ? WHERE id = ?",
                (file_path, file_size, download_id),
            )
        self._db.commit()

    def get(self, download_id: str) -> DownloadRecord | None:
        """Get a download record by ID."""
        cursor = self._db.execute("SELECT * FROM downloads WHERE id = ?", (download_id,))
        row = cursor.fetchone()
        return DownloadRecord.from_row(row) if row else None

    def get_all(self) -> list[DownloadRecord]:
        """Get all download records, newest first."""
        cursor = self._db.execute("SELECT * FROM downloads ORDER BY created_at DESC")
        return [DownloadRecord.from_row(row) for row in cursor.fetchall()]

    def get_by_status(self, status: str) -> list[DownloadRecord]:
        """Get download records by status."""
        cursor = self._db.execute(
            "SELECT * FROM downloads WHERE status = ? ORDER BY created_at DESC",
            (status,),
        )
        return [DownloadRecord.from_row(row) for row in cursor.fetchall()]

    def delete(self, download_id: str) -> None:
        """Delete a download record."""
        self._db.execute("DELETE FROM downloads WHERE id = ?", (download_id,))
        self._db.commit()

    def count_by_status(self) -> dict[str, int]:
        """
        Return counts grouped by status.

        Returns:
            Dict of status → count.
        """
        cursor = self._db.execute(
            "SELECT status, COUNT(*) as cnt FROM downloads GROUP BY status"
        )
        return {row["status"]: row["cnt"] for row in cursor.fetchall()}

    def clear_completed(self) -> None:
        """Delete all completed, failed, and cancelled records."""
        self._db.execute(
            "DELETE FROM downloads WHERE status IN ('completed', 'failed', 'cancelled')"
        )
        self._db.commit()
