from PyQt5.QtWidgets import QDialog, QFormLayout, QLineEdit, QSpinBox, QPushButton, QMessageBox, QLabel, QScrollArea, QVBoxLayout, QWidget
from PyQt5.QtCore import Qt
import numpy as np


class FindIntersectionsDialog(QDialog):
    """Dialog to display intersection points found in a selected rectangle"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Find Intersections")
        self.setGeometry(300, 300, 500, 600)
        
        self.parent_window = parent
        self.intersections_data = []  # Store results: [(x, y, curve1_name, curve2_name), ...]
        
        main_layout = QVBoxLayout()
        
        # Instructions
        instructions = QLabel("Draw a rectangle on the plot to find all intersection points within that area.\n\nIntersections will be listed below once you complete your selection.")
        instructions.setWordWrap(True)
        main_layout.addWidget(instructions)
        
        # Results section
        self.results_label = QLabel("Intersection Results:")
        self.results_label.setVisible(False)
        main_layout.addWidget(self.results_label)
        
        self.results_form = QFormLayout()
        self.results_widget = QWidget()
        self.results_widget.setLayout(self.results_form)
        self.results_scroll = QScrollArea()
        self.results_scroll.setWidget(self.results_widget)
        self.results_scroll.setWidgetResizable(True)
        self.results_scroll.setVisible(False)
        main_layout.addWidget(self.results_scroll)
        
        # Close button
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.close)
        main_layout.addWidget(close_btn)
        
        self.setLayout(main_layout)
        close_btn.setFocus()  # Set default focus to Close button
    
    def closeEvent(self, event):
        """Handle dialog close - disable intersection mode"""
        if self.parent_window:
            self.parent_window.intersection_mode = False
        event.accept()
    
    def display_intersections(self, intersections_data):
        """Display the found intersections"""
        self.intersections_data = intersections_data
        
        # Clear previous results
        while self.results_form.count():
            self.results_form.removeRow(0)
        
        # Display results
        if intersections_data:
            self.results_label.setText(f"Found {len(intersections_data)} intersection point(s):")
            self.results_label.setVisible(True)
            self.results_scroll.setVisible(True)
            
            for i, (x, y, curve1_name, curve2_name) in enumerate(sorted(intersections_data), 1):
                pair_label = QLabel(f"{curve1_name} ∩ {curve2_name}")
                pair_label.setStyleSheet("font-weight: bold;")
                self.results_form.addRow(f"Intersection {i}:", pair_label)
                
                x_field = QLineEdit()
                x_field.setText(f"{x:.6f}")
                x_field.setReadOnly(True)
                
                y_field = QLineEdit()
                y_field.setText(f"{y:.6f}")
                y_field.setReadOnly(True)
                
                self.results_form.addRow("  Current (A):", x_field)
                self.results_form.addRow("  Time (S):", y_field)
        else:
            self.results_label.setText("No intersections found in the selected region.")
            self.results_label.setVisible(True)
            self.results_scroll.setVisible(False)
