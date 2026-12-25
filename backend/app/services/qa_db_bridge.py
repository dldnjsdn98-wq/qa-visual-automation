"""M4-2a: register file-based QA run step screenshots into the DB OCR pipeline.

Bridges a finished Module 3 QA run (``services.qa_runner``, file storage, no DB) into the
existing DB contracts without re-implementing them:

* each mapped step PNG goes through ``screenshots.upload_agent`` (receipt-based
  idempotency, ``source="automation"``), and
* optionally ``verification_runs.create_or_replay`` queues OCR verification.

Idempotency: ``client_upload_id`` / ``client_run_id`` are deterministic name-based UUIDs
(SHA-1 / UUIDv5 hashing of ``qa-run:{project_id}:{run_id}:step:{idx}:{sha256}`` and
``qa-run-verify:...:{profile_id}``). The existing DB CHECK constraints
(``ck_upload_receipt_client_uuid4``, ``ck_verification_run_client_uuid4``) and the
``UUID4`` request schemas only accept version-4 layout, so the UUIDv5 digest is stamped
with version nibble 4 / RFC 4122 variant (same 122 hash bits, still deterministic).
Re-running the bridge for the same run therefore replays instead of duplicating.

Errors are reported per item: a missing artifact, an upload failure, or an unavailable
OCR profile never aborts the remaining steps, and a registered screenshot stays
registered when only its verification fails.
"""
from __future__ import annotations

import hashlib
import io
import logging
import uuid
from typing import Any
from uuid import UUID

from pydantic import ValidationError

from backend.app.errors import DomainError
from backend.app.models import Locale, Project
from backend.app.repositories import catalog as repo
from backend.app.schemas.screenshots import AgentScreenshotUpload
from backend.app.schemas.verification import VerificationRunCreate
from backend.app.services import qa_runner, screenshots, verification_runs
from backend.app.services.catalog import validate_references

log = logging.getLogger(__name__)

BRIDGE_NAMESPACE = uuid.uuid5(uuid.NAMESPACE_URL, "urn:qa-visual-automation:qa-run-db-bridge:v1")
_ERROR_LIMIT = 500


def deterministic_uuid4(name: str) -> UUID:
    """UUIDv5(BRIDGE_NAMESPACE, name) re-stamped as version 4 (DB/schema require v4 layout)."""
    raw = bytearray(uuid.uuid5(BRIDGE_NAMESPACE, name).bytes)
    raw[6] = (raw[6] & 0x0F) | 0x40
    raw[8] = (raw[8] & 0x3F) | 0x80
    return UUID(bytes=bytes(raw))


def client_upload_id_for(
    project_id: Any,
    run_id: str,
    step_index: int,
    sha256: str,
    *,
    build_id: Any = None,
    locale_id: Any = None,
    category_id: Any = None,
    situation_id: Any = None,
) -> UUID:
    if any(v is not None for v in (build_id, locale_id, category_id, situation_id)):
        return deterministic_uuid4(
            f"qa-run:{project_id}:{run_id}:step:{step_index}:{sha256}"
            f":{build_id}:{locale_id}:{category_id}:{situation_id}"
        )
    return deterministic_uuid4(f"qa-run:{project_id}:{run_id}:step:{step_index}:{sha256}")


def client_run_id_for(
    project_id: Any,
    run_id: str,
    step_index: int,
    sha256: str,
    profile_id: str,
    *,
    screenshot_id: Any = None,
) -> UUID:
    if screenshot_id is not None:
        return deterministic_uuid4(
            f"qa-run-verify:{project_id}:{run_id}:step:{step_index}:{sha256}:{screenshot_id}:{profile_id}"
        )
    return deterministic_uuid4(f"qa-run-verify:{project_id}:{run_id}:step:{step_index}:{sha256}:{profile_id}")


