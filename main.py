import sys
from PyQt6.QtWidgets import QApplication
from gui import PRMSMainWindow
from styles import CLINICAL_TEAL_QSS


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Electronic Health Records Management System")
    app.setApplicationDisplayName("Electronic Health Records Management System")
    app.setStyleSheet(CLINICAL_TEAL_QSS)
    window = PRMSMainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
