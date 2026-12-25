"""Module 3 — QA run orchestration facade.

``execute_qa_run`` drives one scenario on one device and writes
``<QA_RUNS_ROOT>/<run_id>/`` (file storage only, separate from the DB tables and the
Phase 2 upload spool). Device access stays Black Box. The work itself lives in:

- ``qa_step``      one step on the device (polls, action, cancellation)
- ``qa_ocr``       ROI OCR subprocess, profiles, concurrency
- ``qa_baselines`` baseline lookup, pin, promote, listing maps
- ``qa_report``    diffs, counters, summary/headline, replay
- ``qa_image``     PNG helpers
- ``qa_run_store`` paths, validation, atomic report/artifact I/O

Those modules never import this one. Every helper that used to be defined here is still
readable and patchable as ``qa_runner.<name>``; see ``_FacadeModule`` at the bottom.
"""
from __future__ import annotations

import hashlib
import logging
import math
import re
import stat
import sys
import types
import uuid
from pathlib import Path
from typing import Any, Callable

from agent.visual_automation.adapters import AdbBlackBoxAdapter, DeviceAdapter
from agent.visual_automation.core.coordinates import Resolution, aspect_ratio_bucket
from agent.visual_automation.core.models import ActionKind, InputAction, Region
from agent.visual_automation.execution.runner import ScenarioRunner
from agent.visual_automation.vision import StateDetector, create_default_matcher
from backend.app.errors import DomainError
from backend.app.services import device_manager, qa_baselines, qa_image, qa_moving, qa_ocr, qa_report, qa_step
from backend.app.services.qa_baselines import (  # noqa: F401 - partly re-exported
    _PROMOTED_ROI_KEYS,
    _PROMOTED_STEP_KEYS,
    BaselineSelection,
    _match_baseline_step,
    _pin_locked,
    _report_aspect_bucket,
    _report_resolution,
    _resolve_baseline,
    _unpin_others,
    baseline_maps,
    pin_baseline,
    promote_run_to_baseline,
)
from backend.app.services.qa_image import _PNG_SIG, _crop_png, _png_resolution, _to_png  # noqa: F401
from backend.app.services.qa_ocr import (  # noqa: F401 - partly re-exported
    _OCR_CHILD,
    DEFAULT_OCR_MAX_CONCURRENCY,
    MAX_OCR_CONCURRENCY_CAP,
    OCR_PROFILE_KO,
    OCR_PROFILE_UNIFIED,
    OCR_TIMEOUT_S,
    OcrExtractor,
    _call_extractor,
    _ocr_model_root,
    _ocr_python,
    _reading_order,
    extract_roi_ocr_text,
    get_ocr_max_concurrency,
    reset_ocr_semaphore,
    resolve_ocr_profile_id,
)
from backend.app.services.qa_report import (  # noqa: F401 - partly re-exported
    FULL_SCREEN_THRESHOLD,
    RunTally,
    StepDiffer,
    _authored_region_dict,
    _build_run_replay_webp,
    _headline,
    _resolve_watch_region,
    _safe_name,
    _summary_fields,
    build_summary,
)
from backend.app.services.qa_run_store import (  # noqa: F401 - partly re-exported
    ARTIFACT_RE,
    BASELINE_LOCK as _BASELINE_LOCK,
    DEFAULT_PLATFORM,
    MAX_REPORT_BYTES,
    RUN_ID_RE,
    SCENARIO_FILENAME_RE,
    SUPPORTED_PLATFORMS,
    atomic_write as _atomic_write,
    baseline_key as _baseline_key,
    check_run_id as _check_run_id,
    checked_dir as _checked_dir,
    default_runs_root,
    default_scenarios_root,
    invalid_slug_error as _invalid_slug,
    is_link as _is_link,
    is_pinned as _is_pinned,
    is_saved_baseline as _is_saved_baseline,
    iter_reports as _iter_reports,
    load_run as _load_run,
    normalize_project_slug,
    now_iso as _now,
    read_artifact as _read_artifact,
    read_report as _read_report,
    regular_file as _regular_file,
    report_platform as _report_platform,
    report_screen_size as _report_screen_size,
    resolve_scenario as _resolve_scenario,
    resolve_slug_root as _resolve_slug_root,
    root_for as _root_for,
    validate_run_platform as _validate_run_platform,
    write_report as _write_report,
)
from backend.app.services.qa_step import (
    RUNNER_CANCELLED_REASON,
    CancelCheck,
    _accepted_kwargs,
    _execute_step,
    _is_cancelled,
    _sleep_cancellable,
)

