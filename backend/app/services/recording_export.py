"""Recording -> scenario YAML conversion (states, steps, visual tap targets, templates).

Pure export logic extracted from ``backend.app.services.recorder``. Request validation,
session checks and storage root resolution stay in ``recorder``, which passes the
storage/media helpers in explicitly through ``ExportHelpers``.
"""
from __future__ import annotations

import io
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Sequence

from PIL import Image, ImageStat

from agent.visual_automation.core.coordinates import NormalizedPoint, Resolution
from agent.visual_automation.core.errors import ScenarioConfigError
from agent.visual_automation.core.models import Region, UiScaleMode
from agent.visual_automation.execution.scenario_loader import parse_scenario_dict
from agent.visual_automation.vision.matching import create_default_matcher
from backend.app.errors import DomainError

__all__ = ["ExportHelpers", "RecordingSource", "write_scenario"]

AMBIGUITY_MARGIN = 0.02
# Twice the margin, so capture noise at replay cannot turn a near-tie into an unlisted one.
LOOKALIKE_SCORE = 1.0 - 2 * AMBIGUITY_MARGIN
MAX_LATER_VIEWS = 6


@dataclass(frozen=True)
class ExportHelpers:
    """Storage/media primitives supplied by the recorder service."""

    regular_file: Callable[[Path], os.stat_result | None]
    atomic_write: Callable[[Path, bytes], None]
    choose_anchor_region: Callable[[bytes, int, int], Region]
    crop_png: Callable[[bytes, Region], tuple[bytes, Region] | None]
    distinct_anchor_regions: Callable[[list[Path | None], list[list[Path]]], dict[int, Region]]


@dataclass(frozen=True)
class RecordingSource:
    """One stopped recording on disk."""

    recording_id: str
    meta: dict[str, Any]
    rec_dir: Path


@dataclass(frozen=True)
class _ExportContext:
    rec_dir: Path
    templates_dir: Path
    prefix: str
    screen_w: int
    screen_h: int
    helpers: ExportHelpers

    def has_file(self, name: str) -> bool:
        return self.helpers.regular_file(self.rec_dir / name) is not None


def _recorded_resolution(meta: dict[str, Any]) -> Resolution | None:
    """Frame size the recording was captured at, or None when unknown/invalid."""
    w, h = meta.get("screen_width"), meta.get("screen_height")
    if type(w) is not int or type(h) is not int or w <= 0 or h <= 0:
        return None
    try:
        return Resolution(w, h)
    except (ScenarioConfigError, ValueError, TypeError):
        return None


def _export_action(action: Any, normalize_to: Resolution | None) -> Any:
    """Copy a recorded action; with ``normalize_to`` convert pixel TAP/SWIPE to nx/ny."""
    if not isinstance(action, dict):
        return action
    out = dict(action)
    if normalize_to is None:
        return out
    kind = out.get("kind")
    pairs = {"tap": (("x", "y", "nx", "ny"),), "swipe": (("x", "y", "nx", "ny"), ("x2", "y2", "nx2", "ny2"))}.get(kind)
    if pairs is None or any(type(out.get(k)) is not int for p in pairs for k in p[:2]):
        return out  # non-coordinate kinds or already-normalized/odd input stay as-is
    for px, py, nx, ny in pairs:
        point = NormalizedPoint.from_pixels(out.pop(px), out.pop(py), normalize_to)
        out[nx] = round(point.x, 6)
        out[ny] = round(point.y, 6)
    return out


def _padded_region(region: dict[str, Any], pad: int, screen_w: int, screen_h: int) -> dict[str, int]:
    """Expand ``region`` by ``pad`` on every side, clamped to the screen (min 1x1)."""
    x = max(0, int(region["x"]) - pad)
    y = max(0, int(region["y"]) - pad)
    w = min(screen_w - x, int(region["width"]) + 2 * pad)
    h = min(screen_h - y, int(region["height"]) + 2 * pad)
    return {"x": x, "y": y, "width": max(1, w), "height": max(1, h)}


