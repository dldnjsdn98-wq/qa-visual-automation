"""Single source of truth for local runtime/data paths (M5 Local All-in-One App).

Two modes:
  * development (default): data lives under the repository (``storage/``,
    ``scenarios/``) and the legacy OCR cache under ``.pytest_cache`` may be
    auto-detected.
  * managed (``QA_APP_DATA_DIR`` / ``QA_MANAGED_RUNTIME=1`` / ``QA_BUNDLE_ROOT``):
    persistent per-user data lives under the OS app-data directory and bundled
    runtimes under ``QA_BUNDLE_ROOT``.

Every resolver accepts an optional ``env`` mapping (defaults to ``os.environ``)
so callers and tests can resolve paths without mutating process state.
Auto-detected candidates must be regular (non-symlink, non-reparse-point)
files/directories; explicit env values always win over auto-detection.
"""
from __future__ import annotations

from datetime import datetime, timezone
import glob
import os
from pathlib import Path
import re
import shutil
import stat
import sys
from typing import Any, Callable, Mapping

from backend.app.errors import DomainError

REPO_ROOT = Path(__file__).resolve().parents[2]
APP_DIR_NAME_WINDOWS_MAC = "QAVisualAutomation"
APP_DIR_NAME_LINUX = "qa-visual-automation"
_REPARSE = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)

PYTHON_VENV_NOTE = (
    "Python virtual environments are not relocatable (pyvenv.cfg and launcher scripts embed "
    "absolute paths), so the legacy OCR venv was NOT copied. An existing QA_OCR_PYTHON setting "
    "is preserved; the legacy venv continues to be auto-detected until a bundled/app-data OCR "
    "venv is provisioned."
)


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def _env(env: Mapping[str, str] | None) -> Mapping[str, str]:
    return os.environ if env is None else env


def _get(env: Mapping[str, str], key: str) -> str | None:
    """Return a non-empty env value, rejecting NUL bytes."""
    value = env.get(key)
    if not value:
        return None
    if "\x00" in value:
        raise ValueError(f"{key} must not contain NUL bytes")
    return value


def _lstat(path: Path) -> os.stat_result | None:
    try:
        return os.lstat(path)
    except (OSError, ValueError):
        return None


def _is_link_st(st: Any) -> bool:
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_file_attributes", 0) & _REPARSE)


def is_link_or_reparse(path: Path) -> bool:
    st = _lstat(path)
    return st is not None and _is_link_st(st)


def _is_regular_file(path: Path) -> bool:
    st = _lstat(path)
    return st is not None and not _is_link_st(st) and stat.S_ISREG(st.st_mode)


def _is_regular_dir(path: Path) -> bool:
    st = _lstat(path)
    return st is not None and not _is_link_st(st) and stat.S_ISDIR(st.st_mode)


def _exe(name: str) -> str:
    return f"{name}.exe" if os.name == "nt" else name


def _venv_python(venv: Path) -> Path:
    return venv / "Scripts" / "python.exe" if os.name == "nt" else venv / "bin" / "python"


# ---------------------------------------------------------------------------
# mode & roots
# ---------------------------------------------------------------------------

def default_app_data_dir(env: Mapping[str, str] | None = None) -> Path:
    e = _env(env)
    configured = _get(e, "QA_APP_DATA_DIR")
    if configured:
        return Path(configured)
    if os.name == "nt":
        base = e.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local")
        return Path(base) / APP_DIR_NAME_WINDOWS_MAC
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / APP_DIR_NAME_WINDOWS_MAC
    base = e.get("XDG_DATA_HOME") or (Path.home() / ".local" / "share")
    return Path(base) / APP_DIR_NAME_LINUX


def is_managed_app_mode(env: Mapping[str, str] | None = None) -> bool:
    e = _env(env)
    return bool(e.get("QA_APP_DATA_DIR")) or e.get("QA_MANAGED_RUNTIME") == "1" or bool(e.get("QA_BUNDLE_ROOT"))


def bundle_root(env: Mapping[str, str] | None = None) -> Path | None:
    configured = _get(_env(env), "QA_BUNDLE_ROOT")
    return Path(configured) if configured else None


def _data_root_or_repo(env: Mapping[str, str] | None, key: str, *parts: str) -> Path:
    e = _env(env)
    configured = _get(e, key)
    if configured:
        return Path(configured)
    if is_managed_app_mode(e):
        return default_app_data_dir(e).joinpath(*parts)
    return REPO_ROOT.joinpath(*parts)


