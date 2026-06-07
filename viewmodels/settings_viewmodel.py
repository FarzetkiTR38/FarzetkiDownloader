"""
Settings ViewModel
==================
Manages settings load/save operations and
coordinates configuration changes across the application.
"""

import logging

from PySide6.QtCore import QObject, Signal

from config.app_config import AppConfig
from database.connection import DatabaseConnection
from database.repositories.settings_repository import SettingsRepository

logger = logging.getLogger("farzetki.viewmodels.settings")


class SettingsViewModel(QObject):
    """
    ViewModel for the settings page.

    Signals:
        settings_loaded(dict): Settings dict for the UI.
        settings_saved(): Emitted after successful save.
    """

    settings_loaded = Signal(dict)
    settings_saved = Signal()

    def __init__(
        self,
        config: AppConfig,
        db: DatabaseConnection,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self._config = config
        self._settings_repo = SettingsRepository(db)

    def load_settings(self) -> None:
        """Load settings from config and emit to UI."""
        settings = {
            "language": self._config.get("general.language", "tr"),
            "theme": self._config.get("general.theme", "dark_blue"),
            "download_dir": self._config.get("download.default_dir", "downloads"),
            "max_concurrent_downloads": self._config.get("download.max_concurrent", 3),
            "ffmpeg_path": self._config.get("advanced.ffmpeg_path", ""),
            "auto_check_updates": self._config.get("advanced.auto_check_updates", False),
        }
        self.settings_loaded.emit(settings)

    def save_settings(self, settings: dict) -> None:
        """
        Save settings to both config file and database.

        Args:
            settings: Dict of setting key→value pairs from the UI.
        """
        try:
            # Update config
            self._config.set("general.language", settings.get("language", "tr"))
            self._config.set("general.theme", settings.get("theme", "dark_blue"))
            self._config.set(
                "download.default_dir", settings.get("download_dir", "downloads")
            )
            self._config.set(
                "download.max_concurrent",
                settings.get("max_concurrent_downloads", 3),
            )
            self._config.set(
                "advanced.ffmpeg_path", settings.get("ffmpeg_path", "")
            )
            self._config.set(
                "advanced.auto_check_updates",
                settings.get("auto_check_updates", False),
            )
            self._config.save()

            # Also persist key settings to DB for quick access
            for key, value in settings.items():
                self._settings_repo.set(key, value)

            logger.info("Settings saved successfully")
            self.settings_saved.emit()

        except Exception as e:
            logger.error("Failed to save settings: %s", e)