def _error_text(exc: BaseException) -> str:
    if isinstance(exc, DomainError):
        text = f"{exc.code}: {exc.message}"
        if exc.details:
            reasons = "; ".join(f"{d.get('field')}={d.get('reason')}" for d in exc.details if isinstance(d, dict))
            text = f"{text} ({reasons})" if reasons else text
    elif isinstance(exc, ValidationError):
        text = "VALIDATION_ERROR: " + "; ".join(
            f"{'.'.join(map(str, issue['loc']))}={issue['type']}" for issue in exc.errors()
        )
    else:
        text = f"INTERNAL_ERROR: {type(exc).__name__}"
    return text[:_ERROR_LIMIT]


def _uuid_run_id(run_id: str) -> str:
    """32-hex run id formatted as the UUID string ``validate_metadata`` accepts."""
    return str(UUID(hex=run_id))


def _step_metadata(report: dict[str, Any], run_id: str, step: dict[str, Any]) -> dict[str, Any]:
    metadata: dict[str, Any] = {"run_id": _uuid_run_id(run_id)}
    for key, value, limit in (
        ("scenario", report.get("scenario_filename"), 128),
        ("checkpoint", step.get("name"), 128),
        ("device", report.get("serial"), 200),
    ):
        if isinstance(value, str) and value:
            metadata[key] = value[:limit]
    return metadata


def _index_steps(report: dict[str, Any]) -> dict[int, dict[str, Any]]:
    steps: dict[int, dict[str, Any]] = {}
    for step in report.get("steps") or []:
        if isinstance(step, dict) and type(step.get("step_index")) is int:
            steps.setdefault(step["step_index"], step)
    return steps


def _mapping_value(mapping: Any, key: str) -> Any:
    return mapping.get(key) if isinstance(mapping, dict) else getattr(mapping, key)


def _validate_context(session, project_id, payload: Any, mappings: list[tuple[int, UUID]]) -> str:
    """Whole-request validation (404/422) before any I/O; returns the locale code."""
    seen: set[int] = set()
    for step_index, _ in mappings:
        if step_index in seen:
            raise DomainError(field="body.step_mappings", reason=f"duplicate step_index {step_index}")
        seen.add(step_index)
    base = {"build_id": payload.build_id, "locale_id": payload.locale_id, "category_id": payload.category_id}
    validate_references(session, project_id, base)
    for situation_id in dict.fromkeys(situation for _, situation in mappings):
        validate_references(session, project_id, {"category_id": payload.category_id, "situation_id": situation_id})
    locale_code = repo.get(session, Locale, payload.locale_id, project_id).code
    session.rollback()  # End the read snapshot before file/storage I/O.
    return locale_code


def _verify_project_slug_match(session, project_id, project_slug: str | None) -> None:
    """Validate project_slug format and ensure it matches Project.slug before touching run files."""
    normalized_slug = qa_runner.normalize_project_slug(project_slug)
    if normalized_slug is None:
        return
    proj = repo.get(session, Project, project_id)
    if proj is not None and getattr(proj, "slug", None) and proj.slug != normalized_slug:
        session.rollback()
        raise DomainError(
            400,
            "PROJECT_SLUG_MISMATCH",
            "project_slug does not match the target project",
            field="body.project_slug",
            reason="project_slug differs from project.slug",
        )


