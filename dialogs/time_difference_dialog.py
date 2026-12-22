from PyQt5.QtWidgets import QDialog, QFormLayout, QLineEdit, QSpinBox, QPushButton, QMessageBox, QVBoxLayout, QLabel, QTextEdit, QComboBox, QDoubleSpinBox, QHBoxLayout
from PyQt5.QtCore import Qt
import numpy as np
import math


class TimeDifferenceDialog(QDialog):
    """Dialog to calculate the difference in y-values between two curves at a given x-value"""
    def __init__(self, curves_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Time Difference Analysis")
        self.setGeometry(200, 200, 400, 300)
        
        self.curves_data = curves_data
        self.parent_window = parent
        self.result = None
        
        # Track selected curves and click state
        self.selected_curve_indices = []  # [curve1_idx] or [curve1_idx, curve2_idx]
        self.click_handler_id = None
        self.motion_handler_id = None  # For tracking mouse motion
        self.valid_curve_indices = []  # Indices of curves available for selection
        self.pick_x_mode = False  # Flag for "pick X value" mode
        self.cursor_line = None  # Matplotlib line object for cursor
        self.last_cursor_x = None  # Track last X position to avoid redundant updates
        self._build_valid_curve_list()
        
        layout = QFormLayout()
        
        # Instructions for click-based selection
        instructions = QLabel("Click on curves in the plot to select them.\nCurve 1 first, then Curve 2.")
        instructions.setStyleSheet("color: #0066cc; font-style: italic;")
        self.instructions = instructions
        layout.addRow(instructions)
        
        # Curve 1 selection - starts blank, updated by clicks
        self.curve1_combo = QComboBox()
        self.curve1_combo.setEnabled(False)  # Disabled while clicking
        layout.addRow("Curve 1:", self.curve1_combo)
        
        # Curve 2 selection - starts blank, updated by clicks
        self.curve2_combo = QComboBox()
        self.curve2_combo.setEnabled(False)  # Disabled while clicking
        layout.addRow("Curve 2:", self.curve2_combo)
        
        # X value input
        self.x_value = QDoubleSpinBox()
        self.x_value.setDecimals(6)
        self.x_value.setRange(1e-12, 1e12)
        self.x_value.setValue(100)
        layout.addRow("X Value (Current A):", self.x_value)
        
        # Result display (read-only)
        self.result_text = QLineEdit()
        self.result_text.setReadOnly(True)
        layout.addRow("Y Difference (Absolute):", self.result_text)
        
        # Buttons
        button_layout = QHBoxLayout()
        calculate_btn = QPushButton("Calculate")
        calculate_btn.clicked.connect(self.calculate_difference)
        
        self.add_line_btn = QPushButton("Add Vertical Line")
        self.add_line_btn.clicked.connect(self.add_vertical_line)
        self.add_line_btn.setEnabled(False)
        
        reset_btn = QPushButton("Reset")
        reset_btn.clicked.connect(self.reset_selection)
        
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.on_close)
        
        button_layout.addWidget(calculate_btn)
        button_layout.addWidget(self.add_line_btn)
        button_layout.addWidget(reset_btn)
        button_layout.addWidget(close_btn)
        
        layout.addRow(button_layout)
        self.setLayout(layout)
        close_btn.setFocus()  # Set default focus to Close button
        
        # Connect to plot clicks when dialog opens
        self.connect_plot_clicks()
    
    def _build_valid_curve_list(self):
        """Build list of valid curve indices (exclude separators and vertical lines)"""
        self.valid_curve_indices = []
        for i, curve_data in enumerate(self.curves_data):
            style = curve_data.get('style', {})
            params = curve_data.get('params', {})
            # Skip separators
            if style.get('is_separator', False):
                continue
            # Skip vertical lines (but allow horizontal lines)
            if style.get('is_line', False) and params.get('orientation') == 'vertical':
                continue
            if style.get('enabled', True):
                self.valid_curve_indices.append(i)
    
    def connect_plot_clicks(self):
        """Connect to plot click events"""
        if self.parent_window and hasattr(self.parent_window, 'canvas'):
            self.click_handler_id = self.parent_window.canvas.mpl_connect(
                'button_press_event', self.on_plot_click
            )
    
    def disconnect_plot_clicks(self):
        """Disconnect from plot click events"""
        if self.parent_window and hasattr(self.parent_window, 'canvas') and self.click_handler_id:
            self.parent_window.canvas.mpl_disconnect(self.click_handler_id)
            self.click_handler_id = None
    
    def on_plot_click(self, event):
        """Handle plot click to select curves"""
        if event.inaxes is None or event.xdata is None or event.ydata is None:
            return
        
        # Find nearest curve to click location
        nearest_curve_idx = self.find_nearest_curve(event.xdata, event.ydata)
        if nearest_curve_idx is None:
            return
        
        # Ignore if same curve clicked twice in a row
        if len(self.selected_curve_indices) > 0 and self.selected_curve_indices[-1] == nearest_curve_idx:
            return
        
        # Cycle: if 2 curves selected, reset and start new cycle
        if len(self.selected_curve_indices) >= 2:
            self.selected_curve_indices = [nearest_curve_idx]
        else:
            self.selected_curve_indices.append(nearest_curve_idx)
        
        # Update UI
        self.update_dropdowns()
        self.update_plot_boldness()
    
    def find_nearest_curve(self, click_x, click_y):
        """Find the nearest valid curve to the click location"""
        min_distance = float('inf')
        nearest_idx = None
        
        for curve_idx in self.valid_curve_indices:
            curve_data = self.curves_data[curve_idx]
            points = curve_data.get('points', [])
            
            if not points:
                continue
            
            # Find minimum distance from click to any point in curve
            for x, y in points:
                # Distance in normalized log-log space
                try:
                    log_dist = (math.log(x) - math.log(click_x))**2 + (math.log(y) - math.log(click_y))**2
                    distance = math.sqrt(log_dist)
                except (ValueError, ZeroDivisionError):
                    continue
                
                if distance < min_distance:
                    min_distance = distance
                    nearest_idx = curve_idx
        
        return nearest_idx if min_distance < 2.0 else None  # Tolerance: 2.0 in log-log space
    
    def update_dropdowns(self):
        """Update dropdown menus based on selected curves"""
        self.curve1_combo.clear()
        self.curve2_combo.clear()
        
        if len(self.selected_curve_indices) >= 1:
            curve1_idx = self.selected_curve_indices[0]
            style = self.curves_data[curve1_idx].get('style', {})
            self.curve1_combo.addItem(style.get('name', f'Curve {curve1_idx}'), curve1_idx)
        
        if len(self.selected_curve_indices) >= 2:
            curve2_idx = self.selected_curve_indices[1]
            style = self.curves_data[curve2_idx].get('style', {})
            self.curve2_combo.addItem(style.get('name', f'Curve {curve2_idx}'), curve2_idx)
            # Enable pick X mode when both curves are selected
            self.enable_pick_x_mode()
    
    def enable_pick_x_mode(self):
        """Enable cursor mode to pick X value from plot"""
        if self.pick_x_mode:
            return  # Already enabled
        
        self.pick_x_mode = True
        self.instructions.setText("Click on the plot to select an X value.\n(Or type a value manually)")
        self.instructions.setStyleSheet("color: #009900; font-style: italic; font-weight: bold;")
        
        # Disable RectangleSelector to avoid motion handler conflicts
        if self.parent_window and hasattr(self.parent_window, 'rect_selector'):
            if self.parent_window.rect_selector:
                self.parent_window.rect_selector.set_active(False)
        
        # Connect mouse motion and click events
        if self.parent_window and hasattr(self.parent_window, 'canvas'):
            self.motion_handler_id = self.parent_window.canvas.mpl_connect(
                'motion_notify_event', self.on_plot_motion
            )
            # Update click handler to also handle X value picking
            try:
                self.parent_window.canvas.mpl_disconnect(self.click_handler_id)
            except:
                pass
            self.click_handler_id = self.parent_window.canvas.mpl_connect(
                'button_press_event', self.on_plot_click_pick_x
            )
    
    def disable_pick_x_mode(self):
        """Disable cursor mode"""
        if not self.pick_x_mode:
            return
        
        self.pick_x_mode = False
        self.instructions.setText("Click on curves in the plot to select them.\nCurve 1 first, then Curve 2.")
        self.instructions.setStyleSheet("color: #0066cc; font-style: italic;")
        
        # Disconnect motion event
        if self.parent_window and hasattr(self.parent_window, 'canvas') and self.motion_handler_id:
            self.parent_window.canvas.mpl_disconnect(self.motion_handler_id)
            self.motion_handler_id = None
        
        # Remove cursor line
        if self.cursor_line:
            try:
                self.cursor_line.remove()
            except:
                pass
            self.cursor_line = None
        
        # Restore original click handler
        if self.parent_window and hasattr(self.parent_window, 'canvas'):
            try:
                self.parent_window.canvas.mpl_disconnect(self.click_handler_id)
            except:
                pass
            self.click_handler_id = self.parent_window.canvas.mpl_connect(
                'button_press_event', self.on_plot_click
            )
        
        # Re-enable RectangleSelector
        if self.parent_window and hasattr(self.parent_window, 'rect_selector'):
            if self.parent_window.rect_selector:
                self.parent_window.rect_selector.set_active(True)
    
    def on_plot_motion(self, event):
        """Handle mouse motion to show vertical cursor line"""
        if not event.inaxes or event.xdata is None or event.ydata is None:
            # Mouse left the plot, hide cursor line
            if self.cursor_line:
                self.cursor_line.set_visible(False)
                self.parent_window.canvas.draw_idle()
            self.last_cursor_x = None
            return
        
        # Only update if X position changed significantly (avoid redundant redraws)
        if self.last_cursor_x is not None and abs(event.xdata - self.last_cursor_x) < 0.001:
            return
        
        self.last_cursor_x = event.xdata
        
        # Update or create cursor line
        if not self.cursor_line:
            # Create new cursor line (black, dashed)
            ylim = event.inaxes.get_ylim()
            self.cursor_line, = event.inaxes.plot([event.xdata, event.xdata], ylim, 
                                                   'k--', linewidth=1, alpha=0.7)
        else:
            # Update cursor line position and y limits
            ylim = event.inaxes.get_ylim()
            self.cursor_line.set_data([event.xdata, event.xdata], ylim)
            self.cursor_line.set_visible(True)
        
        # Redraw canvas
        self.parent_window.canvas.draw_idle()
    
    def on_plot_click_pick_x(self, event):
        """Handle plot click to set X value (when in pick X mode)"""
        if not self.pick_x_mode or event.inaxes is None or event.xdata is None:
            return
        
        # Only process left clicks
        if event.button != 1:
            return
        
        # Set X value and auto-calculate
        self.x_value.setValue(event.xdata)
        self.calculate_difference()
    
    def reset_selection(self):
        """Reset curves selection and exit pick X mode"""
        # Disable pick X mode
        self.disable_pick_x_mode()
        
        # Clear selected curves
        self.selected_curve_indices = []
        self.curve1_combo.clear()
        self.curve2_combo.clear()
        self.result_text.clear()
        self.result = None
        self.add_line_btn.setEnabled(False)
        
        # Reconnect to original curve selection click handler
        if self.parent_window and hasattr(self.parent_window, 'canvas'):
            try:
                self.parent_window.canvas.mpl_disconnect(self.click_handler_id)
            except:
                pass
            self.click_handler_id = self.parent_window.canvas.mpl_connect(
                'button_press_event', self.on_plot_click
            )
        
        # Update plot
        if self.parent_window:
            self.parent_window.update_plot()
    
    def update_plot_boldness(self):
        """Redraw plot with selected curves in bold"""
        if self.parent_window:
            self.parent_window.update_plot()
    
    def on_close(self):
        """Clean up before closing"""
        # Disable pick X mode if active to clean up event handlers
        self.disable_pick_x_mode()
        self.disconnect_plot_clicks()
        # Clear selected curves so they revert to normal (not bold)
        self.selected_curve_indices = []
        if self.parent_window:
            self.parent_window.update_plot()
            # Re-enable RectangleSelector for zooming
            if hasattr(self.parent_window, 'rect_selector') and self.parent_window.rect_selector:
                self.parent_window.rect_selector.set_active(True)
        self.reject()
    
    def closeEvent(self, event):
        """Override closeEvent to disconnect plot clicks and clear selection"""
        # Disable pick X mode if active to clean up event handlers
        self.disable_pick_x_mode()
        self.disconnect_plot_clicks()
        # Clear selected curves so they revert to normal (not bold)
        self.selected_curve_indices = []
        if self.parent_window:
            self.parent_window.update_plot()
            # Re-enable RectangleSelector for zooming
            if hasattr(self.parent_window, 'rect_selector') and self.parent_window.rect_selector:
                self.parent_window.rect_selector.set_active(True)
        super().closeEvent(event)
    
    def calculate_difference(self):
        """Calculate the y-value difference at the specified x-value"""
        if len(self.selected_curve_indices) < 2:
            QMessageBox.critical(self, "Error", "Please select two curves by clicking on the plot")
            return
        
        curve1_idx = self.selected_curve_indices[0]
        curve2_idx = self.selected_curve_indices[1]
        x_target = self.x_value.value()
        
        if curve1_idx == curve2_idx:
            QMessageBox.warning(self, "Warning", "Please select two different curves")
            return
        
        # Get y-values for both curves at the specified x
        y1 = self._interpolate_y_at_x(self.curves_data[curve1_idx]['points'], x_target)
        y2 = self._interpolate_y_at_x(self.curves_data[curve2_idx]['points'], x_target)
        
        if y1 is None or y2 is None:
            QMessageBox.warning(self, "Warning", 
                              f"X value {x_target} is outside the range of one or both curves")
            return
        
        difference = abs(y1 - y2)
        self.result_text.setText(f"{difference:.6f}")
        self.result = difference
        self.add_line_btn.setEnabled(True)
    
    def _interpolate_y_at_x(self, curve, x_target):
        """Interpolate y-value for a given x-value in a curve"""
        if len(curve) < 2:
            return None
        
        # Find the two points that bracket x_target
        for i in range(len(curve) - 1):
            x1, y1 = curve[i]
            x2, y2 = curve[i + 1]
            
            # Check if x_target is between these two points
            if (x1 <= x_target <= x2) or (x2 <= x_target <= x1):
                # Logarithmic interpolation (log-log interpolation)
                if x2 == x1:
                    return y1
                if x1 <= 0 or x2 <= 0 or y1 <= 0 or y2 <= 0 or x_target <= 0:
                    # Fall back to linear if any value is non-positive
                    t = (x_target - x1) / (x2 - x1)
                    y_interp = y1 + t * (y2 - y1)
                    return y_interp
                
                # Log-log interpolation: log(y) = log(y1) + (log(x) - log(x1)) * (log(y2) - log(y1)) / (log(x2) - log(x1))
                log_x1 = math.log(x1)
                log_x2 = math.log(x2)
                log_y1 = math.log(y1)
                log_y2 = math.log(y2)
                log_x_target = math.log(x_target)
                
                log_y_interp = log_y1 + (log_x_target - log_x1) * (log_y2 - log_y1) / (log_x2 - log_x1)
                y_interp = math.exp(log_y_interp)
                return y_interp
        
        # x_target is outside the curve range
        return None
    
    def add_vertical_line(self):
        """Add a vertical line at the selected x value from curve 1 to curve 2"""
        if self.result is None:
            QMessageBox.warning(self, "Warning", "Please calculate the difference first")
            return
        
        if len(self.selected_curve_indices) < 2:
            QMessageBox.critical(self, "Error", "Two curves must be selected")
            return
        
        curve1_idx = self.selected_curve_indices[0]
        curve2_idx = self.selected_curve_indices[1]
        x_target = self.x_value.value()
        
        y1 = self._interpolate_y_at_x(self.curves_data[curve1_idx]['points'], x_target)
        y2 = self._interpolate_y_at_x(self.curves_data[curve2_idx]['points'], x_target)
        
        if y1 is None or y2 is None:
            return
        
        # Create a vertical line from the smaller y to the larger y
        y_min = min(y1, y2)
        y_max = max(y1, y2)
        
        # Add the line as a new curve
        line_curve = [(x_target, y_min), (x_target, y_max)]
        
        # Add to parent's curves
        if self.parent_window:
            curve1_name = self.curves_data[curve1_idx].get('style', {}).get(
                'name', f'Curve {curve1_idx + 1}'
            )
            curve2_name = self.curves_data[curve2_idx].get('style', {}).get(
                'name', f'Curve {curve2_idx + 1}'
            )
            if y1 >= y2:
                top_curve_name, bottom_curve_name = curve1_name, curve2_name
            else:
                top_curve_name, bottom_curve_name = curve2_name, curve1_name
            line_name = (
                f"{top_curve_name} - {bottom_curve_name} "
                f"@ {x_target:.0f} A = {self.result:.2f} S"
            )
            new_curve = {
                'points': line_curve,
                'style': {
                    'name': line_name,
                    'line_style': '-',
                    'marker_style': 'None',
                    'marker_size': 1,
                    'color': '#FF0000',  # Red color for visibility
                    'is_line': True,  # Mark as line for italics
                    'enabled': True
                },
                'params': {
                    'orientation': 'vertical'  # Just for filtering in combo boxes
                },
                'curve_id': self.parent_window.generate_curve_id()
            }
            # Insert just below selected line, else at bottom
            selected = self.parent_window.curves_listbox.currentRow()
            insert_pos = (selected + 1) if selected >= 0 else len(self.parent_window.curves_data)
            self.parent_window.insert_curve_at(insert_pos, new_curve)
            # Clear selected curves so they are no longer drawn bold
            self.selected_curve_indices = []
            self.parent_window.update_plot()
            QMessageBox.information(self, "Success", f"Vertical line added at X = {x_target} A")
            # Automatically reset to start fresh
            self.reset_selection()
