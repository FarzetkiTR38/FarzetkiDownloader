"""
Batch Downloader Page
=====================
Multi-URL batch download page with validation,
progress tracking, and batch controls.
"""

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


class BatchPage(QWidget):
    """
    Batch download page for downloading multiple URLs at once.

    Features:
        - Multi-line URL input
        - URL validation per line
        - Batch download / queue all
        - Progress and error display
    """

    batch_download_requested = Signal(list, str, str, str)  # urls, fmt, quality, dest
    batch_queue_requested = Signal(list, str, str, str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("batch-page")
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Build the batch downloader layout."""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(20)

        # Page title
        title = QLabel("📋  Toplu İndirme")
        title.setObjectName("title")
        layout.addWidget(title)

        subtitle = QLabel("Birden fazla URL'yi aynı anda indirin")
        subtitle.setObjectName("subtitle")
        layout.addWidget(subtitle)

        layout.addSpacing(8)

        # URL input area
        url_label = QLabel("URL Listesi")
        url_label.setObjectName("section-title")
        layout.addWidget(url_label)

        url_hint = QLabel("Her satıra bir URL yazın. YouTube, Instagram ve TikTok desteklenir.")
        url_hint.setStyleSheet("font-size: 12px; color: #8B949E; background: transparent;")
        layout.addWidget(url_hint)

        self._url_text = QPlainTextEdit()
        self._url_text.setPlaceholderText(
            "https://www.youtube.com/watch?v=...\n"
            "https://www.instagram.com/reel/...\n"
            "https://www.tiktok.com/@user/video/..."
        )
        self._url_text.setMinimumHeight(180)
        self._url_text.textChanged.connect(self._on_text_changed)
        layout.addWidget(self._url_text)

        # URL count & validation info
        self._info_label = QLabel("0 URL girildi")
        self._info_label.setStyleSheet(
            "font-size: 12px; color: #8B949E; background: transparent;"
        )
        layout.addWidget(self._info_label)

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
        actions.setSpacing(12)
        actions.addStretch()

        self._btn_queue_all = QPushButton("📋  Tümünü Kuyruğa Ekle")
        self._btn_queue_all.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_queue_all.setFixedHeight(44)
        self._btn_queue_all.setFixedWidth(200)
        self._btn_queue_all.clicked.connect(self._on_queue_all)
        actions.addWidget(self._btn_queue_all)

        self._btn_download_all = QPushButton("⬇️  Tümünü İndir")
        self._btn_download_all.setObjectName("primary")
        self._btn_download_all.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_download_all.setFixedHeight(44)
        self._btn_download_all.setFixedWidth(200)
        self._btn_download_all.clicked.connect(self._on_download_all)
        actions.addWidget(self._btn_download_all)

        layout.addLayout(actions)

        # Status / Errors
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

    # ── Helpers ──

    def _get_urls(self) -> list[str]:
        """Parse and return non-empty URLs from the text input."""
        text = self._url_text.toPlainText()
        return [line.strip() for line in text.splitlines() if line.strip()]

    # ── Event Handlers ──

    def _on_text_changed(self) -> None:
        """Update URL count label."""
        urls = self._get_urls()
        count = len(urls)
        self._info_label.setText(f"{count} URL girildi")
        has_urls = count > 0
        self._btn_download_all.setEnabled(has_urls)
        self._btn_queue_all.setEnabled(has_urls)

    def _on_browse_clicked(self) -> None:
        """Open folder picker."""
        folder = QFileDialog.getExistingDirectory(self, "İndirme Klasörünü Seçin")
        if folder:
            self._dest_input.setText(folder)

    def _on_download_all(self) -> None:
        """Emit batch download request."""
        urls = self._get_urls()
        if urls:
            fmt = self._format_combo.currentText().lower()
            quality = self._quality_combo.currentText().lower()
            dest = self._dest_input.text()
            self.batch_download_requested.emit(urls, fmt, quality, dest)

    def _on_queue_all(self) -> None:
        """Emit batch queue request."""
        urls = self._get_urls()
        if urls:
            fmt = self._format_combo.currentText().lower()
            quality = self._quality_combo.currentText().lower()
            dest = self._dest_input.text()
            self.batch_queue_requested.emit(urls, fmt, quality, dest)

    # ── Public API ──

    def set_status(self, text: str) -> None:
        """Set the status / error message."""
        self._status_label.setText(text)

    def set_download_dir(self, path: str) -> None:
        """Set default download directory."""
        self._dest_input.setText(path)

    def clear(self) -> None:
        """Clear the URL input."""
        self._url_text.clear()
        self._status_label.clear()
