"""Phase 5 reviewable transition/template candidate and Phase 4 scenario draft generator (AC-P5-03)."""

from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
import math
from pathlib import Path
import re
from typing import Any, Mapping

from PIL import Image, ImageChops, ImageStat

from ..core.errors import ScenarioConfigError
from ..core.models import ActionKind, PollingPolicy, Region
from ..execution.checkpoint import assert_path_outside_spool, ensure_safe_directory_no_symlink
from ..execution.scenario_loader import load_scenario_json
from .recorder import (
    RecordedStep,
    RecordingSessionRecord,
    atomic_write_bytes,
    atomic_write_json,
    load_recording,
)


_SAFE_TOKEN = re.compile(r"[^A-Za-z0-9_-]+")


def _slug(value: str, *, fallback: str = "item", max_len: int = 40) -> str:
    cleaned = _SAFE_TOKEN.sub("_", value.strip()).strip("_-").lower()
    return (cleaned or fallback)[:max_len]


def _clamp_crop_box(
    center_x: int,
    center_y: int,
    crop_w: int,
    crop_h: int,
    img_w: int,
    img_h: int,
) -> Region:
    w = max(1, min(crop_w, img_w))
    h = max(1, min(crop_h, img_h))
    x = max(0, min(img_w - w, center_x - w // 2))
    y = max(0, min(img_h - h, center_y - h // 2))
    return Region(x=x, y=y, width=w, height=h)


def _pad_roi(crop: Region, padding: int, img_w: int, img_h: int) -> Region:
    x1 = max(0, crop.x - padding)
    y1 = max(0, crop.y - padding)
    x2 = min(img_w, crop.right + padding)
    y2 = min(img_h, crop.bottom + padding)
    return Region(x=x1, y=y1, width=max(1, x2 - x1), height=max(1, y2 - y1))


def _choose_before_crop(step: RecordedStep, img_w: int, img_h: int, crop_size: int) -> tuple[Region, str]:
    if step.action.kind is ActionKind.TAP and step.action.x is not None and step.action.y is not None:
        return _clamp_crop_box(step.action.x, step.action.y, crop_size, crop_size, img_w, img_h), "around_tap"
    if step.action.kind is ActionKind.SWIPE and step.action.x is not None and step.action.y is not None:
        return _clamp_crop_box(step.action.x, step.action.y, crop_size, crop_size, img_w, img_h), "around_swipe_start"
    return _clamp_crop_box(img_w // 2, img_h // 2, crop_size, crop_size, img_w, img_h), "frame_center"


def _choose_after_crop(
    before_img: Image.Image,
    after_img: Image.Image,
    crop_size: int,
) -> tuple[Region, str]:
    aw, ah = after_img.size
    cw = max(1, min(crop_size, aw))
    ch = max(1, min(crop_size, ah))
    if before_img.size == after_img.size:
        after_rgb = after_img.convert("RGB")
        diff_gray = ImageChops.difference(before_img.convert("RGB"), after_rgb).convert("L")
        bbox = diff_gray.getbbox()
        if bbox is not None:
            left, top, right, bottom = bbox
            # Estimate dominant background color from frame corners to favor newly appeared
            # foreground elements over regions where an old element disappeared into background.
            corners = [
                after_rgb.getpixel((0, 0)),
                after_rgb.getpixel((aw - 1, 0)),
                after_rgb.getpixel((0, ah - 1)),
                after_rgb.getpixel((aw - 1, ah - 1)),
            ]
            bg_rgb = tuple(sum(c[ch_idx] for c in corners) // 4 for ch_idx in range(3))
            bg_img = Image.new("RGB", (aw, ah), bg_rgb)
            fg_gray = ImageChops.difference(after_rgb, bg_img).convert("L")

            x_min = max(0, min(left, aw - cw))
            y_min = max(0, min(top, ah - ch))
            x_max = max(x_min, min(right - cw, aw - cw))
            y_max = max(y_min, min(bottom - ch, ah - ch))
            stride = max(
                4,
                min(cw, ch) // 2,
                (x_max - x_min) // 24,
                (y_max - y_min) // 24,
            )

            xs = list(range(x_min, x_max + 1, stride))
            if xs[-1] != x_max:
                xs.append(x_max)
            ys = list(range(y_min, y_max + 1, stride))
            if ys[-1] != y_max:
                ys.append(y_max)

            best_score = -1.0
            best_region: Region | None = None
            for y in ys:
                for x in xs:
                    box = (x, y, x + cw, y + ch)
                    diff_mean = ImageStat.Stat(diff_gray.crop(box)).mean[0]
                    if diff_mean <= 0.0:
                        continue
                    fg_mean = ImageStat.Stat(fg_gray.crop(box)).mean[0]
                    # Prioritize patches that both changed and stand out in the after frame.
                    score = diff_mean * (1.0 + fg_mean)
                    if score > best_score:
                        best_score = score
                        best_region = Region(x=x, y=y, width=cw, height=ch)
            if best_region is not None:
                return best_region, "visual_diff_salient"
    return _clamp_crop_box(aw // 2, ah // 2, cw, ch, aw, ah), "frame_center"


def _crop_png_bytes(image: Image.Image, region: Region) -> bytes:
    patch = image.convert("RGB").crop((region.x, region.y, region.right, region.bottom))
    buf = BytesIO()
    patch.save(buf, format="PNG")
    return buf.getvalue()


@dataclass(frozen=True)
class DraftGenerationResult:
    """Artifacts generated from a recording for human review and Phase 4 scenario execution."""

    output_dir: Path
    scenario_draft_path: Path
    candidates_path: Path
    template_paths: tuple[Path, ...]
    state_count: int
    transition_count: int


def generate_scenario_draft(
    recording: RecordingSessionRecord | str | Path,
    output_dir: str | Path,
    *,
    spool_root: str | Path | None = None,
    crop_size: int = 48,
    roi_padding: int = 16,
    default_threshold: float = 0.85,
    default_polling: PollingPolicy | None = None,
    checkpoint_defaults: Mapping[str, str] | None = None,
) -> DraftGenerationResult:
    """Generate reviewable transition/template candidates and a valid Phase 4 scenario_draft.json."""
    session = recording if isinstance(recording, RecordingSessionRecord) else load_recording(recording)
    if not session.steps:
        raise ScenarioConfigError("Cannot generate scenario draft from a recording with 0 steps")
    if type(crop_size) is not int or crop_size <= 0:
        raise ScenarioConfigError("crop_size must be a positive integer")
    if type(roi_padding) is not int or roi_padding < 0:
        raise ScenarioConfigError("roi_padding must be a non-negative integer")
    if not isinstance(default_threshold, (int, float)) or not math.isfinite(default_threshold) or not 0.0 < float(default_threshold) <= 1.0:
        raise ScenarioConfigError("default_threshold must be in (0.0, 1.0]")
    if spool_root is not None:
        assert_path_outside_spool(output_dir, spool_root, label="output_dir")
    if checkpoint_defaults is not None:
        required_cp_keys = ("project_id", "build_id", "locale_id", "category_id", "situation_id")
        missing = [k for k in required_cp_keys if not isinstance(checkpoint_defaults.get(k), str) or not checkpoint_defaults[k].strip()]
        if missing:
            raise ScenarioConfigError(f"checkpoint_defaults missing required keys: {', '.join(missing)}")

    resolved_out = ensure_safe_directory_no_symlink(Path(output_dir), label="output_dir")
    templates_dir = resolved_out / "templates"
    if templates_dir.is_symlink():
        raise ScenarioConfigError(f"templates directory must not be a symlink: {templates_dir}")
    templates_dir.mkdir(parents=True, exist_ok=True)

    polling = default_polling or PollingPolicy(timeout_s=10.0, interval_s=0.5, max_attempts=20)
    states_by_name: dict[str, dict[str, Any]] = {}
    state_candidates: list[dict[str, Any]] = []
    transition_candidates: list[dict[str, Any]] = []
    scenario_steps: list[dict[str, Any]] = []
    written_templates: list[Path] = []

    def _register_state_template(
        state_name: str,
        anchor_name: str,
        image: Image.Image,
        crop_region: Region,
        strategy: str,
        source_image: str,
    ) -> dict[str, Any]:
        rel_name = f"templates/{_slug(state_name)}_{_slug(anchor_name)}.png"
        template_path = resolved_out / rel_name
        if not template_path.exists():
            atomic_write_bytes(template_path, _crop_png_bytes(image, crop_region))
            written_templates.append(template_path)
        roi = _pad_roi(crop_region, roi_padding, image.width, image.height)

        entry = states_by_name.get(state_name)
        if entry is None:
            entry = {
                "name": state_name,
                "anchors": [
                    {
                        "name": anchor_name,
                        "role": "required",
                        "kind": "template",
                        "template_path": rel_name,
                        "threshold": float(default_threshold),
                        "region": roi.to_dict(),
                    }
                ],
            }
            states_by_name[state_name] = entry
            state_candidates.append(
                {
                    "state_name": state_name,
                    "source_image": source_image,
                    "template_path": rel_name,
                    "crop_box": crop_region.to_dict(),
                    "suggested_roi": roi.to_dict(),
                    "crop_strategy": strategy,
                    "needs_review": True,
                }
            )
        return {
            "state_name": state_name,
            "template_path": rel_name,
            "crop_box": crop_region.to_dict(),
            "suggested_roi": roi.to_dict(),
            "crop_strategy": strategy,
        }

    previous_after_state: str | None = None
    for step in session.steps:
        before_path = session.resolve_step_image(step.before_image)
        after_path = session.resolve_step_image(step.after_image)
        with Image.open(before_path) as before_raw, Image.open(after_path) as after_raw:
            before_img = before_raw.convert("RGB")
            after_img = after_raw.convert("RGB")

            from_state = (
                step.before_state
                or previous_after_state
                or f"state_{step.index - 1:02d}_before_{_slug(step.name, max_len=24)}"
            )
            to_state = step.after_state or f"state_{step.index:02d}_after_{_slug(step.name, max_len=24)}"

            before_crop, before_strategy = _choose_before_crop(
                step, before_img.width, before_img.height, crop_size
            )
            after_crop, after_strategy = _choose_after_crop(before_img, after_img, crop_size)

            before_cand = _register_state_template(
                from_state,
                f"step{step.index:02d}_before",
                before_img,
                before_crop,
                before_strategy,
                step.before_image,
            )
            after_cand = _register_state_template(
                to_state,
                f"step{step.index:02d}_after",
                after_img,
                after_crop,
                after_strategy,
                step.after_image,
            )

        previous_after_state = to_state
        transition_candidates.append(
            {
                "step_index": step.index,
                "step_name": step.name,
                "from_state": from_state,
                "to_state": to_state,
                "action": step.action.to_dict(),
                "before_image": step.before_image,
                "after_image": step.after_image,
                "template_candidates": [before_cand, after_cand],
                "needs_review": True,
            }
        )

        step_payload: dict[str, Any] = {
            "name": step.name,
            "action": step.action.to_dict(),
            "expected_before_states": [from_state],
            "expected_after_states": [to_state],
            "polling": {
                "timeout_s": polling.timeout_s,
                "interval_s": polling.interval_s,
                "max_attempts": polling.max_attempts,
            },
        }
        if checkpoint_defaults is not None:
            step_payload["checkpoint"] = {
                "name": f"cp_{step.index:02d}_{_slug(to_state, max_len=32)}",
                "project_id": checkpoint_defaults["project_id"],
                "build_id": checkpoint_defaults["build_id"],
                "locale_id": checkpoint_defaults["locale_id"],
                "category_id": checkpoint_defaults["category_id"],
                "situation_id": checkpoint_defaults["situation_id"],
            }
        scenario_steps.append(step_payload)

    draft_name = f"{_slug(session.name, fallback='recorded', max_len=96)}_draft"
    scenario_draft = {
        "name": draft_name,
        "ambiguity_margin": 0.05,
        "states": list(states_by_name.values()),
        "steps": scenario_steps,
    }
    candidates_doc = {
        "schema_version": 1,
        "recording_id": session.recording_id,
        "recording_name": session.name,
        "source_recording_dir": str(session.recording_dir),
        "state_candidates": state_candidates,
        "transition_candidates": transition_candidates,
    }

    scenario_draft_path = resolved_out / "scenario_draft.json"
    candidates_path = resolved_out / "candidates.json"
    atomic_write_json(scenario_draft_path, scenario_draft)
    atomic_write_json(candidates_path, candidates_doc)

    # Guarantee generated draft is directly loadable by Phase 4 scenario_loader
    load_scenario_json(scenario_draft_path)

    return DraftGenerationResult(
        output_dir=resolved_out,
        scenario_draft_path=scenario_draft_path,
        candidates_path=candidates_path,
        template_paths=tuple(written_templates),
        state_count=len(states_by_name),
        transition_count=len(transition_candidates),
    )