def _distinct_regions(ctx: _ExportContext, meta: dict[str, Any]) -> dict[int, Region]:
    """Per step index, the after-screen area that no other recorded screen shows."""
    after: list[Path | None] = []
    for step in meta.get("steps") or []:
        name = step.get("after_frame")
        after.append(ctx.rec_dir / name if isinstance(name, str) and ctx.has_file(name) else None)
    # The timeline lists every capture in order: what follows an after-screen, up to and
    # including the next step's before-screen, is that same screen a little later.
    index_of = {path.name: index for index, path in enumerate(after) if path is not None}
    later: list[list[Path]] = [[] for _ in after]
    current: int | None = None
    for frame in sorted(meta.get("frames") or [], key=lambda f: f.get("timestamp_ms") or 0):
        name = frame.get("filename")
        if name in index_of:
            current = index_of[name]
        elif current is not None and isinstance(name, str) and ctx.has_file(name):
            later[current].append(ctx.rec_dir / name)
            if frame.get("kind") == "action_before":
                current = None
    return ctx.helpers.distinct_anchor_regions(after, [views[-MAX_LATER_VIEWS:] for views in later])


def _build_state(
    ctx: _ExportContext, step: dict[str, Any], idx: int, state_name: str, distinct: Region | None = None
) -> dict[str, Any]:
    """Write the after-screen anchor template and return its scenario state.

    ``distinct`` replaces the anchor picked while recording, when only one screen was known.
    """
    nn = f"{idx:02d}"
    anchor_src_name = step.get("after_anchor")
    anchor_region = step.get("after_anchor_region")

    # Fallback: crop from after_frame if anchor crop missing
    if not anchor_src_name or not ctx.has_file(anchor_src_name):
        after_fname = step.get("after_frame")
        if after_fname and ctx.has_file(after_fname):
            after_bytes = (ctx.rec_dir / after_fname).read_bytes()
            reg = ctx.helpers.choose_anchor_region(after_bytes, ctx.screen_w, ctx.screen_h)
            cropped = ctx.helpers.crop_png(after_bytes, reg)
            if cropped is not None:
                anchor_src_name = f"step_{nn}_after_anchor.png"
                ctx.helpers.atomic_write(ctx.rec_dir / anchor_src_name, cropped[0])
                anchor_region = cropped[1].to_dict()

    if not anchor_src_name or not ctx.has_file(anchor_src_name):
        raise DomainError(409, "MISSING_STEP_ANCHOR", f"Step {idx} is missing an after-screen anchor image")

    template = (ctx.rec_dir / anchor_src_name).read_bytes()
    if distinct is not None:
        cropped = ctx.helpers.crop_png((ctx.rec_dir / step["after_frame"]).read_bytes(), distinct)
        if cropped is not None:
            template, anchor_region = cropped[0], cropped[1].to_dict()
    tpl_name = f"{ctx.prefix}_step_{nn}.png"
    ctx.helpers.atomic_write(ctx.templates_dir / tpl_name, template)

    anchor_spec: dict[str, Any] = {
        "name": f"anchor_{nn}",
        "role": "required",
        "template_path": f"templates/{tpl_name}",
        "threshold": 0.78,
    }
    # Expand anchor search region proportionally (at least +/-48px, ~6% of short side)
    # so cross-device aspect-ratio shifts still keep the scaled template inside the ROI.
    if isinstance(anchor_region, dict):
        pad = max(48, int(round(min(ctx.screen_w, ctx.screen_h) * 0.06)))
        anchor_spec["region"] = _padded_region(anchor_region, pad, ctx.screen_w, ctx.screen_h)
    return {"name": state_name, "anchors": [anchor_spec]}


def _tap_is_centered(tap_crop_region: Any, step_action: dict[str, Any]) -> bool:
    """False only when the crop was clamped to a screen edge (tap point off its center)."""
    if (
        isinstance(tap_crop_region, dict)
        and isinstance(step_action.get("x"), (int, float))
        and isinstance(step_action.get("y"), (int, float))
    ):
        crop_cx = float(tap_crop_region["x"]) + float(tap_crop_region["width"]) / 2.0
        crop_cy = float(tap_crop_region["y"]) + float(tap_crop_region["height"]) / 2.0
        if abs(crop_cx - float(step_action["x"])) > 2.5 or abs(crop_cy - float(step_action["y"])) > 2.5:
            return False
    return True


def _is_textured(png_bytes: bytes) -> bool:
    try:
        with Image.open(io.BytesIO(png_bytes)) as raw_crop:
            luma_std = float(ImageStat.Stat(raw_crop.convert("L")).stddev[0])
        return luma_std >= 10.0
    except Exception:
        return False


