"""
Download Models
===============
Data classes and enumerations for the download system.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any
import uuid


class DownloadStatus(Enum):
    """Possible states of a download item."""
    WAITING = "waiting"
    DOWNLOADING = "downloading"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class MediaFormat(Enum):
    """Supported media output formats."""
    MP4 = "mp4"
    MP3 = "mp3"
    WAV = "wav"


class QualityPreset(Enum):
    """Video quality presets."""
    BEST = "best"
    P1080 = "1080p"
    P720 = "720p"
    P480 = "480p"
    P360 = "360p"


class Provider(Enum):
    """Supported download providers."""
    YOUTUBE = "youtube"
    INSTAGRAM = "instagram"
    TIKTOK = "tiktok"
    UNKNOWN = "unknown"


@dataclass
class DownloadItem:
    """
    Represents a single download task.

    Created when the user initiates a download or adds to queue.
    """
    url: str
    format: MediaFormat = MediaFormat.MP4
    quality: QualityPreset = QualityPreset.BEST
    destination: str = ""
    provider: Provider = Provider.UNKNOWN
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    status: DownloadStatus = DownloadStatus.WAITING
    title: str = ""
    duration: int = 0
    file_size: int = 0
    thumbnail_url: str = ""
    file_path: str = ""
    error_message: str = ""
    progress: float = 0.0
    speed: str = ""
    eta: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    started_at: str = ""
    completed_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for database storage."""
        return {
            "id": self.id,
            "url": self.url,
            "title": self.title,
            "provider": self.provider.value,
            "format": self.format.value,
            "quality": self.quality.value,
            "status": self.status.value,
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


@dataclass
class DownloadResult:
    """Result of a completed download attempt."""
    success: bool
    item: DownloadItem
    error: str = ""
    file_path: str = ""
    file_size: int = 0


@dataclass
class VideoMetadata:
    """Extracted metadata for a video URL."""
    title: str = ""
    duration: int = 0
    thumbnail_url: str = ""
    estimated_size: int = 0
    provider: Provider = Provider.UNKNOWN
    uploader: str = ""
    description: str = ""
    formats: list[dict] = field(default_factory=list)

    @property
    def duration_str(self) -> str:
        """Format duration as HH:MM:SS or MM:SS."""
        if self.duration <= 0:
            return "00:00"
        hours, remainder = divmod(self.duration, 3600)
        minutes, seconds = divmod(remainder, 60)
        if hours:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        return f"{minutes:02d}:{seconds:02d}"

    @property
    def size_str(self) -> str:
        """Format estimated size in human-readable form."""
        if self.estimated_size <= 0:
            return "Bilinmiyor"
        size = self.estimated_size
        for unit in ("B", "KB", "MB", "GB"):
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"
