"""
Main Window
===========
Root application window with sidebar navigation
and stacked page management.
"""

import logging

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QMainWindow,
    QStackedWidget,
    QStatusBar,
    QWidget,
)

from app.constants import (
    APP_NAME,
    APP_VERSION,
    DEFAULT_WINDOW_HEIGHT,
    DEFAULT_WINDOW_WIDTH,
    MIN_WINDOW_HEIGHT,
    MIN_WINDOW_WIDTH,
)
from ui.pages.dashboard_page import DashboardPage
from ui.pages.downloader_page import DownloaderPage
from ui.pages.batch_page import BatchPage
from ui.pages.playlist_page import PlaylistPage
from ui.pages.converter_page import ConverterPage
from ui.pages.history_page import HistoryPage
from ui.pages.settings_page import SettingsPage
from ui.widgets.sidebar import Sidebar

logger = logging.getLogger("farzetki.ui.main_window")


class MainWindow(QMainWindow):
    """
    Main application window.

    Layout:
        [Sidebar | Stacked Pages]
        [Status Bar]

    Contains all page instances and the sidebar navigation.
    """

    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.resize(DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT)
        self.setMinimumSize(MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)

        self._setup_ui()
        self._setup_status_bar()

        logger.info("Main window initialized (%dx%d)", DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT)

    def _setup_ui(self) -> None:
        """Build the main window layout."""
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        self._sidebar = Sidebar()
        self._sidebar.page_changed.connect(self._on_page_changed)
        main_layout.addWidget(self._sidebar)

        # Stacked pages
        self._stack = QStackedWidget()

        self._dashboard_page = DashboardPage()
        self._downloader_page = DownloaderPage()
        self._batch_page = BatchPage()
        self._playlist_page = PlaylistPage()
        self._converter_page = ConverterPage()
        self._history_page = HistoryPage()
        self._settings_page = SettingsPage()

        self._stack.addWidget(self._dashboard_page)    # 0
        self._stack.addWidget(self._downloader_page)    # 1
        self._stack.addWidget(self._batch_page)         # 2
        self._stack.addWidget(self._playlist_page)      # 3
        self._stack.addWidget(self._converter_page)     # 4
        self._stack.addWidget(self._history_page)       # 5
        self._stack.addWidget(self._settings_page)      # 6

        main_layout.addWidget(self._stack, stretch=1)

    def _setup_status_bar(self) -> None:
        """Configure the status bar."""
        self._status_bar = QStatusBar()
        self.setStatusBar(self._status_bar)
        self._status_bar.showMessage(f"{APP_NAME} v{APP_VERSION} — Hazır")

    def _on_page_changed(self, index: int) -> None:
        """Switch to the selected page."""
        if 0 <= index < self._stack.count():
            self._stack.setCurrentIndex(index)
            page_names = [
                "Dashboard", "İndirici", "Toplu İndirme",
                "Playlist", "Dönüştürücü", "Geçmiş", "Ayarlar",
            ]
            name = page_names[index] if index < len(page_names) else "?"
            logger.debug("Switched to page: %s (index=%d)", name, index)

    # ── Page Accessors ──

    @property
    def dashboard(self) -> DashboardPage:
        """Return the dashboard page."""
        return self._dashboard_page

    @property
    def downloader(self) -> DownloaderPage:
        """Return the downloader page."""
        return self._downloader_page

    @property
    def batch(self) -> BatchPage:
        """Return the batch download page."""
        return self._batch_page

    @property
    def playlist(self) -> PlaylistPage:
        """Return the playlist download page."""
        return self._playlist_page

    @property
    def converter(self) -> ConverterPage:
        """Return the converter page."""
        return self._converter_page

    @property
    def history(self) -> HistoryPage:
        """Return the history page."""
        return self._history_page

    @property
    def settings(self) -> SettingsPage:
        """Return the settings page."""
        return self._settings_page

    @property
    def sidebar(self) -> Sidebar:
        """Return the sidebar widget."""
        return self._sidebar

    def set_status(self, message: str) -> None:
        """Update the status bar message."""
        self._status_bar.showMessage(message)