def resolve_storage_root(env: Mapping[str, str] | None = None) -> Path:
    return _data_root_or_repo(env, "STORAGE_ROOT", "storage", "local")


# ---------------------------------------------------------------------------
# project namespaces
# ---------------------------------------------------------------------------

PROJECT_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
_INVALID_SLUG_MESSAGE = "Invalid project_slug: must match ^[a-z0-9][a-z0-9_-]{0,63}$"


def validate_project_slug(project_slug: str | None) -> str | None:
    """Return a validated slug, or ``None`` for the legacy (shared) namespace."""
    if project_slug is None or project_slug == "":
        return None
    if not isinstance(project_slug, str) or "\x00" in project_slug or not PROJECT_SLUG_RE.fullmatch(project_slug):
        raise ValueError(_INVALID_SLUG_MESSAGE)
    return project_slug


def resolve_project_namespace(base_root: Path, project_slug: str | None = None, *, create: bool = False) -> Path:
    """Return ``base_root/projects/<slug>``, or ``base_root`` unchanged when no slug is given.

    Rejects symlink/reparse-point components on the namespace path and verifies
    the resolved target stays inside ``base_root``.
    """
    slug = validate_project_slug(project_slug)
    if slug is None:
        return base_root
    projects_dir = base_root / "projects"
    target = projects_dir / slug
    for part in (base_root, projects_dir, target):
        if is_link_or_reparse(part):
            raise ValueError(f"Project namespace path contains a symlink/reparse point: {part.name or part}")
    try:
        target.resolve().relative_to(base_root.resolve())
    except ValueError:
        raise ValueError("Project namespace escapes its base root") from None
    if create:
        target.mkdir(parents=True, exist_ok=True)
        if is_link_or_reparse(projects_dir) or is_link_or_reparse(target) or not _is_regular_dir(target):
            raise ValueError("Project namespace path is not a regular directory")
    return target


def resolve_scenarios_root(env: Mapping[str, str] | None = None, project_slug: str | None = None) -> Path:
    base = _data_root_or_repo(env, "QA_SCENARIOS_ROOT", "scenarios")
    return resolve_project_namespace(base, project_slug) if project_slug else base


def resolve_qa_runs_root(env: Mapping[str, str] | None = None, project_slug: str | None = None) -> Path:
    base = _data_root_or_repo(env, "QA_RUNS_ROOT", "storage", "qa_runs")
    return resolve_project_namespace(base, project_slug) if project_slug else base


def resolve_recordings_root(env: Mapping[str, str] | None = None, project_slug: str | None = None) -> Path:
    base = _data_root_or_repo(env, "QA_RECORDINGS_ROOT", "storage", "recordings")
    return resolve_project_namespace(base, project_slug) if project_slug else base


# ---------------------------------------------------------------------------
# PostgreSQL
# ---------------------------------------------------------------------------

def pg_data_dir(env: Mapping[str, str] | None = None) -> Path:
    e = _env(env)
    configured = _get(e, "QA_PG_DATA_DIR")
    return Path(configured) if configured else default_app_data_dir(e) / "pgdata"


def pg_password_file(env: Mapping[str, str] | None = None) -> Path:
    e = _env(env)
    configured = _get(e, "QA_DB_PASSWORD_FILE")
    return Path(configured) if configured else default_app_data_dir(e) / "secrets" / "pg_password"


def _valid_pg_bin(directory: Path) -> bool:
    return (
        _is_regular_dir(directory)
        and _is_regular_file(directory / _exe("initdb"))
        and _is_regular_file(directory / _exe("pg_ctl"))
    )


def resolve_pg_bin_dir(env: Mapping[str, str] | None = None) -> Path | None:
    e = _env(env)
    candidates: list[Path] = []
    configured = _get(e, "QA_PG_BIN_DIR")
    if configured:
        candidates.append(Path(configured))
    bundle = bundle_root(e)
    if bundle is not None:
        candidates.append(bundle / "runtime" / "postgres" / "bin")
    candidates.append(default_app_data_dir(e) / "runtime" / "postgres" / "bin")
    candidates.append(REPO_ROOT / "desktop" / "resources" / "postgres" / "bin")
    found = shutil.which("initdb")
    if found:
        candidates.append(Path(found).parent)
    for candidate in candidates:
        if _valid_pg_bin(candidate):
            return candidate
    return None


