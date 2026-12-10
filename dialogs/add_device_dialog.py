from PyQt5.QtWidgets import QDialog, QFormLayout, QLineEdit, QComboBox, QSpinBox, QPushButton, QMessageBox, QVBoxLayout, QLabel, QHBoxLayout, QWidget
from PyQt5.QtCore import Qt
import math


class AddDeviceDialog(QDialog):
    """Dialog to add a new device with type-specific fields"""
    def __init__(self, parent=None, device_data=None):
        super().__init__(parent)
        self.setWindowTitle("Add Device" if device_data is None else "Edit Device")
        self.setGeometry(300, 300, 500, 400)
        
        # Store device data for editing
        self.device_data = device_data or {}
        
        main_layout = QVBoxLayout()
        form_layout = QFormLayout()
        
        # Device name
        self.name_edit = QLineEdit()
        self.name_edit.setText(self.device_data.get('name', ''))
        form_layout.addRow("Device Name:", self.name_edit)
        
        # Device type
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Transformer Differential", "Transformer Overcurrent", "Line Relay"])
        current_type = self.device_data.get('type', 'Transformer Differential')
        index = self.type_combo.findText(current_type)
        if index >= 0:
            self.type_combo.setCurrentIndex(index)
        self.type_combo.currentTextChanged.connect(self.on_type_changed)
        form_layout.addRow("Device Type:", self.type_combo)
        
        main_layout.addLayout(form_layout)
        
        # Container for type-specific fields
        self.specific_fields_widget = QWidget()
        self.specific_fields_layout = QFormLayout()
        self.specific_fields_widget.setLayout(self.specific_fields_layout)
        main_layout.addWidget(self.specific_fields_widget)

        # Button to generate damage curve from transformer differential fields
        self.add_damage_curve_btn = QPushButton("Add Damage Curve")
        self.add_damage_curve_btn.clicked.connect(self.add_damage_curve)
        main_layout.addWidget(self.add_damage_curve_btn)
        
        # Create field widgets (will be shown/hidden based on type)
        self.max_mva_edit = QLineEdit()
        self.max_mva_edit.setText(str(self.device_data.get('max_mva', '')))
        
        self.low_side_voltage_edit = QLineEdit()
        self.low_side_voltage_edit.setText(str(self.device_data.get('low_side_voltage', '')))
        
        self.high_side_voltage_edit = QLineEdit()
        self.high_side_voltage_edit.setText(str(self.device_data.get('high_side_voltage', '')))
        
        self.transformer_impedance_edit = QLineEdit()
        self.transformer_impedance_edit.setText(str(self.device_data.get('transformer_impedance', '')))

        # Impedance reference MVA (optional, same row as impedance)
        self.impedance_at_mva_edit = QLineEdit()
        self.impedance_at_mva_edit.setText(str(self.device_data.get('impedance_at_mva', '')))

        # Additional transformer differential fields
        self.ctr1_edit = QLineEdit()
        self.ctr1_edit.setText(str(self.device_data.get('ctr1', '')))

        self.ctr2_edit = QLineEdit()
        self.ctr2_edit.setText(str(self.device_data.get('ctr2', '')))

        self.c1_edit = QLineEdit()
        self.c1_edit.setText(str(self.device_data.get('c1', '')))

        self.c2_edit = QLineEdit()
        self.c2_edit.setText(str(self.device_data.get('c2', '')))

        self.in_edit = QLineEdit()
        self.in_edit.setText(str(self.device_data.get('in', '')))

        self.margin_edit = QLineEdit()
        self.margin_edit.setText(str(self.device_data.get('margin', '')))

        self.ground_pu_factor_edit = QLineEdit()
        self.ground_pu_factor_edit.setText(str(self.device_data.get('ground_pu_factor', '')))
        
        # Buttons
        button_layout = QHBoxLayout()
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(ok_btn)
        button_layout.addWidget(cancel_btn)
        
        main_layout.addStretch()
        main_layout.addLayout(button_layout)
        self.setLayout(main_layout)
        cancel_btn.setFocus()  # Set default focus to Cancel button
        
        # Initialize fields based on current type
        self.on_type_changed(self.type_combo.currentText())
    
    def on_type_changed(self, device_type):
        """Show/hide fields based on device type"""
        # Clear existing fields
        while self.specific_fields_layout.count():
            child = self.specific_fields_layout.takeAt(0)
            if child.widget():
                child.widget().setParent(None)
        
        # Add fields based on type
        if device_type == "Transformer Differential":
            self.specific_fields_layout.addRow("Max MVA:", self.max_mva_edit)
            self.specific_fields_layout.addRow("Low Side (kV):", self.low_side_voltage_edit)
            self.specific_fields_layout.addRow("High Side (kV):", self.high_side_voltage_edit)

            # Impedance row with @ MVA on the right
            impedance_row = QWidget()
            imp_layout = QHBoxLayout()
            imp_layout.setContentsMargins(0, 0, 0, 0)
            imp_layout.addWidget(self.transformer_impedance_edit)
            imp_layout.addWidget(QLabel("@ MVA"))
            imp_layout.addWidget(self.impedance_at_mva_edit)
            impedance_row.setLayout(imp_layout)
            self.specific_fields_layout.addRow("Transformer Impedance:", impedance_row)

            # Additional fields
            self.specific_fields_layout.addRow("CTR1:", self.ctr1_edit)
            self.specific_fields_layout.addRow("CTR2:", self.ctr2_edit)
            self.specific_fields_layout.addRow("C1:", self.c1_edit)
            self.specific_fields_layout.addRow("C2:", self.c2_edit)
            self.specific_fields_layout.addRow("IN:", self.in_edit)
            self.specific_fields_layout.addRow("Margin:", self.margin_edit)
            self.specific_fields_layout.addRow("Ground P/U Factor:", self.ground_pu_factor_edit)

            # Show button for this type
            self.add_damage_curve_btn.setVisible(True)
        else:
            # Hide button for non-differential types
            self.add_damage_curve_btn.setVisible(False)
    
    def get_device_data(self):
        """Return the device data as a dictionary"""
        data = {
            'name': self.name_edit.text().strip(),
            'type': self.type_combo.currentText()
        }
        
        # Add type-specific fields
        if data['type'] == "Transformer Differential":
            max_mva_text = self.max_mva_edit.text().strip()
            low_voltage_text = self.low_side_voltage_edit.text().strip()
            high_voltage_text = self.high_side_voltage_edit.text().strip()
            impedance_text = self.transformer_impedance_edit.text().strip()
            impedance_at_mva_text = self.impedance_at_mva_edit.text().strip()
            ctr1_text = self.ctr1_edit.text().strip()
            ctr2_text = self.ctr2_edit.text().strip()
            c1_text = self.c1_edit.text().strip()
            c2_text = self.c2_edit.text().strip()
            in_text = self.in_edit.text().strip()
            margin_text = self.margin_edit.text().strip()
            ground_pu_factor_text = self.ground_pu_factor_edit.text().strip()
            
            if max_mva_text:
                try:
                    data['max_mva'] = float(max_mva_text)
                except ValueError:
                    data['max_mva'] = max_mva_text
            
            if low_voltage_text:
                try:
                    data['low_side_voltage'] = float(low_voltage_text)
                except ValueError:
                    data['low_side_voltage'] = low_voltage_text
            
            if high_voltage_text:
                try:
                    data['high_side_voltage'] = float(high_voltage_text)
                except ValueError:
                    data['high_side_voltage'] = high_voltage_text
            
            if impedance_text:
                try:
                    data['transformer_impedance'] = float(impedance_text)
                except ValueError:
                    data['transformer_impedance'] = impedance_text

            if impedance_at_mva_text:
                try:
                    data['impedance_at_mva'] = float(impedance_at_mva_text)
                except ValueError:
                    data['impedance_at_mva'] = impedance_at_mva_text

            if ctr1_text:
                try:
                    data['ctr1'] = float(ctr1_text)
                except ValueError:
                    data['ctr1'] = ctr1_text

            if ctr2_text:
                try:
                    data['ctr2'] = float(ctr2_text)
                except ValueError:
                    data['ctr2'] = ctr2_text

            if c1_text:
                try:
                    data['c1'] = float(c1_text)
                except ValueError:
                    data['c1'] = c1_text

            if c2_text:
                try:
                    data['c2'] = float(c2_text)
                except ValueError:
                    data['c2'] = c2_text

            if in_text:
                try:
                    data['in'] = float(in_text)
                except ValueError:
                    data['in'] = in_text

            if margin_text:
                try:
                    data['margin'] = float(margin_text)
                except ValueError:
                    data['margin'] = margin_text

            if ground_pu_factor_text:
                try:
                    data['ground_pu_factor'] = float(ground_pu_factor_text)
                except ValueError:
                    data['ground_pu_factor'] = ground_pu_factor_text
        
        return data

    def add_damage_curve(self):
        """Create and add a damage curve to the parent plot using current fields"""
        parent = self.parent()
        if not parent:
            return
        # Only valid for transformer differential
        if self.type_combo.currentText() != "Transformer Differential":
            QMessageBox.warning(self, "Warning", "Damage Curve is only available for Transformer Differential devices.")
            return
        # Gather required values
        try:
            mva_at = float(self.impedance_at_mva_edit.text().strip())
            lv_kv = float(self.low_side_voltage_edit.text().strip())
            z_percent = float(self.transformer_impedance_edit.text().strip())
        except ValueError:
            QMessageBox.warning(self, "Warning", "Please enter numeric values for @ MVA, Low Side Voltage, and Transformer Impedance.")
            return
        if lv_kv == 0 or z_percent == 0:
            QMessageBox.warning(self, "Warning", "Low Side Voltage and Transformer Impedance must be non-zero.")
            return

        x3 = (mva_at * 1_000_000.0) / (lv_kv * 1000.0 * math.sqrt(3) * z_percent)
        # Points per specification
        points = [
            (x3/2, 10.0),
            (x3/2, 8.0),
            (x3, 2.0)
        ]

        device_name = self.name_edit.text().strip() or "Device"
        curve_name = f"{device_name} Damage Curve"

        curve_entry = {
            'points': points,
            'style': {
                'name': curve_name,
                'line_style': '-',
                'marker_size': 1,
                'marker_style': 'o',
                'color': parent.generate_random_color(),
                'enabled': True
            },
            'params': {
                'curve_type': 'custom',
                'source_device': device_name
            }
        }

        try:
            parent.add_damage_curve_from_device(curve_entry)
            QMessageBox.information(self, "Damage Curve", "Damage curve added to plot.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to add damage curve: {e}")
