import os
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt5.QtWidgets import QApplication, QDialog, QPushButton

from dialogs.find_intersections_dialog import FindIntersectionsDialog
from main_window import LogLogPlotter


class IntersectionLineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        with patch.object(sys, "argv", ["test"]):
            self.window = LogLogPlotter()

    def tearDown(self):
        self.window.current_project_file = None
        self.window.curves_data = []
        self.window.close()

    def test_result_buttons_add_precise_lines_and_marker(self):
        dialog = FindIntersectionsDialog(self.window)
        dialog.display_intersections([
            (987.6543219, 2.123456789, "C", "D"),
            (123.4567891, 0.123456789, "A", "B"),
        ])
        table = dialog.results_table
        horizontal = table.cellWidget(0, 5)
        vertical = table.cellWidget(1, 6)
        marker = table.cellWidget(0, 4)
        horizontal.click()
        vertical.click()
        marker.click()

        h_line, v_line, marker_curve = self.window.curves_data
        self.assertEqual(h_line["params"]["value"], 0.123456789)
        self.assertEqual(h_line["params"]["orientation"], "horizontal")
        self.assertEqual(v_line["params"]["value"], 987.6543219)
        self.assertEqual(v_line["params"]["orientation"], "vertical")
        self.assertEqual(h_line["params"]["data_source"], "Intersection")
        self.assertEqual(marker_curve["points"], [(123.4567891, 0.123456789)])
        self.assertFalse(horizontal.isEnabled())
        self.assertFalse(vertical.isEnabled())
        self.assertFalse(marker.isEnabled())
        self.assertTrue(table.cellWidget(0, 6).isEnabled())
        self.assertTrue(table.cellWidget(1, 5).isEnabled())

        self.window.xmin, self.window.xmax = 20, 2000
        self.window.ymin, self.window.ymax = 0.02, 20
        self.window.update_plot()
        h_plot, v_plot = self.window.ax.lines[:2]
        self.assertEqual(list(h_plot.get_xdata()), [20.0, 2000.0])
        self.assertEqual(list(h_plot.get_ydata()), [0.123456789] * 2)
        self.assertEqual(list(v_plot.get_xdata()), [987.6543219] * 2)
        self.assertEqual(list(v_plot.get_ydata()), [0.02, 20.0])

        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "project.json")
            with patch("main_window.QMessageBox.information"):
                self.window._save_project_to_file(path)
            with patch("main_window.QMessageBox.critical") as error:
                self.window._load_project_from_file(path)
                error.assert_not_called()
            self.assertEqual(self.window.curves_data[0]["params"], h_line["params"])
            self.assertEqual(self.window.curves_data[1]["params"], v_line["params"])
            self.assertEqual(list(self.window.ax.lines[0].get_ydata()), [0.123456789] * 2)
            self.assertEqual(list(self.window.ax.lines[1].get_xdata()), [987.6543219] * 2)
        dialog.close()

    def test_manual_line_creation_still_uses_entered_settings(self):
        def choose_horizontal(dialog):
            next(button for button in dialog.findChildren(QPushButton)
                 if button.text() == "Horizontal Line").click()
            return QDialog.Accepted

        def enter_line(dialog):
            dialog.position.setValue(2.5)
            dialog.data_source.setText(" Source ")
            return QDialog.Accepted

        with patch.object(QDialog, "exec_", choose_horizontal), \
             patch("main_window.LineDialog.exec_", enter_line):
            self.window.open_add_line_dialog()

        line = self.window.curves_data[0]
        self.assertEqual(line["params"], {
            "curve_type": "Line",
            "orientation": "horizontal",
            "value": 2.5,
            "data_source": "Source",
        })
        self.assertEqual(list(self.window.ax.lines[0].get_ydata()), [2.5, 2.5])

    def test_lines_from_calculated_intersection(self):
        for name, points in (
            ("Rising", [(10, 0.1), (1000, 10)]),
            ("Falling", [(10, 10), (1000, 0.1)]),
        ):
            self.window.insert_curve_at(len(self.window.curves_data), {
                "points": points,
                "style": {
                    "name": name, "line_style": "-", "marker_style": "None",
                    "marker_size": 1, "color": None, "enabled": True,
                },
                "params": {},
                "curve_id": self.window.generate_curve_id(),
            })
        self.window.find_curve_intersections()
        self.window.on_select_box_intersections(
            SimpleNamespace(xdata=20, ydata=0.2),
            SimpleNamespace(xdata=500, ydata=5),
        )
        table = self.window.intersection_dialog.results_table
        self.assertEqual(table.rowCount(), 1)
        table.cellWidget(0, 5).click()
        table.cellWidget(0, 6).click()
        self.assertAlmostEqual(self.window.curves_data[-2]["params"]["value"], 1)
        self.assertAlmostEqual(self.window.curves_data[-1]["params"]["value"], 100)
        self.window.intersection_dialog.close()


if __name__ == "__main__":
    unittest.main()