# ---------------------------------------------------------------------------
# ADB runtime
# ---------------------------------------------------------------------------

def resolve_adb_path(env: Mapping[str, str] | None = None) -> Path | None:
    """Locate adb: explicit QA_ADB_PATH, bundle, app_data, PATH, then standard SDK/WinGet paths."""
    e = _env(env)
    configured = _get(e, "QA_ADB_PATH")
    if configured:
        path = Path(configured)
        return path if _is_regular_file(path) else None
    candidates: list[Path] = []
    bundle = bundle_root(e)
    if bundle is not None:
        candidates.append(bundle / "runtime" / "adb" / _exe("adb"))
    candidates.append(default_app_data_dir(e) / "runtime" / "adb" / _exe("adb"))
    found = shutil.which("adb")
    if found:
        candidates.append(Path(found))
    if os.name == "nt":
        local = _get(e, "LOCALAPPDATA")
        if local:
            pattern = os.path.join(
                local, "Microsoft", "WinGet", "Packages", "Google.PlatformTools*", "platform-tools", "adb.exe"
            )
            for match in sorted(glob.glob(pattern)):
                candidates.append(Path(match))
            candidates.append(Path(local) / "Android" / "Sdk" / "platform-tools" / "adb.exe")
    for candidate in candidates:
        if _is_regular_file(candidate):
            return candidate
    return None


# ---------------------------------------------------------------------------
# go-ios runtime (MIT, danielpaulus/go-ios)
# ---------------------------------------------------------------------------

def resolve_go_ios_path(env: Mapping[str, str] | None = None) -> Path | None:
    """Locate the go-ios ``ios`` CLI: explicit QA_GO_IOS_PATH, bundle, app_data, repo resources, PATH.

    An explicit ``QA_GO_IOS_PATH`` wins; if it is set but not a regular
    (non-symlink, non-reparse-point) file, no fallback is used.
    """
    e = _env(env)
    configured = _get(e, "QA_GO_IOS_PATH")
    if configured:
        path = Path(configured)
        return path if _is_regular_file(path) else None
    candidates: list[Path] = []
    bundle = bundle_root(e)
    if bundle is not None:
        candidates.append(bundle / "runtime" / "go-ios" / _exe("ios"))
    candidates.append(default_app_data_dir(e) / "runtime" / "go-ios" / _exe("ios"))
    candidates.append(REPO_ROOT / "desktop" / "resources" / "go-ios" / _exe("ios"))
    for name in ("ios", "go-ios"):
        found = shutil.which(name)
        if found:
            candidates.append(Path(found))
    for candidate in candidates:
        if _is_regular_file(candidate):
            return candidate
    return None


# ---------------------------------------------------------------------------
# scrcpy-server runtime (Apache-2.0, Genymobile/scrcpy)
# ---------------------------------------------------------------------------

DEFAULT_SCRCPY_SERVER_VERSION = "3.1"
SCRCPY_SETUP_COMMAND = r"powershell -ExecutionPolicy Bypass -File .\scripts\prepare-scrcpy.ps1"
_SCRCPY_VERSION_RE = re.compile(r"^\d+(\.\d+){1,2}$")


def resolve_scrcpy_server_path(env: Mapping[str, str] | None = None) -> Path | None:
    """Locate the managed ``scrcpy-server`` JAR: QA_SCRCPY_SERVER_PATH, bundle, app_data, or repo resources.

    An explicit ``QA_SCRCPY_SERVER_PATH`` wins; if set but not a regular (non-symlink) file, no fallback is used.
    System PATH lookup is intentionally omitted because an unknown system scrcpy version would mismatch
    ``resolve_scrcpy_server_version()``.
    """
    e = _env(env)
    configured = _get(e, "QA_SCRCPY_SERVER_PATH")
    if configured:
        path = Path(configured)
        return path if _is_regular_file(path) else None
    names = ("scrcpy-server", "scrcpy-server.jar")
    candidates: list[Path] = []
    bundle = bundle_root(e)
    if bundle is not None:
        for name in names:
            candidates.append(bundle / "runtime" / "scrcpy" / name)
    for name in names:
        candidates.append(default_app_data_dir(e) / "runtime" / "scrcpy" / name)
        candidates.append(REPO_ROOT / "desktop" / "resources" / "scrcpy" / name)
    for candidate in candidates:
        if _is_regular_file(candidate):
            return candidate
    return None


