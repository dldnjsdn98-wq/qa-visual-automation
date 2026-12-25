"""M4-3b / PLAN-GAP-03: local storage usage summary and non-destructive QA run cleanup.

Safety contract:

* ``dry_run=True`` is the default and never changes the filesystem.
* Pinned baseline runs are never candidates. The newest saved baseline per
  ``(scenario, platform)`` is also protected because compare runs fall back to it
  when no pin exists (deleting it would silently change later comparisons).
* Only ``<runs_root>/<32-hex run_id>`` directories with a valid ``report.json`` whose
  ``run_id`` matches the directory are considered; links/reparse points, in-flight runs
  without a report and unparsable timestamps are skipped (fail-safe).
* Removal is ONLY a move to the OS Recycle Bin (Windows Shell ``SHFileOperationW`` with
  ``FOF_ALLOWUNDO``, or ``send2trash`` elsewhere). There is no permanent ``rmtree`` /
  ``unlink`` path; when no recycle bin is usable the request fails closed (503) before
  touching anything.
"""
from __future__ import annotations

import logging
import os
import stat
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable

from backend.app import runtime_paths
from backend.app.errors import DomainError
from backend.app.services import qa_run_store, recorder

log = logging.getLogger(__name__)

MAX_OLDER_THAN_DAYS = 3650
_REPARSE = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)

TrashFn = Callable[[Path], None]


# ---------------------------------------------------------------------------
# Filesystem helpers (never follow links)
# ---------------------------------------------------------------------------

def _is_link(st: os.stat_result) -> bool:
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_file_attributes", 0) & _REPARSE)


def _real_dir(path: Path) -> bool:
    try:
        st = path.lstat()
    except OSError:
        return False
    return not _is_link(st) and stat.S_ISDIR(st.st_mode)


def dir_bytes(root: Path) -> int:
    """Total size of regular files below ``root``; links/reparse points are not followed."""
    if not _real_dir(root):
        return 0
    total = 0
    stack = [root]
    while stack:
        current = stack.pop()
        try:
            with os.scandir(current) as entries:
                for entry in entries:
                    try:
                        st = entry.stat(follow_symlinks=False)
                    except OSError:
                        continue
                    if _is_link(st):
                        continue
                    if stat.S_ISDIR(st.st_mode):
                        stack.append(Path(entry.path))
                    elif stat.S_ISREG(st.st_mode):
                        total += st.st_size
        except OSError:
            continue
    return total


def _namespaces(base: Path, project_slug: str | None) -> list[tuple[str | None, Path]]:
    """``[(slug, root)]``: one project namespace, or legacy root + every project namespace."""
    if project_slug is not None:
        return [(project_slug, runtime_paths.resolve_project_namespace(base, project_slug))]
    result: list[tuple[str | None, Path]] = [(None, base)]
    projects = base / "projects"
    if _real_dir(base) and _real_dir(projects):
        try:
            names = sorted(os.listdir(projects))
        except OSError:
            names = []
        for name in names:
            if runtime_paths.PROJECT_SLUG_RE.fullmatch(name) and _real_dir(projects / name):
                result.append((name, projects / name))
    return result


def _id_dirs(root: Path) -> list[str]:
    if not _real_dir(root):
        return []
    try:
        names = os.listdir(root)
    except OSError:
        return []
    return sorted(n for n in names if qa_run_store.RUN_ID_RE.fullmatch(n) and _real_dir(root / n))


def _normalize_slug(project_slug: str | None) -> str | None:
    return qa_run_store.normalize_project_slug(project_slug)  # 400 INVALID_PROJECT_SLUG


def _runs_base() -> Path:
    return qa_run_store.default_runs_root(None)


def _recordings_base() -> Path:
    return recorder.default_recordings_root(None)


def _screenshots_root() -> Path:
    from backend.app.config import get_settings

    return Path(get_settings().storage_root)


# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------

