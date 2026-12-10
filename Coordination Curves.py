#!/usr/bin/env python3
"""
Coordination Curves - Main Application
Refactored with modular class organization.

This file serves as the main launcher and backward compatibility layer.
All classes have been extracted into separate modules:
  - custom_log_ticker.py
  - dialogs/
  - widgets/
  - main_window.py (contains LogLogPlotter)
"""
import sys
from PyQt5.QtWidgets import QApplication

# Import and re-export all classes for backward compatibility
from custom_log_ticker import CustomLogTicker
from dialogs import (
    FormatDialog,
    SaveViewDialog,
    RecallViewDialog,
    ReportOptionsDialog,
    CurveFormatDialog,
    AddDeviceDialog,
    AddCurveDialog,
    CustomLineDialog,
    LineDialog,
    EditCustomCurveDialog,
    CreateChildCurveDialog,
    EditCurveDialog,
    EditTransformerDamageCurveDialog,
    EditLineCurveDialog,
    FindIntersectionsDialog,
    TimeDifferenceDialog,
)
from widgets import CurvesListWidget
from main_window import LogLogPlotter

# Re-export for backward compatibility
__all__ = [
    'CustomLogTicker',
    'FormatDialog',
    'SaveViewDialog',
    'RecallViewDialog',
    'ReportOptionsDialog',
    'CurveFormatDialog',
    'AddDeviceDialog',
    'AddCurveDialog',
    'CustomLineDialog',
    'LineDialog',
    'EditCustomCurveDialog',
    'CreateChildCurveDialog',
    'EditCurveDialog',
    'EditTransformerDamageCurveDialog',
    'EditLineCurveDialog',
    'FindIntersectionsDialog',
    'TimeDifferenceDialog',
    'CurvesListWidget',
    'LogLogPlotter',
]

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LogLogPlotter()
    sys.exit(app.exec_())