def resolve_scrcpy_server_version(env: Mapping[str, str] | None = None) -> str:
    e = _env(env)
    configured = _get(e, "QA_SCRCPY_SERVER_VERSION")
    if configured and _SCRCPY_VERSION_RE.fullmatch(configured):
        return configured
    return DEFAULT_SCRCPY_SERVER_VERSION


# ---------------------------------------------------------------------------
# OCR runtime
# ---------------------------------------------------------------------------

def legacy_ocr_python_path() -> Path:
    return REPO_ROOT / ".pytest_cache" / "phase3-ocr-05" / "windows-venv" / "Scripts" / "python.exe"


def legacy_ocr_model_root() -> Path:
    return REPO_ROOT / ".pytest_cache" / "phase3-ocr-05" / "model-cache" / "official_models"


def resolve_ocr_python_path(
    env: Mapping[str, str] | None = None, *, auto_detect: bool = True
) -> tuple[Path | None, str]:
    """Explicit ``QA_OCR_PYTHON`` wins; if it is set but invalid, no fallback is used."""
    e = _env(env)
    configured = _get(e, "QA_OCR_PYTHON")
    if configured:
        path = Path(configured)
        return (path, "env") if _is_regular_file(path) else (None, "missing")
    candidates: list[tuple[Path, str]] = []
    bundle = bundle_root(e)
    if bundle is not None:
        candidates.append((_venv_python(bundle / "runtime" / "ocr" / "venv"), "bundle"))
    candidates.append((_venv_python(default_app_data_dir(e) / "runtime" / "ocr" / "venv"), "app_data"))
    if auto_detect:
        candidates.append((legacy_ocr_python_path(), "legacy_cache"))
    for path, source in candidates:
        if _is_regular_file(path):
            return path, source
    return None, "missing"


def resolve_ocr_model_root_path(
    env: Mapping[str, str] | None = None, *, auto_detect: bool = True
) -> tuple[Path | None, str]:
    """Explicit ``QA_OCR_MODEL_ROOT`` wins; if it is set but invalid, no fallback is used."""
    e = _env(env)
    configured = _get(e, "QA_OCR_MODEL_ROOT")
    if configured:
        path = Path(configured)
        return (path, "env") if _is_regular_dir(path) else (None, "missing")
    candidates: list[tuple[Path, str]] = []
    bundle = bundle_root(e)
    if bundle is not None:
        candidates.append((bundle / "runtime" / "ocr" / "official_models", "bundle"))
    candidates.append((default_app_data_dir(e) / "runtime" / "ocr" / "official_models", "app_data"))
    if auto_detect:
        candidates.append((legacy_ocr_model_root(), "legacy_cache"))
    for path, source in candidates:
        if _is_regular_dir(path):
            return path, source
    return None, "missing"


def _dir_regular_stats(root: Path) -> tuple[int, int]:
    """Return ``(file_count, total_bytes)`` for regular non-link files under ``root``."""
    if not _is_regular_dir(root):
        return 0, 0
    count = 0
    total = 0
    stack: list[Path] = [root]
    while stack:
        current = stack.pop()
        try:
            with os.scandir(current) as it:
                for entry in it:
                    p = Path(entry.path)
                    st = _lstat(p)
                    if st is None or _is_link_st(st):
                        continue
                    if stat.S_ISDIR(st.st_mode):
                        stack.append(p)
                    elif stat.S_ISREG(st.st_mode):
                        count += 1
                        total += st.st_size
        except OSError:
            continue
    return count, total


def _is_within(child: Path, parent: Path) -> bool:
    try:
        child.relative_to(parent)
        return True
    except ValueError:
        return False


