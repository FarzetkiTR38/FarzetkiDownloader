"""
Converter Page
==============
Media format conversion page with drag-and-drop support.
"""

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


class DropZone(QFrame):
    """
    Drag-and-drop zone for file selection.

    Signals:
        files_dropped(list[str]): Emitted when files are dropped.
    """

    files_dropped = Signal(list)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("drop-zone")
        self.setAcceptDrops(True)
        self.setMinimumHeight(160)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        icon = QLabel("📁")
        icon.setStyleSheet("font-size: 40px; background: transparent;")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon)

        text = QLabel("Dosyaları buraya sürükleyip bırakın")
        text.setStyleSheet(
            "font-size: 14px; color: #8B949E; font-weight: 500; background: transparent;"
        )
        text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(text)

        hint = QLabel("veya aşağıdaki butonu kullanın")
        hint.setStyleSheet("font-size: 11px; color: #484F58; background: transparent;")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(hint)

    def dragEnterEvent(self, event) -> None:
        """Accept drag events with files."""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setStyleSheet(
                "QFrame#drop-zone { border-color: #2196F3; background-color: #0D1117; }"
            )

    def dragLeaveEvent(self, event) -> None:
        """Reset styling on drag leave."""
        self.setStyleSheet("")

    def dropEvent(self, event) -> None:
        """Handle dropped files."""
        self.setStyleSheet("")
        files = [url.toLocalFile() for url in event.mimeData().urls() if url.isLocalFile()]
        if files:
            self.files_dropped.emit(files)


