"""Local runtime diagnostics & legacy OCR cache migration (M5 All-in-One App)."""
from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt

from backend.app import runtime_paths
from backend.app.errors import DomainError
from backend.app.services import device_manager, storage_maintenance

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/system", tags=["system"])

_IOS_ERROR_LIMIT = 300


def _ios_unavailable(error: str) -> dict[str, Any]:
    """Fail-safe ``IosDiagnosticsInfo`` (frontend/lib/types.ts) when the probe itself fails."""
    return {
        "go_ios_available": False,
        "go_ios_path": None,
        "wintun_available": False,
        "wintun_path": None,
        "tunnel_running": False,
        "requires_admin_tunnel": False,
        "admin_command": None,
        "device_count": 0,
        "error": error[:_IOS_ERROR_LIMIT],
    }


def _ios_diagnostics() -> dict[str, Any]:
    try:
        info = device_manager.get_ios_diagnostics()
    except Exception as exc:  # noqa: BLE001 - diagnostics must never raise
        logger.warning("iOS diagnostics probe failed: %s", exc)
        return _ios_unavailable(f"iOS diagnostics failed: {type(exc).__name__}: {exc}")
    if not isinstance(info, dict):
        return _ios_unavailable("iOS diagnostics returned an invalid payload")
    # Keep exactly the IosDiagnosticsInfo keys; fill any gap from the fail-safe defaults.
    defaults = _ios_unavailable("")
    defaults["error"] = None
    return {key: info.get(key, default) for key, default in defaults.items()}


@router.get("/diagnostics")
def get_diagnostics():
    # Sync handler (threadpool): DB/ADB/go-ios/scrcpy-server probes are blocking and never raise.
    # ``ios`` is additive at the HTTP layer only, so collect_runtime_diagnostics()
    # keeps its exact top-level key contract unless opted-in.
    result = runtime_paths.collect_runtime_diagnostics(include_go_ios=True, include_scrcpy=True)
    result["ios"] = _ios_diagnostics()
    return result


@router.post("/migrate-ocr-cache")
def migrate_ocr_cache():
    return runtime_paths.migrate_legacy_ocr_cache()


# --- M4-3b storage usage & Pin-preserving cleanup ------------------------------------------

class StorageCleanupRequest(BaseModel):
    """Mirrors frontend ``StorageCleanupRequest``.

    Strict types: a lax ``"false"`` string must never coerce ``dry_run`` into a real cleanup.
    Unknown keys (e.g. the not-yet-implemented ``keep_latest``) are rejected (422) rather than
    silently ignored, because ignoring a retention option on a removal endpoint is unsafe.
    """

    model_config = ConfigDict(extra="forbid")

    older_than_days: StrictInt = Field(default=30, ge=1, le=storage_maintenance.MAX_OLDER_THAN_DAYS)
    dry_run: StrictBool = True
    project_slug: str | None = Field(default=None, max_length=64)  # service -> 400 INVALID_PROJECT_SLUG


def _pick_slug(query_slug: str | None, body_slug: str | None) -> str | None:
    """Same rule as the qa-runs routes: either source is accepted, conflicting values are 400."""
    if query_slug and body_slug and query_slug != body_slug:
        raise DomainError(
            400, "INVALID_PROJECT_SLUG", "project_slug query and body do not match",
            field="project_slug", reason="query and body project_slug differ",
        )
    return body_slug or query_slug or None


@router.get("/storage")
def get_storage(project_slug: str | None = None):
    # Sync handler (threadpool): directory walks are blocking.
    return storage_maintenance.get_storage_summary(project_slug or None)


@router.post("/storage/cleanup")
def cleanup_storage(body: StorageCleanupRequest | None = None, project_slug: str | None = None):
    req = body or StorageCleanupRequest()
    return storage_maintenance.cleanup_old_qa_runs(
        older_than_days=req.older_than_days,
        dry_run=req.dry_run,
        project_slug=_pick_slug(project_slug, req.project_slug),
    )
