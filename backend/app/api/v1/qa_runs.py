"""Module 3 QA run API: execute scenario runs, list/read reports, serve PNG artifacts. No DB access.

M4-1b batch jobs (``/jobs*``) delegate entirely to ``services.qa_job_manager`` and are
registered before ``/{run_id}`` so the wildcard never captures ``jobs`` (M4-GAP-05).
"""
from __future__ import annotations

from typing import Literal

from fastapi import APIRouter
from fastapi.responses import FileResponse, Response, StreamingResponse
from pydantic import BaseModel, Field

from backend.app.errors import DomainError
from backend.app.services import html_report, qa_job_manager, qa_moving, qa_runner

router = APIRouter(prefix="/qa-runs", tags=["qa-runs"])

OCR_LANGUAGE_PATTERN = r"^[A-Za-z]{2,3}([-_][A-Za-z0-9]{2,8})?$"
SSE_HEADERS = {"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}


class ExecuteRequest(BaseModel):
    serial: str = Field(max_length=128)
    scenario_filename: str = Field(max_length=100)
    package_name: str | None = Field(default=None, max_length=255)
    mode: Literal["baseline", "compare"] = "compare"
    baseline_run_id: str | None = Field(default=None, max_length=32)
    run_ocr: bool = True
    ocr_language: str = Field(default="ko", pattern=r"^[A-Za-z]{2,3}([-_][A-Za-z0-9]{2,8})?$")
    launch_wait_s: float = Field(default=2.0, ge=0.0, le=15.0)
    repeat_count: int = Field(default=1, ge=1, le=20)
    restart_app: bool = False
    dismiss_popups: bool = True
    project_slug: str | None = None  # validated by the service -> 400 INVALID_PROJECT_SLUG
    platform: Literal["android", "ios"] | None = None  # None -> service default (android)


class BatchJobCreateRequest(BaseModel):
    serial: str = Field(max_length=128)
    scenario_filenames: list[str] = Field(min_length=1, max_length=20)
    platform: Literal["android", "ios"] | None = None  # None -> service default (android)
    package_name: str | None = Field(default=None, max_length=255)
    use_scenario_app: bool = False  # True: open each scenario's recorded app; package_name is the fallback
    mode: Literal["baseline", "compare"] = "compare"
    baseline_run_id: str | None = Field(default=None, max_length=32)  # single-scenario jobs only
    run_ocr: bool = True
    ocr_language: str = Field(default="ko", pattern=OCR_LANGUAGE_PATTERN)
    launch_wait_s: float = Field(default=2.0, ge=0.0, le=15.0)
    repeat_count: int = Field(default=1, ge=1, le=20)
    restart_app: bool = False
    dismiss_popups: bool = True
    project_slug: str | None = None  # validated by the service -> 400 INVALID_PROJECT_SLUG


class MultiDeviceTarget(BaseModel):
    serial: str = Field(max_length=128)
    platform: Literal["android", "ios"] | None = None  # None -> service default (android)
    package_name: str | None = Field(default=None, max_length=255)
    use_scenario_app: bool = False  # True: open each scenario's recorded app; package_name is the fallback


class MultiDeviceBatchCreateRequest(BaseModel):
    targets: list[MultiDeviceTarget] = Field(min_length=1, max_length=16)
    scenario_filenames: list[str] = Field(min_length=1, max_length=20)
    mode: Literal["baseline", "compare"] = "compare"
    on_busy: Literal["skip_busy", "fail_all"] = "skip_busy"
    run_ocr: bool = True
    ocr_language: str = Field(default="ko", pattern=OCR_LANGUAGE_PATTERN)
    launch_wait_s: float = Field(default=2.0, ge=0.0, le=15.0)
    repeat_count: int = Field(default=1, ge=1, le=20)
    restart_app: bool = False
    dismiss_popups: bool = True
    project_slug: str | None = None  # validated by the service -> 400 INVALID_PROJECT_SLUG


class BatchJobCancelRequest(BaseModel):
    """Reserved for future options; an empty or missing body is accepted."""


class PinBaselineRequest(BaseModel):
    pinned: bool = True


class PromoteBaselineRequest(BaseModel):
    pin: bool = False


class AcceptChangesRequest(BaseModel):
    step_index: int | None = Field(default=None, ge=1)  # None accepts every changed step


def _pick_slug(query_slug: str | None, body_slug: str | None) -> str | None:
    """Use whichever non-empty slug is given; reject conflicting query/body values."""
    if query_slug and body_slug and query_slug != body_slug:
        raise DomainError(
            400, "INVALID_PROJECT_SLUG", "project_slug query and body do not match",
            field="project_slug", reason="query and body project_slug differ",
        )
    return body_slug or query_slug or None


@router.post("/execute")
def execute(body: ExecuteRequest, project_slug: str | None = None):
    with qa_job_manager.acquire_device(body.serial):
        return qa_runner.execute_qa_run(
            serial=body.serial,
            scenario_filename=body.scenario_filename,
            package_name=body.package_name,
            launch_wait_s=body.launch_wait_s,
            mode=body.mode,
            baseline_run_id=body.baseline_run_id,
            run_ocr=body.run_ocr,
            ocr_language=body.ocr_language,
            repeat_count=body.repeat_count,
            restart_app=body.restart_app,
            dismiss_popups=body.dismiss_popups,
            project_slug=_pick_slug(project_slug, body.project_slug),
            platform=body.platform,
        )


# --- M4-1b batch jobs: keep every /jobs* route above the /{run_id} wildcards ------------

@router.post("/jobs", status_code=202)
def create_job(body: BatchJobCreateRequest, project_slug: str | None = None):
    return qa_job_manager.create_job(
        serial=body.serial,
        scenario_filenames=body.scenario_filenames,
        platform=body.platform,
        project_slug=_pick_slug(project_slug, body.project_slug),
        mode=body.mode,
        baseline_run_id=body.baseline_run_id,
        package_name=body.package_name,
        use_scenario_app=body.use_scenario_app,
        restart_app=body.restart_app,
        dismiss_popups=body.dismiss_popups,
        run_ocr=body.run_ocr,
        ocr_language=body.ocr_language,
        repeat_count=body.repeat_count,
        launch_wait_s=body.launch_wait_s,
    )


@router.post("/jobs/multi", status_code=202)
def create_multi_job(body: MultiDeviceBatchCreateRequest, project_slug: str | None = None):
    return qa_job_manager.create_multi_job(
        targets=[t.model_dump() for t in body.targets],
        scenario_filenames=body.scenario_filenames,
        project_slug=_pick_slug(project_slug, body.project_slug),
        mode=body.mode,
        on_busy=body.on_busy,
        restart_app=body.restart_app,
        dismiss_popups=body.dismiss_popups,
        run_ocr=body.run_ocr,
        ocr_language=body.ocr_language,
        repeat_count=body.repeat_count,
        launch_wait_s=body.launch_wait_s,
    )


@router.post("/jobs/groups/{group_id}/cancel")
def cancel_job_group(group_id: str, body: BatchJobCancelRequest | None = None, project_slug: str | None = None):
    return qa_job_manager.cancel_job_group(group_id, project_slug=project_slug)


@router.get("/jobs")
def list_jobs(project_slug: str | None = None, group_id: str | None = None):
    return qa_job_manager.list_jobs(project_slug=project_slug, group_id=group_id)  # {"items": [...], "active_serials": [...]}


@router.get("/jobs/{job_id}")
def get_job(job_id: str, project_slug: str | None = None):
    return qa_job_manager.get_job(job_id, project_slug=project_slug)


@router.get("/jobs/{job_id}/events")
def stream_job_events(job_id: str, project_slug: str | None = None):
    # Validates eagerly: unknown/invalid job ids fail with 4xx before the stream starts.
    events = qa_job_manager.stream_job_events(job_id, project_slug=project_slug)
    return StreamingResponse(events, media_type="text/event-stream", headers=SSE_HEADERS)


@router.post("/jobs/{job_id}/cancel")
def cancel_job(job_id: str, body: BatchJobCancelRequest | None = None, project_slug: str | None = None):
    return qa_job_manager.cancel_job(job_id, project_slug=project_slug)


@router.post("/{run_id}/pin-baseline")
def pin_baseline(run_id: str, body: PinBaselineRequest | None = None, project_slug: str | None = None):
    pinned = True if body is None else body.pinned
    return qa_runner.pin_baseline(run_id, pinned=pinned, project_slug=project_slug)


@router.post("/{run_id}/promote-baseline")
def promote_baseline(run_id: str, body: PromoteBaselineRequest | None = None, project_slug: str | None = None):
    pin = False if body is None else body.pin
    return qa_runner.promote_run_to_baseline(run_id, pin=pin, project_slug=project_slug)


@router.post("/{run_id}/accept-changes")
def accept_changes(run_id: str, body: AcceptChangesRequest | None = None, project_slug: str | None = None):
    step_index = None if body is None else body.step_index
    return qa_moving.accept_changes(run_id, step_index=step_index, project_slug=project_slug)


@router.delete("/{run_id}/accept-changes")
def clear_accepted_changes(run_id: str, project_slug: str | None = None):
    return qa_moving.clear_accepted_changes(run_id, project_slug=project_slug)


@router.get("")
def list_runs(project_slug: str | None = None):
    return qa_runner.list_qa_runs(project_slug=project_slug)


@router.get("/{run_id}")
def get_run(run_id: str, project_slug: str | None = None):
    return qa_runner.get_qa_run(run_id, project_slug=project_slug)


@router.get(
    "/{run_id}/report.html",
    response_class=Response,
    responses={200: {"content": {"text/html": {}}, "description": "Single offline HTML diff report"}},
)
def get_report_html(run_id: str, project_slug: str | None = None):
    content, filename = html_report.render_run_report(run_id, project_slug=project_slug)
    return Response(
        content=content.encode("utf-8"),
        media_type="text/html; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.get("/{run_id}/artifacts/{filename}")
def get_artifact(run_id: str, filename: str, project_slug: str | None = None):
    path = qa_runner.get_qa_run_artifact(run_id, filename, project_slug=project_slug)
    media_type = "image/webp" if filename.lower().endswith(".webp") else "image/png"
    return FileResponse(path, media_type=media_type, headers={"Cache-Control": "private, max-age=3600"})
