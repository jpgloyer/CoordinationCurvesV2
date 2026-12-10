"""Dialog classes for Coordination Curves application."""

from .format_dialog import FormatDialog
from .save_view_dialog import SaveViewDialog
from .recall_view_dialog import RecallViewDialog
from .report_options_dialog import ReportOptionsDialog
from .curve_format_dialog import CurveFormatDialog
from .add_device_dialog import AddDeviceDialog
from .add_curve_dialog import AddCurveDialog
from .custom_line_dialog import CustomLineDialog
from .line_dialog import LineDialog
from .edit_custom_curve_dialog import EditCustomCurveDialog
from .create_child_curve_dialog import CreateChildCurveDialog
from .edit_curve_dialog import EditCurveDialog
from .edit_transformer_damage_curve_dialog import EditTransformerDamageCurveDialog
from .edit_line_curve_dialog import EditLineCurveDialog
from .find_intersections_dialog import FindIntersectionsDialog
from .time_difference_dialog import TimeDifferenceDialog

__all__ = [
    'FormatDialog',
    'SaveViewDialog',
    'RecallViewDialog',
    'ReportOptionsDialog',
    'CurveFormatDialog',
    'AddDeviceDialog',
    'AddCurveDialog',
    'CustomLineDialog',
    'LineDialog',
    'EditCustomCurveDialog',
    'CreateChildCurveDialog',
    'EditCurveDialog',
    'EditTransformerDamageCurveDialog',
    'EditLineCurveDialog',
    'FindIntersectionsDialog',
    'TimeDifferenceDialog',
]
