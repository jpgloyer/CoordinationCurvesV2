from PyQt5.QtWidgets import (
    QButtonGroup, QCheckBox, QComboBox, QDialog, QDoubleSpinBox, QFormLayout, QFrame,
    QHBoxLayout, QLabel, QLineEdit, QMessageBox, QPushButton, QRadioButton,
    QScrollArea, QSpinBox, QStackedWidget, QTextEdit, QVBoxLayout, QWidget
)
from PyQt5.QtCore import Qt
import json
import numpy as np


class CurveTypeOption(QFrame):
    def __init__(self, radio_button, description, parent=None):
        super().__init__(parent)
        self.radio_button = radio_button
        self.setProperty("curveOption", True)
        self.setMinimumHeight(92)

        card_layout = QVBoxLayout()
        card_layout.setContentsMargins(16, 12, 16, 12)
        card_layout.setSpacing(4)
        radio_button.setProperty("curveOptionTitle", True)
        card_layout.addWidget(radio_button)
        helper = QLabel(description)
        helper.setProperty("helperText", True)
        helper.setWordWrap(True)
        helper.setContentsMargins(24, 0, 0, 0)
        card_layout.addWidget(helper)
        self.setLayout(card_layout)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.radio_button.setChecked(True)
        super().mousePressEvent(event)


