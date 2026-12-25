"""M2-2c tests: normalized-action dispatch safety, orientation guard, normalized anchor ROIs,
multi-scale template matching, and ignore-region null rejection."""

from __future__ import annotations

from io import BytesIO
import subprocess
from typing import Any

import pytest
from PIL import Image

from agent.visual_automation import (
    AdapterCapabilities,
    AdapterError,
    AdbBlackBoxAdapter,
    AnchorKind,
    AnchorRole,
    AnchorSpec,
    DeviceInfo,
    ExpectedOrientation,
    Frame,
    InputAction,
    NormalizedRegion,
    PillowTemplateMatcher,
    PollingPolicy,
    Region,
    Resolution,
    ScenarioConfigError,
    ScenarioRunner,
    ScenarioSpec,
    ScenarioStep,
    StateDetector,
    StateSpec,
)
from agent.visual_automation.core.models import StateDetectionResult, StateStatus
from agent.visual_automation.execution.runner import ORIENTATION_MISMATCH_REASON
from agent.visual_automation.execution.scenario_loader import parse_scenario_dict
from agent.visual_automation.vision.matching import (
    TemplateMatchResult,
    _ScaleCandidate,
    opencv_available,
    select_best_scale_candidate,
)

from .conftest import crop_png, make_png


# --------------------------------------------------------------------------- helpers