def register_run_screenshots(session, storage, project_id, run_id: str, payload: Any) -> dict[str, Any]:
    """Register mapped QA run step screenshots (and optionally queue OCR verification).

    ``payload`` provides ``build_id``, ``locale_id``, ``category_id``, ``step_mappings``
    (``step_index`` + ``situation_id``), ``project_slug``, ``trigger_ocr`` and ``profile_id``.
    """
    _verify_project_slug_match(session, project_id, payload.project_slug)
    report = qa_runner.get_qa_run(run_id, project_slug=payload.project_slug)
    mappings = sorted(
        ((int(_mapping_value(m, "step_index")), _mapping_value(m, "situation_id")) for m in payload.step_mappings),
        key=lambda item: item[0],
    )
    locale_code = _validate_context(session, project_id, payload, mappings)
    trigger_ocr = bool(payload.trigger_ocr)
    profile_id = payload.profile_id
    if trigger_ocr and not profile_id:
        profile_id = qa_runner.resolve_ocr_profile_id(locale_code)
    steps = _index_steps(report)

    items: list[dict[str, Any]] = []
    for step_index, situation_id in mappings:
        step = steps.get(step_index)
        item: dict[str, Any] = {
            "step_index": step_index,
            "step_name": step.get("name") if step and isinstance(step.get("name"), str) else None,
            "situation_id": situation_id,
            "screenshot_id": None,
            "screenshot_replayed": None,
            "verification_run_id": None,
            "verification_replayed": None,
            "error": None,
        }
        items.append(item)
        if step is None:
            item["error"] = "STEP_NOT_FOUND: step_index is not part of this run"
            continue
        artifact = step.get("screenshot_artifact")
        if not isinstance(artifact, str) or not artifact:
            item["error"] = "SCREENSHOT_MISSING: step has no captured screenshot"
            continue
        try:
            path = qa_runner.get_qa_run_artifact(run_id, artifact, project_slug=payload.project_slug)
            data = path.read_bytes()
        except DomainError as exc:
            item["error"] = _error_text(exc)
            continue
        except OSError:
            item["error"] = "SCREENSHOT_UNREADABLE: step screenshot could not be read"
            continue
        sha256 = hashlib.sha256(data).hexdigest()

        try:
            metadata = AgentScreenshotUpload.model_validate({
                "upload_protocol_version": 1,
                "client_upload_id": str(
                    client_upload_id_for(
                        project_id,
                        run_id,
                        step_index,
                        sha256,
                        build_id=payload.build_id,
                        locale_id=payload.locale_id,
                        category_id=payload.category_id,
                        situation_id=situation_id,
                    )
                ),
                "build_id": str(payload.build_id),
                "locale_id": str(payload.locale_id),
                "category_id": str(payload.category_id),
                "situation_id": str(situation_id),
                "source": "automation",
                "metadata_version": 1,
                "metadata": _step_metadata(report, run_id, step),
                "expected_file_hash": sha256,
            })
            media_type = "image/webp" if artifact.lower().endswith(".webp") else "image/png"
            outcome = screenshots.upload_agent(
                session, storage, project_id, metadata, io.BytesIO(data), artifact, media_type
            )
        except (DomainError, ValidationError) as exc:
            session.rollback()
            item["error"] = _error_text(exc)
            continue
        except Exception as exc:  # noqa: BLE001 - one bad step must not abort the batch
            session.rollback()
            log.exception("QA run screenshot registration failed: run=%s step=%s", run_id, step_index)
            item["error"] = _error_text(exc)
            continue
        screenshot_id = outcome.screenshot["id"]
        item["screenshot_id"] = screenshot_id
        item["screenshot_replayed"] = bool(outcome.replayed)

        if not trigger_ocr:
            continue
        try:
            body = VerificationRunCreate.model_validate({
                "protocol_version": 1,
                "client_run_id": str(
                    client_run_id_for(
                        project_id,
                        run_id,
                        step_index,
                        sha256,
                        profile_id,
                        screenshot_id=screenshot_id,
                    )
                ),
                "profile_id": profile_id,
            })
            created = verification_runs.create_or_replay(session, project_id, screenshot_id, body)
        except (DomainError, ValidationError) as exc:
            session.rollback()
            item["error"] = _error_text(exc)
            continue
        except Exception as exc:  # noqa: BLE001 - screenshot stays registered
            session.rollback()
            log.exception("QA run verification trigger failed: run=%s step=%s", run_id, step_index)
            item["error"] = _error_text(exc)
            continue
        item["verification_run_id"] = created.run["id"]
        item["verification_replayed"] = bool(created.replayed)

    registered = [i for i in items if i["screenshot_id"] is not None]
    return {
        "run_id": run_id,
        "project_id": project_id,
        "registered_count": len(registered),
        "replayed_count": sum(1 for i in registered if i["screenshot_replayed"]),
        "verification_triggered_count": sum(1 for i in items if i["verification_run_id"] is not None),
        "items": items,
    }
