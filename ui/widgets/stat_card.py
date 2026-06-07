"""
Stat Card Widget
================
A dashboard statistics card showing an icon, a large numeric value,
and a descriptive label. Used on the Dashboard page.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout, QWidget


class StatCard(QFrame):
    """
    Dashboard statistic card.

    Displays:
        icon_emoji
        value (large number)
        label (description)
    """

    def __init__(
        self,
        icon: str,
        value: str,
        label: str,
        accent_color: str = "#2196F3",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("stat-card")
        self.setMinimumSize(200, 120)
        self._accent = accent_color

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(6)

        # Icon
        icon_label = QLabel(icon)
        icon_label.setStyleSheet(
            f"font-size: 26px; background: transparent; color: {accent_color};"
        )
        icon_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(icon_label)

        # Value
        self._value_label = QLabel(value)
        self._value_label.setObjectName("stat-value")
        self._value_label.setStyleSheet(
            f"font-size: 28px; font-weight: bold; color: {accent_color}; background: transparent;"
        )
        self._value_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(self._value_label)

        # Label
        self._label = QLabel(label)
        self._label.setObjectName("stat-label")
        self._label.setStyleSheet(
            "font-size: 12px; color: #8B949E; background: transparent;"
        )
        self._label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(self._label)

    def set_value(self, value: str) -> None:
        """Update the displayed value."""
        self._value_label.setText(value)

    def set_label(self, label: str) -> None:
        """Update the descriptive label (for localization)."""
        self._label.setText(label)