def _build_tap_target(ctx: _ExportContext, step: dict[str, Any], nn: str) -> dict[str, Any] | None:
    """Find-then-Tap visual target (the coordinate fallback stays in the step action).

    Skipped when the crop was clamped to a screen edge (tap point not centered in
    crop -> center tap would drift) or when the crop is visually flat/low-texture
    (would false-match anywhere in the padded search ROI).
    """
    tap_crop_name = step.get("tap_crop")
    tap_crop_region = step.get("tap_crop_region")
    step_action = step.get("action") or {}
    if step_action.get("kind") != "tap" or not isinstance(tap_crop_name, str) or not ctx.has_file(tap_crop_name):
        return None
    tap_crop_bytes = (ctx.rec_dir / tap_crop_name).read_bytes()
    if not _tap_is_centered(tap_crop_region, step_action) or not _is_textured(tap_crop_bytes):
        return None

    tap_tpl_name = f"{ctx.prefix}_step_{nn}_tap.png"
    ctx.helpers.atomic_write(ctx.templates_dir / tap_tpl_name, tap_crop_bytes)
    tap_target: dict[str, Any] = {
        "name": f"tap_target_{nn}",
        "role": "required",
        "template_path": f"templates/{tap_tpl_name}",
        "threshold": 0.78,
    }
    if isinstance(tap_crop_region, dict):
        pad = max(96, int(round(min(ctx.screen_w, ctx.screen_h) * 0.14)))
        tap_target["region"] = _padded_region(tap_crop_region, pad, ctx.screen_w, ctx.screen_h)
    return tap_target


def _build_step(
    ctx: _ExportContext, step: dict[str, Any], idx: int, state_name: str, normalize_to: Resolution | None
) -> dict[str, Any]:
    nn = f"{idx:02d}"
    step_obj: dict[str, Any] = {
        "name": step.get("name") or f"step_{nn}",
        "action": _export_action(step["action"], normalize_to),
        "expected_after_states": [state_name],
        "delay_before_s": round(float(step.get("delay_before_s") or 0.0), 2),
        "polling": {"timeout_s": 8.0, "interval_s": 0.5, "max_attempts": 12},
    }
    tap_target = _build_tap_target(ctx, step, nn)
    if tap_target is not None:
        step_obj["tap_target"] = tap_target
    if step.get("watch_regions"):
        step_obj["watch_regions"] = step["watch_regions"]
    return step_obj


def _shown_states(
    ctx: _ExportContext, rec_step: dict[str, Any], anchors: list[dict[str, Any]], templates: list[bytes], matcher: Any
) -> set[int]:
    """Indexes of the recorded states whose anchor shows on this step's after-screen."""
    after_name = rec_step.get("after_frame")
    if not isinstance(after_name, str) or not ctx.has_file(after_name):
        return set()
    try:
        with Image.open(ctx.rec_dir / after_name) as raw:
            screen = raw.convert("RGB")
    except Exception:
        return set()
    crops: dict[tuple[int, int, int, int], bytes] = {}
    shown: set[int] = set()
    for index, (anchor, template) in enumerate(zip(anchors, templates)):
        region = anchor.get("region")
        box = (
            (region["x"], region["y"], region["x"] + region["width"], region["y"] + region["height"])
            if region
            else (0, 0, *screen.size)
        )
        if box not in crops:
            buf = io.BytesIO()
            screen.crop(box).save(buf, format="PNG", compress_level=1)
            crops[box] = buf.getvalue()
        # threshold=0 keeps the recorded scale: no slow multi-scale search on a miss.
        if matcher.match(crops[box], template, threshold=0.0).score >= LOOKALIKE_SCORE:
            shown.add(index)
    return shown


def _add_lookalike_states(
    ctx: _ExportContext,
    rec_steps: list[dict[str, Any]],
    states: list[dict[str, Any]],
    steps: list[dict[str, Any]],
) -> None:
    """Name the recorded states that look like a step's after-screen, so replay can resolve the tie.

    Tapping twice on one screen records two states with the same anchor: each shows on the
    other's screen, so either is expected. When only the other anchor shows here (e.g. the
    previous screen behind a popup), it goes to ``tie_states``: seen alone it means the tap
    did not work.
    """
    if len(states) < 2:
        return
    matcher = create_default_matcher()
    anchors = [state["anchors"][0] for state in states]
    templates = [(ctx.templates_dir / Path(a["template_path"]).name).read_bytes() for a in anchors]
    shown = [_shown_states(ctx, rec_step, anchors, templates, matcher) for rec_step in rec_steps]
    for index, step in enumerate(steps):
        for other in sorted(shown[index] - {index}):
            key = "expected_after_states" if index in shown[other] else "tie_states"
            step.setdefault(key, []).append(states[other]["name"])