def migrate_legacy_ocr_cache(env: Mapping[str, str] | None = None) -> dict[str, Any]:
    """Copy (never move/delete) the legacy OCR model cache into app data."""
    e = _env(env)
    source = legacy_ocr_model_root()
    if is_link_or_reparse(source):
        raise DomainError(409, "LEGACY_OCR_CACHE_UNSAFE", "Legacy OCR model cache is a symlink/reparse point")
    if not _is_regular_dir(source):
        raise DomainError(404, "LEGACY_OCR_CACHE_NOT_FOUND", "Legacy OCR model cache not found")
    destination = default_app_data_dir(e) / "runtime" / "ocr" / "official_models"
    src_resolved, dst_resolved = source.resolve(), destination.resolve()
    if _is_within(dst_resolved, src_resolved) or _is_within(src_resolved, dst_resolved):
        raise DomainError(409, "OCR_CACHE_DESTINATION_INVALID", "Destination overlaps the legacy OCR cache")

    # Refuse link components on the destination path that we would write through.
    for part in (destination, *destination.parents):
        if is_link_or_reparse(part) and _is_within(part, default_app_data_dir(e)):
            raise DomainError(409, "OCR_CACHE_DESTINATION_INVALID", "Destination contains a symlink/reparse point")

    copied = skipped = skipped_links = 0
    total_bytes = 0
    stack: list[tuple[Path, Path]] = [(source, destination)]
    while stack:
        src_dir, dst_dir = stack.pop()
        if is_link_or_reparse(dst_dir):
            raise DomainError(409, "OCR_CACHE_DESTINATION_INVALID", "Destination contains a symlink/reparse point")
        dst_dir.mkdir(parents=True, exist_ok=True)
        with os.scandir(src_dir) as it:
            entries = sorted(it, key=lambda d: d.name)
        for entry in entries:
            src_path = Path(entry.path)
            dst_path = dst_dir / entry.name
            st = _lstat(src_path)
            if st is None:
                continue
            if _is_link_st(st):
                skipped_links += 1
                continue
            if stat.S_ISDIR(st.st_mode):
                stack.append((src_path, dst_path))
                continue
            if not stat.S_ISREG(st.st_mode):
                skipped_links += 1
                continue
            dst_st = _lstat(dst_path)
            if dst_st is not None:
                if _is_link_st(dst_st) or not stat.S_ISREG(dst_st.st_mode):
                    raise DomainError(409, "OCR_CACHE_DESTINATION_INVALID", f"Destination entry is not a regular file: {entry.name}")
                if dst_st.st_size == st.st_size:
                    skipped += 1
                    continue
            shutil.copyfile(src_path, dst_path, follow_symlinks=False)
            copied += 1
            total_bytes += st.st_size
    return {
        "copied_files": copied,
        "total_bytes": total_bytes,
        "destination": str(destination),
        "source": str(source),
        "skipped_existing": skipped,
        "skipped_links": skipped_links,
        "python_venv_note": PYTHON_VENV_NOTE,
    }


# ---------------------------------------------------------------------------
# diagnostics
# ---------------------------------------------------------------------------

def _safe_error(exc: BaseException, secret: str | None = None) -> str:
    text = str(exc).strip().splitlines()[0] if str(exc).strip() else ""
    if secret:
        text = text.replace(secret, "***")
    return f"{type(exc).__name__}: {text[:200]}" if text else type(exc).__name__


def _default_check_db() -> tuple[bool, str | None]:
    secret = None
    try:
        from sqlalchemy import text

        from backend.app.config import get_settings
        from backend.app.db import engine

        secret = get_settings().postgres_password or None
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True, None
    except Exception as exc:  # diagnostics must never raise
        return False, _safe_error(exc, secret)


def _default_check_adb() -> dict[str, Any]:
    from backend.app.services import device_manager

    return device_manager.list_devices()


def _db_endpoint() -> tuple[str, int]:
    try:
        from backend.app.config import get_settings

        settings = get_settings()
        return str(settings.database_host), int(settings.database_port)
    except Exception:
        return "unknown", 0