class ConverterPage(QWidget):
    """
    Media format converter page.

    Supported conversions:
        MKV → MP4
        WEBM → MP4
        MP4 → MP3
        MP4 → WAV

    Features:
        - Drag & drop file selection
        - Output format selection
        - Progress display
    """

    convert_requested = Signal(str, str)  # input_file, output_format

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("converter-page")
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Build the converter page layout."""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(20)

        # Title
        title = QLabel("🔄  Dönüştürücü")
        title.setObjectName("title")
        layout.addWidget(title)

        subtitle = QLabel("Video ve ses dosyalarını farklı formatlara dönüştürün")
        subtitle.setObjectName("subtitle")
        layout.addWidget(subtitle)

        layout.addSpacing(8)

        # Drop zone
        self._drop_zone = DropZone()
        self._drop_zone.files_dropped.connect(self._on_files_dropped)
        layout.addWidget(self._drop_zone)

        # File select button
        btn_select = QPushButton("📂  Dosya Seç")
        btn_select.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_select.setFixedHeight(40)
        btn_select.clicked.connect(self._on_select_file)
        layout.addWidget(btn_select)

        # Selected file
        self._file_label = QLabel("Henüz dosya seçilmedi")
        self._file_label.setStyleSheet(
            "font-size: 13px; color: #8B949E; padding: 8px; background: transparent;"
        )
        layout.addWidget(self._file_label)

        # Conversion options card
        options_card = QFrame()
        options_card.setObjectName("card")
        opts_layout = QVBoxLayout(options_card)
        opts_layout.setContentsMargins(20, 20, 20, 20)
        opts_layout.setSpacing(16)

        opts_title = QLabel("Dönüştürme Ayarları")
        opts_title.setObjectName("section-title")
        opts_layout.addWidget(opts_title)

        row = QHBoxLayout()
        row.setSpacing(16)

        fmt_layout = QVBoxLayout()
        fmt_label = QLabel("Çıktı Formatı")
        fmt_label.setStyleSheet("font-size: 12px; color: #8B949E; background: transparent;")
        fmt_layout.addWidget(fmt_label)
        self._output_format = QComboBox()
        self._output_format.addItems(["MP4", "MP3", "WAV"])
        self._output_format.setFixedWidth(160)
        fmt_layout.addWidget(self._output_format)
        row.addLayout(fmt_layout)

        row.addStretch()
        opts_layout.addLayout(row)

        # Supported formats info
        info = QLabel("Desteklenen: MKV→MP4, WEBM→MP4, MP4→MP3, MP4→WAV")
        info.setStyleSheet("font-size: 11px; color: #484F58; background: transparent;")
        opts_layout.addWidget(info)

        layout.addWidget(options_card)

        # Progress section
        self._progress_frame = QFrame()
        self._progress_frame.setObjectName("card")
        self._progress_frame.setVisible(False)

        prog_layout = QVBoxLayout(self._progress_frame)
        prog_layout.setContentsMargins(20, 20, 20, 20)
        prog_layout.setSpacing(10)

        self._progress_title = QLabel("Dönüştürülüyor...")
        self._progress_title.setStyleSheet(
            "font-size: 13px; font-weight: 600; color: #E6EDF3; background: transparent;"
        )
        prog_layout.addWidget(self._progress_title)

        self._progress_bar = QProgressBar()
        self._progress_bar.setRange(0, 100)
        self._progress_bar.setValue(0)
        self._progress_bar.setTextVisible(False)
        self._progress_bar.setFixedHeight(8)
        prog_layout.addWidget(self._progress_bar)

        self._progress_info = QLabel("")
        self._progress_info.setStyleSheet(
            "font-size: 11px; color: #8B949E; background: transparent;"
        )
        prog_layout.addWidget(self._progress_info)

        layout.addWidget(self._progress_frame)

        # Convert button
        actions = QHBoxLayout()
        actions.addStretch()

        self._btn_convert = QPushButton("🔄  Dönüştür")
        self._btn_convert.setObjectName("primary")
        self._btn_convert.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_convert.setFixedHeight(44)
        self._btn_convert.setFixedWidth(200)
        self._btn_convert.setEnabled(False)
        self._btn_convert.clicked.connect(self._on_convert_clicked)
        actions.addWidget(self._btn_convert)

        layout.addLayout(actions)

        # Status
        self._status_label = QLabel("")
        self._status_label.setWordWrap(True)
        self._status_label.setStyleSheet(
            "font-size: 12px; color: #8B949E; padding: 8px; background: transparent;"
        )
        layout.addWidget(self._status_label)

        layout.addStretch()

        scroll.setWidget(content)
        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)

    # ── Event Handlers ──

    def _on_files_dropped(self, files: list[str]) -> None:
        """Handle dropped files."""
        if files:
            self._set_file(files[0])

    def _on_select_file(self) -> None:
        """Open file picker."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Dosya Seçin",
            "",
            "Video/Audio (*.mp4 *.mkv *.webm *.avi *.mov *.mp3 *.wav *.flac);;Tüm Dosyalar (*)",
        )
        if file_path:
            self._set_file(file_path)

    def _set_file(self, path: str) -> None:
        """Set the selected file."""
        self._selected_file = path
        self._file_label.setText(f"📄  {path}")
        self._file_label.setStyleSheet(
            "font-size: 13px; color: #E6EDF3; padding: 8px; background: transparent;"
        )
        self._btn_convert.setEnabled(True)

    def _on_convert_clicked(self) -> None:
        """Start conversion."""
        if hasattr(self, "_selected_file"):
            output_fmt = self._output_format.currentText().lower()
            self.convert_requested.emit(self._selected_file, output_fmt)

    # ── Public API ──

    def show_progress(self, percent: float, info: str = "") -> None:
        """Show conversion progress."""
        self._progress_frame.setVisible(True)
        self._progress_bar.setValue(int(percent))
        self._progress_info.setText(info)
        self._btn_convert.setEnabled(False)

    def hide_progress(self) -> None:
        """Hide conversion progress."""
        self._progress_frame.setVisible(False)
        self._btn_convert.setEnabled(True)

    def show_completed(self, output_path: str) -> None:
        """Show conversion complete message."""
        self.hide_progress()
        self._status_label.setText(f"✅  Dönüştürme tamamlandı: {output_path}")
        self._status_label.setStyleSheet(
            "font-size: 12px; color: #3FB950; padding: 8px; background: transparent;"
        )

    def show_error(self, error: str) -> None:
        """Show conversion error."""
        self.hide_progress()
        self._status_label.setText(f"❌  Hata: {error}")
        self._status_label.setStyleSheet(
            "font-size: 12px; color: #F85149; padding: 8px; background: transparent;"
        )
