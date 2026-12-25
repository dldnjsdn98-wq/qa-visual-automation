"""Operate several devices at once: one device's input is repeated on the others.

``mirror_input`` serves plain remote control. ``LinkedRecording`` records every device while doing
so, one recording per device, which ``recorder`` later exports as one scenario. A device on which
the same button is not certain gets no input; it *waits* until the user presses it there or skips.
"""
from __future__ import annotations

import logging
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Any, Sequence

from agent.visual_automation.core.models import InputAction
from agent.visual_automation.execution.mirroring import plan_mirrored_action
from backend.app.errors import DomainError
from backend.app.services import recorder

log = logging.getLogger(__name__)

MAX_DEVICES = 8


def _check_devices(serials: Sequence[str]) -> None:
    if not 2 <= len(serials) <= MAX_DEVICES or len(set(serials)) != len(serials):
        raise DomainError(400, "INVALID_REQUEST", f"Choose 2..{MAX_DEVICES} different devices", field="serial")


def _refusal(exc: Exception) -> tuple[str, str]:
    """Why a device did not take an input, as ``(reason, message)``."""
    if isinstance(exc, DomainError):
        # E.g. the back key on an iPad.
        return ("not_supported" if exc.code == "INVALID_INPUT" else "device_error"), exc.message
    log.warning("Input could not be repeated on a device", exc_info=exc)
    return "device_error", type(exc).__name__


def mirror_input(serial: str, targets: Sequence[str], action: InputAction) -> dict[str, Any]:
    """Send ``action`` to ``serial`` and the same action to every target."""
    _check_devices([serial, *targets])
    with ThreadPoolExecutor(max_workers=1 + len(targets)) as pool:
        # Nothing is pressed anywhere unless every screen can be seen.
        source, *others = pool.map(recorder.capture, [serial, *targets])
        plans = [pool.submit(plan_mirrored_action, source[0], other[0], action) for other in others]
        recorder.send(serial, action)

        def repeat(target: str, planned: Any) -> dict[str, Any]:
            result = {"serial": target, "status": "waiting", "reason": None, "message": None, "action": None}
            try:
                plan = planned.result()
                result["reason"] = plan.reason
                if plan.action is not None:
                    recorder.send(target, plan.action)
                    result.update(status="sent", action=plan.action.to_dict())
            except Exception as exc:  # noqa: BLE001 - the other devices already acted
                result["reason"], result["message"] = _refusal(exc)
            return result

        results = [pool.submit(repeat, target, plan) for target, plan in zip(targets, plans)]
        return {"serial": serial, "ok": True, "action": action.to_dict(), "targets": [r.result() for r in results]}


@dataclass(frozen=True)
class _Pending:
    """The step a waiting device still has to do."""

    link_step: int
    name: str
    delay_before_s: float


@dataclass
class LinkedRecording:
    """Recordings that run together; ``ids[0]`` is the main one."""

    ids: list[str]
    project_slug: str | None
    link_step: int = 0
    waiting: dict[str, _Pending] = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock)


_GROUPS_LOCK = threading.Lock()
_GROUPS: dict[str, LinkedRecording] = {}


def _group(recording_id: str, project_slug: str | None) -> LinkedRecording | None:
    slug = recorder.normalize_project_slug(project_slug)
    with _GROUPS_LOCK:
        group = _GROUPS.get(recording_id)
    return group if group is not None and group.project_slug == slug else None


def start_recordings(main: dict[str, Any], others: Sequence[dict[str, Any]], **shared: Any) -> dict[str, Any]:
    """Start one recording per device (``serial``/``package_name``/``platform`` each); returns the main one."""
    _check_devices([main["serial"], *(o["serial"] for o in others)])
    started: list[dict[str, Any]] = []
    try:
        for device in (main, *others):
            started.append(recorder.start_recording(**device, **shared))
    except Exception:
        for rec in started:
            recorder.stop_recording(
                rec["recording_id"], recordings_root=shared.get("recordings_root"), project_slug=shared.get("project_slug")
            )
        raise
    ids = [rec["recording_id"] for rec in started]
    linked = [{"recording_id": rec["recording_id"], "serial": rec["serial"]} for rec in started[1:]]
    recorder.set_links(ids[0], {"linked": linked})
    for other_id in ids[1:]:
        recorder.set_links(other_id, {"linked_to": ids[0]})
    group = LinkedRecording(ids=ids, project_slug=started[0]["project_slug"])
    with _GROUPS_LOCK:
        _GROUPS.update(dict.fromkeys(ids, group))
    return {**started[0], "linked": linked, "linked_recordings": started[1:]}


def _serial(recording_id: str) -> str:
    return recorder.active_session(recording_id).serial


def recorded_serials(recording_id: str, meta: dict[str, Any]) -> list[str]:
    """Every device an action on this recording can reach."""
    with _GROUPS_LOCK:
        group = _GROUPS.get(recording_id)
    if group is not None:
        return [_serial(rec_id) for rec_id in group.ids]
    serial = meta.get("serial")
    return [serial] if isinstance(serial, str) and serial else []


