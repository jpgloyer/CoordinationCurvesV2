from PyQt5.QtWidgets import (
    QAbstractItemView, QCheckBox, QDialog, QFormLayout, QGroupBox,
    QHBoxLayout, QLabel, QLineEdit, QPushButton, QTableWidget,
    QTableWidgetItem, QVBoxLayout
)
from PyQt5.QtCore import Qt


class ReportOptionsDialog(QDialog):
    def __init__(self, report_options=None, saved_views=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Report Options")
        self.resize(900, 560)

        self.report_options = report_options or {}
        self.saved_views = saved_views or {}
        main_layout = QVBoxLayout()

        global_group = QGroupBox("Report Details")
        global_layout = QFormLayout()
        self.report_title = QLineEdit()
        self.report_title.setText(
            self.report_options.get(
                'report_title', 'Overcurrent Coordination Report'
            )
        )
        global_layout.addRow("Report Title:", self.report_title)

        global_fields = (
            ("system", "System:"),
            ("date", "Date:"),
            ("devices", "Devices:"),
            ("author", "Author:"),
        )
        self.global_fields = {}
        for key, label in global_fields:
            field = QLineEdit()
            field.setText(self.report_options.get(key, ''))
            self.global_fields[key] = field
            global_layout.addRow(label, field)
        global_group.setLayout(global_layout)
        main_layout.addWidget(global_group)

        view_group = QGroupBox("Saved Views")
        view_layout = QVBoxLayout()
        view_layout.addWidget(QLabel(
            "Choose report views and set Substation and Feeder No. for each view."
        ))

        self.views_table = QTableWidget()
        self.views_table.setColumnCount(4)
        self.views_table.setHorizontalHeaderLabels([
            "Include", "View", "Substation", "Feeder No."
        ])
        self.views_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.views_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.views_table.verticalHeader().setVisible(False)
        header = self.views_table.horizontalHeader()
        header.setSectionResizeMode(0, header.ResizeToContents)
        header.setSectionResizeMode(1, header.Stretch)
        header.setSectionResizeMode(2, header.Stretch)
        header.setSectionResizeMode(3, header.ResizeToContents)
        view_layout.addWidget(self.views_table)

        controls_layout = QHBoxLayout()
        select_all_button = QPushButton("Select All")
        select_all_button.clicked.connect(lambda: self.set_all_selected(True))
        select_none_button = QPushButton("Select None")
        select_none_button.clicked.connect(lambda: self.set_all_selected(False))
        move_up_button = QPushButton("Move Up")
        move_up_button.clicked.connect(lambda: self.move_selected_row(-1))
        move_down_button = QPushButton("Move Down")
        move_down_button.clicked.connect(lambda: self.move_selected_row(1))
        controls_layout.addWidget(select_all_button)
        controls_layout.addWidget(select_none_button)
        controls_layout.addStretch()
        controls_layout.addWidget(move_up_button)
        controls_layout.addWidget(move_down_button)
        view_layout.addLayout(controls_layout)
        view_group.setLayout(view_layout)
        main_layout.addWidget(view_group)

        button_layout = QHBoxLayout()
        ok_button = QPushButton("OK")
        ok_button.setProperty("primary", True)
        ok_button.clicked.connect(self.accept)
        cancel_button = QPushButton("Cancel")
        cancel_button.clicked.connect(self.reject)
        button_layout.addStretch()
        button_layout.addWidget(ok_button)
        button_layout.addWidget(cancel_button)
        main_layout.addLayout(button_layout)

        self.setLayout(main_layout)
        self.populate_views()
        cancel_button.setFocus()

    def populate_views(self):
        configured_order = self.report_options.get('view_order', [])
        view_names = list(configured_order)
        view_names.extend(
            name for name in sorted(self.saved_views) if name not in view_names
        )
        included_views = set(
            self.report_options.get('included_views', list(view_names))
        )

        self.views_table.setRowCount(0)
        for view_name in view_names:
            row = self.views_table.rowCount()
            self.views_table.insertRow(row)

            include_check = QCheckBox()
            include_check.setChecked(view_name in included_views)
            self.views_table.setCellWidget(row, 0, include_check)

            name_item = QTableWidgetItem(view_name)
            name_item.setFlags(name_item.flags() & ~Qt.ItemIsEditable)
            self.views_table.setItem(row, 1, name_item)

            view_state = self.saved_views.get(view_name, {})
            self.views_table.setItem(
                row, 2,
                QTableWidgetItem(view_state.get(
                    'report_substation',
                    self.report_options.get('substation', '')
                ))
            )
            self.views_table.setItem(
                row, 3,
                QTableWidgetItem(view_state.get(
                    'report_feeder_no',
                    self.report_options.get('feeder_no', '')
                ))
            )
            self.views_table.setRowHeight(row, 32)

    def set_all_selected(self, selected):
        for row in range(self.views_table.rowCount()):
            self.views_table.cellWidget(row, 0).setChecked(selected)

    def move_selected_row(self, offset):
        current_row = self.views_table.currentRow()
        target_row = current_row + offset
        if (
            current_row < 0
            or target_row < 0
            or target_row >= self.views_table.rowCount()
        ):
            return

        current_values = self.take_row(current_row)
        target_values = self.take_row(target_row)
        self.set_row(current_row, target_values)
        self.set_row(target_row, current_values)
        self.views_table.selectRow(target_row)

    def take_row(self, row):
        return {
            'name': self.views_table.item(row, 1).text(),
            'included': self.views_table.cellWidget(row, 0).isChecked(),
            'substation': self.views_table.item(row, 2).text(),
            'feeder_no': self.views_table.item(row, 3).text(),
        }

    def set_row(self, row, values):
        include_check = QCheckBox()
        include_check.setChecked(values['included'])
        self.views_table.setCellWidget(row, 0, include_check)
        name_item = QTableWidgetItem(values['name'])
        name_item.setFlags(name_item.flags() & ~Qt.ItemIsEditable)
        self.views_table.setItem(row, 1, name_item)
        self.views_table.setItem(
            row, 2, QTableWidgetItem(values['substation'])
        )
        self.views_table.setItem(
            row, 3, QTableWidgetItem(values['feeder_no'])
        )

    def get_report_options(self):
        included_views = []
        view_order = []
        view_details = {}
        for row in range(self.views_table.rowCount()):
            values = self.take_row(row)
            view_order.append(values['name'])
            if values['included']:
                included_views.append(values['name'])
            view_details[values['name']] = {
                'substation': values['substation'],
                'feeder_no': values['feeder_no'],
            }

        options = {
            'report_title': self.report_title.text(),
            'included_views': included_views,
            'view_order': view_order,
            'view_details': view_details,
        }
        options.update({
            key: field.text() for key, field in self.global_fields.items()
        })
        return options
