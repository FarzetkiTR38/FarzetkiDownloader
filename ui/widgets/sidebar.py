"""
Sidebar Navigation Widget
==========================
Modern sidebar with icon + text navigation buttons,
active state highlighting, and smooth transitions.
"""

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
    QSizePolicy,
)


class SidebarButton(QPushButton):
    """A single navigation button in the sidebar."""

    def __init__(self, icon_char: str, text: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("nav-button")
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(44)
        self.setText(f"  {icon_char}    {text}")
        self.setStyleSheet(self.styleSheet())  # Force style re-eval


class Sidebar(QFrame):
    """
    Sidebar navigation panel with icon+text buttons.

    Emits page_changed(index) when the user clicks a navigation item.
    """

    page_changed = Signal(int)

    # Navigation items: (icon_emoji, translation_key, default_text)
    NAV_ITEMS: list[tuple[str, str, str]] = [
        ("📊", "nav.dashboard", "Dashboard"),
        ("⬇️", "nav.downloader", "İndirici"),
        ("📋", "nav.batch", "Toplu İndirme"),
        ("🎵", "nav.playlist", "Playlist"),
        ("🔄", "nav.converter", "Dönüştürücü"),
        ("📜", "nav.history", "Geçmiş"),
        ("⚙️", "nav.settings", "Ayarlar"),
    ]

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(220)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)

        self._buttons: list[SidebarButton] = []
        self._current_index: int = 0

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Build the sidebar layout."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 16, 12, 16)
        layout.setSpacing(2)

        # App branding
        brand_label = QLabel("⚡ Farzetki")
        brand_label.setObjectName("title")
        brand_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand_label.setStyleSheet(
            "font-size: 18px; font-weight: bold; color: #2196F3; "
            "padding: 8px 0 4px 0; background: transparent;"
        )
        layout.addWidget(brand_label)

        subtitle = QLabel("Downloader")
        subtitle.setObjectName("subtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet(
            "font-size: 11px; color: #8B949E; padding-bottom: 16px; background: transparent;"
        )
        layout.addWidget(subtitle)

        # Separator
        sep = QFrame()
        sep.setObjectName("separator")
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setFixedHeight(1)
        sep.setStyleSheet("background-color: #21262D;")
        layout.addWidget(sep)

        layout.addSpacing(12)

        # Navigation buttons
        for idx, (icon, _key, text) in enumerate(self.NAV_ITEMS):
            btn = SidebarButton(icon, text)
            btn.clicked.connect(lambda checked, i=idx: self._on_button_clicked(i))
            self._buttons.append(btn)
            layout.addWidget(btn)

        layout.addStretch()

        # Version label at bottom
        version_label = QLabel("v1.0.0")
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version_label.setStyleSheet(
            "font-size: 10px; color: #484F58; padding: 8px 0; background: transparent;"
        )
        layout.addWidget(version_label)

        # Set first button as active
        if self._buttons:
            self._buttons[0].setChecked(True)

    def _on_button_clicked(self, index: int) -> None:
        """Handle navigation button click."""
        if index == self._current_index:
            # Re-check the button since clicking a checked button unchecks it
            self._buttons[index].setChecked(True)
            return

        # Uncheck previous, check new
        self._buttons[self._current_index].setChecked(False)
        self._buttons[index].setChecked(True)
        self._current_index = index
        self.page_changed.emit(index)

    def set_page(self, index: int) -> None:
        """Programmatically set the active page."""
        if 0 <= index < len(self._buttons):
            self._on_button_clicked(index)

    def update_texts(self, texts: list[str]) -> None:
        """
        Update button texts for localization.

        Args:
            texts: List of translated strings matching NAV_ITEMS order.
        """
        for btn, text, (icon, _, _) in zip(self._buttons, texts, self.NAV_ITEMS):
            btn.setText(f"  {icon}    {text}")
