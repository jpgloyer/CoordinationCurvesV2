from PyQt5.QtWidgets import QDialog, QFormLayout, QLineEdit, QPushButton, QMessageBox, QRadioButton, QListWidget, QHBoxLayout, QVBoxLayout


class SaveViewDialog(QDialog):
    def __init__(self, saved_views=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Save View")
        self.setGeometry(300, 300, 760, 800)
        self.saved_views = saved_views or {}
        
        main_layout = QVBoxLayout()
        
        # Radio button: Overwrite existing
        self.overwrite_radio = QRadioButton("Overwrite existing view:")
        self.overwrite_radio.setChecked(True)
        self.overwrite_radio.toggled.connect(self._on_mode_changed)
        main_layout.addWidget(self.overwrite_radio)
        
        # Existing views list
        self.views_list = QListWidget()
        if self.saved_views:
            for view_name in sorted(self.saved_views.keys()):
                self.views_list.addItem(view_name)
        self.views_list.itemSelectionChanged.connect(self._on_view_selected)
        main_layout.addWidget(self.views_list)
        
        # Radio button: Save as new
        self.saveas_radio = QRadioButton("Save as new view:")
        self.saveas_radio.toggled.connect(self._on_mode_changed)
        main_layout.addWidget(self.saveas_radio)
        
        # Name entry
        form_layout = QFormLayout()
        self.view_name = QLineEdit()
        self.view_name.setPlaceholderText("Enter new view name")
        form_layout.addRow("View Name:", self.view_name)
        main_layout.addLayout(form_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        main_layout.addLayout(button_layout)
        
        self.setLayout(main_layout)
        cancel_btn.setFocus()  # Set default focus to Cancel button
        self._on_mode_changed()
    
    def _on_mode_changed(self):
        """Enable/disable list and name field based on selected mode"""
        self.views_list.setEnabled(self.overwrite_radio.isChecked())
        self.view_name.setEnabled(self.saveas_radio.isChecked())
        if self.overwrite_radio.isChecked() and self.views_list.currentItem():
            self.view_name.setText(self.views_list.currentItem().text())
        self.view_name.setPlaceholderText(
            "Enter new view name" if self.saveas_radio.isChecked() else "View name"
        )
    
    def _on_view_selected(self):
        """Auto-populate name field when a view is selected in overwrite mode"""
        if self.overwrite_radio.isChecked():
            item = self.views_list.currentItem()
            if item:
                self.view_name.setText(item.text())
    
    def get_view_name(self):
        return self.view_name.text().strip()
    
    def is_overwrite_mode(self):
        return self.overwrite_radio.isChecked()
