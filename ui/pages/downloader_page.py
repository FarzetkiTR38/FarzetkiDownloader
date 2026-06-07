"""
Downloader Page
===============
Single URL download page with format/quality selection,
metadata preview, and download controls.
"""

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ui.widgets.url_input import URLInput
from ui.widgets.progress_widget import ProgressWidget


class DownloaderPage(QWidget):
    """
    Single URL downloader page.

    Features:
        - URL input with provider detection
        - Format & quality selection
        - Destination folder picker
        - Video metadata preview (thumbnail, title, duration, file size)
        - Download & Add to Queue buttons
    """

    download_requested = Signal(str, str, str, str)  # url, format, quality, dest
    queue_requested = Signal(str, str, str, str)  # url, format, quality, dest
    metadata_requested = Signal(str)  # url

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("downloader-page")
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Build the downloader page layout."""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(20)

        # Page title
        title = QLabel("⬇️  İndirici")
        title.setObjectName("title")
        layout.addWidget(title)

        subtitle = QLabel("YouTube, Instagram veya TikTok'tan video indirin")
        subtitle.setObjectName("subtitle")
        layout.addWidget(subtitle)

        layout.addSpacing(8)

        # URL Input
        url_section = QLabel("Video URL")
        url_section.setObjectName("section-title")
        layout.addWidget(url_section)

        self._url_input = URLInput("Video URL'sini buraya yapıştırın...")
        self._url_input.url_changed.connect(self._on_url_changed)
        self._url_input.url_submitted.connect(self._on_fetch_metadata)
        layout.addWidget(self._url_input)

        # Fetch button
        self._btn_fetch = QPushButton("🔍  Bilgileri Getir")
        self._btn_fetch.setObjectName("primary")
        self._btn_fetch.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_fetch.setFixedHeight(40)
        self._btn_fetch.clicked.connect(self._on_fetch_clicked)
        layout.addWidget(self._btn_fetch)

        # Metadata preview card
        self._preview_card = QFrame()
        self._preview_card.setObjectName("card")
        self._preview_card.setVisible(False)

        preview_layout = QVBoxLayout(self._preview_card)
        preview_layout.setContentsMargins(20, 20, 20, 20)
        preview_layout.setSpacing(12)

        preview_title = QLabel("Video Bilgileri")
        preview_title.setObjectName("section-title")
        preview_layout.addWidget(preview_title)

        # Info grid
        info_grid = QHBoxLayout()
        info_grid.setSpacing(24)

        # Left: Thumbnail placeholder
        self._thumbnail_label = QLabel("🎬")
        self._thumbnail_label.setObjectName("thumbnail")
        self._thumbnail_label.setFixedSize(200, 112)
        self._thumbnail_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._thumbnail_label.setStyleSheet(
            "background-color: #21262D; border-radius: 8px; font-size: 40px;"
        )
        info_grid.addWidget(self._thumbnail_label)

        # Right: Info
        info_layout = QVBoxLayout()
        info_layout.setSpacing(8)

        self._video_title = QLabel("—")
        self._video_title.setStyleSheet(
            "font-size: 15px; font-weight: 600; color: #E6EDF3; background: transparent;"
        )
        self._video_title.setWordWrap(True)
        info_layout.addWidget(self._video_title)

        self._video_duration = QLabel("Süre: —")
        self._video_duration.setStyleSheet(
            "font-size: 12px; color: #8B949E; background: transparent;"
        )
        info_layout.addWidget(self._video_duration)

        self._video_size = QLabel("Tahmini Boyut: —")
        self._video_size.setStyleSheet(
            "font-size: 12px; color: #8B949E; background: transparent;"
        )
        info_layout.addWidget(self._video_size)

        self._video_provider = QLabel("Platform: —")
        self._video_provider.setStyleSheet(
            "font-size: 12px; color: #8B949E; background: transparent;"
        )
        info_layout.addWidget(self._video_provider)

        info_layout.addStretch()
        info_grid.addLayout(info_layout, stretch=1)

        preview_layout.addLayout(info_grid)
        layout.addWidget(self._preview_card)

        # Options section
        options_card = QFrame()
        options_card.setObjectName("card")
        options_layout = QVBoxLayout(options_card)
        options_layout.setContentsMargins(20, 20, 20, 20)
        options_layout.setSpacing(16)

        options_title = QLabel("İndirme Ayarları")
        options_title.setObjectName("section-title")
        options_layout.addWidget(options_title)

        # Options row
        opts_row = QHBoxLayout()
        opts_row.setSpacing(16)

        # Format
        fmt_layout = QVBoxLayout()
        fmt_label = QLabel("Format")
        fmt_label.setStyleSheet("font-size: 12px; color: #8B949E; background: transparent;")
        fmt_layout.addWidget(fmt_label)
        self._format_combo = QComboBox()
        self._format_combo.addItems(["MP4", "MP3"])
        self._format_combo.setFixedWidth(140)
        fmt_layout.addWidget(self._format_combo)
        opts_row.addLayout(fmt_layout)

        # Quality
        qual_layout = QVBoxLayout()
        qual_label = QLabel("Kalite")
        qual_label.setStyleSheet("font-size: 12px; color: #8B949E; background: transparent;")
        qual_layout.addWidget(qual_label)
        self._quality_combo = QComboBox()
        self._quality_combo.addItems(["En İyi", "1080p", "720p", "480p", "360p"])
        self._quality_combo.setFixedWidth(140)
        qual_layout.addWidget(self._quality_combo)
        opts_row.addLayout(qual_layout)

        opts_row.addStretch()
        options_layout.addLayout(opts_row)

        # Destination folder
        dest_layout = QHBoxLayout()
        dest_layout.setSpacing(8)
        dest_label = QLabel("Kayıt Yeri")
        dest_label.setStyleSheet("font-size: 12px; color: #8B949E; background: transparent;")
        dest_label.setFixedWidth(70)
        dest_layout.addWidget(dest_label)

        self._dest_input = QLineEdit()
        self._dest_input.setPlaceholderText("İndirme klasörünü seçin...")
        self._dest_input.setReadOnly(True)
        dest_layout.addWidget(self._dest_input, stretch=1)

        self._btn_browse = QPushButton("📁  Gözat")
        self._btn_browse.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_browse.clicked.connect(self._on_browse_clicked)
        dest_layout.addWidget(self._btn_browse)

        options_layout.addLayout(dest_layout)
        layout.addWidget(options_card)

        # Action buttons
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(12)
        actions_layout.addStretch()

        self._btn_queue = QPushButton("📋  Kuyruğa Ekle")
        self._btn_queue.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_queue.setFixedHeight(44)
        self._btn_queue.setFixedWidth(180)
        self._btn_queue.clicked.connect(self._on_queue_clicked)
        actions_layout.addWidget(self._btn_queue)

        self._btn_download = QPushButton("⬇️  İndir")
        self._btn_download.setObjectName("primary")
        self._btn_download.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_download.setFixedHeight(44)
        self._btn_download.setFixedWidth(180)
        self._btn_download.clicked.connect(self._on_download_clicked)
        actions_layout.addWidget(self._btn_download)

        layout.addLayout(actions_layout)

        # Progress section (hidden initially)
        self._progress_widget = ProgressWidget()
        self._progress_widget.setVisible(False)
        layout.addWidget(self._progress_widget, alignment=Qt.AlignmentFlag.AlignCenter)

        layout.addStretch()

        scroll.setWidget(content)
        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)

    # ── Event Handlers ──

    def _on_url_changed(self, url: str) -> None:
        """Handle URL input changes."""
        has_url = bool(url)
        self._btn_fetch.setEnabled(has_url)
        if not has_url:
            self._url_input.set_neutral()
            self._preview_card.setVisible(False)

    def _on_fetch_clicked(self) -> None:
        """Handle fetch button click."""
        url = self._url_input.text()
        if url:
            self._on_fetch_metadata(url)

    def _on_fetch_metadata(self, url: str) -> None:
        """Request metadata extraction for the URL."""
        self._btn_fetch.setEnabled(False)
        self._btn_fetch.setText("⏳  Bilgiler Getiriliyor...")
        self.metadata_requested.emit(url)

    def _on_browse_clicked(self) -> None:
        """Open folder picker dialog."""
        folder = QFileDialog.getExistingDirectory(
            self, "İndirme Klasörünü Seçin", ""
        )
        if folder:
            self._dest_input.setText(folder)

    def _on_download_clicked(self) -> None:
        """Emit download request."""
        url = self._url_input.text()
        fmt = self._format_combo.currentText().lower()
        quality = self._quality_combo.currentText().lower()
        dest = self._dest_input.text()
        if url:
            self.download_requested.emit(url, fmt, quality, dest)

    def _on_queue_clicked(self) -> None:
        """Emit queue request."""
        url = self._url_input.text()
        fmt = self._format_combo.currentText().lower()
        quality = self._quality_combo.currentText().lower()
        dest = self._dest_input.text()
        if url:
            self.queue_requested.emit(url, fmt, quality, dest)

    # ── Public API ──

    def show_metadata(
        self,
        title: str,
        duration: str,
        file_size: str,
        provider: str,
    ) -> None:
        """Show video metadata in the preview card."""
        self._preview_card.setVisible(True)
        self._video_title.setText(title)
        self._video_duration.setText(f"Süre: {duration}")
        self._video_size.setText(f"Tahmini Boyut: {file_size}")
        self._video_provider.setText(f"Platform: {provider.capitalize()}")
        self._url_input.set_valid(True)
        self._btn_fetch.setEnabled(True)
        self._btn_fetch.setText("🔍  Bilgileri Getir")

    def show_metadata_error(self, error: str) -> None:
        """Show metadata fetch error."""
        self._url_input.set_valid(False)
        self._btn_fetch.setEnabled(True)
        self._btn_fetch.setText("🔍  Bilgileri Getir")
        self._preview_card.setVisible(False)

    def show_progress(self, value: float, label: str = "") -> None:
        """Show download progress."""
        self._progress_widget.setVisible(True)
        self._progress_widget.set_value(value)
        self._progress_widget.set_label(label)

    def hide_progress(self) -> None:
        """Hide download progress."""
        self._progress_widget.setVisible(False)

    def set_download_dir(self, path: str) -> None:
        """Set the download directory in the input field."""
        self._dest_input.setText(path)

    def reset(self) -> None:
        """Reset the page to initial state."""
        self._url_input.clear()
        self._preview_card.setVisible(False)
        self.hide_progress()
        self._btn_fetch.setEnabled(True)
        self._btn_fetch.setText("🔍  Bilgileri Getir")