def record_action(
    recording_id: str, action: InputAction, *, name: str | None = None, settle_ms: int = 500,
    project_slug: str | None = None,
) -> dict[str, Any]:
    """Record an action on one device and, when devices are recorded together, repeat it on the others.

    While a device waits, only that device takes input: its next action completes the open step.
    """
    group = _group(recording_id, project_slug)
    if group is None:
        return recorder.record_action(
            recording_id=recording_id, action=action, name=name, settle_ms=settle_ms, project_slug=project_slug
        )
    with group.lock:
        if group.waiting and recording_id not in group.waiting:
            error = DomainError(409, "LINKED_DEVICE_WAITING", "Another device still has to do the last step")
            error.details = [{"field": "serial", "reason": item["serial"]} for item in _waiting(group)]
            raise error
        sessions = {rec_id: recorder.active_session(rec_id) for rec_id in group.ids}
        for session in sessions.values():
            session.lock.acquire()
        try:
            pending = group.waiting.get(recording_id)
            if pending is not None:
                step = recorder.record_locked(
                    sessions[recording_id], action, name=name or pending.name, settle_ms=settle_ms,
                    delay_before_s=pending.delay_before_s, link_step=pending.link_step,
                )
                del group.waiting[recording_id]
                linked: list[dict[str, Any]] = []
            else:
                step, linked = _record_on_all(group, sessions, recording_id, action, name, settle_ms)
            # Searching and helping one device took time that is not part of the flow.
            now = time.monotonic()
            for session in sessions.values():
                session.last_step_monotonic = now
        finally:
            for session in sessions.values():
                session.lock.release()
        return {**step, "recording_id": recording_id, "linked": linked, "waiting": _waiting(group)}


def _record_on_all(
    group: LinkedRecording, sessions: dict[str, Any], main_id: str, action: InputAction, name: str | None, settle_ms: int
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    others = [rec_id for rec_id in group.ids if rec_id != main_id]
    main = sessions[main_id]
    step_index = len(main.data["steps"]) + 1
    delay_before_s = recorder.delay_since_last_step(main)
    # A search and a follow-up per device can be open at once.
    with ThreadPoolExecutor(max_workers=2 * len(group.ids)) as pool:
        # Nothing is pressed anywhere unless every screen can be seen.
        source, *screens = pool.map(
            lambda rec_id: recorder.capture(sessions[rec_id].serial, sessions[rec_id].capture_fn), [main_id, *others]
        )
        plans = [pool.submit(plan_mirrored_action, source[0], screen[0], action) for screen in screens]
        link_step = group.link_step + 1
        pressed = threading.Event()  # set when the main device was pressed, or will not be
        refused = threading.Event()

        def press(serial: str, pressed_action: InputAction) -> dict[str, Any]:
            result = recorder.send(serial, pressed_action, sessions[main_id].send_fn)
            pressed.set()
            return result

        def repeat(rec_id: str, screen: tuple[bytes, int, int], planned: Any) -> dict[str, Any] | None:
            # Follow as soon as the main device was pressed, not when its screen is saved.
            pressed.wait()
            if refused.is_set():
                return None
            result: dict[str, Any] = {
                "serial": sessions[rec_id].serial, "recording_id": rec_id,
                "status": "waiting", "reason": None, "message": None, "step": None,
            }
            try:
                plan = planned.result()
                result["reason"] = plan.reason
                if plan.action is not None:
                    done = recorder.record_locked(
                        sessions[rec_id], plan.action, name=name or recorder.step_name(action, step_index),
                        settle_ms=settle_ms, before=screen, delay_before_s=delay_before_s, link_step=link_step,
                    )
                    result.update(status="recorded", step=done)
            except Exception as exc:  # noqa: BLE001 - the main device already acted
                result["reason"], result["message"] = _refusal(exc)
            return result

        futures = [pool.submit(repeat, *args) for args in zip(others, screens, plans)]
        try:
            step = recorder.record_locked(
                sessions[main_id], action, name=name, settle_ms=settle_ms, before=source, send_fn=press,
                delay_before_s=delay_before_s, link_step=link_step,
            )
            group.link_step = link_step
        except BaseException:
            if not pressed.is_set():
                refused.set()  # nothing was pressed, so the others stay as they are
            pressed.set()
            # Pressed but not recorded: no device keeps the step, or their versions would differ.
            for rec_id, future in zip(others, futures):
                done = future.result()
                if done is not None and done["step"] is not None:
                    recorder.drop_last_step(sessions[rec_id])
            raise
        finally:
            pressed.set()
        linked = [result for future in futures if (result := future.result()) is not None]
    for item in linked:
        if item["status"] == "waiting":
            group.waiting[item["recording_id"]] = _Pending(link_step, step["name"], step["delay_before_s"])
    return step, linked


def _waiting(group: LinkedRecording) -> list[dict[str, str]]:
    return [{"recording_id": rec_id, "serial": _serial(rec_id)} for rec_id in group.waiting]


def skip_waiting(recording_id: str, project_slug: str | None = None) -> dict[str, Any]:
    """Leave the open step out on a waiting device (e.g. a popup only the other device showed)."""
    group = _group(recording_id, project_slug)
    if group is None:
        raise DomainError(409, "RECORDING_NOT_ACTIVE", "Recording session is not active")
    with group.lock:
        group.waiting.pop(recording_id, None)
        now = time.monotonic()
        for rec_id in group.ids:
            recorder.active_session(rec_id).last_step_monotonic = now
        return {"recording_id": recording_id, "waiting": _waiting(group)}


def stop_recording(recording_id: str, project_slug: str | None = None, **roots: Any) -> dict[str, Any]:
    """Stop a recording and those made together with it; returns the main one."""
    group = _group(recording_id, project_slug)
    if group is None:
        return recorder.stop_recording(recording_id, project_slug=project_slug, **roots)
    with group.lock:
        with ThreadPoolExecutor(max_workers=len(group.ids)) as pool:
            done = list(pool.map(
                lambda rec_id: recorder.stop_recording(rec_id, project_slug=project_slug, **roots), group.ids
            ))
        with _GROUPS_LOCK:
            for rec_id in group.ids:
                _GROUPS.pop(rec_id, None)
    return done[0]