def collect_runtime_diagnostics(
    env: Mapping[str, str] | None = None,
    *,
    check_db: Callable[[], tuple[bool, str | None]] | None = None,
    check_adb: Callable[[], dict[str, Any]] | None = None,
    include_go_ios: bool = False,
    check_go_ios: Callable[[], Path | str | None] | None = None,
    include_scrcpy: bool = False,
    check_scrcpy: Callable[[], Path | str | None] | None = None,
) -> dict[str, Any]:
    """Collect runtime diagnostics. Never raises.

    ``include_go_ios`` and ``include_scrcpy`` are opt-in (the HTTP endpoint enables them)
    so the legacy top-level shape stays unchanged for existing callers; when enabled,
    ``go_ios: {"available", "path"}`` and ``scrcpy_server: {"available", "path", "version", "setup_command"}``
    blocks are added.
    """
    e = _env(env)

    # Database
    db_ok, db_error = False, None
    try:
        db_ok, db_error = (check_db or _default_check_db)()
    except Exception as exc:
        db_ok, db_error = False, _safe_error(exc)
    host, port = _db_endpoint()
    try:
        pg_bin = resolve_pg_bin_dir(e)
    except Exception:
        pg_bin = None
    database = {
        "status": "ok" if db_ok else "error",
        "mode": "embedded_pg" if e.get("QA_DB_MODE") == "embedded" else "external_pg",
        "host": host,
        "port": port,
        "pg_bin_available": pg_bin is not None,
        "pg_bin_dir": str(pg_bin) if pg_bin is not None else None,
        "error": None if db_ok else (db_error or "unknown error"),
    }

    # OCR
    try:
        py_path, py_source = resolve_ocr_python_path(e)
    except ValueError:
        py_path, py_source = None, "missing"
    try:
        model_path, model_source = resolve_ocr_model_root_path(e)
    except ValueError:
        model_path, model_source = None, "missing"
    legacy_model = legacy_ocr_model_root()
    model_is_legacy = model_source == "legacy_cache" or (
        model_path is not None and os.path.normcase(os.path.abspath(model_path)) == os.path.normcase(str(legacy_model))
    )
    if py_path is None or model_path is None:
        ocr_status = "missing"
    elif model_is_legacy:
        ocr_status = "legacy_cache"
    else:
        ocr_status = "ok"
    try:
        app_data_models = default_app_data_dir(e) / "runtime" / "ocr" / "official_models"
        if not _is_regular_dir(legacy_model):
            can_migrate = False
        elif not app_data_models.exists() and not is_link_or_reparse(app_data_models):
            can_migrate = True
        elif _is_regular_dir(app_data_models):
            src_count, src_bytes = _dir_regular_stats(legacy_model)
            dst_count, dst_bytes = _dir_regular_stats(app_data_models)
            can_migrate = src_count > 0 and (dst_count < src_count or dst_bytes < src_bytes)
        else:
            can_migrate = False
    except ValueError:
        can_migrate = False
    ocr = {
        "status": ocr_status,
        "python_path": str(py_path) if py_path is not None else None,
        "python_source": py_source,
        "model_root": str(model_path) if model_path is not None else None,
        "model_source": model_source,
        "can_migrate_legacy_cache": can_migrate,
    }

    # ADB
    try:
        adb_info = (check_adb or _default_check_adb)() or {}
    except Exception:
        adb_info = {}
    adb_available = bool(adb_info.get("adb_available"))
    devices = adb_info.get("devices") if isinstance(adb_info.get("devices"), list) else []
    adb = {
        "status": "ok" if adb_available else "missing",
        "available": adb_available,
        "adb_path": adb_info.get("adb_path") if isinstance(adb_info.get("adb_path"), str) else None,
        "device_count": len(devices),
    }

    bundle = bundle_root(e)
    result: dict[str, Any] = {
        "app_mode": "managed" if is_managed_app_mode(e) else "development",
        "app_data_dir": str(default_app_data_dir(e)),
        "bundle_root": str(bundle) if bundle is not None else None,
        "database": database,
        "ocr": ocr,
        "adb": adb,
        "paths": {
            "storage_root": str(resolve_storage_root(e)),
            "scenarios_root": str(resolve_scenarios_root(e)),
            "qa_runs_root": str(resolve_qa_runs_root(e)),
            "recordings_root": str(resolve_recordings_root(e)),
        },
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }
    if include_go_ios:
        try:
            go_ios_path = (check_go_ios or (lambda: resolve_go_ios_path(e)))()
        except Exception:  # diagnostics must never raise
            go_ios_path = None
        result["go_ios"] = {
            "available": go_ios_path is not None,
            "path": str(go_ios_path) if go_ios_path is not None else None,
        }
    if include_scrcpy:
        try:
            scrcpy_path = (check_scrcpy or (lambda: resolve_scrcpy_server_path(e)))()
        except Exception:  # diagnostics must never raise
            scrcpy_path = None
        try:
            scrcpy_version = resolve_scrcpy_server_version(e)
        except Exception:  # diagnostics must never raise
            scrcpy_version = DEFAULT_SCRCPY_SERVER_VERSION
        scrcpy_available = scrcpy_path is not None and bool(str(scrcpy_path).strip())
        result["scrcpy_server"] = {
            "available": scrcpy_available,
            "path": str(scrcpy_path) if scrcpy_available else None,
            "version": scrcpy_version,
            "setup_command": SCRCPY_SETUP_COMMAND,
        }
    return result
