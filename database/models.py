"""
Database Models
===============
Dataclass models mapping to SQLite tables.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class DownloadRecord:
    """
    Represents a row in the 'downloads' table.

    Maps to the active download queue stored in SQLite
    for persistence across app restarts.
    """
    id: str = ""
    url: str = ""
    title: str = ""
    provider: str = ""
    format: str = "mp4"
    quality: str = "best"
    status: str = "waiting"
    progress: float = 0.0
    file_path: str = ""
    file_size: int = 0
    duration: int = 0
    thumbnail_url: str = ""
    error_message: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    started_at: str = ""
    completed_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for database insertion."""
        return {
            "id": self.id,
            "url": self.url,
            "title": self.title,
            "provider": self.provider,
            "format": self.format,
            "quality": self.quality,
            "status": self.status,
            "progress": self.progress,
            "file_path": self.file_path,
            "file_size": self.file_size,
            "duration": self.duration,
            "thumbnail_url": self.thumbnail_url,
            "error_message": self.error_message,
            "created_at": self.created_at,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
        }

    @classmethod
    def from_row(cls, row) -> "DownloadRecord":
        """Create a DownloadRecord from a sqlite3.Row."""
        return cls(
            id=row["id"],
            url=row["url"],
            title=row["title"],
            provider=row["provider"],
            format=row["format"],
            quality=row["quality"],
            status=row["status"],
            progress=row["progress"],
            file_path=row["file_path"],
            file_size=row["file_size"],
            duration=row["duration"],
            thumbnail_url=row["thumbnail_url"],
            error_message=row["error_message"],
            created_at=row["created_at"],
            started_at=row["started_at"],
            completed_at=row["completed_at"],
        )


@dataclass
class HistoryRecord:
    """Represents a row in the 'history' table."""
    id: int = 0
    download_id: str = ""
    url: str = ""
    title: str = ""
    format: str = ""
    status: str = ""
    file_path: str = ""
    file_size: int = 0
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for display."""
        return {
            "id": self.id,
            "download_id": self.download_id,
            "url": self.url,
            "title": self.title,
            "format": self.format,
            "status": self.status,
            "file_path": self.file_path,
            "file_size": self.file_size,
            "date": self.created_at[:19].replace("T", " "),
        }

    @classmethod
    def from_row(cls, row) -> "HistoryRecord":
        """Create a HistoryRecord from a sqlite3.Row."""
        return cls(
            id=row["id"],
            download_id=row["download_id"],
            url=row["url"],
            title=row["title"],
            format=row["format"],
            status=row["status"],
            file_path=row["file_path"],
            file_size=row["file_size"],
            created_at=row["created_at"],
        )


@dataclass
class SettingRecord:
    """Represents a row in the 'settings' table."""
    key: str = ""
    value: str = ""
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