def get_storage_summary(project_slug: str | None = None) -> dict[str, Any]:
    """Disk usage breakdown. ``screenshots_bytes`` is the shared DB object store (global)."""
    slug = _normalize_slug(project_slug)
    runs_base = _runs_base()
    rec_base = _recordings_base()
    try:
        run_spaces = _namespaces(runs_base, slug)
        rec_spaces = _namespaces(rec_base, slug)
    except ValueError as exc:
        raise qa_run_store.invalid_slug_error(exc) from None
    # Without a slug the legacy root already contains projects/*: count bytes once.
    qa_runs_bytes = dir_bytes(runs_base) if slug is None else dir_bytes(run_spaces[0][1])
    recordings_bytes = dir_bytes(rec_base) if slug is None else dir_bytes(rec_spaces[0][1])
    screenshots_bytes = dir_bytes(_screenshots_root())
    run_count = 0
    pinned_run_ids: list[str] = []
    for _, root in run_spaces:
        for run_id in _id_dirs(root):
            run_count += 1
            report = qa_run_store.read_report(root / run_id)
            if report is not None and report.get("run_id") == run_id and qa_run_store.is_pinned(report):
                pinned_run_ids.append(run_id)
    recording_count = sum(
        1 for _, root in rec_spaces for name in _id_dirs(root) if recorder.RECORDING_ID_RE.fullmatch(name)
    )
    # ``categories`` / ``pinned_run_ids`` / ``checked_at`` mirror frontend ``StorageSummary``;
    # the flat ``*_bytes`` / ``*_count`` keys are kept for scripts and tests. ``file_count``
    # counts run / recording directories (not individual files). Absolute paths are not exposed.
    return {
        "project_slug": slug,
        "total_bytes": qa_runs_bytes + recordings_bytes + screenshots_bytes,
        "categories": [
            {"key": "qa_runs", "label": "QA runs", "bytes": qa_runs_bytes, "file_count": run_count},
            {"key": "recordings", "label": "Recordings", "bytes": recordings_bytes, "file_count": recording_count},
            {"key": "screenshots", "label": "Screenshots (shared)", "bytes": screenshots_bytes, "file_count": None},
        ],
        "pinned_run_ids": pinned_run_ids,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "qa_runs_bytes": qa_runs_bytes,
        "recordings_bytes": recordings_bytes,
        "screenshots_bytes": screenshots_bytes,
        "run_count": run_count,
        "pinned_run_count": len(pinned_run_ids),
        "recording_count": recording_count,
    }


# ---------------------------------------------------------------------------
# Recycle bin
# ---------------------------------------------------------------------------

def _windows_volume_nuke_on_delete(anchor: str) -> bool:
    """Return True if Windows BitBucket registry marks ``anchor``'s volume as NukeOnDelete=1."""
    import ctypes
    import winreg

    buf = ctypes.create_unicode_buffer(64)
    if not ctypes.windll.kernel32.GetVolumeNameForVolumeMountPointW(ctypes.c_wchar_p(anchor), buf, len(buf)):
        return False
    vol_name = buf.value  # e.g. \\?\Volume{GUID}\
    start, end = vol_name.find("{"), vol_name.find("}")
    if start == -1 or end == -1 or end <= start:
        return False
    vol_guid = vol_name[start : end + 1]
    key_path = rf"Software\Microsoft\Windows\CurrentVersion\Explorer\BitBucket\Volume\{vol_guid}"
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path) as key:
            nuke, _ = winreg.QueryValueEx(key, "NukeOnDelete")
            return bool(nuke)
    except OSError:
        return False


def _windows_recycle_available(path: Path) -> bool:
    import ctypes
    from ctypes import wintypes

    anchor = Path(os.path.abspath(path)).anchor
    if not anchor:
        return False
    if ctypes.windll.kernel32.GetDriveTypeW(ctypes.c_wchar_p(anchor)) != 3:  # DRIVE_FIXED only
        return False
    if _windows_volume_nuke_on_delete(anchor):
        return False

    class SHQUERYRBINFO(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("i64Size", ctypes.c_longlong), ("i64NumItems", ctypes.c_longlong)]

    info = SHQUERYRBINFO()
    info.cbSize = ctypes.sizeof(SHQUERYRBINFO)
    return ctypes.windll.shell32.SHQueryRecycleBinW(ctypes.c_wchar_p(anchor), ctypes.byref(info)) == 0


