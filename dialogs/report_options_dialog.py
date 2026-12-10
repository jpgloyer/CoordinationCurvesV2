from PyQt5.QtWidgets import QDialog, QFormLayout, QLineEdit, QCheckBox, QPushButton, QMessageBox
from PyQt5.QtCore import Qt


class ReportOptionsDialog(QDialog):
    def __init__(self, report_options=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Report Options")
        self.setGeometry(200, 200, 500, 350)
        
        layout = QFormLayout()
        
        # Initialize report_options if not provided
        if report_options is None:
            report_options = {}
        
        # Report Title
        self.report_title = QLineEdit()
        self.report_title.setText(report_options.get('report_title', 'Overcurrent Coordination Report'))
        layout.addRow("Report Title:", self.report_title)
        
        # System
        self.system = QLineEdit()
        self.system.setText(report_options.get('system', ''))
        layout.addRow("System:", self.system)
        
        # Substation
        self.substation = QLineEdit()
        self.substation.setText(report_options.get('substation', ''))
        layout.addRow("Substation:", self.substation)
        
        # Date
        self.date = QLineEdit()
        self.date.setText(report_options.get('date', ''))
        layout.addRow("Date:", self.date)
        
        # Devices
        self.devices = QLineEdit()
        self.devices.setText(report_options.get('devices', ''))
        layout.addRow("Devices:", self.devices)
        
        # Feeder No.
        self.feeder_no = QLineEdit()
        self.feeder_no.setText(report_options.get('feeder_no', ''))
        layout.addRow("Feeder No.:", self.feeder_no)
        
        # Author
        self.author = QLineEdit()
        self.author.setText(report_options.get('author', ''))
        layout.addRow("Author:", self.author)
        
        # OK button
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.accept)
        layout.addRow(ok_btn)
        
        self.setLayout(layout)
    
    def get_report_options(self):
        """Return the report options as a dictionary"""
        return {
            'report_title': self.report_title.text(),
            'system': self.system.text(),
            'substation': self.substation.text(),
            'date': self.date.text(),
            'devices': self.devices.text(),
            'feeder_no': self.feeder_no.text(),
            'author': self.author.text()
        }
