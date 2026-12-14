CLINICAL_TEAL_QSS = """
QMainWindow, QWidget#mainContainer {
    background-color: #F1F6F8;
    color: #203746;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 10pt;
}

QFrame#appHeader {
    background-color: #123B4A;
    border: 1px solid #1B5661;
    border-radius: 14px;
}
QLabel#appMark {
    background-color: #0D9488;
    color: #FFFFFF;
    border: 2px solid #75D5C8;
    border-radius: 22px;
    min-width: 42px;
    max-width: 42px;
    min-height: 42px;
    max-height: 42px;
    font-size: 12pt;
    font-weight: 800;
}
QLabel#appTitle {
    color: #FFFFFF;
    font-size: 14pt;
    font-weight: 700;
}
QLabel#appSubtitle {
    color: #C5DDE2;
    font-size: 9pt;
}
QLabel#connectionBadge {
    background-color: #D7F3E9;
    color: #176B58;
    border-radius: 10px;
    padding: 8px 12px;
    font-size: 8pt;
    font-weight: 700;
}
QLabel#headerDate {
    color: #C5DDE2;
    font-size: 9pt;
}

QFrame#dashboardStatCard {
    background-color: #FFFFFF;
    border: 1px solid #DCE7EA;
    border-radius: 10px;
}
QFrame#dashboardStatCard[accent="0"] { border-left: 4px solid #0D9488; }
QFrame#dashboardStatCard[accent="1"] { border-left: 4px solid #4B83D1; }
QFrame#dashboardStatCard[accent="2"] { border-left: 4px solid #DB9C36; }
QFrame#dashboardStatCard[accent="3"] { border-left: 4px solid #8756B2; }
QFrame#dashboardStatCard[accent="4"] { border-left: 4px solid #D76D5B; }
QLabel#dashboardTitle {
    color: #173C4B;
    font-size: 9pt;
    font-weight: 800;
    letter-spacing: 1px;
}
QLabel#dashboardTotal {
    color: #087E78;
    font-size: 9pt;
    font-weight: 700;
}
QLabel#dashboardCardTitle {
    color: #49616D;
    font-size: 8pt;
    font-weight: 700;
}
QLabel#dashboardCardDetail {
    color: #72858E;
    font-size: 8pt;
}
QLabel#statValue {
    color: #173C4B;
    font-size: 16pt;
    font-weight: 700;
}
QLabel#statLabel {
    color: #49616D;
    font-size: 8pt;
    font-weight: 700;
}
QTabWidget::pane {
    background-color: #FFFFFF;
    border: 1px solid #D8E4E8;
    border-radius: 10px;
    top: -1px;
}
QTabBar::tab {
    background-color: #E5EEF1;
    color: #4B6571;
    border: 1px solid #D8E4E8;
    border-bottom: none;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    padding: 10px 17px;
    margin-right: 4px;
    font-weight: 600;
}
QTabBar::tab:selected {
    background-color: #FFFFFF;
    color: #087E78;
    border-color: #D8E4E8;
}
QTabBar::tab:hover:!selected {
    background-color: #F5FAFB;
    color: #123B4A;
}

QGroupBox {
    background-color: #FFFFFF;
    border: 1px solid #DFE8EB;
    border-radius: 9px;
    margin-top: 10px;
    padding: 8px 10px 6px;
    font-weight: 700;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 5px;
    color: #315765;
}
QLabel#sectionTitle {
    color: #173C4B;
    font-size: 12pt;
    font-weight: 700;
}
QLabel#sectionSubtitle {
    color: #72858E;
    font-size: 9pt;
}

QLineEdit, QComboBox, QSpinBox {
    background-color: #FFFFFF;
    color: #203746;
    border: 1px solid #CAD9DE;
    border-radius: 6px;
    padding: 7px 9px;
    min-height: 20px;
    selection-background-color: #0B817B;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
    border: 1px solid #0B817B;
}
QLineEdit#tableSearch {
    min-width: 220px;
    background-color: #F8FBFC;
}

QPushButton {
    background-color: #EAF1F3;
    color: #315765;
    border: 1px solid #D5E1E5;
    border-radius: 6px;
    padding: 9px 15px;
    min-height: 18px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #DDE9EC;
}
QPushButton#primaryButton {
    background-color: #0D8B82;
    color: #FFFFFF;
    border-color: #0D8B82;
}
QPushButton#primaryButton:hover {
    background-color: #08756E;
}
QPushButton#dangerButton {
    background-color: #FFF1F0;
    color: #B42318;
    border-color: #F0C3BE;
}
QPushButton#dangerButton:hover {
    background-color: #FFE3E0;
}

QTableWidget {
    background-color: #FFFFFF;
    alternate-background-color: #F5F9FA;
    color: #263D49;
    border: 1px solid #DFE8EB;
    border-radius: 8px;
    gridline-color: #EDF2F3;
    selection-background-color: #D8F1ED;
    selection-color: #173C43;
}
QHeaderView::section {
    background-color: #EAF1F3;
    color: #405B67;
    border: none;
    border-bottom: 1px solid #D5E1E5;
    padding: 10px 8px;
    font-weight: 700;
}
QTableCornerButton::section {
    background-color: #EAF1F3;
    border: none;
}
QScrollBar:vertical {
    background-color: #F1F6F8;
    width: 10px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background-color: #B8CED3;
    border-radius: 5px;
    min-height: 24px;
}
QScrollBar:horizontal {
    background-color: #F1F6F8;
    height: 10px;
    margin: 0;
}
QScrollBar::handle:horizontal {
    background-color: #B8CED3;
    border-radius: 5px;
    min-width: 24px;
}
QScrollBar::add-line, QScrollBar::sub-line {
    width: 0;
    height: 0;
}

QLabel#privacyNote {
    color: #647887;
    padding: 6px 2px;
    font-size: 9pt;
}
"""
