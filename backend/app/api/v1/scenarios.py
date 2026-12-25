"""Scenario management API (list/read/validate/save Phase 4 scenario files).

Self-contained: no DB access. Validation reuses the Phase 4 scenario loader
(`parse_scenario_dict`) without touching disk and without requiring template
images to exist, matching the `validate-scenario` CLI behaviour.
"""
from __future__ import annotations

import json
import os
import re
import stat
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from fastapi import APIRouter, Response
from pydantic import BaseModel, Field

from agent.visual_automation.core.errors import ScenarioConfigError
from agent.visual_automation.core.models import Region
from agent.visual_automation.execution.scenario_loader import parse_scenario_dict
from backend.app import runtime_paths
from backend.app.errors import DomainError
from backend.app.services import qa_runner

router = APIRouter(prefix="/scenarios", tags=["scenarios"])

MAX_BYTES = 1024 * 1024
FILENAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}\.(yaml|yml|json)$")
_REPARSE = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)


class ValidateRequest(BaseModel):
    format: Literal["yaml", "json"] = "yaml"
    content: str
    project_slug: str | None = None


class SaveRequest(BaseModel):
    content: str


class CropRegion(BaseModel):
    x: int = Field(ge=0, le=100_000)
    y: int = Field(ge=0, le=100_000)
    width: int = Field(gt=0, le=100_000)
    height: int = Field(gt=0, le=100_000)


class CropTemplateRequest(BaseModel):
    serial: str = Field(max_length=128)
    name: str = Field(max_length=80)
    region: CropRegion
    project_slug: str | None = None


class ImportSharedRequest(BaseModel):
    project_slug: str
    filenames: list[str] | None = Field(default=None, max_length=1000)
    overwrite: bool = False


MAX_TEMPLATE_BYTES = 32 * 1024 * 1024
TEMPLATE_MEDIA_TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}


def scenarios_root() -> Path:
    return runtime_paths.resolve_scenarios_root()


def _invalid_slug(reason: str) -> DomainError:
    return DomainError(400, "INVALID_PROJECT_SLUG", "Invalid project slug", field="project_slug", reason=reason)


def _pick_slug(query_slug: str | None, body_slug: str | None) -> str | None:
    """Prefer whichever slug is given; reject conflicting query/body values."""
    if query_slug and body_slug and query_slug != body_slug:
        raise DomainError(
            400, "PROJECT_SLUG_MISMATCH", "project_slug in query and body differ",
            field="project_slug", reason="query and body project_slug differ",
        )
    return body_slug or query_slug or None


def _check_dir(path: Path) -> None:
    if path.exists() or path.is_symlink():
        st = path.lstat()
        if _is_link(st) or not stat.S_ISDIR(st.st_mode):
            raise DomainError(503, "SCENARIOS_ROOT_INVALID", "Scenarios root is not usable")


def _resolve_scenarios_dir(project_slug: str | None = None, *, create: bool = False) -> Path:
    """Shared root (no slug) or the isolated ``<root>/projects/<slug>`` namespace."""
    try:
        slug = runtime_paths.validate_project_slug(project_slug)
    except ValueError as exc:
        raise _invalid_slug(str(exc)) from None
    base = _root_checked(create=create)
    if slug is None:
        return base
    try:
        target = runtime_paths.resolve_project_namespace(base, slug, create=create)
    except ValueError as exc:
        raise _invalid_slug(str(exc)) from None
    _check_dir(target)
    return target


def _bad_filename() -> DomainError:
    return DomainError(400, "INVALID_FILENAME", "Invalid scenario filename", field="filename", reason="invalid filename")


def _check_filename(filename: str) -> str:
    if "\x00" in filename or ".." in filename or "/" in filename or "\\" in filename or not FILENAME_RE.fullmatch(filename):
        raise _bad_filename()
    return filename


def _format_of(filename: str) -> str:
    return "json" if filename.lower().endswith(".json") else "yaml"


def _is_link(st: os.stat_result) -> bool:
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_file_attributes", 0) & _REPARSE)


