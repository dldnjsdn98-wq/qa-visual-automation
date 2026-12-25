"""M4 Wave 1 (M4-1a-agent) tests: ``dismiss_popups`` loading, ``popups.py`` budget/tap
resolution, and ``ScenarioRunner`` cooperative cancellation (``cancel_check``).

All tests are device-free: a scripted black-box adapter and a scripted detector model the
screen, plus one end-to-end case with the real ``StateDetector`` + Pillow template matcher.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable

import pytest

from agent.visual_automation import (
    AdapterCapabilities,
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
from agent.visual_automation.core.models import (
    MAX_POPUP_DISMISS_ATTEMPTS,
    ActionKind,
    AnchorMatch,
    DismissPopupSpec,
    StateDetectionResult,
    StateStatus,
)
from agent.visual_automation.execution.popups import (
    MAX_POPUP_DISMISSALS_PER_STEP,
    PopupDismissalBudget,
    resolve_popup_tap,
    try_dismiss_popups,
    validate_max_popup_dismissals,
)
from agent.visual_automation.execution.runner import (
    CANCELLED_REASON,
    ORIENTATION_MISMATCH_REASON,
)
from agent.visual_automation.execution.scenario_loader import load_scenario, parse_scenario_dict

from .conftest import crop_png, make_png


# =========================================================================== helpers

_PNG = make_png(4, 4)
_POPUP_BBOX = Region(60, 300, 80, 40)  # center (100, 320)


class _FakeClock:
    def __init__(self) -> None:
        self.now = 0.0
        self.sleeps: list[float] = []

    def monotonic(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds


class _ScriptAdapter:
    """Black-box adapter modelling a screen as labelled frames.

    ``script`` gives the underlying screen label per capture (last one repeats).
    A popup overlays the screen while ``popup_frames`` captures have not elapsed
    (``popup_frames=None`` -> no time-based popup) and/or until a tap lands when
    ``popup_until_tap`` is set.
    """

    def __init__(
        self,
        script: list[str],
        *,
        sizes: list[tuple[int, int]] | None = None,
        popup_frames: int | None = None,
        popup_until_tap: bool = False,
        on_capture: Callable[[int], None] | None = None,
    ) -> None:
        self._script = list(script)
        self._sizes = list(sizes or [(200, 400)])
        self._popup_frames = popup_frames
        self._popup_until_tap = popup_until_tap
        self._on_capture = on_capture
        self._frames: list[Frame] = []
        self._labels: dict[int, str] = {}
        self.captures = 0
        self.actions: list[InputAction] = []
        self._caps = AdapterCapabilities(adapter_kind="mock_blackbox", black_box_only=True)

    @property
    def adapter_id(self) -> str:
        return "mock-1"

    @property
    def capabilities(self) -> AdapterCapabilities:
        return self._caps

    def list_devices(self) -> list[DeviceInfo]:
        return [DeviceInfo(serial="mock-1", state="device", transport="mock")]

    def _popup_visible(self) -> bool:
        timed = self._popup_frames is not None and self.captures <= self._popup_frames
        return timed or self._popup_until_tap

    def capture_screenshot(self) -> Frame:
        self.captures += 1
        index = self.captures - 1
        label = self._script[min(index, len(self._script) - 1)]
        if self._popup_visible():
            label = "popup"
        width, height = self._sizes[min(index, len(self._sizes) - 1)]
        frame = Frame(image_bytes=_PNG, width=width, height=height, device_id="mock-1")
        self._frames.append(frame)  # keep alive so id() stays unique
        self._labels[id(frame)] = label
        if self._on_capture is not None:
            self._on_capture(self.captures)
        return frame

    def label_of(self, frame: Frame) -> str:
        return self._labels[id(frame)]

    def perform_action(self, action: InputAction) -> None:
        if action.is_normalized:
            raise AssertionError("runner dispatched an unresolved normalized action")
        self.actions.append(action)
        if action.kind is ActionKind.TAP:
            self._popup_until_tap = False

    @property
    def taps(self) -> list[tuple[int | None, int | None]]:
        return [(a.x, a.y) for a in self.actions if a.kind is ActionKind.TAP]


class _ScriptDetector:
    """Duck-typed detector: a frame labelled with a known state name matches it.

    ``evaluate_anchor`` matches popup anchors named in ``popup_anchor_names`` on
    ``popup`` frames, reporting ``bbox`` (``None`` simulates an OCR hit without a box).
    """

    def __init__(
        self,
        adapter: _ScriptAdapter,
        states: tuple[str, ...] = ("home", "next", "done"),
        *,
        popup_anchor_names: frozenset[str] = frozenset({"close_x"}),
        bbox: Region | None = _POPUP_BBOX,
        on_detect: Callable[[str], None] | None = None,
    ) -> None:
        self._adapter = adapter
        self._states = set(states)
        self._popup_anchor_names = popup_anchor_names
        self._bbox = bbox
        self._on_detect = on_detect
        self.detect_calls = 0
        self.anchor_calls: list[str] = []

    def detect(
        self, frame: Frame, *, reference_resolution: Resolution | None = None
    ) -> StateDetectionResult:
        self.detect_calls += 1
        label = self._adapter.label_of(frame)
        if self._on_detect is not None:
            self._on_detect(label)
        if label in self._states:
            return StateDetectionResult(
                status=StateStatus.MATCHED,
                state_name=label,
                confidence=1.0,
                reason="single_state_matched",
                scores=(),
            )
        return StateDetectionResult(
            status=StateStatus.UNCERTAIN,
            state_name=None,
            confidence=0.0,
            reason="no_state_matched",
            scores=(),
        )

    def evaluate_anchor(
        self,
        frame: Frame,
        anchor: AnchorSpec,
        *,
        reference_resolution: Resolution | None = None,
    ) -> AnchorMatch:
        self.anchor_calls.append(anchor.name)
        matched = (
            self._adapter.label_of(frame) == "popup" and anchor.name in self._popup_anchor_names
        )
        return AnchorMatch(
            anchor_name=anchor.name,
            role=anchor.role,
            kind=anchor.kind,
            matched=matched,
            score=1.0 if matched else 0.0,
            threshold=anchor.threshold,
            bbox=self._bbox if matched else None,
            backend="script",
        )


def _ocr_anchor(name: str = "close_x", **kwargs: Any) -> AnchorSpec:
    return AnchorSpec(name=name, kind=AnchorKind.OCR, ocr_text="X", **kwargs)


def _popup(
    name: str = "notice",
    *,
    anchor_name: str = "close_x",
    tap_action: InputAction | None = None,
    max_attempts: int = MAX_POPUP_DISMISS_ATTEMPTS,
    anchor_kwargs: dict[str, Any] | None = None,
) -> DismissPopupSpec:
    return DismissPopupSpec(
        name=name,
        anchor=_ocr_anchor(anchor_name, **(anchor_kwargs or {})),
        tap_action=tap_action,
        max_attempts=max_attempts,
    )


def _states(*names: str) -> tuple[StateSpec, ...]:
    return tuple(StateSpec(name=n, anchors=(_ocr_anchor(f"{n}_a"),)) for n in names)


def _step(
    name: str,
    expected: str,
    *,
    action: InputAction | None = None,
    polling: PollingPolicy | None = None,
    before: tuple[str, ...] = (),
    pre_polling: PollingPolicy | None = None,
) -> ScenarioStep:
    return ScenarioStep(
        name=name,
        action=action or InputAction.noop(),
        expected_after_states=(expected,),
        polling=polling or PollingPolicy(timeout_s=100.0, interval_s=0.5, max_attempts=5),
        expected_before_states=before,
        precondition_polling=pre_polling,
    )


def _scenario(
    steps: tuple[ScenarioStep, ...],
    *,
    popups: tuple[DismissPopupSpec, ...] = (),
    orientation: ExpectedOrientation = ExpectedOrientation.ANY,
) -> ScenarioSpec:
    return ScenarioSpec(
        name="m4",
        states=_states("home", "next", "done"),
        steps=steps,
        expected_orientation=orientation,
        dismiss_popups=popups,
    )


def _runner(adapter: _ScriptAdapter, detector: Any, clock: _FakeClock, **kwargs: Any) -> ScenarioRunner:
    return ScenarioRunner(
        adapter,  # type: ignore[arg-type]
        detector,
        clock=clock.monotonic,
        waiter=clock.sleep,
        **kwargs,
    )


class _Flag:
    """Mutable cancel flag usable as ``cancel_check``; counts consultations."""

    def __init__(self, value: bool = False) -> None:
        self.value = value
        self.calls = 0

    def __call__(self) -> bool:
        self.calls += 1
        return self.value


# =========================================================================== loader


def _popup_scenario_dict(dismiss_popups: Any) -> dict[str, Any]:
    return {
        "name": "popups",
        "states": [{"name": "home", "anchors": [{"name": "h", "kind": "ocr", "ocr_text": "HOME"}]}],
        "steps": [
            {
                "name": "s1",
                "action": {"kind": "noop"},
                "expected_after_states": ["home"],
            }
        ],
        "dismiss_popups": dismiss_popups,
    }


_VALID_POPUPS = [
    {
        "name": "notice",
        "anchor": {
            "name": "close_x",
            "kind": "ocr",
            "ocr_text": "닫기",
            "region": {"x": 10, "y": 20, "width": 30, "height": 40},
        },
        "tap_action": {"kind": "tap", "x": 25, "y": 40},
        "max_attempts": 2,
    },
    {
        "name": "permission",
        "anchor": {
            "name": "deny",
            "kind": "ocr",
            "ocr_text": "Deny",
            "normalized_region": {"x": 0.5, "y": 0.5, "width": 0.25, "height": 0.25},
        },
        "action": {"kind": "tap", "nx": 0.9, "ny": 0.1},
    },
    {
        "name": "ad",
        "anchor": {"name": "ad_close", "kind": "ocr", "ocr_text": "AD"},
    },
]


def _assert_valid_popups(spec: ScenarioSpec) -> None:
    notice, permission, ad = spec.dismiss_popups
    assert isinstance(spec.dismiss_popups, tuple)
    assert notice.name == "notice"
    assert notice.anchor.kind is AnchorKind.OCR
    assert notice.anchor.ocr_text == "닫기"
    assert notice.anchor.region == Region(10, 20, 30, 40)
    assert notice.tap_action == InputAction.tap(25, 40)
    assert notice.max_attempts == 2

    assert permission.anchor.normalized_region == NormalizedRegion(0.5, 0.5, 0.25, 0.25)
    assert permission.tap_action is not None
    assert permission.tap_action.is_normalized
    assert (permission.tap_action.nx, permission.tap_action.ny) == (0.9, 0.1)
    assert permission.max_attempts == MAX_POPUP_DISMISS_ATTEMPTS  # default 3

    assert ad.tap_action is None  # -> anchor center at runtime
    assert ad.max_attempts == 3


def test_loader_parses_dismiss_popups_from_json_file(tmp_path: Path) -> None:
    path = tmp_path / "popups.json"
    path.write_text(json.dumps(_popup_scenario_dict(_VALID_POPUPS), ensure_ascii=False), encoding="utf-8")
    _assert_valid_popups(load_scenario(path))


def test_loader_parses_dismiss_popups_from_yaml_file(tmp_path: Path) -> None:
    yaml = pytest.importorskip("yaml")
    path = tmp_path / "popups.yaml"
    path.write_text(yaml.safe_dump(_popup_scenario_dict(_VALID_POPUPS), allow_unicode=True), encoding="utf-8")
    _assert_valid_popups(load_scenario(path))


def test_loader_resolves_template_popup_anchor_relative_to_scenario(tmp_path: Path) -> None:
    (tmp_path / "templates").mkdir()
    (tmp_path / "templates" / "close.png").write_bytes(make_png(8, 8))
    path = tmp_path / "tpl.json"
    path.write_text(
        json.dumps(
            _popup_scenario_dict(
                [{"name": "notice", "anchor": {"name": "x", "template_path": "templates/close.png"}}]
            )
        ),
        encoding="utf-8",
    )
    (popup,) = load_scenario(path).dismiss_popups
    assert popup.anchor.kind is AnchorKind.TEMPLATE
    assert popup.anchor.template_path == (tmp_path / "templates" / "close.png").resolve()


def test_loader_without_dismiss_popups_defaults_to_empty() -> None:
    data = _popup_scenario_dict(None)
    del data["dismiss_popups"]
    assert parse_scenario_dict(data).dismiss_popups == ()
    assert parse_scenario_dict(_popup_scenario_dict(None)).dismiss_popups == ()


_OCR_ANCHOR = {"name": "a", "kind": "ocr", "ocr_text": "X"}


@pytest.mark.parametrize(
    ("entry", "match"),
    [
        ({"name": "p", "anchor": _OCR_ANCHOR, "max_attempts": 0}, "max_attempts"),
        ({"name": "p", "anchor": _OCR_ANCHOR, "max_attempts": 4}, "max_attempts"),
        ({"name": "p", "anchor": _OCR_ANCHOR, "max_attempts": -1}, "max_attempts"),
        ({"name": "p", "anchor": _OCR_ANCHOR, "max_attempts": True}, "max_attempts"),
        ({"name": "p", "anchor": _OCR_ANCHOR, "max_attempts": "2"}, "max_attempts"),
        ({"name": "p", "anchor": _OCR_ANCHOR, "max_attempts": 2.0}, "max_attempts"),
        ({"name": "p", "anchor": _OCR_ANCHOR, "retries": 1}, "unknown keys"),
        ({"name": "p", "anchor": _OCR_ANCHOR, "tap": {"kind": "tap", "x": 1, "y": 1}}, "unknown keys"),
        (
            {
                "name": "p",
                "anchor": _OCR_ANCHOR,
                "tap_action": {"kind": "tap", "x": 1, "y": 1},
                "action": {"kind": "tap", "x": 1, "y": 1},
            },
            "both tap_action and action",
        ),
        ({"name": "p"}, "anchor is required"),
        ({"name": "p", "anchor": None}, "anchor is required"),
        ({"name": "", "anchor": _OCR_ANCHOR}, "name"),
        ({"anchor": _OCR_ANCHOR}, "name"),
        (
            {"name": "p", "anchor": _OCR_ANCHOR, "tap_action": {"kind": "swipe", "x": 1, "y": 1, "x2": 2, "y2": 2}},
            "tap action",
        ),
        ({"name": "p", "anchor": _OCR_ANCHOR, "tap_action": {"kind": "keyevent", "keycode": "BACK"}}, "tap action"),
        (
            {"name": "p", "anchor": _OCR_ANCHOR, "tap_action": {"kind": "tap", "x": 1, "y": 1, "nx": 0.5, "ny": 0.5}},
            "not both",
        ),
        ({"name": "p", "anchor": _OCR_ANCHOR, "tap_action": {"kind": "tap", "nx": 1.5, "ny": 0.5}}, "nx"),
        ({"name": "p", "anchor": {**_OCR_ANCHOR, "role": "forbidden"}}, "forbidden"),
        ({"name": "p", "anchor": {**_OCR_ANCHOR, "kind": "bogus"}}, "kind is invalid"),
        ("not-a-mapping", "dismiss_popups\\[0\\]"),
    ],
)
def test_loader_rejects_invalid_dismiss_popup_entries(entry: Any, match: str) -> None:
    with pytest.raises(ScenarioConfigError, match=match):
        parse_scenario_dict(_popup_scenario_dict([entry]))


def test_loader_rejects_non_list_and_duplicate_popup_names() -> None:
    with pytest.raises(ScenarioConfigError):
        parse_scenario_dict(_popup_scenario_dict({"name": "p", "anchor": _OCR_ANCHOR}))
    dup = {"name": "p", "anchor": _OCR_ANCHOR}
    with pytest.raises(ScenarioConfigError, match="Duplicate dismiss_popups name"):
        parse_scenario_dict(_popup_scenario_dict([dup, dup]))


def test_loader_rejects_unknown_key_in_yaml_file(tmp_path: Path) -> None:
    pytest.importorskip("yaml")
    path = tmp_path / "bad.yaml"
    path.write_text(
        "name: bad\n"
        "states:\n  - name: home\n    anchors:\n      - {name: h, kind: ocr, ocr_text: HOME}\n"
        "steps:\n  - {name: s1, action: {kind: noop}, expected_after_states: [home]}\n"
        "dismiss_popups:\n  - name: p\n    anchor: {name: a, kind: ocr, ocr_text: X}\n    max_attempts: 4\n",
        encoding="utf-8",
    )
    with pytest.raises(ScenarioConfigError, match="max_attempts"):
        load_scenario(path)


def test_dismiss_popup_spec_direct_validation() -> None:
    anchor = _ocr_anchor()
    assert DismissPopupSpec(name="p", anchor=anchor).max_attempts == 3
    for bad in (0, 4, True, 1.0):
        with pytest.raises(ScenarioConfigError, match="max_attempts"):
            DismissPopupSpec(name="p", anchor=anchor, max_attempts=bad)  # type: ignore[arg-type]
    with pytest.raises(ScenarioConfigError, match="tap action"):
        DismissPopupSpec(name="p", anchor=anchor, tap_action=InputAction.swipe(0, 0, 1, 1))
    with pytest.raises(ScenarioConfigError, match="AnchorSpec"):
        DismissPopupSpec(name="p", anchor="close")  # type: ignore[arg-type]
    with pytest.raises(ScenarioConfigError, match="name"):
        DismissPopupSpec(name="  ", anchor=anchor)
    with pytest.raises(ScenarioConfigError, match="DismissPopupSpec"):
        ScenarioSpec(
            name="s",
            states=_states("home"),
            steps=(_step("s", "home"),),
            dismiss_popups=("notice",),  # type: ignore[arg-type]
        )


# =========================================================================== popups.py


def test_validate_max_popup_dismissals_bounds() -> None:
    assert MAX_POPUP_DISMISSALS_PER_STEP == 3
    for ok in (0, 1, 2, 3):
        assert validate_max_popup_dismissals(ok) == ok
    for bad in (-1, 4, True, 2.0, "3", None):
        with pytest.raises(ScenarioConfigError):
            validate_max_popup_dismissals(bad)  # type: ignore[arg-type]
    with pytest.raises(ScenarioConfigError):
        PopupDismissalBudget(4)


def test_budget_enforces_per_popup_and_per_step_caps() -> None:
    once = _popup("once", max_attempts=1)
    many = _popup("many", max_attempts=3)
    budget = PopupDismissalBudget()
    assert (budget.max_total, budget.remaining, budget.exhausted) == (3, 3, False)

    budget.consume(once)
    assert not budget.can_dismiss(once)  # per-popup cap 1
    with pytest.raises(RuntimeError, match="once"):
        budget.consume(once)
    assert budget.total_used == 1  # rejected consume is not counted

    budget.consume(many)
    budget.consume(many)
    assert budget.exhausted
    assert budget.used_for("many") == 2
    assert not budget.can_dismiss(many)  # per-step total cap 3 wins over many.max_attempts
    with pytest.raises(RuntimeError):
        budget.consume(many)
    assert budget.history == ("once", "many", "many")
    assert budget.remaining == 0


def test_budget_zero_disables_dismissal() -> None:
    budget = PopupDismissalBudget(0)
    assert budget.exhausted
    assert not budget.can_dismiss(_popup())


def _probe(frame_label: str = "popup", **detector_kwargs: Any) -> tuple[_ScriptAdapter, _ScriptDetector, Frame]:
    adapter = _ScriptAdapter([frame_label])
    detector = _ScriptDetector(adapter, **detector_kwargs)
    frame = adapter.capture_screenshot()
    return adapter, detector, frame


def test_try_dismiss_taps_matched_anchor_bbox_center() -> None:
    adapter, detector, frame = _probe()
    budget = PopupDismissalBudget()
    assert try_dismiss_popups(frame, (_popup(),), detector=detector, adapter=adapter, budget=budget) == (
        True,
        "notice",
    )
    assert adapter.taps == [(100, 320)]
    assert budget.history == ("notice",)


def test_try_dismiss_prefers_explicit_pixel_tap_scaled_by_reference() -> None:
    adapter, detector, frame = _probe()  # live frame 200x400
    popup = _popup(tap_action=InputAction.tap(50, 100))
    tapped, _ = try_dismiss_popups(
        frame,
        (popup,),
        detector=detector,
        adapter=adapter,
        budget=PopupDismissalBudget(),
        reference_resolution=Resolution(100, 200),
    )
    assert tapped
    assert adapter.taps == [(100, 200)]  # scaled x2, bbox center ignored


def test_try_dismiss_resolves_normalized_tap_against_live_frame() -> None:
    adapter, detector, frame = _probe()
    popup = _popup(tap_action=InputAction.tap_normalized(0.5, 0.25))
    assert try_dismiss_popups(frame, (popup,), detector=detector, adapter=adapter, budget=PopupDismissalBudget())[0]
    assert adapter.taps == [(100, 100)]
    assert not adapter.actions[0].is_normalized


def test_try_dismiss_without_bbox_falls_back_to_anchor_region_center() -> None:
    adapter, detector, frame = _probe(bbox=None)
    pixel = _popup("pix", anchor_kwargs={"region": Region(20, 40, 40, 20)})
    assert try_dismiss_popups(frame, (pixel,), detector=detector, adapter=adapter, budget=PopupDismissalBudget())[0]
    norm = _popup("norm", anchor_kwargs={"normalized_region": NormalizedRegion(0.5, 0.5, 0.5, 0.5)})
    assert try_dismiss_popups(frame, (norm,), detector=detector, adapter=adapter, budget=PopupDismissalBudget())[0]
    assert adapter.taps == [(40, 50), (150, 300)]


def test_try_dismiss_skips_whole_frame_anchor_without_bbox() -> None:
    adapter, detector, frame = _probe(bbox=None)
    budget = PopupDismissalBudget()
    assert try_dismiss_popups(frame, (_popup(),), detector=detector, adapter=adapter, budget=budget) == (False, None)
    assert adapter.actions == []
    assert budget.total_used == 0  # unsafe arbitrary tap is never counted or dispatched


def test_try_dismiss_clips_bbox_center_into_frame() -> None:
    match = AnchorMatch(
        anchor_name="x", role=AnchorRole.REQUIRED, kind=AnchorKind.OCR, matched=True,
        score=1.0, threshold=0.8, bbox=Region(190, 390, 40, 40),
    )
    tap = resolve_popup_tap(_popup(), match, Resolution(200, 400))
    assert tap == InputAction.tap(199, 399)


def test_try_dismiss_no_match_or_empty_rules_do_not_tap() -> None:
    adapter, detector, frame = _probe("home")
    budget = PopupDismissalBudget()
    assert try_dismiss_popups(frame, (_popup(),), detector=detector, adapter=adapter, budget=budget) == (False, None)
    assert try_dismiss_popups(frame, (), detector=detector, adapter=adapter, budget=budget) == (False, None)
    assert adapter.actions == [] and budget.total_used == 0


def test_try_dismiss_exhausted_budget_does_not_probe() -> None:
    adapter, detector, frame = _probe()
    assert try_dismiss_popups(frame, (_popup(),), detector=detector, adapter=adapter, budget=PopupDismissalBudget(0)) == (
        False,
        None,
    )
    assert detector.anchor_calls == [] and adapter.actions == []


def test_try_dismiss_requires_evaluate_anchor() -> None:
    adapter, _, frame = _probe()

    class _NoProbe:
        def detect(self, frame: Frame, **_: Any) -> None:  # pragma: no cover - not called
            return None

    with pytest.raises(ScenarioConfigError, match="evaluate_anchor"):
        try_dismiss_popups(frame, (_popup(),), detector=_NoProbe(), adapter=adapter, budget=PopupDismissalBudget())  # type: ignore[arg-type]


def test_try_dismiss_taps_first_match_only_and_skips_capped_rule() -> None:
    adapter, detector, frame = _probe(popup_anchor_names=frozenset({"a1", "a2"}))
    first = _popup("first", anchor_name="a1", max_attempts=1)
    second = _popup("second", anchor_name="a2", tap_action=InputAction.tap(5, 5))
    budget = PopupDismissalBudget()
    assert try_dismiss_popups(frame, (first, second), detector=detector, adapter=adapter, budget=budget) == (True, "first")
    assert detector.anchor_calls == ["a1"]  # one tap per call: second rule not even probed
    assert try_dismiss_popups(frame, (first, second), detector=detector, adapter=adapter, budget=budget) == (True, "second")
    assert detector.anchor_calls == ["a1", "a2"]  # capped rule skipped without probing
    assert adapter.taps == [(100, 320), (5, 5)]


def test_try_dismiss_counts_attempt_even_when_tap_raises() -> None:
    adapter, detector, frame = _probe()

    class _Boom:
        def __init__(self) -> None:
            self.calls = 0

        def perform_action(self, action: InputAction) -> None:
            self.calls += 1
            raise RuntimeError("adb down")

    boom = _Boom()
    budget = PopupDismissalBudget()
    for _ in range(5):
        with pytest.raises(RuntimeError):
            try_dismiss_popups(frame, (_popup(),), detector=detector, adapter=boom, budget=budget)
        if budget.exhausted:
            break
    assert boom.calls == 3  # never retried past the cap
    assert try_dismiss_popups(frame, (_popup(),), detector=detector, adapter=boom, budget=budget) == (False, None)


# =========================================================================== runner: popups


def test_runner_dismiss_popup_unblocks_expected_state_on_next_frame() -> None:
    adapter = _ScriptAdapter(["home"], popup_until_tap=True)
    detector = _ScriptDetector(adapter)
    clock = _FakeClock()
    scenario = _scenario(
        (_step("open", "home", polling=PollingPolicy(timeout_s=10.0, interval_s=0.5, max_attempts=1)),),
        popups=(_popup(),),
    )
    result = _runner(adapter, detector, clock).run(scenario)

    assert result.success
    (step,) = result.steps
    assert step.success and step.detected_state == "home"
    assert step.popup_dismissals == ("notice",)
    # max_attempts=1 but the dismissal grants exactly one extra capture for the next frame.
    assert step.attempts == 2 and adapter.captures == 2
    assert adapter.taps == [(100, 320)]


def test_runner_popup_persisting_ten_frames_is_capped_at_three_taps_then_recovers() -> None:
    adapter = _ScriptAdapter(["home"], popup_frames=10)
    detector = _ScriptDetector(adapter)
    clock = _FakeClock()
    scenario = _scenario(
        (_step("open", "home", polling=PollingPolicy(timeout_s=1000.0, interval_s=0.5, max_attempts=20)),),
        popups=(_popup(),),
    )
    result = _runner(adapter, detector, clock).run(scenario)

    (step,) = result.steps
    assert step.success
    assert len(adapter.taps) == 3
    assert step.popup_dismissals == ("notice", "notice", "notice")
    assert adapter.captures == 11  # 10 popup frames, then home on frame 11


def test_runner_popup_persisting_ten_frames_never_exceeds_cap_and_fails() -> None:
    adapter = _ScriptAdapter(["popup"] * 10 + ["blank"], popup_frames=10)
    detector = _ScriptDetector(adapter)
    clock = _FakeClock()
    scenario = _scenario(
        (_step("open", "home", polling=PollingPolicy(timeout_s=1000.0, interval_s=0.5, max_attempts=10)),),
        popups=(_popup("a", max_attempts=3), _popup("b", anchor_name="close_x", max_attempts=3)),
    )
    result = _runner(adapter, detector, clock).run(scenario)

    (step,) = result.steps
    assert not step.success and step.reason == "max_attempts_exceeded"
    assert len(adapter.taps) == 3  # per-step cap across ALL rules
    assert step.popup_dismissals == ("a", "a", "a")
    assert adapter.captures == 13  # 10 attempts + one extra per dismissal (bounded by 3)
    assert result.failed_step == "open"


def test_runner_popup_budget_is_shared_by_precondition_and_post_polls() -> None:
    # Popup covers the first 2 frames (precondition) and frames 3..6 (post-action).
    adapter = _ScriptAdapter(["home", "home", "popup", "popup", "popup", "popup", "next"], popup_frames=6)
    detector = _ScriptDetector(adapter)
    clock = _FakeClock()
    step = _step(
        "go",
        "next",
        action=InputAction.tap(1, 1),
        before=("home",),
        pre_polling=PollingPolicy(timeout_s=100.0, interval_s=0.5, max_attempts=2),
        polling=PollingPolicy(timeout_s=100.0, interval_s=0.5, max_attempts=3),
    )
    result = _runner(adapter, detector, clock).run(_scenario((step,), popups=(_popup(),)))

    (res,) = result.steps
    popup_taps = [t for t in adapter.taps if t == (100, 320)]
    assert len(popup_taps) == 3  # 2 in precondition... capped at 3 for the whole step
    assert res.popup_dismissals == ("notice",) * 3


def test_runner_popup_budget_resets_per_step() -> None:
    adapter = _ScriptAdapter(["home"], popup_frames=None)
    detector = _ScriptDetector(adapter)
    clock = _FakeClock()
    popups_seen: list[int] = []

    def _show_popup(capture: int) -> None:
        popups_seen.append(capture)

    # Each step starts with a popup that clears after one tap.
    class _PerStepPopupAdapter(_ScriptAdapter):
        def __init__(self) -> None:
            super().__init__(["home"])
            self.pending = 0

        def capture_screenshot(self) -> Frame:
            if self.pending:
                self._popup_until_tap = True
                self.pending -= 1
            return super().capture_screenshot()

    adapter = _PerStepPopupAdapter()
    detector = _ScriptDetector(adapter)
    runner = _runner(adapter, detector, clock)
    steps = tuple(
        _step(f"s{i}", "home", polling=PollingPolicy(timeout_s=100.0, interval_s=0.5, max_attempts=10))
        for i in range(2)
    )
    scenario = _scenario(steps, popups=(_popup(max_attempts=3),))
    adapter.pending = 3  # popup reappears for 3 frames in step 1 (3 taps)
    result = runner.run(scenario)
    assert result.success
    assert result.steps[0].popup_dismissals == ("notice",) * 3
    assert result.steps[1].popup_dismissals == ()


def test_poll_for_state_max_popup_dismissals_zero_disables() -> None:
    adapter = _ScriptAdapter(["home"], popup_until_tap=True)
    detector = _ScriptDetector(adapter)
    runner = _runner(adapter, detector, _FakeClock())
    outcome = runner.poll_for_state(
        ("home",),
        PollingPolicy(timeout_s=10.0, interval_s=0.5, max_attempts=3),
        dismiss_popups=(_popup(),),
        max_popup_dismissals=0,
    )
    assert not outcome.matched and outcome.popup_dismissals == ()
    assert adapter.actions == [] and detector.anchor_calls == []
    with pytest.raises(ScenarioConfigError):
        runner.poll_for_state(
            ("home",), PollingPolicy(), dismiss_popups=(_popup(),), max_popup_dismissals=4
        )


def test_popup_dismissal_respects_timeout() -> None:
    adapter = _ScriptAdapter(["home"], popup_frames=100)
    detector = _ScriptDetector(adapter)
    clock = _FakeClock()
    outcome = _runner(adapter, detector, clock).poll_for_state(
        ("home",),
        PollingPolicy(timeout_s=1.0, interval_s=0.5, max_attempts=50),
        dismiss_popups=(_popup(),),
    )
    assert not outcome.matched and outcome.reason == "timeout"
    assert len(outcome.popup_dismissals) <= 3
    assert sum(clock.sleeps) <= 1.0


def test_runner_end_to_end_with_real_template_detector() -> None:
    """Real StateDetector + Pillow matcher: a popup covers the home badge until its X is tapped."""
    w, h = 160, 240
    badge = (10, 10, 30, 30, (40, 200, 60))
    close_rect = (100, 150, 24, 24)
    home_png = make_png(w, h, rects=[badge, (60, 60, 20, 10, (230, 230, 40))])
    checker = [
        (close_rect[0] + i * 6, close_rect[1] + j * 6, 6, 6, (230, 30, 30) if (i + j) % 2 == 0 else (250, 250, 250))
        for i in range(4)
        for j in range(4)
    ]
    popup_png = make_png(w, h, bg_rgb=(90, 90, 110), rects=checker)
    badge_tpl = crop_png(home_png, 10, 10, 30, 30)
    close_tpl = crop_png(popup_png, *close_rect)

    class _ImageAdapter(_ScriptAdapter):
        def __init__(self) -> None:
            super().__init__(["home"], popup_until_tap=True, sizes=[(w, h)])

        def capture_screenshot(self) -> Frame:
            self.captures += 1
            png = popup_png if self._popup_until_tap else home_png
            return Frame(image_bytes=png, width=w, height=h, device_id="mock-1")

        def perform_action(self, action: InputAction) -> None:
            self.actions.append(action)
            x, y, cw, ch = close_rect
            if action.kind is ActionKind.TAP and x <= action.x < x + cw and y <= action.y < y + ch:
                self._popup_until_tap = False

    states = (
        StateSpec(
            name="home",
            anchors=(AnchorSpec(name="badge", template_bytes=badge_tpl, region=Region(0, 0, 60, 60), threshold=0.95),),
        ),
    )
    popup = DismissPopupSpec(
        name="notice",
        anchor=AnchorSpec(name="close_x", template_bytes=close_tpl, threshold=0.95),
    )
    scenario = ScenarioSpec(
        name="e2e",
        states=states,
        steps=(_step("open", "home", polling=PollingPolicy(timeout_s=10.0, interval_s=0.0, max_attempts=2)),),
        dismiss_popups=(popup,),
    )
    adapter = _ImageAdapter()
    detector = StateDetector(states, template_matcher=PillowTemplateMatcher())
    result = _runner(adapter, detector, _FakeClock()).run(scenario)

    assert result.success, result.steps[0].reason
    assert result.steps[0].popup_dismissals == ("notice",)
    (tap,) = adapter.actions
    assert (tap.x, tap.y) == (close_rect[0] + close_rect[2] // 2, close_rect[1] + close_rect[3] // 2)


# =========================================================================== runner: cancel


def test_runner_rejects_non_callable_cancel_check() -> None:
    adapter = _ScriptAdapter(["home"])
    with pytest.raises(ScenarioConfigError, match="cancel_check"):
        _runner(adapter, _ScriptDetector(adapter), _FakeClock(), cancel_check=True)
    runner = _runner(adapter, _ScriptDetector(adapter), _FakeClock())
    with pytest.raises(ScenarioConfigError, match="cancel_check"):
        runner.poll_for_state(("home",), PollingPolicy(), cancel_check="yes")  # type: ignore[arg-type]


def test_poll_for_state_pre_cancelled_never_captures() -> None:
    adapter = _ScriptAdapter(["blank"])
    clock = _FakeClock()
    outcome = _runner(adapter, _ScriptDetector(adapter), clock).poll_for_state(
        ("home",), PollingPolicy(timeout_s=10.0, interval_s=0.5, max_attempts=5), cancel_check=_Flag(True)
    )
    assert (outcome.matched, outcome.reason, outcome.attempts) == (False, CANCELLED_REASON, 0)
    assert adapter.captures == 0 and clock.sleeps == []


def test_poll_for_state_cancel_aborts_before_next_sleep() -> None:
    flag = _Flag()
    adapter = _ScriptAdapter(["blank"], on_capture=lambda n: setattr(flag, "value", n >= 2))
    clock = _FakeClock()
    outcome = _runner(adapter, _ScriptDetector(adapter), clock).poll_for_state(
        ("home",), PollingPolicy(timeout_s=100.0, interval_s=0.5, max_attempts=20), cancel_check=flag
    )
    assert outcome.reason == CANCELLED_REASON and not outcome.matched
    assert outcome.attempts == 2 and adapter.captures == 2
    assert clock.sleeps == [0.5]  # cancelled before the second sleep


def test_poll_for_state_uses_runner_level_cancel_and_override_wins() -> None:
    adapter = _ScriptAdapter(["blank"])
    runner = _runner(adapter, _ScriptDetector(adapter), _FakeClock(), cancel_check=_Flag(True))
    assert runner.poll_for_state(("home",), PollingPolicy(max_attempts=2)).reason == CANCELLED_REASON
    assert adapter.captures == 0
    override = runner.poll_for_state(("home",), PollingPolicy(max_attempts=2), cancel_check=_Flag(False))
    assert override.reason == "max_attempts_exceeded" and adapter.captures == 2


def test_await_orientation_cancel_returns_early() -> None:
    flag = _Flag()
    adapter = _ScriptAdapter(["home"], sizes=[(200, 400)], on_capture=lambda n: setattr(flag, "value", n >= 2))
    clock = _FakeClock()
    runner = _runner(adapter, _ScriptDetector(adapter), clock)
    frame, captures, matched = runner._await_orientation(
        ExpectedOrientation.LANDSCAPE,
        PollingPolicy(timeout_s=100.0, interval_s=0.5, max_attempts=10),
        None,
        cancel_check=flag,
    )
    assert matched is False and captures == 2 and frame is not None
    assert adapter.captures == 2
    assert clock.sleeps == [0.5]


def test_run_step_orientation_cancel_reports_cancelled_not_mismatch(tmp_path: Path) -> None:
    flag = _Flag()
    adapter = _ScriptAdapter(["home"], sizes=[(200, 400)], on_capture=lambda n: setattr(flag, "value", n >= 1))
    clock = _FakeClock()
    debug_dir = tmp_path / "debug"
    runner = _runner(adapter, _ScriptDetector(adapter), clock, debug_dir=debug_dir)
    scenario = _scenario(
        (_step("tap", "home", action=InputAction.tap(5, 5)), _step("after", "home")),
        orientation=ExpectedOrientation.LANDSCAPE,
    )
    result = runner.run(scenario, cancel_check=flag)

    first, second = result.steps
    assert first.reason == CANCELLED_REASON != ORIENTATION_MISMATCH_REASON
    assert first.skipped is False and first.error is None
    assert second.skipped is True and second.reason == CANCELLED_REASON
    assert adapter.actions == []  # never dispatched against an unconfirmed orientation
    assert result.cancelled and not result.success and result.failed_step is None
    assert not debug_dir.exists() or not any(debug_dir.rglob("*"))  # cancellation is not a failure dump


def test_run_scenario_cancel_mid_step_skips_remaining_steps() -> None:
    flag = _Flag()
    # step1 matches "home" on capture 1; step2 polls "blank" frames and gets cancelled.
    adapter = _ScriptAdapter(["home", "blank"], on_capture=lambda n: setattr(flag, "value", n >= 3))
    clock = _FakeClock()
    steps = (_step("s1", "home"), _step("s2", "next"), _step("s3", "done"), _step("s4", "done"))
    result = _runner(adapter, _ScriptDetector(adapter), clock).run_scenario(_scenario(steps), cancel_check=flag)

    assert [s.step_name for s in result.steps] == ["s1", "s2", "s3", "s4"]
    s1, s2, s3, s4 = result.steps
    assert s1.success and not s1.skipped
    assert s2.reason == CANCELLED_REASON and not s2.success and not s2.skipped and s2.attempts == 2
    for skipped in (s3, s4):
        assert skipped.skipped and skipped.reason == CANCELLED_REASON
        assert skipped.attempts == 0 and skipped.elapsed_s == 0.0 and not skipped.success
    assert result.cancelled is True and result.success is False and result.failed_step is None
    assert adapter.captures == 3


def test_run_scenario_pre_cancelled_skips_everything() -> None:
    adapter = _ScriptAdapter(["home"])
    result = _runner(adapter, _ScriptDetector(adapter), _FakeClock()).run_scenario(
        _scenario((_step("a", "home"), _step("b", "home"))), cancel_check=lambda: True
    )
    assert all(s.skipped and s.reason == CANCELLED_REASON for s in result.steps)
    assert len(result.steps) == 2 and result.cancelled and adapter.captures == 0


def test_run_scenario_cancel_between_steps() -> None:
    flag = _Flag()
    adapter = _ScriptAdapter(["home"])
    detector = _ScriptDetector(adapter, on_detect=lambda label: setattr(flag, "value", True))
    result = _runner(adapter, detector, _FakeClock()).run_scenario(
        _scenario((_step("a", "home"), _step("b", "home"), _step("c", "home"))), cancel_check=flag
    )
    a, b, c = result.steps
    assert a.success and a.reason == "step_succeeded"
    assert b.skipped and c.skipped
    assert result.cancelled and result.failed_step is None and adapter.captures == 1


def test_run_cancel_before_action_dispatch() -> None:
    flag = _Flag()
    adapter = _ScriptAdapter(["home"])
    detector = _ScriptDetector(adapter, on_detect=lambda label: setattr(flag, "value", True))
    step = _step(
        "tap",
        "next",
        action=InputAction.tap(3, 3),
        before=("home",),
        pre_polling=PollingPolicy(timeout_s=10.0, interval_s=0.5, max_attempts=1),
    )
    result = _runner(adapter, detector, _FakeClock()).run(_scenario((step,)), cancel_check=flag)
    (res,) = result.steps
    assert res.reason == CANCELLED_REASON and not res.skipped
    assert adapter.actions == []
    assert result.cancelled


def test_cancel_during_popup_dismissal_stops_cleanly() -> None:
    flag = _Flag()
    adapter = _ScriptAdapter(["home"], popup_frames=10)
    original = adapter.perform_action

    def _tap_then_cancel(action: InputAction) -> None:
        original(action)
        flag.value = True

    adapter.perform_action = _tap_then_cancel  # type: ignore[method-assign]
    result = _runner(adapter, _ScriptDetector(adapter), _FakeClock()).run(
        _scenario((_step("open", "home"), _step("next", "next")), popups=(_popup(),)), cancel_check=flag
    )
    first, second = result.steps
    assert first.reason == CANCELLED_REASON and first.popup_dismissals == ("notice",)
    assert second.skipped
    assert len(adapter.taps) == 1 and adapter.captures == 1


def test_cancel_during_detection_skips_popup_dismissal(monkeypatch: pytest.MonkeyPatch) -> None:
    """Cancel flipping during state detection must stop before any popup probe/tap."""
    import agent.visual_automation.execution.runner as runner_module

    dismiss_calls: list[Any] = []
    real_try_dismiss = runner_module.try_dismiss_popups

    def _spy_try_dismiss(*args: Any, **kwargs: Any) -> tuple[bool, str | None]:
        dismiss_calls.append(args)
        return real_try_dismiss(*args, **kwargs)

    monkeypatch.setattr(runner_module, "try_dismiss_popups", _spy_try_dismiss)

    flag = _Flag()
    adapter = _ScriptAdapter(["home"], popup_until_tap=True)  # dismiss_popup anchor visible
    detector = _ScriptDetector(adapter, on_detect=lambda label: setattr(flag, "value", True))
    clock = _FakeClock()
    outcome = _runner(adapter, detector, clock).poll_for_state(
        ("home",),
        PollingPolicy(timeout_s=100.0, interval_s=0.5, max_attempts=5),
        cancel_check=flag,
        dismiss_popups=(_popup(),),
    )

    assert outcome.reason == CANCELLED_REASON and not outcome.matched
    assert outcome.attempts == 1 and adapter.captures == 1
    assert outcome.popup_dismissals == ()
    assert dismiss_calls == [] and detector.anchor_calls == []
    assert adapter.actions == [] and adapter.taps == []  # zero popup taps dispatched
    assert clock.sleeps == []


def test_run_without_cancel_check_is_unchanged() -> None:
    adapter = _ScriptAdapter(["home"])
    result = _runner(adapter, _ScriptDetector(adapter), _FakeClock()).run(_scenario((_step("a", "home"),)))
    assert result.success and result.cancelled is False
    assert result.steps[0].skipped is False and result.steps[0].popup_dismissals == ()
