"""Phase 5 Record & Replay subpackage (recorder, replayer, scenario draft generator).

Layering: depends on ``core`` / ``adapters`` / ``vision`` / ``execution`` only.
"""

from .draft_generator import DraftGenerationResult, generate_scenario_draft
from .recorder import (
    MAX_RECORDING_JSON_BYTES,
    RECORDING_SCHEMA_VERSION,
    ActionRecorder,
    RecordedStep,
    RecordingSession,
    RecordingSessionRecord,
    atomic_write_bytes,
    atomic_write_json,
    load_recording,
)
from .replayer import (
    RecordingReplayer,
    ReplayReport,
    ReplayResult,
    ReplayStepResult,
)

__all__ = [
    "MAX_RECORDING_JSON_BYTES",
    "RECORDING_SCHEMA_VERSION",
    "ActionRecorder",
    "DraftGenerationResult",
    "RecordedStep",
    "RecordingReplayer",
    "RecordingSession",
    "RecordingSessionRecord",
    "ReplayReport",
    "ReplayResult",
    "ReplayStepResult",
    "atomic_write_bytes",
    "atomic_write_json",
    "generate_scenario_draft",
    "load_recording",
]