class _RecordingRunner:
    def __init__(self) -> None:
        self.calls: list[list[str]] = []

    def __call__(self, cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[bytes]:
        self.calls.append(list(cmd))
        return subprocess.CompletedProcess(args=cmd, returncode=0, stdout=b"", stderr=b"")


class _FakeClock:
    def __init__(self) -> None:
        self.now = 0.0
        self.sleeps: list[float] = []

    def monotonic(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds


class _SizedFrameAdapter:
    """Mock black-box adapter returning frames with scripted (width, height)."""

    def __init__(self, sizes: list[tuple[int, int]]) -> None:
        self._sizes = list(sizes)
        self._index = 0
        self._png = make_png(4, 4)
        self._caps = AdapterCapabilities(adapter_kind="mock_blackbox", black_box_only=True)
        self.actions: list[InputAction] = []
        self.captures = 0

    @property
    def adapter_id(self) -> str:
        return "mock-1"

    @property
    def capabilities(self) -> AdapterCapabilities:
        return self._caps

    def list_devices(self) -> list[DeviceInfo]:
        return [DeviceInfo(serial="mock-1", state="device", transport="mock")]

    def capture_screenshot(self) -> Frame:
        width, height = self._sizes[min(self._index, len(self._sizes) - 1)]
        self._index += 1
        self.captures += 1
        return Frame(image_bytes=self._png, width=width, height=height, device_id="mock-1")

    def perform_action(self, action: InputAction) -> None:
        if action.is_normalized:
            raise AssertionError("runner dispatched an unresolved normalized action")
        self.actions.append(action)


class _AlwaysReadyDetector:
    """Duck-typed detector that always reports the 'ready' state and records ROI context."""

    def __init__(self) -> None:
        self.reference_resolutions: list[Resolution | None] = []

    def detect(
        self, frame: Frame, *, reference_resolution: Resolution | None = None
    ) -> StateDetectionResult:
        self.reference_resolutions.append(reference_resolution)
        return StateDetectionResult(
            status=StateStatus.MATCHED,
            state_name="ready",
            confidence=1.0,
            reason="single_state_matched",
            scores=(),
        )


_READY_STATE = StateSpec(
    name="ready",
    anchors=(AnchorSpec(name="t", kind=AnchorKind.OCR, ocr_text="READY"),),
)


def _scenario(
    action: InputAction,
    *,
    reference_resolution: Resolution | None = None,
    orientation: ExpectedOrientation = ExpectedOrientation.ANY,
    polling: PollingPolicy | None = None,
) -> ScenarioSpec:
    return ScenarioSpec(
        name="m2c",
        states=(_READY_STATE,),
        steps=(
            ScenarioStep(
                name="act",
                action=action,
                expected_after_states=("ready",),
                polling=polling or PollingPolicy(timeout_s=5.0, interval_s=0.5, max_attempts=5),
            ),
        ),
        reference_resolution=reference_resolution,
        expected_orientation=orientation,
    )


def _run(adapter: _SizedFrameAdapter, scenario: ScenarioSpec, clock: _FakeClock | None = None):
    clock = clock or _FakeClock()
    detector = _AlwaysReadyDetector()
    runner = ScenarioRunner(
        adapter,
        detector,  # type: ignore[arg-type]
        clock=clock.monotonic,
        waiter=clock.sleep,
    )
    return runner.run(scenario), detector, clock


# --------------------------------------------------------------------------- ADB adapter guard


@pytest.mark.parametrize(
    "action",
    [
        InputAction.tap_normalized(0.5, 0.5),
        InputAction.swipe_normalized(0.1, 0.2, 0.9, 0.8, duration_ms=200),
    ],
)
def test_adb_adapter_rejects_unresolved_normalized_action(action: InputAction) -> None:
    runner = _RecordingRunner()
    adapter = AdbBlackBoxAdapter(serial="emulator-5554", runner=runner)
    with pytest.raises(AdapterError, match="resolve_for_resolution"):
        adapter.perform_action(action)
    assert runner.calls == []


def test_adb_adapter_dispatches_resolved_normalized_tap() -> None:
    runner = _RecordingRunner()
    adapter = AdbBlackBoxAdapter(serial="emulator-5554", runner=runner)
    adapter.perform_action(
        InputAction.tap_normalized(0.5, 0.25).resolve_for_resolution(Resolution(1080, 1920))
    )
    assert runner.calls == [["adb", "-s", "emulator-5554", "shell", "input", "tap", "540", "480"]]


# --------------------------------------------------------------------------- runner resolution


def test_runner_resolves_normalized_tap_against_live_frame() -> None:
    adapter = _SizedFrameAdapter([(2000, 1000)])
    result, detector, _ = _run(
        adapter,
        _scenario(InputAction.tap_normalized(0.5, 0.25), reference_resolution=Resolution(1000, 500)),
    )
    assert result.success, result.steps[0].reason
    assert adapter.actions == [InputAction.tap(1000, 250)]
    # Detector receives the scenario reference resolution for ROI scaling.
    assert detector.reference_resolutions and all(
        item == Resolution(1000, 500) for item in detector.reference_resolutions
    )


def test_runner_resolves_normalized_swipe_against_live_frame() -> None:
    adapter = _SizedFrameAdapter([(1920, 1080)])
    result, _, _ = _run(
        adapter, _scenario(InputAction.swipe_normalized(0.1, 0.5, 0.9, 0.5, duration_ms=250))
    )
    assert result.success, result.steps[0].reason
    assert adapter.actions == [InputAction.swipe(192, 540, 1728, 540, duration_ms=250)]


def test_runner_scales_pixel_action_from_reference_resolution() -> None:
    adapter = _SizedFrameAdapter([(2000, 1000)])
    result, _, _ = _run(
        adapter, _scenario(InputAction.tap(100, 100), reference_resolution=Resolution(1000, 500))
    )
    assert result.success
    assert adapter.actions == [InputAction.tap(200, 200)]


def test_runner_pixel_action_without_reference_needs_no_extra_capture() -> None:
    adapter = _SizedFrameAdapter([(2000, 1000)])
    result, _, _ = _run(adapter, _scenario(InputAction.tap(100, 100)))
    assert result.success
    assert adapter.actions == [InputAction.tap(100, 100)]
    # Only the post-action poll captured (backward-compatible capture sequence).
    assert adapter.captures == 1


# --------------------------------------------------------------------------- orientation guard


def test_runner_orientation_guard_waits_for_landscape_then_dispatches() -> None:
    adapter = _SizedFrameAdapter([(100, 200), (100, 200), (200, 100)])
    result, _, clock = _run(
        adapter,
        _scenario(InputAction.tap_normalized(0.5, 0.5), orientation=ExpectedOrientation.LANDSCAPE),
    )
    assert result.success, result.steps[0].reason
    # Resolved against the landscape frame, never the stale portrait one.
    assert adapter.actions == [InputAction.tap(100, 50)]
    assert clock.sleeps == [0.5, 0.5]


def test_runner_orientation_guard_fails_cleanly_when_never_matching() -> None:
    adapter = _SizedFrameAdapter([(100, 200)])
    result, _, clock = _run(
        adapter,
        _scenario(
            InputAction.tap_normalized(0.5, 0.5),
            orientation=ExpectedOrientation.LANDSCAPE,
            polling=PollingPolicy(timeout_s=5.0, interval_s=0.5, max_attempts=3),
        ),
    )
    assert not result.success
    step = result.steps[0]
    assert step.reason == ORIENTATION_MISMATCH_REASON
    assert step.attempts == 3
    assert "portrait" in (step.error or "")
    assert adapter.actions == []
    assert adapter.captures == 3
    assert clock.sleeps == [0.5, 0.5]


def test_runner_orientation_guard_respects_timeout_budget() -> None:
    adapter = _SizedFrameAdapter([(100, 200)])
    result, _, clock = _run(
        adapter,
        _scenario(
            InputAction.keyevent("KEYCODE_BACK"),
            orientation=ExpectedOrientation.LANDSCAPE,
            polling=PollingPolicy(timeout_s=1.0, interval_s=0.5, max_attempts=50),
        ),
    )
    assert result.steps[0].reason == ORIENTATION_MISMATCH_REASON
    assert adapter.actions == []
    assert sum(clock.sleeps) <= 1.0 + 1e-9


def test_runner_orientation_any_skips_guard() -> None:
    adapter = _SizedFrameAdapter([(100, 200)])
    result, _, _ = _run(adapter, _scenario(InputAction.keyevent("KEYCODE_BACK")))
    assert result.success
    assert adapter.actions == [InputAction.keyevent("KEYCODE_BACK")]
    assert adapter.captures == 1


# --------------------------------------------------------------------------- detector ROIs


class _RegionRecordingMatcher:
    def __init__(self) -> None:
        self.regions: list[Region | None] = []

    @property
    def backend_name(self) -> str:
        return "recording"

    def match(
        self,
        frame_bytes: bytes,
        template_bytes: bytes,
        *,
        threshold: float = 0.85,
        region: Region | None = None,
    ) -> TemplateMatchResult:
        self.regions.append(region)
        return TemplateMatchResult(matched=True, score=1.0, bbox=region, backend="recording")


def test_detector_resolves_normalized_region_per_frame_resolution() -> None:
    anchor = AnchorSpec(
        name="badge",
        template_bytes=make_png(4, 4),
        normalized_region=NormalizedRegion(0.5, 0.25, 0.25, 0.5),
    )
    matcher = _RegionRecordingMatcher()
    detector = StateDetector((StateSpec(name="s", anchors=(anchor,)),), template_matcher=matcher)
    png = make_png(4, 4)
    detector.detect(Frame(image_bytes=png, width=200, height=100))
    detector.detect(Frame(image_bytes=png, width=400, height=200), reference_resolution=Resolution(1, 1))
    assert matcher.regions == [Region(100, 25, 50, 50), Region(200, 50, 100, 100)]


def test_detector_scales_pixel_region_with_reference_resolution() -> None:
    anchor = AnchorSpec(name="badge", template_bytes=make_png(4, 4), region=Region(10, 10, 20, 20))
    matcher = _RegionRecordingMatcher()
    detector = StateDetector((StateSpec(name="s", anchors=(anchor,)),), template_matcher=matcher)
    frame = Frame(image_bytes=make_png(4, 4), width=200, height=200)
    detector.detect(frame)  # backward compatible: raw pixel region
    detector.detect(frame, reference_resolution=Resolution(100, 100))
    assert matcher.regions == [Region(10, 10, 20, 20), Region(20, 20, 40, 40)]


def test_detector_region_outside_reference_is_non_match_not_whole_frame() -> None:
    anchor = AnchorSpec(name="badge", template_bytes=make_png(4, 4), region=Region(500, 500, 10, 10))
    matcher = _RegionRecordingMatcher()
    detector = StateDetector((StateSpec(name="s", anchors=(anchor,)),), template_matcher=matcher)
    result = detector.detect(
        Frame(image_bytes=make_png(4, 4), width=200, height=200),
        reference_resolution=Resolution(100, 100),
    )
    assert matcher.regions == []
    assert result.status is StateStatus.UNCERTAIN
    assert (result.scores[0].anchor_matches[0].error or "").startswith("region_error")


def test_detector_normalized_region_excludes_decoy_with_real_matcher() -> None:
    marker = (240, 170, 30)
    # Two frames at different resolutions; the marker sits inside the normalized ROI
    # (right half) while an identical decoy sits outside it (left half).
    small = make_png(120, 60, rects=[(80, 20, 12, 12, marker)])
    large = make_png(240, 120, rects=[(170, 50, 12, 12, marker), (20, 50, 12, 12, marker)])
    template = crop_png(small, 80, 20, 12, 12)
    anchor = AnchorSpec(
        name="badge",
        template_bytes=template,
        normalized_region=NormalizedRegion(0.5, 0.0, 0.5, 1.0),
        threshold=0.95,
    )
    detector = StateDetector(
        (StateSpec(name="s", anchors=(anchor,)),), template_matcher=PillowTemplateMatcher()
    )
    res_small = detector.detect(Frame(image_bytes=small, width=120, height=60))
    res_large = detector.detect(Frame(image_bytes=large, width=240, height=120))
    assert res_small.state_name == "s"
    assert res_large.state_name == "s"
    bbox = res_large.scores[0].anchor_matches[0].bbox
    assert bbox is not None and bbox.x >= 120


# --------------------------------------------------------------------------- matching


def test_select_best_scale_candidate_skips_unit_scale_and_picks_best() -> None:
    evaluated: list[float] = []

    def evaluate(scale: float) -> _ScaleCandidate | None:
        evaluated.append(scale)
        if scale > 1.2:
            return None  # template would not fit
        score = {0.85: 0.97, 1.15: 0.6}.get(scale, 0.3)
        return _ScaleCandidate(score=score, x=1, y=2, width=10, height=10, scale=scale)

    best = select_best_scale_candidate(evaluate, (0.75, 0.85, 0.92, 1.0, 1.08, 1.15, 1.25))
    assert 1.0 not in evaluated
    assert evaluated == [0.75, 0.85, 0.92, 1.08, 1.15, 1.25]
    assert best is not None and best.scale == 0.85 and best.score == 0.97


def test_select_best_scale_candidate_returns_none_when_nothing_fits() -> None:
    assert select_best_scale_candidate(lambda _s: None, (0.75, 1.25)) is None


def _textured_frame() -> bytes:
    img = Image.new("RGB", (220, 160), (12, 16, 24))
    pixels = img.load()
    for y in range(160):
        for x in range(220):
            pixels[x, y] = ((x * 7 + y * 3) % 256, (x * 2 + y * 11) % 256, (x * y) % 256)
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _rescale_png(png: bytes, factor: float) -> bytes:
    with Image.open(BytesIO(png)) as img:
        w, h = img.size
        resized = img.convert("RGB").resize(
            (round(w * factor), round(h * factor)), Image.Resampling.BICUBIC
        )
        buf = BytesIO()
        resized.save(buf, format="PNG")
        return buf.getvalue()


@pytest.mark.skipif(not opencv_available(), reason="cv2/numpy not installed (NOT_RUN)")
@pytest.mark.parametrize("authored_scale", [1 / 0.85, 1 / 1.15])
def test_opencv_multi_scale_matches_scaled_template(authored_scale: float) -> None:
    from agent.visual_automation.vision.matching import OpenCvTemplateMatcher

    frame = make_png(
        240,
        180,
        rects=[
            (60, 50, 20, 30, (240, 170, 30)),
            (82, 54, 14, 10, (30, 200, 90)),
            (70, 84, 30, 6, (200, 40, 160)),
        ],
    )
    template = _rescale_png(crop_png(frame, 56, 46, 48, 48), authored_scale)
    matcher = OpenCvTemplateMatcher(enable_feature_fallback=False)
    direct_only = OpenCvTemplateMatcher(enable_multi_scale=False, enable_feature_fallback=False)

    baseline = direct_only.match(frame, template, threshold=0.9)
    result = matcher.match(frame, template, threshold=0.9)
    assert result.matched, result
    assert result.method == "multi_scale"
    assert result.score > baseline.score
    assert result.bbox is not None
    assert abs(result.bbox.x - 56) <= 3 and abs(result.bbox.y - 46) <= 3
    assert abs(result.bbox.width - 48) <= 3


@pytest.mark.skipif(not opencv_available(), reason="cv2/numpy not installed (NOT_RUN)")
def test_opencv_exact_match_keeps_direct_fast_path() -> None:
    from agent.visual_automation.vision.matching import OpenCvTemplateMatcher

    frame = _textured_frame()
    template = crop_png(frame, 40, 30, 32, 32)
    result = OpenCvTemplateMatcher().match(frame, template, threshold=0.95)
    assert result.matched and result.method == "direct" and result.scale == 1.0
    assert result.bbox == Region(40, 30, 32, 32)


def test_template_match_result_defaults_are_backward_compatible() -> None:
    result = TemplateMatchResult(matched=True, score=1.0, bbox=None, backend="x")
    assert result.method == "direct" and result.scale == 1.0


# --------------------------------------------------------------------------- loader


def _scenario_dict(**top: Any) -> dict[str, Any]:
    data: dict[str, Any] = {
        "name": "m2c",
        "states": [{"name": "home", "anchors": [{"name": "t", "kind": "ocr", "ocr_text": "GO"}]}],
        "steps": [{"name": "s1", "action": {"kind": "noop"}, "expected_after_states": ["home"]}],
    }
    data.update(top)
    return data


@pytest.mark.parametrize("key", ["normalized_region", "region"])
def test_ignore_region_null_wrapper_rejected(key: str) -> None:
    with pytest.raises(ScenarioConfigError, match="not null"):
        parse_scenario_dict(_scenario_dict(ignore_regions=[{key: None}]))


def test_ignore_region_wrappers_still_parse() -> None:
    spec = parse_scenario_dict(
        _scenario_dict(
            ignore_regions=[
                {"normalized_region": {"x": 0.0, "y": 0.0, "width": 0.5, "height": 0.1}},
                {"region": {"x": 1, "y": 2, "width": 3, "height": 4}},
            ]
        )
    )
    assert spec.ignore_regions == (NormalizedRegion(0.0, 0.0, 0.5, 0.1), Region(1, 2, 3, 4))


def test_detector_forbidden_anchor_uses_resolved_normalized_region() -> None:
    # Forbidden anchors also use resolved normalized ROIs (veto stays region-scoped).
    anchor = AnchorSpec(
        name="popup",
        role=AnchorRole.FORBIDDEN,
        template_bytes=make_png(4, 4),
        normalized_region=NormalizedRegion(0.0, 0.0, 0.5, 0.5),
    )
    required = AnchorSpec(name="req", template_bytes=make_png(4, 4))
    matcher = _RegionRecordingMatcher()
    detector = StateDetector(
        (StateSpec(name="s", anchors=(required, anchor)),), template_matcher=matcher
    )
    detector.detect(Frame(image_bytes=make_png(4, 4), width=100, height=60))
    assert matcher.regions == [None, Region(0, 0, 50, 30)]


def test_pillow_pyramid_finds_a_large_template_at_an_uneven_offset() -> None:
    """Large templates are located on reduced copies; the reported spot and score stay exact."""
    from io import BytesIO

    from PIL import Image, ImageDraw

    from agent.visual_automation.vision.matching import PillowTemplateMatcher

    screen = Image.new("RGB", (900, 600), (12, 18, 40))
    draw = ImageDraw.Draw(screen)
    for i in range(60):
        x, y = (i * 137) % 860, (i * 89) % 570
        draw.rectangle((x, y, x + 9 + i % 23, y + 5 + i % 17), fill=((i * 53) % 256, (i * 91) % 256, (i * 29) % 256))

    def png(image: Image.Image) -> bytes:
        buf = BytesIO()
        image.save(buf, format="PNG")
        return buf.getvalue()

    for x, y in ((333, 207), (0, 1), (701, 499)):  # the last one touches the far corner
        template = screen.crop((x, y, x + 199, y + 101))
        template.putpixel((0, 0), (1, 2, 3))  # defeats the exact first-row shortcut
        result = PillowTemplateMatcher().match(png(screen), png(template), threshold=0.9)
        assert (result.bbox.x, result.bbox.y) == (x, y)
        assert result.matched and result.score > 0.9999


def test_pillow_pyramid_finds_a_few_letters_on_a_plain_background() -> None:
    """Between two skipped coarse positions the letters blur away and every wrong place looks as good (real iPad)."""
    from io import BytesIO

    from PIL import Image, ImageDraw

    from agent.visual_automation.vision.matching import PillowTemplateMatcher

    screen = Image.new("RGB", (560, 380), (13, 20, 33))
    draw = ImageDraw.Draw(screen)
    draw.rectangle((0, 193, 560, 380), fill=(30, 47, 80))
    for x in range(20, 300, 16):  # thin strokes, 4 px off the skipped-position grid
        draw.rectangle((x, 104, x + 3, 146), fill=(240, 244, 250))
        draw.rectangle((x, 226, x + 2, 258), fill=(240, 244, 250))

    def png(image: Image.Image) -> bytes:
        buf = BytesIO()
        image.save(buf, format="PNG")
        return buf.getvalue()

    for x, y in ((100, 100), (102, 102), (101, 99)):
        template = screen.crop((x, y, x + 360, y + 180))
        template.putpixel((0, 0), (1, 2, 3))  # defeats the exact first-row shortcut
        result = PillowTemplateMatcher().match(png(screen), png(template), threshold=0.78)
        assert (result.bbox.x, result.bbox.y) == (x, y)
        assert result.score > 0.9999
