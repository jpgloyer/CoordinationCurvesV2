from PyQt5.QtWidgets import QListWidget, QListWidgetItem, QMenu, QInputDialog, QMessageBox
from PyQt5.QtCore import Qt, QEvent
from PyQt5.QtGui import QCursor


class CurvesListWidget(QListWidget):
    """Custom QListWidget that toggles curve visibility with Space key and opens edit with Enter"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent
    
    def keyPressEvent(self, event):
        """Handle keyboard events: Space=toggle, Enter=edit, Delete=delete, Ctrl+C=copy, Ctrl+V=paste, Ctrl+T=time diff, Ctrl+I=intersections"""
        if event.key() == Qt.Key_Space:
            event.accept()
            current_row = self.currentRow()
            if current_row >= 0 and current_row < len(self.main_window.curves_data):
                # Toggle the enabled state
                is_enabled = self.main_window.curves_data[current_row]['style'].get('enabled', True)
                self.main_window.curves_data[current_row]['style']['enabled'] = not is_enabled
                
                # Update the checkbox visual state
                item = self.item(current_row)
                widget = self.itemWidget(item)
                if widget and hasattr(widget, 'layout'):
                    # Find the checkbox in the widget
                    for i in range(widget.layout().count()):
                        w = widget.layout().itemAt(i).widget()
                        if isinstance(w, QCheckBox):
                            w.setChecked(not is_enabled)
                            break
                
                # Redraw plot
                self.main_window.update_plot()
        elif event.key() in (Qt.Key_Return, Qt.Key_Enter):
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
