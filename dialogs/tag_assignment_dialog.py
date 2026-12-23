from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
    QMessageBox, QPushButton, QVBoxLayout
)


class TagAssignmentDialog(QDialog):
    def __init__(self, tags=None, selected_tags=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Assign Tags")
        self.resize(420, 440)

        self.tags = list(tags or [])
        selected = {name.casefold() for name in selected_tags or []}

        layout = QVBoxLayout()
        layout.addWidget(QLabel(
            "Select all tags that should include this object."
        ))

        self.tag_list = QListWidget()
        self._populate(selected)
        layout.addWidget(self.tag_list)

        add_layout = QHBoxLayout()
        self.new_tag = QLineEdit()
        self.new_tag.setPlaceholderText("New tag name")
        self.new_tag.returnPressed.connect(self.add_tag)
        add_button = QPushButton("Add Tag")
        add_button.clicked.connect(self.add_tag)
        add_layout.addWidget(self.new_tag)
        add_layout.addWidget(add_button)
        layout.addLayout(add_layout)

        button_layout = QHBoxLayout()
        button_layout.addStretch()
        ok_button = QPushButton("OK")
        ok_button.setProperty("primary", True)
        ok_button.clicked.connect(self.accept)
        cancel_button = QPushButton("Cancel")
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(ok_button)
        button_layout.addWidget(cancel_button)
        layout.addLayout(button_layout)
        self.setLayout(layout)

    def _populate(self, selected):
        self.tag_list.clear()
        for name in self.tags:
            item = QListWidgetItem(name)
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(
                Qt.Checked if name.casefold() in selected else Qt.Unchecked
            )
            self.tag_list.addItem(item)

    def add_tag(self):
        name = self.new_tag.text().strip()
        if not name:
            return
        existing = next(
            (tag for tag in self.tags if tag.casefold() == name.casefold()),
            None
        )
        if existing:
            QMessageBox.information(
                self, "Tag Exists", f"Tag '{existing}' already exists."
            )
            return
        self.tags.append(name)
        item = QListWidgetItem(name)
        item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
        item.setCheckState(Qt.Checked)
        self.tag_list.addItem(item)
        self.tag_list.scrollToItem(item)
        self.new_tag.clear()

    def selected_tag_names(self):
        return [
            self.tag_list.item(row).text()
            for row in range(self.tag_list.count())
            if self.tag_list.item(row).checkState() == Qt.Checked
        ]
