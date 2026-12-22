from PyQt5.QtWidgets import QDialog, QFormLayout, QLineEdit, QDoubleSpinBox, QPushButton, QComboBox, QCheckBox, QWidget, QHBoxLayout, QSpinBox
from PyQt5.QtCore import Qt


class EditCurveDialog(QDialog):
    """Dialog to edit SEL curve parameters"""
    def __init__(self, curve_params, parent=None, relays=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Curve Parameters")
        self.setGeometry(300, 300, 430, 540)
        
        self.parent_window = parent
        self.relays = relays or []

        layout = QFormLayout()
        self.relay_combo = QComboBox()
        self.relay_combo.addItem("Manual Entry", None)
        for relay in self.relays:
            self.relay_combo.addItem(relay.get("name", "Unnamed Relay"), relay.get("relay_id"))
        layout.addRow("Relay:", self.relay_combo)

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
        layout.addRow("Curve Type:", self.curve_type_combo)

        # CTR
        self.ctr_spin = QDoubleSpinBox()
        self.ctr_spin.setDecimals(0)
        self.ctr_spin.setSingleStep(1)
        self.ctr_spin.setRange(1, 6000)
        self.ctr_spin.setValue(min(max(curve_params.get('ctr', 1), 1), 6000))
        layout.addRow("CTR:", self.ctr_spin)

        # Tap (pickup)
        self.tap_spin = QDoubleSpinBox()
        self.tap_spin.setDecimals(2)
        self.tap_spin.setSingleStep(0.01)
        self.tap_spin.setRange(0.10, 16.00)
        self.tap_spin.setValue(min(max(curve_params.get('tap', 0.10), 0.10), 16.00))
        layout.addRow("Tap:", self.tap_spin)

        # TimeDial
        self.time_dial_spin = QDoubleSpinBox()
        self.time_dial_spin.setDecimals(2)
        self.time_dial_spin.setSingleStep(0.01)
        self.time_dial_spin.setRange(0.50, 15.00)
        self.time_dial_spin.setValue(min(max(curve_params.get('timedial', 1.0), 0.50), 15.00))
        layout.addRow("TimeDial:", self.time_dial_spin)

        # Instant Trip
        self.instant_spin = QDoubleSpinBox()
        self.instant_spin.setDecimals(2)
        self.instant_spin.setRange(-1e9, 1e9)
        # Instant Trip (allow N/A)
        instant_val = curve_params.get('instant', 10.0)
        is_na = instant_val is None
        # Only set the spin value if instant is not None to avoid setValue(None)
        if not is_na:
            self.instant_spin.setValue(instant_val)

        self.instant_na_check = QCheckBox("Instant = N/A (use chart bounds)")
        self.instant_na_check.setChecked(is_na)
        self.instant_spin.setEnabled(not is_na)
        self.instant_na_check.stateChanged.connect(
            lambda state: self.instant_spin.setEnabled(state == 0 and not self.selected_relay())
        )
        layout.addRow("Instant Trip:", self.instant_spin)
        layout.addRow("", self.instant_na_check)

        # Point density
        self.density_spin = QSpinBox()
        self.density_spin.setMinimum(2)
        self.density_spin.setMaximum(100000)
        self.density_spin.setValue(curve_params.get('density', 50))
        layout.addRow("Point Density:", self.density_spin)

        # Maximum X Value (optional limit for upper bound)
        self.max_x_check = QCheckBox("Set Maximum X Value")
        max_x_val = curve_params.get('max_x', None)
        self.max_x_check.setChecked(max_x_val is not None)
        self.max_x_spin = QDoubleSpinBox()
        self.max_x_spin.setDecimals(1)
        self.max_x_spin.setRange(1, 1e12)
        self.max_x_spin.setValue(max_x_val if max_x_val is not None else 1000.0)
        self.max_x_spin.setEnabled(max_x_val is not None)
        self.max_x_check.stateChanged.connect(lambda s: self.max_x_spin.setEnabled(s != 0))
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
        self.current_a_spin.setValue(curve_params.get('current_a', 1.0))
        comp_layout.addRow("Current In - A:", self.current_a_spin)

        # Current In - Relay
        self.current_relay_spin = QDoubleSpinBox()
        self.current_relay_spin.setDecimals(1)
        self.current_relay_spin.setRange(1e-12, 1e12)
        self.current_relay_spin.setValue(curve_params.get('current_relay', 1.0))
        comp_layout.addRow("Current In - Relay:", self.current_relay_spin)
        
        comp_factors_group.setLayout(comp_layout)
        layout.addRow("Compensation Factors:", comp_factors_group)

        # Buttons
        button_layout = QHBoxLayout()
        ok_btn = QPushButton("OK")
        cancel_btn = QPushButton("Cancel")
        ok_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(ok_btn)
        button_layout.addWidget(cancel_btn)

        layout.addRow(button_layout)
        self.setLayout(layout)
        cancel_btn.setFocus()  # Set default focus to Cancel button

        self.relay_combo.currentIndexChanged.connect(self.apply_selected_relay)
        relay_index = self.relay_combo.findData(curve_params.get("relay_id"))
        if relay_index >= 0:
            self.relay_combo.setCurrentIndex(relay_index)
        self.apply_selected_relay()

    def selected_relay(self):
        relay_id = self.relay_combo.currentData()
        return next(
            (relay for relay in self.relays if relay.get("relay_id") == relay_id),
            None
        )

    def apply_selected_relay(self):
        relay = self.selected_relay()
        linked_controls = (
            self.data_source,
            self.curve_type_combo,
            self.ctr_spin,
            self.tap_spin,
            self.time_dial_spin,
            self.instant_spin,
            self.instant_na_check,
        )
        for control in linked_controls:
            control.setEnabled(relay is None)

        if relay is None:
            self.instant_spin.setEnabled(not self.instant_na_check.isChecked())
            return

        self.data_source.setText(relay.get("data_source", ""))
        self.curve_type_combo.setCurrentText(relay.get("curve_type", "SEL-U1"))
        self.ctr_spin.setValue(float(relay.get("ctr", 1)))
        self.tap_spin.setValue(float(relay.get("tap", 0.10)))
        self.time_dial_spin.setValue(float(relay.get("timedial", 1.0)))
        instant = relay.get("instant")
        self.instant_na_check.setChecked(instant is None)
        if instant is not None:
            self.instant_spin.setValue(float(instant))
