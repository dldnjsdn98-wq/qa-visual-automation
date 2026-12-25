"""Visual macro recorder service: continuous frame capture, action timeline, animated WebP replay, and YAML scenario export.

Storage is file-based only (``<QA_RECORDINGS_ROOT>/<recording_id>/``) and built on the
shared ``qa_run_store`` primitives. Image helpers live in ``recording_media`` and the
scenario YAML conversion in ``recording_export``; both are re-exported here.
Device interaction stays strictly Black Box via ``device_manager``.
"""
from __future__ import annotations

import json
import math
import os
import re
import stat
import threading
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

from agent.visual_automation.core.models import ActionKind, InputAction, Region, UiScaleMode
from backend.app.errors import DomainError
from backend.app.services import device_manager, qa_run_store, recording_export
from backend.app.services.qa_run_store import (
    atomic_write as _atomic_write,
    checked_dir as _checked_dir,
    default_recordings_root,  # noqa: F401 - re-export
    default_scenarios_root,  # noqa: F401 - re-export
    invalid_slug_error as _invalid_slug,  # noqa: F401 - re-export
    is_link as _is_link,
    normalize_project_slug,
    now_iso as _now,
    regular_file as _regular_file,
)
from backend.app.services.recording_export import _export_action, _recorded_resolution  # noqa: F401 - re-export
from backend.app.services.recording_media import (
    MAX_WEBP_WIDTH,  # noqa: F401 - re-export
    _build_animated_webp,
    _choose_anchor_region,
    _crop_png,
    distinct_anchor_regions,
)

REPO_ROOT = Path(__file__).resolve().parents[3]

RECORDING_ID_RE = re.compile(r"^[0-9a-f]{32}$")
MEDIA_FILENAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}\.(png|webp)$")
# Export targets are YAML only (unlike qa_run_store.SCENARIO_FILENAME_RE, which also reads .json).
SCENARIO_FILENAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}\.(yaml|yml)$")
MAX_RECORDING_FRAMES = 180
MAX_RECORDING_DURATION_S = 300.0

CaptureFn = Callable[[str], tuple[bytes, int, int]]
SendInputFn = Callable[[str, InputAction], dict[str, Any]]

# Test injection hooks
CAPTURE_FN: CaptureFn | None = None
SEND_INPUT_FN: SendInputFn | None = None


def _root_for(explicit: str | Path | None, project_slug: str | None, *, kind: str, create: bool) -> Path:
    """``qa_run_store.root_for``, but the slug is validated even when an explicit root wins."""
    slug = normalize_project_slug(project_slug)
    return qa_run_store.root_for(explicit, slug, kind=kind, create=create)


def _check_recording_id(recording_id: str) -> str:
    if not isinstance(recording_id, str) or not RECORDING_ID_RE.fullmatch(recording_id):
        raise DomainError(400, "INVALID_RECORDING_ID", "Invalid recording id", field="recording_id", reason="must be 32 lowercase hex chars")
    return recording_id


def _capture(serial: str, capture_fn: CaptureFn | None = None) -> tuple[bytes, int, int]:
    fn = capture_fn or CAPTURE_FN or device_manager.capture_screen
    return fn(serial)


def _send(serial: str, action: InputAction, send_fn: SendInputFn | None = None) -> dict[str, Any]:
    fn = send_fn or SEND_INPUT_FN or device_manager.send_input
    return fn(serial, action)


def capture(serial: str, capture_fn: CaptureFn | None = None) -> tuple[bytes, int, int]:
    """Screen of a device as ``(png, width, height)``."""
    return _capture(serial, capture_fn)


def send(serial: str, action: InputAction, send_fn: SendInputFn | None = None) -> dict[str, Any]:
    """Real Black Box input on a device."""
    return _send(serial, action, send_fn)


