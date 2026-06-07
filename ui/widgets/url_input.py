"""
URL Input Widget
================
A styled URL input field with validation indicator
and provider detection icon.
"""

from PySide6.QtCore import Signal, Qt, QTimer
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QWidget,
)


class URLInput(QFrame):
    """
    Styled URL input with real-time validation feedback.

    Shows a colored indicator and provider icon based on the URL.

    Signals:
        url_changed(str): Emitted when URL text changes (debounced).
        url_submitted(str): Emitted when Enter is pressed.
    """

    url_changed = Signal(str)
    url_submitted = Signal(str)

    PROVIDER_ICONS: dict[str, str] = {
        "youtube": "🔴",
        "instagram": "📷",
        "tiktok": "🎵",
        "unknown": "🔗",
    }

    def __init__(
        self,
        placeholder: str = "Video URL'sini yapıştırın...",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("url-input-frame")

        self._debounce_timer = QTimer(self)
        self._debounce_timer.setSingleShot(True)
        self._debounce_timer.setInterval(400)
        self._debounce_timer.timeout.connect(self._emit_url_changed)

        self._setup_ui(placeholder)

    def _setup_ui(self, placeholder: str) -> None:
        """Build the URL input layout."""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 4, 12, 4)
        layout.setSpacing(10)

        # Provider icon
        self._icon_label = QLabel("🔗")
        self._icon_label.setStyleSheet(
            "font-size: 20px; background: transparent; padding: 0;"
        )
        self._icon_label.setFixedWidth(28)
        self._icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._icon_label)

        # Input field
        self._input = QLineEdit()
        self._input.setPlaceholderText(placeholder)
        self._input.setStyleSheet(
            "border: none; background: transparent; padding: 8px 0; font-size: 14px;"
        )
        self._input.textChanged.connect(self._on_text_changed)
        self._input.returnPressed.connect(self._on_return_pressed)
        layout.addWidget(self._input, stretch=1)

        # Validation indicator
        self._indicator = QLabel("●")
        self._indicator.setFixedWidth(20)
        self._indicator.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._indicator.setStyleSheet(
            "color: #484F58; font-size: 12px; background: transparent;"
        )
        layout.addWidget(self._indicator)

    def _on_text_changed(self, text: str) -> None:
        """Handle text changes with debouncing."""
        self._debounce_timer.start()
        self._update_provider_icon(text)

    def _on_return_pressed(self) -> None:
        """Handle Enter key press."""
        url = self._input.text().strip()
        if url:
            self.url_submitted.emit(url)

    def _emit_url_changed(self) -> None:
        """Emit debounced URL change."""
        self.url_changed.emit(self._input.text().strip())

    def _update_provider_icon(self, url: str) -> None:
        """Update the provider icon based on URL content."""
        url_lower = url.lower()
        if "youtube.com" in url_lower or "youtu.be" in url_lower:
            provider = "youtube"
        elif "instagram.com" in url_lower:
            provider = "instagram"
        elif "tiktok.com" in url_lower:
            provider = "tiktok"
        else:
            provider = "unknown"

        self._icon_label.setText(self.PROVIDER_ICONS[provider])

    def set_valid(self, valid: bool) -> None:
        """Set the validation indicator color."""
        color = "#3FB950" if valid else "#F85149"
        self._indicator.setStyleSheet(
            f"color: {color}; font-size: 12px; background: transparent;"
        )

    def set_neutral(self) -> None:
        """Reset the validation indicator to neutral."""
        self._indicator.setStyleSheet(
            "color: #484F58; font-size: 12px; background: transparent;"
        )

    def clear(self) -> None:
        """Clear the input field."""
        self._input.clear()
        self.set_neutral()

    def text(self) -> str:
        """Return the current URL text."""
        return self._input.text().strip()

    def set_text(self, text: str) -> None:
        """Set the URL text."""
        self._input.setText(text)

    def set_placeholder(self, text: str) -> None:
        """Update placeholder text (for localization)."""
        self._input.setPlaceholderText(text)

    def set_enabled(self, enabled: bool) -> None:
        """Enable or disable the input."""
        self._input.setEnabled(enabled)
