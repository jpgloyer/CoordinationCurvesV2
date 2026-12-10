from PyQt5.QtWidgets import QDialog, QFormLayout, QLineEdit, QDoubleSpinBox, QPushButton, QMessageBox, QVBoxLayout, QLabel, QCheckBox, QHBoxLayout, QScrollArea, QWidget
from PyQt5.QtCore import Qt


class CreateChildCurveDialog(QDialog):
    """Dialog to create a child curve from a parent SEL curve with parameter locking"""
    def __init__(self, parent_params, parent_name, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Create Child Curve - {parent_name}")
        self.setGeometry(300, 300, 500, 550)
        
        self.parent_params = parent_params
        self.parent_name = parent_name
        self.locked_parameters = {}  # Track which parameters are locked
        
        main_layout = QVBoxLayout()
        
        # Curve name input
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel("Child Curve Name:"))
        self.child_name_edit = QLineEdit()
        self.child_name_edit.setPlaceholderText(f"{parent_name} - Child 1")
        name_layout.addWidget(self.child_name_edit)
        main_layout.addLayout(name_layout)
        
        # Parent info label
        parent_info = QLabel(f"Parent: {parent_name}")
        parent_info.setStyleSheet("color: #666666; font-style: italic;")
        main_layout.addWidget(parent_info)
        
        # Parameter locking section
        params_label = QLabel("Parameter Locking")
        params_label.setStyleSheet("font-weight: bold; font-size: 11px;")
        main_layout.addWidget(params_label)
        
        # Create a scrollable area for parameters
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout()
        scroll_layout.setContentsMargins(0, 0, 0, 0)
        
        # Parameters to lock (all SEL curve parameters except name)
        self.lock_checkboxes = {}
        parameters = [
            ('curve_type', 'Curve Type', parent_params.get('curve_type', 'SEL-U1')),
            ('ctr', 'CTR', f"{parent_params.get('ctr', 1):.0f}"),
            ('tap', 'Tap', f"{parent_params.get('tap', 0.1):.2f}"),
            ('timedial', 'TimeDial', f"{parent_params.get('timedial', 1.0):.2f}"),
            ('instant', 'Instant Trip', f"{parent_params.get('instant', 10.0):.1f}" if parent_params.get('instant') is not None else "N/A"),
            ('density', 'Point Density', f"{parent_params.get('density', 50)}"),
            ('current_a', 'Current In - A', f"{parent_params.get('current_a', 1.0):.1f}"),
            ('current_relay', 'Current In - Relay', f"{parent_params.get('current_relay', 1.0):.1f}"),
        ]
        
        for param_key, param_label, param_value in parameters:
            param_layout = QHBoxLayout()
            
            checkbox = QCheckBox("Lock")
            checkbox.setToolTip(f"Lock this parameter to parent's value ({param_value})")
            self.lock_checkboxes[param_key] = checkbox
            param_layout.addWidget(checkbox)
            
            label = QLabel(param_label)
            label.setMinimumWidth(150)
            param_layout.addWidget(label)
            
            value_label = QLabel(f"= {param_value}")
            value_label.setStyleSheet("color: #0066CC; font-weight: bold;")
            param_layout.addWidget(value_label)
            
            param_layout.addStretch()
            scroll_layout.addLayout(param_layout)
        
        scroll_widget.setLayout(scroll_layout)
        scroll_area.setWidget(scroll_widget)
        main_layout.addWidget(scroll_area)
        
        # Info text
        info_text = QLabel(
            "✓ Locked parameters will always equal the parent's value.\n"
            "✓ Unlocked parameters can be modified independently.\n"
            "✓ Child curve redraws when parent is updated."
        )
        info_text.setStyleSheet("color: #666666; font-size: 10px; margin: 10px 0px;")
        info_text.setWordWrap(True)
        main_layout.addWidget(info_text)
        
        # Buttons
        button_layout = QHBoxLayout()
        create_btn = QPushButton("Create Child Curve")
        create_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(create_btn)
        button_layout.addWidget(cancel_btn)
        main_layout.addLayout(button_layout)
        
        self.setLayout(main_layout)
        cancel_btn.setFocus()  # Set default focus to Cancel button
    
    def get_locked_parameters(self):
        """Return set of parameter keys that are locked to parent"""
        locked = set()
        for param_key, checkbox in self.lock_checkboxes.items():
            if checkbox.isChecked():
                locked.add(param_key)
        return locked
    
    def get_child_name(self):
        """Return the child curve name"""
        name = self.child_name_edit.text().strip()
        return name if name else f"{self.parent_name} - Child"
