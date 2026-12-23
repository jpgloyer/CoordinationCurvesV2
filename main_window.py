import sys
import json
import subprocess
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout, 
                             QVBoxLayout, QLabel, QPushButton, QListWidget, 
                             QTextEdit, QMessageBox, QListWidgetItem, QDialog,
                             QSpinBox, QComboBox, QColorDialog, QFormLayout, QLineEdit,
                             QFileDialog, QStackedWidget, QRadioButton, QDoubleSpinBox,
                             QCheckBox, QMenu, QScrollArea, QTabWidget, QSplitter, QSizePolicy,
                             QInputDialog, QAction)
from PyQt5.QtCore import Qt, QEvent, QSize
from PyQt5.QtGui import (QFont, QColor, QCursor, QKeySequence, QPainter, QPixmap,
                         QTransform, QIcon, QFontMetrics)
from PyQt5.QtWidgets import QApplication as QApp
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, NullFormatter
from matplotlib.widgets import RectangleSelector
import numpy as np
import math
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Image, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader
import io
import os
from html import escape
from custom_log_ticker import CustomLogTicker
from widgets import CurvesListWidget
from dialogs import (
    FormatDialog, SaveViewDialog, RecallViewDialog, ReportOptionsDialog,
    CurveFormatDialog, AddDeviceDialog, AddCurveDialog, CustomLineDialog,
    LineDialog, EditCustomCurveDialog, EditCurveDialog, RelayDialog,
    EditTransformerDamageCurveDialog, EditLineCurveDialog, FindIntersectionsDialog,
    TimeDifferenceDialog
)

#Note to AI agents: This app version should be incremented every time the program is converted to an executable using pyinstaller. Increment AFTER the conversion.
APP_VERSION = "v.1" #preliminary

APPLICATION_STYLE = """
QWidget {
    color: #243247;
    font-family: "Segoe UI";
    font-size: 10pt;
}
QMainWindow, QDialog {
    background: #f4f6f9;
}
QMenuBar {
    background: #ffffff;
    border-bottom: 1px solid #d9e0ea;
    padding: 2px 6px;
}
QMenuBar::item {
    padding: 6px 10px;
    background: transparent;
}
QMenuBar::item:selected {
    background: #eaf1fb;
    border-radius: 4px;
}
QMenu {
    background: #ffffff;
    border: 1px solid #d9e0ea;
    padding: 5px;
}
QMenu::item {
    padding: 7px 28px 7px 10px;
}
QMenu::item:selected {
    background: #eaf1fb;
}
QPushButton {
    min-height: 30px;
    padding: 5px 13px;
    background: #ffffff;
    border: 1px solid #c8d2df;
    border-radius: 5px;
    font-weight: 600;
}
QPushButton:hover {
    background: #f1f6fc;
    border-color: #8ca8ca;
}
QPushButton:pressed {
    background: #e3ecf7;
}
QPushButton:focus {
    border-color: #2f6fb2;
}
QPushButton[primary="true"] {
    color: #ffffff;
    background: #2f6fb2;
    border-color: #2f6fb2;
}
QPushButton[primary="true"]:hover {
    background: #275f99;
    border-color: #275f99;
}
QPushButton[danger="true"] {
    color: #a53c3c;
}
QLineEdit, QTextEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    min-height: 26px;
    background: #ffffff;
    border: 1px solid #c8d2df;
    border-radius: 4px;
    padding: 3px 7px;
    selection-background-color: #2f6fb2;
}
QLineEdit:focus, QTextEdit:focus, QSpinBox:focus,
QDoubleSpinBox:focus, QComboBox:focus {
    border-color: #2f6fb2;
}
QListWidget {
    background: #ffffff;
    border: 1px solid #d5dde8;
    border-radius: 6px;
    padding: 4px;
    outline: none;
}
QListWidget::item {
    min-height: 28px;
    border-radius: 4px;
    padding: 2px;
}
QListWidget::item:selected {
    color: #1d4f83;
    background: #e7f0fb;
    border: 1px solid #bed2e9;
}
QTabWidget::pane {
    background: #ffffff;
    border: 1px solid #d5dde8;
}
QTabBar::tab {
    min-width: 82px;
    min-height: 28px;
    padding: 7px 10px;
    color: #58677a;
    background: #edf1f5;
    border: 1px solid #d5dde8;
}
QTabBar::tab:selected {
    color: #1f5e9c;
    background: #ffffff;
    font-weight: 600;
}
QTabBar::tab:hover:!selected {
    background: #e5ebf2;
}
QSplitter::handle {
    background: #dce3ec;
}
QStatusBar {
    background: #ffffff;
    color: #667589;
    border-top: 1px solid #d5dde8;
}
QLabel[section="true"] {
    color: #34445a;
    font-size: 11pt;
    font-weight: 600;
    padding-top: 6px;
}
QLabel[dialogHeading="true"] {
    color: #243247;
    font-size: 17pt;
    font-weight: 600;
}
QLabel[helperText="true"] {
    color: #68768a;
    font-size: 9pt;
}
QFrame[curveOption="true"] {
    background: #ffffff;
    border: 1px solid #d5dde8;
    border-radius: 7px;
}
QFrame[curveOption="true"]:hover {
    background: #f7faff;
    border-color: #8ca8ca;
}
QRadioButton[curveOptionTitle="true"] {
    font-size: 11pt;
    font-weight: 600;
}
"""

DARK_APPLICATION_STYLE = """
QWidget {
    color: #e4eaf2;
    font-family: "Segoe UI";
    font-size: 10pt;
    background: #1f242c;
}
QMainWindow, QDialog {
    background: #1f242c;
}
QMenuBar {
    background: #252b34;
    border-bottom: 1px solid #3a424e;
    padding: 2px 6px;
}
QMenuBar::item {
    padding: 6px 10px;
    background: transparent;
}
QMenuBar::item:selected {
    background: #37475b;
    border-radius: 4px;
}
QMenu {
    background: #252b34;
    border: 1px solid #46515f;
    padding: 5px;
}
QMenu::item {
    padding: 7px 28px 7px 10px;
}
QMenu::item:selected {
    background: #37475b;
}
QPushButton {
    min-height: 30px;
    padding: 5px 13px;
    color: #e4eaf2;
    background: #303741;
    border: 1px solid #4b5664;
    border-radius: 5px;
    font-weight: 600;
}
QPushButton:hover {
    background: #3a4451;
    border-color: #6f8eaf;
}
QPushButton:pressed {
    background: #263544;
}
QPushButton:focus {
    border-color: #69a5de;
}
QPushButton:disabled {
    color: #7f8995;
    background: #292f38;
}
QPushButton[primary="true"] {
    color: #ffffff;
    background: #347fbd;
    border-color: #347fbd;
}
QPushButton[primary="true"]:hover {
    background: #4392d0;
    border-color: #4392d0;
}
QPushButton[danger="true"] {
    color: #ff9e9e;
}
QLineEdit, QTextEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    min-height: 26px;
    color: #edf2f8;
    background: #292f38;
    border: 1px solid #4b5664;
    border-radius: 4px;
    padding: 3px 7px;
    selection-background-color: #347fbd;
}
QLineEdit:focus, QTextEdit:focus, QSpinBox:focus,
QDoubleSpinBox:focus, QComboBox:focus {
    border-color: #69a5de;
}
QListWidget, QTableWidget {
    color: #e4eaf2;
    background: #252b34;
    border: 1px solid #46515f;
    border-radius: 6px;
    padding: 4px;
    outline: none;
    gridline-color: #3d4652;
}
QListWidget::item {
    min-height: 28px;
    border-radius: 4px;
    padding: 2px;
}
QListWidget::item:selected, QTableWidget::item:selected {
    color: #eef6ff;
    background: #3a526b;
    border: 1px solid #5b7d9f;
}
QHeaderView::section {
    color: #e4eaf2;
    background: #303741;
    border: 1px solid #46515f;
    padding: 4px;
}
QTabWidget::pane {
    background: #252b34;
    border: 1px solid #46515f;
}
QTabBar::tab {
    min-width: 82px;
    min-height: 28px;
    padding: 7px 10px;
    color: #b8c2cf;
    background: #303741;
    border: 1px solid #46515f;
}
QTabBar::tab:selected {
    color: #8ec8ff;
    background: #252b34;
    font-weight: 600;
}
QTabBar::tab:hover:!selected {
    background: #3a4451;
}
QSplitter::handle {
    background: #3a424e;
}
QStatusBar {
    background: #252b34;
    color: #aab6c4;
    border-top: 1px solid #46515f;
}
QLabel[section="true"] {
    color: #dce5ef;
    font-size: 11pt;
    font-weight: 600;
    padding-top: 6px;
}
QLabel[dialogHeading="true"] {
    color: #eef4fa;
    font-size: 17pt;
    font-weight: 600;
    background: transparent;
}
QLabel[helperText="true"] {
    color: #aab6c4;
    font-size: 9pt;
    background: transparent;
}
QFrame[curveOption="true"] {
    background: #252b34;
    border: 1px solid #46515f;
    border-radius: 7px;
}
QFrame[curveOption="true"]:hover {
    background: #303a46;
    border-color: #6f8eaf;
}
QRadioButton[curveOptionTitle="true"] {
    color: #edf2f8;
    background: transparent;
    font-size: 11pt;
    font-weight: 600;
}
"""


def clockwise_tab_icon(text, font, color):
    """Create a clockwise-rotated tab label for use as a tab icon."""
    metrics = QFontMetrics(font)
    text_width = metrics.horizontalAdvance(text)
    text_height = metrics.height()
    pixmap = QPixmap(text_width + 8, text_height + 8)
    pixmap.fill(Qt.transparent)

    painter = QPainter(pixmap)
    painter.setFont(font)
    painter.setPen(QColor(color))
    painter.drawText(pixmap.rect(), Qt.AlignCenter, text)
    painter.end()
    return pixmap.transformed(QTransform().rotate(90), Qt.SmoothTransformation)


