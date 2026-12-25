from __future__ import annotations

from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Request, Response
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, ConfigDict, Field, StrictBool, ValidationError

from backend.app.api.dependencies import DB
from backend.app.api.middleware import validation_error
from backend.app.errors import DomainError
from backend.app.models import StringEntry
from backend.app.schemas import strings as schema
from backend.app.services import string_io
from .catalog_routes import StringFilter, query_guard, scoped_router


class StringImportJsonRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    build_id: UUID
    locale_id: UUID | None = None
    format: Literal["csv", "json"] = "csv"
    content: str = Field(max_length=16_000_000)
    filename: str | None = Field(default=None, max_length=255)
    auto_create_keys: StrictBool = True
    strip_formula_escape: StrictBool = False
    dry_run: StrictBool = True


class StringImportDiffItem(BaseModel):
    row: int
    string_id: str
    locale_code: str | None
    action: Literal["create_key_and_entry", "create", "update", "unchanged", "error"]
    before_text: str | None
    after_text: str | None
    error: str | None


class StringImportResponse(BaseModel):
    project_id: UUID
    build_id: UUID
    locale_id: UUID | None
    format: Literal["csv", "xlsx", "json"]
    dry_run: bool
    applied: bool
    auto_create_keys: bool
    strip_formula_escape: bool = False
    total_rows: int
    created_keys_count: int
    created_entries_count: int
    updated_entries_count: int
    unchanged_count: int
    error_count: int
    truncated: bool
    diffs: list[StringImportDiffItem]


def _parse_bool_form(raw: object, *, default: bool, field_name: str) -> bool:
    if raw is None or raw == "":
        return default
    if isinstance(raw, bool):
        return raw
    s = str(raw).strip().lower()
    if s == "true":
        return True
    if s == "false":
        return False
    raise DomainError(422, "VALIDATION_ERROR", f"{field_name} must be 'true' or 'false'", field=field_name, reason="invalid_bool")


def _parse_uuid_form(raw: object, *, required: bool, field_name: str) -> UUID | None:
    if raw is None or str(raw).strip() == "":
        if required:
            raise DomainError(422, "VALIDATION_ERROR", f"{field_name} is required", field=field_name, reason="missing")
        return None
    try:
        return UUID(str(raw).strip())
    except ValueError:
        raise DomainError(422, "VALIDATION_ERROR", f"Invalid UUID for {field_name}", field=field_name, reason="uuid_parsing") from None


# Mount /export and /import BEFORE /{entry_id} from scoped_router so they never collide.
router = APIRouter(prefix="/projects/{project_id}/strings", tags=["strings"])


@router.get(
    "/export",
    dependencies=[query_guard("format", "build_id", "locale_id")],
)
def export_strings_route(
    project_id: UUID,
    session: DB,
    format: Literal["csv", "xlsx", "json"] = "csv",
    build_id: UUID | None = None,
    locale_id: UUID | None = None,
):
    payload, media_type, filename = string_io.export_strings(
        session, project_id, format, build_id=build_id, locale_id=locale_id
    )
    return Response(
        content=payload,
        media_type=media_type,
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "no-store",
        },
    )


@router.post(
    "/import",
    response_model=StringImportResponse,
    dependencies=[query_guard()],
)
async def import_strings_route(
    project_id: UUID,
    request: Request,
    session: DB,
):
    content_type = request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
    if content_type == "application/json":
        raw_json = await request.json()
        try:
            body = StringImportJsonRequest.model_validate(raw_json)
        except ValidationError as exc:
            raise validation_error(exc, prefix="body") from None
        return await run_in_threadpool(
            string_io.import_strings,
            session,
            project_id,
            build_id=body.build_id,
            locale_id=body.locale_id,
            raw_bytes=body.content.encode("utf-8"),
            filename=body.filename,
            fmt=body.format,
            auto_create_keys=body.auto_create_keys,
            strip_formula_escape=body.strip_formula_escape,
            dry_run=body.dry_run,
        )
    if content_type == "multipart/form-data":
        form = await request.form()
        upload = form.get("file")
        if upload is None or not hasattr(upload, "read"):
            raise DomainError(422, "VALIDATION_ERROR", "file field is required", field="file", reason="missing")
        raw_bytes = await upload.read()
        filename = getattr(upload, "filename", None)
        build_id = _parse_uuid_form(form.get("build_id"), required=True, field_name="build_id")
        locale_id = _parse_uuid_form(form.get("locale_id"), required=False, field_name="locale_id")
        fmt_raw = form.get("format")
        fmt = str(fmt_raw).strip() if isinstance(fmt_raw, str) and fmt_raw.strip() else None
        auto_create_keys = _parse_bool_form(form.get("auto_create_keys"), default=True, field_name="auto_create_keys")
        strip_formula_escape = _parse_bool_form(form.get("strip_formula_escape"), default=False, field_name="strip_formula_escape")
        dry_run = _parse_bool_form(form.get("dry_run"), default=True, field_name="dry_run")
        assert build_id is not None
        return await run_in_threadpool(
            string_io.import_strings,
            session,
            project_id,
            build_id=build_id,
            locale_id=locale_id,
            raw_bytes=raw_bytes,
            filename=filename,
            fmt=fmt,
            auto_create_keys=auto_create_keys,
            strip_formula_escape=strip_formula_escape,
            dry_run=dry_run,
        )
    raise DomainError(415, "UNSUPPORTED_MEDIA_TYPE", "Use multipart/form-data or application/json")


_crud = scoped_router(
    "strings",
    "entry_id",
    StringEntry,
    schema.StringEntryCreate,
    schema.StringEntryPatch,
    schema.StringEntry,
    StringFilter,
)
for _route in _crud.routes:
    router.routes.append(_route)