def _root_checked(create: bool = False) -> Path:
    root = scenarios_root()
    if create:
        root.mkdir(parents=True, exist_ok=True)
    _check_dir(root)
    return root


def _iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()


def _load(fmt: str, content: str) -> dict[str, Any]:
    """Size/NUL-check and decode YAML/JSON into a mapping. Raises ValueError."""
    if "\x00" in content:
        raise ValueError("content must not contain NUL bytes")
    if len(content.encode("utf-8", "surrogatepass")) > MAX_BYTES:
        raise ValueError("content exceeds 1 MiB")
    try:
        if fmt == "yaml":
            import yaml
            data = yaml.safe_load(content)
        else:
            data = json.loads(content)
    except Exception as exc:  # yaml.YAMLError / json.JSONDecodeError
        raise ValueError(f"Invalid {fmt.upper()}: {exc}") from None
    if not isinstance(data, dict):
        raise ValueError("scenario root must be an object")
    return data


def _parse(fmt: str, content: str, base_dir: Path | None = None) -> tuple[Any, dict[str, Any]]:
    """Validate content; return (spec, summary). Raises ValueError with a message.

    Template paths are validated against ``base_dir`` (the scenario's own
    namespace) and default to the shared scenarios root.
    """
    data = _load(fmt, content)
    try:
        spec = parse_scenario_dict(
            data, base_dir=base_dir if base_dir is not None else scenarios_root(), allow_external_templates=False
        )
    except (ScenarioConfigError, ValueError, TypeError) as exc:
        raise ValueError(str(exc)) from None
    summary = {
        "name": spec.name,
        "ambiguity_margin": spec.ambiguity_margin,
        "states": len(spec.states),
        "steps": len(spec.steps),
        "ui_scale_mode": spec.ui_scale_mode.value,
        "tap_targets": sum(1 for step in spec.steps if step.tap_target is not None),
        "app_id": spec.app_id,
        "devices": [
            {
                "platform": version.platform,
                "app_id": version.app_id,
                "screen_size": version.reference_resolution.to_dict() if version.reference_resolution else None,
            }
            for version in (spec, *spec.variants)
        ],
    }
    return spec, summary


def _read_file(root: Path, filename: str) -> tuple[str, os.stat_result]:
    path = root / filename
    try:
        st = path.lstat()
    except FileNotFoundError:
        raise DomainError(404, "RESOURCE_NOT_FOUND", "Resource not found") from None
    if _is_link(st) or not stat.S_ISREG(st.st_mode):
        raise DomainError(404, "RESOURCE_NOT_FOUND", "Resource not found")
    if st.st_size > MAX_BYTES:
        raise DomainError(413, "SCENARIO_TOO_LARGE", "Scenario file exceeds 1 MiB")
    try:
        return path.read_bytes().decode("utf-8"), st
    except UnicodeDecodeError:
        return "", st


def _detail(root: Path, filename: str) -> dict[str, Any]:
    content, st = _read_file(root, filename)
    fmt = _format_of(filename)
    try:
        _, summary = _parse(fmt, content, base_dir=root)
        valid, error = True, None
    except ValueError as exc:
        summary, valid, error = None, False, str(exc)
    return {
        "filename": filename,
        "format": fmt,
        "content": content,
        "parsed_summary": summary,
        "valid": valid,
        "error": error,
        "updated_at": _iso(st.st_mtime),
    }


