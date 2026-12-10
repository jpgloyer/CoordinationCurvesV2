from PyQt5.QtWidgets import QDialog, QFormLayout, QLineEdit, QDoubleSpinBox, QPushButton, QMessageBox, QVBoxLayout, QLabel, QTextEdit, QComboBox, QHBoxLayout
from PyQt5.QtCore import Qt


class EditCustomCurveDialog(QDialog):
    """Dialog to edit custom curve x,y points"""
    def __init__(self, curve_points, parent=None, curve_params=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Custom Curve")
        self.setGeometry(300, 300, 600, 400)

        layout = QVBoxLayout()
        # Curve name field
        self.curve_name = QLineEdit()
        self.curve_name.setPlaceholderText("Curve Name")
        layout.addWidget(QLabel("Curve Name:"))
        layout.addWidget(self.curve_name)
        self.data_source = QLineEdit()
        self.data_source.setText((curve_params or {}).get('data_source', ''))
        layout.addWidget(QLabel("Data Source:"))
        layout.addWidget(self.data_source)
        layout.addWidget(QLabel("Edit curve points (one per line). Use 'x,y' or 'x y':"))

        # Text area for points
        self.points_text = QTextEdit()
        # populate with current points
        lines = [f"{x},{y}" for x, y in curve_points]
        self.points_text.setPlainText("\n".join(lines))
        layout.addWidget(self.points_text)

        # Scale controls: choose axis, factor, and apply
        scale_layout = QHBoxLayout()
        scale_layout.addWidget(QLabel("Scale Axis:"))
        self.scale_axis = QComboBox()
        self.scale_axis.addItems(["X", "Y"])
        scale_layout.addWidget(self.scale_axis)

        scale_layout.addWidget(QLabel("Factor:"))
        self.scale_factor = QDoubleSpinBox()
        self.scale_factor.setDecimals(6)
        self.scale_factor.setRange(1e-12, 1e12)
        self.scale_factor.setValue(1.0)
        scale_layout.addWidget(self.scale_factor)

        self.apply_scale_btn = QPushButton("Apply Scale")
        self.apply_scale_btn.clicked.connect(self.apply_scale)
        scale_layout.addWidget(self.apply_scale_btn)

        layout.addLayout(scale_layout)

        # Buttons
        button_layout = QHBoxLayout()
        format_btn = QPushButton("Format")
        format_btn.clicked.connect(self.open_format_dialog)
        ok_btn = QPushButton("OK")
        cancel_btn = QPushButton("Cancel")
        ok_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(format_btn)
        button_layout.addWidget(ok_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)

        self.setLayout(layout)
        cancel_btn.setFocus()  # Set default focus to Cancel button
        self.parent_window = parent
    
    def open_format_dialog(self):
        """Open the format dialog for the curve"""
        if self.parent_window:
            self.parent_window.format_selected_curve()

    def get_points_text(self):
        return self.points_text.toPlainText()

    def apply_scale(self):
        """Apply scaling to all X or Y values in the points text by the specified factor."""
        axis = self.scale_axis.currentText()
        factor = self.scale_factor.value()
        text = self.points_text.toPlainText()
        new_lines = []
        try:
            for line in text.split('\n'):
                s = line.strip()
                if not s:
                    new_lines.append('')
                    continue
                if ',' in s:
                    parts = s.split(',')
                else:
                    parts = s.split()
                if len(parts) != 2:
                    # keep line as-is if it doesn't parse
                    new_lines.append(line)
                    continue
                x = float(parts[0].strip())
                y = float(parts[1].strip())
                if axis == 'X':
                    x *= factor
                else:
                    y *= factor
                # preserve simple formatting
                new_lines.append(f"{x},{y}")
            self.points_text.setPlainText('\n'.join(new_lines))
        except Exception as e:
            QMessageBox.critical(self, 'Error', f'Failed to apply scale: {e}')
