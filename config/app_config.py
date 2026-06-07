"""
Application Configuration Manager
==================================
Handles loading, saving, and accessing application configuration
from a JSON file with defaults fallback.
"""

import json
import logging
from copy import deepcopy
from pathlib import Path
from typing import Any

logger = logging.getLogger("farzetki.config")

# Resolve paths relative to the project root
_CONFIG_DIR = Path(__file__).parent
_DEFAULT_CONFIG_PATH = _CONFIG_DIR / "default_config.json"


class AppConfig:
    """
    Thread-aware configuration manager.

    Loads configuration from a user-specific JSON file,
    falling back to bundled defaults for missing keys.
    """

    def __init__(self, config_path: Path | None = None) -> None:
        """
        Initialize the config manager.

        Args:
            config_path: Path to the user config file. If None,
                         uses the app data directory.
        """
        self._config_path = config_path
        self._defaults: dict[str, Any] = {}
        self._config: dict[str, Any] = {}
        self._load_defaults()
        self._load_user_config()

    def _load_defaults(self) -> None:
        """Load default configuration from bundled JSON."""
        try:
            with open(_DEFAULT_CONFIG_PATH, "r", encoding="utf-8") as f:
                self._defaults = json.load(f)
            logger.debug("Default config loaded from %s", _DEFAULT_CONFIG_PATH)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            logger.error("Failed to load default config: %s", e)
            self._defaults = {}

    def _load_user_config(self) -> None:
        """Load user-specific configuration, merging with defaults."""
        self._config = deepcopy(self._defaults)

        if self._config_path is None:
            return

        if not self._config_path.exists():
            logger.info("No user config found at %s, using defaults", self._config_path)
            return

        try:
            with open(self._config_path, "r", encoding="utf-8") as f:
                user_config = json.load(f)
            self._deep_merge(self._config, user_config)
            logger.info("User config loaded from %s", self._config_path)
        except (json.JSONDecodeError, OSError) as e:
            logger.warning("Failed to load user config: %s. Using defaults.", e)

    def _deep_merge(self, base: dict, override: dict) -> None:
        """Recursively merge override dict into base dict."""
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a config value by dot-separated key.

        Args:
            key: Dot-separated key path (e.g., "window.width").
            default: Default value if key not found.

        Returns:
            The config value, or default.
        """
        keys = key.split(".")
        value: Any = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
            if value is None:
                return default
        return value

    def set(self, key: str, value: Any) -> None:
        """
        Set a config value by dot-separated key.

        Args:
            key: Dot-separated key path (e.g., "window.width").
            value: Value to set.
        """
        keys = key.split(".")
        target = self._config
        for k in keys[:-1]:
            if k not in target or not isinstance(target[k], dict):
                target[k] = {}
            target = target[k]
        target[keys[-1]] = value
        logger.debug("Config set: %s = %s", key, value)

    def save(self) -> None:
        """Save current configuration to the user config file."""
        if self._config_path is None:
            logger.warning("No config path set, cannot save.")
            return

        try:
            self._config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self._config_path, "w", encoding="utf-8") as f:
                json.dump(self._config, f, indent=4, ensure_ascii=False)
            logger.info("Config saved to %s", self._config_path)
        except OSError as e:
            logger.error("Failed to save config: %s", e)

    def reset(self) -> None:
        """Reset configuration to defaults."""
        self._config = deepcopy(self._defaults)
        logger.info("Config reset to defaults.")

    @property
    def all(self) -> dict[str, Any]:
        """Return a copy of the full configuration dictionary."""
        return deepcopy(self._config)