def _windows_recycle(path: Path) -> None:
    """Move ``path`` to the Recycle Bin via COM ``IFileOperation`` with a strict recycle-only sink.

    Attaches an ``IFileOperationProgressSink`` whose ``PreDeleteItem`` rejects any deletion
    where ``TSF_DELETE_RECYCLE_IF_POSSIBLE`` (0x80) is not set (returning ``E_ABORT``), guaranteeing
    that Windows can never silently fall back to permanent deletion even under ``FOF_NO_UI``.
    """
    import ctypes
    import uuid
    from ctypes import wintypes

    class GUID(ctypes.Structure):
        _fields_ = [
            ("Data1", wintypes.DWORD),
            ("Data2", wintypes.WORD),
            ("Data3", wintypes.WORD),
            ("Data4", ctypes.c_ubyte * 8),
        ]

    def _guid(value: str) -> GUID:
        return GUID.from_buffer_copy(uuid.UUID(value).bytes_le)

    clsid_file_op = _guid("{3AD05575-8857-4850-9277-11B85BDB8E09}")
    iid_file_op = _guid("{947AAB5F-0A5C-4C13-B4D6-4BF7836FC9F8}")
    iid_shell_item = _guid("{43826D1E-E718-42EE-BC55-A1E261C37BFE}")
    iid_unknown_bytes = uuid.UUID("{00000000-0000-0000-C000-000000000046}").bytes_le
    iid_sink_bytes = uuid.UUID("{04B0F1A7-9490-44BC-96E1-4296A31252E2}").bytes_le

    # Minimal COM IFileOperationProgressSink (18 vtable slots) that aborts any non-recycle delete.
    s_ok = 0
    e_nointerface = -2147467262  # 0x80004002
    e_abort = -2147467260  # 0x80004004
    tsf_delete_recycle_if_possible = 0x00000080

    qi_fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p))
    addref_fn = ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)
    noop0_fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p)
    noop1_fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_long)
    noop2_fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD)
    noop3_fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p, ctypes.c_void_p)
    noop4_fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)
    noop5_fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_long, ctypes.c_void_p)
    pre_delete_fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p)
    post_delete_fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p, ctypes.c_long, ctypes.c_void_p)
    post_rename_fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_long, ctypes.c_void_p)
    pre_new_fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p, ctypes.c_void_p)
    post_new_fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.c_long, ctypes.c_void_p)

    sink_refcount = [1]
    sink_aborted_non_recycle = [False]

    def _qi(this_ptr, riid_ptr, ppv):
        raw = ctypes.string_at(riid_ptr, 16)
        if raw in (iid_unknown_bytes, iid_sink_bytes):
            sink_refcount[0] += 1
            ppv[0] = this_ptr
            return s_ok
        ppv[0] = None
        return e_nointerface

    def _addref(_this):
        sink_refcount[0] += 1
        return sink_refcount[0]

    def _release(_this):
        sink_refcount[0] = max(0, sink_refcount[0] - 1)
        return sink_refcount[0]

    def _pre_delete(_this, dw_flags, _psi_item):
        if not (dw_flags & tsf_delete_recycle_if_possible):
            sink_aborted_non_recycle[0] = True
            return e_abort
        return s_ok

    cb_keepalive = [
        qi_fn(_qi),                                            # 0 QueryInterface
        addref_fn(_addref),                                    # 1 AddRef
        addref_fn(_release),                                   # 2 Release
        noop0_fn(lambda _t: s_ok),                             # 3 StartOperations
        noop1_fn(lambda _t, _hr: s_ok),                        # 4 FinishOperations
        noop3_fn(lambda _t, _f, _i, _n: s_ok),                 # 5 PreRenameItem
        post_rename_fn(lambda _t, _f, _i, _n, _hr, _ni: s_ok), # 6 PostRenameItem
        noop4_fn(lambda _t, _f, _i, _d, _n: s_ok),             # 7 PreMoveItem
        noop5_fn(lambda _t, _f, _i, _d, _n, _hr, _ni: s_ok),   # 8 PostMoveItem
        noop4_fn(lambda _t, _f, _i, _d, _n: s_ok),             # 9 PreCopyItem
        noop5_fn(lambda _t, _f, _i, _d, _n, _hr, _ni: s_ok),   # 10 PostCopyItem
        pre_delete_fn(_pre_delete),                            # 11 PreDeleteItem
        post_delete_fn(lambda _t, _f, _i, _hr, _ni: s_ok),     # 12 PostDeleteItem
        pre_new_fn(lambda _t, _f, _d, _n: s_ok),               # 13 PreNewItem
        post_new_fn(lambda _t, _f, _d, _n, _t2, _a, _hr, _ni: s_ok),  # 14 PostNewItem
        noop2_fn(lambda _t, _w, _s: s_ok),                     # 15 UpdateProgress
        noop0_fn(lambda _t: s_ok),                             # 16 ResetTimer
        noop0_fn(lambda _t: s_ok),                             # 17 PauseTimer
        noop0_fn(lambda _t: s_ok),                             # 18 ResumeTimer
    ]
    vtable_arr = (ctypes.c_void_p * len(cb_keepalive))(*(ctypes.cast(cb, ctypes.c_void_p) for cb in cb_keepalive))

    class _SinkObj(ctypes.Structure):
        _fields_ = [("lpVtbl", ctypes.c_void_p)]

    sink_obj = _SinkObj(ctypes.cast(vtable_arr, ctypes.c_void_p))

    ole32 = ctypes.windll.ole32
    shell32 = ctypes.windll.shell32
    hr_init = ole32.CoInitializeEx(None, 2)  # COINIT_APARTMENTTHREADED
    should_uninit = hr_init in (0, 1)
    if hr_init not in (0, 1, -2147417850):  # 0x80010106 signed
        raise OSError(f"CoInitializeEx failed (hr=0x{hr_init & 0xFFFFFFFF:08X})")

    pfo = ctypes.c_void_p()
    psi = ctypes.c_void_p()
    cookie = wintypes.DWORD(0)
    advised = False
    unadvise = None
    try:
        hr = ole32.CoCreateInstance(
            ctypes.byref(clsid_file_op), None, 1, ctypes.byref(iid_file_op), ctypes.byref(pfo)
        )
        if hr != 0 or not pfo.value:
            raise OSError(f"IFileOperation CoCreateInstance failed (hr=0x{hr & 0xFFFFFFFF:08X})")

        abs_path = os.path.abspath(path)
        hr = shell32.SHCreateItemFromParsingName(
            ctypes.c_wchar_p(abs_path), None, ctypes.byref(iid_shell_item), ctypes.byref(psi)
        )
        if hr != 0 or not psi.value:
            raise OSError(f"SHCreateItemFromParsingName failed (hr=0x{hr & 0xFFFFFFFF:08X})")

        vtable = ctypes.cast(ctypes.cast(pfo, ctypes.POINTER(ctypes.c_void_p))[0], ctypes.POINTER(ctypes.c_void_p))
        advise = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(wintypes.DWORD))(vtable[3])
        unadvise = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.DWORD)(vtable[4])
        set_flags = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.DWORD)(vtable[5])
        delete_item = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)(vtable[18])
        perform = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p)(vtable[21])
        get_aborted = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.POINTER(wintypes.BOOL))(vtable[22])

        hr = advise(pfo, ctypes.byref(sink_obj), ctypes.byref(cookie))
        if hr != 0:
            raise OSError(f"IFileOperation.Advise failed (hr=0x{hr & 0xFFFFFFFF:08X})")
        advised = True

        fof_silent, fof_noconfirmation, fof_allowundo, fof_noerrorui = 0x0004, 0x0010, 0x0040, 0x0400
        fofx_recycleondelete = 0x00080000
        flags = fof_allowundo | fof_silent | fof_noconfirmation | fof_noerrorui | fofx_recycleondelete
        hr = set_flags(pfo, flags)
        if hr != 0:
            raise OSError(f"IFileOperation.SetOperationFlags failed (hr=0x{hr & 0xFFFFFFFF:08X})")
        hr = delete_item(pfo, psi, None)
        if hr != 0:
            raise OSError(f"IFileOperation.DeleteItem failed (hr=0x{hr & 0xFFFFFFFF:08X})")
        hr = perform(pfo)
        aborted = wintypes.BOOL(0)
        get_aborted(pfo, ctypes.byref(aborted))
        if sink_aborted_non_recycle[0]:
            raise OSError("Refused permanent deletion: item is not eligible for Recycle Bin")
        if hr != 0 or aborted.value:
            raise OSError(
                f"IFileOperation.PerformOperations failed (hr=0x{hr & 0xFFFFFFFF:08X}, aborted={bool(aborted.value)})"
            )
    finally:
        if advised and pfo.value and unadvise is not None:
            unadvise(pfo, cookie)
        for obj in (psi, pfo):
            if obj.value:
                vt = ctypes.cast(ctypes.cast(obj, ctypes.POINTER(ctypes.c_void_p))[0], ctypes.POINTER(ctypes.c_void_p))
                ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(vt[2])(obj)
        if should_uninit:
            ole32.CoUninitialize()


