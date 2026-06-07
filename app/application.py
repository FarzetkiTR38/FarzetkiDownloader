"""
Application Bootstrap
=====================
Handles QApplication creation, logging setup, database initialization,
and global configuration loading.
"""

import logging
import os
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from app.constants import (
    APP_NAME,
    APP_VERSION,
    LOG_BACKUP_COUNT,
    LOG_DIR,
    LOG_FILENAME,
    LOG_MAX_BYTES,
)


def get_app_data_dir() -> Path:
    """Return the application data directory, creating it if needed."""
    app_data = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    app_dir = app_data / "FarzetkiDownloader"
    app_dir.mkdir(parents=True, exist_ok=True)
    return app_dir


def setup_logging() -> logging.Logger:
    """
    Configure application-wide logging with rotating file handler
    and console handler.

    Returns:
        The root application logger.
    """
    app_data = get_app_data_dir()
    log_dir = app_data / LOG_DIR
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / LOG_FILENAME

    logger = logging.getLogger("farzetki")
    logger.setLevel(logging.DEBUG)

    # File handler — rotated, detailed
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=LOG_MAX_BYTES,
        backupCount=LOG_BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(file_fmt)

    # Console handler — warnings and above
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.WARNING)
    console_fmt = logging.Formatter("%(levelname)s: %(message)s")
    console_handler.setFormatter(console_fmt)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    logger.info("=" * 60)
    logger.info(f"{APP_NAME} v{APP_VERSION} starting")
    logger.info(f"Log file: {log_file}")
    logger.info("=" * 60)

    return logger


def create_application(argv: list[str] | None = None) -> QApplication:
    """
    Create and configure the QApplication instance.

    Args:
        argv: Command-line arguments. Defaults to sys.argv.

    Returns:
        Configured QApplication instance.
    """
    if argv is None:
        argv = sys.argv

    # High DPI support
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName("Farzetki")

    # Set default font
    font = QFont("Segoe UI", 10)
    font.setHintingPreference(QFont.HintingPreference.PreferFullHinting)
    app.setFont(font)

    return app