class AddCurveDialog(QDialog):
    """Wizard dialog to add a curve. First page chooses type (Custom or SEL).
    Custom: enter x,y points (one per line).
    SEL: enter x points (one per line) and a function expression to generate y from x."""
    def __init__(self, parent=None, relays=None):
        super().__init__(parent)
        self.setWindowTitle("Add Curve")
        self.resize(680, 640)

        self.selected_type = 'Custom'
        self.result_text = ''
        self.curve_params = {}  # Store SEL curve parameters
        self.relays = relays or []

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(24, 20, 24, 18)
        main_layout.setSpacing(16)

        self.stack = QStackedWidget()

        # Page 0: select type
        page0 = QWidget()
        p0_layout = QVBoxLayout()
        p0_layout.setContentsMargins(4, 8, 4, 8)
        p0_layout.setSpacing(12)
        heading = QLabel("Add a Curve")
        heading.setProperty("dialogHeading", True)
        p0_layout.addWidget(heading)
        intro = QLabel("Choose the type of curve you want to create.")
        intro.setProperty("helperText", True)
        p0_layout.addWidget(intro)
        p0_layout.addSpacing(8)

        self.rb_custom = QRadioButton("Custom")
        self.rb_SEL = QRadioButton("SEL")
        self.rb_tdc = QRadioButton("Transformer Damage Curve")
        self.curve_type_group = QButtonGroup(self)
        self.curve_type_group.addButton(self.rb_custom)
        self.curve_type_group.addButton(self.rb_SEL)
        self.curve_type_group.addButton(self.rb_tdc)
        self.rb_custom.setChecked(True)
        p0_layout.addWidget(self._curve_type_option(
            self.rb_custom,
            "Enter individual current and time coordinate pairs."
        ))
        p0_layout.addWidget(self._curve_type_option(
            self.rb_SEL,
            "Generate an SEL inverse-time curve, optionally from a saved relay."
        ))
        p0_layout.addWidget(self._curve_type_option(
            self.rb_tdc,
            "Generate a transformer damage curve from equipment ratings."
        ))
        p0_layout.addStretch()
        page0.setLayout(p0_layout)
        self.stack.addWidget(page0)

        # Page 1: custom entry (x,y)
        page1 = QWidget()
        p1_layout = QVBoxLayout()
        p1_layout.setContentsMargins(4, 4, 4, 4)
        p1_layout.setSpacing(10)
        title = QLabel("Custom Curve")
        title.setProperty("dialogHeading", True)
        p1_layout.addWidget(title)
        p1_hint = QLabel("Enter one current/time coordinate pair per line.")
        p1_hint.setProperty("helperText", True)
        p1_layout.addWidget(p1_hint)
        # Curve name entry for Custom
        self.custom_name_edit = QLineEdit()
        self.custom_name_edit.setPlaceholderText("Curve Name")
        p1_layout.addWidget(QLabel("Curve Name:"))
        p1_layout.addWidget(self.custom_name_edit)
        self.custom_data_source = QLineEdit()
        p1_layout.addWidget(QLabel("Data Source:"))
        p1_layout.addWidget(self.custom_data_source)
        coordinates_label = QLabel("Coordinates:")
        coordinates_label.setProperty("section", True)
        p1_layout.addWidget(coordinates_label)
        coordinate_hint = QLabel("Use “x,y” or “x y”, one pair per line.")
        coordinate_hint.setProperty("helperText", True)
        p1_layout.addWidget(coordinate_hint)
        self.custom_text = QTextEdit()
        self.custom_text.setPlaceholderText("1,10\n2,20\n3,30")
        p1_layout.addWidget(self.custom_text)
        page1.setLayout(p1_layout)
        self.stack.addWidget(page1)

        # Page 2: SEL entry (Curve Name, Curve Type, CTR, Tap, TimeDial, Instant Trip, Point Density)
        page2 = QScrollArea()
        page2.setWidgetResizable(True)
        page2_content = QWidget()
        p2_layout = QFormLayout()
        p2_layout.setContentsMargins(4, 4, 8, 4)
        p2_layout.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        p2_layout.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)
        p2_title = QLabel("SEL Curve")
        p2_title.setProperty("dialogHeading", True)
        p2_layout.addRow(p2_title)
        self.relay_combo = QComboBox()
        self.relay_combo.addItem("Manual Entry", None)
        for relay in self.relays:
            self.relay_combo.addItem(relay.get("name", "Unnamed Relay"), relay.get("relay_id"))
        self.relay_combo.currentIndexChanged.connect(self.apply_selected_relay)
        p2_layout.addRow("Relay:", self.relay_combo)
        # Curve name entry for SEL
        self.sel_name_edit = QLineEdit()
        self.sel_name_edit.setPlaceholderText("Curve Name")
        p2_layout.addRow("Curve Name:", self.sel_name_edit)
        self.sel_data_source = QLineEdit()
        p2_layout.addRow("Data Source:", self.sel_data_source)
        # Curve type selector
        self.curve_type_combo = QComboBox()
        self.curve_type_combo.addItems(["SEL-U1", "SEL-U2", "SEL-U3", "SEL-U4", "SEL-U5"])
        p2_layout.addRow("Curve Type:", self.curve_type_combo)

        # CTR (new input)
        self.ctr_spin = QDoubleSpinBox()
        self.ctr_spin.setDecimals(0)
        self.ctr_spin.setSingleStep(1)
        self.ctr_spin.setRange(1, 6000)
        self.ctr_spin.setValue(1)
        p2_layout.addRow("CTR:", self.ctr_spin)

        # Tap (pickup)
        self.tap_spin = QDoubleSpinBox()
        self.tap_spin.setDecimals(2)
        self.tap_spin.setSingleStep(0.01)
        self.tap_spin.setRange(0.10, 16.00)
        self.tap_spin.setValue(0.10)
        p2_layout.addRow("Tap:", self.tap_spin)

        # TimeDial (new input)
        self.time_dial_spin = QDoubleSpinBox()
        self.time_dial_spin.setDecimals(2)
        self.time_dial_spin.setSingleStep(0.01)
        self.time_dial_spin.setRange(0.50, 15.00)
        self.time_dial_spin.setValue(1.00)
        p2_layout.addRow("TimeDial:", self.time_dial_spin)

        # Instant Trip
        self.instant_spin = QDoubleSpinBox()
        self.instant_spin.setDecimals(2)
        self.instant_spin.setRange(-1e9, 1e9)
        self.instant_spin.setValue(10.0)
        # Instant Trip (allow N/A)
        self.instant_na_check = QCheckBox("No Instant Trip")
        self.instant_na_check.setChecked(False)
        self.instant_spin.setEnabled(True)
        self.instant_na_check.stateChanged.connect(
            lambda state: self.instant_spin.setEnabled(
                state == 0 and not self.selected_relay()
            )
        )
        p2_layout.addRow("Instant Trip:", self.instant_spin)
        p2_layout.addRow("", self.instant_na_check)

        # Point density
        self.density_spin = QSpinBox()
        self.density_spin.setMinimum(2)
        self.density_spin.setMaximum(100000)
        self.density_spin.setValue(50)
        p2_layout.addRow("Point Density:", self.density_spin)

        # Maximum X Value (optional limit for upper bound)
        max_x_group = QWidget()
        max_x_layout = QHBoxLayout()
        max_x_layout.setContentsMargins(0, 0, 0, 0)
        self.max_x_check = QCheckBox("Set Maximum X Value")
        self.max_x_spin = QDoubleSpinBox()
        self.max_x_spin.setDecimals(1)
        self.max_x_spin.setRange(1, 1e12)
        self.max_x_spin.setValue(1000.0)
        self.max_x_spin.setEnabled(False)
        self.max_x_check.stateChanged.connect(lambda s: self.max_x_spin.setEnabled(s != 0))
        max_x_layout.addWidget(self.max_x_check)
        max_x_layout.addWidget(self.max_x_spin)
        max_x_layout.addStretch()
        max_x_group.setLayout(max_x_layout)
        p2_layout.addRow("", max_x_group)

        # Create Compensation Factors group
        comp_factors_group = QWidget()
        comp_layout = QFormLayout()
        comp_layout.setContentsMargins(0, 0, 0, 0)
        
        # Current In - A
        self.current_a_spin = QDoubleSpinBox()
        self.current_a_spin.setDecimals(1)
        self.current_a_spin.setRange(0.0, 1e12)
        self.current_a_spin.setValue(1.0)
        comp_layout.addRow("Current In - A:", self.current_a_spin)

        # Current In - Relay
        self.current_relay_spin = QDoubleSpinBox()
        self.current_relay_spin.setDecimals(1)
        self.current_relay_spin.setRange(1e-12, 1e12)
        self.current_relay_spin.setValue(1.0)
        comp_layout.addRow("Current In - Relay:", self.current_relay_spin)
        
        comp_factors_group.setLayout(comp_layout)
        p2_layout.addRow("Compensation Factors:", comp_factors_group)

        page2_content.setLayout(p2_layout)
        page2.setWidget(page2_content)
        self.stack.addWidget(page2)

        # Page 3: Transformer Damage Curve inputs
        page3 = QWidget()
        p3_layout = QFormLayout()
        p3_layout.setContentsMargins(4, 4, 4, 4)
        p3_layout.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        p3_layout.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)
        p3_title = QLabel("Transformer Damage Curve")
        p3_title.setProperty("dialogHeading", True)
        p3_layout.addRow(p3_title)
        # Curve Name (text allowed)
        self.tdc_name_edit = QLineEdit()
        p3_layout.addRow("Curve Name:", self.tdc_name_edit)
        self.tdc_data_source = QLineEdit()
        p3_layout.addRow("Data Source:", self.tdc_data_source)
        # Rated MVA (numeric only)
        self.tdc_rated_mva = QDoubleSpinBox()
        self.tdc_rated_mva.setDecimals(3)
        self.tdc_rated_mva.setRange(0.0, 1e9)
        self.tdc_rated_mva.setValue(0.0)
        p3_layout.addRow("Rated MVA:", self.tdc_rated_mva)
        # High side voltage (kV) (numeric only)
        self.tdc_high_side_kv = QDoubleSpinBox()
        self.tdc_high_side_kv.setDecimals(3)
        self.tdc_high_side_kv.setRange(0.0, 1e6)
        self.tdc_high_side_kv.setValue(0.0)
        p3_layout.addRow("High Side (kV):", self.tdc_high_side_kv)
        # Low side voltage (kV) (numeric only)
        self.tdc_low_side_kv = QDoubleSpinBox()
        self.tdc_low_side_kv.setDecimals(3)
        self.tdc_low_side_kv.setRange(0.0, 1e6)
        self.tdc_low_side_kv.setValue(0.0)
        p3_layout.addRow("Low Side (kV):", self.tdc_low_side_kv)
        # Transformer impedance (%) (numeric only, five decimals)
        self.tdc_impedance = QDoubleSpinBox()
        self.tdc_impedance.setDecimals(5)
        self.tdc_impedance.setRange(0.0, 100.0)
        self.tdc_impedance.setValue(0.0)
        p3_layout.addRow("Impedance:", self.tdc_impedance)

        page3.setLayout(p3_layout)
        self.stack.addWidget(page3)

        main_layout.addWidget(self.stack)

        # Navigation buttons
        nav_layout = QHBoxLayout()
        self.back_btn = QPushButton("Back")
        self.next_btn = QPushButton("Next")
        self.finish_btn = QPushButton("Finish")
        self.cancel_btn = QPushButton("Cancel")
        self.back_btn.clicked.connect(self.on_back)
        self.next_btn.clicked.connect(self.on_next)
        self.finish_btn.clicked.connect(self.on_finish)
        self.cancel_btn.clicked.connect(self.reject)
        nav_layout.addWidget(self.back_btn)
        nav_layout.addStretch()
        nav_layout.addWidget(self.next_btn)
        nav_layout.addWidget(self.finish_btn)
        nav_layout.addWidget(self.cancel_btn)

        main_layout.addLayout(nav_layout)

        self.setLayout(main_layout)
        self.cancel_btn.setFocus()  # Set default focus to Cancel button
        self.update_nav()

    @staticmethod
    def _curve_type_option(radio_button, description):
        """Build a compact option row for the curve type selector."""
        return CurveTypeOption(radio_button, description)

    def selected_relay(self):
        relay_id = self.relay_combo.currentData()
        return next(
            (relay for relay in self.relays if relay.get("relay_id") == relay_id),
            None
        )

    def apply_selected_relay(self):
        relay = self.selected_relay()
        linked_controls = (
            self.sel_data_source,
            self.curve_type_combo,
            self.ctr_spin,
            self.tap_spin,
            self.time_dial_spin,
            self.instant_spin,
            self.instant_na_check,
        )
        for control in linked_controls:
            control.setEnabled(relay is None)

        if relay is None:
            self.instant_spin.setEnabled(not self.instant_na_check.isChecked())
            return

        previous_name = self.sel_name_edit.property("relay_name")
        if not self.sel_name_edit.text().strip() or self.sel_name_edit.text().strip() == previous_name:
            self.sel_name_edit.setText(relay.get("name", ""))
        self.sel_name_edit.setProperty("relay_name", relay.get("name", ""))

        self.sel_data_source.setText(relay.get("data_source", ""))
        self.curve_type_combo.setCurrentText(relay.get("curve_type", "SEL-U1"))
        self.ctr_spin.setValue(float(relay.get("ctr", 1)))
        self.tap_spin.setValue(float(relay.get("tap", 0.10)))
        self.time_dial_spin.setValue(float(relay.get("timedial", 1.0)))
        instant = relay.get("instant")
        self.instant_na_check.setChecked(instant is None)
        if instant is not None:
            self.instant_spin.setValue(float(instant))

    def update_nav(self):
        idx = self.stack.currentIndex()
        self.back_btn.setVisible(idx != 0)
        # Next only visible on selection page
        self.next_btn.setVisible(idx == 0)
        self.finish_btn.setVisible(idx != 0)
        self.next_btn.setProperty("primary", True)
        self.finish_btn.setProperty("primary", True)

    def on_next(self):
        # Move to the appropriate page based on selection
        if self.rb_custom.isChecked():
            self.selected_type = 'Custom'
            self.stack.setCurrentIndex(1)
        elif self.rb_SEL.isChecked():
            self.selected_type = 'SEL'
            self.stack.setCurrentIndex(2)
        else:
            self.selected_type = 'TDC'
            self.stack.setCurrentIndex(3)
        self.update_nav()

    def on_back(self):
        self.stack.setCurrentIndex(0)
        self.update_nav()

    @staticmethod
    def compute_SEL_curve(tap, instant, density, ctr, timedial, curve_type, current_a=1.0, current_relay=1.0, xmax_current=None):
        """Compute SEL curve points and return (curve_lines, error_msg)"""
        if density < 2:
            return None, "Point density must be at least 2"

        # Multiply tap by CTR before generating x values
        tap_mod = tap * ctr

        # Compute scaling factor (will be applied after generating curve)
        try:
            if current_relay == 0:
                return None, "Current In - Relay must not be zero"
            factor = float(current_a) / float(current_relay)
        except Exception:
            factor = 1.0

        # If instant is None (N/A), use xmax_current (current A units) to derive the upper x bound
        if instant is None:
            if xmax_current is None:
                return None, "Instant is N/A but no chart xmax provided"
            try:
                desired_scaled_max = float(xmax_current)
                # compute x value before scaling so that after scaling it reaches desired_scaled_max
                instant_mod = desired_scaled_max / factor
            except Exception as e:
                return None, f"Invalid chart xmax: {e}"
        else:
            instant_mod = instant * ctr

        # validate positive bounds for log-spacing
        if tap_mod <= 0 or instant_mod <= 0:
            return None, "Tap*CTR and Instant (after applying CTR or scaling) must be positive for log spacing"
        if abs(instant_mod - tap_mod) < 1e-12:
            return None, "Tap and Instant Trip (after applying CTR) must be different values"

        # generate x values using logarithmic spacing (more even spacing on log chart)
        try:
            x_vals = np.logspace(np.log10(tap_mod), np.log10(instant_mod), density)
        except Exception as e:
            return None, f"Failed to generate x values: {e}"

        # compute y using the provided formula: Y = TimeDial*(C1 + C2/(X^C3 - 1))
        try:
            # select constants based on curve type
            if curve_type == 'SEL-U1':
                C1, C2, C3 = 0.0226, 0.0104, 0.02
            elif curve_type == 'SEL-U2':
                C1, C2, C3 = 0.18, 5.95, 2.0
            elif curve_type == 'SEL-U3':
                C1, C2, C3 = 0.0963, 3.88, 2.0
            elif curve_type == 'SEL-U4':
                C1, C2, C3 = 0.0352, 5.67, 2.0
            elif curve_type == 'SEL-U5':
                C1, C2, C3 = 0.00262, 0.00342, 0.02
            else:
                # fallback
                C1, C2, C3 = 1.0, 1.0, 3.0

            # compute X' = X/(Tap*CTR)
            if tap * ctr == 0.0:
                return None, "Tap * CTR must not be zero"

            x_mod = x_vals / (tap * ctr)
            denom = x_mod ** C3 - 1.0
            # avoid divide-by-zero and invalid: set such entries to np.inf
            with np.errstate(divide='ignore', invalid='ignore'):
                y_vals = timedial * (C1 + C2 / denom)
                y_vals = np.where(denom == 0, np.inf, y_vals)
        except Exception as e:
            return None, f"Failed to compute y values: {e}"

        # Filter out negative y values and infinity
        valid_pairs = [(float(x), float(y)) for x, y in zip(x_vals, y_vals) if y >= 0 and not np.isinf(y)]
        deleted_count = len(x_vals) - len(valid_pairs)
        
        if deleted_count > 0:
            warning_msg = f"{deleted_count} point(s) were deleted due to negative y values."
        else:
            warning_msg = None
        
        if not valid_pairs:
            return None, "All points resulted in negative y values. No curve to add."

        # Apply scaling to x points based on Current In - A / Current In - Relay
        try:
            if current_relay == 0:
                return None, "Current In - Relay must not be zero"
            factor = float(current_a) / float(current_relay)
        except Exception:
            factor = 1.0

        scaled_pairs = [(float(x) * factor, float(y)) for x, y in valid_pairs]
        # Filter to ensure scaled x positive
        scaled_pairs = [(x, y) for x, y in scaled_pairs if x > 0]
        
        # If Instant is set (not N/A), add an additional point with same X as last point but Y = 1/2 of last Y
        # This point is appended (not sorted) to maintain the curve order and create a vertical drop
        if instant is not None and scaled_pairs:
            last_x, last_y = scaled_pairs[-1]
            new_point = (last_x, last_y / 2.0)
            scaled_pairs.append(new_point)
        
        curve_lines = [f"{x},{y}" for x, y in scaled_pairs]
        return "\n".join(curve_lines), warning_msg


    def on_finish(self):
        idx = self.stack.currentIndex()
        if idx == 1:  # custom
            text = self.custom_text.toPlainText().strip()
            curve_name = self.custom_name_edit.text().strip()
            if not text:
                QMessageBox.critical(self, "Error", "Please enter coordinates")
                return
            if not curve_name:
                curve_name = f"Curve"  # fallback name
            self.result_text = text
            self.curve_params = {
                'curve_name': curve_name,
                'data_source': self.custom_data_source.text().strip()
            }
            self.accept()
            return
        elif idx == 2:  # SEL (Tap/InstantTrip/Density + curve type)
            tap = float(self.tap_spin.value())
            curve_name = self.sel_name_edit.text().strip()
            # Allow instant to be N/A
            if hasattr(self, 'instant_na_check') and self.instant_na_check.isChecked():
                instant = None
            else:
                instant = float(self.instant_spin.value())
            density = int(self.density_spin.value())
            ctr = float(self.ctr_spin.value())
            timedial = float(self.time_dial_spin.value())
            current_a = float(self.current_a_spin.value())
            current_relay = float(self.current_relay_spin.value())
            curve_type = self.curve_type_combo.currentText()

            # Determine xmax_current for curve computation
            xmax_current = None
            if instant is None:
                # If user set a manual max X, use that; otherwise use chart xmax
                if self.max_x_check.isChecked():
                    xmax_current = float(self.max_x_spin.value())
                else:
                    try:
                        parent = self.parent() if hasattr(self, 'parent') else None
                        if parent is not None:
                            xmax_current = float(getattr(parent, 'xmax', None))
                    except Exception:
                        xmax_current = None

            curve_lines, error_or_warning = self.compute_SEL_curve(
                tap, instant, density, ctr, timedial, curve_type,
                current_a, current_relay, xmax_current=xmax_current
            )
            
            if curve_lines is None:
                QMessageBox.critical(self, "Error", error_or_warning)
                return
            
            if error_or_warning:
                QMessageBox.warning(self, "Warning", error_or_warning)
            
            # Store parameters for later editing
            self.curve_params = {
                'curve_name': curve_name if curve_name else "Curve",
                'data_source': self.sel_data_source.text().strip(),
                'curve_type': curve_type,
                'ctr': ctr,
                'tap': tap,
                'timedial': timedial,
                'instant': instant,
                'density': density,
                'current_a': current_a,
                'current_relay': current_relay,
                'max_x': float(self.max_x_spin.value()) if self.max_x_check.isChecked() else None,
                'relay_id': self.relay_combo.currentData()
            }
            
            self.result_text = curve_lines
            self.accept()
        elif idx == 3:  # Transformer Damage Curve
            # Read and validate numeric inputs (spin boxes enforce numbers)
            name = self.tdc_name_edit.text().strip()
            mva_at = float(self.tdc_rated_mva.value())
            high_kv = float(self.tdc_high_side_kv.value())
            lv_kv = float(self.tdc_low_side_kv.value())
            z_percent = float(self.tdc_impedance.value())
            if mva_at == 0.0 or lv_kv == 0.0 or z_percent == 0.0:
                QMessageBox.critical(self, "Error", "Rated MVA, Low Side (kV), and Impedance must be non-zero.")
                return
            # Compute x3 using same spec as device dialog (backend unchanged)
            import math
            x3 = (mva_at * 1_000_000.0) / (lv_kv * 1000.0 * math.sqrt(3) * z_percent)
            points = [
                (x3/2.0, 10.0),
                (x3/2.0, 8.0),
                (x3, 2.0)
            ]
            curve_lines = "\n".join([f"{x},{y}" for x, y in points])
            curve_name = name or "Transformer Damage Curve"
            # Store params for potential future edits
            self.curve_params = {
                'curve_name': curve_name,
                'curve_type': 'Transformer Damage Curve',
                'data_source': self.tdc_data_source.text().strip(),
                'rated_mva': mva_at,
                'high_side_kv': high_kv,
                'low_side_kv': lv_kv,
                'impedance': z_percent
            }
            self.result_text = curve_lines
            self.accept()