__all__ = [
    "ADAPTER_FACTORY",
    "OCR_EXTRACTOR",
    "crop_template_from_device",
    "default_runs_root",
    "default_scenarios_root",
    "execute_qa_run",
    "extract_roi_ocr_text",
    "get_ocr_max_concurrency",
    "get_qa_run",
    "get_qa_run_artifact",
    "list_qa_runs",
    "normalize_project_slug",
    "pin_baseline",
    "promote_run_to_baseline",
    "reset_ocr_semaphore",
    "resolve_ocr_profile_id",
]

REPO_ROOT = Path(__file__).resolve().parents[3]

TEMPLATE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
CANCELLED_REASON = "CANCELLED"
# Same wait the recorder uses between an input and its after-frame.
SAME_SCREEN_SETTLE_S = 0.5

StepProgressCallback = Callable[[dict[str, Any]], None]

log = logging.getLogger(__name__)

# Test/integration injection points (used when the caller passes nothing explicit).
ADAPTER_FACTORY: Callable[[str], DeviceAdapter] | None = None
OCR_EXTRACTOR: OcrExtractor | None = None


# ---------------------------------------------------------------------------
# Template crop (POST /scenarios/crop-template)
# ---------------------------------------------------------------------------

def _validate_template_name(name: str) -> str:
    if (
        not isinstance(name, str)
        or "\x00" in name
        or ".." in name
        or "/" in name
        or "\\" in name
        or not TEMPLATE_NAME_RE.fullmatch(name)
    ):
        raise DomainError(400, "INVALID_TEMPLATE_NAME", "Invalid template name", field="name", reason="invalid template name")
    return name if name.lower().endswith(".png") else f"{name}.png"


def crop_template_from_device(
    serial: str,
    template_name: str,
    region: Region,
    scenarios_root: str | Path | None = None,
    project_slug: str | None = None,
) -> dict[str, Any]:
    filename = _validate_template_name(template_name)
    device_manager.validate_serial(serial)
    normalize_project_slug(project_slug)
    root = _root_for(scenarios_root, project_slug, kind="SCENARIOS", create=True)
    templates = _checked_dir(root / "templates", create=True, code="SCENARIOS_ROOT_INVALID")
    png, _, _ = device_manager.capture_screen(serial)
    cropped = _crop_png(_to_png(png), region)
    if cropped is None:
        raise DomainError(400, "INVALID_REGION", "Region is outside the captured screen", field="region", reason="empty after clamping")
    data, width, height = cropped
    target = templates / filename
    if target.exists() or target.is_symlink():
        if _regular_file(target) is None:
            raise DomainError(400, "INVALID_TEMPLATE_NAME", "Template target is not a regular file", field="name", reason="not a regular file")
    _atomic_write(target, data)
    return {
        "template_path": f"templates/{filename}",
        "width": width,
        "height": height,
        "sha256": hashlib.sha256(data).hexdigest(),
    }


# ---------------------------------------------------------------------------
# Stored runs (list / read / artifact path)
# ---------------------------------------------------------------------------

def list_qa_runs(runs_root: str | Path | None = None, project_slug: str | None = None) -> dict[str, Any]:
    root = _checked_dir(_root_for(runs_root, project_slug, kind="QA_RUNS", create=False), create=False, code="QA_RUNS_ROOT_INVALID")
    items = [_summary_fields(r) for r in _iter_reports(root)]  # newest first
    return {"items": items, **baseline_maps(items)}


def get_qa_run(run_id: str, runs_root: str | Path | None = None, project_slug: str | None = None) -> dict[str, Any]:
    _check_run_id(run_id)
    root = _root_for(runs_root, project_slug, kind="QA_RUNS", create=False)
    report = _read_report(root / run_id)
    if report is None:
        raise DomainError(404, "RESOURCE_NOT_FOUND", "Resource not found")
    return report


