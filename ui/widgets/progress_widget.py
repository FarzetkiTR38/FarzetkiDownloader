"""
Progress Widget
===============
Animated progress indicator with percentage display.
Supports both determinate and indeterminate modes.
"""

from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, Property
from PySide6.QtGui import QPainter, QColor, QPen, QConicalGradient
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel


class CircularProgress(QWidget):
    """
    Circular progress indicator with smooth animation.

    Supports:
        - Determinate mode (0-100%)
        - Smooth value transitions
        - Customizable colors and size
    """

    def __init__(
        self,
        size: int = 80,
        line_width: int = 6,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setFixedSize(size, size)

        self._value: float = 0.0
        self._max_value: float = 100.0
        self._line_width = line_width
        self._color = QColor("#2196F3")
        self._bg_color = QColor("#21262D")

        # Animation
        self._animation = QPropertyAnimation(self, b"progress_value")
        self._animation.setDuration(300)
        self._animation.setEasingCurve(QEasingCurve.Type.OutCubic)

    def _get_progress_value(self) -> float:
        return self._value

    def _set_progress_value(self, value: float) -> None:
        self._value = value
        self.update()

    progress_value = Property(float, _get_progress_value, _set_progress_value)

    def set_value(self, value: float) -> None:
        """Set progress value with animation."""
        self._animation.stop()
        self._animation.setStartValue(self._value)
        self._animation.setEndValue(min(value, self._max_value))
        self._animation.start()

    def paintEvent(self, event) -> None:
        """Custom paint for circular progress."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Calculate dimensions
        margin = self._line_width
        rect = self.rect().adjusted(margin, margin, -margin, -margin)

        # Draw background circle
        bg_pen = QPen(self._bg_color, self._line_width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        painter.setPen(bg_pen)
        painter.drawArc(rect, 0, 360 * 16)

        # Draw progress arc
        if self._value > 0:
            progress_pen = QPen(self._color, self._line_width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
            painter.setPen(progress_pen)
            span_angle = int(-self._value / self._max_value * 360 * 16)
            painter.drawArc(rect, 90 * 16, span_angle)

        # Draw percentage text
        painter.setPen(QColor("#E6EDF3"))
        font = painter.font()
        font.setPixelSize(int(self.width() * 0.22))
        font.setBold(True)
        painter.setFont(font)
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, f"{int(self._value)}%")

        painter.end()


class ProgressWidget(QWidget):
    """
    Composite progress widget with circular indicator and status label.
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setStyleSheet("background: transparent;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._progress = CircularProgress(size=80, line_width=6)
        layout.addWidget(self._progress, alignment=Qt.AlignmentFlag.AlignCenter)

        self._label = QLabel("")
        self._label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._label.setStyleSheet(
            "font-size: 12px; color: #8B949E; background: transparent;"
        )
        layout.addWidget(self._label)

    def set_value(self, value: float) -> None:
        """Set progress value (0-100)."""
        self._progress.set_value(value)

    def set_label(self, text: str) -> None:
        """Set the status label text."""
        self._label.setText(text)
