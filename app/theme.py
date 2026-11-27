DARK_PURPLE_STYLESHEET = """
QWidget {
    background: #121019;
    color: #eeeaf7;
    font-family: 'Noto Sans', 'Arial';
    font-size: 10pt;
}
QMainWindow { background: #121019; }
QWidget#centralWidget { background: #121019; }

QLabel#brandTitle {
    font-size: 22pt;
    font-weight: 850;
    color: #f7f2ff;
    letter-spacing: 1px;
}
QLabel#subtitle {
    color: #aaa2bd;
    font-size: 9pt;
}
QLabel { background: transparent; }

QFrame#panel, QGroupBox {
    background: #1d1a29;
    border: 1px solid #332b46;
    border-radius: 14px;
}

QLineEdit, QComboBox, QSpinBox {
    background: #201d2c;
    color: #f0ebfa;
    border: 1px solid #39314c;
    border-radius: 9px;
    padding: 9px 11px;
    min-height: 20px;
    selection-background-color: #7546bd;
}
QLineEdit::placeholder { color: #817991; }
QLineEdit:focus, QComboBox:focus {
    border: 1px solid #a879ff;
}
QComboBox::drop-down {
    border: 0;
    width: 25px;
}
QComboBox QAbstractItemView {
    background: #211d2e;
    color: #f0ebfa;
    border: 1px solid #51416e;
    selection-background-color: #59358f;
    selection-color: #ffffff;
    outline: 0;
}

QPushButton {
    background: #30283f;
    color: #e9ddff;
    border: 1px solid #44365d;
    border-radius: 9px;
    padding: 9px 14px;
    font-weight: 650;
}
QPushButton:hover {
    background: #3b3050;
    border-color: #72539f;
}
QPushButton:pressed { background: #261f35; }
QPushButton:disabled {
    background: #25212e;
    color: #716a7d;
    border-color: #302a3a;
}
QPushButton#primaryButton {
    background: #7546bd;
    color: #ffffff;
    border: 1px solid #9162db;
}
QPushButton#primaryButton:hover {
    background: #8958d2;
}
QPushButton#playButton {
    background: #8b55d6;
    color: #ffffff;
    border: 1px solid #a777f2;
    border-radius: 18px;
    padding: 10px 24px;
}
QPushButton#playButton:hover { background: #9b68e6; }

QTableWidget {
    background: #191622;
    alternate-background-color: #1e1a29;
    color: #e9e4f2;
    border: 1px solid #332b46;
    border-radius: 11px;
    gridline-color: #2a2437;
    selection-background-color: #49316c;
    selection-color: #ffffff;
    outline: 0;
}
QTableWidget::item {
    padding: 8px;
    border: 0;
}
QTableWidget::item:hover { background: #292239; }
QHeaderView::section {
    background: #211d2e;
    color: #bdb1d2;
    border: 0;
    border-bottom: 1px solid #3b3150;
    padding: 11px 9px;
    font-weight: 750;
}
QTableCornerButton::section {
    background: #211d2e;
    border: 0;
}
QScrollBar:vertical {
    background: #17141f;
    width: 11px;
    margin: 3px;
    border-radius: 5px;
}
QScrollBar::handle:vertical {
    background: #514168;
    min-height: 25px;
    border-radius: 5px;
}
QScrollBar::handle:vertical:hover { background: #7657a0; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }

QStatusBar {
    color: #aaa2bd;
    background: #15121d;
    border-top: 1px solid #2b2438;
}
QSlider::groove:horizontal {
    height: 6px;
    background: #393047;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #a879ff;
    border: 2px solid #d1b5ff;
    width: 14px;
    margin: -6px 0;
    border-radius: 8px;
}
QSlider::handle:horizontal:hover { background: #c09bff; }

QToolTip {
    background: #282136;
    color: #f7f2ff;
    border: 1px solid #574272;
    padding: 6px;
}
QMenu {
    background: #211d2e;
    color: #eeeaf7;
    border: 1px solid #49395f;
    padding: 5px;
}
QMenu::item { padding: 7px 24px 7px 12px; border-radius: 5px; }
QMenu::item:selected { background: #513477; }
QMenu::separator { height: 1px; background: #3b3150; margin: 5px 8px; }
"""

# Keep the old constant name as an alias so any existing imports remain compatible.
LIGHT_STYLESHEET = DARK_PURPLE_STYLESHEET