def get_qa_run_artifact(
    run_id: str, filename: str, runs_root: str | Path | None = None, project_slug: str | None = None
) -> Path:
    _check_run_id(run_id)
    if not isinstance(filename, str) or "\x00" in filename or ".." in filename or not ARTIFACT_RE.fullmatch(filename):
        raise DomainError(400, "INVALID_FILENAME", "Invalid artifact filename", field="filename", reason="invalid filename")
    root = _root_for(runs_root, project_slug, kind="QA_RUNS", create=False)
    run_dir = root / run_id
    try:
        dst = run_dir.lstat()
    except FileNotFoundError:
        raise DomainError(404, "RESOURCE_NOT_FOUND", "Resource not found") from None
    if _is_link(dst) or not stat.S_ISDIR(dst.st_mode):
        raise DomainError(404, "RESOURCE_NOT_FOUND", "Resource not found")
    path = run_dir / filename
    if _regular_file(path) is None:
        raise DomainError(404, "RESOURCE_NOT_FOUND", "Resource not found")
    return path


# ---------------------------------------------------------------------------
# Execution
# ---------------------------------------------------------------------------

def execute_qa_run(
    *,
    serial: str,
    scenario_filename: str,
    package_name: str | None = None,
    launch_wait_s: float = 2.0,
    mode: str = "compare",
    baseline_run_id: str | None = None,
    run_ocr: bool = True,
    ocr_language: str = "ko",
    repeat_count: int = 1,
    adapter: DeviceAdapter | None = None,
    ocr_extractor: OcrExtractor | None = None,
    scenarios_root: str | Path | None = None,
    runs_root: str | Path | None = None,
    project_slug: str | None = None,
    platform: str | None = None,
    restart_app: bool = False,
    dismiss_popups: bool = True,
    cancel_check: CancelCheck | None = None,
    on_step_progress: StepProgressCallback | None = None,
) -> dict[str, Any]:
    slug = normalize_project_slug(project_slug)
    run_platform = _validate_run_platform(platform)
    repeats = max(1, min(20, int(repeat_count)))
    single_kwargs: dict[str, Any] = dict(
        platform=run_platform,
        serial=serial,
        scenario_filename=scenario_filename,
        package_name=package_name,
        launch_wait_s=launch_wait_s,
        mode=mode,
        baseline_run_id=baseline_run_id,
        run_ocr=run_ocr,
        ocr_language=ocr_language,
        adapter=adapter,
        ocr_extractor=ocr_extractor,
        scenarios_root=scenarios_root,
        runs_root=runs_root,
        project_slug=slug,
        restart_app=restart_app,
        dismiss_popups=dismiss_popups,
        cancel_check=cancel_check,
        on_step_progress=on_step_progress,
    )
    if repeats == 1 or mode == "baseline":
        return _execute_single_qa_run(**single_kwargs)

    iterations: list[dict[str, Any]] = []
    worst_report: dict[str, Any] | None = None
    # CANCELLED ranks highest so a cancelled repeat series surfaces as cancelled.
    severity = {"UNCHANGED": 0, "CHANGED": 1, "REGRESSION": 2, "FAILED": 3, "CANCELLED": 4}
    for i in range(1, repeats + 1):
        if i > 1 and _is_cancelled(cancel_check):
            break
        rep = _execute_single_qa_run(**single_kwargs)
        iterations.append({
            "iteration": i,
            "run_id": rep["run_id"],
            "status": rep["summary"]["status"],
            "headline": rep["summary"]["headline"],
            "has_changes": rep["summary"]["has_changes"],
            "passed_steps": rep["summary"]["passed_steps"],
            "total_steps": rep["summary"]["total_steps"],
        })
        if worst_report is None or severity.get(rep["summary"]["status"], 0) >= severity.get(worst_report["summary"]["status"], 0):
            worst_report = rep
        if rep["summary"]["status"] == "CANCELLED":
            break
    assert worst_report is not None
    worst_report["repeat_count"] = repeats
    worst_report["iterations"] = iterations
    root = _root_for(runs_root, slug, kind="QA_RUNS", create=False)
    _write_report(root / worst_report["run_id"], worst_report)
    return worst_report


def _notify_progress(callback: StepProgressCallback | None, payload: dict[str, Any]) -> None:
    """Observer failures must never break a QA run."""
    if callback is None:
        return
    try:
        callback(payload)
    except Exception:  # pragma: no cover - defensive
        log.exception("on_step_progress callback failed")


def _live_resolution(adapter: DeviceAdapter) -> Resolution | None:
    """Screen size of the device now; ``None`` when it cannot be read (the first step then reports why)."""
    try:
        frame = adapter.capture_screenshot()
        return Resolution(frame.width, frame.height)
    except Exception:  # noqa: BLE001 - only picks the closest recorded version
        log.warning("Could not read the screen size to pick a recorded version", exc_info=True)
        return None


