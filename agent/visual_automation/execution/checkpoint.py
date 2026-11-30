"""Checkpoint publishing to Phase 2 upload spool and isolated debug-artifact writer."""

from __future__ import annotations

import json
from pathlib import Path
import re
from typing import Any, Protocol, runtime_checkable

from agent.screenshot_upload.durable_fs import FilesystemProtocolError
from agent.screenshot_upload.image import ImageValidationError, inspect_image_bytes
from agent.screenshot_upload.lock import LockUnavailable
from agent.screenshot_upload.origin import BindingError, BindingGuard, initialize_binding
from agent.screenshot_upload.producer import Producer

from ..core.errors import CheckpointPublishError, ScenarioConfigError
from ..core.models import CheckpointRecord, CheckpointSpec, Frame, InputAction, StateDetectionResult


_SAFE_STEM_CHARS = re.compile(r"[^A-Za-z0-9._-]+")


def ensure_safe_directory_no_symlink(path: Path, *, label: str) -> Path:
    """Return the resolved directory path, rejecting NUL bytes and symlinked path components."""
    raw = str(path)
    if "\x00" in raw:
        raise ScenarioConfigError(f"{label} must not contain NUL bytes")
    if path.is_symlink():
        raise ScenarioConfigError(f"{label} must not be a symbolic link: {path}")
    for ancestor in path.parents:
        if ancestor.exists() and ancestor.is_symlink():
            raise ScenarioConfigError(f"{label} ancestor must not be a symbolic link: {ancestor}")
    try:
        return path.expanduser().resolve()
    except (ValueError, OSError) as exc:
        raise ScenarioConfigError(f"Invalid {label} path: {exc}") from exc


def _safe_filename_segment(value: str, *, max_len: int = 48) -> str:
    cleaned = _SAFE_STEM_CHARS.sub("_", value.strip()).strip("._-")
    if not cleaned:
        cleaned = "item"
    return cleaned[:max_len]


def assert_path_outside_spool(
    target_dir: str | Path,
    spool_root: str | Path,
    *,
    label: str = "debug_dir",
) -> None:
    """Prevent placing automation artifacts inside the uploader spool root.

    ``agent.screenshot_upload.origin._inspect_bound_inventory`` strictly rejects
    unexpected entries under ``spool_root`` (e.g. ``captures/debug`` or
    ``captures/recordings`` inside ``captures/``), which would trigger
    ``BINDING_INVALID`` on subsequent uploads.
    """
    raw_target = str(target_dir)
    raw_spool = str(spool_root)
    if "\x00" in raw_target or "\x00" in raw_spool:
        raise CheckpointPublishError(f"{label} and spool_root must not contain NUL bytes")
    try:
        resolved_target = Path(target_dir).expanduser().resolve()
        resolved_spool = Path(spool_root).expanduser().resolve()
    except (ValueError, OSError) as exc:
        raise CheckpointPublishError(f"Failed to resolve {label} or spool_root: {exc}") from exc
    if resolved_target == resolved_spool or resolved_target.is_relative_to(resolved_spool):
        raise CheckpointPublishError(
            f"{label} ({resolved_target}) must be outside uploader spool_root ({resolved_spool}) "
            "to preserve spool inventory binding integrity"
        )


def assert_debug_dir_outside_spool(debug_dir: str | Path, spool_root: str | Path) -> None:
    """Prevent placing debug outputs inside the uploader spool root."""
    assert_path_outside_spool(debug_dir, spool_root, label="debug_dir")


@runtime_checkable
class CheckpointSink(Protocol):
    """Protocol for persisting validated checkpoint frames for upload."""

    def save_checkpoint(
        self,
        frame: Frame,
        checkpoint: CheckpointSpec,
        *,
        scenario_name: str,
        screen_state: str,
        run_id: str,
        device_id: str,
    ) -> CheckpointRecord:
        """Persist one unmodified checkpoint frame and return its receipt."""


