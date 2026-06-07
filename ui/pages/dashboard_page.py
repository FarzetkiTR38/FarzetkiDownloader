"""
Dashboard Page
==============
Main landing page showing download statistics,
active downloads, and recent activity.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ui.widgets.stat_card import StatCard
from ui.widgets.download_card import DownloadCard


class DashboardPage(QWidget):
    """
    Dashboard page with statistics cards, active downloads,
    and recent activity feed.
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("dashboard-page")

        self._download_cards: dict[str, DownloadCard] = {}
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Build the dashboard layout."""
        # Scroll area for the whole page
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(24)

        # Page title
        title = QLabel("📊  Dashboard")
        title.setObjectName("title")
        layout.addWidget(title)

        subtitle = QLabel("İndirme durumunuzu ve istatistiklerinizi görüntüleyin")
        subtitle.setObjectName("subtitle")
        layout.addWidget(subtitle)

        layout.addSpacing(8)

        # Stats row
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(16)

        self._stat_active = StatCard("⬇️", "0", "Aktif İndirmeler", "#2196F3")
        self._stat_queue = StatCard("⏳", "0", "Kuyrukta", "#D29922")
        self._stat_completed = StatCard("✅", "0", "Tamamlanan", "#3FB950")
        self._stat_failed = StatCard("❌", "0", "Başarısız", "#F85149")

        stats_layout.addWidget(self._stat_active)
        stats_layout.addWidget(self._stat_queue)
        stats_layout.addWidget(self._stat_completed)
        stats_layout.addWidget(self._stat_failed)

        layout.addLayout(stats_layout)

        # Active downloads section
        section_title = QLabel("Aktif İndirmeler")
        section_title.setObjectName("section-title")
        layout.addWidget(section_title)

        self._downloads_container = QVBoxLayout()
        self._downloads_container.setSpacing(8)

        # Placeholder when empty
        self._empty_label = QLabel("📭  Şu anda aktif indirme bulunmuyor")
        self._empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._empty_label.setStyleSheet(
            "color: #484F58; font-size: 14px; padding: 40px; background: transparent;"
        )
        self._downloads_container.addWidget(self._empty_label)

        layout.addLayout(self._downloads_container)

        # Recent activity section
        activity_title = QLabel("Son Aktivite")
        activity_title.setObjectName("section-title")
        layout.addWidget(activity_title)

        self._activity_container = QVBoxLayout()
        self._activity_container.setSpacing(4)

        self._activity_empty = QLabel("📝  Henüz bir aktivite yok")
        self._activity_empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._activity_empty.setStyleSheet(
            "color: #484F58; font-size: 14px; padding: 24px; background: transparent;"
        )
        self._activity_container.addWidget(self._activity_empty)

        layout.addLayout(self._activity_container)
        layout.addStretch()

        scroll.setWidget(content)

        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)

    # ── Public API ──

    def update_stats(
        self,
        active: int = 0,
        queued: int = 0,
        completed: int = 0,
        failed: int = 0,
    ) -> None:
        """Update all stat cards."""
        self._stat_active.set_value(str(active))
        self._stat_queue.set_value(str(queued))
        self._stat_completed.set_value(str(completed))
        self._stat_failed.set_value(str(failed))

    def add_download_card(self, card: DownloadCard) -> None:
        """Add a download card to the active downloads section."""
        self._empty_label.hide()
        self._download_cards[card.download_id] = card
        self._downloads_container.addWidget(card)

    def remove_download_card(self, download_id: str) -> None:
        """Remove a download card by ID."""
        card = self._download_cards.pop(download_id, None)
        if card:
            self._downloads_container.removeWidget(card)
            card.deleteLater()
        if not self._download_cards:
            self._empty_label.show()

    def add_activity(self, text: str) -> None:
        """Add a recent activity entry."""
        self._activity_empty.hide()
        label = QLabel(f"  •  {text}")
        label.setStyleSheet(
            "color: #8B949E; font-size: 12px; padding: 4px 8px; background: transparent;"
        )
        # Keep max 20 entries
        if self._activity_container.count() > 20:
            old = self._activity_container.takeAt(1)
            if old and old.widget():
                old.widget().deleteLater()
        self._activity_container.addWidget(label)
