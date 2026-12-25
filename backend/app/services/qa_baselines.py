"""Baselines for QA runs: lookup, matching, pin/unpin, promotion and listing maps.

Responsibility: decide which saved baseline a compare run uses (platform, then
aspect-ratio bucket, then compatible aspect ratio, then newest) and mutate baseline
state under ``qa_run_store.BASELINE_LOCK``.

Change here: baseline selection priority, pin rules, what a promotion copies.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from agent.visual_automation.core.coordinates import Resolution, aspect_ratio_bucket, aspect_ratios_compatible
from backend.app.errors import DomainError
from backend.app.services import qa_run_store
from backend.app.services.qa_report import _headline
from backend.app.services.qa_run_store import (
    BASELINE_LOCK as _BASELINE_LOCK,
    DEFAULT_PLATFORM,
    atomic_write as _atomic_write,
    baseline_key as _baseline_key,
    check_run_id as _check_run_id,
    is_pinned as _is_pinned,
    is_saved_baseline as _is_saved_baseline,
    iter_reports as _iter_reports,
    load_run as _load_run,
    now_iso as _now,
    read_artifact as _read_artifact,
    read_report as _read_report,
    report_platform as _report_platform,
    report_screen_size as _report_screen_size,
    root_for as _root_for,
    write_report as _write_report,
)

__all__ = [
    "BaselineSelection",
    "baseline_maps",
    "pin_baseline",
    "promote_run_to_baseline",
]


# ---------------------------------------------------------------------------
# Lookup & matching
# ---------------------------------------------------------------------------

def _report_resolution(report: dict[str, Any]) -> Resolution | None:
    size = _report_screen_size(report)
    if isinstance(size, dict):
        w = size.get("width")
        h = size.get("height")
        if type(w) is int and type(h) is int and w > 0 and h > 0:
            return Resolution(width=w, height=h)
    return None


def _report_aspect_bucket(report: dict[str, Any]) -> str | None:
    raw = report.get("aspect_ratio_bucket")
    if isinstance(raw, str) and raw.strip():
        return raw.strip()
    res = _report_resolution(report)
    return aspect_ratio_bucket(res) if res is not None else None


def _resolve_baseline(
    runs_root: Path,
    scenario_filename: str,
    baseline_run_id: str | None,
    platform: str = DEFAULT_PLATFORM,
    *,
    target_screen_size: Resolution | None = None,
) -> tuple[str, dict[str, Any]]:
    """Resolve the baseline for ``(scenario_filename, platform)`` inside ``runs_root``.

    Explicit ids must match scenario and platform. Otherwise, when ``target_screen_size``
    is known, preference order is: same ``aspect_ratio_bucket`` (pinned > newest), then
    compatible aspect ratio within tolerance (pinned > newest), then any saved baseline
    on the same platform (pinned > newest); platforms never cross.
    """
    if baseline_run_id:
        _check_run_id(baseline_run_id)
        report = _read_report(runs_root / baseline_run_id)
        if report is None:
            raise DomainError(404, "BASELINE_NOT_FOUND", "Baseline run not found", field="baseline_run_id", reason="not found")
        if report.get("mode") != "baseline" or report.get("scenario_filename") != scenario_filename:
            raise DomainError(409, "BASELINE_MISMATCH", "Run is not a baseline for this scenario", field="baseline_run_id", reason="mismatch")
        if _report_platform(report) != platform:
            raise DomainError(
                409, "BASELINE_MISMATCH", "Baseline was captured on a different platform",
                field="baseline_run_id", reason=f"baseline platform {_report_platform(report)} != {platform}",
            )
        return baseline_run_id, report
    target_bucket = aspect_ratio_bucket(target_screen_size) if target_screen_size is not None else None
    bucket_pinned: dict[str, Any] | None = None
    bucket_newest: dict[str, Any] | None = None
    compat_pinned: dict[str, Any] | None = None
    compat_newest: dict[str, Any] | None = None
    any_pinned: dict[str, Any] | None = None
    any_newest: dict[str, Any] | None = None
    for report in _iter_reports(runs_root):  # newest first
        if (
            not _is_saved_baseline(report)
            or report.get("scenario_filename") != scenario_filename
            or _report_platform(report) != platform
        ):
            continue
        pinned = _is_pinned(report)
        if target_bucket is not None and _report_aspect_bucket(report) == target_bucket:
            if pinned and bucket_pinned is None:
                bucket_pinned = report
            if bucket_newest is None:
                bucket_newest = report
        elif target_screen_size is not None:
            rep_res = _report_resolution(report)
            if rep_res is not None and aspect_ratios_compatible(target_screen_size, rep_res):
                if pinned and compat_pinned is None:
                    compat_pinned = report
                if compat_newest is None:
                    compat_newest = report
        if pinned and any_pinned is None:
            any_pinned = report
        if any_newest is None:
            any_newest = report
    chosen = bucket_pinned or bucket_newest or compat_pinned or compat_newest or any_pinned or any_newest
    if chosen is not None:
        return str(chosen["run_id"]), chosen
    raise DomainError(409, "BASELINE_NOT_FOUND", "No baseline run exists for this scenario; run mode=baseline first")


def _match_baseline_step(steps: list[Any], index: int, name: str) -> dict[str, Any] | None:
    candidates = [s for s in steps if isinstance(s, dict)]
    for s in candidates:
        if s.get("step_index") == index and s.get("name") == name:
            return s
    for s in candidates:
        if s.get("name") == name:
            return s
    return None


@dataclass
class BaselineSelection:
    """The baseline a compare run is diffed against."""

    runs_root: Path
    scenario_filename: str
    platform: str
    explicit: bool
    run_id: str
    report: dict[str, Any]

    @classmethod
    def select(
        cls, runs_root: Path, scenario_filename: str, baseline_run_id: str | None, platform: str
    ) -> BaselineSelection:
        run_id, report = _resolve_baseline(runs_root, scenario_filename, baseline_run_id, platform)
        return cls(runs_root, scenario_filename, platform, bool(baseline_run_id), run_id, report)

    def refine_for(self, screen_size: Resolution) -> None:
        """Re-pick by aspect ratio once the live resolution is known; a user-forced id is kept."""
        if self.explicit:
            return
        try:
            self.run_id, self.report = _resolve_baseline(
                self.runs_root, self.scenario_filename, None, self.platform, target_screen_size=screen_size
            )
        except DomainError:
            pass  # keep the baseline chosen before launch

    def step_capture(self, index: int, name: str) -> tuple[dict[str, Any] | None, bytes | None]:
        """``(baseline step record, its screenshot)``; either may be ``None``."""
        step = _match_baseline_step(list(self.report.get("steps") or []), index, name)
        if step is None:
            return None, None
        return step, _read_artifact(self.runs_root / self.run_id, step.get("screenshot_artifact"))


def baseline_maps(items: list[dict[str, Any]]) -> dict[str, dict[str, str]]:
    """Latest / latest-per-platform / pinned baseline ids from newest-first run summaries."""
    latest: dict[str, str] = {}
    by_platform: dict[str, str] = {}
    pinned: dict[str, str] = {}
    for item in items:
        if item["mode"] != "baseline" or item["status"] != "BASELINE_SAVED":
            continue
        latest.setdefault(item["scenario_filename"], item["run_id"])
        key = _baseline_key(item["scenario_filename"], item["platform"])
        by_platform.setdefault(key, item["run_id"])
        if item["pinned"]:
            pinned.setdefault(key, item["run_id"])
    return {
        "latest_baselines": latest,
        "latest_baselines_by_platform": by_platform,
        "pinned_baselines": pinned,
    }


# ---------------------------------------------------------------------------
# Baseline management (pin / promote)
# ---------------------------------------------------------------------------

_PROMOTED_ROI_KEYS = (
    "name", "region", "normalized_region", "check_visual", "check_ocr", "visual_threshold",
    "expected_text", "expect_change", "current_text", "ocr_error", "current_artifact",
)
_PROMOTED_STEP_KEYS = (
    "step_index", "name", "success", "skipped", "reason", "error", "attempts",
    "elapsed_s", "detected_state", "detection_confidence", "checkpoint_skipped",
)


def _unpin_others(
    root: Path,
    keep_run_id: str,
    scenario_filename: Any,
    platform: str,
    aspect_bucket: str | None = None,
) -> list[str]:
    unpinned: list[str] = []
    for other in _iter_reports(root):
        if (
            other.get("run_id") != keep_run_id
            and _is_pinned(other)
            and other.get("mode") == "baseline"
            and other.get("scenario_filename") == scenario_filename
            and _report_platform(other) == platform
        ):
            other_bucket = _report_aspect_bucket(other)
            if aspect_bucket is not None and other_bucket is not None and other_bucket != aspect_bucket:
                continue
            other["pinned"] = False
            _write_report(root / str(other["run_id"]), other)
            unpinned.append(str(other["run_id"]))
    return unpinned


def _pin_locked(root: Path, report: dict[str, Any], pinned: bool) -> dict[str, Any]:
    run_id = str(report["run_id"])
    platform = _report_platform(report)
    bucket = _report_aspect_bucket(report)
    unpinned: list[str] = []
    if pinned:
        # Unpin first so a crash never leaves two pinned baselines for one (scenario, platform, aspect) key.
        unpinned = _unpin_others(root, run_id, report.get("scenario_filename"), platform, aspect_bucket=bucket)
    if _is_pinned(report) != pinned:
        report["pinned"] = pinned
        _write_report(root / run_id, report)
    return {
        "run_id": run_id,
        "pinned": pinned,
        "scenario_filename": report.get("scenario_filename"),
        "platform": platform,
        "unpinned_run_ids": unpinned,
    }


def pin_baseline(
    run_id: str,
    *,
    pinned: bool = True,
    project_slug: str | None = None,
    runs_root: str | Path | None = None,
) -> dict[str, Any]:
    """Pin/unpin a saved baseline; at most one pinned per (scenario, platform) per namespace."""
    _check_run_id(run_id)
    root = _root_for(runs_root, project_slug, kind="QA_RUNS", create=False)
    with _BASELINE_LOCK:
        if run_id in qa_run_store.CLEANUP_IN_PROGRESS:
            raise DomainError(409, "RUN_CLEANUP_IN_PROGRESS", "Run is currently being cleaned up", field="run_id", reason="cleanup in progress")
        report = _load_run(root, run_id)
        if report.get("mode") != "baseline":
            raise DomainError(409, "NOT_A_BASELINE", "Only baseline runs can be pinned", field="run_id", reason="mode is not baseline")
        if pinned and not _is_saved_baseline(report):
            raise DomainError(409, "NOT_A_BASELINE", "Only saved baselines can be pinned", field="run_id", reason="baseline status is not BASELINE_SAVED")
        return _pin_locked(root, report, bool(pinned))


def promote_run_to_baseline(
    run_id: str,
    *,
    pin: bool = False,
    project_slug: str | None = None,
    runs_root: str | Path | None = None,
) -> dict[str, Any]:
    """Create a new baseline run from a passing compare run's own captures.

    The source compare report and its artifacts are left untouched; only the
    current step screenshots and ROI crops are copied into a new run directory
    in the same namespace.
    """
    _check_run_id(run_id)
    root = _root_for(runs_root, project_slug, kind="QA_RUNS", create=False)
    with _BASELINE_LOCK:
        if run_id in qa_run_store.CLEANUP_IN_PROGRESS:
            raise DomainError(409, "RUN_CLEANUP_IN_PROGRESS", "Run is currently being cleaned up", field="run_id", reason="cleanup in progress")
        source = _load_run(root, run_id)
        summary = source.get("summary") if isinstance(source.get("summary"), dict) else {}
        if source.get("mode") != "compare":
            raise DomainError(409, "BASELINE_PROMOTION_INVALID", "Only compare runs can be promoted", field="run_id", reason="mode is not compare")
        if summary.get("status") in ("FAILED", "CANCELLED") or not isinstance(source.get("steps"), list):
            status_label = summary.get("status") or "UNKNOWN"
            raise DomainError(
                409,
                "BASELINE_PROMOTION_INVALID",
                f"{status_label} runs cannot be promoted to a baseline",
                field="run_id",
                reason=f"run status is {status_label}",
            )
        src_dir = root / run_id
        new_id = uuid.uuid4().hex
        new_dir = root / new_id
        new_dir.mkdir(exist_ok=False)

        def copy(name: Any) -> str | None:
            data = _read_artifact(src_dir, name)
            if data is None:
                return None
            _atomic_write(new_dir / name, data)
            return str(name)

        # What the user confirmed as "always changes" stays confirmed on the same screen size.
        replaced_id = source.get("baseline_run_id")
        replaced = _read_report(root / _check_run_id(replaced_id)) if replaced_id else None
        size = _report_screen_size(source)
        same_size = replaced is not None and size is not None and _report_screen_size(replaced) == size
        steps: list[dict[str, Any]] = []
        total_rois = passed = 0
        for src_step in source["steps"]:
            if not isinstance(src_step, dict):
                continue
            step = {k: src_step.get(k) for k in _PROMOTED_STEP_KEYS}
            step["screenshot_artifact"] = copy(src_step.get("screenshot_artifact"))
            step.update({"baseline_artifact": None, "full_diff": None, "rois": []})
            old = _match_baseline_step(replaced.get("steps") or [], step["step_index"], step["name"]) if same_size else None
            if old is not None and old.get("moving_regions"):
                step["moving_regions"] = old["moving_regions"]
            for src_roi in src_step.get("rois") or []:
                if not isinstance(src_roi, dict):
                    continue
                roi = {k: src_roi.get(k) for k in _PROMOTED_ROI_KEYS}
                roi["current_artifact"] = copy(src_roi.get("current_artifact"))
                roi["status"] = "BASELINE" if step["screenshot_artifact"] else "NO_CAPTURE"
                step["rois"].append(roi)
            total_rois += len(step["rois"])
            passed += int(bool(step.get("success")))
            steps.append(step)
        new_summary: dict[str, Any] = {
            "status": "BASELINE_SAVED",
            "total_steps": len(steps),
            "passed_steps": passed,
            "total_rois": total_rois,
            "unchanged_rois": 0,
            "ui_changed_rois": 0,
            "data_changed_rois": 0,
            "regression_rois": 0,
            "expected_change_rois": 0,
            "screen_changed_steps": 0,
            "missing_baseline_steps": 0,
            "has_changes": False,
        }
        new_summary["headline"] = _headline("BASELINE_SAVED", new_summary)
        now = _now()
        report = {
            "run_id": new_id,
            "mode": "baseline",
            "scenario_filename": source.get("scenario_filename"),
            "scenario_name": source.get("scenario_name"),
            "serial": source.get("serial"),
            "adapter_id": source.get("adapter_id"),
            "package_name": source.get("package_name"),
            "baseline_run_id": None,
            "promoted_from_run_id": run_id,
            "project_slug": source.get("project_slug"),
            "platform": _report_platform(source),
            "screen_size": _report_screen_size(source),
            "aspect_ratio_bucket": _report_aspect_bucket(source),
            "reference_resolution": source.get("reference_resolution"),
            "ui_scale_mode": source.get("ui_scale_mode"),
            "pinned": False,
            "run_ocr": source.get("run_ocr"),
            "ocr_language": source.get("ocr_language"),
            "created_at": now,
            "finished_at": now,
            "video_artifact": copy(source.get("video_artifact")),
            "steps": steps,
            "summary": new_summary,
        }
        _write_report(new_dir, report)  # written last: partial copies are never listed
        if pin:
            _pin_locked(root, report, True)
        return report
