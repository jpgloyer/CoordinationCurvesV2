from PyQt5.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDoubleSpinBox, QFormLayout, QHBoxLayout,
    QLineEdit, QMessageBox, QPushButton
)


class RelayDialog(QDialog):
    """Add or edit a reusable relay definition."""

    def __init__(self, parent=None, relay=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Relay" if relay else "Add Relay")
        self.setGeometry(300, 300, 420, 440)

        relay = relay or {}
        layout = QFormLayout()

        self.relay_name = QLineEdit()
        self.relay_name.setPlaceholderText("Relay Name")
        self.relay_name.setText(relay.get("name", ""))
        layout.addRow("Relay Name:", self.relay_name)

        self.substation = QLineEdit()
        self.substation.setText(relay.get("substation", ""))
        layout.addRow("Substation:", self.substation)

        self.remote_substation = QLineEdit()
        self.remote_substation.setText(relay.get("remote_substation", ""))
        layout.addRow("Remote Substation:", self.remote_substation)

        self.voltage = QLineEdit()
        self.voltage.setText(relay.get("voltage", ""))
        layout.addRow("Voltage:", self.voltage)

        self.data_source = QLineEdit()
        self.data_source.setText(relay.get("data_source", ""))
        layout.addRow("Data Source:", self.data_source)

        self.curve_type = QComboBox()
        self.curve_type.addItems(["SEL-U1", "SEL-U2", "SEL-U3", "SEL-U4", "SEL-U5"])
        self.curve_type.setCurrentText(relay.get("curve_type", "SEL-U1"))
        layout.addRow("Curve Type:", self.curve_type)

        self.ctr = QDoubleSpinBox()
        self.ctr.setDecimals(0)
        self.ctr.setRange(1, 6000)
        self.ctr.setValue(float(relay.get("ctr", 1)))
        layout.addRow("CTR:", self.ctr)

        self.tap = QDoubleSpinBox()
        self.tap.setDecimals(2)
        self.tap.setSingleStep(0.01)
        self.tap.setRange(0.10, 16.00)
        self.tap.setValue(float(relay.get("tap", 0.10)))
        layout.addRow("Tap:", self.tap)

        self.time_dial = QDoubleSpinBox()
        self.time_dial.setDecimals(2)
        self.time_dial.setSingleStep(0.01)
        self.time_dial.setRange(0.50, 15.00)
        self.time_dial.setValue(float(relay.get("timedial", 1.0)))
        layout.addRow("Time Dial:", self.time_dial)

        self.instant = QDoubleSpinBox()
        self.instant.setDecimals(2)
        self.instant.setRange(-1e9, 1e9)
        instant = relay.get("instant", 10.0)
        if instant is not None:
            self.instant.setValue(float(instant))
        layout.addRow("Instant Trip:", self.instant)

        self.no_instant = QCheckBox("No Instant Trip")
        self.no_instant.setChecked(instant is None)
        self.instant.setEnabled(instant is not None)
        self.no_instant.stateChanged.connect(
            lambda state: self.instant.setEnabled(state == 0)
        )
        layout.addRow("", self.no_instant)

        button_layout = QHBoxLayout()
        save_button = QPushButton("Save")
        save_button.setProperty("primary", True)
        save_button.clicked.connect(self.validate_and_accept)
        cancel_button = QPushButton("Cancel")
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(save_button)
        button_layout.addWidget(cancel_button)
        layout.addRow(button_layout)

        self.setLayout(layout)
        cancel_button.setFocus()

    def validate_and_accept(self):
        if not self.relay_name.text().strip():
            QMessageBox.warning(self, "Relay Name Required", "Please enter a relay name.")
            return
        self.accept()

    def get_relay_data(self):
        return {
            "name": self.relay_name.text().strip(),
            "substation": self.substation.text().strip(),
            "remote_substation": self.remote_substation.text().strip(),
            "voltage": self.voltage.text().strip(),
            "data_source": self.data_source.text().strip(),
            "curve_type": self.curve_type.currentText(),
            "ctr": float(self.ctr.value()),
            "tap": float(self.tap.value()),
            "timedial": float(self.time_dial.value()),
            "instant": None if self.no_instant.isChecked() else float(self.instant.value()),
        }
