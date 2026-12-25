"""QA run reporting: per-step visual/OCR diffs, status counting, summary and headline.

Responsibility: turn captured step screenshots (plus an optional baseline) into report
entries, artifacts and the run summary, including the cross-device outcomes
``CROSS_DEVICE_UNVERIFIED`` and ``aspect_ratio_mismatch``.

Change here: ROI statuses, summary fields, headline wording, artifact naming, replay.
"""
from __future__ import annotations

import io
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from PIL import Image

from agent.visual_automation.core.coordinates import Resolution, UiScaleMode
from agent.visual_automation.core.errors import ScenarioConfigError
from agent.visual_automation.core.models import Region, ScenarioSpec, ScenarioStep, WatchRegionSpec
from agent.visual_automation.vision import compare_roi, compute_visual_diff
from backend.app.services.qa_image import _crop_png, _png_resolution
from backend.app.services.qa_run_store import (
    atomic_write as _atomic_write,
    is_pinned as _is_pinned,
    regular_file as _regular_file,
    report_platform as _report_platform,
    report_screen_size as _report_screen_size,
)

__all__ = [
    "FULL_SCREEN_THRESHOLD",
    "RunTally",
    "StepDiffer",
    "build_summary",
]

FULL_SCREEN_THRESHOLD = 0.98
# Same-size captures only: resizing between devices leaves edge noise in many tiles.
LOCAL_CHANGE_THRESHOLD = 0.08

# compare_roi status -> RunTally counter
_ROI_STATUS_COUNTERS = {
    "UNCHANGED": "unchanged_rois",
    "UI_CHANGED": "ui_changed_rois",
    "DATA_CHANGED": "data_changed_rois",
    "REGRESSION": "regression_rois",
    "EXPECTED_CHANGE": "expected_change_rois",
    "CROSS_DEVICE_UNVERIFIED": "cross_device_unverified_rois",
}


# ---------------------------------------------------------------------------
# Names & watched regions
# ---------------------------------------------------------------------------

def _safe_name(name: str, used: set[str]) -> str:
    base = re.sub(r"[^A-Za-z0-9._-]+", "_", name)
    base = re.sub(r"\.{2,}", ".", base).strip("._-")[:40].strip("._-") or "item"
    candidate, n = base, 2
    while candidate.lower() in used:
        candidate = f"{base}_{n}"
        n += 1
    used.add(candidate.lower())
    return candidate


def _resolve_watch_region(
    spec_roi: WatchRegionSpec,
    png: bytes | None,
    reference_resolution: Resolution | None,
    ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
) -> Region | None:
    """Watched ROI in pixels of ``png`` (normalized or reference-scaled); ``None`` if unresolvable.

    Never touches ``spec_roi.region`` directly: normalized-only specs have ``region=None``.
    """
    if png is None:
        return None
    frame_res = _png_resolution(png)
    if frame_res is None:
        return None
    try:
        return spec_roi.resolve_region(
            frame_res, reference_resolution, ui_scale_mode=ui_scale_mode
        )
    except (ScenarioConfigError, ValueError):
        return None


def _authored_region_dict(spec_roi: WatchRegionSpec) -> dict[str, Any]:
    """Authored ROI (pixel ``region`` or ``normalized_region``) for reports without a capture."""
    if spec_roi.region is not None:
        return spec_roi.region.to_dict()
    if spec_roi.normalized_region is not None:
        return {"normalized": True, **spec_roi.normalized_region.to_dict()}
    return {}


# ---------------------------------------------------------------------------
# Step diffs
# ---------------------------------------------------------------------------

@dataclass
class RunTally:
    """Run-wide counters; field names match the ``summary`` keys they feed."""

    total_rois: int = 0
    unchanged_rois: int = 0
    ui_changed_rois: int = 0
    data_changed_rois: int = 0
    regression_rois: int = 0
    expected_change_rois: int = 0
    cross_device_unverified_rois: int = 0
    cross_device_aspect_mismatch: bool = False
    screen_changed_steps: int = 0
    missing_baseline_steps: int = 0

    def count_roi(self, status: str) -> None:
        counter = _ROI_STATUS_COUNTERS[status]
        setattr(self, counter, getattr(self, counter) + 1)
        if status == "CROSS_DEVICE_UNVERIFIED":
            self.cross_device_aspect_mismatch = True


