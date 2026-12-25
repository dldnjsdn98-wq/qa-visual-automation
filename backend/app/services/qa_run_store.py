"""File-based storage layer for QA runs, recordings, artifacts, scenarios, and baseline locking.

Extracted from ``backend.app.services.qa_runner`` so peer services (``qa_job_manager``,
``storage_maintenance``, ``html_report``, ``qa_db_bridge``, ``recorder``) consume a clean, public
storage contract instead of reaching into ``qa_runner`` private helpers.
"""
from __future__ import annotations

import json
import os
import re
import stat
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from agent.visual_automation.core.errors import ScenarioConfigError
from agent.visual_automation.core.models import ScenarioSpec
from agent.visual_automation.execution.scenario_loader import load_scenario
from backend.app import runtime_paths
from backend.app.errors import DomainError

SUPPORTED_PLATFORMS = ("android", "ios")
DEFAULT_PLATFORM = "android"

RUN_ID_RE = re.compile(r"^[0-9a-f]{32}$")
ARTIFACT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}\.(png|webp)$")
SCENARIO_FILENAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}\.(yaml|yml|json)$")
MAX_REPORT_BYTES = 32 * 1024 * 1024
_REPARSE = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)

BASELINE_LOCK = threading.Lock()
CLEANUP_IN_PROGRESS: set[str] = set()


# ---------------------------------------------------------------------------
# Time / slug / platform / id validation
# ---------------------------------------------------------------------------

def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def invalid_slug_error(exc: Exception | str) -> DomainError:
    return DomainError(400, "INVALID_PROJECT_SLUG", "Invalid project slug", field="project_slug", reason=str(exc))


def normalize_project_slug(project_slug: str | None) -> str | None:
    """Validated slug, or ``None`` (legacy shared namespace) for ``None``/``""``."""
    try:
        return runtime_paths.validate_project_slug(project_slug)
    except ValueError as exc:
        raise invalid_slug_error(exc) from None


def validate_run_platform(platform: str | None) -> str:
    if platform is None:
        return DEFAULT_PLATFORM
    if not isinstance(platform, str) or platform not in SUPPORTED_PLATFORMS:
        message = f"Unsupported platform: {platform!r}"
        raise DomainError(400, "INVALID_REQUEST", message, field="platform", reason=message)
    return platform


def check_run_id(run_id: str) -> str:
    if not isinstance(run_id, str) or not RUN_ID_RE.fullmatch(run_id):
        raise DomainError(400, "INVALID_RUN_ID", "Invalid run id", field="run_id", reason="must be 32 lowercase hex chars")
    return run_id


# ---------------------------------------------------------------------------
# Safe filesystem primitives (no symlink / reparse traversal, atomic writes)
# ---------------------------------------------------------------------------

def is_link(st: os.stat_result) -> bool:
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_file_attributes", 0) & _REPARSE)


def checked_dir(path: Path, *, create: bool, code: str) -> Path:
    if create:
        path.mkdir(parents=True, exist_ok=True)
    if path.exists() or path.is_symlink():
        st = path.lstat()
        if is_link(st) or not stat.S_ISDIR(st.st_mode):
            raise DomainError(503, code, f"Storage directory is not usable: {path.name}")
    return path


def regular_file(path: Path) -> os.stat_result | None:
    try:
        st = path.lstat()
    except (FileNotFoundError, NotADirectoryError):
        return None
    if is_link(st) or not stat.S_ISREG(st.st_mode):
        return None
    return st


