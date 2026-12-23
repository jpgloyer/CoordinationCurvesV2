import json
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt5.QtWidgets import QApplication, QDialog

from dialogs.relay_dialog import RelayDialog
from main_window import LogLogPlotter


class RelayMetadataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        with patch.object(sys, "argv", ["test"]):
            self.window = LogLogPlotter()

    def tearDown(self):
        self.window.current_project_file = None
        self.window.curves_data = []
        self.window.relays_data = []
        self.window.close()

    def test_add_edit_and_project_round_trip(self):
        def add_relay(dialog):
            dialog.relay_name.setText("Relay A")
            dialog.substation.setText(" North ")
            dialog.remote_substation.setText(" South ")
            dialog.voltage.setText(" 115 kV ")
            return QDialog.Accepted

        with patch.object(RelayDialog, "exec_", add_relay):
            self.window.open_add_relay_dialog()
        relay = self.window.relays_data[0]
        self.assertEqual(relay["substation"], "North")
        self.assertEqual(relay["remote_substation"], "South")
        self.assertEqual(relay["voltage"], "115 kV")

        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "project.json")
            with patch("main_window.QMessageBox.information"):
                self.window._save_project_to_file(path)
            with patch("main_window.QMessageBox.critical") as error:
                self.window._load_project_from_file(path)
                error.assert_not_called()
            self.assertEqual(self.window.relays_data[0], relay)
            self.assertFalse(self.window._has_unsaved_changes())

            def edit_relay(dialog):
                self.assertEqual(dialog.substation.text(), "North")
                self.assertEqual(dialog.remote_substation.text(), "South")
                self.assertEqual(dialog.voltage.text(), "115 kV")
                dialog.remote_substation.setText("East")
                dialog.voltage.clear()
                return QDialog.Accepted

            self.window.relays_listbox.setCurrentRow(0)
            with patch.object(RelayDialog, "exec_", edit_relay):
                self.window.edit_selected_relay()
            self.assertEqual(self.window.relays_data[0]["remote_substation"], "East")
            self.assertEqual(self.window.relays_data[0]["voltage"], "")
            self.assertTrue(self.window._has_unsaved_changes())
            with patch("main_window.QMessageBox.information"):
                self.window._save_project_to_file(path)
            with patch("main_window.QMessageBox.critical") as error:
                self.window._load_project_from_file(path)
                error.assert_not_called()
            self.assertEqual(self.window.relays_data[0]["remote_substation"], "East")
            self.assertEqual(self.window.relays_data[0]["voltage"], "")

    def test_legacy_relay_defaults_to_empty_without_unsaved_changes(self):
        relay = RelayDialog().get_relay_data()
        relay["name"] = "Legacy"
        relay["relay_id"] = "relay-1"
        for field in ("substation", "remote_substation", "voltage"):
            del relay[field]
        project = self.window._get_current_project_state()
        project["relays_data"] = [relay]
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "legacy.json")
            with open(path, "w") as project_file:
                json.dump(project, project_file)
            with patch("main_window.QMessageBox.critical") as error:
                self.window._load_project_from_file(path)
                error.assert_not_called()
            loaded = self.window.relays_data[0]
            for field in ("substation", "remote_substation", "voltage"):
                self.assertEqual(loaded[field], "")
            self.assertFalse(self.window._has_unsaved_changes())
            dialog = RelayDialog(self.window, loaded)
            self.assertEqual(dialog.substation.text(), "")
            self.assertEqual(dialog.remote_substation.text(), "")
            self.assertEqual(dialog.voltage.text(), "")

    def test_metadata_does_not_change_linked_curve_parameters(self):
        relay = RelayDialog().get_relay_data()
        relay.update({"name": "Relay", "relay_id": "relay-1"})
        self.window.relays_data.append(relay)
        self.window._refresh_relays_list(0)
        params = {
            "relay_id": "relay-1", "data_source": "", "curve_type": "SEL-U1",
            "ctr": 1.0, "tap": 0.1, "timedial": 1.0, "instant": 10.0,
        }
        curve = {
            "points": [(10.0, 1.0), (100.0, 0.1)],
            "style": {
                "name": "Curve", "line_style": "-", "marker_style": "None",
                "marker_size": 1, "color": None,
            },
            "params": params.copy(),
            "curve_id": "curve-1",
        }
        self.window.insert_curve_at(0, curve)

        def edit_relay(dialog):
            dialog.substation.setText("North")
            dialog.remote_substation.setText("South")
            dialog.voltage.setText("115 kV")
            return QDialog.Accepted

        with patch.object(RelayDialog, "exec_", edit_relay), \
             patch("main_window.AddCurveDialog.compute_SEL_curve",
                   return_value=("10,1\n100,0.1", None)):
            self.window.edit_selected_relay()
        self.assertEqual(curve["params"], params)
        self.assertEqual(curve["points"], [(10.0, 1.0), (100.0, 0.1)])


if __name__ == "__main__":
    unittest.main()
