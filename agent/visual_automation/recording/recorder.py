"""Phase 5 Action Recorder persisting before/after screenshots, inputs, and detected states (AC-P5-01)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re
import time
from typing import Any, Callable, Mapping, Sequence
from uuid import uuid4

from ..adapters import DeviceAdapter, enforce_black_box_adapter
from ..core.errors import ScenarioConfigError
from ..core.models import (
    ActionKind,
    Frame,
    InputAction,
    PollingPolicy,
    StateDetectionResult,
    StateStatus,
)
from ..execution.checkpoint import assert_path_outside_spool, ensure_safe_directory_no_symlink
from ..execution.runner import ClockFn, WaitFn
from ..vision.detector import StateDetector


UtcNowFn = Callable[[], datetime]

RECORDING_SCHEMA_VERSION = 1
MAX_RECORDING_JSON_BYTES = 10 * 1024 * 1024
_SAFE_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,95}$")
_SAFE_IMAGE_NAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}\.(png|jpg)$")
_SHA256_PATTERN = re.compile(r"^[0-9a-f]{64}$")


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def atomic_write_bytes(target: Path, data: bytes) -> None:
    """Write bytes via same-directory temp file + replace, refusing symbolic links."""
    tmp = target.with_name(f"{target.name}.tmp")
    if target.is_symlink() or tmp.is_symlink():
        raise ScenarioConfigError(f"Refusing to write through symbolic link: {target}")
    with open(tmp, "wb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp, target)


def atomic_write_json(target: Path, payload: Mapping[str, Any]) -> None:
    encoded = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8")
    atomic_write_bytes(target, encoded)


def _validate_recording_id(value: str) -> str:
    if not isinstance(value, str) or not _SAFE_ID_PATTERN.fullmatch(value):
        raise ScenarioConfigError(
            "recording_id must match ^[A-Za-z0-9][A-Za-z0-9._-]{0,95}$"
        )
    return value


def _validate_image_filename(value: Any, *, field: str) -> str:
    if not isinstance(value, str) or not _SAFE_IMAGE_NAME_PATTERN.fullmatch(value):
        raise ScenarioConfigError(f"RecordedStep.{field} must be a safe basename ending in .png or .jpg")
    return value


def _parse_action_dict(raw: Any, *, label: str) -> InputAction:
    if not isinstance(raw, Mapping):
        raise ScenarioConfigError(f"{label} must be an object")
    try:
        kind = ActionKind(str(raw.get("kind", "")))
    except ValueError as exc:
        raise ScenarioConfigError(f"{label}.kind is invalid") from exc
    keycode = raw.get("keycode")
    if keycode is not None:
        keycode = str(keycode).upper()
    return InputAction(
        kind=kind,
        x=raw.get("x"),
        y=raw.get("y"),
        x2=raw.get("x2"),
        y2=raw.get("y2"),
        duration_ms=raw.get("duration_ms"),
        keycode=keycode,
        text=raw.get("text"),
    )


def _validate_resolution(raw: Any, *, label: str) -> dict[str, int]:
    if not isinstance(raw, Mapping) or set(raw) != {"width", "height"}:
        raise ScenarioConfigError(f"{label} must contain integer width and height")
    w = raw["width"]
    h = raw["height"]
    if type(w) is not int or type(h) is not int or w <= 0 or h <= 0:
        raise ScenarioConfigError(f"{label} width and height must be positive integers")
    return {"width": w, "height": h}


@dataclass(frozen=True)
class RecordedStep:
    """Single persisted Record & Replay step capturing before -> action -> after."""

    index: int
    name: str
    timestamp_utc: str
    monotonic_s: float
    action: InputAction
    before_image: str
    after_image: str
    before_sha256: str
    after_sha256: str
    before_resolution: Mapping[str, int]
    after_resolution: Mapping[str, int]
    before_state: str | None = None
    before_status: str | None = None
    after_state: str | None = None
    after_status: str | None = None
    after_confidence: float | None = None
    notes: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "index": self.index,
            "name": self.name,
            "timestamp_utc": self.timestamp_utc,
            "monotonic_s": round(self.monotonic_s, 6),
            "action": self.action.to_dict(),
            "before_image": self.before_image,
            "after_image": self.after_image,
            "before_sha256": self.before_sha256,
            "after_sha256": self.after_sha256,
            "before_resolution": dict(self.before_resolution),
            "after_resolution": dict(self.after_resolution),
            "before_state": self.before_state,
            "before_status": self.before_status,
            "after_state": self.after_state,
            "after_status": self.after_status,
            "after_confidence": round(self.after_confidence, 6) if self.after_confidence is not None else None,
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, raw: Mapping[str, Any], *, label: str = "step") -> RecordedStep:
        if not isinstance(raw, Mapping):
            raise ScenarioConfigError(f"{label} must be an object")
        index = raw.get("index")
        if type(index) is not int or index < 1:
            raise ScenarioConfigError(f"{label}.index must be a positive integer")
        name = raw.get("name")
        if not isinstance(name, str) or not name.strip():
            raise ScenarioConfigError(f"{label}.name must be a non-empty string")
        ts = raw.get("timestamp_utc")
        if not isinstance(ts, str) or not ts.strip():
            raise ScenarioConfigError(f"{label}.timestamp_utc must be a non-empty string")
        mono = raw.get("monotonic_s", 0.0)
        if not isinstance(mono, (int, float)) or isinstance(mono, bool) or not math.isfinite(mono):
            raise ScenarioConfigError(f"{label}.monotonic_s must be a finite number")
        before_img = _validate_image_filename(raw.get("before_image"), field="before_image")
        after_img = _validate_image_filename(raw.get("after_image"), field="after_image")
        before_sha = raw.get("before_sha256")
        after_sha = raw.get("after_sha256")
        if (
            not isinstance(before_sha, str)
            or not _SHA256_PATTERN.fullmatch(before_sha)
            or not isinstance(after_sha, str)
            or not _SHA256_PATTERN.fullmatch(after_sha)
        ):
            raise ScenarioConfigError(f"{label} sha256 fields must be 64-char lowercase hex strings")
        for opt_field in ("before_state", "before_status", "after_state", "after_status", "notes"):
            opt_val = raw.get(opt_field)
            if opt_val is not None and not isinstance(opt_val, str):
                raise ScenarioConfigError(f"{label}.{opt_field} must be a string or null")
        raw_conf = raw.get("after_confidence")
        after_conf: float | None = None
        if raw_conf is not None:
            if not isinstance(raw_conf, (int, float)) or isinstance(raw_conf, bool) or not math.isfinite(raw_conf):
                raise ScenarioConfigError(f"{label}.after_confidence must be a finite number or null")
            after_conf = float(raw_conf)
        return cls(
            index=index,
            name=name,
            timestamp_utc=ts,
            monotonic_s=float(mono),
            action=_parse_action_dict(raw.get("action"), label=f"{label}.action"),
            before_image=before_img,
            after_image=after_img,
            before_sha256=before_sha,
            after_sha256=after_sha,
            before_resolution=_validate_resolution(raw.get("before_resolution"), label=f"{label}.before_resolution"),
            after_resolution=_validate_resolution(raw.get("after_resolution"), label=f"{label}.after_resolution"),
            before_state=raw.get("before_state"),
            before_status=raw.get("before_status"),
            after_state=raw.get("after_state"),
            after_status=raw.get("after_status"),
            after_confidence=after_conf,
            notes=raw.get("notes"),
        )


@dataclass(frozen=True)
class RecordingSessionRecord:
    """Loaded or persisted recording metadata and ordered steps."""

    recording_id: str
    name: str
    created_at_utc: str
    device_id: str
    adapter_kind: str
    recording_dir: Path
    steps: tuple[RecordedStep, ...]
    schema_version: int = RECORDING_SCHEMA_VERSION

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "recording_id": self.recording_id,
            "name": self.name,
            "created_at_utc": self.created_at_utc,
            "device_id": self.device_id,
            "adapter_kind": self.adapter_kind,
            "steps": [step.to_dict() for step in self.steps],
        }

    def resolve_step_image(self, filename: str) -> Path:
        """Safely resolve a recorded step image inside ``recording_dir``."""
        validated = _validate_image_filename(filename, field="image")
        base = self.recording_dir.resolve()
        candidate = base / validated
        if candidate.is_symlink():
            raise ScenarioConfigError(f"Recorded image must not be a symlink: {candidate}")
        resolved = candidate.resolve()
        if not resolved.is_relative_to(base):
            raise ScenarioConfigError(f"Recorded image escapes recording_dir: {filename!r}")
        return resolved


# Public alias used by the Phase 5 package surface.
RecordingSession = RecordingSessionRecord


def _verify_image_sha256(path: Path, expected: str, *, label: str) -> None:
    try:
        actual = sha256(path.read_bytes()).hexdigest()
    except OSError as exc:
        raise ScenarioConfigError(f"Failed to read recorded image {path}: {exc}") from exc
    if actual != expected:
        raise ScenarioConfigError(
            f"Recorded image SHA-256 mismatch for {label} ({path.name}): "
            f"expected {expected}, got {actual}"
        )


def load_recording(recording_dir: str | Path, *, verify_hashes: bool = True) -> RecordingSessionRecord:
    """Load and validate a persisted recording directory safely.

    With ``verify_hashes=True`` (default) every step's before/after image is hashed and compared with
    the recorded ``before_sha256`` / ``after_sha256``; any mismatch raises ``ScenarioConfigError``.
    """
    raw_dir = Path(recording_dir)
    resolved_dir = ensure_safe_directory_no_symlink(raw_dir, label="recording_dir")
    if not resolved_dir.is_dir():
        raise ScenarioConfigError(f"Recording directory does not exist: {resolved_dir}")

    manifest_path = resolved_dir / "recording.json"
    if manifest_path.is_symlink() or not manifest_path.is_file():
        raise ScenarioConfigError(f"Recording manifest missing or unsafe: {manifest_path}")
    size = manifest_path.stat().st_size
    if size > MAX_RECORDING_JSON_BYTES:
        raise ScenarioConfigError("recording.json exceeds maximum allowed size")

    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ScenarioConfigError(f"Failed to read recording.json: {exc}") from exc

    if not isinstance(data, Mapping):
        raise ScenarioConfigError("recording.json root must be an object")
    if data.get("schema_version") != RECORDING_SCHEMA_VERSION:
        raise ScenarioConfigError(
            f"Unsupported recording schema_version: {data.get('schema_version')!r}"
        )
    recording_id = _validate_recording_id(str(data.get("recording_id", "")))
    name = data.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ScenarioConfigError("recording.json name must be a non-empty string")
    created_at_utc = data.get("created_at_utc")
    if not isinstance(created_at_utc, str) or not created_at_utc.strip():
        raise ScenarioConfigError("recording.json created_at_utc must be a non-empty string")

    raw_steps = data.get("steps")
    if not isinstance(raw_steps, list):
        raise ScenarioConfigError("recording.json steps must be a list")
    steps = tuple(
        RecordedStep.from_dict(item, label=f"steps[{idx}]")
        for idx, item in enumerate(raw_steps)
    )

    record = RecordingSessionRecord(
        recording_id=recording_id,
        name=name,
        created_at_utc=created_at_utc,
        device_id=str(data.get("device_id", "")),
        adapter_kind=str(data.get("adapter_kind", "")),
        recording_dir=resolved_dir,
        steps=steps,
        schema_version=RECORDING_SCHEMA_VERSION,
    )
    # Verify referenced image files exist, stay strictly inside recording_dir, and match recorded digests
    for step in steps:
        for img_name, expected_sha, which in (
            (step.before_image, step.before_sha256, "before_image"),
            (step.after_image, step.after_sha256, "after_image"),
        ):
            img_path = record.resolve_step_image(img_name)
            if not img_path.is_file():
                raise ScenarioConfigError(f"Recorded image file missing: {img_path}")
            if verify_hashes:
                _verify_image_sha256(img_path, expected_sha, label=f"steps[{step.index}].{which}")
    return record


class ActionRecorder:
    """Records Before -> Allowed Input -> After transitions to an isolated recordings dir."""

    def __init__(
        self,
        adapter: DeviceAdapter,
        recordings_dir: str | Path,
        *,
        session_name: str,
        recording_id: str | None = None,
        detector: StateDetector | None = None,
        spool_root: str | Path | None = None,
        settle_polling: PollingPolicy | None = None,
        clock: ClockFn = time.monotonic,
        waiter: WaitFn = time.sleep,
        utc_now: UtcNowFn = _utc_now,
        enforce_black_box: bool = True,
    ) -> None:
        enforce_black_box_adapter(adapter, allow_non_black_box=not enforce_black_box)
        if not isinstance(session_name, str) or not 1 <= len(session_name.strip()) <= 128:
            raise ScenarioConfigError("session_name must be 1..128 characters")
        if spool_root is not None:
            assert_path_outside_spool(recordings_dir, spool_root, label="recordings_dir")

        resolved_root = ensure_safe_directory_no_symlink(Path(recordings_dir), label="recordings_dir")
        resolved_id = _validate_recording_id(recording_id or str(uuid4()))

        self._adapter = adapter
        self._detector = detector
        self._settle_polling = settle_polling
        self._clock = clock
        self._waiter = waiter
        self._utc_now = utc_now

        self._recording_id = resolved_id
        self._session_name = session_name.strip()
        self._created_at_utc = self._utc_now().isoformat()
        self._recording_dir = resolved_root / self._recording_id
        if self._recording_dir.exists() or self._recording_dir.is_symlink():
            raise ScenarioConfigError(f"Recording directory already exists: {self._recording_dir}")
        self._recording_dir.mkdir(parents=True, exist_ok=False)
        self._steps: list[RecordedStep] = []
        self._persist_manifest()

    @property
    def recording_id(self) -> str:
        return self._recording_id

    @property
    def recording_dir(self) -> Path:
        return self._recording_dir

    def _capture_after_frame(
        self,
        before_sha: str,
        *,
        expected_after_states: Sequence[str] | None,
        polling: PollingPolicy | None,
    ) -> tuple[Frame, StateDetectionResult | None]:
        policy = polling or self._settle_polling
        if policy is None:
            frame = self._adapter.capture_screenshot()
            det = self._detector.detect(frame) if self._detector is not None else None
            return frame, det

        expected_set = frozenset(expected_after_states or ())
        start = self._clock()
        deadline = start + policy.timeout_s
        last_frame: Frame | None = None
        last_det: StateDetectionResult | None = None

        for attempt in range(1, policy.max_attempts + 1):
            frame = self._adapter.capture_screenshot()
            det = self._detector.detect(frame) if self._detector is not None else None
            last_frame = frame
            last_det = det

            if expected_set:
                if det is not None and det.status is StateStatus.MATCHED and det.state_name in expected_set:
                    return frame, det
            elif self._detector is not None:
                if det is not None and det.status is StateStatus.MATCHED:
                    return frame, det
            elif sha256(frame.image_bytes).hexdigest() != before_sha:
                return frame, det

            if attempt >= policy.max_attempts:
                break
            remaining = deadline - self._clock()
            if remaining <= 0.0:
                break
            sleep_for = min(policy.interval_s, remaining)
            if sleep_for > 0.0:
                self._waiter(sleep_for)

        assert last_frame is not None
        return last_frame, last_det

    def _persist_manifest(self) -> RecordingSessionRecord:
        record = RecordingSessionRecord(
            recording_id=self._recording_id,
            name=self._session_name,
            created_at_utc=self._created_at_utc,
            device_id=self._adapter.adapter_id,
            adapter_kind=self._adapter.capabilities.adapter_kind,
            recording_dir=self._recording_dir,
            steps=tuple(self._steps),
        )
        atomic_write_json(self._recording_dir / "recording.json", record.to_dict())
        return record

    def record_step(
        self,
        action: InputAction,
        *,
        step_name: str | None = None,
        expected_after_states: Sequence[str] | None = None,
        polling: PollingPolicy | None = None,
        notes: str | None = None,
    ) -> RecordedStep:
        """Capture before screenshot, execute allowed action, capture after screenshot, and persist."""
        index = len(self._steps) + 1
        resolved_name = (step_name or f"step_{index:02d}_{action.kind.value}").strip()
        if not resolved_name:
            raise ScenarioConfigError("step_name must be a non-empty string")

        before_frame = self._adapter.capture_screenshot()
        before_det = self._detector.detect(before_frame) if self._detector is not None else None
        before_sha = sha256(before_frame.image_bytes).hexdigest()

        timestamp_utc = self._utc_now().isoformat()
        monotonic_s = self._clock()

        if action.kind is not ActionKind.NOOP:
            self._adapter.perform_action(action)

        after_frame, after_det = self._capture_after_frame(
            before_sha,
            expected_after_states=expected_after_states,
            polling=polling,
        )
        after_sha = sha256(after_frame.image_bytes).hexdigest()

        before_ext = "jpg" if before_frame.media_type == "image/jpeg" else "png"
        after_ext = "jpg" if after_frame.media_type == "image/jpeg" else "png"
        before_filename = f"step_{index:02d}_before.{before_ext}"
        after_filename = f"step_{index:02d}_after.{after_ext}"

        atomic_write_bytes(self._recording_dir / before_filename, before_frame.image_bytes)
        atomic_write_bytes(self._recording_dir / after_filename, after_frame.image_bytes)

        step = RecordedStep(
            index=index,
            name=resolved_name,
            timestamp_utc=timestamp_utc,
            monotonic_s=monotonic_s,
            action=action,
            before_image=before_filename,
            after_image=after_filename,
            before_sha256=before_sha,
            after_sha256=after_sha,
            before_resolution={"width": before_frame.width, "height": before_frame.height},
            after_resolution={"width": after_frame.width, "height": after_frame.height},
            before_state=before_det.state_name if before_det is not None else None,
            before_status=before_det.status.value if before_det is not None else None,
            after_state=after_det.state_name if after_det is not None else None,
            after_status=after_det.status.value if after_det is not None else None,
            after_confidence=after_det.confidence if after_det is not None else None,
            notes=notes,
        )
        self._steps.append(step)
        self._persist_manifest()
        return step

    def finalize(self) -> RecordingSessionRecord:
        """Persist final recording manifest and return immutable session record."""
        return self._persist_manifest()
