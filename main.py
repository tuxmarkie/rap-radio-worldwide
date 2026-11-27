#!/usr/bin/env python3
"""Rap Radio Worldwide — native PySide6 desktop application."""
import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from app.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Rap Radio Worldwide")
    app.setWindowIcon(QIcon(str(Path(__file__).resolve().parent / "assets" / "rap-radio-worldwide-icon.png")))
    app.setApplicationDisplayName("Rap Radio Worldwide")
    app.setOrganizationName("RapRadioWorldwide")
    app.setDesktopFileName("rap-radio-worldwide")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
