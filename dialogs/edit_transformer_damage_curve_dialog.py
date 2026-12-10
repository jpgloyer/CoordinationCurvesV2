from PyQt5.QtWidgets import QDialog, QFormLayout, QLineEdit, QDoubleSpinBox, QPushButton, QMessageBox, QHBoxLayout
from PyQt5.QtCore import Qt


class EditTransformerDamageCurveDialog(QDialog):
    """Dialog to edit Transformer Damage Curve parameters"""
    def __init__(self, curve_params, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Transformer Damage Curve")
        self.setGeometry(300, 300, 420, 260)

        layout = QFormLayout()

        # Curve name
        self.curve_name = QLineEdit()
        self.curve_name.setPlaceholderText("Curve Name")
        self.curve_name.setText(curve_params.get('curve_name', 'Transformer Damage Curve'))
        layout.addRow("Curve Name:", self.curve_name)
        self.data_source = QLineEdit()
        self.data_source.setText(curve_params.get('data_source', ''))
        layout.addRow("Data Source:", self.data_source)

        # Rated MVA
        self.rated_mva = QDoubleSpinBox()
        self.rated_mva.setDecimals(3)
        self.rated_mva.setRange(0.0, 1e9)
        self.rated_mva.setValue(float(curve_params.get('rated_mva', 0.0)))
        layout.addRow("Rated MVA:", self.rated_mva)

        # High Side (kV)
        self.high_kv = QDoubleSpinBox()
        self.high_kv.setDecimals(3)
        self.high_kv.setRange(0.0, 1e6)
        self.high_kv.setValue(float(curve_params.get('high_side_kv', 0.0) or 0.0))
        layout.addRow("High Side (kV):", self.high_kv)

        # Low Side (kV)
        self.low_kv = QDoubleSpinBox()
        self.low_kv.setDecimals(3)
        self.low_kv.setRange(0.0, 1e6)
        self.low_kv.setValue(float(curve_params.get('low_side_kv', 0.0)))
        layout.addRow("Low Side (kV):", self.low_kv)

        # Impedance (%)
        self.impedance = QDoubleSpinBox()
        self.impedance.setDecimals(5)
        self.impedance.setRange(0.0, 100.0)
        self.impedance.setValue(float(curve_params.get('impedance', 0.0)))
        layout.addRow("Impedance:", self.impedance)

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
