from PyQt5.QtWidgets import QDialog, QFormLayout, QLineEdit, QDoubleSpinBox, QPushButton, QMessageBox, QLabel, QHBoxLayout
from PyQt5.QtCore import Qt


class LineDialog(QDialog):
    """Dialog to add a horizontal or vertical line"""
    def __init__(self, line_type='Horizontal', parent=None):
        super().__init__(parent)
        self.line_type = line_type
        self.setWindowTitle(f"Add {line_type} Line")
        self.setGeometry(300, 300, 350, 150)

        layout = QFormLayout()
        self.data_source = QLineEdit()
        layout.addRow("Data Source:", self.data_source)
        
        if line_type == "Horizontal":
            layout.addWidget(QLabel("Enter Y coordinate for horizontal line"))
            label_text = "Y Value (Time S):"
        else:
            layout.addWidget(QLabel("Enter X coordinate for vertical line"))
            label_text = "X Value (Current A):"
        
        # Position input
        self.position = QDoubleSpinBox()
        self.position.setDecimals(6)
        self.position.setRange(0.0, 1e12)
        self.position.setValue(1.0)
        layout.addRow(label_text, self.position)

        # OK and Cancel buttons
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

    def get_position(self):
        return self.position.value()
