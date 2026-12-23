from PyQt5.QtWidgets import QDialog, QPushButton, QFormLayout, QLineEdit, QColorDialog, QMessageBox, QComboBox, QSpinBox, QDoubleSpinBox, QLabel, QHBoxLayout
from PyQt5.QtGui import QColor
from PyQt5.QtCore import Qt


class FormatDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Chart Formatting")
        self.setGeometry(200, 200, 400, 350)
        
        layout = QFormLayout()
        
        # Grid
        self.grid_enabled = QComboBox()
        self.grid_enabled.addItems(['On', 'Off'])
        layout.addRow("Grid:", self.grid_enabled)
        
        # Grid alpha
        self.grid_alpha = QSpinBox()
        self.grid_alpha.setMinimum(0)
        self.grid_alpha.setMaximum(100)
        self.grid_alpha.setValue(30)
        layout.addRow("Grid Opacity (%):", self.grid_alpha)

        self.legend_location = QComboBox()
        for location in (
            'upper left', 'upper right', 'lower left', 'lower right',
            'upper center', 'lower center', 'center left', 'center right',
            'center', 'best'
        ):
            self.legend_location.addItem(location.title(), location)
        layout.addRow("Legend Location:", self.legend_location)

        # Axis bounds (spin boxes with defaults)
        self.xmin = QSpinBox()
        self.xmin.setMinimum(1)
        self.xmin.setMaximum(100000)
        self.xmin.setValue(10)
        self.xmin.setSingleStep(1)
        layout.addRow("X min (Current A):", self.xmin)

        self.xmax = QSpinBox()
        self.xmax.setMinimum(1)
        self.xmax.setMaximum(100000)
        self.xmax.setValue(10000)
        self.xmax.setSingleStep(1)
        layout.addRow("X max (Current A):", self.xmax)

        self.ymin = QDoubleSpinBox()
        self.ymin.setMinimum(0.001)
        self.ymin.setMaximum(100)
        self.ymin.setValue(0.01)
        self.ymin.setDecimals(2)
        self.ymin.setSingleStep(0.01)
        layout.addRow("Y min (Time S):", self.ymin)

        self.ymax = QDoubleSpinBox()
        self.ymax.setMinimum(0.001)
        self.ymax.setMaximum(1000)
        self.ymax.setValue(10)
        self.ymax.setDecimals(2)
        self.ymax.setSingleStep(0.1)
        layout.addRow("Y max (Time S):", self.ymax)
        
        # Text Size section
        text_size_label = QLabel("Font Sizes")
        text_size_label.setProperty("section", True)
        layout.addRow(text_size_label)
        
        # Title font size
        self.title_fontsize = QDoubleSpinBox()
        self.title_fontsize.setMinimum(8)
        self.title_fontsize.setMaximum(50)
        self.title_fontsize.setValue(18)
        self.title_fontsize.setDecimals(2)
        self.title_fontsize.setSingleStep(0.5)
        layout.addRow("Title:", self.title_fontsize)
        
        # Axis labels font size
        self.label_fontsize = QDoubleSpinBox()
        self.label_fontsize.setMinimum(8)
        self.label_fontsize.setMaximum(50)
        self.label_fontsize.setValue(14)
        self.label_fontsize.setDecimals(2)
        self.label_fontsize.setSingleStep(0.5)
        layout.addRow("Axis Label:", self.label_fontsize)
        
        # Tick labels font size
        self.tick_fontsize = QDoubleSpinBox()
        self.tick_fontsize.setMinimum(8)
        self.tick_fontsize.setMaximum(50)
        self.tick_fontsize.setValue(11)
        self.tick_fontsize.setDecimals(2)
        self.tick_fontsize.setSingleStep(0.5)
        layout.addRow("Ticks:", self.tick_fontsize)
        
        # Legend font size
        self.legend_fontsize = QDoubleSpinBox()
        self.legend_fontsize.setMinimum(8)
        self.legend_fontsize.setMaximum(50)
        self.legend_fontsize.setValue(11)
        self.legend_fontsize.setDecimals(2)
        self.legend_fontsize.setSingleStep(0.5)
        layout.addRow("Legend:", self.legend_fontsize)
        
        # Button layout with Apply and Close
        button_layout = QHBoxLayout()
        self.apply_btn = QPushButton("Apply")
        self.apply_btn.clicked.connect(self.apply_changes)
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.reject)
        button_layout.addWidget(self.apply_btn)
        button_layout.addWidget(close_btn)
        layout.addRow(button_layout)
        
        self.setLayout(layout)
        self.parent_window = parent
        close_btn.setFocus()  # Set default focus to Close button
    
    def apply_changes(self):
        # Store current values for parent to retrieve
        self.accepted_changes = True