class UploadSpoolCheckpointSink:
    """Publishes automation checkpoint frames into captures/pending via Phase 2 Producer."""

    def __init__(self, producer: Producer) -> None:
        self._producer = producer

    @classmethod
    def for_spool(
        cls,
        spool_root: str | Path,
        backend_origin: str,
        *,
        initialize: bool = False,
    ) -> UploadSpoolCheckpointSink:
        root = Path(spool_root)
        try:
            if initialize:
                initialize_binding(root, backend_origin)
            guard = BindingGuard(root, backend_origin)
        except (BindingError, FilesystemProtocolError, LockUnavailable, ValueError, OSError) as exc:
            raise CheckpointPublishError(f"Failed to bind uploader spool at {root}: {exc}") from exc
        return cls(Producer(root, guard))

    @property
    def spool_root(self) -> Path:
        return self._producer.spool_root

    def save_checkpoint(
        self,
        frame: Frame,
        checkpoint: CheckpointSpec,
        *,
        scenario_name: str,
        screen_state: str,
        run_id: str,
        device_id: str,
    ) -> CheckpointRecord:
        try:
            facts = inspect_image_bytes(frame.image_bytes)
        except ImageValidationError as exc:
            raise CheckpointPublishError(
                f"Checkpoint '{checkpoint.name}' image bytes failed validation: {exc}"
            ) from exc

        filename = checkpoint.original_filename
        if not filename:
            stem = f"{_safe_filename_segment(scenario_name)}_{_safe_filename_segment(checkpoint.name)}"
            filename = f"{stem}.{facts.extension}"

        metadata: dict[str, Any] = dict(checkpoint.extra_metadata)
        metadata["device"] = (device_id or "unknown")[:200]
        metadata["scenario"] = scenario_name[:128]
        metadata["checkpoint"] = checkpoint.name[:128]
        metadata["screen_state"] = screen_state[:128]
        metadata["run_id"] = run_id
        metadata["resolution"] = {"width": facts.width, "height": facts.height}
        metadata["adapter_kind"] = frame.adapter_kind

        request = {
            "build_id": checkpoint.build_id,
            "locale_id": checkpoint.locale_id,
            "category_id": checkpoint.category_id,
            "situation_id": checkpoint.situation_id,
            "source": "automation",
            "metadata_version": 1,
            "metadata": metadata,
        }

        try:
            ready_item = self._producer.publish(
                frame.image_bytes,
                project_id=checkpoint.project_id,
                original_filename=filename,
                request=request,
            )
        except Exception as exc:
            raise CheckpointPublishError(
                f"Failed to publish checkpoint '{checkpoint.name}' to spool '{self.spool_root}': {exc}"
            ) from exc

        return CheckpointRecord(
            checkpoint_name=checkpoint.name,
            client_upload_id=ready_item.client_upload_id,
            item_dir=ready_item.item_dir,
            image_path=ready_item.image_path,
            file_hash=ready_item.file_hash,
            screen_state=screen_state,
            run_id=run_id,
        )


class DebugContextWriter:
    """Saves failure screenshots and structured JSON diagnostics to an isolated debug dir."""

    def __init__(self, debug_dir: str | Path, *, spool_root: str | Path | None = None) -> None:
        self._debug_dir = Path(debug_dir)
        if spool_root is not None:
            assert_debug_dir_outside_spool(self._debug_dir, spool_root)

    @property
    def debug_dir(self) -> Path:
        return self._debug_dir

    def write_failure_context(
        self,
        *,
        run_id: str,
        step_index: int,
        step_name: str,
        scenario_name: str,
        device_id: str,
        action: InputAction,
        reason: str,
        attempts: int,
        elapsed_s: float,
        frame: Frame | None,
        detection: StateDetectionResult | None,
        error: str | None = None,
    ) -> tuple[Path, ...]:
        self._debug_dir.mkdir(parents=True, exist_ok=True)
        safe_run = _safe_filename_segment(run_id, max_len=36)
        safe_step = _safe_filename_segment(step_name, max_len=48)
        prefix = f"{safe_run}_step{step_index:02d}_{safe_step}"

        written: list[Path] = []
        image_filename: str | None = None
        if frame is not None:
            ext = "jpg" if frame.media_type == "image/jpeg" else "png"
            image_path = self._debug_dir / f"{prefix}.{ext}"
            image_path.write_bytes(frame.image_bytes)
            image_filename = image_path.name
            written.append(image_path)

        payload = {
            "run_id": run_id,
            "scenario_name": scenario_name,
            "step_index": step_index,
            "step_name": step_name,
            "device_id": device_id,
            "action": action.to_dict(),
            "reason": reason,
            "attempts": attempts,
            "elapsed_s": round(elapsed_s, 6),
            "error": error,
            "image_file": image_filename,
            "detection": detection.to_dict() if detection is not None else None,
        }
        context_path = self._debug_dir / f"{prefix}.json"
        context_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True),
            encoding="utf-8",
        )
        written.append(context_path)
        return tuple(written)
