from PyQt5.QtWidgets import (
    QAbstractItemView, QDialog, QFormLayout, QGroupBox,
    QHBoxLayout, QLabel, QLineEdit, QPushButton, QTableWidget,
    QTableWidgetItem, QVBoxLayout
)
from PyQt5.QtCore import Qt


class ReportOptionsDialog(QDialog):
    def __init__(self, report_options=None, tags=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Report Options")
        self.resize(900, 560)

        self.report_options = report_options or {}
        self.tags = tags or []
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

        view_group = QGroupBox("Tags")
        view_layout = QVBoxLayout()
        view_layout.addWidget(QLabel(
            "Set Substation and Feeder No. for each tag. Reports include every tag."
        ))

        self.views_table = QTableWidget()
        self.views_table.setColumnCount(3)
        self.views_table.setHorizontalHeaderLabels([
            "Tag", "Substation", "Feeder No."
        ])
        self.views_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.views_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.views_table.verticalHeader().setVisible(False)
        header = self.views_table.horizontalHeader()
        header.setSectionResizeMode(0, header.Stretch)
        header.setSectionResizeMode(1, header.Stretch)
        header.setSectionResizeMode(2, header.ResizeToContents)
        view_layout.addWidget(self.views_table)

        controls_layout = QHBoxLayout()
        move_up_button = QPushButton("Move Up")
        move_up_button.clicked.connect(lambda: self.move_selected_row(-1))
        move_down_button = QPushButton("Move Down")
        move_down_button.clicked.connect(lambda: self.move_selected_row(1))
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
        self.views_table.setRowCount(0)
        for tag in self.tags:
            row = self.views_table.rowCount()
            self.views_table.insertRow(row)

            name_item = QTableWidgetItem(tag["name"])
            name_item.setFlags(name_item.flags() & ~Qt.ItemIsEditable)
            self.views_table.setItem(row, 0, name_item)

            self.views_table.setItem(
                row, 1,
                QTableWidgetItem(tag.get(
                    'report_substation',
                    self.report_options.get('substation', '')
                ))
            )
            self.views_table.setItem(
                row, 2,
                QTableWidgetItem(tag.get(
                    'report_feeder_no',
                    self.report_options.get('feeder_no', '')
                ))
            )
            self.views_table.setRowHeight(row, 32)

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
            'name': self.views_table.item(row, 0).text(),
            'substation': self.views_table.item(row, 1).text(),
            'feeder_no': self.views_table.item(row, 2).text(),
        }

    def set_row(self, row, values):
        name_item = QTableWidgetItem(values['name'])
        name_item.setFlags(name_item.flags() & ~Qt.ItemIsEditable)
        self.views_table.setItem(row, 0, name_item)
        self.views_table.setItem(
            row, 1, QTableWidgetItem(values['substation'])
        )
        self.views_table.setItem(
            row, 2, QTableWidgetItem(values['feeder_no'])
        )

    def get_report_options(self):
        tag_order = []
        tag_details = {}
        for row in range(self.views_table.rowCount()):
            values = self.take_row(row)
            tag_order.append(values['name'])
            tag_details[values['name']] = {
                'substation': values['substation'],
                'feeder_no': values['feeder_no'],
            }

        options = {
            'report_title': self.report_title.text(),
            'tag_order': tag_order,
            'tag_details': tag_details,
        }
        options.update({
            key: field.text() for key, field in self.global_fields.items()
        })
        return options