def atomic_write(path: Path, data: bytes) -> None:
    if path.is_symlink():
        raise DomainError(409, "ARTIFACT_PATH_INVALID", "Refusing to overwrite a symlink")
    tmp = path.parent / f".{uuid.uuid4().hex}.tmp"
    try:
        with open(tmp, "xb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass


# ---------------------------------------------------------------------------
# Namespace root resolution
# ---------------------------------------------------------------------------

def resolve_slug_root(base_root: str | Path, project_slug: str | None, *, create: bool = False) -> Path:
    """``base_root`` unchanged without a slug, else the isolated ``base_root/projects/<slug>``."""
    slug = normalize_project_slug(project_slug)
    if slug is None:
        return Path(base_root)
    try:
        return runtime_paths.resolve_project_namespace(Path(base_root), slug, create=create)
    except ValueError as exc:
        raise invalid_slug_error(exc) from None


def default_runs_root(project_slug: str | None = None) -> Path:
    slug = normalize_project_slug(project_slug)
    if slug is None:
        return runtime_paths.resolve_qa_runs_root()
    try:
        return runtime_paths.resolve_qa_runs_root(project_slug=slug)
    except ValueError as exc:
        raise invalid_slug_error(exc) from None


def default_scenarios_root(project_slug: str | None = None) -> Path:
    slug = normalize_project_slug(project_slug)
    if slug is None:
        return runtime_paths.resolve_scenarios_root()
    try:
        return runtime_paths.resolve_scenarios_root(project_slug=slug)
    except ValueError as exc:
        raise invalid_slug_error(exc) from None


def default_recordings_root(project_slug: str | None = None) -> Path:
    slug = normalize_project_slug(project_slug)
    if slug is None:
        return runtime_paths.resolve_recordings_root()
    try:
        return runtime_paths.resolve_recordings_root(project_slug=slug)
    except ValueError as exc:
        raise invalid_slug_error(exc) from None


def root_for(
    explicit: str | Path | None,
    project_slug: str | None,
    *,
    kind: str,
    create: bool,
) -> Path:
    """Explicit root wins; otherwise the (optionally project-namespaced) default root."""
    if explicit:
        path = Path(explicit)
        return checked_dir(path, create=True, code=f"{kind}_ROOT_INVALID") if create else path
    if kind == "QA_RUNS":
        base_fn, default_fn = runtime_paths.resolve_qa_runs_root, default_runs_root
    elif kind == "RECORDINGS":
        base_fn, default_fn = runtime_paths.resolve_recordings_root, default_recordings_root
    else:
        base_fn, default_fn = runtime_paths.resolve_scenarios_root, default_scenarios_root
    if not create or normalize_project_slug(project_slug) is None:
        path = default_fn(project_slug)
        return checked_dir(path, create=True, code=f"{kind}_ROOT_INVALID") if create else path
    base = checked_dir(base_fn(), create=True, code=f"{kind}_ROOT_INVALID")
    return checked_dir(resolve_slug_root(base, project_slug, create=True), create=False, code=f"{kind}_ROOT_INVALID")


# ---------------------------------------------------------------------------
# Report / artifact / scenario repository operations
# ---------------------------------------------------------------------------

def read_report(run_dir: Path) -> dict[str, Any] | None:
    try:
        st = run_dir.lstat()
    except FileNotFoundError:
        return None
    if is_link(st) or not stat.S_ISDIR(st.st_mode):
        return None
    path = run_dir / "report.json"
    fst = regular_file(path)
    if fst is None or fst.st_size > MAX_REPORT_BYTES:
        return None
    try:
        data = json.loads(path.read_bytes().decode("utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def write_report(run_dir: Path, report: dict[str, Any]) -> None:
    atomic_write(run_dir / "report.json", json.dumps(report, ensure_ascii=False, indent=2).encode("utf-8"))


def read_artifact(run_dir: Path, filename: Any) -> bytes | None:
    if not isinstance(filename, str) or ".." in filename or not ARTIFACT_RE.fullmatch(filename):
        return None
    path = run_dir / filename
    if regular_file(path) is None:
        return None
    return path.read_bytes()


def report_platform(report: dict[str, Any]) -> str:
    """Report platform; legacy reports without a (valid) platform are Android."""
    value = report.get("platform")
    return value if isinstance(value, str) and value in SUPPORTED_PLATFORMS else DEFAULT_PLATFORM


def report_screen_size(report: dict[str, Any]) -> dict[str, int] | None:
    size = report.get("screen_size")
    if not isinstance(size, dict):
        return None
    w, h = size.get("width"), size.get("height")
    if type(w) is int and type(h) is int and w > 0 and h > 0:
        return {"width": w, "height": h}
    return None


def is_pinned(report: dict[str, Any]) -> bool:
    return report.get("pinned") is True


def is_saved_baseline(report: dict[str, Any]) -> bool:
    summary = report.get("summary") if isinstance(report.get("summary"), dict) else {}
    return report.get("mode") == "baseline" and summary.get("status") == "BASELINE_SAVED"


def baseline_key(scenario_filename: Any, platform: str) -> str:
    return f"{scenario_filename}::{platform}"


def iter_reports(root: Path) -> list[dict[str, Any]]:
    if not root.is_dir() or root.is_symlink():
        return []
    reports = []
    for entry in os.listdir(root):
        if not RUN_ID_RE.fullmatch(entry):
            continue
        report = read_report(root / entry)
        if report is not None and report.get("run_id") == entry:
            reports.append(report)
    reports.sort(key=lambda r: str(r.get("created_at") or ""), reverse=True)
    return reports


def load_run(root: Path, run_id: str) -> dict[str, Any]:
    report = read_report(root / run_id)
    if report is None or report.get("run_id") != run_id:
        raise DomainError(404, "RESOURCE_NOT_FOUND", "Resource not found")
    return report


def resolve_scenario(scenario_filename: str, scenarios_root: Path) -> tuple[Path, ScenarioSpec]:
    if (
        not isinstance(scenario_filename, str)
        or "\x00" in scenario_filename
        or ".." in scenario_filename
        or "/" in scenario_filename
        or "\\" in scenario_filename
        or not SCENARIO_FILENAME_RE.fullmatch(scenario_filename)
    ):
        raise DomainError(400, "INVALID_FILENAME", "Invalid scenario filename", field="scenario_filename", reason="invalid filename")
    root = checked_dir(scenarios_root, create=False, code="SCENARIOS_ROOT_INVALID")
    path = root / scenario_filename
    if regular_file(path) is None:
        raise DomainError(404, "RESOURCE_NOT_FOUND", "Scenario not found")
    try:
        spec = load_scenario(path)
    except ScenarioConfigError as exc:
        raise DomainError(422, "INVALID_SCENARIO", "Scenario validation failed", field="scenario_filename", reason=str(exc)) from None
    return path, spec
