"""
History Page
============
Download history page with search, filter,
and data management capabilities.
"""

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class HistoryPage(QWidget):
    """
    Download history page.

    Displays a searchable/filterable table of past downloads
    stored in SQLite. Supports clearing history.

    Signals:
        clear_history_requested
        search_changed(str)
        filter_changed(str)
    """

    clear_history_requested = Signal()
    search_changed = Signal(str)
    filter_changed = Signal(str)

    COLUMNS = ["Tarih", "Başlık", "URL", "Format", "Durum", "Kayıt Yeri"]

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("history-page")
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Build the history page layout."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(20)

        # Title row
        title_row = QHBoxLayout()
        title = QLabel("📜  Geçmiş")
        title.setObjectName("title")
        title_row.addWidget(title)
        title_row.addStretch()

        self._btn_clear = QPushButton("🗑  Geçmişi Temizle")
        self._btn_clear.setObjectName("danger")
        self._btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_clear.clicked.connect(self.clear_history_requested.emit)
        title_row.addWidget(self._btn_clear)

        layout.addLayout(title_row)

        subtitle = QLabel("Tüm indirme geçmişinizi görüntüleyin ve yönetin")
        subtitle.setObjectName("subtitle")
        layout.addWidget(subtitle)

        # Search & Filter row
        controls = QHBoxLayout()
        controls.setSpacing(12)

        # Search
        self._search_input = QLineEdit()
        self._search_input.setPlaceholderText("🔍  Ara...")
        self._search_input.textChanged.connect(self.search_changed.emit)
        self._search_input.setFixedWidth(300)
        controls.addWidget(self._search_input)

        # Filter by status
        filter_label = QLabel("Durum:")
        filter_label.setStyleSheet(
            "font-size: 12px; color: #8B949E; background: transparent;"
        )
        controls.addWidget(filter_label)

        self._filter_combo = QComboBox()
        self._filter_combo.addItems(["Tümü", "Tamamlanan", "Başarısız", "İptal Edilen"])
        self._filter_combo.setFixedWidth(140)
        self._filter_combo.currentTextChanged.connect(self.filter_changed.emit)
        controls.addWidget(self._filter_combo)

        controls.addStretch()

        # Count label
        self._count_label = QLabel("0 kayıt")
        self._count_label.setStyleSheet(
            "font-size: 12px; color: #8B949E; background: transparent;"
        )
        controls.addWidget(self._count_label)

        layout.addLayout(controls)

        # Table
        self._table = QTableWidget()
        self._table.setColumnCount(len(self.COLUMNS))
        self._table.setHorizontalHeaderLabels(self.COLUMNS)
        self._table.setAlternatingRowColors(True)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.verticalHeader().setVisible(False)
        self._table.setShowGrid(False)

        # Column sizing
        header = self._table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.resizeSection(0, 150)  # Date
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Title
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.resizeSection(2, 200)  # URL
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        header.resizeSection(3, 70)  # Format
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        header.resizeSection(4, 100)  # Status
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        header.resizeSection(5, 200)  # Save location

        layout.addWidget(self._table, stretch=1)

        # Empty state
        self._empty_label = QLabel("📭  İndirme geçmişi boş")
        self._empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._empty_label.setStyleSheet(
            "color: #484F58; font-size: 14px; padding: 60px; background: transparent;"
        )
        layout.addWidget(self._empty_label)

    # ── Public API ──

    def set_history(self, records: list[dict]) -> None:
        """
        Populate the history table.

        Args:
            records: List of dicts with keys matching COLUMNS.
        """
        self._table.setRowCount(len(records))

        for row, record in enumerate(records):
            self._table.setItem(row, 0, QTableWidgetItem(record.get("date", "")))
            self._table.setItem(row, 1, QTableWidgetItem(record.get("title", "")))

            # Truncate URL for display
            url = record.get("url", "")
            url_display = url[:50] + "..." if len(url) > 50 else url
            url_item = QTableWidgetItem(url_display)
            url_item.setToolTip(url)
            self._table.setItem(row, 2, url_item)

            self._table.setItem(row, 3, QTableWidgetItem(record.get("format", "")))

            status = record.get("status", "")
            status_item = QTableWidgetItem(status)
            status_colors = {
                "completed": "#3FB950",
                "failed": "#F85149",
                "cancelled": "#8B949E",
            }
            color = status_colors.get(status.lower(), "#8B949E")
            status_item.setForeground(Qt.GlobalColor.white)  # Will be overridden
            self._table.setItem(row, 4, status_item)

            path = record.get("file_path", "")
            path_item = QTableWidgetItem(path)
            path_item.setToolTip(path)
            self._table.setItem(row, 5, path_item)

        has_records = len(records) > 0
        self._table.setVisible(has_records)
        self._empty_label.setVisible(not has_records)
        self._count_label.setText(f"{len(records)} kayıt")

    def clear_table(self) -> None:
        """Clear all rows from the table."""
        self._table.setRowCount(0)
        self._table.setVisible(False)
        self._empty_label.setVisible(True)
        self._count_label.setText("0 kayıt")