def _atomic_write(directory: Path, target: Path, data: bytes) -> None:
    """Write via a temp file in ``directory`` + ``os.replace``; never follows a link target."""
    tmp = directory / f".{uuid.uuid4().hex}.tmp"
    try:
        with open(tmp, "xb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, target)
    finally:
        if tmp.exists():
            try:
                tmp.unlink()  # our own temp file only
            except OSError:
                pass


def _lstat_or_none(path: Path) -> os.stat_result | None:
    try:
        return path.lstat()
    except (FileNotFoundError, NotADirectoryError):
        return None


def _iter_template_paths(node: Any) -> list[str]:
    """Collect every string ``template_path`` value in a decoded scenario mapping."""
    found: list[str] = []
    stack = [node]
    while stack:
        cur = stack.pop()
        if isinstance(cur, dict):
            for key, value in cur.items():
                if key == "template_path" and isinstance(value, str):
                    found.append(value)
                else:
                    stack.append(value)
        elif isinstance(cur, list):
            stack.extend(cur)
    return found


def _template_rel(raw: str) -> tuple[str, ...] | None:
    """Return path parts for a safe ``templates/<rel>`` reference, else ``None``."""
    if not raw or "\x00" in raw or ":" in raw:
        return None
    parts = tuple(p for p in raw.replace("\\", "/").split("/") if p not in ("", "."))
    if len(parts) < 2 or parts[0] != "templates" or raw.startswith(("/", "\\")):
        return None
    if any(p == ".." for p in parts):
        return None
    return parts


def _check_template_path(raw: str) -> tuple[tuple[str, ...], str]:
    """Normalize a requested template path to (parts below ``templates/``, media type); 400 if unsafe."""
    def bad(reason: str) -> DomainError:
        return DomainError(400, "INVALID_TEMPLATE_PATH", "Invalid template path", field="template_path", reason=reason)

    # ':' covers Windows drive prefixes and NTFS alternate data streams.
    if not raw or raw.startswith("/") or ".." in raw or any(ch in raw for ch in "\x00\\:"):
        raise bad("path must be relative to the templates directory")
    parts = tuple(raw.split("/"))
    # Windows strips trailing dots/spaces, so such segments (including ".") would alias another path.
    if any(not part or part.endswith((".", " ")) for part in parts):
        raise bad("path contains an empty or ambiguous segment")
    if parts[0] == "templates":
        parts = parts[1:]
    media_type = TEMPLATE_MEDIA_TYPES.get(os.path.splitext(parts[-1])[1].lower()) if parts else None
    if media_type is None:
        raise bad("only .png, .jpg, .jpeg and .webp templates are supported")
    return parts, media_type


def _read_template(root: Path, parts: tuple[str, ...]) -> bytes:
    """Read ``root/templates/<parts>``, refusing links at every level and anything resolving outside."""
    missing = DomainError(404, "TEMPLATE_NOT_FOUND", "Template not found")
    too_large = DomainError(413, "TEMPLATE_TOO_LARGE", "Template file exceeds 32 MiB")
    templates_dir = root / "templates"
    path = templates_dir
    try:
        st = path.lstat()
        for name in parts:
            if _is_link(st) or not stat.S_ISDIR(st.st_mode):
                raise missing
            path = path / name
            st = path.lstat()
        if _is_link(st) or not stat.S_ISREG(st.st_mode):
            raise missing
        path.resolve(strict=True).relative_to(templates_dir.resolve(strict=True))
        if st.st_size > MAX_TEMPLATE_BYTES:
            raise too_large
        with path.open("rb") as fh:
            data = fh.read(MAX_TEMPLATE_BYTES + 1)  # bounded even if the file grows after lstat
    except (OSError, ValueError):  # missing, unreadable, un-representable name, or outside templates/
        raise missing from None
    if len(data) > MAX_TEMPLATE_BYTES:
        raise too_large
    return data


def _copy_template(shared_root: Path, target_root: Path, parts: tuple[str, ...], overwrite: bool) -> str:
    """Copy ``shared_root/<parts>`` to ``target_root/<parts>``. Returns 'imported'/'skipped'; raises ValueError."""
    src_dir = shared_root
    for name in parts[:-1]:
        src_dir = src_dir / name
        st = _lstat_or_none(src_dir)
        if st is None or _is_link(st) or not stat.S_ISDIR(st.st_mode):
            raise ValueError("source template directory missing or not a regular directory")
    src = src_dir / parts[-1]
    st = _lstat_or_none(src)
    if st is None or _is_link(st) or not stat.S_ISREG(st.st_mode):
        raise ValueError("source template missing or not a regular file")
    if st.st_size > MAX_TEMPLATE_BYTES:
        raise ValueError("source template too large")
    try:
        src.resolve().relative_to((shared_root / "templates").resolve())
    except ValueError:
        raise ValueError("source template escapes shared templates directory") from None

    dst_dir = target_root
    for name in parts[:-1]:
        dst_dir = dst_dir / name
        dst_dir.mkdir(exist_ok=True)
        dst_st = dst_dir.lstat()
        if _is_link(dst_st) or not stat.S_ISDIR(dst_st.st_mode):
            raise ValueError("target template directory is not a regular directory")
    dst = dst_dir / parts[-1]
    dst_st = _lstat_or_none(dst)
    if dst_st is not None:
        if _is_link(dst_st) or not stat.S_ISREG(dst_st.st_mode):
            raise ValueError("target template exists and is not a regular file")
        if not overwrite:
            return "skipped"
    _atomic_write(dst_dir, dst, src.read_bytes())
    return "imported"


@router.get("")
def list_scenarios(project_slug: str | None = None) -> dict[str, Any]:
    root = _resolve_scenarios_dir(project_slug)
    items: list[dict[str, Any]] = []
    if root.is_dir():
        for entry in sorted(os.listdir(root)):
            if not FILENAME_RE.fullmatch(entry):
                continue
            try:
                d = _detail(root, entry)
            except DomainError:
                continue  # symlink / non-regular / oversized: skip
            s = d["parsed_summary"]
            items.append({
                "filename": entry,
                "format": d["format"],
                "name": s["name"] if s else None,
                "state_count": s["states"] if s else None,
                "app_id": s["app_id"] if s else None,
                "devices": s["devices"] if s else [],
                "step_count": s["steps"] if s else None,
                "valid": d["valid"],
                "error": d["error"],
                "updated_at": d["updated_at"],
                "size_bytes": len(d["content"].encode("utf-8")),
            })
    return {"items": items}


@router.post("/validate")
def validate_scenario(body: ValidateRequest, project_slug: str | None = None) -> dict[str, Any]:
    root = _resolve_scenarios_dir(_pick_slug(project_slug, body.project_slug))
    try:
        _, summary = _parse(body.format, body.content, base_dir=root)
    except ValueError as exc:
        return {"valid": False, "error": str(exc), "summary": None}
    return {"valid": True, "error": None, "summary": summary}


@router.post("/crop-template")
def crop_template(body: CropTemplateRequest, project_slug: str | None = None) -> dict[str, Any]:
    slug = _pick_slug(project_slug, body.project_slug)
    try:
        region = Region(x=body.region.x, y=body.region.y, width=body.region.width, height=body.region.height)
    except ScenarioConfigError as exc:
        raise DomainError(400, "INVALID_REGION", str(exc), field="region", reason=str(exc)) from None
    # Legacy (no slug) keeps passing the shared root unchanged; a project slug gets its own namespace.
    root = _resolve_scenarios_dir(slug, create=True) if slug else scenarios_root()
    return qa_runner.crop_template_from_device(body.serial, body.name, region, scenarios_root=root)


@router.post("/import-shared")
def import_shared(body: ImportSharedRequest) -> dict[str, Any]:
    """Copy scenarios (and their local ``templates/`` files) from the shared root into a project namespace."""
    try:
        slug = runtime_paths.validate_project_slug(body.project_slug)
    except ValueError as exc:
        raise _invalid_slug(str(exc)) from None
    if slug is None:
        raise _invalid_slug("project_slug is required")

    shared_root = _root_checked()
    imported: list[str] = []
    skipped: list[str] = []
    errors: list[dict[str, str]] = []

    candidates: list[str] = []
    if body.filenames is not None:
        for name in dict.fromkeys(body.filenames):  # de-duplicate, keep order
            try:
                candidates.append(_check_filename(name))
            except DomainError:
                errors.append({"filename": name, "reason": "invalid filename"})
    elif shared_root.is_dir():
        for entry in sorted(os.listdir(shared_root)):
            if not FILENAME_RE.fullmatch(entry):
                continue
            st = _lstat_or_none(shared_root / entry)
            if st is not None and not _is_link(st) and stat.S_ISREG(st.st_mode):
                candidates.append(entry)

    if not candidates:
        return {"project_slug": slug, "imported": imported, "skipped": skipped, "errors": errors}

    target_root = _resolve_scenarios_dir(slug, create=True)
    for filename in candidates:
        src = shared_root / filename
        st = _lstat_or_none(src)
        if st is None or _is_link(st) or not stat.S_ISREG(st.st_mode):
            errors.append({"filename": filename, "reason": "source not found or not a regular file"})
            continue
        if st.st_size > MAX_BYTES:
            errors.append({"filename": filename, "reason": "source exceeds 1 MiB"})
            continue
        data = src.read_bytes()
        try:
            content = data.decode("utf-8")
        except UnicodeDecodeError:
            errors.append({"filename": filename, "reason": "source is not valid UTF-8"})
            continue

        dst = target_root / filename
        dst_st = _lstat_or_none(dst)
        if dst_st is not None:
            if _is_link(dst_st) or not stat.S_ISREG(dst_st.st_mode):
                errors.append({"filename": filename, "reason": "target exists and is not a regular file"})
                continue
            if not body.overwrite:
                skipped.append(filename)
                continue
        _atomic_write(target_root, dst, data)
        imported.append(filename)

        try:
            template_refs = _iter_template_paths(_load(_format_of(filename), content))
        except ValueError:
            template_refs = []  # unparseable scenario: copied as-is, no template discovery
        for raw in dict.fromkeys(template_refs):
            parts = _template_rel(raw)
            if parts is None:
                continue  # not a local templates/<rel> reference
            try:
                _copy_template(shared_root, target_root, parts, body.overwrite)
            except (ValueError, OSError) as exc:
                errors.append({"filename": "/".join(parts), "reason": str(exc) if isinstance(exc, ValueError) else "template copy failed"})
    return {"project_slug": slug, "imported": imported, "skipped": skipped, "errors": errors}


# Must stay registered before the catch-all "/{filename}" routes below.
@router.get(
    "/templates/{template_path:path}",
    response_class=Response,
    responses={200: {
        "content": {media_type: {} for media_type in dict.fromkeys(TEMPLATE_MEDIA_TYPES.values())},
        "description": "Template image bytes",
    }},
)
def get_template(template_path: str, project_slug: str | None = None) -> Response:
    """Read-only template image preview, scoped to the shared or the project's own ``templates/`` directory."""
    parts, media_type = _check_template_path(template_path)
    data = _read_template(_resolve_scenarios_dir(project_slug), parts)
    return Response(
        content=data,
        media_type=media_type,
        headers={"Cache-Control": "private, max-age=60", "X-Content-Type-Options": "nosniff"},
    )


@router.get("/{filename}")
def get_scenario(filename: str, project_slug: str | None = None) -> dict[str, Any]:
    _check_filename(filename)
    return _detail(_resolve_scenarios_dir(project_slug), filename)


@router.put("/{filename}")
def put_scenario(filename: str, body: SaveRequest, project_slug: str | None = None) -> dict[str, Any]:
    _check_filename(filename)
    root = _resolve_scenarios_dir(project_slug)
    try:
        _parse(_format_of(filename), body.content, base_dir=root)
    except ValueError as exc:
        raise DomainError(422, "INVALID_SCENARIO", "Scenario validation failed", field="content", reason=str(exc)) from None
    root = _resolve_scenarios_dir(project_slug, create=True)
    target = root / filename
    if target.exists() or target.is_symlink():
        st = target.lstat()
        if _is_link(st) or not stat.S_ISREG(st.st_mode):
            raise _bad_filename()
    _atomic_write(root, target, body.content.encode("utf-8"))
    return _detail(root, filename)
