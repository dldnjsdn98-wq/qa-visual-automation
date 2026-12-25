"""Phase 4 execution layer: scenario loading, checkpoint publishing, bounded-polling runner."""

from .checkpoint import (
    CheckpointSink,
    DebugContextWriter,
    UploadSpoolCheckpointSink,
    assert_debug_dir_outside_spool,
    assert_path_outside_spool,
)
from .popups import (
    MAX_POPUP_DISMISSALS_PER_STEP,
    PopupDismissalBudget,
    try_dismiss_popups,
)
from .runner import CANCELLED_REASON, ScenarioRunner
from .scenario_loader import (
    load_scenario,
    load_scenario_json,
    load_structured_file,
    parse_scenario_dict,
)

__all__ = [
    "CANCELLED_REASON",
    "MAX_POPUP_DISMISSALS_PER_STEP",
    "PopupDismissalBudget",
    "try_dismiss_popups",
    "CheckpointSink",
    "DebugContextWriter",
    "ScenarioRunner",
    "UploadSpoolCheckpointSink",
    "assert_debug_dir_outside_spool",
    "assert_path_outside_spool",
    "load_scenario",
    "load_scenario_json",
    "load_structured_file",
    "parse_scenario_dict",
]