def _scrolls_up_or_down(action: InputAction) -> bool:
    if action.kind is not ActionKind.SWIPE:
        return False
    if action.nx is not None:
        return abs(action.ny2 - action.ny) > abs(action.nx2 - action.nx)
    return abs(action.y2 - action.y) > abs(action.x2 - action.x)


def _restart_or_launch(serial: str, package_name: str, *, restart_app: bool, platform: str | None) -> dict[str, Any]:
    """Optionally stop (clean restart, PLAN-GAP-05) then start the app.

    A failed stop (e.g. app not running on some providers) is recorded but does not
    abort the run; the subsequent ``start`` still surfaces real device errors.
    """
    info: dict[str, Any] = {"requested": bool(restart_app), "stopped": False, "stop_error": None}
    extra = {} if platform is None else {"platform": platform}
    if restart_app:
        try:
            device_manager.launch_app(serial, package_name, action="stop", **extra)
            info["stopped"] = True
        except Exception as exc:
            info["stop_error"] = f"{type(exc).__name__}: {exc}"[:300]
    device_manager.launch_app(serial, package_name, action="start", **extra)
    return info


def _connect_adapter(
    serial: str,
    platform: str,
    *,
    package_name: str | None,
    launch_wait_s: float,
    app_restart: dict[str, Any],
    restart_app: bool,
    cancelled: bool,
    cancel_check: CancelCheck | None,
) -> tuple[DeviceAdapter, dict[str, Any], bool]:
    """Launch the app if requested and return ``(adapter, app_restart info, cancelled)``."""
    android = platform == "android"
    adb = device_manager._require_adb() if android else None
    if package_name and not cancelled:
        # Android keeps its historical launch call without an explicit platform argument.
        app_restart = _restart_or_launch(
            serial, package_name, restart_app=restart_app, platform=None if android else platform
        )
        wait = float(launch_wait_s) if isinstance(launch_wait_s, (int, float)) and math.isfinite(launch_wait_s) else 0.0
        cancelled = _sleep_cancellable(min(max(wait, 0.0), 15.0), cancel_check)
    if android:
        adapter = AdbBlackBoxAdapter(serial=serial, adb_executable=adb, command_timeout_s=20.0)
    else:
        adapter = device_manager.create_adapter(serial, platform=platform, timeout_s=20.0)
    return adapter, app_restart, cancelled