def _device_version(
    recording: RecordingSource,
    *,
    templates_dir: Path,
    normalized: bool,
    ui_scale_mode: UiScaleMode | None,
    helpers: ExportHelpers,
) -> dict[str, Any]:
    """Write one recording's templates and return its scenario keys (everything but the name)."""
    meta, rec_dir = recording.meta, recording.rec_dir
    reference = _recorded_resolution(meta)
    ctx = _ExportContext(
        rec_dir=rec_dir,
        templates_dir=templates_dir,
        prefix=f"rec_{recording.recording_id[:8]}",
        screen_w=reference.width if reference is not None else int(meta.get("screen_width") or 1920),
        screen_h=reference.height if reference is not None else int(meta.get("screen_height") or 1080),
        helpers=helpers,
    )

    states_yaml: list[dict[str, Any]] = []
    steps_yaml: list[dict[str, Any]] = []
    rec_steps = meta.get("steps") or []
    distinct = _distinct_regions(ctx, meta)
    for idx, step in enumerate(rec_steps, start=1):
        state_name = f"screen_{idx:02d}"
        states_yaml.append(_build_state(ctx, step, idx, state_name, distinct.get(idx - 1)))
        steps_yaml.append(_build_step(ctx, step, idx, state_name, reference if normalized else None))
    _add_lookalike_states(ctx, rec_steps, states_yaml, steps_yaml)

    scenario_dict: dict[str, Any] = {"ambiguity_margin": AMBIGUITY_MARGIN}
    if meta.get("platform"):
        scenario_dict["platform"] = meta["platform"]
    if meta.get("package_name"):
        scenario_dict["app_id"] = meta["package_name"]
    if reference is not None:
        scenario_dict["reference_resolution"] = {"width": reference.width, "height": reference.height}
    if ui_scale_mode is not None and ui_scale_mode is not UiScaleMode.STRETCH:
        scenario_dict["ui_scale_mode"] = ui_scale_mode.value
    scenario_dict["states"] = states_yaml
    scenario_dict["steps"] = steps_yaml
    return scenario_dict


def write_scenario(
    *,
    recording_id: str,
    meta: dict[str, Any],
    rec_dir: Path,
    scen_root: Path,
    templates_dir: Path,
    filename: str,
    scenario_name: str | None,
    normalized: bool,
    ui_scale_mode: UiScaleMode | None,
    helpers: ExportHelpers,
    linked: Sequence[RecordingSource] = (),
) -> dict[str, Any]:
    """Write templates + scenario YAML for already-validated input and return the export summary.

    ``linked`` are the recordings made together with this one on other devices; they become
    ``variants`` of the same scenario.
    """
    import yaml

    main, *others = (
        _device_version(
            source, templates_dir=templates_dir, normalized=normalized, ui_scale_mode=ui_scale_mode, helpers=helpers
        )
        for source in (RecordingSource(recording_id, meta, rec_dir), *linked)
    )
    clean_scen_name = (scenario_name or meta.get("name") or Path(filename).stem).strip()[:120] or Path(filename).stem
    scenario_dict: dict[str, Any] = {"name": clean_scen_name, **main}
    if others:
        scenario_dict["variants"] = others
    try:
        spec = parse_scenario_dict(scenario_dict, base_dir=scen_root, allow_external_templates=False)
    except (ScenarioConfigError, ValueError, TypeError) as exc:
        raise DomainError(422, "INVALID_SCENARIO", f"Exported scenario failed validation: {exc}") from None

    yaml_text = yaml.safe_dump(scenario_dict, allow_unicode=True, sort_keys=False)
    helpers.atomic_write(scen_root / filename, yaml_text.encode("utf-8"))
    return {
        "filename": filename,
        "name": spec.name,
        "states": len(spec.states),
        "steps": len(spec.steps),
        "devices": 1 + len(spec.variants),
        "valid": True,
        "ui_scale_mode": spec.ui_scale_mode.value,
    }
