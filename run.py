#!/usr/bin/env python3
"""
Coordination Curves - Main Launcher
Refactored version with modular class organization.
"""
import sys
from PyQt5.QtWidgets import QApplication

# Import the main window class
from main_window import LogLogPlotter

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LogLogPlotter()
    sys.exit(app.exec_())
