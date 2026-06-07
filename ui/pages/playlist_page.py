"""
Playlist Downloader Page
========================
YouTube playlist download page with metadata preview,
range selection, and download controls.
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
    QRadioButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ui.widgets.url_input import URLInput


class PlaylistPage(QWidget):
    """
    Playlist downloader page.

    Features:
        - Playlist URL input
        - Metadata preview (title, video count)
        - Range selection (all / custom range)
        - Format & quality options
        - Download controls
    """

    fetch_playlist_requested = Signal(str)  # url
    download_playlist_requested = Signal(str, str, str, str, str)  # url, fmt, quality, dest, range

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("playlist-page")
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Build the playlist page layout."""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(20)

        # Title
        title = QLabel("🎵  Playlist İndirici")
        title.setObjectName("title")
        layout.addWidget(title)

        subtitle = QLabel("YouTube oynatma listelerini komple veya seçerek indirin")
        subtitle.setObjectName("subtitle")
        layout.addWidget(subtitle)

        layout.addSpacing(8)

        # URL Input
        url_label = QLabel("Playlist URL")
        url_label.setObjectName("section-title")
        layout.addWidget(url_label)

        self._url_input = URLInput("YouTube playlist URL'sini yapıştırın...")
        self._url_input.url_submitted.connect(lambda url: self.fetch_playlist_requested.emit(url))
        layout.addWidget(self._url_input)

        self._btn_fetch = QPushButton("🔍  Playlist Bilgilerini Getir")
        self._btn_fetch.setObjectName("primary")
        self._btn_fetch.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_fetch.setFixedHeight(40)
        self._btn_fetch.clicked.connect(self._on_fetch_clicked)
        layout.addWidget(self._btn_fetch)

        # Playlist info card (hidden initially)
        self._info_card = QFrame()
        self._info_card.setObjectName("card")
        self._info_card.setVisible(False)

        info_layout = QVBoxLayout(self._info_card)
        info_layout.setContentsMargins(20, 20, 20, 20)
        info_layout.setSpacing(12)

        info_title = QLabel("Playlist Bilgileri")
        info_title.setObjectName("section-title")
        info_layout.addWidget(info_title)

        self._playlist_title = QLabel("—")
        self._playlist_title.setStyleSheet(
            "font-size: 15px; font-weight: 600; color: #E6EDF3; background: transparent;"
        )
        self._playlist_title.setWordWrap(True)
        info_layout.addWidget(self._playlist_title)

        self._playlist_count = QLabel("Video Sayısı: —")
        self._playlist_count.setStyleSheet(
            "font-size: 13px; color: #8B949E; background: transparent;"
        )
        info_layout.addWidget(self._playlist_count)

        # Range selection
        range_label = QLabel("İndirme Aralığı")
        range_label.setObjectName("section-title")
        info_layout.addWidget(range_label)

        self._radio_all = QRadioButton("Tüm Playlist")
        self._radio_all.setChecked(True)
        info_layout.addWidget(self._radio_all)

        range_row = QHBoxLayout()
        self._radio_range = QRadioButton("Özel Aralık:")
        range_row.addWidget(self._radio_range)

        self._range_input = QLineEdit()
        self._range_input.setPlaceholderText("Örn: 1-50, 20-100, 50-end")
        self._range_input.setFixedWidth(250)
        self._range_input.setEnabled(False)
        range_row.addWidget(self._range_input)
        range_row.addStretch()

        info_layout.addLayout(range_row)

        self._radio_range.toggled.connect(self._range_input.setEnabled)

        layout.addWidget(self._info_card)

        # Options card
        options_card = QFrame()
        options_card.setObjectName("card")
        opts_layout = QVBoxLayout(options_card)
        opts_layout.setContentsMargins(20, 20, 20, 20)
        opts_layout.setSpacing(16)

        opts_title = QLabel("İndirme Ayarları")
        opts_title.setObjectName("section-title")
        opts_layout.addWidget(opts_title)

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
        opts_layout.addLayout(opts_row)

        # Destination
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

        btn_browse = QPushButton("📁  Gözat")
        btn_browse.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_browse.clicked.connect(self._on_browse_clicked)
        dest_layout.addWidget(btn_browse)

        opts_layout.addLayout(dest_layout)
        layout.addWidget(options_card)

        # Action buttons
        actions = QHBoxLayout()
        actions.addStretch()

        self._btn_download = QPushButton("⬇️  Playlist'i İndir")
        self._btn_download.setObjectName("primary")
        self._btn_download.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_download.setFixedHeight(44)
        self._btn_download.setFixedWidth(200)
        self._btn_download.clicked.connect(self._on_download_clicked)
        actions.addWidget(self._btn_download)

        layout.addLayout(actions)

        # Status
        self._status_label = QLabel("")
        self._status_label.setStyleSheet(
            "font-size: 12px; color: #8B949E; padding: 8px; background: transparent;"
        )
        self._status_label.setWordWrap(True)
        layout.addWidget(self._status_label)

        layout.addStretch()

        scroll.setWidget(content)
        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)

    # ── Event Handlers ──

    def _on_fetch_clicked(self) -> None:
        """Fetch playlist metadata."""
        url = self._url_input.text()
        if url:
            self._btn_fetch.setEnabled(False)
            self._btn_fetch.setText("⏳  Bilgiler Getiriliyor...")
            self.fetch_playlist_requested.emit(url)

    def _on_browse_clicked(self) -> None:
        """Open folder picker."""
        folder = QFileDialog.getExistingDirectory(self, "İndirme Klasörünü Seçin")
        if folder:
            self._dest_input.setText(folder)

    def _on_download_clicked(self) -> None:
        """Start playlist download."""
        url = self._url_input.text()
        fmt = self._format_combo.currentText().lower()
        quality = self._quality_combo.currentText().lower()
        dest = self._dest_input.text()
        video_range = ""
        if self._radio_range.isChecked():
            video_range = self._range_input.text().strip()
        if url:
            self.download_playlist_requested.emit(url, fmt, quality, dest, video_range)

    # ── Public API ──

    def show_playlist_info(self, title: str, video_count: int) -> None:
        """Display playlist metadata."""
        self._info_card.setVisible(True)
        self._playlist_title.setText(title)
        self._playlist_count.setText(f"Video Sayısı: {video_count}")
        self._btn_fetch.setEnabled(True)
        self._btn_fetch.setText("🔍  Playlist Bilgilerini Getir")

    def show_error(self, error: str) -> None:
        """Show error message."""
        self._status_label.setText(f"❌ {error}")
        self._status_label.setStyleSheet(
            "font-size: 12px; color: #F85149; padding: 8px; background: transparent;"
        )
        self._btn_fetch.setEnabled(True)
        self._btn_fetch.setText("🔍  Playlist Bilgilerini Getir")

    def set_download_dir(self, path: str) -> None:
        """Set default download directory."""
        self._dest_input.setText(path)
