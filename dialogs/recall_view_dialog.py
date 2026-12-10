from PyQt5.QtWidgets import QDialog, QListWidget, QPushButton, QVBoxLayout, QMessageBox, QLabel, QHBoxLayout


class RecallViewDialog(QDialog):
    def __init__(self, saved_views=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Recall View")
        self.setGeometry(300, 300, 300, 300)
        
        layout = QVBoxLayout()
        
        label = QLabel("Select a view to recall:")
        layout.addWidget(label)
        
        self.views_list = QListWidget()
        if saved_views:
            for view_name in sorted(saved_views.keys()):
                self.views_list.addItem(view_name)
        layout.addWidget(self.views_list)
        
        # Button layout
        button_layout = QHBoxLayout()
        recall_btn = QPushButton("Recall")
        recall_btn.clicked.connect(self.accept)
        delete_btn = QPushButton("Delete")
        delete_btn.clicked.connect(self.delete_view)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(recall_btn)
        button_layout.addWidget(delete_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        cancel_btn.setFocus()  # Set default focus to Cancel button
        self.deleted_view = None
    
    def get_selected_view(self):
        item = self.views_list.currentItem()
        return item.text() if item else None
    
    def delete_view(self):
        """Delete the selected view from the dialog"""
        current_item = self.views_list.currentItem()
        if current_item:
            view_name = current_item.text()
            reply = QMessageBox.question(
                self,
                "Delete View",
                f"Are you sure you want to delete view '{view_name}'?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if reply == QMessageBox.Yes:
                self.deleted_view = view_name
                row = self.views_list.row(current_item)
                self.views_list.takeItem(row)
                # Close dialog to propagate deletion back to caller
                self.accept()
