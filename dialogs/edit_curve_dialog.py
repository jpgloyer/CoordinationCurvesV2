from PyQt5.QtWidgets import QDialog, QFormLayout, QLineEdit, QDoubleSpinBox, QPushButton, QMessageBox, QComboBox, QCheckBox, QWidget, QHBoxLayout, QSpinBox
from PyQt5.QtCore import Qt


class EditCurveDialog(QDialog):
    """Dialog to edit SEL curve parameters"""
    def __init__(self, curve_params, parent=None, curve_index=None, locked_parameters=None, parent_params=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Curve Parameters")
        self.setGeometry(300, 300, 400, 380)
        
        self.curve_index = curve_index  # Store curve index for child creation
        self.parent_window = parent
        self.locked_parameters = locked_parameters or set()  # Parameters that are locked to parent
        self.parent_params = parent_params or {}  # Parent's parameter values

        layout = QFormLayout()
        # Curve name field
        self.curve_name = QLineEdit()
        self.curve_name.setPlaceholderText("Curve Name")
        self.curve_name.setText(curve_params.get('curve_name', 'Curve'))
        layout.addRow("Curve Name:", self.curve_name)
        self.data_source = QLineEdit()
        self.data_source.setText(curve_params.get('data_source', ''))
        layout.addRow("Data Source:", self.data_source)

        # Curve type selector
        self.curve_type_combo = QComboBox()
        self.curve_type_combo.addItems(["SEL-U1", "SEL-U2", "SEL-U3", "SEL-U4", "SEL-U5"])
        self.curve_type_combo.setCurrentText(curve_params.get('curve_type', 'SEL-U1'))
        self.curve_type_combo.setEnabled('curve_type' not in self.locked_parameters)
        layout.addRow("Curve Type:", self.curve_type_combo)

        # CTR
        self.ctr_spin = QDoubleSpinBox()
        self.ctr_spin.setDecimals(0)
        self.ctr_spin.setSingleStep(1)
        self.ctr_spin.setRange(1, 6000)
        # Use parent value if locked, otherwise use curve's value
        ctr_value = self.parent_params.get('ctr', curve_params.get('ctr', 1)) if 'ctr' in self.locked_parameters else curve_params.get('ctr', 1)
        self.ctr_spin.setValue(min(max(ctr_value, 1), 6000))
        self.ctr_spin.setEnabled('ctr' not in self.locked_parameters)
        layout.addRow("CTR:", self.ctr_spin)

        # Tap (pickup)
        self.tap_spin = QDoubleSpinBox()
        self.tap_spin.setDecimals(2)
        self.tap_spin.setSingleStep(0.01)
        self.tap_spin.setRange(0.10, 16.00)
        tap_value = self.parent_params.get('tap', curve_params.get('tap', 0.10)) if 'tap' in self.locked_parameters else curve_params.get('tap', 0.10)
        self.tap_spin.setValue(min(max(tap_value, 0.10), 16.00))
        self.tap_spin.setEnabled('tap' not in self.locked_parameters)
        layout.addRow("Tap:", self.tap_spin)

        # TimeDial
        self.time_dial_spin = QDoubleSpinBox()
        self.time_dial_spin.setDecimals(2)
        self.time_dial_spin.setSingleStep(0.01)
        self.time_dial_spin.setRange(0.50, 15.00)
        timedial_value = self.parent_params.get('timedial', curve_params.get('timedial', 1.0)) if 'timedial' in self.locked_parameters else curve_params.get('timedial', 1.0)
        self.time_dial_spin.setValue(min(max(timedial_value, 0.50), 15.00))
        self.time_dial_spin.setEnabled('timedial' not in self.locked_parameters)
        layout.addRow("TimeDial:", self.time_dial_spin)

        # Instant Trip
        self.instant_spin = QDoubleSpinBox()
        self.instant_spin.setDecimals(2)
        self.instant_spin.setRange(-1e9, 1e9)
        # Instant Trip (allow N/A)
        instant_val = self.parent_params.get('instant', curve_params.get('instant', 10.0)) if 'instant' in self.locked_parameters else curve_params.get('instant', 10.0)
        is_na = instant_val is None
        # Only set the spin value if instant is not None to avoid setValue(None)
        if not is_na:
            self.instant_spin.setValue(instant_val)

        self.instant_na_check = QCheckBox("Instant = N/A (use chart bounds)")
        self.instant_na_check.setChecked(is_na)
        self.instant_spin.setEnabled(not is_na and 'instant' not in self.locked_parameters)
        self.instant_na_check.setEnabled('instant' not in self.locked_parameters)
        self.instant_na_check.stateChanged.connect(lambda s: self.instant_spin.setEnabled(s == 0 and 'instant' not in self.locked_parameters))
        layout.addRow("Instant Trip:", self.instant_spin)
        layout.addRow("", self.instant_na_check)

        # Point density
        self.density_spin = QSpinBox()
        self.density_spin.setMinimum(2)
        self.density_spin.setMaximum(100000)
        density_value = self.parent_params.get('density', curve_params.get('density', 50)) if 'density' in self.locked_parameters else curve_params.get('density', 50)
        self.density_spin.setValue(density_value)
        self.density_spin.setEnabled('density' not in self.locked_parameters)
        layout.addRow("Point Density:", self.density_spin)

        # Maximum X Value (optional limit for upper bound)
        self.max_x_check = QCheckBox("Set Maximum X Value")
        max_x_val = self.parent_params.get('max_x', curve_params.get('max_x', None)) if 'max_x' in self.locked_parameters else curve_params.get('max_x', None)
        self.max_x_check.setChecked(max_x_val is not None)
        self.max_x_spin = QDoubleSpinBox()
        self.max_x_spin.setDecimals(1)
        self.max_x_spin.setRange(1, 1e12)
        self.max_x_spin.setValue(max_x_val if max_x_val is not None else 1000.0)
        self.max_x_spin.setEnabled(max_x_val is not None and 'max_x' not in self.locked_parameters)
        self.max_x_check.setEnabled('max_x' not in self.locked_parameters)
        self.max_x_check.stateChanged.connect(lambda s: self.max_x_spin.setEnabled(s != 0 and 'max_x' not in self.locked_parameters))
        max_x_group = QWidget()
        max_x_layout = QHBoxLayout()
        max_x_layout.setContentsMargins(0, 0, 0, 0)
        max_x_layout.addWidget(self.max_x_check)
        max_x_layout.addWidget(self.max_x_spin)
        max_x_layout.addStretch()
        max_x_group.setLayout(max_x_layout)
        layout.addRow("", max_x_group)

        # Create Compensation Factors group
        comp_factors_group = QWidget()
        comp_layout = QFormLayout()
        comp_layout.setContentsMargins(0, 0, 0, 0)
        
        # Current In - A
        self.current_a_spin = QDoubleSpinBox()
        self.current_a_spin.setDecimals(1)
        self.current_a_spin.setRange(0.0, 1e12)
        current_a_value = self.parent_params.get('current_a', curve_params.get('current_a', 1.0)) if 'current_a' in self.locked_parameters else curve_params.get('current_a', 1.0)
        self.current_a_spin.setValue(current_a_value)
        self.current_a_spin.setEnabled('current_a' not in self.locked_parameters)
        comp_layout.addRow("Current In - A:", self.current_a_spin)

        # Current In - Relay
        self.current_relay_spin = QDoubleSpinBox()
        self.current_relay_spin.setDecimals(1)
        self.current_relay_spin.setRange(1e-12, 1e12)
        current_relay_value = self.parent_params.get('current_relay', curve_params.get('current_relay', 1.0)) if 'current_relay' in self.locked_parameters else curve_params.get('current_relay', 1.0)
        self.current_relay_spin.setValue(current_relay_value)
        self.current_relay_spin.setEnabled('current_relay' not in self.locked_parameters)
        comp_layout.addRow("Current In - Relay:", self.current_relay_spin)
        
        comp_factors_group.setLayout(comp_layout)
        layout.addRow("Compensation Factors:", comp_factors_group)

        # Buttons
        button_layout = QHBoxLayout()
        format_btn = QPushButton("Format")
        format_btn.clicked.connect(self.open_format_dialog)
        create_child_btn = QPushButton("Create Child Curve")
        create_child_btn.clicked.connect(self.on_create_child_clicked)
        # Hide "Create Child Curve" button if this is a child curve (i.e., locked_parameters is not empty)
        create_child_btn.setVisible(len(self.locked_parameters) == 0)
        ok_btn = QPushButton("OK")
        cancel_btn = QPushButton("Cancel")
        ok_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(format_btn)
        button_layout.addWidget(create_child_btn)
        button_layout.addWidget(ok_btn)
        button_layout.addWidget(cancel_btn)

        layout.addRow(button_layout)
        self.setLayout(layout)
        cancel_btn.setFocus()  # Set default focus to Cancel button
    
    def on_create_child_clicked(self):
        """Handle Create Child Curve button click"""
        if not self.parent_window or self.curve_index is None:
            QMessageBox.warning(self, "Warning", "Cannot create child curve")
            return
        
        parent_name = self.curve_name.text().strip() or "SEL Curve"
        
        # Get current parameter values
        current_params = {
            'curve_type': self.curve_type_combo.currentText(),
            'ctr': float(self.ctr_spin.value()),
            'tap': float(self.tap_spin.value()),
            'timedial': float(self.time_dial_spin.value()),
            'instant': None if self.instant_na_check.isChecked() else float(self.instant_spin.value()),
            'density': int(self.density_spin.value()),
            'current_a': float(self.current_a_spin.value()),
            'current_relay': float(self.current_relay_spin.value()),
        }
        
        # Open create child curve dialog
        dialog = CreateChildCurveDialog(current_params, parent_name, self)
        if dialog.exec_() == QDialog.Accepted:
            locked_params = dialog.get_locked_parameters()
            child_name = dialog.get_child_name()
            self.parent_window.create_child_curve(self.curve_index, child_name, locked_params, current_params)
            QMessageBox.information(self, "Success", f"Child curve '{child_name}' created successfully")
    
    def open_format_dialog(self):
        """Open the format dialog for the curve"""
        if self.parent_window:
            self.parent_window.format_selected_curve()
