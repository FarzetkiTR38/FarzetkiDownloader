"""
Application Constants
=====================
Central location for all application-wide constants.
"""

# Application metadata
APP_NAME: str = "Farzetki Downloader"
APP_VERSION: str = "1.0.0"
APP_AUTHOR: str = "Farzetki"
APP_DESCRIPTION: str = "Modern video downloader for YouTube, Instagram, and TikTok"
APP_ORGANIZATION: str = "Farzetki"

# Window defaults
DEFAULT_WINDOW_WIDTH: int = 1280
DEFAULT_WINDOW_HEIGHT: int = 720
MIN_WINDOW_WIDTH: int = 1100
MIN_WINDOW_HEIGHT: int = 700

# Download defaults
DEFAULT_MAX_CONCURRENT_DOWNLOADS: int = 3
DEFAULT_DOWNLOAD_DIR: str = "downloads"

# Database
DATABASE_FILENAME: str = "farzetki_downloader.db"
SCHEMA_VERSION: int = 1

# Logging
LOG_DIR: str = "logs"
LOG_FILENAME: str = "farzetki_downloader.log"
LOG_MAX_BYTES: int = 5 * 1024 * 1024  # 5 MB
LOG_BACKUP_COUNT: int = 3

# Supported providers
SUPPORTED_PROVIDERS: list[str] = ["youtube", "instagram", "tiktok"]

# Supported formats
VIDEO_FORMATS: list[str] = ["mp4"]
AUDIO_FORMATS: list[str] = ["mp3", "wav"]

# Quality presets
QUALITY_PRESETS: list[str] = ["best", "1080p", "720p", "480p", "360p"]

# Conversion formats
CONVERSION_MAP: dict[str, list[str]] = {
    "mkv": ["mp4"],
    "webm": ["mp4"],
    "mp4": ["mp3", "wav"],
}

# Localization
DEFAULT_LANGUAGE: str = "tr"
SUPPORTED_LANGUAGES: list[str] = ["tr", "en"]

# Config
CONFIG_FILENAME: str = "config.json"
