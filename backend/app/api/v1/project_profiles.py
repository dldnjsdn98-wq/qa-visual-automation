"""Per-project workspace profile API (M1-1a). File-backed; no DB access."""
from __future__ import annotations

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field

from backend.app.services import project_workspace as pw

router = APIRouter(prefix="/project-profiles", tags=["project-profiles"])


class ReferenceResolution(BaseModel):
    model_config = ConfigDict(extra="forbid")
    width: int = Field(ge=1, le=100000)
    height: int = Field(ge=1, le=100000)


class ProjectProfilePatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    platform: Literal["android", "ios", "both"] | None = None
    android_package: str | None = Field(default=None, max_length=255)
    ios_bundle_id: str | None = Field(default=None, max_length=255)
    app_artifact_path: str | None = Field(default=None, max_length=512)
    default_ocr_language: str | None = Field(default=None, max_length=16)
    reference_resolution: ReferenceResolution | None = None
    visual_threshold: float | None = None
    notes: str | None = Field(default=None, max_length=1000)


@router.get("")
def list_profiles():
    return {"items": pw.list_project_profiles()}


@router.get("/{project_slug}")
def get_profile(project_slug: str):
    return pw.get_project_profile(project_slug)


@router.put("/{project_slug}")
def put_profile(project_slug: str, body: ProjectProfilePatch):
    pw.validate_project_slug(project_slug)
    payload = body.model_dump(exclude_unset=True)
    # Non-nullable fields: explicit null means "leave unchanged".
    for key in ("platform", "default_ocr_language", "visual_threshold"):
        if key in payload and payload[key] is None:
            payload.pop(key)
    return pw.save_project_profile(project_slug, payload)
