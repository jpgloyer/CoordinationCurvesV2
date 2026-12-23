from PyQt5.QtWidgets import (
    QAbstractItemView, QDialog, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QVBoxLayout
)
from PyQt5.QtCore import Qt


class FindIntersectionsDialog(QDialog):
    """Dialog to display intersection points found in a selected rectangle"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Find Intersections")
        self.setGeometry(300, 300, 1050, 600)
        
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
        
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(7)
        self.results_table.setHorizontalHeaderLabels([
            "Curve 1", "Curve 2", "Current (A)", "Time (s)", "Marker",
            "Horizontal Line", "Vertical Line"
        ])
        self.results_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.results_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.results_table.verticalHeader().setVisible(False)
        self.results_table.setVisible(False)
        header = self.results_table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, header.Stretch)
        header.setSectionResizeMode(1, header.Stretch)
        header.setSectionResizeMode(2, header.ResizeToContents)
        header.setSectionResizeMode(3, header.ResizeToContents)
        header.setSectionResizeMode(4, header.ResizeToContents)
        header.setSectionResizeMode(5, header.ResizeToContents)
        header.setSectionResizeMode(6, header.ResizeToContents)
        main_layout.addWidget(self.results_table)
        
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
        self.results_table.setRowCount(0)
        
        # Display results
        if intersections_data:
            self.results_label.setText(f"Found {len(intersections_data)} intersection point(s):")
            self.results_label.setVisible(True)
            self.results_table.setVisible(True)
            
            for x, y, curve1_name, curve2_name in sorted(intersections_data):
                row = self.results_table.rowCount()
                self.results_table.insertRow(row)
                self.results_table.setItem(row, 0, QTableWidgetItem(curve1_name))
                self.results_table.setItem(row, 1, QTableWidgetItem(curve2_name))

                current_item = QTableWidgetItem(f"{x:.0f}")
                current_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.results_table.setItem(row, 2, current_item)

                time_item = QTableWidgetItem(f"{y:.2f}")
                time_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.results_table.setItem(row, 3, time_item)

                marker_button = QPushButton("Add Marker")
                marker_button.setFixedHeight(26)
                marker_button.setStyleSheet(
                    "padding: 2px 10px; min-height: 0px;"
                )
                marker_button.clicked.connect(
                    lambda checked=False, point=(x, y, curve1_name, curve2_name),
                           button=marker_button: self.add_marker(point, button)
                )
                self.results_table.setCellWidget(row, 4, marker_button)

                for column, orientation in ((5, 'horizontal'), (6, 'vertical')):
                    line_button = QPushButton(f"Add {orientation.title()} Line")
                    line_button.setFixedHeight(26)
                    line_button.setStyleSheet("padding: 2px 10px; min-height: 0px;")
                    line_button.clicked.connect(
                        lambda checked=False, point=(x, y), direction=orientation,
                               button=line_button: self.add_line(point, direction, button)
                    )
                    self.results_table.setCellWidget(row, column, line_button)
                self.results_table.setRowHeight(row, 30)
        else:
            self.results_label.setText("No intersections found in the selected region.")
            self.results_label.setVisible(True)
            self.results_table.setVisible(False)

    def add_marker(self, intersection, button):
        """Add a plot marker for an intersection result."""
        if not self.parent_window:
            return

        x, y, curve1_name, curve2_name = intersection
        marker_name = f"({x:.0f} A, {y:.2f} s)"
        marker_curve = {
            'points': [(x, y)],
            'style': {
                'name': marker_name,
                'line_style': '-',
                'marker_style': 'x',
                'marker_size': 9,
                'color': '#d62728',
                'is_marker': True,
                'enabled': True
            },
            'params': {
                'data_source': 'Intersection'
            },
            'curve_id': self.parent_window.generate_curve_id()
        }
        self.parent_window.insert_curve_at(
            len(self.parent_window.curves_data), marker_curve
        )
        button.setText("Added")
        button.setEnabled(False)

    def add_line(self, point, orientation, button):
        if not self.parent_window:
            return

        x, y = point
        position = y if orientation == 'horizontal' else x
        self.parent_window.insert_line_curve(
            len(self.parent_window.curves_data), orientation, position, 'Intersection'
        )
        button.setText("Added")
        button.setEnabled(False)
