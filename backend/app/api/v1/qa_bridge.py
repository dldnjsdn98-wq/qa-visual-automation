"""M4-2a DB OCR bridge router (DB-backed; ``qa_runs.py`` stays DB-free per M4-GAP-04)."""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from backend.app.api.dependencies import DB, get_storage
from backend.app.schemas.common import Closed
from backend.app.schemas.verification import ProfileId
from backend.app.services import qa_db_bridge

from .catalog_routes import query_guard

router = APIRouter(prefix="/projects/{project_id}/qa-runs", tags=["qa-bridge"])


class StepMapping(Closed):
    step_index: int = Field(ge=1, le=10000)
    situation_id: UUID


class RegisterScreenshotsRequest(Closed):
    build_id: UUID
    locale_id: UUID
    category_id: UUID
    step_mappings: list[StepMapping] = Field(min_length=1, max_length=500)
    project_slug: str | None = Field(default=None, max_length=64)  # validated by qa_runner -> 400
    trigger_ocr: bool = False
    # OCR profile ids are registered string ids (e.g. "paddleocr-korean-..."), not UUIDs.
    # None + trigger_ocr=True resolves the qualified profile for the locale and OS.
    profile_id: ProfileId | None = None


class RegisteredStepItem(BaseModel):
    step_index: int
    step_name: str | None
    situation_id: UUID
    screenshot_id: UUID | None
    screenshot_replayed: bool | None
    verification_run_id: UUID | None
    verification_replayed: bool | None
    error: str | None


class RegisterScreenshotsResponse(BaseModel):
    run_id: str
    project_id: UUID
    registered_count: int  # items with a screenshot_id (new + replayed)
    replayed_count: int  # subset of registered_count that was an idempotent replay
    verification_triggered_count: int  # items with a verification_run_id (new + replayed)
    items: list[RegisteredStepItem]


@router.post(
    "/{run_id}/register-screenshots",
    response_model=RegisterScreenshotsResponse,
    dependencies=[query_guard()],
)
def register_screenshots(
    project_id: UUID,
    run_id: str,
    body: RegisterScreenshotsRequest,
    session: DB,
    storage=Depends(get_storage),
):
    # Sync handler (threadpool): file reads, storage publish and DB receipts are blocking.
    return qa_db_bridge.register_run_screenshots(session, storage, project_id, run_id, body)
