import json
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt5.QtWidgets import QApplication

from dialogs.format_dialog import FormatDialog
from main_window import LogLogPlotter


class LegendLocationTests(unittest.TestCase):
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

    def test_apply_moves_legend_and_reopening_preserves_selection(self):
        self.window.curves_data = [{
            "points": [(10, 0.1), (100, 1)],
            "style": {
                "name": "Curve",
                "line_style": "-",
                "marker_style": "None",
                "marker_size": 1,
                "color": None,
            },
            "params": {},
        }]
        self.window.update_plot()
        axes = self.window.ax.get_window_extent()
        legend = self.window.ax.get_legend().get_window_extent()
        self.assertLess(legend.x0, (axes.x0 + axes.x1) / 2)
        self.assertGreater(legend.y1, (axes.y0 + axes.y1) / 2)

        self.window.open_format_dialog()
        dialog = self.window.findChildren(FormatDialog)[-1]
        dialog.legend_location.setCurrentIndex(dialog.legend_location.findData("lower right"))
        dialog.apply_btn.click()

        axes = self.window.ax.get_window_extent()
        legend = self.window.ax.get_legend().get_window_extent()
        self.assertGreater(legend.x0, (axes.x0 + axes.x1) / 2)
        self.assertLess(legend.y1, (axes.y0 + axes.y1) / 2)
        self.window.update_plot()
        legend = self.window.ax.get_legend().get_window_extent()
        self.assertGreater(legend.x0, (axes.x0 + axes.x1) / 2)
        self.assertLess(legend.y1, (axes.y0 + axes.y1) / 2)

        dialog.close()
        self.window.open_format_dialog()
        reopened = self.window.findChildren(FormatDialog)[-1]
        self.assertEqual(reopened.legend_location.currentData(), "lower right")
        for index in range(reopened.legend_location.count()):
            reopened.legend_location.setCurrentIndex(index)
            reopened.apply_btn.click()
            self.assertIsNotNone(self.window.ax.get_legend())
        reopened.close()

    def test_project_round_trip_and_legacy_default(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "project.json")
            self.window.legend_location = "lower right"
            with patch("main_window.QMessageBox.information"):
                self.window._save_project_to_file(path)
            self.window.legend_location = "center"
            with patch("main_window.QMessageBox.critical") as error:
                self.window._load_project_from_file(path)
                error.assert_not_called()
            self.assertEqual(self.window.legend_location, "lower right")
            self.assertFalse(self.window._has_unsaved_changes())

            with open(path) as project_file:
                project = json.load(project_file)
            del project["chart_settings"]["legend_location"]
            with open(path, "w") as project_file:
                json.dump(project, project_file)
            with patch("main_window.QMessageBox.critical") as error:
                self.window._load_project_from_file(path)
                error.assert_not_called()
            self.assertEqual(self.window.legend_location, "upper left")
            self.assertFalse(self.window._has_unsaved_changes())


if __name__ == "__main__":
    unittest.main()
