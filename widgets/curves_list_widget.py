from PyQt5.QtWidgets import QListWidget
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QKeySequence


class CurvesListWidget(QListWidget):
    """Custom QListWidget with keyboard commands for curve objects."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent
    
    def keyPressEvent(self, event):
        """Handle curve editing, deletion, clipboard, and analysis shortcuts."""
        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            event.accept()
            current_row = self.currentRow()
            if current_row >= 0:
                self.main_window.edit_selected_curve()
        elif event.key() == Qt.Key_Delete:
            event.accept()
            self.main_window.delete_selected_curve()
        elif event.matches(QKeySequence.Copy):  # Ctrl+C
            event.accept()
            self.main_window.copy_selected_curve()
        elif event.matches(QKeySequence.Paste):  # Ctrl+V
            event.accept()
            self.main_window.paste_curve()
        elif event.key() == Qt.Key_T and event.modifiers() & Qt.ControlModifier:  # Ctrl+T
            event.accept()
            self.main_window.open_time_difference_dialog()
        elif event.key() == Qt.Key_I and event.modifiers() & Qt.ControlModifier:  # Ctrl+I
            event.accept()
            self.main_window.find_curve_intersections()
        else:
            super().keyPressEvent(event)
