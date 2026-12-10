from PyQt5.QtWidgets import QDialog, QFormLayout, QLineEdit, QDoubleSpinBox, QColorDialog, QPushButton, QComboBox, QSpinBox
from PyQt5.QtGui import QColor


class CurveFormatDialog(QDialog):
    def __init__(self, curve_name="", parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Format {curve_name}")
        self.setGeometry(200, 200, 400, 350)
        
        layout = QFormLayout()
        
        # Line style
        self.line_style = QComboBox()
        self.line_style.addItems(['-', '--', '-.', ':'])
        layout.addRow("Line Style:", self.line_style)
        
        # Marker size
        self.marker_size = QSpinBox()
        self.marker_size.setMinimum(1)
        self.marker_size.setMaximum(20)
        self.marker_size.setValue(6)
        layout.addRow("Marker Size:", self.marker_size)
        
        # Marker style
        self.marker_style = QComboBox()
        self.marker_style.addItems(['None', 'o', 's', '^', 'v', 'd', '*', '+', 'x'])
        layout.addRow("Marker Style:", self.marker_style)
        
        # Color
        self.color_btn = QPushButton("Choose Color")
        self.color_btn.clicked.connect(self.choose_color)
        self.selected_color = '#1f77b4'  # default matplotlib blue
        self.update_color_button()
        layout.addRow("Color:", self.color_btn)
        
        # OK button
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.accept)
        layout.addRow(ok_btn)
        
        self.setLayout(layout)
    
    def choose_color(self):
        color = QColorDialog.getColor(QColor(self.selected_color), self, "Choose Curve Color")
        if color.isValid():
            self.selected_color = color.name()
            self.update_color_button()
    
    def update_color_button(self):
        self.color_btn.setStyleSheet(f"background-color: {self.selected_color};")