@dataclass(frozen=True)
class StepDiffer:
    """Fills ``full_diff`` and ``rois`` of report step entries for one run.

    ``save(name, data)`` stores an artifact and returns its name; ``ocr(png, region)``
    returns ``(text, error)``.
    """

    spec: ScenarioSpec
    mode: str
    run_ocr: bool
    save: Callable[[str, bytes], str]
    ocr: Callable[[bytes, Region], "tuple[str | None, str | None]"]
    tally: RunTally

    @property
    def _cross_resolution(self) -> bool:
        return self.spec.reference_resolution is not None or any(
            w.normalized_region is not None for s in self.spec.steps for w in s.watch_regions
        )

    def _resolve(self, roi: WatchRegionSpec, png: bytes | None) -> Region | None:
        return _resolve_watch_region(
            roi, png, self.spec.reference_resolution, ui_scale_mode=self.spec.ui_scale_mode
        )

    def add_full_diff(
        self,
        entry: dict[str, Any],
        nn: str,
        step_safe: str,
        current_png: bytes | None,
        baseline_png: bytes | None,
        moving_regions: tuple[Region, ...] = (),
        after_scroll: bool = False,
    ) -> None:
        """Full-screen comparison (compare mode only)."""
        if self.mode != "compare":
            return
        if baseline_png is None:
            self.tally.missing_baseline_steps += 1
            return
        entry["baseline_artifact"] = self.save(f"baseline_step_{nn}_{step_safe}.png", baseline_png)
        if current_png is None:
            return
        cross_resolution = self._cross_resolution
        try:
            full = compute_visual_diff(
                baseline_png, current_png,
                reference_resolution=self.spec.reference_resolution,
                ignore_regions=tuple(self.spec.ignore_regions),
                allow_cross_resolution=cross_resolution,
                ui_scale_mode=self.spec.ui_scale_mode,
                moving_regions=moving_regions,
                tile_threshold=LOCAL_CHANGE_THRESHOLD,
                after_scroll=after_scroll,
            )
        except (ValueError, TypeError):
            # Mis-authored ignore regions must not crash the run; fall back to legacy diff.
            full = compute_visual_diff(baseline_png, current_png, moving_regions=moving_regions)
        aspect_mismatch = bool(getattr(full, "aspect_ratio_mismatch", False))
        if aspect_mismatch:
            self.tally.cross_device_aspect_mismatch = True
        # With cross-resolution enabled size_mismatch is informational only;
        # incompatible aspect ratios skip stretched full-screen change flagging.
        changed = not aspect_mismatch and (
            (full.size_mismatch and not cross_resolution)
            or full.similarity < FULL_SCREEN_THRESHOLD
            or (not full.size_mismatch and full.peak_tile_changed_ratio >= LOCAL_CHANGE_THRESHOLD)
        )
        self.tally.screen_changed_steps += int(changed)
        entry["full_diff"] = {
            "visual_similarity": full.similarity,
            "changed_pixel_ratio": full.changed_pixel_ratio,
            "peak_tile_changed_ratio": round(full.peak_tile_changed_ratio, 6),
            "size_mismatch": full.size_mismatch,
            "aspect_ratio_mismatch": aspect_mismatch,
            "ignored_pixel_ratio": full.ignored_pixel_ratio,
            "visual_changed": changed,
            "changed_regions": [r.to_dict() for r in full.changed_regions] if changed else [],
            "moving_regions": len(moving_regions),
            "diff_artifact": self.save(f"diff_step_{nn}_full.png", full.diff_png_bytes),
        }

    def add_rois(
        self,
        entry: dict[str, Any],
        step: ScenarioStep,
        nn: str,
        current_png: bytes | None,
        baseline_step: dict[str, Any] | None,
        baseline_png: bytes | None,
    ) -> None:
        """Watched-region captures, OCR and (compare mode) visual/text comparison."""
        base_rois = {r.get("name"): r for r in (baseline_step or {}).get("rois", []) if isinstance(r, dict)}
        used_names: set[str] = {"full"}
        for spec_roi in step.watch_regions:
            roi_safe = _safe_name(spec_roi.name, used_names)
            roi = self._capture_roi(spec_roi, f"{nn}_{roi_safe}", current_png)
            if self.mode == "baseline":
                roi["status"] = "BASELINE" if current_png is not None else "NO_CAPTURE"
            elif current_png is None:
                roi["status"], roi["reason"] = "NO_CAPTURE", "no screenshot captured for this step"
                self.tally.regression_rois += 1
            elif baseline_png is None:
                roi["status"], roi["reason"] = "NO_BASELINE", "baseline step screenshot not found"
            else:
                base_roi = base_rois.get(spec_roi.name) or {}
                self._compare_roi(roi, spec_roi, f"{nn}_{roi_safe}", current_png, base_roi, baseline_png)
            entry["rois"].append(roi)

    def _capture_roi(self, spec_roi: WatchRegionSpec, suffix: str, current_png: bytes | None) -> dict[str, Any]:
        # Resolve against the captured frame (never spec_roi.region directly: it is
        # None for normalized-only specs).
        region = self._resolve(spec_roi, current_png)
        roi: dict[str, Any] = {
            "name": spec_roi.name,
            "region": region.to_dict() if region is not None else _authored_region_dict(spec_roi),
            "check_visual": spec_roi.check_visual,
            "check_ocr": spec_roi.check_ocr,
            "visual_threshold": spec_roi.visual_threshold,
            "expected_text": spec_roi.expected_text,
            "expect_change": spec_roi.expect_change,
            "current_text": None,
            "ocr_error": None,
            "current_artifact": None,
        }
        if spec_roi.normalized_region is not None:
            roi["normalized_region"] = spec_roi.normalized_region.to_dict()
        if current_png is None:
            return roi
        crop = _crop_png(current_png, region) if region is not None else None
        if crop is not None:
            roi["current_artifact"] = self.save(f"roi_step_{suffix}.png", crop[0])
        if not self.run_ocr:
            roi["ocr_error"] = "ocr_disabled"
        elif spec_roi.check_ocr:
            if region is not None:
                roi["current_text"], roi["ocr_error"] = self.ocr(current_png, region)
            else:
                roi["ocr_error"] = "roi_unresolvable"
        return roi

    def _compare_roi(
        self,
        roi: dict[str, Any],
        spec_roi: WatchRegionSpec,
        suffix: str,
        current_png: bytes,
        base_roi: dict[str, Any],
        baseline_png: bytes,
    ) -> None:
        baseline_text = base_roi.get("current_text") if isinstance(base_roi.get("current_text"), str) else None
        # Baseline ROI is resolved against the baseline's own resolution.
        base_region = self._resolve(spec_roi, baseline_png)
        base_crop = _crop_png(baseline_png, base_region) if base_region is not None else None
        roi["baseline_artifact"] = self.save(f"baseline_roi_step_{suffix}.png", base_crop[0]) if base_crop else None
        try:
            result, diff_png = compare_roi(
                spec_roi, baseline_png, current_png,
                baseline_text=baseline_text, current_text=roi["current_text"],
                reference_resolution=self.spec.reference_resolution,
                ignore_regions=tuple(self.spec.ignore_regions),
                allow_cross_resolution=bool(self.spec.reference_resolution or spec_roi.normalized_region),
                ui_scale_mode=self.spec.ui_scale_mode,
            )
        except (ValueError, TypeError, ScenarioConfigError) as exc:
            roi.update({"status": "ERROR", "reason": str(exc), "baseline_text": baseline_text})
            self.tally.regression_rois += 1
            return
        roi.update(result.to_dict())
        roi["diff_artifact"] = self.save(f"diff_step_{suffix}.png", diff_png)
        self.tally.count_roi(result.status)


