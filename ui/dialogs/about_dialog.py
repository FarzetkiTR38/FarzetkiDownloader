"""
About Dialog
============
Application information dialog.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)

from app.constants import APP_NAME, APP_VERSION, APP_AUTHOR, APP_DESCRIPTION


class AboutDialog(QDialog):
    """
    About dialog showing application info, version,
    and credits.
    """

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"{APP_NAME} Hakkında")
        self.setFixedSize(420, 320)
        self.setModal(True)
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Build the dialog layout."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(16)

        # App icon
        icon = QLabel("⬇️")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setStyleSheet("font-size: 48px; background: transparent;")
        layout.addWidget(icon)

        # App name
        name = QLabel(APP_NAME)
        name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name.setStyleSheet(
            "font-size: 20px; font-weight: 700; color: #E6EDF3; background: transparent;"
        )
        layout.addWidget(name)

        # Version
        version = QLabel(f"Sürüm {APP_VERSION}")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version.setStyleSheet(
            "font-size: 13px; color: #8B949E; background: transparent;"
        )
        layout.addWidget(version)

        # Description
        desc = QLabel(APP_DESCRIPTION)
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setWordWrap(True)
        desc.setStyleSheet(
            "font-size: 12px; color: #8B949E; padding: 8px; background: transparent;"
        )
        layout.addWidget(desc)

        # Author
        author = QLabel(f"Geliştirici: {APP_AUTHOR}")
        author.setAlignment(Qt.AlignmentFlag.AlignCenter)
        author.setStyleSheet(
            "font-size: 12px; color: #484F58; background: transparent;"
        )
        layout.addWidget(author)

        # Tech stack
        tech = QLabel("Python • PySide6 • yt-dlp • FFmpeg")
        tech.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tech.setStyleSheet(
            "font-size: 11px; color: #484F58; background: transparent;"
        )
        layout.addWidget(tech)

        layout.addStretch()

        # Close button
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_close = QPushButton("Kapat")
        btn_close.setFixedWidth(100)
        btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_close.clicked.connect(self.accept)
        btn_layout.addWidget(btn_close)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
