"""
Dark Blue Theme
===============
Production-grade QSS stylesheet for a modern dark blue UI.

Color Palette:
    Background:     #0D1117  (deep navy)
    Surface:        #161B22  (card background)
    Surface Hover:  #1C2333  (hover state)
    Border:         #30363D  (subtle borders)
    Accent:         #2196F3  (primary blue)
    Accent Hover:   #1E88E5  (darker blue)
    Accent Light:   #64B5F6  (lighter blue)
    Text Primary:   #E6EDF3  (white-ish)
    Text Secondary: #8B949E  (muted)
    Success:        #3FB950  (green)
    Warning:        #D29922  (amber)
    Danger:         #F85149  (red)
    Info:           #58A6FF  (sky blue)
"""


def get_stylesheet() -> str:
    """Return the complete dark blue QSS stylesheet."""
    return """
    /* ═══════════════════════════════════════════════════════════
       GLOBAL RESET & BASE
       ═══════════════════════════════════════════════════════════ */

    * {
        margin: 0;
        padding: 0;
        font-family: "Segoe UI", "Helvetica Neue", sans-serif;
    }

    QWidget {
        background-color: #0D1117;
        color: #E6EDF3;
        font-size: 13px;
    }

    QMainWindow {
        background-color: #0D1117;
    }

    /* ═══════════════════════════════════════════════════════════
       SCROLLBAR
       ═══════════════════════════════════════════════════════════ */

    QScrollBar:vertical {
        background: #0D1117;
        width: 8px;
        border-radius: 4px;
        margin: 0;
    }

    QScrollBar::handle:vertical {
        background: #30363D;
        min-height: 40px;
        border-radius: 4px;
    }

    QScrollBar::handle:vertical:hover {
        background: #484F58;
    }

    QScrollBar::add-line:vertical,
    QScrollBar::sub-line:vertical {
        height: 0;
    }

    QScrollBar:horizontal {
        background: #0D1117;
        height: 8px;
        border-radius: 4px;
        margin: 0;
    }

    QScrollBar::handle:horizontal {
        background: #30363D;
        min-width: 40px;
        border-radius: 4px;
    }

    QScrollBar::handle:horizontal:hover {
        background: #484F58;
    }

    QScrollBar::add-line:horizontal,
    QScrollBar::sub-line:horizontal {
        width: 0;
    }

    /* ═══════════════════════════════════════════════════════════
       LABELS
       ═══════════════════════════════════════════════════════════ */

    QLabel {
        background: transparent;
        color: #E6EDF3;
        padding: 0;
    }

    QLabel#title {
        font-size: 22px;
        font-weight: bold;
        color: #E6EDF3;
    }

    QLabel#subtitle {
        font-size: 14px;
        color: #8B949E;
    }

    QLabel#section-title {
        font-size: 16px;
        font-weight: 600;
        color: #E6EDF3;
        padding: 4px 0;
    }

    QLabel#stat-value {
        font-size: 28px;
        font-weight: bold;
        color: #2196F3;
    }

    QLabel#stat-label {
        font-size: 12px;
        color: #8B949E;
    }

    /* ═══════════════════════════════════════════════════════════
       BUTTONS
       ═══════════════════════════════════════════════════════════ */

    QPushButton {
        background-color: #21262D;
        color: #E6EDF3;
        border: 1px solid #30363D;
        border-radius: 8px;
        padding: 8px 20px;
        font-size: 13px;
        font-weight: 500;
        min-height: 20px;
    }

    QPushButton:hover {
        background-color: #30363D;
        border-color: #484F58;
    }

    QPushButton:pressed {
        background-color: #1C2333;
    }

    QPushButton:disabled {
        background-color: #161B22;
        color: #484F58;
        border-color: #21262D;
    }

    QPushButton#primary {
        background-color: #2196F3;
        color: #FFFFFF;
        border: none;
        font-weight: 600;
    }

    QPushButton#primary:hover {
        background-color: #1E88E5;
    }

    QPushButton#primary:pressed {
        background-color: #1976D2;
    }

    QPushButton#primary:disabled {
        background-color: #1565C0;
        color: #90CAF9;
    }

    QPushButton#danger {
        background-color: #DA3633;
        color: #FFFFFF;
        border: none;
    }

    QPushButton#danger:hover {
        background-color: #F85149;
    }

    QPushButton#success {
        background-color: #238636;
        color: #FFFFFF;
        border: none;
    }

    QPushButton#success:hover {
        background-color: #2EA043;
    }

    /* Sidebar nav button */
    QPushButton#nav-button {
        background: transparent;
        color: #8B949E;
        border: none;
        border-radius: 10px;
        padding: 12px 16px;
        text-align: left;
        font-size: 13px;
        font-weight: 500;
    }

    QPushButton#nav-button:hover {
        background-color: #161B22;
        color: #E6EDF3;
    }

    QPushButton#nav-button:checked {
        background-color: #1C2333;
        color: #2196F3;
        font-weight: 600;
    }

    /* ═══════════════════════════════════════════════════════════
       LINE EDIT / TEXT INPUTS
       ═══════════════════════════════════════════════════════════ */

    QLineEdit {
        background-color: #161B22;
        color: #E6EDF3;
        border: 1px solid #30363D;
        border-radius: 8px;
        padding: 10px 14px;
        font-size: 13px;
        selection-background-color: #2196F3;
        selection-color: #FFFFFF;
    }

    QLineEdit:focus {
        border-color: #2196F3;
    }

    QLineEdit:disabled {
        background-color: #0D1117;
        color: #484F58;
    }

    QLineEdit::placeholder {
        color: #484F58;
    }

    QTextEdit {
        background-color: #161B22;
        color: #E6EDF3;
        border: 1px solid #30363D;
        border-radius: 8px;
        padding: 10px;
        font-size: 13px;
        selection-background-color: #2196F3;
    }

    QTextEdit:focus {
        border-color: #2196F3;
    }

    QPlainTextEdit {
        background-color: #161B22;
        color: #E6EDF3;
        border: 1px solid #30363D;
        border-radius: 8px;
        padding: 10px;
        font-size: 13px;
    }

    QPlainTextEdit:focus {
        border-color: #2196F3;
    }

    /* ═══════════════════════════════════════════════════════════
       COMBO BOX
       ═══════════════════════════════════════════════════════════ */

    QComboBox {
        background-color: #161B22;
        color: #E6EDF3;
        border: 1px solid #30363D;
        border-radius: 8px;
        padding: 8px 14px;
        font-size: 13px;
        min-width: 120px;
    }

    QComboBox:hover {
        border-color: #484F58;
    }

    QComboBox:focus {
        border-color: #2196F3;
    }

    QComboBox::drop-down {
        border: none;
        width: 30px;
    }

    QComboBox::down-arrow {
        image: none;
        border: none;
        width: 0;
        height: 0;
        border-left: 5px solid transparent;
        border-right: 5px solid transparent;
        border-top: 6px solid #8B949E;
        margin-right: 8px;
    }

    QComboBox QAbstractItemView {
        background-color: #161B22;
        color: #E6EDF3;
        border: 1px solid #30363D;
        border-radius: 8px;
        padding: 4px;
        selection-background-color: #1C2333;
        selection-color: #2196F3;
        outline: none;
    }

    QComboBox QAbstractItemView::item {
        padding: 8px 12px;
        border-radius: 4px;
        min-height: 24px;
    }

    QComboBox QAbstractItemView::item:hover {
        background-color: #1C2333;
    }

    /* ═══════════════════════════════════════════════════════════
       PROGRESS BAR
       ═══════════════════════════════════════════════════════════ */

    QProgressBar {
        background-color: #21262D;
        border: none;
        border-radius: 5px;
        text-align: center;
        color: #E6EDF3;
        font-size: 11px;
        min-height: 10px;
        max-height: 10px;
    }

    QProgressBar::chunk {
        background: qlineargradient(
            x1: 0, y1: 0, x2: 1, y2: 0,
            stop: 0 #1976D2,
            stop: 1 #2196F3
        );
        border-radius: 5px;
    }

    /* ═══════════════════════════════════════════════════════════
       TABLE / TREE / LIST VIEWS
       ═══════════════════════════════════════════════════════════ */

    QTableWidget, QTableView {
        background-color: #0D1117;
        alternate-background-color: #161B22;
        color: #E6EDF3;
        border: 1px solid #30363D;
        border-radius: 8px;
        gridline-color: #21262D;
        selection-background-color: #1C2333;
        selection-color: #E6EDF3;
        outline: none;
    }

    QTableWidget::item, QTableView::item {
        padding: 8px 12px;
        border: none;
    }

    QTableWidget::item:hover, QTableView::item:hover {
        background-color: #161B22;
    }

    QTableWidget::item:selected, QTableView::item:selected {
        background-color: #1C2333;
        color: #2196F3;
    }

    QHeaderView::section {
        background-color: #161B22;
        color: #8B949E;
        border: none;
        border-bottom: 1px solid #30363D;
        padding: 10px 12px;
        font-size: 12px;
        font-weight: 600;
        text-transform: uppercase;
    }

    QHeaderView::section:hover {
        color: #E6EDF3;
    }

    /* ═══════════════════════════════════════════════════════════
       TAB WIDGET
       ═══════════════════════════════════════════════════════════ */

    QTabWidget::pane {
        background-color: #0D1117;
        border: 1px solid #30363D;
        border-radius: 8px;
        padding: 8px;
    }

    QTabBar::tab {
        background-color: #161B22;
        color: #8B949E;
        border: none;
        padding: 10px 20px;
        margin-right: 2px;
        border-top-left-radius: 8px;
        border-top-right-radius: 8px;
        font-weight: 500;
    }

    QTabBar::tab:hover {
        background-color: #1C2333;
        color: #E6EDF3;
    }

    QTabBar::tab:selected {
        background-color: #0D1117;
        color: #2196F3;
        font-weight: 600;
    }

    /* ═══════════════════════════════════════════════════════════
       CHECKBOX & RADIO
       ═══════════════════════════════════════════════════════════ */

    QCheckBox {
        color: #E6EDF3;
        spacing: 8px;
        background: transparent;
    }

    QCheckBox::indicator {
        width: 18px;
        height: 18px;
        border-radius: 4px;
        border: 2px solid #30363D;
        background-color: #161B22;
    }

    QCheckBox::indicator:hover {
        border-color: #2196F3;
    }

    QCheckBox::indicator:checked {
        background-color: #2196F3;
        border-color: #2196F3;
    }

    QRadioButton {
        color: #E6EDF3;
        spacing: 8px;
        background: transparent;
    }

    QRadioButton::indicator {
        width: 18px;
        height: 18px;
        border-radius: 9px;
        border: 2px solid #30363D;
        background-color: #161B22;
    }

    QRadioButton::indicator:hover {
        border-color: #2196F3;
    }

    QRadioButton::indicator:checked {
        background-color: #2196F3;
        border-color: #2196F3;
    }

    /* ═══════════════════════════════════════════════════════════
       SPIN BOX
       ═══════════════════════════════════════════════════════════ */

    QSpinBox {
        background-color: #161B22;
        color: #E6EDF3;
        border: 1px solid #30363D;
        border-radius: 8px;
        padding: 8px 12px;
        font-size: 13px;
    }

    QSpinBox:focus {
        border-color: #2196F3;
    }

    QSpinBox::up-button, QSpinBox::down-button {
        background: transparent;
        border: none;
        width: 20px;
    }

    /* ═══════════════════════════════════════════════════════════
       TOOLTIP
       ═══════════════════════════════════════════════════════════ */

    QToolTip {
        background-color: #1C2333;
        color: #E6EDF3;
        border: 1px solid #30363D;
        border-radius: 6px;
        padding: 6px 10px;
        font-size: 12px;
    }

    /* ═══════════════════════════════════════════════════════════
       GROUP BOX
       ═══════════════════════════════════════════════════════════ */

    QGroupBox {
        background-color: #161B22;
        border: 1px solid #30363D;
        border-radius: 10px;
        margin-top: 16px;
        padding: 20px 16px 16px 16px;
        font-size: 13px;
        font-weight: 600;
        color: #E6EDF3;
    }

    QGroupBox::title {
        subcontrol-origin: margin;
        subcontrol-position: top left;
        padding: 4px 12px;
        background-color: #161B22;
        border-radius: 6px;
        color: #2196F3;
        left: 16px;
    }

    /* ═══════════════════════════════════════════════════════════
       FRAME — CARD STYLE
       ═══════════════════════════════════════════════════════════ */

    QFrame#card {
        background-color: #161B22;
        border: 1px solid #30363D;
        border-radius: 12px;
        padding: 16px;
    }

    QFrame#card:hover {
        border-color: #484F58;
    }

    QFrame#stat-card {
        background-color: #161B22;
        border: 1px solid #30363D;
        border-radius: 12px;
        padding: 20px;
    }

    QFrame#sidebar {
        background-color: #0D1117;
        border-right: 1px solid #21262D;
    }

    QFrame#separator {
        background-color: #21262D;
        max-height: 1px;
    }

    QFrame#drop-zone {
        background-color: #161B22;
        border: 2px dashed #30363D;
        border-radius: 12px;
        padding: 40px;
    }

    QFrame#drop-zone:hover {
        border-color: #2196F3;
        background-color: #0D1117;
    }

    /* ═══════════════════════════════════════════════════════════
       DIALOG
       ═══════════════════════════════════════════════════════════ */

    QDialog {
        background-color: #161B22;
        border-radius: 12px;
    }

    /* ═══════════════════════════════════════════════════════════
       MENU
       ═══════════════════════════════════════════════════════════ */

    QMenu {
        background-color: #161B22;
        color: #E6EDF3;
        border: 1px solid #30363D;
        border-radius: 8px;
        padding: 4px;
    }

    QMenu::item {
        padding: 8px 24px;
        border-radius: 4px;
    }

    QMenu::item:selected {
        background-color: #1C2333;
        color: #2196F3;
    }

    QMenu::separator {
        height: 1px;
        background: #21262D;
        margin: 4px 8px;
    }

    /* ═══════════════════════════════════════════════════════════
       STATUS BAR
       ═══════════════════════════════════════════════════════════ */

    QStatusBar {
        background-color: #161B22;
        color: #8B949E;
        border-top: 1px solid #21262D;
        font-size: 12px;
        padding: 4px 12px;
    }

    /* ═══════════════════════════════════════════════════════════
       SPECIAL CLASSES (CUSTOM WIDGETS)
       ═══════════════════════════════════════════════════════════ */

    /* Download card */
    QFrame#download-card {
        background-color: #161B22;
        border: 1px solid #30363D;
        border-radius: 10px;
        padding: 14px;
    }

    QFrame#download-card:hover {
        border-color: #2196F3;
    }

    /* URL input with icon */
    QFrame#url-input-frame {
        background-color: #161B22;
        border: 2px solid #30363D;
        border-radius: 10px;
        padding: 4px;
    }

    QFrame#url-input-frame:focus-within {
        border-color: #2196F3;
    }

    /* Preview thumbnail */
    QLabel#thumbnail {
        background-color: #21262D;
        border-radius: 8px;
        padding: 0;
    }

    /* Status badges */
    QLabel#status-waiting {
        color: #D29922;
        font-weight: 600;
        font-size: 12px;
    }

    QLabel#status-downloading {
        color: #2196F3;
        font-weight: 600;
        font-size: 12px;
    }

    QLabel#status-completed {
        color: #3FB950;
        font-weight: 600;
        font-size: 12px;
    }

    QLabel#status-failed {
        color: #F85149;
        font-weight: 600;
        font-size: 12px;
    }

    QLabel#status-cancelled {
        color: #8B949E;
        font-weight: 600;
        font-size: 12px;
    }
    """
