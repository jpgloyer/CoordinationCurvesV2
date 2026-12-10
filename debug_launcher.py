#!/usr/bin/env python3
"""
Debug launcher for Coordination Curves
Captures errors and prints them to console before GUI starts.
"""
import sys
import traceback
from PyQt5.QtWidgets import QApplication

print("=" * 60)
print("COORDINATION CURVES - DEBUG LAUNCHER")
print("=" * 60)
print()

try:
    print("[1] Importing modules...")
    from main_window import LogLogPlotter
    from custom_log_ticker import CustomLogTicker
    from dialogs import AddCurveDialog
    print("    [OK] All imports successful")
    print()
    
    print("[2] Creating QApplication...")
    app = QApplication(sys.argv)
    print("    [OK] QApplication created")
    print()
    
    print("[3] Creating LogLogPlotter window...")
    window = LogLogPlotter()
    print("    [OK] Window created")
    print()
    
    print("[4] Showing window...")
    window.show()
    print("    [OK] Window shown")
    print()
    
    print("=" * 60)
    print("Application starting successfully!")
    print("=" * 60)
    print()
    
    # Run the event loop
    sys.exit(app.exec_())
    
except Exception as e:
    print()
    print("=" * 60)
    print("ERROR DURING INITIALIZATION")
    print("=" * 60)
    print()
    print(f"Error: {e}")
    print()
    print("Full traceback:")
    traceback.print_exc()
    print()
    sys.exit(1)
