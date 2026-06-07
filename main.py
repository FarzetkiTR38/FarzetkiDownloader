"""
Farzetki Downloader — Entry Point
==================================
Desktop video downloader for YouTube, Instagram, and TikTok.
"""

from config.app_config import logger
import sys
import traceback

from app.application import create_application, setup_logging, get_app_data_dir
from app.constants import APP_NAME, DATABASE_FILENAME
from config.app_config import AppConfig
from database.connection import DatabaseConnection
from database.migrations import run_migrations
from ui.themes.dark_blue import get_stylesheet as get_dark_blue_stylesheet
from ui.windows.main_window import MainWindow
from viewmodels.dashboard_viewmodel import DashboardViewModel
from viewmodels.downloader_viewmodel import DownloaderViewModel
from viewmodels.batch_viewmodel import BatchViewModel
from viewmodels.playlist_viewmodel import PlaylistViewModel
from viewmodels.converter_viewmodel import ConverterViewModel
from viewmodels.history_viewmodel import HistoryViewModel
from viewmodels.settings_viewmodel import SettingsViewModel


def _global_exception_handler(exc_type, exc_value, exc_tb):
    """Handle uncaught exceptions with logging."""
    logger.critical(
        "Uncaught exception:\n%s",
        "".join(traceback.format_exception(exc_type, exc_value, exc_tb)),
    )
    sys.__excepthook__(exc_type, exc_value, exc_tb)


def main() -> None:
    """Application entry point."""
    global logger

    # 1. Logging
    logger = setup_logging()
    sys.excepthook = _global_exception_handler

    # 2. QApplication
    app = create_application()

    # 3. Config
    app_data = get_app_data_dir()
    config = AppConfig(app_data / "config.json")

    # 4. Database
    db_path = app_data / DATABASE_FILENAME
    db = DatabaseConnection.get_instance(db_path)
    run_migrations(db)

    # 5. Theme
    app.setStyleSheet(get_dark_blue_stylesheet())

    # 6. Main Window
    window = MainWindow()

    # 7. ViewModels — wire to pages
    download_dir = config.get("download.default_dir", "downloads")
    ffmpeg_path = config.get("advanced.ffmpeg_path", "")
    max_concurrent = config.get("download.max_concurrent", 3)

    dashboard_vm = DashboardViewModel(db=db, parent=window)
    downloader_vm = DownloaderViewModel(
        db=db, download_dir=download_dir, ffmpeg_path=ffmpeg_path, parent=window
    )
    batch_vm = BatchViewModel(
        db=db, download_dir=download_dir, ffmpeg_path=ffmpeg_path,
        max_concurrent=max_concurrent, parent=window
    )
    playlist_vm = PlaylistViewModel(
        db=db, download_dir=download_dir, ffmpeg_path=ffmpeg_path, parent=window
    )
    converter_vm = ConverterViewModel(ffmpeg_path=ffmpeg_path, parent=window)
    history_vm = HistoryViewModel(db=db, parent=window)
    settings_vm = SettingsViewModel(config=config, db=db, parent=window)

    # ── Dashboard ──
    dashboard_vm.stats_updated.connect(window.dashboard.update_stats)
    dashboard_vm.refresh()

    # ── Downloader ──
    page = window.downloader
    page.set_download_dir(download_dir)
    page.metadata_requested.connect(downloader_vm.fetch_metadata)
    page.download_requested.connect(downloader_vm.start_download)
    page.queue_requested.connect(downloader_vm.add_to_queue)
    downloader_vm.metadata_ready.connect(page.show_metadata)
    downloader_vm.metadata_error.connect(page.show_metadata_error)
    downloader_vm.progress_updated.connect(page.show_progress)
    downloader_vm.download_finished.connect(
        lambda: (page.hide_progress(), dashboard_vm.refresh())
    )

    # ── Batch ──
    batch = window.batch
    batch.set_download_dir(download_dir)
    batch.batch_download_requested.connect(batch_vm.start_batch_download)
    batch.batch_queue_requested.connect(batch_vm.add_batch_to_queue)
    batch_vm.status_updated.connect(batch.set_status)
    batch_vm.batch_finished.connect(lambda: dashboard_vm.refresh())

    # ── Playlist ──
    playlist = window.playlist
    playlist.set_download_dir(download_dir)
    playlist.fetch_playlist_requested.connect(playlist_vm.fetch_playlist_info)
    playlist.download_playlist_requested.connect(playlist_vm.start_playlist_download)
    playlist_vm.playlist_info_ready.connect(playlist.show_playlist_info)
    playlist_vm.playlist_error.connect(playlist.show_error)
    playlist_vm.playlist_finished.connect(lambda: dashboard_vm.refresh())

    # ── Converter ──
    conv_page = window.converter
    conv_page.convert_requested.connect(converter_vm.start_conversion)
    converter_vm.progress_updated.connect(conv_page.show_progress)
    converter_vm.conversion_finished.connect(conv_page.show_completed)
    converter_vm.conversion_error.connect(conv_page.show_error)

    # ── History ──
    hist_page = window.history
    history_vm.history_loaded.connect(hist_page.set_history)
    hist_page.clear_history_requested.connect(
        lambda: (history_vm.clear_history(), hist_page.clear_table())
    )
    hist_page.search_changed.connect(history_vm.search)
    hist_page.filter_changed.connect(history_vm.filter_by_status)
    history_vm.load_history()

    # ── Settings ──
    settings_page = window.settings
    settings_page.settings_changed.connect(settings_vm.save_settings)
    settings_vm.settings_loaded.connect(settings_page.load_settings)
    settings_vm.load_settings()

    # 8. Show and run
    window.show()
    logger.info("%s main window shown", APP_NAME)

    exit_code = app.exec()

    # Cleanup
    db.close()
    logger.info("%s exiting with code %d", APP_NAME, exit_code)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
