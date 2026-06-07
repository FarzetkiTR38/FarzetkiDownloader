"""
Download Card Widget
====================
A card that displays a single download's progress, title, status,
and action buttons (pause, resume, cancel, retry).
"""

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
    QSizePolicy,
)


class DownloadCard(QFrame):
    """
    Download progress card widget.

    Shows title, provider, progress bar, speed, ETA,
    and action buttons.

    Signals:
        pause_clicked(download_id)
        resume_clicked(download_id)
        cancel_clicked(download_id)
        retry_clicked(download_id)
        remove_clicked(download_id)
    """

    pause_clicked = Signal(str)
    resume_clicked = Signal(str)
    cancel_clicked = Signal(str)
    retry_clicked = Signal(str)
    remove_clicked = Signal(str)

    # Status → (display text, object name for styling)
    STATUS_MAP: dict[str, tuple[str, str]] = {
        "waiting": ("Bekliyor", "status-waiting"),
        "downloading": ("İndiriliyor", "status-downloading"),
        "completed": ("Tamamlandı", "status-completed"),
        "failed": ("Başarısız", "status-failed"),
        "cancelled": ("İptal Edildi", "status-cancelled"),
    }

    def __init__(
        self,
        download_id: str,
        title: str = "",
        provider: str = "",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("download-card")
        self._download_id = download_id
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setMinimumHeight(100)

        self._setup_ui(title, provider)

    def _setup_ui(self, title: str, provider: str) -> None:
        """Build the card layout."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 14, 16, 14)
        main_layout.setSpacing(8)

        # Row 1: Title + Status
        top_row = QHBoxLayout()
        top_row.setSpacing(12)

        # Provider icon
        provider_icons = {"youtube": "🔴", "instagram": "📷", "tiktok": "🎵"}
        icon_text = provider_icons.get(provider.lower(), "🔗")
        icon_label = QLabel(icon_text)
        icon_label.setStyleSheet("font-size: 18px; background: transparent;")
        icon_label.setFixedWidth(28)
        top_row.addWidget(icon_label)

        # Title
        self._title_label = QLabel(title or "İndirme hazırlanıyor...")
        self._title_label.setStyleSheet(
            "font-size: 13px; font-weight: 600; color: #E6EDF3; background: transparent;"
        )
        self._title_label.setWordWrap(True)
        top_row.addWidget(self._title_label, stretch=1)

        # Status badge
        self._status_label = QLabel("Bekliyor")
        self._status_label.setObjectName("status-waiting")
        self._status_label.setFixedWidth(90)
        self._status_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        top_row.addWidget(self._status_label)

        main_layout.addLayout(top_row)

        # Row 2: Progress bar
        self._progress_bar = QProgressBar()
        self._progress_bar.setRange(0, 100)
        self._progress_bar.setValue(0)
        self._progress_bar.setTextVisible(False)
        self._progress_bar.setFixedHeight(6)
        main_layout.addWidget(self._progress_bar)

        # Row 3: Info + Actions
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(12)

        # Speed & ETA
        self._info_label = QLabel("")
        self._info_label.setStyleSheet(
            "font-size: 11px; color: #8B949E; background: transparent;"
        )
        bottom_row.addWidget(self._info_label, stretch=1)

        # Action buttons
        self._btn_pause = QPushButton("⏸")
        self._btn_pause.setToolTip("Duraklat")
        self._btn_pause.setFixedSize(30, 30)
        self._btn_pause.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_pause.clicked.connect(lambda: self.pause_clicked.emit(self._download_id))

        self._btn_resume = QPushButton("▶")
        self._btn_resume.setToolTip("Devam Et")
        self._btn_resume.setFixedSize(30, 30)
        self._btn_resume.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_resume.setVisible(False)
        self._btn_resume.clicked.connect(lambda: self.resume_clicked.emit(self._download_id))

        self._btn_cancel = QPushButton("✕")
        self._btn_cancel.setToolTip("İptal Et")
        self._btn_cancel.setObjectName("danger")
        self._btn_cancel.setFixedSize(30, 30)
        self._btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_cancel.clicked.connect(lambda: self.cancel_clicked.emit(self._download_id))

        self._btn_retry = QPushButton("🔄")
        self._btn_retry.setToolTip("Tekrar Dene")
        self._btn_retry.setFixedSize(30, 30)
        self._btn_retry.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_retry.setVisible(False)
        self._btn_retry.clicked.connect(lambda: self.retry_clicked.emit(self._download_id))

        self._btn_remove = QPushButton("🗑")
        self._btn_remove.setToolTip("Kaldır")
        self._btn_remove.setFixedSize(30, 30)
        self._btn_remove.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_remove.setVisible(False)
        self._btn_remove.clicked.connect(lambda: self.remove_clicked.emit(self._download_id))

        bottom_row.addWidget(self._btn_pause)
        bottom_row.addWidget(self._btn_resume)
        bottom_row.addWidget(self._btn_cancel)
        bottom_row.addWidget(self._btn_retry)
        bottom_row.addWidget(self._btn_remove)

        main_layout.addLayout(bottom_row)

    def update_progress(self, percent: float, speed: str = "", eta: str = "") -> None:
        """Update the progress bar and info text."""
        self._progress_bar.setValue(int(percent))
        parts = []
        if speed:
            parts.append(f"Hız: {speed}")
        if eta:
            parts.append(f"Kalan: {eta}")
        parts.append(f"%{percent:.1f}")
        self._info_label.setText("  •  ".join(parts))

    def update_status(self, status: str) -> None:
        """Update the status badge and show/hide relevant action buttons."""
        text, obj_name = self.STATUS_MAP.get(status, ("Bilinmiyor", "status-waiting"))
        self._status_label.setText(text)
        self._status_label.setObjectName(obj_name)
        self._status_label.setStyleSheet(self._status_label.styleSheet())  # Force re-style

        # Show/hide buttons based on status
        is_downloading = status == "downloading"
        is_waiting = status == "waiting"
        is_finished = status in ("completed", "failed", "cancelled")

        self._btn_pause.setVisible(is_downloading)
        self._btn_resume.setVisible(False)  # TODO: implement pause/resume
        self._btn_cancel.setVisible(is_downloading or is_waiting)
        self._btn_retry.setVisible(status == "failed")
        self._btn_remove.setVisible(is_finished)

    def set_title(self, title: str) -> None:
        """Update the title text."""
        self._title_label.setText(title)

    @property
    def download_id(self) -> str:
        """Return the download ID for this card."""
        return self._download_id