def step_name(action: InputAction, step_index: int) -> str:
    """Name of a recorded step the user did not name."""
    if action.kind is ActionKind.TAP:
        return f"tap_{action.x}_{action.y}"
    if action.kind is ActionKind.KEYEVENT:
        return f"key_{action.keycode}"
    return f"{'swipe' if action.kind is ActionKind.SWIPE else 'step'}_{step_index}"


def delay_since_last_step(session: _ActiveSession) -> float:
    return round(min(60.0, max(0.0, time.monotonic() - session.last_step_monotonic)), 2)


@dataclass
class _ActiveSession:
    recording_id: str
    serial: str
    rec_dir: Path
    started_monotonic: float
    last_step_monotonic: float
    frame_interval_ms: int
    capture_fn: CaptureFn | None
    send_fn: SendInputFn | None
    data: dict[str, Any]
    project_slug: str | None = None
    lock: threading.Lock = field(default_factory=threading.Lock)
    stop_event: threading.Event = field(default_factory=threading.Event)
    thread: threading.Thread | None = None
    next_frame_idx: int = 1


_SESSIONS_LOCK = threading.Lock()
_SESSIONS: dict[str, _ActiveSession] = {}


def _active_session(recording_id: str, project_slug: str | None) -> _ActiveSession | None:
    """Active session only when it belongs to the same project namespace."""
    with _SESSIONS_LOCK:
        session = _SESSIONS.get(recording_id)
    if session is None or session.project_slug != project_slug:
        return None
    return session


def active_session(recording_id: str) -> _ActiveSession:
    """The running recording, for callers that already checked its project."""
    with _SESSIONS_LOCK:
        session = _SESSIONS.get(recording_id)
    if session is None:
        raise DomainError(409, "RECORDING_NOT_ACTIVE", "Recording session is not active")
    return session


def set_links(recording_id: str, links: dict[str, Any]) -> None:
    """Remember which recordings were made together (``linked`` / ``linked_to``)."""
    session = active_session(recording_id)
    with session.lock:
        session.data.update(links)
        _save_meta(session.rec_dir, session.data)


def _recording_not_found() -> DomainError:
    return DomainError(404, "RECORDING_NOT_FOUND", "Recording not found")


