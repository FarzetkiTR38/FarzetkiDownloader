"""
Settings Page
=============
Application settings page with language, theme,
download directory, concurrent downloads, and FFmpeg path configuration.
"""

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QCheckBox,
    QVBoxLayout,
    QWidget,
)


class SettingsPage(QWidget):
    """
    Settings page for application configuration.

    Settings:
        - Language (Turkish / English)
        - Theme
        - Default download folder
        - Maximum concurrent downloads
        - FFmpeg path
        - Auto check updates (future-ready)

    Signals:
        settings_changed(dict): Emitted when user saves settings.
    """

    settings_changed = Signal(dict)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("settings-page")
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Build the settings page layout."""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(24)

        # Title
        title = QLabel("⚙️  Ayarlar")
        title.setObjectName("title")
        layout.addWidget(title)

        subtitle = QLabel("Uygulama tercihlerinizi yapılandırın")
        subtitle.setObjectName("subtitle")
        layout.addWidget(subtitle)

        layout.addSpacing(8)

        # ── General Settings ──
        general_group = QGroupBox("Genel")
        general_layout = QVBoxLayout(general_group)
        general_layout.setSpacing(16)

        # Language
        lang_row = QHBoxLayout()
        lang_label = QLabel("Dil")
        lang_label.setFixedWidth(200)
        lang_label.setStyleSheet("background: transparent;")
        lang_row.addWidget(lang_label)
        self._lang_combo = QComboBox()
        self._lang_combo.addItems(["Türkçe", "English"])
        self._lang_combo.setFixedWidth(200)
        lang_row.addWidget(self._lang_combo)
        lang_row.addStretch()
        general_layout.addLayout(lang_row)

        # Theme
        theme_row = QHBoxLayout()
        theme_label = QLabel("Tema")
        theme_label.setFixedWidth(200)
        theme_label.setStyleSheet("background: transparent;")
        theme_row.addWidget(theme_label)
        self._theme_combo = QComboBox()
        self._theme_combo.addItems(["Koyu Mavi"])
        self._theme_combo.setFixedWidth(200)
        theme_row.addWidget(self._theme_combo)
        theme_row.addStretch()
        general_layout.addLayout(theme_row)

        layout.addWidget(general_group)

        # ── Download Settings ──
        dl_group = QGroupBox("İndirme")
        dl_layout = QVBoxLayout(dl_group)
        dl_layout.setSpacing(16)

        # Default download folder
        folder_row = QHBoxLayout()
        folder_label = QLabel("Varsayılan İndirme Klasörü")
        folder_label.setFixedWidth(200)
        folder_label.setStyleSheet("background: transparent;")
        folder_row.addWidget(folder_label)

        self._dl_dir_input = QLineEdit()
        self._dl_dir_input.setPlaceholderText("Klasör seçin...")
        self._dl_dir_input.setReadOnly(True)
        folder_row.addWidget(self._dl_dir_input, stretch=1)

        btn_browse = QPushButton("📁  Gözat")
        btn_browse.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_browse.clicked.connect(self._on_browse_dl_dir)
        folder_row.addWidget(btn_browse)

        dl_layout.addLayout(folder_row)

        # Max concurrent downloads
        concurrent_row = QHBoxLayout()
        concurrent_label = QLabel("Maksimum Eşzamanlı İndirme")
        concurrent_label.setFixedWidth(200)
        concurrent_label.setStyleSheet("background: transparent;")
        concurrent_row.addWidget(concurrent_label)

        self._concurrent_spin = QSpinBox()
        self._concurrent_spin.setRange(1, 10)
        self._concurrent_spin.setValue(3)
        self._concurrent_spin.setFixedWidth(80)
        concurrent_row.addWidget(self._concurrent_spin)
        concurrent_row.addStretch()
        dl_layout.addLayout(concurrent_row)

        layout.addWidget(dl_group)

        # ── Advanced Settings ──
        adv_group = QGroupBox("Gelişmiş")
        adv_layout = QVBoxLayout(adv_group)
        adv_layout.setSpacing(16)

        # FFmpeg path
        ffmpeg_row = QHBoxLayout()
        ffmpeg_label = QLabel("FFmpeg Yolu")
        ffmpeg_label.setFixedWidth(200)
        ffmpeg_label.setStyleSheet("background: transparent;")
        ffmpeg_row.addWidget(ffmpeg_label)

        self._ffmpeg_input = QLineEdit()
        self._ffmpeg_input.setPlaceholderText("Sistem PATH kullanılıyor...")
        ffmpeg_row.addWidget(self._ffmpeg_input, stretch=1)

        btn_ffmpeg = QPushButton("📁  Gözat")
        btn_ffmpeg.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_ffmpeg.clicked.connect(self._on_browse_ffmpeg)
        ffmpeg_row.addWidget(btn_ffmpeg)

        adv_layout.addLayout(ffmpeg_row)

        # Auto check updates
        self._auto_update_check = QCheckBox("Otomatik güncelleme kontrolü (yakında)")
        self._auto_update_check.setEnabled(False)
        adv_layout.addWidget(self._auto_update_check)

        layout.addWidget(adv_group)

        # Save button
        actions = QHBoxLayout()
        actions.addStretch()

        self._btn_save = QPushButton("💾  Kaydet")
        self._btn_save.setObjectName("primary")
        self._btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_save.setFixedHeight(44)
        self._btn_save.setFixedWidth(180)
        self._btn_save.clicked.connect(self._on_save_clicked)
        actions.addWidget(self._btn_save)

        layout.addLayout(actions)

        # Status
        self._status_label = QLabel("")
        self._status_label.setStyleSheet(
            "font-size: 12px; color: #3FB950; padding: 8px; background: transparent;"
        )
        layout.addWidget(self._status_label)

        layout.addStretch()

        scroll.setWidget(content)
        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)

    # ── Event Handlers ──

    def _on_browse_dl_dir(self) -> None:
        """Open folder picker for download directory."""
        folder = QFileDialog.getExistingDirectory(
            self, "Varsayılan İndirme Klasörünü Seçin"
        )
        if folder:
            self._dl_dir_input.setText(folder)

    def _on_browse_ffmpeg(self) -> None:
        """Open file picker for FFmpeg binary."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "FFmpeg'i Seçin",
            "",
            "Çalıştırılabilir Dosyalar (*.exe);;Tüm Dosyalar (*)",
        )
        if file_path:
            self._ffmpeg_input.setText(file_path)

    def _on_save_clicked(self) -> None:
        """Gather settings and emit signal."""
        lang_map = {"Türkçe": "tr", "English": "en"}
        settings = {
            "language": lang_map.get(self._lang_combo.currentText(), "tr"),
            "theme": "dark_blue",
            "download_dir": self._dl_dir_input.text(),
            "max_concurrent_downloads": self._concurrent_spin.value(),
            "ffmpeg_path": self._ffmpeg_input.text(),
            "auto_check_updates": self._auto_update_check.isChecked(),
        }
        self.settings_changed.emit(settings)
        self._status_label.setText("✅  Ayarlar kaydedildi")

    # ── Public API ──

    def load_settings(self, settings: dict) -> None:
        """Load settings values into the UI."""
        lang = settings.get("language", "tr")
        lang_display = {"tr": "Türkçe", "en": "English"}.get(lang, "Türkçe")
        idx = self._lang_combo.findText(lang_display)
        if idx >= 0:
            self._lang_combo.setCurrentIndex(idx)

        self._dl_dir_input.setText(settings.get("download_dir", ""))
        self._concurrent_spin.setValue(settings.get("max_concurrent_downloads", 3))
        self._ffmpeg_input.setText(settings.get("ffmpeg_path", ""))
        self._auto_update_check.setChecked(settings.get("auto_check_updates", False))
