"""Immutable data models for visual automation states, anchors, actions, and results."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
import math
from pathlib import Path
import re
from typing import Any, Mapping

from .coordinates import (
    ExpectedOrientation,
    NormalizedPoint,
    NormalizedRegion,
    Region,
    Resolution,
    UiScaleMode,
    map_normalized_point,
    map_normalized_region,
    scale_pixel_point,
    scale_pixel_region,
)
from .errors import ScenarioConfigError


_KEYCODE_PATTERN = re.compile(r"^[A-Z0-9_]{1,64}$")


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


_NORMALIZED_ACTION_FIELDS = ("nx", "ny", "nx2", "ny2")


@dataclass(frozen=True)
class InputAction:
    """Allowed Black Box input action.

    TAP/SWIPE coordinates are given EITHER as pixel ints (``x, y[, x2, y2]``) OR as
    resolution-independent normalized floats (``nx, ny[, nx2, ny2]`` in ``[0.0, 1.0]``),
    never mixed. Normalized actions must be converted with :meth:`resolve_for_resolution`
    before being dispatched to a device adapter.
    """

    kind: ActionKind
    x: int | None = None
    y: int | None = None
    x2: int | None = None
    y2: int | None = None
    duration_ms: int | None = None
    keycode: str | None = None
    text: str | None = None
    nx: float | None = None
    ny: float | None = None
    nx2: float | None = None
    ny2: float | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.kind, ActionKind):
            raise ScenarioConfigError("InputAction.kind must be an ActionKind")
        if self.kind is ActionKind.TAP:
            if self._validate_normalized(("nx", "ny"), pixel_fields=("x", "y")):
                return
            self._require_non_negative_int("x", self.x)
            self._require_non_negative_int("y", self.y)
        elif self.kind is ActionKind.SWIPE:
            if not self._validate_normalized(
                _NORMALIZED_ACTION_FIELDS, pixel_fields=("x", "y", "x2", "y2")
            ):
                self._require_non_negative_int("x", self.x)
                self._require_non_negative_int("y", self.y)
                self._require_non_negative_int("x2", self.x2)
                self._require_non_negative_int("y2", self.y2)
            if self.duration_ms is not None:
                self._require_non_negative_int("duration_ms", self.duration_ms)
        else:
            self._reject_normalized_fields(_NORMALIZED_ACTION_FIELDS)
        if self.kind is ActionKind.KEYEVENT:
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

    def _reject_normalized_fields(self, names: tuple[str, ...]) -> None:
        for name in names:
            if getattr(self, name) is not None:
                raise ScenarioConfigError(
                    f"InputAction.{name} is not supported for {self.kind.value} actions"
                )

    def _validate_normalized(
        self, normalized_fields: tuple[str, ...], *, pixel_fields: tuple[str, ...]
    ) -> bool:
        """Validate normalized coordinates; return True if this action uses them."""
        unused = tuple(name for name in _NORMALIZED_ACTION_FIELDS if name not in normalized_fields)
        self._reject_normalized_fields(unused)
        if all(getattr(self, name) is None for name in normalized_fields):
            return False
        if any(getattr(self, name) is not None for name in pixel_fields):
            raise ScenarioConfigError(
                f"{self.kind.value} action must use either pixel ({', '.join(pixel_fields)}) "
                f"or normalized ({', '.join(normalized_fields)}) coordinates, not both"
            )
        for name in normalized_fields:
            value = getattr(self, name)
            if (
                value is None
                or isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                or not 0.0 <= float(value) <= 1.0
            ):
                raise ScenarioConfigError(
                    f"InputAction.{name} must be a finite number in [0.0, 1.0]"
                )
            object.__setattr__(self, name, float(value))
        return True

    @property
    def is_normalized(self) -> bool:
        """True if TAP/SWIPE coordinates are expressed as normalized floats."""
        return self.nx is not None

    @classmethod
    def tap(cls, x: int, y: int) -> InputAction:
        return cls(kind=ActionKind.TAP, x=x, y=y)

    @classmethod
    def tap_normalized(cls, nx: float, ny: float) -> InputAction:
        return cls(kind=ActionKind.TAP, nx=nx, ny=ny)

    @classmethod
    def swipe_normalized(
        cls,
        nx1: float,
        ny1: float,
        nx2: float,
        ny2: float,
        *,
        duration_ms: int | None = 300,
    ) -> InputAction:
        return cls(
            kind=ActionKind.SWIPE, nx=nx1, ny=ny1, nx2=nx2, ny2=ny2, duration_ms=duration_ms
        )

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

    def resolve_for_resolution(
        self,
        resolution: Resolution,
        reference_resolution: Resolution | None = None,
        *,
        ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
    ) -> InputAction:
        """Return a pixel-coordinate action for ``resolution``.

        - Normalized TAP/SWIPE -> pixel coordinates of ``resolution`` (honoring
          ``ui_scale_mode`` when ``reference_resolution`` is set and non-stretch).
        - Pixel TAP/SWIPE with a differing ``reference_resolution`` -> scaled per ``ui_scale_mode``.
        - Otherwise (no reference, same resolution, or non-coordinate kinds) -> ``self``.
        """
        if not isinstance(resolution, Resolution):
            raise ScenarioConfigError("resolution must be a Resolution")
        if reference_resolution is not None and not isinstance(reference_resolution, Resolution):
            raise ScenarioConfigError("reference_resolution must be a Resolution or None")
        if not isinstance(ui_scale_mode, UiScaleMode):
            raise ScenarioConfigError("ui_scale_mode must be a UiScaleMode")
        if self.kind not in (ActionKind.TAP, ActionKind.SWIPE):
            return self

        if self.is_normalized:
            x, y = map_normalized_point(
                NormalizedPoint(self.nx, self.ny),  # type: ignore[arg-type]
                resolution,
                reference_resolution=reference_resolution,
                scale_mode=ui_scale_mode,
            )
            if self.kind is ActionKind.TAP:
                return InputAction(kind=ActionKind.TAP, x=x, y=y)
            x2, y2 = map_normalized_point(
                NormalizedPoint(self.nx2, self.ny2),  # type: ignore[arg-type]
                resolution,
                reference_resolution=reference_resolution,
                scale_mode=ui_scale_mode,
            )
            return InputAction(
                kind=ActionKind.SWIPE, x=x, y=y, x2=x2, y2=y2, duration_ms=self.duration_ms
            )

        if reference_resolution is None or reference_resolution == resolution:
            return self
        x, y = scale_pixel_point(
            self.x, self.y, reference_resolution, resolution, scale_mode=ui_scale_mode  # type: ignore[arg-type]
        )
        if self.kind is ActionKind.TAP:
            return InputAction(kind=ActionKind.TAP, x=x, y=y)
        x2, y2 = scale_pixel_point(
            self.x2, self.y2, reference_resolution, resolution, scale_mode=ui_scale_mode  # type: ignore[arg-type]
        )
        return InputAction(
            kind=ActionKind.SWIPE, x=x, y=y, x2=x2, y2=y2, duration_ms=self.duration_ms
        )

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {"kind": self.kind.value}
        for key in (
            "x",
            "y",
            "x2",
            "y2",
            "nx",
            "ny",
            "nx2",
            "ny2",
            "duration_ms",
            "keycode",
            "text",
        ):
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
    normalized_region: NormalizedRegion | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ScenarioConfigError("AnchorSpec.name must be a non-empty string")
        if not isinstance(self.role, AnchorRole):
            raise ScenarioConfigError("AnchorSpec.role must be an AnchorRole")
        if not isinstance(self.kind, AnchorKind):
            raise ScenarioConfigError("AnchorSpec.kind must be an AnchorKind")
        if self.region is not None and not isinstance(self.region, Region):
            raise ScenarioConfigError(f"AnchorSpec '{self.name}' region must be a Region")
        if self.normalized_region is not None:
            if not isinstance(self.normalized_region, NormalizedRegion):
                raise ScenarioConfigError(
                    f"AnchorSpec '{self.name}' normalized_region must be a NormalizedRegion"
                )
            if self.region is not None:
                raise ScenarioConfigError(
                    f"AnchorSpec '{self.name}' must not define both region and normalized_region"
                )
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

    def resolve_region(
        self,
        resolution: Resolution,
        reference_resolution: Resolution | None = None,
        *,
        ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
    ) -> Region | None:
        """Resolve the search ROI in pixels of ``resolution`` (None = whole frame)."""
        return _resolve_region(
            self.region,
            self.normalized_region,
            resolution,
            reference_resolution,
            ui_scale_mode=ui_scale_mode,
        )


def _resolve_region(
    region: Region | None,
    normalized_region: NormalizedRegion | None,
    resolution: Resolution,
    reference_resolution: Resolution | None,
    *,
    ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
) -> Region | None:
    """Shared pixel/normalized ROI resolution used by anchors, watch and ignore regions.

    - ``normalized_region`` -> pixels of ``resolution`` (honoring ``ui_scale_mode`` when
      ``reference_resolution`` is set and non-stretch).
    - Pixel ``region`` + differing ``reference_resolution`` -> scaled per ``ui_scale_mode``.
    - Pixel ``region`` otherwise -> returned unchanged.
    """
    if not isinstance(resolution, Resolution):
        raise ScenarioConfigError("resolution must be a Resolution")
    if reference_resolution is not None and not isinstance(reference_resolution, Resolution):
        raise ScenarioConfigError("reference_resolution must be a Resolution or None")
    if not isinstance(ui_scale_mode, UiScaleMode):
        raise ScenarioConfigError("ui_scale_mode must be a UiScaleMode")
    if normalized_region is not None:
        return map_normalized_region(
            normalized_region,
            resolution,
            reference_resolution=reference_resolution,
            scale_mode=ui_scale_mode,
        )
    if region is None:
        return None
    if reference_resolution is None or reference_resolution == resolution:
        return region
    return scale_pixel_region(region, reference_resolution, resolution, scale_mode=ui_scale_mode)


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
    tied_candidates: tuple[str, ...] = ()
    """For ``ambiguous_states`` only: matched states within the margin of the best score."""

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status.value,
            "state_name": self.state_name,
            "confidence": round(self.confidence, 6),
            "reason": self.reason,
            "ambiguous_candidates": list(self.ambiguous_candidates),
            "tied_candidates": list(self.tied_candidates),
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
class WatchRegionSpec:
    """ROI watched for visual and OCR/data changes against a baseline run.

    Exactly one of ``region`` (pixels) or ``normalized_region`` must be given. Consumers
    should use :meth:`resolve_region` instead of reading ``region`` directly, because
    ``region`` is None for normalized-only specs.
    """

    name: str
    region: Region | None = None
    check_visual: bool = True
    visual_threshold: float = 0.98
    check_ocr: bool = True
    expected_text: str | None = None
    expect_change: bool = False
    normalized_region: NormalizedRegion | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ScenarioConfigError("WatchRegionSpec.name must be a non-empty string")
        if self.region is None and self.normalized_region is None:
            raise ScenarioConfigError(
                f"WatchRegionSpec '{self.name}' requires region or normalized_region"
            )
        if self.region is not None and self.normalized_region is not None:
            raise ScenarioConfigError(
                f"WatchRegionSpec '{self.name}' must not define both region and normalized_region"
            )
        if self.region is not None and not isinstance(self.region, Region):
            raise ScenarioConfigError(f"WatchRegionSpec '{self.name}' region must be a Region")
        if self.normalized_region is not None and not isinstance(
            self.normalized_region, NormalizedRegion
        ):
            raise ScenarioConfigError(
                f"WatchRegionSpec '{self.name}' normalized_region must be a NormalizedRegion"
            )
        if (
            isinstance(self.visual_threshold, bool)
            or not isinstance(self.visual_threshold, (int, float))
            or not math.isfinite(self.visual_threshold)
            or not 0.0 <= float(self.visual_threshold) <= 1.0
        ):
            raise ScenarioConfigError(
                f"WatchRegionSpec '{self.name}' visual_threshold must be in [0.0, 1.0]"
            )
        for key in ("check_visual", "check_ocr", "expect_change"):
            if type(getattr(self, key)) is not bool:
                raise ScenarioConfigError(f"WatchRegionSpec '{self.name}' {key} must be a boolean")
        if self.expected_text is not None and not isinstance(self.expected_text, str):
            raise ScenarioConfigError(f"WatchRegionSpec '{self.name}' expected_text must be a string")

    def resolve_region(
        self,
        resolution: Resolution,
        reference_resolution: Resolution | None = None,
        *,
        ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
    ) -> Region:
        """Resolve the watched ROI in pixels of ``resolution``."""
        resolved = _resolve_region(
            self.region,
            self.normalized_region,
            resolution,
            reference_resolution,
            ui_scale_mode=ui_scale_mode,
        )
        if resolved is None:  # unreachable: __post_init__ requires one region form
            raise ScenarioConfigError(f"WatchRegionSpec '{self.name}' has no region")
        return resolved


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
    watch_regions: tuple[WatchRegionSpec, ...] = ()
    delay_before_s: float = 0.0
    tap_target: AnchorSpec | None = None
    # States that may tie with an expected one on the after-screen. Seen alone they do not pass the step.
    tie_states: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ScenarioConfigError("ScenarioStep.name must be a non-empty string")
        if (
            isinstance(self.delay_before_s, bool)
            or not isinstance(self.delay_before_s, (int, float))
            or not math.isfinite(self.delay_before_s)
            or not 0.0 <= float(self.delay_before_s) <= 60.0
        ):
            raise ScenarioConfigError(
                f"ScenarioStep '{self.name}' delay_before_s must be in [0.0, 60.0]"
            )
        if self.tap_target is not None:
            if not isinstance(self.tap_target, AnchorSpec):
                raise ScenarioConfigError(
                    f"ScenarioStep '{self.name}' tap_target must be an AnchorSpec"
                )
            if self.tap_target.role is AnchorRole.FORBIDDEN:
                raise ScenarioConfigError(
                    f"ScenarioStep '{self.name}' tap_target must not use the forbidden role"
                )
            if self.action.kind is not ActionKind.TAP:
                raise ScenarioConfigError(
                    f"ScenarioStep '{self.name}' tap_target is only valid for tap actions, "
                    f"got {self.action.kind.value}"
                )
        seen_regions: set[str] = set()
        for watch in self.watch_regions:
            if watch.name in seen_regions:
                raise ScenarioConfigError(
                    f"ScenarioStep '{self.name}' has duplicate watch region name '{watch.name}'"
                )
            seen_regions.add(watch.name)
        if not self.expected_after_states:
            raise ScenarioConfigError(
                f"ScenarioStep '{self.name}' must specify at least one expected_after_states entry"
            )


MAX_POPUP_DISMISS_ATTEMPTS = 3
"""Upper bound for ``DismissPopupSpec.max_attempts`` (PLAN-GAP-05)."""


@dataclass(frozen=True)
class DismissPopupSpec:
    """Black-box rule for closing an interrupting popup (notice, permission, ad) (PLAN-GAP-05).

    When ``anchor`` is visually detected on a frame that does not match the expected state,
    the runner taps ``tap_action`` (pixel or normalized TAP, resolved against the live
    frame), or, when it is ``None``, the center of the matched anchor box (falling back to
    the center of the resolved anchor region). Each rule fires at most ``max_attempts``
    times per step, and all rules together at most 3 times per step.
    """

    name: str
    anchor: AnchorSpec
    tap_action: InputAction | None = None
    max_attempts: int = MAX_POPUP_DISMISS_ATTEMPTS

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ScenarioConfigError("DismissPopupSpec.name must be a non-empty string")
        if not isinstance(self.anchor, AnchorSpec):
            raise ScenarioConfigError(f"DismissPopupSpec '{self.name}' anchor must be an AnchorSpec")
        if self.anchor.role is AnchorRole.FORBIDDEN:
            raise ScenarioConfigError(
                f"DismissPopupSpec '{self.name}' anchor must not use the forbidden role"
            )
        if self.tap_action is not None:
            if not isinstance(self.tap_action, InputAction):
                raise ScenarioConfigError(
                    f"DismissPopupSpec '{self.name}' tap_action must be an InputAction"
                )
            if self.tap_action.kind is not ActionKind.TAP:
                raise ScenarioConfigError(
                    f"DismissPopupSpec '{self.name}' tap_action must be a tap action, "
                    f"got {self.tap_action.kind.value}"
                )
        if (
            type(self.max_attempts) is not int
            or not 1 <= self.max_attempts <= MAX_POPUP_DISMISS_ATTEMPTS
        ):
            raise ScenarioConfigError(
                f"DismissPopupSpec '{self.name}' max_attempts must be an integer in "
                f"[1, {MAX_POPUP_DISMISS_ATTEMPTS}]"
            )


MAX_SCENARIO_VARIANTS = 8


@dataclass(frozen=True)
class ScenarioSpec:
    """Complete visual automation scenario definition.

    ``reference_resolution`` is the resolution the pixel coordinates in this scenario were
    authored against; when set, pixel regions/actions are scaled to the live frame size.
    ``ignore_regions`` are masked out of visual comparisons (pixel or normalized).
    ``dismiss_popups`` are optional popup-closing rules applied while polling (PLAN-GAP-05).
    ``app_id`` is the package / bundle ID the scenario was recorded in, when known.
    ``variants`` are the same flow recorded on other devices, each with its own screens, points
    and app; ``platform`` ("android" / "ios") tells which device a version belongs to.
    """

    name: str
    states: tuple[StateSpec, ...]
    steps: tuple[ScenarioStep, ...]
    ambiguity_margin: float = 0.05
    reference_resolution: Resolution | None = None
    expected_orientation: ExpectedOrientation = ExpectedOrientation.ANY
    ignore_regions: tuple[Region | NormalizedRegion, ...] = ()
    dismiss_popups: tuple[DismissPopupSpec, ...] = ()
    ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH
    app_id: str | None = None
    platform: str | None = None
    variants: tuple[ScenarioSpec, ...] = ()

    def __post_init__(self) -> None:
        if self.platform not in (None, "android", "ios"):
            raise ScenarioConfigError("ScenarioSpec.platform must be 'android' or 'ios'")
        if not isinstance(self.variants, (tuple, list)) or len(self.variants) > MAX_SCENARIO_VARIANTS:
            raise ScenarioConfigError(f"ScenarioSpec.variants must hold at most {MAX_SCENARIO_VARIANTS} scenarios")
        object.__setattr__(self, "variants", tuple(self.variants))
        for index, variant in enumerate(self.variants):
            if not isinstance(variant, ScenarioSpec) or variant.variants:
                raise ScenarioConfigError(f"ScenarioSpec.variants[{index}] must be a scenario without variants")
        if self.app_id is not None and (not isinstance(self.app_id, str) or not 0 < len(self.app_id) <= 255):
            raise ScenarioConfigError("ScenarioSpec.app_id must be a non-empty string of at most 255 characters")
        if not isinstance(self.ui_scale_mode, UiScaleMode):
            raise ScenarioConfigError("ScenarioSpec.ui_scale_mode must be a UiScaleMode")
        if not isinstance(self.dismiss_popups, (tuple, list)):
            raise ScenarioConfigError("ScenarioSpec.dismiss_popups must be a tuple of DismissPopupSpec")
        object.__setattr__(self, "dismiss_popups", tuple(self.dismiss_popups))
        popup_names: set[str] = set()
        for index, popup in enumerate(self.dismiss_popups):
            if not isinstance(popup, DismissPopupSpec):
                raise ScenarioConfigError(
                    f"ScenarioSpec.dismiss_popups[{index}] must be a DismissPopupSpec"
                )
            if popup.name in popup_names:
                raise ScenarioConfigError(f"Duplicate dismiss_popups name '{popup.name}'")
            popup_names.add(popup.name)
        if self.reference_resolution is not None and not isinstance(
            self.reference_resolution, Resolution
        ):
            raise ScenarioConfigError("ScenarioSpec.reference_resolution must be a Resolution")
        if not isinstance(self.expected_orientation, ExpectedOrientation):
            raise ScenarioConfigError(
                "ScenarioSpec.expected_orientation must be an ExpectedOrientation"
            )
        if not isinstance(self.ignore_regions, (tuple, list)):
            raise ScenarioConfigError("ScenarioSpec.ignore_regions must be a tuple of regions")
        object.__setattr__(self, "ignore_regions", tuple(self.ignore_regions))
        for index, item in enumerate(self.ignore_regions):
            if not isinstance(item, (Region, NormalizedRegion)):
                raise ScenarioConfigError(
                    f"ScenarioSpec.ignore_regions[{index}] must be a Region or NormalizedRegion"
                )
            if (
                isinstance(item, Region)
                and self.reference_resolution is not None
                and item.clip_to(self.reference_resolution.width, self.reference_resolution.height)
                is None
            ):
                raise ScenarioConfigError(
                    f"ScenarioSpec.ignore_regions[{index}] lies outside reference_resolution"
                )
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
            for target in (*step.expected_before_states, *step.expected_after_states, *step.tie_states):
                if target not in state_names:
                    raise ScenarioConfigError(
                        f"Step '{step.name}' references undefined state '{target}'"
                    )

    def for_device(self, platform: str | None = None, resolution: Resolution | None = None) -> ScenarioSpec:
        """The version recorded on the device most like this one: same platform, then screen shape, then size."""
        choices = (self, *self.variants)
        choices = tuple(c for c in choices if platform is not None and c.platform == platform) or choices
        if resolution is None or len(choices) == 1:
            return choices[0]

        def distance(spec: ScenarioSpec) -> tuple[float, float]:
            ref = spec.reference_resolution
            if ref is None:
                return (math.inf, math.inf)
            shape = math.log((resolution.width / resolution.height) / (ref.width / ref.height))
            size = math.log((resolution.width * resolution.height) / (ref.width * ref.height))
            return (round(abs(shape), 2), abs(size))

        return min(choices, key=distance)

    def resolve_ignore_regions(self, resolution: Resolution) -> tuple[Region, ...]:
        """Resolve ``ignore_regions`` to pixel regions inside ``resolution``.

        Normalized regions map directly; pixel regions are scaled from
        ``reference_resolution`` when it is set and differs, otherwise clipped to the
        frame. Pixel regions completely outside the frame are skipped (nothing to mask).
        """
        if not isinstance(resolution, Resolution):
            raise ScenarioConfigError("resolution must be a Resolution")
        resolved: list[Region] = []
        for item in self.ignore_regions:
            if isinstance(item, NormalizedRegion):
                resolved.append(
                    map_normalized_region(
                        item,
                        resolution,
                        reference_resolution=self.reference_resolution,
                        scale_mode=self.ui_scale_mode,
                    )
                )
                continue
            scaled = _resolve_region(
                item,
                None,
                resolution,
                self.reference_resolution,
                ui_scale_mode=self.ui_scale_mode,
            )
            clipped = scaled.clip_to(resolution.width, resolution.height) if scaled else None
            if clipped is not None:
                resolved.append(clipped)
        return tuple(resolved)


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
    popup_dismissals: tuple[str, ...] = ()


@dataclass(frozen=True)
class StepResult:
    """Execution result for a single ScenarioStep.

    ``skipped`` is True when the step never started (e.g. the run was cancelled first).
    ``popup_dismissals`` lists the popup rule names tapped during this step, in order.
    """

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
    skipped: bool = False
    popup_dismissals: tuple[str, ...] = ()
    tap_mode: str | None = None
    tap_target_score: float | None = None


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
    cancelled: bool = False
