import json
import math
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt

from main_window import LogLogPlotter


class TagTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        with patch.object(sys, "argv", ["test"]):
            self.window = LogLogPlotter()

    def tearDown(self):
        self.window.current_project_file = None
        self.window.curves_data = []
        self.window.tags = []
        self.window.close()

    @staticmethod
    def curve(name, curve_id, points, **style):
        return {
            "points": points,
            "style": {
                "name": name,
                "line_style": "-",
                "marker_style": "None",
                "marker_size": 1,
                "color": None,
                **style,
            },
            "params": {},
            "curve_id": curve_id,
        }

    def test_legacy_views_become_tags_and_separators_are_discarded(self):
        project = {
            "chart_settings": {"xmin": 1, "xmax": 5, "ymin": 2, "ymax": 3},
            "saved_views": {
                "Feeder A": {
                    "enabled_curve_ids": ["curve-1"],
                    "report_substation": "North",
                    "report_feeder_no": "12",
                }
            },
            "curves_data": [
                self.curve("Separator", "separator", [], is_separator=True),
                self.curve("One", "curve-1", [[100, 1], [1000, 2]]),
                self.curve("Two", "curve-2", [[5000, 1], [9000, 2]]),
            ],
        }

        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "legacy.json")
            with open(path, "w") as project_file:
                json.dump(project, project_file)
            self.window._load_project_from_file(path)

            self.assertEqual([tag["name"] for tag in self.window.tags], ["Feeder A"])
            self.assertEqual(self.window.tags[0]["report_substation"], "North")
            self.assertEqual(self.window.tags[0]["report_feeder_no"], "12")
            self.assertEqual(len(self.window.curves_data), 2)
            self.assertEqual(self.window.curves_data[0]["tags"], ["Feeder A"])
            self.assertEqual(self.window.curves_data[1]["tags"], [])
            self.assertEqual((self.window.ymin, self.window.ymax), (0.1, 100))

            state = self.window._get_current_project_state()
            self.assertNotIn("saved_views", state)
            self.assertEqual(state["tags"], self.window.tags)

    def test_single_active_tag_filters_and_fits_x_axis(self):
        self.window._register_tag("Primary")
        self.window._register_tag("Backup")
        for curve in (
            {
                **self.curve("One", "curve-1", [(100, 1), (1000, 2)]),
                "tags": ["Primary"],
            },
            {
                **self.curve("Two", "curve-2", [(5000, 1), (10000, 2)]),
                "tags": ["Backup"],
            },
        ):
            self.window.insert_curve_at(len(self.window.curves_data), curve)

        self.window.active_tag = "Primary"
        self.window.update_plot()

        plotted_names = [line.get_label() for line in self.window.ax.lines]
        self.assertEqual(plotted_names, ["One"])
        self.assertLess(self.window.xmin, 100)
        self.assertGreater(self.window.xmax, 1000)
        self.assertAlmostEqual(
            math.log10(100 / self.window.xmin),
            math.log10(1000 / 100) * 0.05,
        )

    def test_tag_names_are_unique_case_insensitively(self):
        first = self.window._register_tag("Primary")
        second = self.window._register_tag(" primary ")

        self.assertIs(first, second)
        self.assertEqual(self.window._tag_names(), ["Primary"])

    def test_curve_reordering_uses_tag_independent_row_metadata(self):
        for name in ("One", "Two"):
            self.window.insert_curve_at(
                len(self.window.curves_data),
                self.curve(name, name.lower(), [(10, 1)]),
            )

        moved = self.window.curves_listbox.takeItem(1)
        self.window.curves_listbox.insertItem(0, moved)
        self.window.on_curves_reordered(None, 1, 1, 0, 0)

        self.assertEqual(
            [curve["style"]["name"] for curve in self.window.curves_data],
            ["Two", "One"],
        )

    def test_curve_list_only_contains_curves_matching_active_tag(self):
        self.window._register_tag("Primary")
        self.window._register_tag("Backup")
        self.window.insert_curve_at(
            0,
            {
                **self.curve("One", "curve-1", [(10, 1), (100, 2)]),
                "tags": ["Primary"],
            },
        )
        self.window.insert_curve_at(
            1,
            {
                **self.curve("Two", "curve-2", [(200, 1), (300, 2)]),
                "tags": ["Backup"],
            },
        )
        self.window.active_tag = "Primary"
        self.window.update_plot()

        self.assertEqual(self.window.curves_listbox.count(), 1)
        self.assertEqual(self.window.curves_listbox.item(0).text(), "")
        self.assertEqual(
            self.window.curves_listbox.item(0).data(Qt.UserRole),
            0,
        )
        widget = self.window.curves_listbox.itemWidget(
            self.window.curves_listbox.item(0)
        )
        self.assertEqual(widget.layout().itemAt(0).widget().text(), "One")

    def test_delete_uses_underlying_index_from_filtered_list(self):
        self.window._register_tag("Primary")
        self.window.insert_curve_at(
            0,
            {
                **self.curve("Hidden", "hidden", [(10, 1)]),
                "tags": ["Other"],
            },
        )
        self.window.insert_curve_at(
            1,
            {
                **self.curve("Visible", "visible", [(20, 1)]),
                "tags": ["Primary"],
            },
        )
        self.window.active_tag = "Primary"
        self.window.update_plot()
        self.window.curves_listbox.setCurrentRow(0)

        with patch("main_window.QMessageBox.question", return_value=16384):
            self.window.delete_selected_curve()

        self.assertEqual(
            [curve["style"]["name"] for curve in self.window.curves_data],
            ["Hidden"],
        )


if __name__ == "__main__":
    unittest.main()