def _save_meta(rec_dir: Path, data: dict[str, Any]) -> None:
    _atomic_write(rec_dir / "recording.json", json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8"))


def _read_meta(rec_dir: Path) -> dict[str, Any] | None:
    try:
        st = rec_dir.lstat()
    except FileNotFoundError:
        return None
    if _is_link(st) or not stat.S_ISDIR(st.st_mode):
        return None
    meta = rec_dir / "recording.json"
    if _regular_file(meta) is None:
        return None
    try:
        obj = json.loads(meta.read_bytes().decode("utf-8"))
    except (OSError, ValueError):
        return None
    return obj if isinstance(obj, dict) else None


def _capture_loop(session: _ActiveSession) -> None:
    interval_s = max(0.3, min(5.0, session.frame_interval_ms / 1000.0))
    while not session.stop_event.wait(interval_s):
        if time.monotonic() - session.started_monotonic >= MAX_RECORDING_DURATION_S:
            session.stop_event.set()
            break
        if not session.lock.acquire(blocking=False):
            continue
        try:
            if session.stop_event.is_set() or len(session.data["frames"]) >= MAX_RECORDING_FRAMES:
                if len(session.data["frames"]) >= MAX_RECORDING_FRAMES:
                    session.stop_event.set()
                break
            try:
                png, w, h = _capture(session.serial, session.capture_fn)
            except Exception:
                continue
            ts_ms = int(round((time.monotonic() - session.started_monotonic) * 1000))
            fname = f"frame_{session.next_frame_idx:04d}.png"
            session.next_frame_idx += 1
            _atomic_write(session.rec_dir / fname, png)
            session.data["screen_width"] = w
            session.data["screen_height"] = h
            session.data["frames"].append({
                "index": len(session.data["frames"]),
                "timestamp_ms": ts_ms,
                "filename": fname,
                "kind": "ambient",
                "step_index": None,
                "action_marker": None,
            })
        finally:
            session.lock.release()


def start_recording(
    *,
    serial: str,
    name: str | None = None,
    package_name: str | None = None,
    frame_interval_ms: int = 900,
    background_capture: bool = True,
    capture_fn: CaptureFn | None = None,
    send_fn: SendInputFn | None = None,
    recordings_root: str | Path | None = None,
    project_slug: str | None = None,
    platform: str | None = None,
) -> dict[str, Any]:
    device_manager.validate_serial(serial)
    device_manager.validate_platform(platform)
    if package_name:
        device_manager.validate_package(package_name)
    slug = normalize_project_slug(project_slug)
    root = _root_for(recordings_root, slug, kind="RECORDINGS", create=True)
    recording_id = uuid.uuid4().hex
    rec_dir = root / recording_id
    rec_dir.mkdir(exist_ok=False)

    png, width, height = _capture(serial, capture_fn)
    start_fname = "frame_0000.png"
    _atomic_write(rec_dir / start_fname, png)

    now_mono = time.monotonic()
    clean_name = (name or "").strip()[:80] or f"녹화_{datetime.now().strftime('%H%M%S')}"
    data: dict[str, Any] = {
        "recording_id": recording_id,
        "name": clean_name,
        "serial": serial,
        "package_name": package_name,
        "platform": platform,
        "project_slug": slug,
        "status": "recording",
        "screen_width": width,
        "screen_height": height,
        "frame_interval_ms": max(300, min(5000, int(frame_interval_ms))),
        "created_at": _now(),
        "finished_at": None,
        "duration_s": 0.0,
        "video_artifact": None,
        "initial_frame": start_fname,
        "frames": [
            {
                "index": 0,
                "timestamp_ms": 0,
                "filename": start_fname,
                "kind": "start",
                "step_index": None,
                "action_marker": None,
            }
        ],
        "steps": [],
    }
    _save_meta(rec_dir, data)

    session = _ActiveSession(
        recording_id=recording_id,
        serial=serial,
        rec_dir=rec_dir,
        started_monotonic=now_mono,
        last_step_monotonic=now_mono,
        frame_interval_ms=data["frame_interval_ms"],
        capture_fn=capture_fn,
        send_fn=send_fn,
        data=data,
        project_slug=slug,
    )
    with _SESSIONS_LOCK:
        _SESSIONS[recording_id] = session

    if background_capture:
        thread = threading.Thread(target=_capture_loop, args=(session,), name=f"qa-rec-{recording_id[:8]}", daemon=True)
        session.thread = thread
        thread.start()

    return dict(data)


def record_action(
    *,
    recording_id: str,
    action: InputAction,
    name: str | None = None,
    settle_ms: int = 500,
    capture_fn: CaptureFn | None = None,
    send_fn: SendInputFn | None = None,
    project_slug: str | None = None,
) -> dict[str, Any]:
    _check_recording_id(recording_id)
    slug = normalize_project_slug(project_slug)
    with _SESSIONS_LOCK:
        session = _SESSIONS.get(recording_id)
    if session is None:
        raise DomainError(409, "RECORDING_NOT_ACTIVE", "Recording session is not active")
    if session.project_slug != slug:
        # Never reveal or drive another project's active session.
        raise _recording_not_found()

    with session.lock:
        return record_locked(session, action, name=name, settle_ms=settle_ms, capture_fn=capture_fn, send_fn=send_fn)


def record_locked(
    session: _ActiveSession,
    action: InputAction,
    *,
    name: str | None = None,
    settle_ms: int = 500,
    capture_fn: CaptureFn | None = None,
    send_fn: SendInputFn | None = None,
    before: tuple[bytes, int, int] | None = None,
    delay_before_s: float | None = None,
    link_step: int | None = None,
) -> dict[str, Any]:
    """Record one action; the caller holds ``session.lock``.

    ``before`` is an already captured before-screen. ``link_step`` numbers an action across
    devices recorded together, so their steps can be matched later.
    """
    if session.data["status"] != "recording":
        raise DomainError(409, "RECORDING_NOT_ACTIVE", "Recording session already stopped")

    now_mono = time.monotonic()
    ts_ms = int(round((now_mono - session.started_monotonic) * 1000))
    if delay_before_s is None:
        delay_before_s = delay_since_last_step(session)
    step_index = len(session.data["steps"]) + 1
    nn = f"{step_index:02d}"

    cap = capture_fn or session.capture_fn
    snd = send_fn or session.send_fn

    before_png, w, h = before or _capture(session.serial, cap)
    before_fname = f"step_{nn}_before.png"
    _atomic_write(session.rec_dir / before_fname, before_png)

    action_dict = action.to_dict()

    # Auto-crop button/tap area on the before frame
    tap_crop_fname: str | None = None
    tap_crop_region: dict[str, int] | None = None
    if action.kind is ActionKind.TAP and action.x is not None and action.y is not None:
        crop_w, crop_h = min(220, max(60, w // 10)), min(120, max(50, h // 12))
        rx = max(0, min(w - crop_w, action.x - crop_w // 2))
        ry = max(0, min(h - crop_h, action.y - crop_h // 2))
        cropped = _crop_png(before_png, Region(x=rx, y=ry, width=crop_w, height=crop_h))
        if cropped is not None:
            tap_crop_fname = f"step_{nn}_tap_crop.png"
            _atomic_write(session.rec_dir / tap_crop_fname, cropped[0])
            tap_crop_region = cropped[1].to_dict()

    # Perform real Black Box input
    _send(session.serial, action, snd)
    # Only now: an input the device refused leaves no trace on the timeline.
    session.data["frames"].append({
        "index": len(session.data["frames"]),
        "timestamp_ms": ts_ms,
        "filename": before_fname,
        "kind": "action_before",
        "step_index": step_index,
        "action_marker": action_dict,
    })

    wait_s = max(0.0, min(5.0, settle_ms / 1000.0))
    if wait_s > 0:
        time.sleep(wait_s)

    after_mono = time.monotonic()
    after_ts_ms = int(round((after_mono - session.started_monotonic) * 1000))
    after_png, aw, ah = _capture(session.serial, cap)
    after_fname = f"step_{nn}_after.png"
    _atomic_write(session.rec_dir / after_fname, after_png)

    # Auto-crop resilient state anchor on the after screen
    anchor_region = _choose_anchor_region(after_png, aw, ah)
    anchor_cropped = _crop_png(after_png, anchor_region)
    after_anchor_fname: str | None = None
    after_anchor_region: dict[str, int] | None = None
    if anchor_cropped is not None:
        after_anchor_fname = f"step_{nn}_after_anchor.png"
        _atomic_write(session.rec_dir / after_anchor_fname, anchor_cropped[0])
        after_anchor_region = anchor_cropped[1].to_dict()

    session.data["screen_width"] = aw
    session.data["screen_height"] = ah
    session.data["frames"].append({
        "index": len(session.data["frames"]),
        "timestamp_ms": after_ts_ms,
        "filename": after_fname,
        "kind": "action_after",
        "step_index": step_index,
        "action_marker": None,
    })

    step_entry = {
        "step_index": step_index,
        "name": (name or "").strip()[:64] or step_name(action, step_index),
        "timestamp_ms": ts_ms,
        "after_timestamp_ms": after_ts_ms,
        "delay_before_s": delay_before_s,
        "action": action_dict,
        "before_frame": before_fname,
        "after_frame": after_fname,
        "tap_crop": tap_crop_fname,
        "tap_crop_region": tap_crop_region,
        "after_anchor": after_anchor_fname,
        "after_anchor_region": after_anchor_region,
        "watch_regions": [],
    }
    if link_step is not None:
        step_entry["link_step"] = link_step
    session.data["steps"].append(step_entry)
    session.data["duration_s"] = round(after_ts_ms / 1000.0, 2)
    session.last_step_monotonic = after_mono
    _save_meta(session.rec_dir, session.data)
    return dict(step_entry)


def stop_recording(
    recording_id: str, recordings_root: str | Path | None = None, project_slug: str | None = None
) -> dict[str, Any]:
    _check_recording_id(recording_id)
    slug = normalize_project_slug(project_slug)
    with _SESSIONS_LOCK:
        session = _SESSIONS.get(recording_id)
        if session is not None:
            if session.project_slug != slug:
                raise _recording_not_found()
            del _SESSIONS[recording_id]
    if session is None:
        # Already stopped? Return persisted data if present.
        existing = get_recording(recording_id, recordings_root=recordings_root, project_slug=slug)
        return existing

    session.stop_event.set()
    if session.thread is not None:
        session.thread.join(timeout=5.0)

    with session.lock:
        end_ms = int(round((time.monotonic() - session.started_monotonic) * 1000))
        session.data["duration_s"] = round(end_ms / 1000.0, 2)
        session.data["finished_at"] = _now()
        session.data["status"] = "completed"
        try:
            session.data["video_artifact"] = _build_animated_webp(session.rec_dir, session.data["frames"])
        except Exception:
            session.data["video_artifact"] = None
        _save_meta(session.rec_dir, session.data)
        return dict(session.data)


def list_recordings(recordings_root: str | Path | None = None, project_slug: str | None = None) -> dict[str, Any]:
    root = _checked_dir(
        _root_for(recordings_root, project_slug, kind="RECORDINGS", create=False),
        create=False,
        code="RECORDINGS_ROOT_INVALID",
    )
    items: list[dict[str, Any]] = []
    if root.is_dir() and not root.is_symlink():
        for entry in os.listdir(root):
            if not RECORDING_ID_RE.fullmatch(entry):
                continue
            meta = _read_meta(root / entry)
            if meta is None or meta.get("recording_id") != entry:
                continue
            items.append({
                "recording_id": entry,
                "name": meta.get("name"),
                "serial": meta.get("serial"),
                "package_name": meta.get("package_name"),
                "platform": meta.get("platform"),
                "linked": meta.get("linked") or [],
                "linked_to": meta.get("linked_to"),
                "project_slug": meta.get("project_slug"),
                "status": meta.get("status"),
                "duration_s": meta.get("duration_s", 0.0),
                "step_count": len(meta.get("steps") or []),
                "frame_count": len(meta.get("frames") or []),
                "video_artifact": meta.get("video_artifact"),
                "created_at": meta.get("created_at"),
                "finished_at": meta.get("finished_at"),
            })
    items.sort(key=lambda r: str(r.get("created_at") or ""), reverse=True)
    return {"items": items}


def get_recording(
    recording_id: str, recordings_root: str | Path | None = None, project_slug: str | None = None
) -> dict[str, Any]:
    _check_recording_id(recording_id)
    slug = normalize_project_slug(project_slug)
    active = _active_session(recording_id, slug)
    if active is not None:
        with active.lock:
            return json.loads(json.dumps(active.data))
    root = _root_for(recordings_root, slug, kind="RECORDINGS", create=False)
    meta = _read_meta(root / recording_id)
    if meta is None:
        raise DomainError(404, "RESOURCE_NOT_FOUND", "Recording not found")
    return meta


def get_recording_media(
    recording_id: str, filename: str, recordings_root: str | Path | None = None, project_slug: str | None = None
) -> tuple[Path, str]:
    _check_recording_id(recording_id)
    if not isinstance(filename, str) or "\x00" in filename or ".." in filename or not MEDIA_FILENAME_RE.fullmatch(filename):
        raise DomainError(400, "INVALID_FILENAME", "Invalid media filename", field="filename", reason="invalid filename")
    root = _root_for(recordings_root, project_slug, kind="RECORDINGS", create=False)
    rec_dir = root / recording_id
    try:
        dst = rec_dir.lstat()
    except FileNotFoundError:
        raise DomainError(404, "RESOURCE_NOT_FOUND", "Recording not found") from None
    if _is_link(dst) or not stat.S_ISDIR(dst.st_mode):
        raise DomainError(404, "RESOURCE_NOT_FOUND", "Recording not found")
    path = rec_dir / filename
    if _regular_file(path) is None:
        raise DomainError(404, "RESOURCE_NOT_FOUND", "Media file not found")
    media_type = "image/webp" if filename.lower().endswith(".webp") else "image/png"
    return path, media_type


def update_recording(
    recording_id: str,
    *,
    name: str | None = None,
    steps: list[dict[str, Any]] | None = None,
    recordings_root: str | Path | None = None,
    project_slug: str | None = None,
) -> dict[str, Any]:
    _check_recording_id(recording_id)
    slug = normalize_project_slug(project_slug)
    if _active_session(recording_id, slug) is not None:
        raise DomainError(409, "RECORDING_ACTIVE", "Stop recording before editing steps")
    root = _root_for(recordings_root, slug, kind="RECORDINGS", create=False)
    rec_dir = root / recording_id
    meta = _read_meta(rec_dir)
    if meta is None:
        raise DomainError(404, "RESOURCE_NOT_FOUND", "Recording not found")

    if name is not None:
        clean = name.strip()[:80]
        if clean:
            meta["name"] = clean

    recorded_link_steps = _link_steps(meta)
    if steps is not None:
        by_index = {s["step_index"]: s for s in meta.get("steps") or [] if isinstance(s, dict)}
        new_steps: list[dict[str, Any]] = []
        for new_idx, patch in enumerate(steps, start=1):
            orig = by_index.get(patch.get("step_index"))
            if orig is None:
                continue
            updated = dict(orig)
            updated["step_index"] = new_idx
            if isinstance(patch.get("name"), str) and patch["name"].strip():
                updated["name"] = patch["name"].strip()[:64]
            if "delay_before_s" in patch and patch["delay_before_s"] is not None:
                delay = float(patch["delay_before_s"])
                if not math.isfinite(delay) or not 0.0 <= delay <= 60.0:
                    raise DomainError(400, "INVALID_DELAY", "delay_before_s must be in [0.0, 60.0]", field="delay_before_s")
                updated["delay_before_s"] = round(delay, 2)
            if "watch_regions" in patch and isinstance(patch["watch_regions"], list):
                updated["watch_regions"] = patch["watch_regions"]
            new_steps.append(updated)
        meta["steps"] = new_steps

    _save_meta(rec_dir, meta)
    for other in _linked_sources(meta, root):
        _follow_edits(other.meta, meta, recorded_link_steps)
        _save_meta(other.rec_dir, other.meta)
    return meta


def drop_last_step(session: _ActiveSession) -> None:
    """Forget the step recorded last; the caller holds ``session.lock``."""
    step_index = session.data["steps"].pop()["step_index"]
    session.data["frames"] = [
        {**frame, "index": index}
        for index, frame in enumerate(f for f in session.data["frames"] if f["step_index"] != step_index)
    ]
    _save_meta(session.rec_dir, session.data)


def _link_steps(meta: dict[str, Any]) -> set[int]:
    return {s["link_step"] for s in meta.get("steps") or [] if isinstance(s.get("link_step"), int)}


def _linked_sources(meta: dict[str, Any], root: Path) -> list[recording_export.RecordingSource]:
    """Recordings made together with this one on other devices that are still on disk."""
    sources = []
    for item in meta.get("linked") or []:
        other_id = item.get("recording_id") if isinstance(item, dict) else None
        if not isinstance(other_id, str) or not RECORDING_ID_RE.fullmatch(other_id):
            continue
        other = _read_meta(root / other_id)
        if other is not None and other.get("linked_to") == meta.get("recording_id"):
            sources.append(recording_export.RecordingSource(other_id, other, root / other_id))
    return sources


def _follow_edits(other: dict[str, Any], main: dict[str, Any], recorded_link_steps: set[int]) -> None:
    """Apply a renamed, re-timed or removed step to the same step on another device.

    Areas to compare stay as they are: they are pixels of the main device's screen.
    """
    kept = {s["link_step"]: s for s in main.get("steps") or [] if isinstance(s.get("link_step"), int)}
    steps = []
    for step in other.get("steps") or []:
        link_step = step.get("link_step")
        if link_step in recorded_link_steps and link_step not in kept:
            continue
        if link_step in kept:
            step = {**step, "name": kept[link_step]["name"], "delay_before_s": kept[link_step]["delay_before_s"]}
        steps.append({**step, "step_index": len(steps) + 1})
    other["steps"] = steps
    other["name"] = main.get("name")


def export_recording_to_scenario(
    recording_id: str,
    *,
    filename: str,
    scenario_name: str | None = None,
    recordings_root: str | Path | None = None,
    scenarios_root: str | Path | None = None,
    project_slug: str | None = None,
    normalized: bool = False,
    ui_scale_mode: UiScaleMode | str | None = None,
) -> dict[str, Any]:
    """Export a stopped recording as a scenario YAML.

    When the recording's frame size is known, a top-level ``reference_resolution``
    is emitted so pixel coordinates scale to other device resolutions. TAP/SWIPE
    keep pixel ``x/y`` by default; ``normalized=True`` emits ``nx/ny`` instead
    (only when the frame size is known).
    """
    scale_mode_value: UiScaleMode | None = None
    if ui_scale_mode is not None:
        try:
            scale_mode_value = (
                ui_scale_mode
                if isinstance(ui_scale_mode, UiScaleMode)
                else UiScaleMode(str(ui_scale_mode).strip().lower())
            )
        except ValueError as exc:
            raise DomainError(400, "INVALID_UI_SCALE_MODE", str(exc), field="ui_scale_mode") from None

    _check_recording_id(recording_id)
    slug = normalize_project_slug(project_slug)
    if not isinstance(filename, str) or "\x00" in filename or ".." in filename or "/" in filename or "\\" in filename or not SCENARIO_FILENAME_RE.fullmatch(filename):
        raise DomainError(400, "INVALID_FILENAME", "Scenario filename must end with .yaml or .yml", field="filename")
    if _active_session(recording_id, slug) is not None:
        raise DomainError(409, "RECORDING_ACTIVE", "Stop recording before exporting scenario")

    rec_root = _root_for(recordings_root, slug, kind="RECORDINGS", create=False)
    rec_dir = rec_root / recording_id
    meta = _read_meta(rec_dir)
    if meta is None:
        raise DomainError(404, "RESOURCE_NOT_FOUND", "Recording not found")

    rec_steps = meta.get("steps") or []
    if not rec_steps:
        raise DomainError(409, "RECORDING_EMPTY", "Recording has no recorded action steps to export")

    # Scenario YAML + extracted templates land in the same project's scenarios namespace.
    scen_root = _root_for(scenarios_root, slug, kind="SCENARIOS", create=True)
    templates_dir = _checked_dir(scen_root / "templates", create=True, code="SCENARIOS_ROOT_INVALID")

    return recording_export.write_scenario(
        recording_id=recording_id,
        meta=meta,
        rec_dir=rec_dir,
        scen_root=scen_root,
        templates_dir=templates_dir,
        filename=filename,
        scenario_name=scenario_name,
        normalized=normalized,
        ui_scale_mode=scale_mode_value,
        helpers=recording_export.ExportHelpers(
            regular_file=_regular_file,
            atomic_write=_atomic_write,
            choose_anchor_region=_choose_anchor_region,
            crop_png=_crop_png,
            distinct_anchor_regions=distinct_anchor_regions,
        ),
        linked=[source for source in _linked_sources(meta, rec_root) if source.meta.get("steps")],
    )
