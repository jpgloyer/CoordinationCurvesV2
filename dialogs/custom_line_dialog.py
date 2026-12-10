from PyQt5.QtWidgets import QDialog, QFormLayout, QLineEdit, QDoubleSpinBox, QPushButton, QLabel, QHBoxLayout
from PyQt5.QtCore import Qt


class CustomLineDialog(QDialog):
    """Dialog to add a custom line defined by two points"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Custom Line")
        self.setGeometry(300, 300, 400, 250)

        layout = QFormLayout()
        layout.addWidget(QLabel("Define a line with two points:"))
        self.data_source = QLineEdit()
        layout.addRow("Data Source:", self.data_source)
        
        # Point 1
        layout.addWidget(QLabel("Point 1:"))
        self.x1 = QDoubleSpinBox()
        self.x1.setDecimals(6)
        self.x1.setRange(0.0001, 1e12)
        self.x1.setValue(10.0)
        layout.addRow("X1 (Current A):", self.x1)
        
        self.y1 = QDoubleSpinBox()
        self.y1.setDecimals(6)
        self.y1.setRange(0.0001, 1e12)
        self.y1.setValue(0.1)
        layout.addRow("Y1 (Time S):", self.y1)
        
        # Point 2
        layout.addWidget(QLabel("Point 2:"))
        self.x2 = QDoubleSpinBox()
        self.x2.setDecimals(6)
        self.x2.setRange(0.0001, 1e12)
        self.x2.setValue(1000.0)
        layout.addRow("X2 (Current A):", self.x2)
        
        self.y2 = QDoubleSpinBox()
        self.y2.setDecimals(6)
        self.y2.setRange(0.0001, 1e12)
        self.y2.setValue(1.0)
        layout.addRow("Y2 (Time S):", self.y2)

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

    def get_points(self):
        """Return the two points defining the line"""
        return [(self.x1.value(), self.y1.value()), (self.x2.value(), self.y2.value())]
