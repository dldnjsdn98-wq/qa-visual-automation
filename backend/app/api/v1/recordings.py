"""Visual macro recording API: start/action/stop, list/read, edit intervals/ROIs, export YAML, serve media."""
from __future__ import annotations

import contextlib
from typing import Any, Literal

from fastapi import APIRouter
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from agent.visual_automation.core.errors import ScenarioConfigError
from agent.visual_automation.core.models import ActionKind, InputAction
from backend.app.errors import DomainError
from backend.app.services import device_mirror, qa_job_manager, recorder

router = APIRouter(prefix="/recordings", tags=["recordings"])


class RecordingDevice(BaseModel):
    serial: str = Field(max_length=128)
    package_name: str | None = Field(default=None, max_length=255)
    platform: Literal["android", "ios"] | None = None


class StartRecordingRequest(RecordingDevice):
    name: str | None = Field(default=None, max_length=80)
    # Other devices to operate and record together with ``serial``.
    linked: list[RecordingDevice] = Field(default_factory=list, max_length=device_mirror.MAX_DEVICES - 1)
    frame_interval_ms: int = Field(default=900, ge=300, le=5000)
    project_slug: str | None = None  # validated by the service -> 400 INVALID_PROJECT_SLUG


class RecordActionRequest(BaseModel):
    kind: Literal["tap", "swipe", "keyevent"]
    x: int | None = None
    y: int | None = None
    x2: int | None = None
    y2: int | None = None
    duration_ms: int | None = Field(default=None, ge=0, le=10000)
    keycode: str | None = None
    name: str | None = Field(default=None, max_length=64)
    settle_ms: int = Field(default=500, ge=0, le=5000)


class StepPatch(BaseModel):
    step_index: int = Field(ge=1)
    name: str | None = Field(default=None, max_length=64)
    delay_before_s: float | None = Field(default=None, ge=0.0, le=60.0)
    watch_regions: list[dict[str, Any]] | None = None


class UpdateRecordingRequest(BaseModel):
    name: str | None = Field(default=None, max_length=80)
    steps: list[StepPatch] | None = None


class ExportScenarioRequest(BaseModel):
    filename: str = Field(max_length=84)
    scenario_name: str | None = Field(default=None, max_length=120)
    project_slug: str | None = None
    ui_scale_mode: Literal["stretch", "match_width", "match_height", "expand", "shrink", "letterbox"] | None = None


def _pick_slug(query_slug: str | None, body_slug: str | None) -> str | None:
    """Use whichever non-empty slug is given; reject conflicting query/body values."""
    if query_slug and body_slug and query_slug != body_slug:
        raise DomainError(
            400, "INVALID_PROJECT_SLUG", "project_slug query and body do not match",
            field="project_slug", reason="query and body project_slug differ",
        )
    return body_slug or query_slug or None


@router.get("")
def list_recordings(project_slug: str | None = None):
    return recorder.list_recordings(project_slug=project_slug)


@router.post("/start")
def start_recording(body: StartRecordingRequest, project_slug: str | None = None):
    main = body.model_dump(include={"serial", "package_name", "platform"})
    shared = {
        "name": body.name,
        "frame_interval_ms": body.frame_interval_ms,
        "project_slug": _pick_slug(project_slug, body.project_slug),
    }
    with contextlib.ExitStack() as devices:
        for serial in dict.fromkeys([body.serial, *(device.serial for device in body.linked)]):
            devices.enter_context(qa_job_manager.acquire_device(serial))
        if body.linked:
            return device_mirror.start_recordings(main, [device.model_dump() for device in body.linked], **shared)
        return recorder.start_recording(**main, **shared)


@router.get("/{recording_id}")
def get_recording(recording_id: str, project_slug: str | None = None):
    return recorder.get_recording(recording_id, project_slug=project_slug)


@router.post("/{recording_id}/action")
def record_action(recording_id: str, body: RecordActionRequest, project_slug: str | None = None):
    try:
        if body.kind == "tap":
            action = InputAction(kind=ActionKind.TAP, x=body.x, y=body.y)
        elif body.kind == "swipe":
            action = InputAction(
                kind=ActionKind.SWIPE,
                x=body.x,
                y=body.y,
                x2=body.x2,
                y2=body.y2,
                duration_ms=body.duration_ms if body.duration_ms is not None else 300,
            )
        else:
            action = InputAction(kind=ActionKind.KEYEVENT, keycode=(body.keycode or "").upper())
    except ScenarioConfigError as exc:
        raise DomainError(400, "INVALID_INPUT", str(exc)) from None
    rec = recorder.get_recording(recording_id, project_slug=project_slug)
    for serial in device_mirror.recorded_serials(recording_id, rec):
        # Block while a batch QA job owns the device, while allowing rapid sequential taps
        # within the same recording session to queue cleanly on recorder's per-session lock.
        qa_job_manager.ensure_device_idle(serial)
    return device_mirror.record_action(
        recording_id,
        action,
        name=body.name,
        settle_ms=body.settle_ms,
        project_slug=project_slug,
    )


@router.post("/{recording_id}/stop")
def stop_recording(recording_id: str, project_slug: str | None = None):
    return device_mirror.stop_recording(recording_id, project_slug=project_slug)


@router.post("/{recording_id}/skip-step")
def skip_step(recording_id: str, project_slug: str | None = None):
    """Leave the open step out on a device that waits for the user."""
    return device_mirror.skip_waiting(recording_id, project_slug=project_slug)


@router.patch("/{recording_id}")
def update_recording(recording_id: str, body: UpdateRecordingRequest, project_slug: str | None = None):
    return recorder.update_recording(
        recording_id,
        name=body.name,
        steps=[s.model_dump(exclude_none=True) for s in body.steps] if body.steps is not None else None,
        project_slug=project_slug,
    )


@router.post("/{recording_id}/export-scenario")
def export_scenario(recording_id: str, body: ExportScenarioRequest, project_slug: str | None = None):
    return recorder.export_recording_to_scenario(
        recording_id,
        filename=body.filename,
        scenario_name=body.scenario_name,
        project_slug=_pick_slug(project_slug, body.project_slug),
        ui_scale_mode=body.ui_scale_mode,
    )


@router.get("/{recording_id}/media/{filename}")
def get_media(recording_id: str, filename: str, project_slug: str | None = None):
    path, media_type = recorder.get_recording_media(recording_id, filename, project_slug=project_slug)
    return FileResponse(path, media_type=media_type, headers={"Cache-Control": "private, max-age=3600"})