# ---------------------------------------------------------------------------
# Summary, headline & listing fields
# ---------------------------------------------------------------------------

def build_summary(mode: str, steps: list[dict[str, Any]], tally: RunTally, *, cancelled: bool) -> dict[str, Any]:
    """Final run status plus counters and the user-facing headline."""
    passed = sum(1 for s in steps if s.get("success"))
    any_failed = passed < len(steps)
    has_changes = mode == "compare" and any((
        tally.ui_changed_rois,
        tally.data_changed_rois,
        tally.regression_rois,
        tally.expected_change_rois,
        tally.screen_changed_steps,
        tally.missing_baseline_steps,
    ))
    if cancelled:
        status = "CANCELLED"
    elif mode == "baseline":
        status = "FAILED" if any_failed else "BASELINE_SAVED"
    elif any_failed:
        status = "FAILED"
    elif tally.regression_rois:
        status = "REGRESSION"
    elif has_changes:
        status = "CHANGED"
    else:
        status = "UNCHANGED"
    summary: dict[str, Any] = {
        "status": status,
        "total_steps": len(steps),
        "passed_steps": passed,
        "total_rois": tally.total_rois,
        "unchanged_rois": tally.unchanged_rois,
        "ui_changed_rois": tally.ui_changed_rois,
        "data_changed_rois": tally.data_changed_rois,
        "regression_rois": tally.regression_rois,
        "expected_change_rois": tally.expected_change_rois,
        "cross_device_unverified_rois": tally.cross_device_unverified_rois,
        "cross_device_aspect_mismatch": tally.cross_device_aspect_mismatch,
        "screen_changed_steps": tally.screen_changed_steps,
        "missing_baseline_steps": tally.missing_baseline_steps,
        "has_changes": has_changes,
    }
    summary["headline"] = _headline(status, summary)
    return summary


