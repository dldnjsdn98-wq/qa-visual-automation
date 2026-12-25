"""Phase 1-3 unit & synthetic cross-device aspect-ratio adaptation tests."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw
import pytest

from agent.visual_automation.adapters import ExternalGameAdapterBase
from agent.visual_automation.core.coordinates import (
    NormalizedPoint,
    NormalizedRegion,
    Region,
    Resolution,
    UiScaleMode,
    aspect_ratio_bucket,
    aspect_ratios_compatible,
    expected_ui_scale,
    map_normalized_point,
    map_normalized_region,
    scale_pixel_point,
    scale_pixel_region,
)
from agent.visual_automation.core.errors import ScenarioConfigError
from agent.visual_automation.core.models import (
    ActionKind,
    AdapterCapabilities,
    AnchorRole,
    AnchorSpec,
    Frame,
    InputAction,
    PollingPolicy,
    ScenarioSpec,
    ScenarioStep,
    StateSpec,
    StateStatus,
    WatchRegionSpec,
)
from agent.visual_automation.execution.runner import ScenarioRunner
from agent.visual_automation.execution.scenario_loader import parse_scenario_dict
from agent.visual_automation.vision.detector import StateDetector
from agent.visual_automation.vision.diff import compare_roi, compute_visual_diff
from agent.visual_automation.vision.matching import (
    DEFAULT_TEMPLATE_SCALES,
    PillowTemplateMatcher,
    build_scale_candidates,
    create_default_matcher,
)


def _to_png(img: Image.Image) -> bytes:
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


class _ScriptedAdapter(ExternalGameAdapterBase):
    def __init__(self, frames: list[Frame], adapter_id: str = "fake-device") -> None:
        self._frames = list(frames)
        self._idx = 0
        self.actions: list[InputAction] = []
        self._adapter_id = adapter_id

    @property
    def adapter_id(self) -> str:
        return self._adapter_id

    @property
    def capabilities(self) -> AdapterCapabilities:
        return AdapterCapabilities(adapter_kind="fake_blackbox", black_box_only=True)

    def list_devices(self):
        return ()

    def capture_screenshot(self) -> Frame:
        frame = self._frames[min(self._idx, len(self._frames) - 1)]
        self._idx += 1
        return frame

    def perform_action(self, action: InputAction) -> None:
        self.actions.append(action)


def _make_textured_button(width: int, height: int) -> Image.Image:
    """Create a richly textured UI button so TM_CCOEFF_NORMED has strong, unique peaks."""
    img = Image.new("RGB", (width, height), (28, 64, 140))
    draw = ImageDraw.Draw(img)
    draw.rectangle((2, 2, width - 3, height - 3), outline=(255, 220, 80), width=4)
    # Distinct geometric chevron + stripes inside button
    for x in range(10, width - 10, 14):
        draw.line((x, 10, x + 8, height - 10), fill=(90, 200, 255), width=3)
    draw.ellipse(
        (width // 4, height // 4, (3 * width) // 4, (3 * height) // 4),
        fill=(235, 95, 45),
        outline=(255, 255, 255),
        width=3,
    )
    return img


def _make_canvas_with_button(
    canvas_w: int,
    canvas_h: int,
    button: Image.Image,
    center_x: int,
    center_y: int,
    *,
    bg: tuple[int, int, int] = (22, 26, 36),
) -> tuple[bytes, Region]:
    canvas = Image.new("RGB", (canvas_w, canvas_h), bg)
    draw = ImageDraw.Draw(canvas)
    # Subtle grid background so canvas isn't flat
    for y in range(0, canvas_h, 40):
        draw.line((0, y, canvas_w, y), fill=(30, 35, 48), width=1)
    bx = max(0, min(canvas_w - button.width, center_x - button.width // 2))
    by = max(0, min(canvas_h - button.height, center_y - button.height // 2))
    canvas.paste(button, (bx, by))
    return _to_png(canvas), Region(bx, by, button.width, button.height)


# ---------------------------------------------------------------------------
# Phase 1: UiScaleMode, aspect ratio buckets, scale candidates, ROI expansion
# ---------------------------------------------------------------------------


def test_expected_ui_scale_and_aspect_buckets() -> None:
    tablet = Resolution(1904, 3040)  # 16:10
    galaxy = Resolution(1080, 2400)  # 20:9
    iphone = Resolution(1179, 2556)  # 19.5:9
    fhd = Resolution(1080, 1920)  # 16:9

    sx = galaxy.width / tablet.width
    sy = galaxy.height / tablet.height
    assert expected_ui_scale(tablet, galaxy, UiScaleMode.MATCH_WIDTH) == pytest.approx(sx)
    assert expected_ui_scale(tablet, galaxy, UiScaleMode.MATCH_HEIGHT) == pytest.approx(sy)
    assert expected_ui_scale(tablet, galaxy, UiScaleMode.EXPAND) == pytest.approx(min(sx, sy))
    assert expected_ui_scale(tablet, galaxy, UiScaleMode.LETTERBOX) == pytest.approx(min(sx, sy))
    assert expected_ui_scale(tablet, galaxy, UiScaleMode.SHRINK) == pytest.approx(max(sx, sy))
    assert expected_ui_scale(tablet, galaxy, UiScaleMode.STRETCH) == pytest.approx((sx * sy) ** 0.5)

    assert aspect_ratio_bucket(tablet) == "portrait_16x10"
    assert aspect_ratio_bucket(galaxy) == "portrait_20x9"
    assert aspect_ratio_bucket(iphone) == "portrait_20x9"
    assert aspect_ratio_bucket(fhd) == "portrait_16x9"
    assert aspect_ratio_bucket(Resolution(2400, 1080)) == "landscape_20x9"

    assert aspect_ratios_compatible(galaxy, iphone) is True
    assert aspect_ratios_compatible(tablet, galaxy) is False
    assert aspect_ratios_compatible(galaxy, Resolution(2400, 1080)) is False


def test_scale_mode_centered_point_and_region_mapping() -> None:
    tablet = Resolution(1904, 3040)
    galaxy = Resolution(1080, 2400)

    # Center maps to exact center in every scale mode
    for mode in UiScaleMode:
        cx, cy = scale_pixel_point(952, 1520, tablet, galaxy, scale_mode=mode)
        assert abs(cx - 540) <= 1
        assert abs(cy - 1200) <= 1

    # Bottom-centered button (y=0.8*3040=2432) under MATCH_WIDTH stays closer to center vertically than STRETCH
    _, stretch_y = scale_pixel_point(952, 2432, tablet, galaxy, scale_mode=UiScaleMode.STRETCH)
    _, match_w_y = scale_pixel_point(952, 2432, tablet, galaxy, scale_mode=UiScaleMode.MATCH_WIDTH)
    assert stretch_y == 1920
    assert 1700 <= match_w_y <= 1735

    # Normalized point/region also honor non-stretch ui_scale_mode when reference_resolution is known
    nx_y = map_normalized_point(
        NormalizedPoint(0.5, 0.8),
        galaxy,
        reference_resolution=tablet,
        scale_mode=UiScaleMode.MATCH_WIDTH,
    )[1]
    assert nx_y == match_w_y

    reg = scale_pixel_region(
        Region(772, 1430, 360, 180),
        tablet,
        galaxy,
        scale_mode=UiScaleMode.MATCH_WIDTH,
    )
    assert abs(reg.width - round(360 * (1080 / 1904))) <= 2
    assert abs(reg.height - round(180 * (1080 / 1904))) <= 2

    norm_reg = map_normalized_region(
        NormalizedRegion(772 / 1904, 1430 / 3040, 360 / 1904, 180 / 3040),
        galaxy,
        reference_resolution=tablet,
        scale_mode=UiScaleMode.MATCH_WIDTH,
    )
    assert abs(norm_reg.width - reg.width) <= 2
    assert abs(norm_reg.height - reg.height) <= 2


def test_build_scale_candidates_dynamic_and_legacy() -> None:
    assert build_scale_candidates(None) == DEFAULT_TEMPLATE_SCALES
    cands = build_scale_candidates(0.5672)
    assert cands[0] == pytest.approx(0.5672, abs=1e-3)
    assert any(abs(c - 0.5672) < 0.01 for c in cands)
    assert all(0.35 <= c <= 2.0 for c in cands)


def test_synthetic_16x10_to_20x9_match_width_and_match_height_roi_expansion() -> None:
    """Synthetic Unity CanvasScaler test: 16:10 authored template -> 20:9 target frames."""
    ref_res = Resolution(952, 1520)  # 16:10 (half-scale 1904x3040)
    tgt_res = Resolution(540, 1200)  # 20:9  (half-scale 1080x2400)

    btn_ref = _make_textured_button(180, 90)
    tmpl_bytes = _to_png(btn_ref)
    # Tight recorded ROI around center button on 16:10 (+/-24px -> 228x138)
    tight_roi = Region(952 // 2 - 90 - 24, 1520 // 2 - 45 - 24, 228, 138)
    anchor = AnchorSpec(
        name="play_btn",
        role=AnchorRole.REQUIRED,
        template_bytes=tmpl_bytes,
        threshold=0.80,
        region=tight_roi,
    )
    detector = StateDetector(
        (StateSpec(name="lobby", anchors=(anchor,)),),
        template_matcher=create_default_matcher(),
    )

    # Case A: Game uses match_height (scale=1200/1520=0.7895 -> button 142x71 > stretched ROI width 129px!)
    scale_h = tgt_res.height / ref_res.height
    btn_mh = btn_ref.resize((round(180 * scale_h), round(90 * scale_h)), Image.Resampling.LANCZOS)
    frame_mh_bytes, _ = _make_canvas_with_button(tgt_res.width, tgt_res.height, btn_mh, 270, 600)
    frame_mh = Frame(image_bytes=frame_mh_bytes, width=tgt_res.width, height=tgt_res.height)

    # Even under default STRETCH mode, auto-expanded ROI + scale_hint finds the button
    res_mh = detector.detect(frame_mh, reference_resolution=ref_res)
    assert res_mh.status is StateStatus.MATCHED
    assert res_mh.state_name == "lobby"

    # Case B: Game uses match_width (scale=540/952=0.5672 -> below old 0.75 multi-scale floor!)
    scale_w = tgt_res.width / ref_res.width
    btn_mw = btn_ref.resize((round(180 * scale_w), round(90 * scale_w)), Image.Resampling.LANCZOS)
    frame_mw_bytes, _ = _make_canvas_with_button(tgt_res.width, tgt_res.height, btn_mw, 270, 600)
    frame_mw = Frame(image_bytes=frame_mw_bytes, width=tgt_res.width, height=tgt_res.height)

    res_mw = detector.detect(
        frame_mw,
        reference_resolution=ref_res,
        ui_scale_mode=UiScaleMode.MATCH_WIDTH,
    )
    assert res_mw.status is StateStatus.MATCHED
    assert res_mw.state_name == "lobby"


def test_pillow_matcher_supports_scale_hint() -> None:
    btn_ref = _make_textured_button(80, 40)
    btn_scaled = btn_ref.resize((48, 24), Image.Resampling.BILINEAR)
    frame_bytes, expected_box = _make_canvas_with_button(200, 200, btn_scaled, 100, 100)
    matcher = PillowTemplateMatcher()
    res = matcher.match(frame_bytes, _to_png(btn_ref), threshold=0.80, scale_hint=0.6)
    assert res.matched is True
    assert res.bbox is not None
    assert abs(res.bbox.x - expected_box.x) <= 2
    assert abs(res.bbox.y - expected_box.y) <= 2


# ---------------------------------------------------------------------------
# Phase 2: ScenarioLoader & Find-then-Tap + Coordinate Fallback
# ---------------------------------------------------------------------------


def test_scenario_loader_parses_ui_scale_mode_and_tap_target(tmp_path: Path) -> None:
    tpl = tmp_path / "btn.png"
    tpl.write_bytes(_to_png(_make_textured_button(40, 20)))
    raw = {
        "name": "cross_device_demo",
        "ui_scale_mode": "match_width",
        "reference_resolution": {"width": 1080, "height": 2400},
        "states": [
            {"name": "after", "anchors": [{"name": "a1", "template_path": "btn.png", "threshold": 0.8}]}
        ],
        "steps": [
            {
                "name": "tap_play",
                "action": {"kind": "tap", "x": 540, "y": 1200},
                "tap_target": {"name": "play_target", "template_path": "btn.png", "threshold": 0.78},
                "expected_after_states": ["after"],
                "polling": {"timeout_s": 2.0, "interval_s": 0.1, "max_attempts": 2},
            }
        ],
    }
    spec = parse_scenario_dict(raw, base_dir=tmp_path)
    assert spec.ui_scale_mode is UiScaleMode.MATCH_WIDTH
    assert spec.steps[0].tap_target is not None
    assert spec.steps[0].tap_target.name == "play_target"

    # Invalid ui_scale_mode rejected
    bad_mode = dict(raw, ui_scale_mode="bogus_mode")
    with pytest.raises(ScenarioConfigError, match="ui_scale_mode"):
        parse_scenario_dict(bad_mode, base_dir=tmp_path)

    # tap_target on non-TAP action rejected
    bad_step = dict(raw)
    bad_step["steps"] = [
        {
            "name": "swipe_step",
            "action": {"kind": "swipe", "x": 100, "y": 200, "x2": 100, "y2": 500},
            "tap_target": {"name": "t", "template_path": "btn.png"},
            "expected_after_states": ["after"],
            "polling": {"timeout_s": 2.0, "interval_s": 0.1, "max_attempts": 2},
        }
    ]
    with pytest.raises(ScenarioConfigError, match="tap_target is only valid for tap"):
        parse_scenario_dict(bad_step, base_dir=tmp_path)


def test_runner_find_then_tap_hits_shifted_button_and_falls_back_when_missing() -> None:
    btn = _make_textured_button(120, 60)
    btn_bytes = _to_png(btn)
    after_badge = _make_textured_button(80, 80)
    after_bytes = _to_png(after_badge)

    # Button moved +90px down & +60px right from the recorded fallback coordinate (200, 200) -> (260, 290)
    before_png, actual_box = _make_canvas_with_button(400, 600, btn, 260, 290)
    after_png, _ = _make_canvas_with_button(400, 600, after_badge, 200, 120)

    before_frame = Frame(image_bytes=before_png, width=400, height=600)
    after_frame = Frame(image_bytes=after_png, width=400, height=600)

    spec = ScenarioSpec(
        name="find_then_tap",
        reference_resolution=Resolution(400, 600),
        states=(
            StateSpec(
                name="after_screen",
                anchors=(AnchorSpec(name="done", template_bytes=after_bytes, threshold=0.8),),
            ),
        ),
        steps=(
            ScenarioStep(
                name="click_shifted_btn",
                action=InputAction.tap(200, 200),  # stale fallback coordinate
                tap_target=AnchorSpec(
                    name="play_btn_target",
                    template_bytes=btn_bytes,
                    threshold=0.80,
                    region=Region(50, 100, 320, 320),
                ),
                expected_after_states=("after_screen",),
                polling=PollingPolicy(timeout_s=2.0, interval_s=0.0, max_attempts=2),
            ),
        ),
    )

    adapter = _ScriptedAdapter(frames=[before_frame, after_frame])
    detector = StateDetector(spec.states, template_matcher=create_default_matcher())
    runner = ScenarioRunner(adapter, detector, waiter=lambda _: None)

    result = runner.run(spec)
    assert result.success is True
    assert result.steps[0].tap_mode == "visual_target"
    assert result.steps[0].tap_target_score is not None and result.steps[0].tap_target_score >= 0.90
    assert len(adapter.actions) == 1
    dispatched = adapter.actions[0]
    assert dispatched.kind is ActionKind.TAP
    expected_cx = actual_box.x + actual_box.width // 2
    expected_cy = actual_box.y + actual_box.height // 2
    assert abs((dispatched.x or 0) - expected_cx) <= 2
    assert abs((dispatched.y or 0) - expected_cy) <= 2

    # Fallback case: target button is NOT on the live frame -> falls back to coordinate (200, 200)
    blank_png = _to_png(Image.new("RGB", (400, 600), (20, 20, 25)))
    blank_frame = Frame(image_bytes=blank_png, width=400, height=600)
    adapter2 = _ScriptedAdapter(frames=[blank_frame, after_frame])
    runner2 = ScenarioRunner(adapter2, detector, waiter=lambda _: None)
    result2 = runner2.run(spec)
    assert result2.success is True
    assert result2.steps[0].tap_mode == "coordinate_fallback"
    assert adapter2.actions[0] == InputAction.tap(200, 200)


# ---------------------------------------------------------------------------
# Phase 3: Cross-device aspect-ratio diff guard (CROSS_DEVICE_UNVERIFIED)
# ---------------------------------------------------------------------------


def test_cross_aspect_diff_marks_visual_unverified_but_keeps_ocr_checks() -> None:
    base_16x10 = _to_png(Image.new("RGB", (320, 512), (40, 80, 160)))
    cur_20x9 = _to_png(Image.new("RGB", (180, 400), (160, 40, 40)))

    diff = compute_visual_diff(base_16x10, cur_20x9, allow_cross_resolution=True)
    assert diff.size_mismatch is True
    assert diff.aspect_ratio_mismatch is True

    # Same aspect ratio (16:9 -> 16:9) is NOT flagged as aspect mismatch
    same_a = _to_png(Image.new("RGB", (320, 180), (40, 80, 160)))
    same_b = _to_png(Image.new("RGB", (640, 360), (40, 80, 160)))
    diff_same = compute_visual_diff(same_a, same_b, allow_cross_resolution=True)
    assert diff_same.aspect_ratio_mismatch is False
    assert diff_same.similarity > 0.99

    roi_visual = WatchRegionSpec(
        name="hud_panel",
        normalized_region=NormalizedRegion(0.1, 0.1, 0.5, 0.2),
        check_visual=True,
        check_ocr=False,
    )
    res_vis, _ = compare_roi(roi_visual, base_16x10, cur_20x9, allow_cross_resolution=True)
    assert res_vis.status == "CROSS_DEVICE_UNVERIFIED"
    assert res_vis.visual_similarity is None
    assert res_vis.visual_changed is False

    # OCR expected_text regression MUST still fire even when aspect ratios differ!
    roi_ocr = WatchRegionSpec(
        name="gold_label",
        normalized_region=NormalizedRegion(0.1, 0.1, 0.5, 0.2),
        check_visual=True,
        check_ocr=True,
        expected_text="1000G",
    )
    res_reg, _ = compare_roi(
        roi_ocr,
        base_16x10,
        cur_20x9,
        baseline_text="1000G",
        current_text="0G",
        allow_cross_resolution=True,
    )
    assert res_reg.status == "REGRESSION"

    # OCR data change without expected_text MUST still report DATA_CHANGED
    roi_ocr_diff = WatchRegionSpec(
        name="score_label",
        normalized_region=NormalizedRegion(0.1, 0.1, 0.5, 0.2),
        check_visual=True,
        check_ocr=True,
    )
    res_data, _ = compare_roi(
        roi_ocr_diff,
        base_16x10,
        cur_20x9,
        baseline_text="100",
        current_text="200",
        allow_cross_resolution=True,
    )
    assert res_data.status == "DATA_CHANGED"
