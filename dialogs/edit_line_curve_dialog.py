from PyQt5.QtWidgets import QDialog, QFormLayout, QLineEdit, QDoubleSpinBox, QPushButton, QMessageBox, QHBoxLayout
from PyQt5.QtCore import Qt


class EditLineCurveDialog(QDialog):
    """Dialog to edit line parameters (name and value)"""
    def __init__(self, curve_params, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Line")
        self.setGeometry(300, 300, 380, 180)

        layout = QFormLayout()

        # Name
        self.curve_name = QLineEdit()
        self.curve_name.setPlaceholderText("Line Name")
        self.curve_name.setText(curve_params.get('curve_name', ''))
        layout.addRow("Name:", self.curve_name)
        self.data_source = QLineEdit()
        self.data_source.setText(curve_params.get('data_source', ''))
        layout.addRow("Data Source:", self.data_source)

        # Value
        self.value_spin = QDoubleSpinBox()
        self.value_spin.setDecimals(6)
        self.value_spin.setRange(0.0, 1e12)
        self.value_spin.setValue(float(curve_params.get('value', 0.0)))
        layout.addRow("Value:", self.value_spin)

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
        layout.addRow(button_layout)

        self.setLayout(layout)
        cancel_btn.setFocus()  # Set default focus to Cancel button
        self.parent_window = parent

    def open_format_dialog(self):
        if self.parent_window:
            self.parent_window.format_selected_curve()