def resolve_trash(sample_path: Path) -> TrashFn | None:
    """Recycle-bin mover for ``sample_path``'s volume, or ``None`` when unavailable."""
    if sys.platform == "win32":
        try:
            if _windows_recycle_available(sample_path):
                return _windows_recycle
        except (OSError, AttributeError, ValueError):
            log.warning("Recycle Bin probe failed", exc_info=True)
        return None
    try:
        from send2trash import send2trash  # type: ignore[import-not-found]
    except ImportError:
        return None
    return lambda path: send2trash(str(path))


# ---------------------------------------------------------------------------
# Cleanup
# ---------------------------------------------------------------------------

def _parse_time(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None else parsed.replace(tzinfo=timezone.utc)


def _latest_baselines(reports: list[dict[str, Any]]) -> set[str]:
    """Newest BASELINE_SAVED run per (scenario, platform); compare falls back to it."""
    newest: dict[str, tuple[str, str]] = {}
    for report in reports:
        if not qa_run_store.is_saved_baseline(report):
            continue
        key = qa_run_store.baseline_key(report.get("scenario_filename"), qa_run_store.report_platform(report))
        created = str(report.get("created_at") or "")
        if key not in newest or created > newest[key][0]:
            newest[key] = (created, report["run_id"])
    return {run_id for _, run_id in newest.values()}


def _inside(child: Path, parent: Path) -> bool:
    try:
        child.resolve(strict=True).relative_to(parent.resolve(strict=True))
    except (OSError, ValueError):
        return False
    return True


def cleanup_old_qa_runs(
    older_than_days: int = 30,
    dry_run: bool = True,
    project_slug: str | None = None,
    *,
    now: datetime | None = None,
    trash: TrashFn | None = None,
) -> dict[str, Any]:
    """Preview (default) or recycle unpinned QA runs older than ``older_than_days``.

    ``project_slug=None`` covers the legacy namespace and every project namespace.
    ``trash`` is injectable for tests; production resolves the OS Recycle Bin.
    """
    if type(older_than_days) is not int or not 1 <= older_than_days <= MAX_OLDER_THAN_DAYS:
        raise DomainError(field="older_than_days", reason=f"must be an integer in 1..{MAX_OLDER_THAN_DAYS}")
    slug = _normalize_slug(project_slug)
    base = _runs_base()
    try:
        spaces = _namespaces(base, slug)
    except ValueError as exc:
        raise qa_run_store.invalid_slug_error(exc) from None
    current = now or datetime.now(timezone.utc)
    cutoff = current - timedelta(days=older_than_days)

    mover: TrashFn | None = None
    if not dry_run:
        mover = trash or resolve_trash(base)
        if mover is None:
            raise DomainError(
                503, "RECYCLE_BIN_UNAVAILABLE",
                "OS Recycle Bin is unavailable; nothing was removed (permanent deletion is never used)",
            )

    candidates: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    skipped_pinned_ids: list[str] = []
    skipped_latest = skipped_unreadable = 0

    def add_error(run_id: str, ns_slug: str | None, reason: str) -> None:
        # ``id``/``reason`` mirror frontend ``StorageCleanupResponse.errors``; ``run_id``/``error`` kept.
        errors.append({"id": run_id, "reason": reason, "run_id": run_id, "project_slug": ns_slug, "error": reason})

    moved_count = moved_bytes = 0
    # Hold _BASELINE_LOCK only for fast metadata selection — never across slow directory sizing
    # or OS Recycle Bin shell I/O so concurrent pin/promote operations are never blocked.
    selected: list[tuple[str | None, Path, dict[str, Any]]] = []
    with qa_run_store.BASELINE_LOCK:
        for ns_slug, root in spaces:
            reports: list[dict[str, Any]] = []
            for run_id in _id_dirs(root):
                report = qa_run_store.read_report(root / run_id)
                if report is None or report.get("run_id") != run_id:
                    skipped_unreadable += 1
                    continue
                reports.append(report)
            protected_latest = _latest_baselines(reports)
            for report in reports:
                run_id = report["run_id"]
                if qa_run_store.is_pinned(report):
                    skipped_pinned_ids.append(run_id)
                    continue
                created = _parse_time(report.get("created_at"))
                if created is None:
                    skipped_unreadable += 1
                    continue
                if created >= cutoff:
                    continue
                if run_id in protected_latest:
                    skipped_latest += 1
                    continue
                selected.append((ns_slug, root, report))

    for ns_slug, root, report in selected:
        run_id = report["run_id"]
        run_dir = root / run_id
        size = dir_bytes(run_dir)
        candidate = {
            "kind": "qa_run",  # frontend StorageCleanupCandidate.kind / .id
            "id": run_id,
            "run_id": run_id,
            "project_slug": ns_slug,
            "created_at": report.get("created_at"),
            "mode": report.get("mode"),
            "scenario_filename": report.get("scenario_filename"),
            "status": (report.get("summary") or {}).get("status") if isinstance(report.get("summary"), dict) else None,
            "bytes": size,
            "moved": False,
        }
        candidates.append(candidate)
        if mover is None:
            continue
        # Brief lock re-check + cleanup reservation so concurrent pin/promote cannot race with trash I/O.
        with qa_run_store.BASELINE_LOCK:
            fresh_report = qa_run_store.read_report(run_dir)
            if fresh_report is None or fresh_report.get("run_id") != run_id:
                skipped_unreadable += 1
                candidates.pop()
                continue
            if qa_run_store.is_pinned(fresh_report):
                skipped_pinned_ids.append(run_id)
                candidates.pop()
                continue
            qa_run_store.CLEANUP_IN_PROGRESS.add(run_id)
        try:
            if not _real_dir(run_dir) or not _inside(run_dir, base):
                add_error(run_id, ns_slug, "PATH_REJECTED")
                continue
            try:
                mover(run_dir)
            except Exception as exc:  # noqa: BLE001 - keep going; the run dir is left untouched
                log.warning("Recycle move failed for run %s: %s", run_id, exc)
                add_error(run_id, ns_slug, f"RECYCLE_FAILED: {type(exc).__name__}")
                continue
            if run_dir.exists():
                add_error(run_id, ns_slug, "RECYCLE_INCOMPLETE")
                continue
            candidate["moved"] = True
            moved_count += 1
            moved_bytes += size
        finally:
            with qa_run_store.BASELINE_LOCK:
                qa_run_store.CLEANUP_IN_PROGRESS.discard(run_id)
    candidate_bytes = sum(c["bytes"] for c in candidates)
    # ``total_bytes`` / ``trashed_count`` / ``skipped_pinned`` mirror frontend
    # ``StorageCleanupResponse``; the explicit ``candidate_*`` / ``moved_*`` keys are kept.
    return {
        "dry_run": bool(dry_run),
        "project_slug": slug,
        "older_than_days": older_than_days,
        "cutoff": cutoff.isoformat(),
        "total_bytes": candidate_bytes,
        "trashed_count": moved_count,
        "skipped_pinned": skipped_pinned_ids,
        "candidate_count": len(candidates),
        "candidate_bytes": candidate_bytes,
        "moved_count": moved_count,
        "moved_bytes": moved_bytes,
        "skipped_pinned_count": len(skipped_pinned_ids),
        "skipped_latest_baseline_count": skipped_latest,
        "skipped_unreadable_count": skipped_unreadable,
        "candidates": candidates,
        "errors": errors,
    }
