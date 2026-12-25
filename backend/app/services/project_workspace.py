"""Multi-project workspace isolation and per-project profile storage (M1-1a).

A project slug selects an isolated workspace under ``projects_base_dir()``:
``<base>/<slug>/{scenarios,qa_runs,recordings}`` plus ``profile.json``.
No slug keeps the legacy/global roots from ``runtime_paths`` unchanged.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import re
import tempfile
from typing import Any, Mapping

from backend.app import runtime_paths
from backend.app.errors import DomainError
from backend.app.services.device_manager import PACKAGE_RE

PROJECT_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
IOS_BUNDLE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.-]{1,254}$")
OCR_LANG_RE = re.compile(r"^[A-Za-z]{2,3}([-_][A-Za-z0-9]{2,8})?$")
PLATFORMS = ("android", "ios", "both")
PROFILE_FILENAME = "profile.json"
_MAX_PROFILE_BYTES = 64 * 1024
_PROFILE_FIELDS = (
    "platform", "android_package", "ios_bundle_id", "app_artifact_path",
    "default_ocr_language", "reference_resolution", "visual_threshold", "notes",
)


@dataclass(frozen=True)
class ProjectRoots:
    project_slug: str | None
    scenarios_root: Path
    qa_runs_root: Path
    recordings_root: Path
    profile_path: Path | None


def _invalid(field: str, reason: str, code: str = "VALIDATION_ERROR", message: str = "Invalid project profile") -> DomainError:
    return DomainError(400, code, message, field=field, reason=reason)


def validate_project_slug(project_slug: Any) -> str:
    if not isinstance(project_slug, str) or "\x00" in project_slug or not PROJECT_SLUG_RE.fullmatch(project_slug):
        raise _invalid("project_slug", "must match ^[a-z0-9][a-z0-9_-]{0,63}$", "INVALID_PROJECT_SLUG", "Invalid project slug")
    return project_slug


def projects_base_dir(env: Mapping[str, str] | None = None) -> Path:
    e = os.environ if env is None else env
    configured = e.get("QA_PROJECTS_ROOT")
    if configured:
        if "\x00" in configured:
            raise ValueError("QA_PROJECTS_ROOT must not contain NUL bytes")
        return Path(configured)
    if runtime_paths.is_managed_app_mode(e):
        return runtime_paths.default_app_data_dir(e) / "projects"
    return runtime_paths.REPO_ROOT / "storage" / "projects"


def _reject_link(path: Path, field: str) -> None:
    if runtime_paths.is_link_or_reparse(path):
        raise _invalid(field, "symlink or reparse point is not allowed", "INVALID_PROJECT_SLUG", "Invalid project workspace path")


def _project_dir(project_slug: str, env: Mapping[str, str] | None) -> Path:
    slug = validate_project_slug(project_slug)
    base = projects_base_dir(env)
    _reject_link(base, "projects_root")
    project_dir = base / slug
    _reject_link(project_dir, "project_slug")
    return project_dir


def resolve_project_roots(project_slug: str | None = None, *, env: Mapping[str, str] | None = None, create: bool = False) -> ProjectRoots:
    if project_slug is None or project_slug == "":
        return ProjectRoots(
            None,
            runtime_paths.resolve_scenarios_root(env),
            runtime_paths.resolve_qa_runs_root(env),
            runtime_paths.resolve_recordings_root(env),
            None,
        )
    project_dir = _project_dir(project_slug, env)
    roots = ProjectRoots(
        project_slug,
        project_dir / "scenarios",
        project_dir / "qa_runs",
        project_dir / "recordings",
        project_dir / PROFILE_FILENAME,
    )
    for sub in (roots.scenarios_root, roots.qa_runs_root, roots.recordings_root):
        _reject_link(sub, "project_slug")
    if create:
        for sub in (roots.scenarios_root, roots.qa_runs_root, roots.recordings_root):
            sub.mkdir(parents=True, exist_ok=True)
        _reject_link(project_dir, "project_slug")
    return roots


def default_profile(project_slug: str) -> dict[str, Any]:
    return {
        "project_slug": project_slug,
        "platform": "android",
        "android_package": None,
        "ios_bundle_id": None,
        "app_artifact_path": None,
        "default_ocr_language": "ko",
        "reference_resolution": None,
        "visual_threshold": 0.98,
        "notes": None,
        "updated_at": None,
        "exists": False,
    }


def _opt_str(value: Any, field: str) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise _invalid(field, "must be a string or null")
    if "\x00" in value:
        raise _invalid(field, "must not contain NUL")
    value = value.strip()
    return value or None


def validate_profile_fields(payload: Mapping[str, Any]) -> dict[str, Any]:
    """Validate known profile fields; unknown keys are ignored."""
    out: dict[str, Any] = {}
    if "platform" in payload:
        if payload["platform"] not in PLATFORMS:
            raise _invalid("platform", "must be one of android, ios, both")
        out["platform"] = payload["platform"]
    if "android_package" in payload:
        pkg = _opt_str(payload["android_package"], "android_package")
        if pkg is not None and (len(pkg) > 255 or not PACKAGE_RE.fullmatch(pkg)):
            raise _invalid("android_package", "invalid Android package name")
        out["android_package"] = pkg
    if "ios_bundle_id" in payload:
        bid = _opt_str(payload["ios_bundle_id"], "ios_bundle_id")
        if bid is not None and (not IOS_BUNDLE_RE.fullmatch(bid) or "." not in bid or ".." in bid or bid.endswith(".")):
            raise _invalid("ios_bundle_id", "invalid iOS bundle identifier")
        out["ios_bundle_id"] = bid
    if "app_artifact_path" in payload:
        art = _opt_str(payload["app_artifact_path"], "app_artifact_path")
        if art is not None and (len(art) > 512 or ".." in art):
            raise _invalid("app_artifact_path", "max 512 chars and must not contain '..'")
        out["app_artifact_path"] = art
    if "default_ocr_language" in payload:
        lang = payload["default_ocr_language"]
        if not isinstance(lang, str) or not OCR_LANG_RE.fullmatch(lang):
            raise _invalid("default_ocr_language", "invalid language tag")
        out["default_ocr_language"] = lang
    if "reference_resolution" in payload:
        res = payload["reference_resolution"]
        if res is not None:
            if not isinstance(res, Mapping) or set(res.keys()) != {"width", "height"}:
                raise _invalid("reference_resolution", "must be {width, height}")
            clean = {}
            for key in ("width", "height"):
                v = res[key]
                if isinstance(v, bool) or not isinstance(v, int) or not 1 <= v <= 100000:
                    raise _invalid("reference_resolution", f"{key} must be an integer in 1..100000")
                clean[key] = v
            res = clean
        out["reference_resolution"] = res
    if "visual_threshold" in payload:
        th = payload["visual_threshold"]
        if isinstance(th, bool) or not isinstance(th, (int, float)) or not math.isfinite(th) or not 0.0 <= th <= 1.0:
            raise _invalid("visual_threshold", "must be a finite number in 0.0..1.0")
        out["visual_threshold"] = float(th)
    if "notes" in payload:
        notes = payload["notes"]
        if notes is not None and (not isinstance(notes, str) or len(notes) > 1000 or "\x00" in notes):
            raise _invalid("notes", "must be a string up to 1000 chars")
        out["notes"] = notes
    return out


def _read_profile_file(path: Path) -> dict[str, Any] | None:
    if not path.exists() and not runtime_paths.is_link_or_reparse(path):
        return None
    if not runtime_paths._is_regular_file(path):
        raise _invalid("project_slug", "profile.json is not a regular file", "INVALID_PROJECT_SLUG", "Invalid project workspace path")
    if path.stat().st_size > _MAX_PROFILE_BYTES:
        raise DomainError(500, "PROFILE_CORRUPT", "Project profile is too large")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise DomainError(500, "PROFILE_CORRUPT", "Project profile could not be read") from exc
    if not isinstance(data, dict):
        raise DomainError(500, "PROFILE_CORRUPT", "Project profile must be a JSON object")
    return data


def get_project_profile(project_slug: str, *, env: Mapping[str, str] | None = None) -> dict[str, Any]:
    roots = resolve_project_roots(validate_project_slug(project_slug), env=env)
    profile = default_profile(project_slug)
    stored = _read_profile_file(roots.profile_path)
    if stored is None:
        return profile
    try:
        profile.update(validate_profile_fields(stored))
    except DomainError as exc:
        raise DomainError(500, "PROFILE_CORRUPT", "Project profile contains invalid values") from exc
    updated = stored.get("updated_at")
    profile["updated_at"] = updated if isinstance(updated, str) else None
    profile["exists"] = True
    return profile


def save_project_profile(project_slug: str, payload: Mapping[str, Any], *, env: Mapping[str, str] | None = None) -> dict[str, Any]:
    validate_project_slug(project_slug)
    fields = validate_profile_fields(payload)
    current = get_project_profile(project_slug, env=env)
    roots = resolve_project_roots(project_slug, env=env, create=True)
    path = roots.profile_path
    if runtime_paths.is_link_or_reparse(path):
        raise _invalid("project_slug", "profile.json must not be a symlink", "INVALID_PROJECT_SLUG", "Invalid project workspace path")
    merged = {k: current[k] for k in ("project_slug", *_PROFILE_FIELDS)}
    merged.update(fields)
    merged["project_slug"] = project_slug
    merged["updated_at"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    data = json.dumps(merged, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8")
    fd, tmp_name = tempfile.mkstemp(prefix=".profile-", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, path)
    except BaseException:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)  # clean up our own temp file only
        raise
    return {**merged, "exists": True}


def list_project_profiles(*, env: Mapping[str, str] | None = None) -> list[dict[str, Any]]:
    base = projects_base_dir(env)
    if runtime_paths.is_link_or_reparse(base) or not runtime_paths._is_regular_dir(base):
        return []
    items: list[dict[str, Any]] = []
    for child in sorted(base.iterdir(), key=lambda p: p.name):
        if not PROJECT_SLUG_RE.fullmatch(child.name) or not runtime_paths._is_regular_dir(child):
            continue
        try:
            items.append(get_project_profile(child.name, env=env))
        except DomainError:
            continue
    return items