def _headline(status: str, s: dict[str, Any]) -> str:
    if status == "BASELINE_SAVED":
        return f"기준선 저장 완료: 스텝 {s['passed_steps']}/{s['total_steps']}, 감시 영역 {s['total_rois']}개"
    if status == "FAILED":
        return f"실행 실패: 스텝 {s['passed_steps']}/{s['total_steps']} 통과"
    if status == "CANCELLED":
        return f"실행 취소됨: 스텝 {s['passed_steps']}/{s['total_steps']} 통과 후 중단"
    if status == "REGRESSION":
        return f"회귀 감지: 감시 영역 {s['regression_rois']}개가 기대와 다름"
    if status == "CHANGED":
        counts = (
            ("화면이 달라진 스텝", s["screen_changed_steps"]),
            ("데이터 변경", s["data_changed_rois"]),
            ("UI 변경", s["ui_changed_rois"]),
            ("예상된 변경", s["expected_change_rois"]),
            ("기준 화면이 없는 스텝", s["missing_baseline_steps"]),
        )
        return "기존과 달라진 점: " + ", ".join(f"{label} {count}개" for label, count in counts if count)
    unverified = int(s.get("cross_device_unverified_rois") or 0)
    if unverified > 0:
        return f"변경 없음 (화면비 상이 픽셀 비교 {unverified}개 보류 · OCR/스텝 통과)"
    if s.get("cross_device_aspect_mismatch"):
        return "변경 없음 (화면비 상이 전체화면 픽셀 비교 보류 · 스텝 통과)"
    return "기존과 동일: 변경 사항 없음"


def _summary_fields(report: dict[str, Any]) -> dict[str, Any]:
    summary = report.get("summary") if isinstance(report.get("summary"), dict) else {}
    return {
        "run_id": report.get("run_id"),
        "mode": report.get("mode"),
        "scenario_filename": report.get("scenario_filename"),
        "scenario_name": report.get("scenario_name"),
        "serial": report.get("serial"),
        "package_name": report.get("package_name"),
        "baseline_run_id": report.get("baseline_run_id"),
        "project_slug": report.get("project_slug"),
        "platform": _report_platform(report),
        "screen_size": _report_screen_size(report),
        "pinned": _is_pinned(report),
        "promoted_from_run_id": report.get("promoted_from_run_id"),
        "created_at": report.get("created_at"),
        "finished_at": report.get("finished_at"),
        "status": summary.get("status"),
        "headline": summary.get("headline"),
        "has_changes": summary.get("has_changes"),
        "total_steps": summary.get("total_steps"),
        "passed_steps": summary.get("passed_steps"),
        "total_rois": summary.get("total_rois"),
        "regression_rois": summary.get("regression_rois"),
    }


# ---------------------------------------------------------------------------
# Replay artifact
# ---------------------------------------------------------------------------

def _build_run_replay_webp(run_dir: Path, steps: list[dict[str, Any]]) -> str | None:
    """Create a compact animated WebP replay across captured step screenshots."""
    images: list[Image.Image] = []
    durations: list[int] = []
    target_size: tuple[int, int] | None = None
    for s in steps:
        art = s.get("screenshot_artifact")
        if not isinstance(art, str):
            continue
        path = run_dir / art
        if _regular_file(path) is None:
            continue
        try:
            with Image.open(path) as raw:
                img = raw.convert("RGB")
        except Exception:
            continue
        if target_size is None:
            w, h = img.size
            if w > 960:
                target_size = (960, max(1, int(round(h * (960.0 / w)))))
            else:
                target_size = (w, h)
        if img.size != target_size:
            img = img.resize(target_size, Image.Resampling.BILINEAR)
        images.append(img)
        durations.append(1200)
    if not images:
        return None
    buf = io.BytesIO()
    if len(images) == 1:
        images[0].save(buf, format="WEBP", quality=80)
    else:
        images[0].save(buf, format="WEBP", save_all=True, append_images=images[1:], duration=durations, loop=0, quality=78, method=4)
    _atomic_write(run_dir / "run_replay.webp", buf.getvalue())
    return "run_replay.webp"