def _execute_single_qa_run(
    *,
    platform: str = DEFAULT_PLATFORM,
    serial: str,
    scenario_filename: str,
    package_name: str | None = None,
    launch_wait_s: float = 2.0,
    mode: str = "compare",
    baseline_run_id: str | None = None,
    run_ocr: bool = True,
    ocr_language: str = "ko",
    adapter: DeviceAdapter | None = None,
    ocr_extractor: OcrExtractor | None = None,
    scenarios_root: str | Path | None = None,
    runs_root: str | Path | None = None,
    project_slug: str | None = None,
    restart_app: bool = False,
    dismiss_popups: bool = True,
    cancel_check: CancelCheck | None = None,
    on_step_progress: StepProgressCallback | None = None,
) -> dict[str, Any]:
    if mode not in ("baseline", "compare"):
        raise DomainError(400, "INVALID_MODE", "mode must be 'baseline' or 'compare'", field="mode", reason="invalid mode")
    run_platform = _validate_run_platform(platform)
    device_manager.validate_serial(serial)
    if package_name is not None:
        device_manager.validate_package(package_name)
    slug = normalize_project_slug(project_slug)
    _, spec = _resolve_scenario(scenario_filename, _root_for(scenarios_root, slug, kind="SCENARIOS", create=False))
    # Baselines are resolved strictly inside this (project-namespaced) runs root.
    root = _root_for(runs_root, slug, kind="QA_RUNS", create=True)

    baseline = (
        BaselineSelection.select(root, scenario_filename, baseline_run_id or None, run_platform)
        if mode == "compare"
        else None
    )

    # Injected adapters (tests/integration) never launch or restart the app.
    app_restart: dict[str, Any] = {"requested": bool(restart_app), "stopped": False, "stop_error": None}
    cancelled = _is_cancelled(cancel_check)
    if adapter is None and ADAPTER_FACTORY is not None:
        adapter = ADAPTER_FACTORY(serial)
    if adapter is None:
        adapter, app_restart, cancelled = _connect_adapter(
            serial, run_platform, package_name=package_name, launch_wait_s=launch_wait_s,
            app_restart=app_restart, restart_app=restart_app, cancelled=cancelled, cancel_check=cancel_check,
        )
    if spec.variants:
        spec = spec.for_device(run_platform, None if cancelled else _live_resolution(adapter))
    extractor = ocr_extractor or OCR_EXTRACTOR

    run_id = uuid.uuid4().hex
    run_dir = root / run_id
    run_dir.mkdir(exist_ok=False)
    created_at = _now()

    detector = StateDetector(spec.states, template_matcher=create_default_matcher(), ambiguity_margin=spec.ambiguity_margin)
    popup_specs = tuple(getattr(spec, "dismiss_popups", ())) if dismiss_popups else ()
    hook_candidates: dict[str, Any] = {}
    if cancel_check is not None:
        hook_candidates["cancel_check"] = cancel_check
    runner_hooks = _accepted_kwargs(ScenarioRunner.__init__, hook_candidates)
    runner = ScenarioRunner(adapter, detector, **runner_hooks)
    # Hooks the runner did not take at construction may still be per-poll options.
    poll_hooks = _accepted_kwargs(
        runner.poll_for_state, {k: v for k, v in hook_candidates.items() if k not in runner_hooks}
    )

    def save(name: str, data: bytes) -> str:
        _atomic_write(run_dir / name, data)
        return name

    def ocr(png: bytes, region: Region) -> tuple[str | None, str | None]:
        if extractor is not None:
            return _call_extractor(extractor, png, region, ocr_language)
        return extract_roi_ocr_text(png, region, language=ocr_language, cancel_check=cancel_check)

    tally = RunTally()
    differ = StepDiffer(spec=spec, mode=mode, run_ocr=run_ocr, save=save, ocr=ocr, tally=tally)
    screen_size: dict[str, int] | None = None
    steps_out: list[dict[str, Any]] = []
    stop = False
    used_step_names: set[str] = set()
    total_steps = len(spec.steps)

    def progress(idx: int, name: str, status: str, *, elapsed_s: float = 0.0,
                 detected_state: str | None = None, success: bool | None = None) -> None:
        _notify_progress(on_step_progress, {
            "step_index": idx, "total_steps": total_steps, "step_name": name, "status": status,
            "elapsed_s": elapsed_s, "detected_state": detected_state, "success": success,
        })

    previous_state: str | None = None
    scrolled = False
    for idx, step in enumerate(spec.steps, start=1):
        nn = f"{idx:02d}"
        step_safe = _safe_name(step.name, used_step_names)
        tally.total_rois += len(step.watch_regions)
        entry: dict[str, Any] = {"step_index": idx, "name": step.name, "screenshot_artifact": None,
                                 "baseline_artifact": None, "full_diff": None, "rois": []}
        if not cancelled and _is_cancelled(cancel_check):
            cancelled = True
        if cancelled or stop:
            reason = CANCELLED_REASON if cancelled else "skipped_after_failure"
            entry.update({"success": False, "skipped": True, "reason": reason, "error": None,
                          "attempts": 0, "elapsed_s": 0.0, "detected_state": None})
            steps_out.append(entry)
            progress(idx, step.name, CANCELLED_REASON if cancelled else "SKIPPED", success=False)
            continue
        progress(idx, step.name, "RUNNING")
        scrolled = scrolled or _scrolls_up_or_down(step.action)
        record, frame = _execute_step(
            runner,
            adapter,
            step,
            reference_resolution=spec.reference_resolution,
            ui_scale_mode=spec.ui_scale_mode,
            expected_orientation=spec.expected_orientation,
            poll_kwargs=poll_hooks,
            dismiss_popups=popup_specs,
            cancel_check=cancel_check,
            settle_s=SAME_SCREEN_SETTLE_S if previous_state in step.expected_after_states else 0.0,
        )
        previous_state = record["detected_state"]
        entry.update(record)
        entry["skipped"] = False
        if record["reason"] == RUNNER_CANCELLED_REASON:
            cancelled = True
            progress(
                idx, step.name, CANCELLED_REASON,
                elapsed_s=record["elapsed_s"], detected_state=record["detected_state"], success=False,
            )
            steps_out.append(entry)
            continue
        progress(
            idx, step.name, "PASSED" if record["success"] else "FAILED",
            elapsed_s=record["elapsed_s"], detected_state=record["detected_state"], success=bool(record["success"]),
        )
        if not record["success"] and not step.continue_on_failure:
            stop = True

        current_png: bytes | None = None
        if frame is not None:
            try:
                current_png = _to_png(frame.image_bytes)
                entry["screenshot_artifact"] = save(f"step_{nn}_{step_safe}.png", current_png)
            except Exception as exc:
                entry["screenshot_error"] = f"{type(exc).__name__}: {exc}"[:300]
                current_png = None
        if current_png is not None and screen_size is None:
            live_res = _png_resolution(current_png)
            if live_res is not None:
                screen_size = live_res.to_dict()
                if baseline is not None:
                    baseline.refine_for(live_res)

        base_step, baseline_png = baseline.step_capture(idx, step.name) if baseline is not None else (None, None)
        differ.add_full_diff(
            entry, nn, step_safe, current_png, baseline_png, qa_moving.step_moving_regions(base_step),
            after_scroll=scrolled,
        )
        differ.add_rois(entry, step, nn, current_png, base_step, baseline_png)
        steps_out.append(entry)

    if not cancelled and cancel_check is not None:
        # A runner that honours cancel_check may abort the in-flight (possibly last) step.
        cancelled = _is_cancelled(cancel_check) and any(
            "cancel" in str(s.get("reason") or "").lower() for s in steps_out if not s.get("skipped")
        )
    summary = build_summary(mode, steps_out, tally, cancelled=cancelled)
    if mode == "baseline":
        qa_moving.inherit_moving_regions(root, scenario_filename, run_platform, screen_size, steps_out)
    video_artifact = _build_run_replay_webp(run_dir, steps_out)
    report = {
        "run_id": run_id,
        "mode": mode,
        "scenario_filename": scenario_filename,
        "scenario_name": spec.name,
        "serial": serial,
        "adapter_id": getattr(adapter, "adapter_id", None),
        "package_name": package_name,
        "baseline_run_id": baseline.run_id if baseline is not None else None,
        "project_slug": slug,
        "platform": run_platform,
        "screen_size": screen_size,
        "aspect_ratio_bucket": aspect_ratio_bucket(Resolution(**screen_size)) if screen_size is not None else None,
        "baseline_screen_size": _report_screen_size(baseline.report) if baseline is not None else None,
        "reference_resolution": spec.reference_resolution.to_dict() if spec.reference_resolution is not None else None,
        "ui_scale_mode": spec.ui_scale_mode.value,
        "cross_device_aspect_mismatch": tally.cross_device_aspect_mismatch,
        "pinned": False,
        "run_ocr": bool(run_ocr),
        "ocr_language": ocr_language,
        "restart_app": bool(restart_app),
        "app_restart": app_restart,
        "dismiss_popups": bool(dismiss_popups),
        "runner_hooks": sorted([*runner_hooks, *poll_hooks]),
        "cancelled": cancelled,
        "created_at": created_at,
        "finished_at": _now(),
        "video_artifact": video_artifact,
        "steps": steps_out,
        "summary": summary,
    }
    _write_report(run_dir, report)
    return report


# ---------------------------------------------------------------------------
# Backward-compatible facade
# ---------------------------------------------------------------------------

_PARTS = (qa_step, qa_ocr, qa_baselines, qa_report, qa_image)


class _FacadeModule(types.ModuleType):
    """Keeps ``qa_runner.<name>`` valid for names that moved to ``_PARTS``.

    Writes (``monkeypatch.setattr(qa_runner, "_ocr_python", ...)``) also reach every part
    that uses the name, so an override affects the code that now runs it. Reads of names
    not bound here (``_OCR_SEMAPHORE``, which ``reset_ocr_semaphore`` rebinds) come live
    from the owning part.
    """

    def __getattr__(self, name: str) -> Any:
        if not name.startswith("__"):
            for part in _PARTS:
                if name in vars(part):
                    return vars(part)[name]
        raise AttributeError(f"module {self.__name__!r} has no attribute {name!r}")

    def __setattr__(self, name: str, value: Any) -> None:
        owners = [] if name.startswith("__") else [part for part in _PARTS if name in vars(part)]
        for part in owners:
            setattr(part, name, value)
        if name in vars(self) or not owners:
            super().__setattr__(name, value)


sys.modules[__name__].__class__ = _FacadeModule
