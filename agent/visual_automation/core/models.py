"""Immutable data models for visual automation states, anchors, actions, and results."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
import math
from pathlib import Path
import re
from typing import Any, Mapping

from .errors import ScenarioConfigError


_KEYCODE_PATTERN = re.compile(r"^[A-Z0-9_]{1,64}$")


@dataclass(frozen=True)
class Region:
    """Pixel-space bounding box (top-left origin)."""

    x: int
    y: int
    width: int
    height: int

    def __post_init__(self) -> None:
        for name, value in (
            ("x", self.x),
            ("y", self.y),
            ("width", self.width),
            ("height", self.height),
        ):
            if type(value) is not int:
                raise ScenarioConfigError(f"Region.{name} must be an integer")
        if self.x < 0 or self.y < 0:
            raise ScenarioConfigError("Region origin (x, y) must be non-negative")
        if self.width <= 0 or self.height <= 0:
            raise ScenarioConfigError("Region dimensions (width, height) must be positive")

    @property
    def right(self) -> int:
        return self.x + self.width

    @property
    def bottom(self) -> int:
        return self.y + self.height

    def clip_to(self, frame_width: int, frame_height: int) -> Region | None:
        """Clamp region to frame bounds; return None if completely outside."""
        x1 = max(0, self.x)
        y1 = max(0, self.y)
        x2 = min(frame_width, self.right)
        y2 = min(frame_height, self.bottom)
        if x2 <= x1 or y2 <= y1:
            return None
        return Region(x=x1, y=y1, width=x2 - x1, height=y2 - y1)

    def to_dict(self) -> dict[str, int]:
        return {"x": self.x, "y": self.y, "width": self.width, "height": self.height}


@dataclass(frozen=True)
class DeviceInfo:
    """Discovered automation target device metadata."""

    serial: str
    state: str
    model: str | None = None
    transport: str = "adb"


@dataclass(frozen=True)
class AdapterCapabilities:
    """Explicit capability declaration for a device/game connection adapter."""

    adapter_kind: str
    black_box_only: bool = True
    supports_screencap: bool = True
    supports_tap: bool = True
    supports_swipe: bool = True
    supports_keyevent: bool = True
    supports_text: bool = True


@dataclass(frozen=True)
class Frame:
    """Immutable captured screenshot frame preserving original unmodified bytes."""

    image_bytes: bytes
    width: int
    height: int
    media_type: str = "image/png"
    captured_at_monotonic: float = 0.0
    device_id: str = ""
    adapter_kind: str = "adb_blackbox"

    def __post_init__(self) -> None:
        if not isinstance(self.image_bytes, bytes) or not self.image_bytes:
            raise ScenarioConfigError("Frame.image_bytes must be non-empty bytes")
        if type(self.width) is not int or self.width <= 0:
            raise ScenarioConfigError("Frame.width must be a positive integer")
        if type(self.height) is not int or self.height <= 0:
            raise ScenarioConfigError("Frame.height must be a positive integer")
        if self.media_type not in {"image/png", "image/jpeg"}:
            raise ScenarioConfigError("Frame.media_type must be image/png or image/jpeg")


class ActionKind(StrEnum):
    TAP = "tap"
    SWIPE = "swipe"
    KEYEVENT = "keyevent"
    TEXT = "text"
    NOOP = "noop"


@dataclass(frozen=True)
class InputAction:
    """Allowed Black Box input action."""

    kind: ActionKind
    x: int | None = None
    y: int | None = None
    x2: int | None = None
    y2: int | None = None
    duration_ms: int | None = None
    keycode: str | None = None
    text: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.kind, ActionKind):
            raise ScenarioConfigError("InputAction.kind must be an ActionKind")
        if self.kind is ActionKind.TAP:
            self._require_non_negative_int("x", self.x)
            self._require_non_negative_int("y", self.y)
        elif self.kind is ActionKind.SWIPE:
            self._require_non_negative_int("x", self.x)
            self._require_non_negative_int("y", self.y)
            self._require_non_negative_int("x2", self.x2)
            self._require_non_negative_int("y2", self.y2)
            if self.duration_ms is not None:
                self._require_non_negative_int("duration_ms", self.duration_ms)
        elif self.kind is ActionKind.KEYEVENT:
            if not isinstance(self.keycode, str) or not _KEYCODE_PATTERN.fullmatch(self.keycode):
                raise ScenarioConfigError(
                    "KEYEVENT keycode must match ^[A-Z0-9_]{1,64}$ (e.g. KEYCODE_BACK or 4)"
                )
        elif self.kind is ActionKind.TEXT:
            if not isinstance(self.text, str) or not self.text:
                raise ScenarioConfigError("TEXT action requires a non-empty string")
            if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in self.text):
                raise ScenarioConfigError("TEXT action must not contain control characters")

    @staticmethod
    def _require_non_negative_int(name: str, value: int | None) -> None:
        if type(value) is not int or value < 0:
            raise ScenarioConfigError(f"InputAction.{name} must be a non-negative integer")

    @classmethod
    def tap(cls, x: int, y: int) -> InputAction:
        return cls(kind=ActionKind.TAP, x=x, y=y)

    @classmethod
    def swipe(
        cls,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        *,
        duration_ms: int | None = 300,
    ) -> InputAction:
        return cls(kind=ActionKind.SWIPE, x=x1, y=y1, x2=x2, y2=y2, duration_ms=duration_ms)

    @classmethod
    def keyevent(cls, keycode: str | int) -> InputAction:
        return cls(kind=ActionKind.KEYEVENT, keycode=str(keycode).upper())

    @classmethod
    def input_text(cls, value: str) -> InputAction:
        return cls(kind=ActionKind.TEXT, text=value)

    @classmethod
    def noop(cls) -> InputAction:
        return cls(kind=ActionKind.NOOP)

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {"kind": self.kind.value}
        for key in ("x", "y", "x2", "y2", "duration_ms", "keycode", "text"):
            val = getattr(self, key)
            if val is not None:
                payload[key] = val
        return payload


class AnchorRole(StrEnum):
    REQUIRED = "required"
    OPTIONAL = "optional"
    FORBIDDEN = "forbidden"


class AnchorKind(StrEnum):
    TEMPLATE = "template"
    OCR = "ocr"


@dataclass(frozen=True)
class AnchorSpec:
    """Visual template or OCR-assisted anchor specification for state detection."""

    name: str
    role: AnchorRole = AnchorRole.REQUIRED
    kind: AnchorKind = AnchorKind.TEMPLATE
    threshold: float = 0.85
    region: Region | None = None
    template_path: Path | None = None
    template_bytes: bytes | None = None
    ocr_text: str | None = None
    ocr_regex: str | None = None
    ocr_case_sensitive: bool = False
    weight: float = 1.0

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ScenarioConfigError("AnchorSpec.name must be a non-empty string")
        if not isinstance(self.role, AnchorRole):
            raise ScenarioConfigError("AnchorSpec.role must be an AnchorRole")
        if not isinstance(self.kind, AnchorKind):
            raise ScenarioConfigError("AnchorSpec.kind must be an AnchorKind")
        if not isinstance(self.threshold, (int, float)) or not math.isfinite(self.threshold):
            raise ScenarioConfigError("AnchorSpec.threshold must be a finite number")
        if not 0.0 < float(self.threshold) <= 1.0:
            raise ScenarioConfigError("AnchorSpec.threshold must be in (0.0, 1.0]")
        if not isinstance(self.weight, (int, float)) or not math.isfinite(self.weight) or self.weight <= 0:
            raise ScenarioConfigError("AnchorSpec.weight must be a positive finite number")

        if self.kind is AnchorKind.TEMPLATE:
            if self.template_path is None and self.template_bytes is None:
                raise ScenarioConfigError(
                    f"Template anchor '{self.name}' requires template_path or template_bytes"
                )
            if self.template_bytes is not None and not self.template_bytes:
                raise ScenarioConfigError(f"Template anchor '{self.name}' has empty template_bytes")
        elif self.kind is AnchorKind.OCR:
            if not self.ocr_text and not self.ocr_regex:
                raise ScenarioConfigError(
                    f"OCR anchor '{self.name}' requires ocr_text or ocr_regex"
                )
            if self.ocr_regex is not None:
                try:
                    re.compile(self.ocr_regex)
                except re.error as exc:
                    raise ScenarioConfigError(
                        f"OCR anchor '{self.name}' has invalid regex: {exc}"
                    ) from exc


@dataclass(frozen=True)
class AnchorMatch:
    """Evaluation outcome for a single anchor against a frame."""

    anchor_name: str
    role: AnchorRole
    kind: AnchorKind
    matched: bool
    score: float
    threshold: float
    bbox: Region | None = None
    backend: str = ""
    matched_text: str | None = None
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "anchor_name": self.anchor_name,
            "role": self.role.value,
            "kind": self.kind.value,
            "matched": self.matched,
            "score": round(self.score, 6),
            "threshold": self.threshold,
            "bbox": self.bbox.to_dict() if self.bbox else None,
            "backend": self.backend,
            "matched_text": self.matched_text,
            "error": self.error,
        }


@dataclass(frozen=True)
class StateSpec:
    """Screen state definition composed of required, optional, and forbidden anchors."""

    name: str
    anchors: tuple[AnchorSpec, ...]
    min_optional_matches: int = 0

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ScenarioConfigError("StateSpec.name must be a non-empty string")
        if not self.anchors:
            raise ScenarioConfigError(f"State '{self.name}' must define at least one anchor")
        seen_names: set[str] = set()
        required_count = 0
        optional_count = 0
        for anchor in self.anchors:
            if anchor.name in seen_names:
                raise ScenarioConfigError(
                    f"State '{self.name}' contains duplicate anchor name '{anchor.name}'"
                )
            seen_names.add(anchor.name)
            if anchor.role is AnchorRole.REQUIRED:
                required_count += 1
            elif anchor.role is AnchorRole.OPTIONAL:
                optional_count += 1
        if type(self.min_optional_matches) is not int or self.min_optional_matches < 0:
            raise ScenarioConfigError("StateSpec.min_optional_matches must be a non-negative int")
        if required_count == 0 and optional_count == 0:
            raise ScenarioConfigError(
                f"State '{self.name}' must have at least one required or optional anchor"
            )
        if self.min_optional_matches > optional_count:
            raise ScenarioConfigError(
                f"State '{self.name}' min_optional_matches ({self.min_optional_matches}) "
                f"exceeds optional anchor count ({optional_count})"
            )


class StateStatus(StrEnum):
    MATCHED = "matched"
    UNCERTAIN = "uncertain"


@dataclass(frozen=True)
class StateScore:
    """Detailed evaluation score for one candidate StateSpec."""

    state_name: str
    matched: bool
    vetoed_by_forbidden: bool
    score: float
    required_total: int
    required_matched: int
    optional_total: int
    optional_matched: int
    forbidden_matched: int
    anchor_matches: tuple[AnchorMatch, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "state_name": self.state_name,
            "matched": self.matched,
            "vetoed_by_forbidden": self.vetoed_by_forbidden,
            "score": round(self.score, 6),
            "required_total": self.required_total,
            "required_matched": self.required_matched,
            "optional_total": self.optional_total,
            "optional_matched": self.optional_matched,
            "forbidden_matched": self.forbidden_matched,
            "anchor_matches": [item.to_dict() for item in self.anchor_matches],
        }


@dataclass(frozen=True)
class StateDetectionResult:
    """Result of detecting the current screen state from a single Frame."""

    status: StateStatus
    state_name: str | None
    confidence: float
    reason: str
    scores: tuple[StateScore, ...]
    ambiguous_candidates: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status.value,
            "state_name": self.state_name,
            "confidence": round(self.confidence, 6),
            "reason": self.reason,
            "ambiguous_candidates": list(self.ambiguous_candidates),
            "scores": [item.to_dict() for item in self.scores],
        }


@dataclass(frozen=True)
class PollingPolicy:
    """Bounded polling policy replacing fixed sleeps for state transition validation."""

    timeout_s: float = 10.0
    interval_s: float = 0.5
    max_attempts: int = 20

    def __post_init__(self) -> None:
        if not isinstance(self.timeout_s, (int, float)) or not math.isfinite(self.timeout_s) or self.timeout_s <= 0:
            raise ScenarioConfigError("PollingPolicy.timeout_s must be a positive finite number")
        if not isinstance(self.interval_s, (int, float)) or not math.isfinite(self.interval_s) or self.interval_s < 0:
            raise ScenarioConfigError("PollingPolicy.interval_s must be a non-negative finite number")
        if type(self.max_attempts) is not int or self.max_attempts < 1:
            raise ScenarioConfigError("PollingPolicy.max_attempts must be an integer >= 1")


@dataclass(frozen=True)
class CheckpointSpec:
    """Metadata intent for publishing a validated checkpoint frame to captures/pending."""

    name: str
    project_id: str
    build_id: str
    locale_id: str
    category_id: str
    situation_id: str
    original_filename: str | None = None
    extra_metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not 1 <= len(self.name.strip()) <= 128:
            raise ScenarioConfigError("CheckpointSpec.name must be 1..128 characters")
        for key in ("project_id", "build_id", "locale_id", "category_id", "situation_id"):
            val = getattr(self, key)
            if not isinstance(val, str) or not val.strip():
                raise ScenarioConfigError(f"CheckpointSpec.{key} must be a non-empty UUID string")


@dataclass(frozen=True)
class ScenarioStep:
    """Single scenario transition step: optional precondition -> action -> bounded poll -> checkpoint."""

    name: str
    action: InputAction
    expected_after_states: tuple[str, ...]
    polling: PollingPolicy = field(default_factory=PollingPolicy)
    expected_before_states: tuple[str, ...] = ()
    precondition_polling: PollingPolicy | None = None
    checkpoint: CheckpointSpec | None = None
    continue_on_failure: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ScenarioConfigError("ScenarioStep.name must be a non-empty string")
        if not self.expected_after_states:
            raise ScenarioConfigError(
                f"ScenarioStep '{self.name}' must specify at least one expected_after_states entry"
            )


@dataclass(frozen=True)
class ScenarioSpec:
    """Complete visual automation scenario definition."""

    name: str
    states: tuple[StateSpec, ...]
    steps: tuple[ScenarioStep, ...]
    ambiguity_margin: float = 0.05

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not 1 <= len(self.name.strip()) <= 128:
            raise ScenarioConfigError("ScenarioSpec.name must be 1..128 characters")
        if not self.states:
            raise ScenarioConfigError("ScenarioSpec must define at least one StateSpec")
        if not self.steps:
            raise ScenarioConfigError("ScenarioSpec must define at least one ScenarioStep")
        if (
            not isinstance(self.ambiguity_margin, (int, float))
            or not math.isfinite(self.ambiguity_margin)
            or not 0.0 <= float(self.ambiguity_margin) <= 1.0
        ):
            raise ScenarioConfigError("ScenarioSpec.ambiguity_margin must be in [0.0, 1.0]")

        state_names: set[str] = set()
        for state in self.states:
            if state.name in state_names:
                raise ScenarioConfigError(f"Duplicate state name '{state.name}'")
            state_names.add(state.name)

        for step in self.steps:
            for target in (*step.expected_before_states, *step.expected_after_states):
                if target not in state_names:
                    raise ScenarioConfigError(
                        f"Step '{step.name}' references undefined state '{target}'"
                    )


@dataclass(frozen=True)
class CheckpointRecord:
    """Published checkpoint receipt returned by a CheckpointSink."""

    checkpoint_name: str
    client_upload_id: str
    item_dir: Path
    image_path: Path
    file_hash: str
    screen_state: str
    run_id: str


@dataclass(frozen=True)
class PollOutcome:
    """Outcome of a bounded polling loop waiting for an expected screen state."""

    matched: bool
    attempts: int
    elapsed_s: float
    reason: str
    last_frame: Frame | None
    last_detection: StateDetectionResult | None
    detections: tuple[StateDetectionResult, ...] = ()


@dataclass(frozen=True)
class StepResult:
    """Execution result for a single ScenarioStep."""

    step_name: str
    success: bool
    attempts: int
    elapsed_s: float
    detected_state: str | None
    reason: str
    checkpoint_record: CheckpointRecord | None = None
    debug_artifacts: tuple[Path, ...] = ()
    error: str | None = None
    last_detection: StateDetectionResult | None = None


@dataclass(frozen=True)
class ScenarioRunResult:
    """Aggregated outcome of running a ScenarioSpec."""

    run_id: str
    scenario_name: str
    device_id: str
    adapter_kind: str
    success: bool
    steps: tuple[StepResult, ...]
    checkpoints: tuple[CheckpointRecord, ...]
    failed_step: str | None = None