class LogLogPlotter(QMainWindow):
    def __init__(self):
        super().__init__()
        self.dark_mode = True
        application = QApplication.instance()
        if application:
            application.setStyle("Fusion")
            application.setStyleSheet(DARK_APPLICATION_STYLE)
        self._set_project_window_title()
        
        # Check if a project file was provided as command-line argument
        initial_project_file = None
        if len(sys.argv) > 1:
            initial_project_file = sys.argv[1]
        
        # Unified curve data structure: list of {points, style, params}
        self.curves_data = []
        self.relays_data = []
        self.devices_data = []  # Store device information
        self.current_project_file = None  # Track the currently loaded/saved project file
        self.report_options = {}  # Store report options
        self.saved_views = {}  # Store saved plot views (name -> view state)
        self.current_view_title = "Coordination Curves"  # Store the current view name for the graph title
        self.analysis_dialogs = []  # Store references to non-modal analysis dialogs
        
        # Format settings
        self.line_style = '-'
        self.marker_size = 1
        self.marker_style = 'o'
        self.grid_enabled = True
        self.grid_alpha = 0.3
        # Axis bounds (default values)
        self.xmin = 10
        self.xmax = 15000
        self.ymin = 0.01
        self.ymax = 15
        # Text size settings
        self.title_fontsize = 18
        self.label_fontsize = 14
        self.tick_fontsize = 11
        self.legend_fontsize = 11
        self.legend_location = 'upper left'

        # Box zoom feature
        self.rect_selector = None  # Will be initialized when canvas is created
        self.intersection_mode = False  # Flag for intersection selection mode
        self.intersection_dialog = None  # Reference to intersection dialog
        # Track bounds separately: file bounds vs format bounds vs current zoom bounds
        self.file_xmin = 10
        self.file_xmax = 15000
        self.file_ymin = 0.01
        self.file_ymax = 15
        self.format_xmin = 10
        self.format_xmax = 15000
        self.format_ymin = 0.01
        self.format_ymax = 15
        
        # Create menu bar
        self.create_menu_bar()
        
        # Create status bar
        self.statusBar().showMessage("Ready")
        
        # Main widget
        main_widget = QWidget()
        self.setCentralWidget(main_widget)

        # Main splitter: Menus/Controls on the left, Data Visualization on the right
        main_splitter = QSplitter(Qt.Horizontal)
        main_widget.setLayout(QHBoxLayout())
        main_widget.layout().setContentsMargins(0, 0, 0, 0)
        main_widget.layout().addWidget(main_splitter)

        # Left: Menus and Controls (tabbed, vertical tabs along left edge)
        self.left_tabs_base_width = 340
        # Keep expanded width variable for future use; currently same as base (no auto-expansion)
        self.left_tabs_expanded_width = self.left_tabs_base_width
        self.left_tabs = QTabWidget()
        self.left_tabs.setTabPosition(QTabWidget.West)
        # Allow manual resize via splitter; keep a sensible minimum
        self.left_tabs.setMinimumWidth(250)
        self.left_tabs.currentChanged.connect(self.on_left_tab_changed)

        # Devices tab is currently disabled/hidden
        self.devices_enabled = False

        # Curves tab (combined with Curve Data)
        curves_tab = QWidget()
        curves_layout = QVBoxLayout()
        curves_layout.setContentsMargins(16, 16, 16, 16)
        curves_layout.setSpacing(10)
        curves_layout.setAlignment(Qt.AlignTop)

        # Add Curve and Add Line buttons
        add_btn = QPushButton("Add Curve")
        add_btn.setProperty("primary", True)
        add_btn.clicked.connect(self.open_add_curve_dialog)
        curves_layout.addWidget(add_btn)

        add_line_btn = QPushButton("Add Line")
        add_line_btn.clicked.connect(self.open_add_line_dialog)
        curves_layout.addWidget(add_line_btn)

        # Quick actions for curves (stacked vertically)
        add_separator_btn = QPushButton("Add Separator")
        add_separator_btn.clicked.connect(self.add_separator)
        curves_layout.addWidget(add_separator_btn)

        curves_label = QLabel("Curves:")
        curves_label.setProperty("section", True)
        curves_layout.addWidget(curves_label)

        self.curves_listbox = CurvesListWidget(self)
        self.curves_listbox.setMinimumHeight(300)
        self.curves_listbox.setDragDropMode(QListWidget.InternalMove)
        self.curves_listbox.setDefaultDropAction(Qt.MoveAction)
        self.curves_listbox.model().rowsMoved.connect(self.on_curves_reordered)
        self.curves_listbox.setContextMenuPolicy(Qt.CustomContextMenu)
        self.curves_listbox.customContextMenuRequested.connect(self.show_curve_context_menu)
        curves_layout.addWidget(self.curves_listbox)

        curves_tab.setLayout(curves_layout)
        self.left_tabs.addTab(curves_tab, "Curves")

        # Relays tab
        relays_tab = QWidget()
        relays_layout = QVBoxLayout()
        relays_layout.setContentsMargins(16, 16, 16, 16)
        relays_layout.setSpacing(10)
        relays_layout.setAlignment(Qt.AlignTop)

        add_relay_btn = QPushButton("Add Relay")
        add_relay_btn.setProperty("primary", True)
        add_relay_btn.clicked.connect(self.open_add_relay_dialog)
        relays_layout.addWidget(add_relay_btn)

        relays_label = QLabel("Relays:")
        relays_label.setProperty("section", True)
        relays_layout.addWidget(relays_label)

        self.relays_listbox = QListWidget()
        self.relays_listbox.setMinimumHeight(300)
        self.relays_listbox.itemDoubleClicked.connect(self.edit_selected_relay)
        relays_layout.addWidget(self.relays_listbox)

        relay_action_layout = QHBoxLayout()
        edit_relay_btn = QPushButton("Edit")
        edit_relay_btn.clicked.connect(self.edit_selected_relay)
        delete_relay_btn = QPushButton("Delete")
        delete_relay_btn.setProperty("danger", True)
        delete_relay_btn.clicked.connect(self.delete_selected_relay)
        relay_action_layout.addWidget(edit_relay_btn)
        relay_action_layout.addWidget(delete_relay_btn)
        relays_layout.addLayout(relay_action_layout)

        relays_tab.setLayout(relays_layout)
        self.left_tabs.addTab(relays_tab, "Relays")

        # Analysis tab
        analysis_tab = QWidget()
        analysis_layout = QVBoxLayout()
        analysis_layout.setContentsMargins(16, 16, 16, 16)
        analysis_layout.setSpacing(10)
        analysis_layout.setAlignment(Qt.AlignTop)

        time_diff_btn = QPushButton("Time Difference")
        time_diff_btn.clicked.connect(self.open_time_difference_dialog)
        analysis_layout.addWidget(time_diff_btn)

        find_intersect_btn = QPushButton("Find Intersections")
        find_intersect_btn.clicked.connect(self.find_curve_intersections)
        analysis_layout.addWidget(find_intersect_btn)

        analysis_layout.addStretch(1)
        analysis_tab.setLayout(analysis_layout)
        self.left_tabs.addTab(analysis_tab, "Analysis")

        # Views tab (moved from right-side menu)
        views_tab = QWidget()
        views_layout = QVBoxLayout()
        views_layout.setContentsMargins(16, 16, 16, 16)
        views_layout.setSpacing(10)
        views_layout.setAlignment(Qt.AlignTop)

        save_view_btn = QPushButton("Save Current View")
        save_view_btn.clicked.connect(self.save_view)
        views_layout.addWidget(save_view_btn)

        saved_views_label = QLabel("Saved Views")
        saved_views_label.setProperty("section", True)
        views_layout.addWidget(saved_views_label)
        self.views_listbox = QListWidget()
        self.views_listbox.setMinimumHeight(300)
        #self.views_listbox.setMaximumHeight(400)
        # Double-click recalls the selected view
        self.views_listbox.itemDoubleClicked.connect(lambda: self.recall_view())
        views_layout.addWidget(self.views_listbox)

        recall_view_btn = QPushButton("Recall View")
        recall_view_btn.clicked.connect(self.recall_view)
        views_layout.addWidget(recall_view_btn)

        delete_view_btn = QPushButton("Delete View")
        delete_view_btn.setProperty("danger", True)
        delete_view_btn.clicked.connect(self.delete_view)
        views_layout.addWidget(delete_view_btn)

        views_layout.addStretch(1)
        views_tab.setLayout(views_layout)
        self.left_tabs.addTab(views_tab, "Views")

        # View Options tab (moved last)
        plot_tab = QWidget()
        plot_layout = QVBoxLayout()
        plot_layout.setContentsMargins(16, 16, 16, 16)
        plot_layout.setSpacing(10)
        plot_layout.setAlignment(Qt.AlignTop)
        report_options_btn = QPushButton("Report Options")
        report_options_btn.clicked.connect(self.open_report_options_dialog)
        plot_layout.addWidget(report_options_btn)
        report_btn = QPushButton("Generate Report")
        report_btn.clicked.connect(self.generate_report)
        plot_layout.addWidget(report_btn)
        plot_layout.addStretch(1)
        plot_tab.setLayout(plot_layout)
        self.left_tabs.addTab(plot_tab, "Report")

        tab_bar = self.left_tabs.tabBar()
        tab_font = tab_bar.font()
        tab_bar.setIconSize(QSize(24, 80))
        for index in range(self.left_tabs.count()):
            text = self.left_tabs.tabText(index)
            tab_bar.setTabData(index, text)
            icon = QIcon()
            icon.addPixmap(
                clockwise_tab_icon(text, tab_font, "#58677a"),
                QIcon.Normal
            )
            icon.addPixmap(
                clockwise_tab_icon(text, tab_font, "#1f5e9c"),
                QIcon.Selected
            )
            self.left_tabs.setTabIcon(index, icon)
            self.left_tabs.setTabText(index, "")
        self._refresh_tab_icons()

        main_splitter.addWidget(self.left_tabs)

        # Right: Data Visualization (tabbed)
        right_tabs = QTabWidget()
        right_tabs.setDocumentMode(True)
        right_tabs.tabBar().hide()

        # Plot tab
        plot_tab = QWidget()
        plot_layout = QVBoxLayout()
        plot_layout.setContentsMargins(16, 16, 16, 16)
        plot_layout.setSpacing(10)
        plot_layout.setAlignment(Qt.AlignTop)

        # Add Format Chart button at the top
        top_button_layout = QHBoxLayout()
        plot_heading = QLabel("Curve Workspace")
        plot_heading.setProperty("section", True)
        top_button_layout.addWidget(plot_heading)
        top_button_layout.addStretch()
        format_btn = QPushButton("Format Chart")
        format_btn.setProperty("primary", True)
        format_btn.clicked.connect(self.open_format_dialog)
        format_btn.setMaximumWidth(240)
        format_btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        top_button_layout.addWidget(format_btn)

        plot_layout.addLayout(top_button_layout)

        # Reset Zoom button (shown only after a zoom action)
        self.reset_zoom_button = QPushButton("Reset Zoom")
        self.reset_zoom_button.clicked.connect(self.reset_zoom)
        self.reset_zoom_button.setMaximumWidth(240)
        self.reset_zoom_button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        self.reset_zoom_button.setVisible(False)
        top_button_layout.addWidget(self.reset_zoom_button)

        self.fig = Figure(figsize=(6, 5), dpi=100)
        self.fig.patch.set_facecolor("#1f242c")
        self.ax = self.fig.add_subplot(111)
        self.fig.subplots_adjust(left=0.105, right=0.975, bottom=0.14, top=0.89)
        self.ax.set_xlabel("Current (A)", fontsize=self.label_fontsize)
        self.ax.set_ylabel("Time (S)", fontsize=self.label_fontsize)
        self.ax.set_title("Coordination Curves", fontsize=self.title_fontsize)

        self.canvas = FigureCanvas(self.fig)
        # Connect click event to show coordinates dialog
        self.canvas.mpl_connect('button_press_event', self.on_canvas_click)
        plot_layout.addWidget(self.canvas, 1)

        # Initialize the RectangleSelector for box zoom (always enabled)
        self.rect_selector = RectangleSelector(
            self.ax,
            self.on_select_box,
            useblit=True,
            button=[1],  # Left mouse button
            minspanx=5, minspany=5,
            spancoords='pixels',
            interactive=False
        )

        plot_tab.setLayout(plot_layout)
        right_tabs.addTab(plot_tab, "Plot")

        # Only Plot tab on right now
        main_splitter.addWidget(right_tabs)
        main_splitter.setStretchFactor(0, 0)
        main_splitter.setStretchFactor(1, 1)
        main_splitter.setSizes([340, 1100])
        
        # Load initial project if provided via command-line
        if initial_project_file and os.path.exists(initial_project_file):
            self._load_project_from_file(initial_project_file)
        
        # Set up keyboard shortcuts
        self.setup_keyboard_shortcuts()
        
        # Set focus to curves list for better keyboard navigation
        self.curves_listbox.setFocus()
        
        # Show maximized after everything is set up
        self.showMaximized()

    def _set_project_window_title(self):
        title = f"Coordination Curves {APP_VERSION}"
        if getattr(self, 'current_project_file', None):
            title += f" - {os.path.basename(self.current_project_file)}"
        self.setWindowTitle(title)

    def ensure_curve_ids(self):
        """Ensure every curve in self.curves_data has a stable top-level 'curve_id'."""
        try:
            for cd in self.curves_data:
                if 'curve_id' not in cd or not cd.get('curve_id'):
                    cd['curve_id'] = self.generate_curve_id()
        except Exception:
            pass

    def generate_random_color(self):
        """Generate a random color in hex format that doesn't already exist in curves_data"""
        import random
        used_colors = set()
        for curve_data in self.curves_data:
            color = curve_data['style'].get('color')
            if color:
                used_colors.add(color)
        
        # List of distinct colors to cycle through
        color_palette = [
            '#1f77b4',  # blue
            '#ff7f0e',  # orange
            '#2ca02c',  # green
            '#d62728',  # red
            '#9467bd',  # purple
            '#8c564b',  # brown
            '#e377c2',  # pink
            '#7f7f7f',  # gray
            '#bcbd22',  # olive
            '#17becf',  # cyan
        ]
        
        # Find first unused color from palette
        for color in color_palette:
            if color not in used_colors:
                return color
        
        # If all palette colors are used, generate random color
        while True:
            color = f"#{random.randint(0, 0xFFFFFF):06x}"
            if color not in used_colors:
                return color

    def generate_curve_id(self):
        """Generate a unique curve ID that persists across saves/loads"""
        import uuid
        return str(uuid.uuid4())

    def format_report_value(self, value, is_integer=False):
        """Format a numeric value for report display with max 3 decimal places.
        If value has fewer than 3 decimal places, it remains untouched.
        Returns empty string if value is None or empty."""
        if value is None or value == '':
            return ''
        try:
            float_val = float(value)
            if is_integer:
                return str(int(round(float_val)))
            # Check how many decimal places the original value has
            str_val = str(value).strip()
            if '.' in str_val:
                decimal_places = len(str_val.split('.')[1])
                # If fewer than 3 decimal places, return as-is; otherwise limit to 3
                if decimal_places <= 2:
                    return str_val
                else:
                    return f"{float_val:.2f}"
            else:
                # Integer string with no decimal point
                return str_val
        except (ValueError, TypeError, AttributeError):
            return str(value)

    def open_add_curve_dialog(self):
        dialog = AddCurveDialog(self, self.relays_data)
        if dialog.exec_() == QDialog.Accepted:
            # AddCurveDialog sets `result_text` with x,y lines for both Custom and SEL
            text = getattr(dialog, 'result_text', '').strip()
            if text:
                # Store parameters if it's a SEL curve
                params = getattr(dialog, 'curve_params', {})
                self.process_curve_text(text, params)

    def open_add_relay_dialog(self):
        dialog = RelayDialog(self)
        if dialog.exec_() != QDialog.Accepted:
            return

        relay = dialog.get_relay_data()
        if any(existing["name"].casefold() == relay["name"].casefold()
               for existing in self.relays_data):
            QMessageBox.warning(self, "Duplicate Relay",
                                "A relay with that name already exists.")
            return

        relay["relay_id"] = self.generate_curve_id()
        self.relays_data.append(relay)
        self._refresh_relays_list()
        self.relays_listbox.setCurrentRow(len(self.relays_data) - 1)

    def edit_selected_relay(self, *args):
        row = self.relays_listbox.currentRow()
        if row < 0:
            QMessageBox.warning(self, "No Relay Selected",
                                "Please select a relay to edit.")
            return

        current = self.relays_data[row]
        dialog = RelayDialog(self, current)
        if dialog.exec_() != QDialog.Accepted:
            return

        updated = dialog.get_relay_data()
        if any(
            index != row and relay["name"].casefold() == updated["name"].casefold()
            for index, relay in enumerate(self.relays_data)
        ):
            QMessageBox.warning(self, "Duplicate Relay",
                                "A relay with that name already exists.")
            return
        updated["relay_id"] = current["relay_id"]

        replacement_points = self._relay_curve_replacements(updated)
        if replacement_points is None:
            return

        self.relays_data[row] = updated
        for curve, params, points in replacement_points:
            curve["params"] = params
            curve["points"] = points
        self._refresh_relays_list(row)
        self.update_plot()

    def delete_selected_relay(self):
        row = self.relays_listbox.currentRow()
        if row < 0:
            QMessageBox.warning(self, "No Relay Selected",
                                "Please select a relay to delete.")
            return

        relay = self.relays_data[row]
        linked_count = sum(
            1 for curve in self.curves_data
            if curve.get("params", {}).get("relay_id") == relay["relay_id"]
        )
        message = f"Delete relay '{relay['name']}'?"
        if linked_count:
            message += (
                f"\n\n{linked_count} linked curve(s) will become manual SEL curves "
                "and retain their current values."
            )
        reply = QMessageBox.question(
            self, "Confirm Relay Delete", message,
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        for curve in self.curves_data:
            if curve.get("params", {}).get("relay_id") == relay["relay_id"]:
                curve["params"].pop("relay_id", None)
        del self.relays_data[row]
        self._refresh_relays_list(max(0, row - 1))

    def _refresh_relays_list(self, select_row=None):
        self.relays_listbox.clear()
        for relay in self.relays_data:
            self.relays_listbox.addItem(relay.get("name", "Unnamed Relay"))
        if select_row is not None and self.relays_listbox.count():
            self.relays_listbox.setCurrentRow(
                min(max(select_row, 0), self.relays_listbox.count() - 1)
            )

    def _relay_curve_replacements(self, relay):
        replacements = []
        relay_fields = (
            "data_source", "curve_type", "ctr", "tap", "timedial", "instant"
        )
        for curve in self.curves_data:
            params = dict(curve.get("params", {}))
            if params.get("relay_id") != relay["relay_id"]:
                continue

            for field in relay_fields:
                params[field] = relay[field]

            xmax_current = params.get("max_x") if params.get("instant") is None else None
            if params.get("instant") is None and xmax_current is None:
                xmax_current = self.xmax

            curve_lines, error = AddCurveDialog.compute_SEL_curve(
                params["tap"], params["instant"], params.get("density", 50),
                params["ctr"], params["timedial"], params["curve_type"],
                params.get("current_a", 1.0), params.get("current_relay", 1.0),
                xmax_current=xmax_current
            )
            if curve_lines is None:
                QMessageBox.critical(
                    self, "Relay Update Failed",
                    f"Could not update curve '{curve.get('style', {}).get('name', 'Curve')}': {error}"
                )
                return None
            replacements.append((curve, params, self._parse_curve_points(curve_lines)))

        return replacements

    @staticmethod
    def _parse_curve_points(curve_lines):
        points = []
        for line in curve_lines.splitlines():
            parts = line.split(",") if "," in line else line.split()
            if len(parts) == 2:
                x, y = float(parts[0].strip()), float(parts[1].strip())
                if x > 0 and y > 0:
                    points.append((x, y))
        return points
    
    def open_add_device_dialog(self):
        """Open dialog to add a new device"""
        dialog = AddDeviceDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            device_data = dialog.get_device_data()
            if device_data['name']:
                # Add device to list
                self.devices_data.append(device_data)
                
                # Add to listbox
                self.devices_listbox.addItem(device_data['name'])
    
    def on_device_double_clicked(self, item):
        """Handle double-clicking a device to edit it"""
        row = self.devices_listbox.row(item)
        if row < len(self.devices_data):
            current_device_data = self.devices_data[row]
            
            # Open edit dialog with current data
            dialog = AddDeviceDialog(self, current_device_data)
            if dialog.exec_() == QDialog.Accepted:
                device_data = dialog.get_device_data()
                if device_data['name']:
                    # Update device data
                    self.devices_data[row] = device_data
                    
                    # Update listbox
                    item.setText(device_data['name'])

    def add_damage_curve_from_device(self, curve_entry):
        """Append a damage curve to curves_data and UI, then redraw"""
        # Ensure curve has a stable curve_id (for view save/recall)
        if 'curve_id' not in curve_entry:
            curve_entry['curve_id'] = self.generate_curve_id()
        selected = self.curves_listbox.currentRow()
        insert_pos = (selected + 1) if selected >= 0 else len(self.curves_data)
        self.insert_curve_at(insert_pos, curve_entry)
    
    def add_separator(self):
        """Add a separator entry to the curve list"""
        # Ask user for separator name
        name, ok = QInputDialog.getText(self, "Add Separator", "Enter separator name:")
        
        if ok and name:
            name = name.strip()
            if not name:
                name = "--- Separator ---"
            
            # Build curve data
            new_curve = {
                'points': [],
                'style': {
                    'name': name,
                    'line_style': '-',
                    'marker_size': 1,
                    'marker_style': 'None',
                    'color': None,
                    'is_separator': True,
                    'enabled': True
                },
                'params': {},
                'curve_id': self.generate_curve_id()
            }
            # Insert below selected row or at bottom
            selected = self.curves_listbox.currentRow()
            insert_pos = (selected + 1) if selected >= 0 else len(self.curves_data)
            self.insert_curve_at(insert_pos, new_curve)
    
    def open_add_line_dialog(self):
        # Create a simple dialog to choose line type
        dialog = QDialog(self)
        dialog.setWindowTitle("Select Line Type")
        dialog.setGeometry(300, 300, 300, 200)
        
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Select line type:"))
        
        h_btn = QPushButton("Horizontal Line")
        v_btn = QPushButton("Vertical Line")
        c_btn = QPushButton("Custom Line (2 Points)")
        
        line_type = None
        
        def on_h_clicked():
            nonlocal line_type
            line_type = "Horizontal"
            dialog.accept()
        
        def on_v_clicked():
            nonlocal line_type
            line_type = "Vertical"
            dialog.accept()
        
        def on_c_clicked():
            nonlocal line_type
            line_type = "Custom"
            dialog.accept()
        
        h_btn.clicked.connect(on_h_clicked)
        v_btn.clicked.connect(on_v_clicked)
        c_btn.clicked.connect(on_c_clicked)
        
        layout.addWidget(h_btn)
        layout.addWidget(v_btn)
        layout.addWidget(c_btn)
        dialog.setLayout(layout)
        
        if dialog.exec_() != QDialog.Accepted or line_type is None:
            return
        
        # Handle Custom Line separately
        if line_type == "Custom":
            custom_dialog = CustomLineDialog(self)
            if custom_dialog.exec_() == QDialog.Accepted:
                points = custom_dialog.get_points()
                line_name = f"Custom Line ({points[0][0]:.2f},{points[0][1]:.2f})-({points[1][0]:.2f},{points[1][1]:.2f})"
                
                # Build curve data and insert
                new_curve = {
                    'points': points,
                    'style': {
                        'name': line_name,
                        'line_style': '-',
                        'marker_size': 1,
                        'marker_style': 'None',
                        'color': self.generate_random_color(),
                        'is_line': True,
                        'enabled': True
                    },
                    'params': {
                        'data_source': custom_dialog.data_source.text().strip()
                    },
                    'curve_id': self.generate_curve_id()
                }
                selected = self.curves_listbox.currentRow()
                insert_pos = (selected + 1) if selected >= 0 else len(self.curves_data)
                self.insert_curve_at(insert_pos, new_curve)
            return
        
        # Open the appropriate line dialog for Horizontal/Vertical
        line_dialog = LineDialog(line_type, self)
        if line_dialog.exec_() == QDialog.Accepted:
            position = line_dialog.get_position()
            orientation = 'horizontal' if line_type == 'Horizontal' else 'vertical'
            selected = self.curves_listbox.currentRow()
            insert_pos = (selected + 1) if selected >= 0 else len(self.curves_data)
            self.insert_line_curve(
                insert_pos, orientation, position, line_dialog.data_source.text().strip()
            )

    def insert_line_curve(self, insert_pos, orientation, position, data_source):
        line_name = f"H-Line (Y={position})" if orientation == 'horizontal' else f"V-Line (X={position})"
        new_curve = {
            'points': [],
            'style': {
                'name': line_name,
                'line_style': '-',
                'marker_size': 1,
                'marker_style': 'None',
                'color': self.generate_random_color(),
                'is_line': True,
                'enabled': True
            },
            'params': {
                'curve_type': 'Line',
                'orientation': orientation,
                'value': float(position),
                'data_source': data_source
            },
            'curve_id': self.generate_curve_id()
        }
        self.insert_curve_at(insert_pos, new_curve)
    
    def process_curve_text(self, text: str, params=None):
        try:
            text = text.strip()
            if not text:
                QMessageBox.critical(self, "Error", "Please enter coordinates")
                return

            curve_points = []
            for line in text.split('\n'):
                line = line.strip()
                if not line:
                    continue
                # Parse "x,y" or "x y" format
                if ',' in line:
                    parts = line.split(',')
                else:
                    parts = line.split()

                if len(parts) != 2:
                    raise ValueError(f"Invalid format: {line}")

                x, y = float(parts[0].strip()), float(parts[1].strip())
                if x > 0 and y > 0:
                    curve_points.append((x, y))
                else:
                    raise ValueError("X and Y must be positive for log scale")

            if curve_points:
                # Don't sort SEL curves since they're generated in correct order
                # Only sort custom curves from text input
                is_sel_curve = params and 'curve_type' in params
                if is_sel_curve:
                    final_points = curve_points
                else:
                    final_points = sorted(curve_points)
                
                # Use curve_name from params if available
                curve_name = None
                if params and 'curve_name' in params:
                    curve_name = params['curve_name']
                if not curve_name:
                    curve_name = f"Curve {len(self.curves_data) + 1}"

                # Build unified curve data and insert below selection
                new_curve = {
                    'points': final_points,
                    'style': {
                        'name': curve_name,
                        'line_style': '-',
                        'marker_size': 1,
                        'marker_style': 'o',
                        'color': self.generate_random_color(),
                        'enabled': True
                    },
                    'params': params or {},
                    'curve_id': self.generate_curve_id()
                }
                selected = self.curves_listbox.currentRow()
                insert_pos = (selected + 1) if selected >= 0 else len(self.curves_data)
                self.insert_curve_at(insert_pos, new_curve)
            else:
                QMessageBox.critical(self, "Error", "No valid coordinates found")
        except ValueError as e:
            QMessageBox.critical(self, "Error", f"Invalid input: {str(e)}")
    
    def clear_curves(self):
        self.curves_data = []
        self.relays_data = []
        self.curves_listbox.clear()
        self.relays_listbox.clear()
        self.update_plot()
    
    def new_project(self):
        """Create a new project"""
        if self.curves_data or self.relays_data:
            reply = QMessageBox.question(self, "New Project", 
                                        "Clear all curves and relays and start a new project?",
                                        QMessageBox.Yes | QMessageBox.No,
                                        QMessageBox.No)
            if reply != QMessageBox.Yes:
                return
        
        self.clear_curves()
        self.current_project_file = None
        self._set_project_window_title()
        QMessageBox.information(self, "New Project", "New project created")
    
    def setup_keyboard_shortcuts(self):
        """Set up keyboard shortcuts for common operations"""
        # F1 - Help/About (only one not in menu bar)
        help_action = QAction(self)
        help_action.setShortcut("F1")
        help_action.triggered.connect(self.show_about)
        self.addAction(help_action)
    
    def show_about(self):
        """Show about dialog"""
        QMessageBox.about(self, "About Coordination Curves",
                         "Coordination Curves\n\n"
                         "A tool for analyzing and visualizing coordination curves on a logarithmic-logarithmic plot.\n\n"
                         "Keyboard Shortcuts:\n"
                         "  Ctrl+N - New Project\n"
                         "  Ctrl+O - Open Project\n"
                         "  Ctrl+S - Save Project\n"
                         "  Ctrl+Shift+S - Save Project As\n"
                         "  Ctrl+T - Time Difference Analysis\n"
                         "  Ctrl+I - Find Intersections\n"
                         "  Alt+F4 - Exit\n"
                         "  F1 - Help/About")
    
    def create_menu_bar(self):
        """Create the application menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        
        # New Project
        new_action = file_menu.addAction("New Project")
        new_action.setShortcut("Ctrl+N")
        new_action.triggered.connect(self.new_project)
        
        # Open Project
        open_action = file_menu.addAction("Open Project")
        open_action.setShortcut("Ctrl+O")
        open_action.triggered.connect(self.load_project)
        
        file_menu.addSeparator()
        
        # Save Project
        save_action = file_menu.addAction("Save Project")
        save_action.setShortcut("Ctrl+S")
        save_action.triggered.connect(self.save_project)
        
        # Save Project As
        save_as_action = file_menu.addAction("Save Project As")
        save_as_action.setShortcut("Ctrl+Shift+S")
        save_as_action.triggered.connect(self.save_project_as)
        
        file_menu.addSeparator()
        
        # Exit
        exit_action = file_menu.addAction("Exit")
        exit_action.setShortcut("Alt+F4")
        exit_action.triggered.connect(self.close)

        view_menu = menubar.addMenu("View")
        self.dark_mode_action = view_menu.addAction("Dark Mode")
        self.dark_mode_action.setCheckable(True)
        self.dark_mode_action.setChecked(self.dark_mode)
        self.dark_mode_action.toggled.connect(self.set_dark_mode)

    def set_dark_mode(self, enabled):
        """Toggle the application and chart dark theme."""
        self.dark_mode = bool(enabled)
        application = QApplication.instance()
        if application:
            application.setStyleSheet(
                DARK_APPLICATION_STYLE if self.dark_mode else APPLICATION_STYLE
            )
        self._refresh_tab_icons()
        if hasattr(self, 'ax'):
            self.update_plot()

    def _refresh_tab_icons(self):
        """Rebuild rotated tab icons with theme-appropriate colors."""
        if not hasattr(self, 'left_tabs'):
            return
        tab_bar = self.left_tabs.tabBar()
        tab_font = tab_bar.font()
        normal_color = "#b8c2cf" if self.dark_mode else "#58677a"
        selected_color = "#8ec8ff" if self.dark_mode else "#1f5e9c"
        tab_bar.setIconSize(QSize(24, 80))
        for index in range(self.left_tabs.count()):
            text = tab_bar.tabData(index) or self.left_tabs.tabText(index)
            tab_bar.setTabData(index, text)
            icon = QIcon()
            icon.addPixmap(
                clockwise_tab_icon(text, tab_font, normal_color),
                QIcon.Normal
            )
            icon.addPixmap(
                clockwise_tab_icon(text, tab_font, selected_color),
                QIcon.Selected
            )
            self.left_tabs.setTabIcon(index, icon)
            self.left_tabs.setTabText(index, "")
    
    def keyPressEvent(self, event):
        """Handle keyboard events: Ctrl+P = generate report"""
        if event.key() == Qt.Key_P and event.modifiers() & Qt.ControlModifier:  # Ctrl+P
            event.accept()
            self.generate_report()
        else:
            super().keyPressEvent(event)
    
    def delete_selected_curve(self):
        current_row = self.curves_listbox.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Warning", "Please select a curve to delete")
            return
        
        # Get curve name for confirmation
        curve_name = self.curves_data[current_row]['style'].get('name', f'Curve {current_row + 1}')
        
        message = f"Are you sure you want to delete '{curve_name}'?"
        reply = QMessageBox.question(self, "Confirm Delete", 
                                    message,
                                    QMessageBox.Yes | QMessageBox.No, 
                                    QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            del self.curves_data[current_row]
            self.curves_listbox.takeItem(current_row)
            # Ensure row_index metadata matches current list order
            self._refresh_curve_list_row_indices()

            self.update_plot()
    
    def show_curve_context_menu(self, position):
        """Show context menu for curve list"""
        menu = QMenu()
        edit_action = menu.addAction("Edit")
        format_action = menu.addAction("Format")
        menu.addSeparator()
        copy_action = menu.addAction("Copy")
        paste_action = menu.addAction("Paste")
        menu.addSeparator()
        delete_action = menu.addAction("Delete")
        
        action = menu.exec_(self.curves_listbox.mapToGlobal(position))
        
        if action == edit_action:
            self.edit_selected_curve()
        elif action == format_action:
            self.format_selected_curve()
        elif action == copy_action:
            self.copy_selected_curve()
        elif action == paste_action:
            self.paste_curve()
        elif action == delete_action:
            self.delete_selected_curve()
    
    def delete_selected_device(self):
        """Delete the selected device from the devices list"""
        current_row = self.devices_listbox.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Warning", "Please select a device to delete")
            return
        
        # Get device name for confirmation
        device_name = self.devices_data[current_row]['name']
        
        # Confirm deletion
        reply = QMessageBox.question(self, "Confirm Delete", 
                                    f"Are you sure you want to delete device '{device_name}'?",
                                    QMessageBox.Yes | QMessageBox.No, 
                                    QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            del self.devices_data[current_row]
            self.devices_listbox.takeItem(current_row)
    
    def copy_selected_curve(self):
        """Copy the selected curve to the system clipboard"""
        current_row = self.curves_listbox.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Warning", "Please select a curve to copy")
            return
        
        # Prepare curve data for clipboard (convert to serializable format)
        curve_item = self.curves_data[current_row]
        curve_data = {
            'points': [[float(x), float(y)] for x, y in curve_item['points']],
            'style': curve_item['style'].copy(),
            'params': curve_item['params'].copy()
        }
        
        # Convert to JSON and copy to clipboard
        clipboard = QApp.clipboard()
        clipboard.setText(json.dumps(curve_data))
        
        curve_name = curve_item['style'].get('name', f'Curve {current_row + 1}')
        QMessageBox.information(self, "Copied", f"Curve '{curve_name}' copied to clipboard")
    
    def paste_curve(self):
        """Paste a curve from the system clipboard"""
        clipboard = QApp.clipboard()
        clipboard_text = clipboard.text()
        
        if not clipboard_text:
            QMessageBox.warning(self, "Warning", "Clipboard is empty")
            return
        
        try:
            # Parse JSON from clipboard
            curve_data = json.loads(clipboard_text)
            
            # Validate required fields
            if not isinstance(curve_data, dict) or 'points' not in curve_data:
                raise ValueError("Invalid curve data format")
            
            points = curve_data.get('points', [])
            style = dict(curve_data.get('style', {}))
            params = dict(curve_data.get('params', {}))

            # Determine curve type handling
            curve_type_val = params.get('curve_type') if isinstance(params, dict) else None
            is_sel_curve = isinstance(curve_type_val, str) and curve_type_val.upper().startswith('SEL')
            is_tdc_curve = isinstance(curve_type_val, str) and curve_type_val == 'Transformer Damage Curve'
            is_line_curve = isinstance(curve_type_val, str) and curve_type_val == 'Line'

            # For custom curves, require points; parameterized curves may have empty points
            if not (is_sel_curve or is_tdc_curve or is_line_curve):
                if not points:
                    raise ValueError("No curve points found")
            
            # Copy style, retaining the original name and defaults
            new_style = style.copy()
            new_style.setdefault('name', f"Curve {len(self.curves_data) + 1}")
            new_style.setdefault('line_style', '-')
            new_style.setdefault('marker_size', 1)
            new_style.setdefault('marker_style', 'o')
            # Only randomize color if it's null in the pasted data
            if new_style.get('color') is None:
                new_style['color'] = self.generate_random_color()
            new_style.setdefault('enabled', True)

            params.pop('parent_curve_index', None)
            params.pop('locked_parameters', None)
            new_style.pop('is_child_curve', None)
            relay_id = params.get("relay_id")
            if relay_id and relay_id not in {
                relay.get("relay_id") for relay in self.relays_data
            }:
                params.pop("relay_id", None)
            
            # Build unified curve data
            curve_id = self.generate_curve_id()
            if is_line_curve:
                new_curve = {
                    'points': [],
                    'style': new_style,
                    'params': params,
                    'curve_id': curve_id
                }
            elif is_sel_curve or is_tdc_curve:
                new_curve = {
                    'points': [],
                    'style': new_style,
                    'params': params,
                    'curve_id': curve_id
                }
            else:
                new_curve = {
                    'points': sorted([(p[0], p[1]) for p in points]),
                    'style': new_style,
                    'params': params,
                    'curve_id': curve_id
                }

            insert_selected = self.curves_listbox.currentRow()
            insert_pos = (insert_selected + 1) if insert_selected >= 0 else len(self.curves_data)
            # Insert below selection or at bottom
            self.insert_curve_at(insert_pos, new_curve)
            
            name = new_style.get('name', f'Curve {len(self.curves_data)}')
            QMessageBox.information(self, "Pasted", f"Curve '{name}' pasted successfully")
            
        except json.JSONDecodeError:
            QMessageBox.critical(self, "Error", "Clipboard does not contain valid curve data")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to paste curve: {str(e)}")
    
    # def move_curve_up(self):
    #     current_row = self.curves_listbox.currentRow()
    #     if current_row <= 0:
    #         QMessageBox.warning(self, "Warning", "Cannot move up: curve is already at the top or no curve selected")
    #         return
        
    #     # Swap with previous row
    #     self.curves[current_row], self.curves[current_row - 1] = self.curves[current_row - 1], self.curves[current_row]
    #     self.curve_styles[current_row], self.curve_styles[current_row - 1] = self.curve_styles[current_row - 1], self.curve_styles[current_row]
    #     self.curve_params[current_row], self.curve_params[current_row - 1] = self.curve_params[current_row - 1], self.curve_params[current_row]
        
    #     # Update listbox display
    #     self.curves_listbox.clear()
    #     for i, style in enumerate(self.curve_styles):
    #         is_line = style.get('is_line', False)
    #         name = style.get('name', f'Curve {i+1}')
    #         item_text = f"{name}"
            
    #         if is_line:
    #             item = QListWidgetItem()
    #             item.setText(name)
    #             item.setFont(QFont("Arial", 10, italic=True))
    #         else:
    #             item = QListWidgetItem()
    #             item.setText(item_text)
    #             item.setFont(QFont("Arial", 10))
            
    #         # Set text color based on enabled state
    #         if style.get('enabled', True):
    #             item.setForeground(QColor('#000000'))  # Black
    #         else:
    #             item.setForeground(QColor('#808080'))  # Gray
            
    #         self.curves_listbox.addItem(item)
        
    #     # Re-select the moved item
    #     self.curves_listbox.setCurrentRow(current_row - 1)
    #     self.update_plot()
    
    # def move_curve_down(self):
    #     current_row = self.curves_listbox.currentRow()
    #     if current_row < 0 or current_row >= len(self.curves) - 1:
    #         QMessageBox.warning(self, "Warning", "Cannot move down: curve is already at the bottom or no curve selected")
    #         return
        
    #     # Swap with next row
    #     self.curves[current_row], self.curves[current_row + 1] = self.curves[current_row + 1], self.curves[current_row]
    #     self.curve_styles[current_row], self.curve_styles[current_row + 1] = self.curve_styles[current_row + 1], self.curve_styles[current_row]
    #     self.curve_params[current_row], self.curve_params[current_row + 1] = self.curve_params[current_row + 1], self.curve_params[current_row]
        
    #     # Update listbox display
    #     self.curves_listbox.clear()
    #     for i, style in enumerate(self.curve_styles):
    #         is_line = style.get('is_line', False)
    #         name = style.get('name', f'Curve {i+1}')
    #         num_points = len(self.curves[i]) if i < len(self.curves) else 0
    #         item_text = f"{name}"
            
    #         if is_line:
    #             item = QListWidgetItem()
    #             item.setText(name)
    #             item.setFont(QFont("Arial", 10, italic=True))
    #         else:
    #             item = QListWidgetItem()
    #             item.setText(item_text)
    #             item.setFont(QFont("Arial", 10))
            
    #         # Set text color based on enabled state
    #         if style.get('enabled', True):
    #             item.setForeground(QColor("#000000FF"))  # Black
    #         else:
    #             item.setForeground(QColor('#808080'))  # Gray
            
    #         self.curves_listbox.addItem(item)
        
    #     # Re-select the moved item
    #     self.curves_listbox.setCurrentRow(current_row + 1)
    #     self.update_plot()
    
    def on_curves_reordered(self, parent, start, end, destination, row):
        """Handle drag and drop reordering of curves in the list"""
        # The list widget has already been reordered, now we need to reorder our data array
        # Get the new order from the listbox by reading the checkbox row_index properties
        new_order = []
        for i in range(self.curves_listbox.count()):
            item = self.curves_listbox.item(i)
            widget = self.curves_listbox.itemWidget(item)
            
            if widget:
                # Find the checkbox in the widget
                checkbox = widget.findChild(QCheckBox)
                if checkbox:
                    old_index = checkbox.property('row_index')
                    if old_index is not None and old_index not in new_order:
                        new_order.append(old_index)
        
        # If row_index bookkeeping is stale (e.g., after deletes), refresh and bail
        if len(new_order) != len(self.curves_data) or any(idx is None or idx < 0 or idx >= len(self.curves_data) for idx in new_order):
            self._refresh_curve_list_row_indices()
            return

        # Reorder the unified curves_data array based on the new order
        if len(new_order) == len(self.curves_data):
            self.curves_data = [self.curves_data[i] for i in new_order]
            
            # Update all checkbox row_index properties to reflect new positions
            self._refresh_curve_list_row_indices()
            
            self.update_plot()

    def _refresh_curve_list_row_indices(self):
        """Reset row_index properties and signal bindings to match list order."""
        for i in range(self.curves_listbox.count()):
            item = self.curves_listbox.item(i)
            widget = self.curves_listbox.itemWidget(item)
            if widget:
                checkbox = widget.findChild(QCheckBox)
                if checkbox:
                    checkbox.setProperty('row_index', i)
                    try:
                        checkbox.stateChanged.disconnect()
                    except Exception:
                        pass
                    checkbox.stateChanged.connect(lambda state, idx=i: self.toggle_curve_visibility(idx, state))
    
    def create_curve_list_item(self, curve_name, is_enabled=True, row_index=None, is_separator=False):
        """Create a list item with a checkbox for toggling curve visibility"""
        item = QListWidgetItem()
        
        # Create widget with checkbox and label
        widget = QWidget()
        layout = QHBoxLayout()
        layout.setContentsMargins(5, 2, 5, 2)
        
        checkbox = QCheckBox()
        checkbox.setChecked(is_enabled)
        
        # Store row index in checkbox for reference
        if row_index is not None:
            checkbox.setProperty('row_index', row_index)
        
        # Connect checkbox to toggle visibility
        checkbox.stateChanged.connect(lambda state, idx=row_index: self.toggle_curve_visibility(idx, state))
        
        label = QLabel(curve_name)
        
        # Apply bold and italic for separators
        if is_separator:
            font = QFont("Arial", 10)
            font.setBold(True)
            font.setItalic(True)
            label.setFont(font)
        
        layout.addWidget(checkbox)
        layout.addWidget(label)
        layout.addStretch()
        widget.setLayout(layout)
        
        item.setSizeHint(widget.sizeHint())
        
        return item, widget, checkbox

    def insert_curve_at(self, insert_pos, curve_data):
        """Insert a new curve into curves_data and the list UI."""
        # Clamp insert position
        insert_pos = max(0, min(insert_pos, len(self.curves_data)))

        # Insert the new curve data
        self.curves_data.insert(insert_pos, curve_data)

        # Insert into listbox
        name = curve_data.get('style', {}).get('name', f"Curve {insert_pos+1}")
        is_enabled = curve_data.get('style', {}).get('enabled', True)
        is_separator = curve_data.get('style', {}).get('is_separator', False)
        item, widget, checkbox = self.create_curve_list_item(name, is_enabled, insert_pos, is_separator)
        self.curves_listbox.insertItem(insert_pos, item)
        self.curves_listbox.setItemWidget(item, widget)

        # Refresh row indices and selection
        self._refresh_curve_list_row_indices()
        self.curves_listbox.setCurrentRow(insert_pos)

        # Redraw
        self.update_plot()
    
    def toggle_curve_visibility(self, row_index, state):
        """Toggle the visibility of a curve based on checkbox state"""
        if row_index is not None and 0 <= row_index < len(self.curves_data):
            is_enabled = (state == Qt.Checked)
            self.curves_data[row_index]['style']['enabled'] = is_enabled
            
            # If this is a separator, toggle all curves below it until the next separator
            if self.curves_data[row_index]['style'].get('is_separator', False):
                # Find all curves between this separator and the next separator
                for i in range(row_index + 1, len(self.curves_data)):
                    # Stop if we hit another separator
                    if self.curves_data[i]['style'].get('is_separator', False):
                        break
                    # Toggle this curve's visibility to match the separator
                    self.curves_data[i]['style']['enabled'] = is_enabled
                    
                    # Update the checkbox in the UI
                    item = self.curves_listbox.item(i)
                    widget = self.curves_listbox.itemWidget(item)
                    if widget:
                        checkbox = widget.findChild(QCheckBox)
                        if checkbox:
                            checkbox.blockSignals(True)
                            checkbox.setChecked(is_enabled)
                            checkbox.blockSignals(False)
            
            self.update_plot()
    
    def edit_selected_curve(self, row=None):
        current_row = row if row is not None else self.curves_listbox.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Warning", "Please select a curve to edit")
            return

        # Keep UI selection in sync with the row we are editing
        if row is not None:
            self.curves_listbox.setCurrentRow(current_row)
        
        curve_data = self.curves_data[current_row]
        style = curve_data['style']
        params = curve_data['params']
        
        # Check if it's a separator
        if style.get('is_separator', False):
            current_name = style.get('name', 'Separator')
            name, ok = QInputDialog.getText(self, "Edit Separator", "Enter separator name:", text=current_name)
            if ok and name:
                name = name.strip()
                if name:
                    style['name'] = name
                    if current_name and name and name != current_name:
                        self._rename_curve_in_views(current_name, name)
                    # Update list item
                    is_enabled = style.get('enabled', True)
                    new_item, widget, checkbox = self.create_curve_list_item(name, is_enabled, current_row, is_separator=True)
                    self.curves_listbox.takeItem(current_row)
                    self.curves_listbox.insertItem(current_row, new_item)
                    self.curves_listbox.setItemWidget(new_item, widget)
                    self.curves_listbox.setCurrentRow(current_row)
            return
        
        # Treat as SEL only if curve_type explicitly denotes an SEL family
        curve_type_val = params.get('curve_type') if params else None
        is_sel_curve = isinstance(curve_type_val, str) and curve_type_val.upper().startswith('SEL')
        is_tdc_curve = isinstance(curve_type_val, str) and curve_type_val == 'Transformer Damage Curve'
        is_line_curve = isinstance(curve_type_val, str) and curve_type_val == 'Line'
        
        if is_line_curve:
            # Edit parameterized Line curve
            dialog = EditLineCurveDialog(params, self)
            current_name = style.get('name', '')
            if dialog.exec_() == QDialog.Accepted:
                # Orientation is fixed from params; only name and value change
                orientation = params.get('orientation', 'vertical')
                val = float(dialog.value_spin.value())
                if val == 0.0:
                    QMessageBox.critical(self, "Error", "Value must be non-zero.")
                    return
                # Update params
                new_params = dict(params)
                new_params.update({
                    'curve_type': 'Line',
                    'orientation': orientation,
                    'value': val,
                    'data_source': dialog.data_source.text().strip()
                })
                curve_data['params'] = new_params
                # Update name
                new_name = dialog.curve_name.text().strip() or (f"H-Line (Y={val})" if orientation == 'horizontal' else f"V-Line (X={val})")
                new_params['curve_name'] = new_name
                style['name'] = new_name
                if new_name != current_name:
                    self._rename_curve_in_views(current_name, new_name)
                # No points stored; redraw
                is_enabled = style.get('enabled', True)
                new_item, widget, checkbox = self.create_curve_list_item(style['name'], is_enabled, current_row)
                self.curves_listbox.takeItem(current_row)
                self.curves_listbox.insertItem(current_row, new_item)
                self.curves_listbox.setItemWidget(new_item, widget)
                self.curves_listbox.setCurrentRow(current_row)
                self.update_plot()
            return

        if is_tdc_curve:
            # Edit Transformer Damage Curve
            dialog = EditTransformerDamageCurveDialog(params, self)
            current_name = style.get('name', '')
            dialog.curve_name.setText(current_name)
            if dialog.exec_() == QDialog.Accepted:
                name = dialog.curve_name.text().strip()
                mva_at = float(dialog.rated_mva.value())
                lv_kv = float(dialog.low_kv.value())
                z_percent = float(dialog.impedance.value())
                if mva_at == 0.0 or lv_kv == 0.0 or z_percent == 0.0:
                    QMessageBox.critical(self, "Error", "Rated MVA, Low Side (kV), and Impedance must be non-zero.")
                    return
                import math
                x3 = (mva_at * 1_000_000.0) / (lv_kv * 1000.0 * math.sqrt(3) * z_percent)
                points = [
                    (x3/2.0, 10.0),
                    (x3/2.0, 8.0),
                    (x3, 2.0)
                ]
                curve_data['points'] = points
                # Update name
                new_name = name or current_name or "Transformer Damage Curve"
                style['name'] = new_name
                if new_name != current_name:
                    self._rename_curve_in_views(current_name, new_name)
                # Update params
                new_params = dict(params)
                new_params.update({
                    'curve_name': new_name,
                    'curve_type': 'Transformer Damage Curve',
                    'rated_mva': mva_at,
                    'high_side_kv': float(dialog.high_kv.value()),
                    'low_side_kv': lv_kv,
                    'impedance': z_percent,
                    'data_source': dialog.data_source.text().strip()
                })
                curve_data['params'] = new_params
                # Refresh list item
                is_enabled = style.get('enabled', True)
                new_item, widget, checkbox = self.create_curve_list_item(style['name'], is_enabled, current_row)
                self.curves_listbox.takeItem(current_row)
                self.curves_listbox.insertItem(current_row, new_item)
                self.curves_listbox.setItemWidget(new_item, widget)
                self.curves_listbox.setCurrentRow(current_row)
                self.update_plot()
            return

        if not is_sel_curve:
            # Edit custom curve
            dialog = EditCustomCurveDialog(curve_data['points'], self, params)
            # Populate curve name field with current curve name
            current_name = style.get('name', '')
            dialog.curve_name.setText(current_name)
            if dialog.exec_() == QDialog.Accepted:
                text = dialog.get_points_text().strip()
                if text:
                    try:
                        curve_points = []
                        for line in text.split('\n'):
                            line = line.strip()
                            if not line:
                                continue
                            if ',' in line:
                                parts = line.split(',')
                            else:
                                parts = line.split()
                            if len(parts) == 2:
                                x, y = float(parts[0].strip()), float(parts[1].strip())
                                if x > 0 and y > 0:
                                    curve_points.append((x, y))
                        if curve_points:
                            curve_data['points'] = sorted(curve_points)
                            new_params = dict(params or {})
                            new_params['data_source'] = dialog.data_source.text().strip()
                            # Update curve name from dialog and propagate to views
                            new_name = dialog.curve_name.text().strip()
                            if new_name:
                                style['name'] = new_name
                                new_params['curve_name'] = new_name
                                if new_name != current_name:
                                    self._rename_curve_in_views(current_name, new_name)
                            curve_data['params'] = new_params
                            # Update list item with checkbox
                            is_enabled = style.get('enabled', True)
                            new_item, widget, checkbox = self.create_curve_list_item(style['name'], is_enabled, current_row)
                            self.curves_listbox.takeItem(current_row)
                            self.curves_listbox.insertItem(current_row, new_item)
                            self.curves_listbox.setItemWidget(new_item, widget)
                            self.curves_listbox.setCurrentRow(current_row)
                            self.update_plot()
                        else:
                            QMessageBox.critical(self, "Error", "No valid points entered")
                    except ValueError as e:
                        QMessageBox.critical(self, "Error", f"Invalid input: {e}")
            return
        
        # Edit SEL curve
        dialog = EditCurveDialog(params, self, self.relays_data)
        # Populate curve name field with current curve name
        current_name = style.get('name', '')
        dialog.curve_name.setText(current_name)
        if dialog.exec_() == QDialog.Accepted:
            # Gather new parameters
            # Respect Instant = N/A checkbox
            instant_val = None if getattr(dialog, 'instant_na_check', None) and dialog.instant_na_check.isChecked() else float(dialog.instant_spin.value())

            new_params = {
                'curve_type': dialog.curve_type_combo.currentText(),
                'data_source': dialog.data_source.text().strip(),
                'ctr': float(dialog.ctr_spin.value()),
                'tap': float(dialog.tap_spin.value()),
                'timedial': float(dialog.time_dial_spin.value()),
                'instant': instant_val,
                'density': int(dialog.density_spin.value()),
                'current_a': float(dialog.current_a_spin.value()),
                'current_relay': float(dialog.current_relay_spin.value()),
                'max_x': float(dialog.max_x_spin.value()) if dialog.max_x_check.isChecked() else None,
                'relay_id': dialog.relay_combo.currentData()
            }
            
            # Recompute curve with new parameters
            # If instant is None, use max_x if set, otherwise use chart xmax
            xmax_current = None
            if instant_val is None:
                if new_params.get('max_x'):
                    xmax_current = float(new_params['max_x'])
                else:
                    try:
                        xmax_current = float(self.xmax)
                    except Exception:
                        xmax_current = None

            curve_lines, error_or_warning = AddCurveDialog.compute_SEL_curve(
                new_params['tap'], new_params['instant'], new_params['density'],
                new_params['ctr'], new_params['timedial'], new_params['curve_type'],
                new_params['current_a'], new_params['current_relay'],
                xmax_current=xmax_current
            )
            
            if curve_lines is None:
                QMessageBox.critical(self, "Error", error_or_warning)
                return
            
            if error_or_warning:
                QMessageBox.warning(self, "Warning", error_or_warning)
            
            # Parse the new curve data and replace the curve
            curve_points = []
            for line in curve_lines.split('\n'):
                line = line.strip()
                if not line:
                    continue
                parts = line.split(',') if ',' in line else line.split()
                if len(parts) == 2:
                    x, y = float(parts[0].strip()), float(parts[1].strip())
                    if x > 0 and y > 0:
                        curve_points.append((x, y))
            
            if curve_points:
                # Don't sort SEL curves - they're generated in correct order including the instant point
                curve_data['points'] = curve_points
                # Update curve name from dialog
                new_name = dialog.curve_name.text().strip()
                if new_name:
                    style['name'] = new_name
                    new_params['curve_name'] = new_name
                    if new_name != current_name:
                        self._rename_curve_in_views(current_name, new_name)
                
                curve_data['params'] = new_params
                # Update list item with checkbox
                is_enabled = style.get('enabled', True)
                new_item, widget, checkbox = self.create_curve_list_item(style['name'], is_enabled, current_row)
                self.curves_listbox.takeItem(current_row)
                self.curves_listbox.insertItem(current_row, new_item)
                self.curves_listbox.setItemWidget(new_item, widget)
                self.curves_listbox.setCurrentRow(current_row)
                self.update_plot()
            else:
                QMessageBox.critical(self, "Error", "No valid points in recomputed curve")
    
    def format_selected_curve(self):
        current_row = self.curves_listbox.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Warning", "Please select a curve to format")
            return
        
        style = self.curves_data[current_row]['style']
        curve_name = style['name']
        
        dialog = CurveFormatDialog(curve_name, self)
        dialog.line_style.setCurrentText(style['line_style'])
        dialog.marker_size.setValue(style['marker_size'])
        dialog.marker_style.setCurrentText(style['marker_style'])
        
        if style['color']:
            dialog.selected_color = style['color']
            dialog.update_color_button()
        
        if dialog.exec_() == QDialog.Accepted:
            style['line_style'] = dialog.line_style.currentText()
            style['marker_size'] = dialog.marker_size.value()
            style['marker_style'] = dialog.marker_style.currentText()
            style['color'] = dialog.selected_color
            
            self.update_plot()
    
    def open_format_dialog(self):
        dialog = FormatDialog(self)
        dialog.setWindowModality(Qt.NonModal)
        dialog.accepted_changes = False
        dialog.grid_enabled.setCurrentText("On" if self.grid_enabled else "Off")
        dialog.grid_alpha.setValue(int(self.grid_alpha * 100))
        # populate axis bounds from current values or defaults
        dialog.xmin.setValue(int(self.xmin) if self.xmin is not None else 10)
        dialog.xmax.setValue(int(self.xmax) if self.xmax is not None else 10000)
        dialog.ymin.setValue(self.ymin if self.ymin is not None else 0.01)
        dialog.ymax.setValue(self.ymax if self.ymax is not None else 10)
        # populate text sizes
        dialog.title_fontsize.setValue(self.title_fontsize)
        dialog.label_fontsize.setValue(self.label_fontsize)
        dialog.tick_fontsize.setValue(self.tick_fontsize)
        dialog.legend_fontsize.setValue(self.legend_fontsize)
        dialog.legend_location.setCurrentIndex(dialog.legend_location.findData(self.legend_location))

        def on_apply_clicked():
            self.grid_enabled = dialog.grid_enabled.currentText() == "On"
            self.grid_alpha = dialog.grid_alpha.value() / 100.0
            self.xmin = dialog.xmin.value()
            self.xmax = dialog.xmax.value()
            self.ymin = dialog.ymin.value()
            self.ymax = dialog.ymax.value()
            # Store as format bounds so Reset Zoom returns here
            self.format_xmin = self.xmin
            self.format_xmax = self.xmax
            self.format_ymin = self.ymin
            self.format_ymax = self.ymax
            self.title_fontsize = dialog.title_fontsize.value()
            self.label_fontsize = dialog.label_fontsize.value()
            self.tick_fontsize = dialog.tick_fontsize.value()
            self.legend_fontsize = dialog.legend_fontsize.value()
            self.legend_location = dialog.legend_location.currentData()
            self.update_plot()

        dialog.apply_btn.clicked.disconnect()
        dialog.apply_btn.clicked.connect(on_apply_clicked)
        
        dialog.show()
    
    # def open_views_menu(self):
    #     """Open a menu with Save View and Recall View options"""
    #     menu = QMenu(self)
    #     
    #     save_view_action = menu.addAction("Save View")
    #     save_view_action.triggered.connect(self.save_view)
    #     
    #     recall_view_action = menu.addAction("Recall View")
    #     recall_view_action.triggered.connect(self.recall_view)
    #     
    #     # Position menu at the Views button
    #     views_btn = self.sender()
    #     if views_btn:
    #         menu.exec_(views_btn.mapToGlobal(views_btn.rect().bottomLeft()))
    #     else:
    #         menu.exec_(QCursor.pos())
    
    def update_plot(self):
        self.ax.clear()
        try:
            self.ax.set_xlim(self.xmin, self.xmax)
            self.ax.set_ylim(self.ymin, self.ymax)
        except Exception:
            pass
        self.ax.set_xscale("log")
        self.ax.set_yscale("log")
        # Get selected curve indices if time difference dialog is open
        selected_indices = []
        if hasattr(self, 'time_difference_dialog') and self.time_difference_dialog:
            if hasattr(self.time_difference_dialog, 'selected_curve_indices'):
                selected_indices = self.time_difference_dialog.selected_curve_indices
        
        for i, curve_data in enumerate(self.curves_data):
            style = curve_data['style']
            params = curve_data.get('params', {})
            curve_type_val = params.get('curve_type') if params else None
            # For dynamic line curves, compute points from current bounds
            if curve_type_val == 'Line':
                orientation = params.get('orientation', 'vertical')
                val = float(params.get('value', 0.0))
                x_start = float(self.xmin) if isinstance(self.xmin, (int, float)) else 0.1
                x_end = float(self.xmax) if isinstance(self.xmax, (int, float)) else 10000
                y_start = float(self.ymin) if isinstance(self.ymin, (int, float)) else 0.01
                y_end = float(self.ymax) if isinstance(self.ymax, (int, float)) else 100
                if orientation == 'horizontal':
                    curve = [(x_start, val), (x_end, val)]
                else:
                    curve = [(val, y_start), (val, y_end)]
            else:
                curve = curve_data['points']
            
            # Skip disabled curves
            if not style.get('enabled', True):
                continue
            
            # Skip separators (they don't get plotted)
            if style.get('is_separator', False):
                continue
            
            # Skip empty curves
            if not curve:
                continue
            
            xs, ys = zip(*curve)
            
            # Determine marker
            marker = '' if style['marker_style'] == 'None' else style['marker_style']
            line_marker = f"{style['line_style']}{marker}"
            
            # Determine color
            color = style['color'] if style['color'] else None
            if self.dark_mode and color:
                try:
                    curve_color = QColor(color)
                    hue, saturation, value, alpha = curve_color.getHsv()
                    if value < 140:
                        curve_color.setHsv(
                            max(hue, 0), saturation, 140, alpha
                        )
                        color = curve_color.name()
                except Exception:
                    pass
            
            # Determine linewidth: bold (3) if selected (but never for lines), normal (1.5) otherwise
            is_line = style.get('is_line', False)
            linewidth = 3 if (i in selected_indices and not is_line) else 1.5
            
            # Plot curve
            self.ax.loglog(xs, ys, line_marker, markersize=style['marker_size'], 
                          label=style['name'], color=color, linewidth=linewidth)
        
        # Set labels with increased font size (1.5x -> now scale further to requested 1.5×)
        self.ax.set_xlabel("Current (A)", fontsize=self.label_fontsize)
        self.ax.set_ylabel("Time (S)", fontsize=self.label_fontsize)
        self.ax.set_title(
            self.current_view_title,
            fontsize=self.title_fontsize,
            pad=14
        )
        self.fig.patch.set_facecolor("#1f242c" if self.dark_mode else "#ffffff")
        chart_background = "#252b34" if self.dark_mode else "#fbfcfe"
        chart_text = "#e4eaf2" if self.dark_mode else "#243247"
        axis_text = "#c3ceda" if self.dark_mode else "#405066"
        spine_color = "#637080" if self.dark_mode else "#8b97a7"
        tick_color = "#bdc8d5" if self.dark_mode else "#526176"
        major_grid = "#596575" if self.dark_mode else "#b9c5d3"
        minor_grid = "#46515e" if self.dark_mode else "#ccd5df"

        self.ax.set_facecolor(chart_background)
        self.ax.title.set_color(chart_text)
        self.ax.xaxis.label.set_color(axis_text)
        self.ax.yaxis.label.set_color(axis_text)
        for spine in self.ax.spines.values():
            spine.set_color(spine_color)
            spine.set_linewidth(0.9)

        # Label logarithmic subdivisions on the Y axis. X-axis subdivisions
        # remain tick marks and grid lines without labels to prevent crowding.
        major_ticks = CustomLogTicker.get_major_ticks()
        minor_ticks = CustomLogTicker.get_minor_ticks()
        for axis in (self.ax.xaxis, self.ax.yaxis):
            axis.set_major_locator(FixedLocator(major_ticks))
            axis.set_major_formatter(
                plt.FuncFormatter(CustomLogTicker.format_tick)
            )
            axis.set_minor_locator(FixedLocator(minor_ticks))
        self.ax.xaxis.set_minor_formatter(NullFormatter())
        self.ax.yaxis.set_minor_formatter(
            plt.FuncFormatter(CustomLogTicker.format_tick)
        )

        self.ax.tick_params(
            axis='both',
            which='major',
            labelsize=self.tick_fontsize,
            colors=tick_color,
            length=6,
            width=1
        )
        self.ax.tick_params(
            axis='both',
            which='minor',
            labelsize=self.tick_fontsize,
            colors=tick_color,
            length=3,
            width=0.8
        )
        
        if self.grid_enabled:
            self.ax.grid(True, which="major", color=major_grid, alpha=self.grid_alpha)
            self.ax.grid(
                True,
                which="minor",
                color=minor_grid,
                alpha=self.grid_alpha * 0.45
            )
        else:
            self.ax.grid(False, which="both")
        # Apply axis bounds (do not auto-adjust)
        try:
            self.ax.set_xlim(self.xmin, self.xmax)
            self.ax.set_ylim(self.ymin, self.ymax)
        except Exception:
            # ignore invalid bounds at plot time
            pass
        legend_handles, legend_labels = self.ax.get_legend_handles_labels()
        if legend_handles and legend_labels:
            legend = self.ax.legend(
                fontsize=self.legend_fontsize,
                loc=self.legend_location,
                frameon=True,
                facecolor="#303741" if self.dark_mode else "#ffffff",
                edgecolor="#566272" if self.dark_mode else "#d5dde8",
                framealpha=0.96
            )
            legend.get_frame().set_linewidth(0.8)
            for text in legend.get_texts():
                text.set_color(chart_text)
        self.fig.subplots_adjust(left=0.105, right=0.975, bottom=0.14, top=0.89)
        self.canvas.draw()

    def reset_zoom(self):
        """Reset zoom to the bounds saved in the loaded file"""
        self.xmin = self.file_xmin
        self.xmax = self.file_xmax
        self.ymin = self.file_ymin
        self.ymax = self.file_ymax
        if hasattr(self, 'reset_zoom_button') and self.reset_zoom_button:
            self.reset_zoom_button.setVisible(False)
        self.update_plot()

    def resizeEvent(self, event):
        """Redraw dynamic curves (e.g., parameterized lines) on window resize"""
        try:
            self.update_plot()
        except Exception:
            pass
        super().resizeEvent(event)

    def on_canvas_click(self, event):
        """Handle right-click on the plot canvas to show coordinates"""
        # Only process right-clicks on the plot area
        if event.inaxes is None or event.button != 3:  # Only right clicks (button 3)
            return
        
        x, y = event.xdata, event.ydata
        
        # Create and show a dialog with the clicked coordinates
        dialog = QDialog(self)
        dialog.setWindowTitle("Clicked Coordinates")
        dialog.setGeometry(300, 300, 400, 200)
        
        layout = QFormLayout()
        
        x_field = QLineEdit()
        x_field.setText(f"{x:.6f}")
        x_field.setReadOnly(True)
        layout.addRow("Current (A):", x_field)
        
        y_field = QLineEdit()
        y_field.setText(f"{y:.6f}")
        y_field.setReadOnly(True)
        layout.addRow("Time (S):", y_field)
        
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(lambda: dialog.accept())
        layout.addRow(close_btn)
        
        dialog.setLayout(layout)
        self.analysis_dialogs.append(dialog)  # Keep reference
        dialog.show()

    def on_left_tab_changed(self, index):
        """Adjust left panel width when Curves tab is selected"""
        try:
            tab_text = self.left_tabs.tabBar().tabData(index)
        except Exception:
            return
        if tab_text == "Curves":
            self.left_tabs.setMinimumWidth(self.left_tabs_expanded_width)
            self.left_tabs.setMaximumWidth(16777215)  # effectively no max
        else:
            self.left_tabs.setMinimumWidth(self.left_tabs_base_width)
            self.left_tabs.setMaximumWidth(16777215)  # effectively no max

    def eventFilter(self, obj, event):
        """Handle key events for specific widgets"""
        if hasattr(self, 'devices_listbox') and obj is getattr(self, 'devices_listbox', None) and event.type() == QEvent.KeyPress:
            if event.key() == Qt.Key_Delete:
                self.delete_selected_device()
                return True  # consume event
        return super().eventFilter(obj, event)

    def on_select_box(self, eclick, erelease):
        """Callback when a box is selected on the plot for zooming or intersection finding"""
        # Handle case where coordinates might be None
        if eclick.xdata is None or eclick.ydata is None or erelease.xdata is None or erelease.ydata is None:
            return
        
        # If in intersection mode, delegate to that handler
        if self.intersection_mode:
            self.on_select_box_intersections(eclick, erelease)
            return
        
        # Otherwise, normal zoom behavior
        # Get the coordinates of the selection box
        x1, y1 = eclick.xdata, eclick.ydata
        x2, y2 = erelease.xdata, erelease.ydata
        
        # Swap if needed to ensure min < max
        xmin, xmax = min(x1, x2), max(x1, x2)
        ymin, ymax = min(y1, y2), max(y1, y2)
        
        # Update the current zoom bounds (but NOT the format bounds)
        self.xmin = xmin
        self.xmax = xmax
        self.ymin = ymin
        self.ymax = ymax
        
        # Show Reset Zoom button now that a zoom has been applied
        if hasattr(self, 'reset_zoom_button') and self.reset_zoom_button:
            self.reset_zoom_button.setVisible(True)

        # Redraw the plot
        self.update_plot()

    def open_report_options_dialog(self):
        """Open the report options dialog"""
        dialog = ReportOptionsDialog(
            self.report_options, self.saved_views, self
        )
        if dialog.exec_() == QDialog.Accepted:
            options = dialog.get_report_options()
            view_details = options.pop('view_details')
            self.report_options = options
            for view_name, details in view_details.items():
                if view_name in self.saved_views:
                    self.saved_views[view_name]['report_substation'] = details[
                        'substation'
                    ]
                    self.saved_views[view_name]['report_feeder_no'] = details[
                        'feeder_no'
                    ]

    def save_view(self):
        """Save current plot bounds and curve visibility state via the new Views tab dialog"""
        # Ensure all curves have IDs before capturing enabled states
        self.ensure_curve_ids()
        dialog = SaveViewDialog(self.saved_views, self)
        if dialog.exec_() == QDialog.Accepted:
            view_name = dialog.get_view_name()
            if not view_name:
                QMessageBox.warning(self, "Warning", "Please enter a view name")
                return
            
            # Dialog handles mode (overwrite vs. save as new), so no extra confirmation needed
            # Create view state dictionary with just bounds
            view_state = {
                'xmin': self.xmin,
                'xmax': self.xmax,
                'ymin': self.ymin,
                'ymax': self.ymax
            }
            
            # Store which curves are enabled for this view by curve ID (stable identifier)
            enabled_curve_ids = []
            for curve_data in self.curves_data:
                if curve_data['style'].get('enabled', True):
                    curve_id = curve_data.get('curve_id')
                    if curve_id:
                        enabled_curve_ids.append(curve_id)
            view_state['enabled_curve_ids'] = enabled_curve_ids
            
            self.saved_views[view_name] = view_state
            # Update left-side views list if present
            if hasattr(self, 'views_listbox') and self.views_listbox is not None:
                # Refresh list to include the (possibly new) name
                self.views_listbox.clear()
                for vn in sorted(self.saved_views.keys()):
                    self.views_listbox.addItem(vn)
            
            QMessageBox.information(self, "Saved", f"View '{view_name}' saved successfully")

    def save_current_view(self):
        """Save current view via inline prompt and update the Views tab list"""
        # Ensure all curves have IDs before capturing enabled states
        self.ensure_curve_ids()
        name, ok = QInputDialog.getText(self, "Save View", "Enter view name:")
        if not ok or not name.strip():
            return
        view_name = name.strip()

        # If exists, confirm overwrite
        if view_name in self.saved_views:
            reply = QMessageBox.question(
                self,
                "Overwrite View",
                f"View '{view_name}' already exists. Overwrite?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if reply != QMessageBox.Yes:
                return

        # Create view state
        view_state = {
            'xmin': self.xmin,
            'xmax': self.xmax,
            'ymin': self.ymin,
            'ymax': self.ymax,
            'enabled_curve_ids': [cd.get('curve_id') for cd in self.curves_data if cd['style'].get('enabled', True) and cd.get('curve_id')]
        }
        self.saved_views[view_name] = view_state

        # Update Views list
        if hasattr(self, 'views_listbox') and self.views_listbox is not None:
            self.views_listbox.clear()
            for vn in sorted(self.saved_views.keys()):
                self.views_listbox.addItem(vn)
        QMessageBox.information(self, "Saved", f"View '{view_name}' saved successfully")
    
    def recall_view(self):
        """Recall a previously saved view (from Views tab if selection exists, otherwise via dialog)"""
        if not self.saved_views:
            QMessageBox.warning(self, "Warning", "No saved views available")
            return

        # Prefer left-side selection if available
        if hasattr(self, 'views_listbox') and self.views_listbox is not None:
            current_item = self.views_listbox.currentItem()
        else:
            current_item = None

        if current_item is not None:
            view_name = current_item.text()
            if view_name not in self.saved_views:
                QMessageBox.warning(self, "Warning", "Please select a valid view")
                return
            view_state = self.saved_views[view_name]
            # Set graph title
            self.current_view_title = view_name
            # Apply bounds
            self.xmin = view_state.get('xmin', 10)
            self.xmax = view_state.get('xmax', 15000)
            self.ymin = view_state.get('ymin', 0.01)
            self.ymax = view_state.get('ymax', 15)
            # Apply curve visibility using curve IDs
            enabled_curve_ids = set(view_state.get('enabled_curve_ids', []))
            for curve_data in self.curves_data:
                cid = curve_data.get('curve_id')
                curve_data['style']['enabled'] = cid in enabled_curve_ids
            # Sync checkboxes
            for i in range(self.curves_listbox.count()):
                item = self.curves_listbox.item(i)
                widget = self.curves_listbox.itemWidget(item)
                if widget and i < len(self.curves_data):
                    checkbox = widget.findChild(QCheckBox)
                    if checkbox:
                        checkbox.blockSignals(True)
                        checkbox.setChecked(self.curves_data[i]['style'].get('enabled', True))
                        checkbox.blockSignals(False)
            self.update_plot()
            QMessageBox.information(self, "Recalled", f"View '{view_name}' recalled")
            return

        # Fallback to dialog-driven recall when no selection is made
        dialog = RecallViewDialog(self.saved_views, self)
        result = dialog.exec_()
        if result != QDialog.Accepted:
            return
        view_name = dialog.get_selected_view()
        if not view_name or view_name not in self.saved_views:
            QMessageBox.warning(self, "Warning", "Please select a view to recall")
            return
        view_state = self.saved_views[view_name]
        self.current_view_title = view_name
        self.xmin = view_state.get('xmin', 10)
        self.xmax = view_state.get('xmax', 15000)
        self.ymin = view_state.get('ymin', 0.01)
        self.ymax = view_state.get('ymax', 15)
        enabled_curve_ids = set(view_state.get('enabled_curve_ids', []))
        for curve_data in self.curves_data:
            cid = curve_data.get('curve_id')
            curve_data['style']['enabled'] = cid in enabled_curve_ids
        for i in range(self.curves_listbox.count()):
            item = self.curves_listbox.item(i)
            widget = self.curves_listbox.itemWidget(item)
            if widget and i < len(self.curves_data):
                checkbox = widget.findChild(QCheckBox)
                if checkbox:
                    checkbox.blockSignals(True)
                    checkbox.setChecked(self.curves_data[i]['style'].get('enabled', True))
                    checkbox.blockSignals(False)
        self.update_plot()
        QMessageBox.information(self, "Recalled", f"View '{view_name}' recalled")

    def delete_view(self):
        """Delete a saved view selected in the Views tab"""
        if not hasattr(self, 'views_listbox') or self.views_listbox is None:
            return
        current_item = self.views_listbox.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Warning", "Please select a view to delete")
            return
        view_name = current_item.text()
        if view_name not in self.saved_views:
            return
        reply = QMessageBox.question(
            self,
            "Delete View",
            f"Are you sure you want to delete view '{view_name}'?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            del self.saved_views[view_name]
            self.views_listbox.takeItem(self.views_listbox.currentRow())
            QMessageBox.information(self, "Deleted", f"View '{view_name}' deleted")

    def _rename_curve_in_views(self, old_name, new_name):
        """Update saved views and per-curve view memberships when a curve is renamed"""
        if not old_name or not new_name or old_name == new_name:
            return

        # Update saved views (enabled_curves lists)
        for view_state in self.saved_views.values():
            enabled = view_state.get('enabled_curves')
            if enabled:
                updated = [new_name if n == old_name else n for n in enabled]
                # Remove potential duplicates while preserving order
                seen = set()
                deduped = []
                for name in updated:
                    if name not in seen:
                        seen.add(name)
                        deduped.append(name)
                view_state['enabled_curves'] = deduped

        # Update per-curve 'views' membership lists in curves_data
        for curve_data in self.curves_data:
            style = curve_data['style']
            if 'views' in style and style.get('name') == new_name:
                # For the renamed curve, nothing to change; keep its views list
                continue
            if 'views' in style and style.get('name') == old_name:
                # If any lingering old-name entries (unlikely), keep them with old name
                # No rename needed; the curve itself got renamed already where called
                continue

        # Also ensure the renamed curve's own style keeps its views list intact
        # (already preserved since we didn't touch it here)

    def generate_report(self):
        """Generate a PDF report with chart and curve parameters"""
        if not self.saved_views:
            QMessageBox.warning(
                self, "No Saved Views",
                "Save at least one view before generating a report."
            )
            return

        options = QFileDialog.Options()
        default_name = "report.pdf"
        fname, _ = QFileDialog.getSaveFileName(self, "Save Report As PDF", default_name,
                                              "PDF Files (*.pdf);;All Files (*)", options=options)
        if not fname:
            return
        
        if not fname.lower().endswith('.pdf'):
            fname = fname + '.pdf'

        self._generate_saved_views_report(fname)

    def _generate_saved_views_report(self, fname):
        """Generate one PDF page for each saved view."""
        try:
            doc = SimpleDocTemplate(fname, pagesize=letter,
                                   rightMargin=0.5*inch, leftMargin=0.5*inch,
                                   topMargin=0.5*inch, bottomMargin=0.5*inch)
            story = []
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                leading=22,
                fontName='Helvetica-Bold',
                textColor=colors.HexColor('#17365d'),
                spaceAfter=4,
            )
            metadata_style = ParagraphStyle(
                'metadata', parent=styles['Normal'], fontSize=9, leading=12,
                textColor=colors.HexColor('#334155')
            )
            section_style = ParagraphStyle(
                'ReportSection',
                parent=styles['Heading2'],
                fontSize=13,
                leading=16,
                fontName='Helvetica-Bold',
                textColor=colors.HexColor('#17365d'),
                spaceBefore=3,
                spaceAfter=5,
            )
            footer_canvas = self._create_report_footer
            temp_paths = []
            original_state = {
                'bounds': (self.xmin, self.xmax, self.ymin, self.ymax),
                'title': self.current_view_title,
                'enabled': [curve['style'].get('enabled', True)
                            for curve in self.curves_data],
                'dark_mode': self.dark_mode
            }

            try:
                self.dark_mode = False
                configured_order = self.report_options.get('view_order', [])
                ordered_views = list(configured_order)
                ordered_views.extend(
                    name for name in sorted(self.saved_views)
                    if name not in ordered_views
                )
                included_views = set(
                    self.report_options.get('included_views', ordered_views)
                )
                ordered_views = [
                    name for name in ordered_views
                    if name in self.saved_views and name in included_views
                ]
                if not ordered_views:
                    QMessageBox.warning(
                        self, "No Views Selected",
                        "Select at least one saved view in Report Options."
                    )
                    return

                for page_index, view_name in enumerate(ordered_views):
                    view_state = self.saved_views[view_name]
                    self._apply_saved_view_state(view_name, view_state)
                    self.update_plot()

                    temp_img_path = os.path.join(
                        os.path.dirname(fname),
                        f'__temp_chart_{page_index}__.png'
                    )
                    temp_paths.append(temp_img_path)
                    self.fig.savefig(
                        temp_img_path,
                        format='png',
                        dpi=450,
                        bbox_inches='tight',
                        facecolor='#ffffff'
                    )

                    report_title = self.report_options.get(
                        'report_title', 'Overcurrent Coordination Report'
                    )
                    story.append(Paragraph(escape(str(report_title)), title_style))
                    story.append(Table(
                        [['', '']],
                        colWidths=[doc.width],
                        rowHeights=[0.04*inch],
                        style=TableStyle([
                            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#2f6fb2')),
                            ('LINEBELOW', (0, 0), (-1, -1), 0, colors.HexColor('#2f6fb2')),
                        ])
                    ))
                    story.append(Spacer(1, 0.1*inch))

                    metadata_items = [
                        ("System", self.report_options.get('system', '')),
                        ("Substation", view_state.get('report_substation', '')),
                        ("Devices", self.report_options.get('devices', '')),
                        ("Feeder No.", view_state.get('report_feeder_no', '')),
                        ("Author", self.report_options.get('author', '')),
                        ("Date", self.report_options.get('date', '')),
                    ]
                    metadata_rows = [
                        [
                            Paragraph(
                                f"<b>{escape(str(label))}:</b> {escape(str(value))}",
                                metadata_style
                            ) if value else ""
                            for label, value in metadata_items[index:index + 2]
                        ]
                        for index in range(0, len(metadata_items), 2)
                    ]
                    story.append(Table(
                        metadata_rows,
                        colWidths=[doc.width / 2, doc.width / 2],
                        style=TableStyle([
                            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f3f6fa')),
                            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
                            ('INNERGRID', (0, 0), (-1, -1), 0.25, colors.HexColor('#dbe2ea')),
                            ('LEFTPADDING', (0, 0), (-1, -1), 7),
                            ('RIGHTPADDING', (0, 0), (-1, -1), 7),
                            ('TOPPADDING', (0, 0), (-1, -1), 5),
                            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
                            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                        ])
                    ))
                    story.append(Spacer(1, 0.15*inch))

                    img_reader = ImageReader(temp_img_path)
                    img_width, img_height = img_reader.getSize()
                    target_width = doc.width
                    target_height = target_width * (img_height / img_width)
                    max_chart_height = 4.2*inch
                    if target_height > max_chart_height:
                        target_height = max_chart_height
                        target_width = target_height * (img_width / img_height)
                    story.append(Image(
                        temp_img_path, width=target_width, height=target_height
                    ))
                    story.append(Spacer(1, 0.15*inch))

                    table = self._build_report_curve_table(styles)
                    if table:
                        story.append(Paragraph("Curve Parameters", section_style))
                        story.append(table)

                    if page_index < len(ordered_views) - 1:
                        story.append(PageBreak())

                doc.build(
                    story,
                    onFirstPage=footer_canvas,
                    onLaterPages=footer_canvas
                )
            finally:
                self._restore_report_state(original_state)
                for temp_path in temp_paths:
                    if os.path.exists(temp_path):
                        os.remove(temp_path)

            QMessageBox.information(self, "Saved", f"Report saved to {fname}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to generate report: {e}")

    @staticmethod
    def _create_report_footer(canvas, doc):
        """Draw a subtle page footer on each report page."""
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor('#cbd5e1'))
        canvas.setLineWidth(0.5)
        canvas.line(doc.leftMargin, 0.38*inch, letter[0] - doc.rightMargin, 0.38*inch)
        canvas.setFillColor(colors.HexColor('#64748b'))
        canvas.setFont('Helvetica', 8)
        canvas.drawString(doc.leftMargin, 0.22*inch, "Coordination Curves Report")
        canvas.drawRightString(
            letter[0] - doc.rightMargin,
            0.22*inch,
            f"Page {doc.page}"
        )
        canvas.restoreState()

    def _apply_saved_view_state(self, view_name, view_state):
        """Apply a saved view without opening the recall dialog."""
        self.current_view_title = view_name
        self.xmin = view_state.get('xmin', 10)
        self.xmax = view_state.get('xmax', 15000)
        self.ymin = view_state.get('ymin', 0.01)
        self.ymax = view_state.get('ymax', 15)
        enabled_curve_ids = set(view_state.get('enabled_curve_ids', []))
        for curve in self.curves_data:
            curve['style']['enabled'] = curve.get('curve_id') in enabled_curve_ids

    def _restore_report_state(self, state):
        """Restore the interactive chart after report rendering."""
        self.xmin, self.xmax, self.ymin, self.ymax = state['bounds']
        self.current_view_title = state['title']
        self.dark_mode = state['dark_mode']
        for curve, enabled in zip(self.curves_data, state['enabled']):
            curve['style']['enabled'] = enabled
        self._sync_curve_list_checkboxes()
        self.update_plot()

    def _sync_curve_list_checkboxes(self):
        """Synchronize curve visibility checkboxes with current curve state."""
        for index in range(min(self.curves_listbox.count(), len(self.curves_data))):
            widget = self.curves_listbox.itemWidget(self.curves_listbox.item(index))
            checkbox = widget.findChild(QCheckBox) if widget else None
            if checkbox:
                checkbox.blockSignals(True)
                checkbox.setChecked(
                    self.curves_data[index]['style'].get('enabled', True)
                )
                checkbox.blockSignals(False)

    def _build_report_curve_table(self, styles):
        """Build the curve parameter table for the currently rendered view."""
        non_italic_curves = [
            (index, curve)
            for index, curve in enumerate(self.curves_data)
            if not curve['style'].get('is_separator')
            and curve['style'].get('enabled', True)
        ]

        if non_italic_curves:
                # Table header: Curve Name, Curve Type, CTR, Tap, Time Dial, Instant, Current In - A, Current In - Relay
                # Use Paragraphs in cells to enable automatic wrapping
                cell_style = ParagraphStyle('table_cell', parent=styles['Normal'], fontSize=8, leading=10, fontName='Helvetica', alignment=0)
                cell_center_style = ParagraphStyle('table_cell_center', parent=styles['Normal'], fontSize=8, leading=10, fontName='Helvetica', alignment=2)
                header_style = ParagraphStyle('table_header', parent=styles['Heading5'], fontSize=7.5, leading=9, fontName='Helvetica-Bold', alignment=1, textColor=colors.white)

                # Create table with new header row (row 0) and sub-headers (row 1)
                # Row 0: Merged cells for columns 1,2,3,4-5,6; independent cells for 7,8,9; merged for 10-11
                # Row 1: Original headers split appropriately
                top_headers = ['CURVE NAME', 'TYPE', 'CTR', 'TAP', '', 'TIME DIAL', 'INSTANT', '', 'CURRENT IN.', '', 'SHIFTED', '']
                sub_headers = ['', '', '', 'SEC.', 'PRI.', '', 'SEC.', 'PRI.', 'A', 'RELAY', 'TAP', 'INST.']
                
                table_data = [
                    [Paragraph(top_headers[i], header_style) for i in range(12)],
                    [Paragraph(sub_headers[i], header_style) for i in range(12)]
                ]

                for idx, curve_data in non_italic_curves:
                    name = curve_data['style'].get('name', f'Curve {idx+1}')
                    params = curve_data['params'] if curve_data['params'] else {}

                    if params and 'curve_type' in params:  # SEL curve with parameters
                        curve_type = params.get('curve_type', '')
                        ctr_val = params.get('ctr', '')
                        tap_val = params.get('tap', '')
                        timedial_val = params.get('timedial', '')
                        instant_val = params.get('instant', '')
                        current_a_val = params.get('current_a', '')
                        current_relay_val = params.get('current_relay', '')
                        # convert None to blank for display, ensure CTR prints as integer
                        ctr = self.format_report_value(ctr_val, is_integer=True)
                        tap = self.format_report_value(tap_val)
                        # Calculate column 5: CTR × TAP if both have values
                        if ctr_val and tap_val:
                            try:
                                tap_product = float(ctr_val) * float(tap_val)
                                tap_product_str = self.format_report_value(tap_product)
                            except (ValueError, TypeError):
                                tap_product_str = ''
                        else:
                            tap_product_str = ''
                        timedial = self.format_report_value(timedial_val)
                        instant = 'N/A' if instant_val is None else self.format_report_value(instant_val)
                        # Calculate column 8: CTR × INSTANT if both have values (instant cannot be N/A for this calculation)
                        if ctr_val and instant_val is not None:
                            try:
                                instant_product = float(ctr_val) * float(instant_val)
                                instant_product_str = self.format_report_value(instant_product)
                            except (ValueError, TypeError):
                                instant_product_str = ''
                        else:
                            instant_product_str = ''
                        current_a = self.format_report_value(current_a_val)
                        current_relay = self.format_report_value(current_relay_val)
                    else:
                        # Custom curves: display "Custom" as curve type, leave parameters blank
                        curve_type = 'Custom'
                        ctr = ''
                        tap = ''
                        tap_product_str = ''
                        timedial = ''
                        instant = ''
                        instant_product_str = ''
                        current_a = ''
                        current_relay = ''

                    # Calculate shifted values (columns 11 and 12)
                    # Column 11 = Column 5 × Column 9 / Column 10
                    shifted_tap = ''
                    if tap_product_str and current_a and current_relay:
                        try:
                            col5 = float(tap_product_str)
                            col9 = float(current_a)
                            col10 = float(current_relay)
                            if col10 != 0:
                                shifted_tap = self.format_report_value(col5 * col9 / col10)
                        except (ValueError, TypeError, ZeroDivisionError):
                            shifted_tap = ''
                    
                    # Column 12 = Column 8 × Column 9 / Column 10
                    shifted_inst = ''
                    if instant_product_str and current_a and current_relay:
                        try:
                            col8 = float(instant_product_str)
                            col9 = float(current_a)
                            col10 = float(current_relay)
                            if col10 != 0:
                                shifted_inst = self.format_report_value(col8 * col9 / col10)
                        except (ValueError, TypeError, ZeroDivisionError):
                            shifted_inst = ''

                    # If Instant (col 7) is N/A, keep derived columns consistent
                    if instant == 'N/A':
                        instant_product_str = 'N/A'
                        shifted_inst = 'N/A'
                    
                    row = [
                        Paragraph(escape(str(name)), cell_style),
                        str(curve_type),
                        str(ctr),
                        str(tap),
                        str(tap_product_str),
                        str(timedial),
                        str(instant),
                        str(instant_product_str),
                        str(current_a),
                        str(current_relay),
                        str(shifted_tap),
                        str(shifted_inst)
                    ]
                    table_data.append(row)

                # Column widths chosen to fit a single page
                col_widths = [
                    1.49*inch, 0.62*inch, 0.44*inch, 0.48*inch,
                    0.55*inch, 0.48*inch, 0.48*inch, 0.62*inch,
                    0.55*inch, 0.62*inch, 0.55*inch, 0.62*inch
                ]
                table = Table(
                    table_data,
                    colWidths=col_widths,
                    repeatRows=2
                )
                table_style = [
                    ('BACKGROUND', (0, 0), (-1, 1), colors.HexColor('#2f5f8f')),
                    ('TEXTCOLOR', (0, 0), (-1, 1), colors.white),
                    ('BACKGROUND', (0, 2), (-1, -1), colors.white),
                    ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                    ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ('FONTNAME', (0, 0), (-1, 1), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 1), 8),
                    ('TOPPADDING', (0, 0), (-1, -1), 5),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
                    ('LINEBELOW', (0, 0), (-1, 1), 0.75, colors.HexColor('#17365d')),
                    ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#9aa9b8')),
                    ('INNERGRID', (0, 0), (-1, -1), 0.35, colors.HexColor('#cbd5e1')),
                    ('FONTNAME', (0, 2), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 2), (-1, -1), 8),
                    ('TEXTCOLOR', (0, 2), (-1, -1), colors.HexColor('#243247')),
                    # Merged cells: columns 0,1,2 span rows 0-1
                    ('SPAN', (0, 0), (0, 1)),
                    ('SPAN', (1, 0), (1, 1)),
                    ('SPAN', (2, 0), (2, 1)),
                    # Columns 3-4 (TAP) are merged in row 0
                    ('SPAN', (3, 0), (4, 0)),
                    # Column 5 (Time Dial) spans rows 0-1
                    ('SPAN', (5, 0), (5, 1)),
                    # Columns 6-7 (INSTANT) are merged in row 0
                    ('SPAN', (6, 0), (7, 0)),
                    # Columns 8-9 (Current In) are merged in row 0
                    ('SPAN', (8, 0), (9, 0)),
                    # Columns 10-11 (SHIFTED) are merged in row 0
                    ('SPAN', (10, 0), (11, 0)),
                ]
                for row_index in range(2, len(table_data)):
                    if (row_index - 2) % 2:
                        table_style.append((
                            'BACKGROUND',
                            (0, row_index),
                            (-1, row_index),
                            colors.HexColor('#f3f6fa')
                        ))
                table.setStyle(TableStyle(table_style))
                return table
        return None

    def open_time_difference_dialog(self):
        """Open the Time Difference analysis dialog"""
        if len(self.curves_data) < 2:
            QMessageBox.warning(self, "Warning", "Please add at least 2 curves to perform Time Difference analysis")
            return
        
        dialog = TimeDifferenceDialog(self.curves_data, self)
        self.analysis_dialogs.append(dialog)  # Keep reference to prevent garbage collection
        self.time_difference_dialog = dialog  # Track for plot highlighting
        # Disable RectangleSelector so it doesn't interfere with curve selection
        if self.rect_selector:
            self.rect_selector.set_active(False)
        dialog.show()

    def find_curve_intersections(self):
        """Open the Find Intersections dialog"""
        if len(self.curves_data) < 2:
            QMessageBox.warning(self, "Warning", "Please add at least 2 curves to find intersections")
            return
        
        dialog = FindIntersectionsDialog(self)
        self.analysis_dialogs.append(dialog)  # Keep reference to prevent garbage collection
        self.intersection_dialog = dialog  # Store reference for callback
        self.intersection_mode = True  # Enable intersection mode when dialog opens
        dialog.show()
    
    def on_select_box_intersections(self, eclick, erelease):
        """Handle rectangle selection for intersection finding"""
        # Get the coordinates from the rectangle
        x_min = min(eclick.xdata, erelease.xdata)
        x_max = max(eclick.xdata, erelease.xdata)
        y_min = min(eclick.ydata, erelease.ydata)
        y_max = max(eclick.ydata, erelease.ydata)
        
        # Find all intersections between all curve pairs within the rectangle
        intersections_data = []
        
        # Check all pairs of curves
        for idx1 in range(len(self.curves_data)):
            curve_data1 = self.curves_data[idx1]
            
            # Skip disabled curves
            if not curve_data1['style'].get('enabled', True):
                continue
            
            # Get points for curve 1 (compute if parameterized line)
            curve1_points = curve_data1['points']
            params1 = curve_data1.get('params', {})
            curve_type1 = params1.get('curve_type')
            
            # For parameterized lines, compute points from bounds
            if not curve1_points and curve_type1 == 'Line':
                orientation = params1.get('orientation', 'vertical')
                val = float(params1.get('value', 0.0))
                x_start = float(self.xmin) if isinstance(self.xmin, (int, float)) else 0.1
                x_end = float(self.xmax) if isinstance(self.xmax, (int, float)) else 10000
                y_start = float(self.ymin) if isinstance(self.ymin, (int, float)) else 0.01
                y_end = float(self.ymax) if isinstance(self.ymax, (int, float)) else 100
                if orientation == 'horizontal':
                    curve1_points = [(x_start, val), (x_end, val)]
                else:
                    curve1_points = [(val, y_start), (val, y_end)]
            
            # Skip if still no points
            if not curve1_points:
                continue
            
            for idx2 in range(idx1 + 1, len(self.curves_data)):
                curve_data2 = self.curves_data[idx2]
                
                # Skip disabled curves
                if not curve_data2['style'].get('enabled', True):
                    continue
                
                # Get points for curve 2 (compute if parameterized line)
                curve2_points = curve_data2['points']
                params2 = curve_data2.get('params', {})
                curve_type2 = params2.get('curve_type')
                
                # For parameterized lines, compute points from bounds
                if not curve2_points and curve_type2 == 'Line':
                    orientation = params2.get('orientation', 'vertical')
                    val = float(params2.get('value', 0.0))
                    x_start = float(self.xmin) if isinstance(self.xmin, (int, float)) else 0.1
                    x_end = float(self.xmax) if isinstance(self.xmax, (int, float)) else 10000
                    y_start = float(self.ymin) if isinstance(self.ymin, (int, float)) else 0.01
                    y_end = float(self.ymax) if isinstance(self.ymax, (int, float)) else 100
                    if orientation == 'horizontal':
                        curve2_points = [(x_start, val), (x_end, val)]
                    else:
                        curve2_points = [(val, y_start), (val, y_end)]
                
                # Skip if still no points
                if not curve2_points:
                    continue
                
                curve1 = curve1_points
                curve2 = curve2_points
                name1 = curve_data1['style'].get('name', f'Curve {idx1+1}')
                name2 = curve_data2['style'].get('name', f'Curve {idx2+1}')
                
                # Find intersections between these two curves
                for i in range(len(curve1) - 1):
                    x1_start, y1_start = curve1[i]
                    x1_end, y1_end = curve1[i + 1]
                    
                    for j in range(len(curve2) - 1):
                        x2_start, y2_start = curve2[j]
                        x2_end, y2_end = curve2[j + 1]
                        
                        # Check if line segments might intersect (bounding box check in linear space)
                        x_min1, x_max1 = min(x1_start, x1_end), max(x1_start, x1_end)
                        x_min2, x_max2 = min(x2_start, x2_end), max(x2_start, x2_end)
                        y_min1, y_max1 = min(y1_start, y1_end), max(y1_start, y1_end)
                        y_min2, y_max2 = min(y2_start, y2_end), max(y2_start, y2_end)
                        
                        # Check if bounding boxes overlap
                        if x_max1 < x_min2 or x_max2 < x_min1 or y_max1 < y_min2 or y_max2 < y_min1:
                            continue
                        
                        # Convert to log space for proper interpolation on log-log plot
                        try:
                            log_x1_start = math.log(x1_start) if x1_start > 0 else None
                            log_y1_start = math.log(y1_start) if y1_start > 0 else None
                            log_x1_end = math.log(x1_end) if x1_end > 0 else None
                            log_y1_end = math.log(y1_end) if y1_end > 0 else None
                            log_x2_start = math.log(x2_start) if x2_start > 0 else None
                            log_y2_start = math.log(y2_start) if y2_start > 0 else None
                            log_x2_end = math.log(x2_end) if x2_end > 0 else None
                            log_y2_end = math.log(y2_end) if y2_end > 0 else None
                            
                            # Skip if any value is invalid for log
                            if None in [log_x1_start, log_y1_start, log_x1_end, log_y1_end,
                                       log_x2_start, log_y2_start, log_x2_end, log_y2_end]:
                                continue
                        except (ValueError, ZeroDivisionError):
                            continue
                        
                        # Line segment intersection using parametric form in log space
                        dx1_log = log_x1_end - log_x1_start
                        dy1_log = log_y1_end - log_y1_start
                        dx2_log = log_x2_end - log_x2_start
                        dy2_log = log_y2_end - log_y2_start
                        
                        denom = dx1_log * dy2_log - dy1_log * dx2_log
                        
                        if abs(denom) < 1e-10:  # Lines are parallel in log space
                            continue
                        
                        t = ((log_x2_start - log_x1_start) * dy2_log - (log_y2_start - log_y1_start) * dx2_log) / denom
                        s = ((log_x2_start - log_x1_start) * dy1_log - (log_y2_start - log_y1_start) * dx1_log) / denom
                        
                        # Check if intersection is within both line segments
                        if 0 <= t <= 1 and 0 <= s <= 1:
                            # Calculate intersection point in log space using line 1 parametrization
                            log_x_intersect = log_x1_start + t * dx1_log
                            log_y_intersect = log_y1_start + t * dy1_log
                            
                            # Verify with line 2 parametrization in log space
                            log_x_intersect_verify = log_x2_start + s * dx2_log
                            log_y_intersect_verify = log_y2_start + s * dy2_log
                            
                            # Use average of both calculations for better numerical stability
                            log_x_intersect = (log_x_intersect + log_x_intersect_verify) / 2.0
                            log_y_intersect = (log_y_intersect + log_y_intersect_verify) / 2.0
                            
                            # Convert back to linear space
                            x_intersect = math.exp(log_x_intersect)
                            y_intersect = math.exp(log_y_intersect)
                            
                            # Check if intersection is within the selected rectangle
                            if x_min <= x_intersect <= x_max and y_min <= y_intersect <= y_max:
                                intersections_data.append((x_intersect, y_intersect, name1, name2))
        
        # Remove duplicate intersections (same point found by multiple segment pairs)
        unique_intersections = []
        tolerance = 1e-6
        for point in intersections_data:
            x, y, n1, n2 = point
            is_duplicate = False
            for existing in unique_intersections:
                ex, ey, _, _ = existing
                if abs(x - ex) < tolerance and abs(y - ey) < tolerance:
                    is_duplicate = True
                    break
            if not is_duplicate:
                unique_intersections.append(point)
        
        # Display results in the dialog
        if self.intersection_dialog:
            self.intersection_dialog.display_intersections(unique_intersections)


    def save_project(self):
        """Save project to current file, or prompt for location if none exists"""
        if self.current_project_file:
            # Save directly to the current file
            self._save_project_to_file(self.current_project_file)
        else:
            # No current file, prompt for location
            self.save_project_as()
    
    def save_project_as(self):
        """Prompt user for save location and save project"""
        options = QFileDialog.Options()
        default_name = "project.json"
        fname, _ = QFileDialog.getSaveFileName(self, "Save Project As", default_name,
                                              "JSON Files (*.json);;All Files (*)", options=options)
        if fname:
            if not fname.lower().endswith('.json'):
                fname = fname + '.json'
            self._save_project_to_file(fname)
    
    def _save_project_to_file(self, fname):
        """Save project data to the specified file"""
        try:
            project_data = self._get_current_project_state()
            
            with open(fname, 'w') as f:
                json.dump(project_data, f, indent=2)
            
            # Update current project file and window title
            self.current_project_file = fname
            self._set_project_window_title()
            self.statusBar().showMessage(f"Saved: {os.path.basename(fname)}")
            QMessageBox.information(self, "Saved", f"Project saved to {fname}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save project: {e}")

    def _get_current_project_state(self):
        """Get the current project state as a dictionary"""
        # Ensure every curve has a top-level curve_id before serializing
        self.ensure_curve_ids()

        project_data = {
            'curves': [],
            'chart_settings': {
                'grid_enabled': self.grid_enabled,
                'grid_alpha': self.grid_alpha,
                'xmin': self.xmin,
                'xmax': self.xmax,
                'ymin': self.ymin,
                'ymax': self.ymax,
                'title_fontsize': self.title_fontsize,
                'label_fontsize': self.label_fontsize,
                'tick_fontsize': self.tick_fontsize,
                'legend_fontsize': self.legend_fontsize,
                'legend_location': self.legend_location
            },
            'report_options': self.report_options,
            'saved_views': self.saved_views,
            'relays_data': self.relays_data,
            'curves_data': [],  # Unified structure with points, style, params, and curve_id together
            # 'devices_data': self.devices_data  # Device information (disabled)
        }
        
        # Save curves in unified structure (no separate curve_styles section)
        for curve_data in self.curves_data:
            params = curve_data['params']
            # Check curve type
            curve_type_val = params.get('curve_type') if params else None
            is_sel_curve = isinstance(curve_type_val, str) and curve_type_val.upper().startswith('SEL')
            is_tdc_curve = isinstance(curve_type_val, str) and curve_type_val == 'Transformer Damage Curve'
            is_line_curve = isinstance(curve_type_val, str) and curve_type_val == 'Line'

            if is_sel_curve or is_tdc_curve or is_line_curve:
                # For SEL and TDC curves, save only params (not points - regenerated on load)
                unified_entry = {
                    'points': [],
                    'style': curve_data['style'],
                    'params': params,
                    'curve_id': curve_data.get('curve_id')
                }
            else:
                # For custom curves, save all points
                unified_entry = {
                    'points': [[float(x), float(y)] for x, y in curve_data['points']],
                    'style': curve_data['style'],
                    'params': params,
                    'curve_id': curve_data.get('curve_id')
                }
            project_data['curves_data'].append(unified_entry)
        
        return project_data
    
    def _has_unsaved_changes(self):
        """Check if there are unsaved changes compared to the saved file"""
        # If no curves exist and no file exists, no unsaved changes
        if not self.curves_data and not self.relays_data and not self.current_project_file:
            return False
        
        # If project content exists but no file, there are unsaved changes
        if (self.curves_data or self.relays_data) and not self.current_project_file:
            return True
        
        # If file exists, compare current state with saved state
        if self.current_project_file:
            try:
                with open(self.current_project_file, 'r') as f:
                    saved_data = json.load(f)
                if 'chart_settings' in saved_data:
                    saved_data['chart_settings'].setdefault('legend_location', 'upper left')
                for relay in saved_data.get('relays_data', []):
                    if isinstance(relay, dict):
                        for field in ('substation', 'remote_substation', 'voltage'):
                            relay.setdefault(field, '')
                current_data = self._get_current_project_state()
                # Compare the two dictionaries
                return json.dumps(saved_data, sort_keys=True) != json.dumps(current_data, sort_keys=True)
            except Exception:
                # If we can't read the file, assume there are unsaved changes
                return True
        
        return False
    
    def closeEvent(self, event):
        """Handle window close event - prompt to save if there are unsaved changes"""
        if self._has_unsaved_changes():
            reply = QMessageBox.question(
                self, 
                'Unsaved Changes',
                'You have unsaved changes. Do you want to save before closing?',
                QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel,
                QMessageBox.Save
            )
            
            if reply == QMessageBox.Save:
                self.save_project()
                # Check if save was successful (user might have cancelled save dialog)
                if self._has_unsaved_changes():
                    event.ignore()
                else:
                    event.accept()
            elif reply == QMessageBox.Discard:
                event.accept()
            else:  # Cancel
                event.ignore()
        else:
            event.accept()

    def load_project(self):
        options = QFileDialog.Options()
        fname, _ = QFileDialog.getOpenFileName(self, "Load Project", "",
                                              "JSON Files (*.json);;All Files (*)", options=options)
        if fname:
            # If the current project is empty, load in the existing window
            if not self.curves_data and not self.relays_data:
                self._load_project_from_file(fname)
            else:
                # Otherwise, launch a new instance of this program with the project file as an argument
                script_path = os.path.abspath(__file__)
                try:
                    subprocess.Popen([sys.executable, script_path, fname])
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Failed to launch new instance: {e}")
    
    def _load_project_from_file(self, project_file):
        """Load project from a file (used for command-line startup)"""
        try:
            with open(project_file, 'r') as f:
                project_data = json.load(f)
            
            # Clear existing curves
            self.clear_curves()
            
            # Load chart settings
            self.legend_location = 'upper left'
            if 'chart_settings' in project_data:
                settings = project_data['chart_settings']
                self.grid_enabled = settings.get('grid_enabled', True)
                self.grid_alpha = settings.get('grid_alpha', 0.3)
                self.xmin = settings.get('xmin', 10)
                self.xmax = settings.get('xmax', 15000)
                self.ymin = settings.get('ymin', 0.01)
                self.ymax = settings.get('ymax', 15)
                # Save the file bounds so Reset Zoom returns to these
                self.file_xmin = self.xmin
                self.file_xmax = self.xmax
                self.file_ymin = self.ymin
                self.file_ymax = self.ymax
                self.title_fontsize = settings.get('title_fontsize', 18)
                self.label_fontsize = settings.get('label_fontsize', 14)
                self.tick_fontsize = settings.get('tick_fontsize', 11)
                self.legend_fontsize = settings.get('legend_fontsize', 11)
                self.legend_location = settings.get('legend_location', 'upper left')
            
            # Load report options
            if 'report_options' in project_data:
                self.report_options = project_data['report_options']
            
            # Load saved views
            if 'saved_views' in project_data:
                self.saved_views = project_data['saved_views']
                # Populate Views tab list if available
                if hasattr(self, 'views_listbox') and self.views_listbox is not None:
                    self.views_listbox.clear()
                    for vn in sorted(self.saved_views.keys()):
                        self.views_listbox.addItem(vn)
            
            # Devices loading disabled/hidden
            self.devices_data = []

            self.relays_data = []
            for relay_entry in project_data.get("relays_data", []):
                if not isinstance(relay_entry, dict):
                    continue
                relay = dict(relay_entry)
                relay.setdefault("relay_id", self.generate_curve_id())
                relay.setdefault("name", "Unnamed Relay")
                relay.setdefault("substation", "")
                relay.setdefault("remote_substation", "")
                relay.setdefault("voltage", "")
                relay.setdefault("data_source", "")
                relay.setdefault("curve_type", "SEL-U1")
                relay.setdefault("ctr", 1.0)
                relay.setdefault("tap", 0.10)
                relay.setdefault("timedial", 1.0)
                relay.setdefault("instant", 10.0)
                self.relays_data.append(relay)
            self._refresh_relays_list()
            
            # Load curves
            if 'curves_data' in project_data:
                # NEW unified format: curves_data contains {points, style, params}
                for i, curve_entry in enumerate(project_data['curves_data']):
                    points = curve_entry.get('points', [])
                    style = curve_entry.get('style', {})
                    params = curve_entry.get('params', {})
                    params.setdefault('data_source', '')
                    params.pop("parent_curve_index", None)
                    params.pop("locked_parameters", None)
                    style.pop("is_child_curve", None)

                    relay_id = params.get("relay_id")
                    if relay_id is not None:
                        relay = next(
                            (item for item in self.relays_data
                             if item.get("relay_id") == relay_id),
                            None
                        )
                        if relay is None:
                            params.pop("relay_id", None)
                        else:
                            params.update({
                                "data_source": relay.get("data_source", ""),
                                "curve_type": relay.get("curve_type", "SEL-U1"),
                                "ctr": relay.get("ctr", 1.0),
                                "tap": relay.get("tap", 0.10),
                                "timedial": relay.get("timedial", 1.0),
                                "instant": relay.get("instant"),
                            })
                    
                    # Check if it's a SEL curve that needs regeneration
                    curve_type_val = params.get('curve_type') if params else None
                    is_sel_curve = isinstance(curve_type_val, str) and curve_type_val.upper().startswith('SEL')
                    is_tdc_curve = isinstance(curve_type_val, str) and curve_type_val == 'Transformer Damage Curve'
                    is_line_curve = isinstance(curve_type_val, str) and curve_type_val == 'Line'
                    
                    if is_sel_curve and not points:
                        # Regenerate SEL curve points from params
                        try:
                            tap = params.get('tap', 1.0)
                            instant = params.get('instant')
                            density = params.get('density', 50)
                            ctr = params.get('ctr', 1.0)
                            timedial = params.get('timedial', 1.0)
                            curve_type = params.get('curve_type', 'SEL-U1')
                            current_a = params.get('current_a', 1.0)
                            current_relay = params.get('current_relay', 1.0)
                            
                            # Use max_x if set, otherwise use chart xmax for instant=None curves
                            xmax_current = None
                            if instant is None:
                                if params.get('max_x'):
                                    xmax_current = float(params['max_x'])
                                else:
                                    xmax_current = self.xmax
                            
                            curve_lines, error_or_warning = AddCurveDialog.compute_SEL_curve(
                                tap, instant, density, ctr, timedial, curve_type,
                                current_a, current_relay, xmax_current=xmax_current
                            )
                            
                            if curve_lines:
                                # Parse generated points
                                point_list = []
                                for line in curve_lines.split('\n'):
                                    line = line.strip()
                                    if not line:
                                        continue
                                    if ',' in line:
                                        parts = line.split(',')
                                    else:
                                        parts = line.split()
                                    if len(parts) == 2:
                                        x, y = float(parts[0].strip()), float(parts[1].strip())
                                        if x > 0 and y > 0:
                                            point_list.append((x, y))
                            else:
                                point_list = []
                        except Exception:
                            point_list = []
                    elif is_tdc_curve and not points:
                        # Regenerate Transformer Damage Curve points from params
                        try:
                            mva_at = float(params.get('rated_mva', 0.0))
                            lv_kv = float(params.get('low_side_kv', 0.0))
                            z_percent = float(params.get('impedance', 0.0))
                            if mva_at > 0.0 and lv_kv > 0.0 and z_percent > 0.0:
                                import math
                                x3 = (mva_at * 1_000_000.0) / (lv_kv * 1000.0 * math.sqrt(3) * z_percent)
                                point_list = [
                                    (x3/2.0, 10.0),
                                    (x3/2.0, 8.0),
                                    (x3, 2.0)
                                ]
                            else:
                                point_list = []
                        except Exception:
                            point_list = []
                    elif is_line_curve and not points:
                        # Regenerate Line curve points from params and current bounds
                        try:
                            orientation = params.get('orientation', 'vertical')
                            val = float(params.get('value', 0.0))
                            x_start = float(self.xmin) if isinstance(self.xmin, (int, float)) else 0.1
                            x_end = float(self.xmax) if isinstance(self.xmax, (int, float)) else 10000
                            y_start = float(self.ymin) if isinstance(self.ymin, (int, float)) else 0.01
                            y_end = float(self.ymax) if isinstance(self.ymax, (int, float)) else 100
                            if orientation == 'horizontal':
                                point_list = [(x_start, val), (x_end, val)]
                            else:
                                point_list = [(val, y_start), (val, y_end)]
                        except Exception:
                            point_list = []
                    elif points:
                        # Convert points to tuples if needed
                        # Don't sort SEL curves - they're generated in correct order including instant point
                        if is_sel_curve:
                            point_list = [(float(p[0]), float(p[1])) for p in points]
                        else:
                            point_list = sorted([(float(p[0]), float(p[1])) for p in points])
                    else:
                        point_list = []
                    
                    # Ensure required style keys exist with defaults
                    style.setdefault('name', f"Curve {i+1}")
                    style.setdefault('line_style', '-')
                    style.setdefault('marker_size', 1)
                    style.setdefault('marker_style', 'o')
                    # Only randomize color if it's null in the loaded data
                    if style.get('color') is None:
                        style['color'] = self.generate_random_color()
                    style.setdefault('enabled', True)
                    
                    # Create curve_data entry with top-level curve_id only
                    curve_data = {
                        'points': point_list,
                        'style': style,
                        'params': params,
                        'curve_id': curve_entry.get('curve_id') or self.generate_curve_id()
                    }
                    
                    self.curves_data.append(curve_data)
                    
                    # Add to listbox with checkbox
                    name = style.get('name', f'Curve {i+1}')
                    is_enabled = style.get('enabled', True)
                    is_separator = style.get('is_separator', False)
                    row_index = i
                    item, widget, checkbox = self.create_curve_list_item(name, is_enabled, row_index, is_separator)
                    self.curves_listbox.addItem(item)
                    self.curves_listbox.setItemWidget(item, widget)
            
            self.update_plot()
            self.current_project_file = project_file
            self._set_project_window_title()
            self.statusBar().showMessage(f"Loaded: {os.path.basename(project_file)}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load project: {e}")
