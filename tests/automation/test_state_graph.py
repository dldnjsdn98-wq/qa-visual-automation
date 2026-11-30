"""Phase 6 State Graph and goto_state navigation tests (AC-P6-01, AC-P6-02, AC-P6-03)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from agent.visual_automation import (
    ActionRecorder,
    AdapterCapabilities,
    AnchorKind,
    AnchorRole,
    AnchorSpec,
    BlackBoxPolicyError,
    CheckpointPublishError,
    DeviceInfo,
    Frame,
    InputAction,
    PillowTemplateMatcher,
    PollingPolicy,
    Region,
    ScenarioConfigError,
    StateDetector,
    StateSpec,
    UnknownStateError,
    UnreachableStateError,
    generate_scenario_draft,
)
from agent.visual_automation.cli import main as cli_main
from agent.visual_automation.graph import (
    GraphPath,
    GraphTransition,
    PathPlan,
    StateGraph,
    StateNavigator,
    load_state_graph,
    load_state_graph_json,
)

from .conftest import crop_png, make_png


class _FakeClock:
    def __init__(self) -> None:
        self.now = 0.0
        self.sleeps: list[float] = []

    def monotonic(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds


class _ScriptedAdapter:
    def __init__(
        self,
        frames: list[bytes],
        *,
        width: int = 160,
        height: int = 120,
        serial: str = "emulator-5554",
        black_box_only: bool = True,
    ) -> None:
        self._frames = list(frames)
        self._index = 0
        self._width = width
        self._height = height
        self._serial = serial
        self._caps = AdapterCapabilities(adapter_kind="mock_blackbox", black_box_only=black_box_only)
        self.actions: list[InputAction] = []

    @property
    def adapter_id(self) -> str:
        return self._serial

    @property
    def capabilities(self) -> AdapterCapabilities:
        return self._caps

    def list_devices(self) -> list[DeviceInfo]:
        return [DeviceInfo(serial=self._serial, state="device", transport="mock")]

    def capture_screenshot(self) -> Frame:
        idx = min(self._index, len(self._frames) - 1)
        self._index += 1
        return Frame(
            image_bytes=self._frames[idx],
            width=self._width,
            height=self._height,
            device_id=self._serial,
            adapter_kind=self._caps.adapter_kind,
        )

    def perform_action(self, action: InputAction) -> None:
        self.actions.append(action)


def _four_screen_fixture():
    lobby_png = make_png(160, 120, bg_rgb=(15, 20, 30), rects=[(16, 16, 26, 20, (40, 200, 90))])
    shop_png = make_png(160, 120, bg_rgb=(15, 20, 30), rects=[(96, 20, 28, 22, (240, 170, 30))])
    checkout_png = make_png(160, 120, bg_rgb=(15, 20, 30), rects=[(56, 76, 36, 24, (70, 150, 240))])
    promo_png = make_png(160, 120, bg_rgb=(15, 20, 30), rects=[(60, 44, 34, 24, (220, 45, 70))])
    uncertain_png = make_png(160, 120, bg_rgb=(15, 20, 30))

    states = (
        StateSpec(
            name="lobby",
            anchors=(
                AnchorSpec(
                    name="lobby_mark",
                    role=AnchorRole.REQUIRED,
                    kind=AnchorKind.TEMPLATE,
                    template_bytes=crop_png(lobby_png, 16, 16, 26, 20),
                    region=Region(10, 10, 38, 32),
                    threshold=0.95,
                ),
            ),
        ),
        StateSpec(
            name="shop",
            anchors=(
                AnchorSpec(
                    name="shop_mark",
                    role=AnchorRole.REQUIRED,
                    kind=AnchorKind.TEMPLATE,
                    template_bytes=crop_png(shop_png, 96, 20, 28, 22),
                    region=Region(90, 14, 40, 34),
                    threshold=0.95,
                ),
            ),
        ),
        StateSpec(
            name="checkout",
            anchors=(
                AnchorSpec(
                    name="checkout_mark",
                    role=AnchorRole.REQUIRED,
                    kind=AnchorKind.TEMPLATE,
                    template_bytes=crop_png(checkout_png, 56, 76, 36, 24),
                    region=Region(50, 70, 48, 36),
                    threshold=0.95,
                ),
            ),
        ),
        StateSpec(
            name="promo_modal",
            anchors=(
                AnchorSpec(
                    name="promo_mark",
                    role=AnchorRole.REQUIRED,
                    kind=AnchorKind.TEMPLATE,
                    template_bytes=crop_png(promo_png, 60, 44, 34, 24),
                    region=Region(54, 38, 46, 36),
                    threshold=0.95,
                ),
            ),
        ),
    )
    return lobby_png, shop_png, checkout_png, promo_png, uncertain_png, states


def test_state_graph_dijkstra_cost_tiebreaking_and_errors(tmp_path: Path) -> None:
    edges = [
        # Direct expensive path: cost 10.0
        GraphTransition("lobby", "checkout", InputAction.tap(10, 10), cost=10.0, name="direct_expensive"),
        # Cheaper multi-hop path: 2.0 + 3.0 = 5.0
        GraphTransition("lobby", "shop", InputAction.tap(20, 20), cost=2.0, name="enter_shop"),
        GraphTransition("shop", "checkout", InputAction.tap(30, 30), cost=3.0, name="go_checkout"),
        # Equal-cost alternative with MORE hops (2.0 + 1.0 + 2.0 = 5.0): tie-breaker must prefer fewer hops
        GraphTransition("shop", "cart", InputAction.tap(40, 40), cost=1.0, name="enter_cart"),
        GraphTransition("cart", "checkout", InputAction.tap(50, 50), cost=2.0, name="cart_checkout"),
    ]
    graph = StateGraph(edges, states=["lobby", "shop", "cart", "checkout", "isolated_island"])

    path = graph.find_path("lobby", "checkout")
    assert path.states == ("lobby", "shop", "checkout")
    assert path.total_cost == pytest.approx(5.0)
    assert [e.label for e in path.transitions] == ["enter_shop", "go_checkout"]

    # Deterministic tie-breaking independent of edge insertion order
    reversed_graph = StateGraph(list(reversed(edges)), states=["lobby", "shop", "cart", "checkout", "isolated_island"])
    assert reversed_graph.find_path("lobby", "checkout").states == ("lobby", "shop", "checkout")

    # Self-target returns zero-cost empty transition sequence
    self_path = graph.find_path("lobby", "lobby")
    assert self_path.transitions == ()
    assert self_path.total_cost == 0.0
    assert self_path.states == ("lobby",)

    # Unreachable vs unregistered errors are strictly separated
    with pytest.raises(UnreachableStateError):
        graph.find_path("lobby", "isolated_island")

    with pytest.raises(UnknownStateError):
        graph.find_path("lobby", "nonexistent")

    with pytest.raises(UnknownStateError):
        graph.find_path("nonexistent", "lobby")

    # Invalid costs rejected
    for bad_cost in (-0.1, float("nan"), float("inf"), float("-inf"), True):
        with pytest.raises(ScenarioConfigError):
            GraphTransition("lobby", "shop", InputAction.tap(1, 1), cost=bad_cost)  # type: ignore[arg-type]

    # JSON loader round-trip & NUL byte guard
    graph_json = tmp_path / "graph.json"
    graph_json.write_text(
        json.dumps(
            {
                "states": ["lobby", "shop", "isolated"],
                "transitions": [
                    {
                        "from_state": "lobby",
                        "to_state": "shop",
                        "action": {"kind": "tap", "x": 20, "y": 20},
                        "cost": 1.5,
                        "name": "to_shop",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    loaded = load_state_graph_json(graph_json)
    assert loaded.find_path("lobby", "shop").total_cost == pytest.approx(1.5)
    with pytest.raises(UnreachableStateError):
        loaded.find_path("lobby", "isolated")

    with pytest.raises(ScenarioConfigError, match="NUL"):
        load_state_graph_json("bad\x00graph.json")


def test_state_graph_can_be_built_from_phase5_candidates_json(tmp_path: Path) -> None:
    lobby_png, shop_png, checkout_png, _, _, states = _four_screen_fixture()
    detector = StateDetector(states, template_matcher=PillowTemplateMatcher())
    rec_adapter = _ScriptedAdapter([lobby_png, shop_png, shop_png, checkout_png])
    recorder = ActionRecorder(
        rec_adapter,
        tmp_path / "recordings",
        session_name="graph_seed",
        recording_id="rec-graph-01",
        detector=detector,
    )
    recorder.record_step(InputAction.tap(20, 20), step_name="to_shop")
    recorder.record_step(InputAction.tap(100, 30), step_name="to_checkout")
    session = recorder.finalize()

    draft = generate_scenario_draft(session.recording_dir, tmp_path / "draft")
    graph = StateGraph.from_candidates_json(draft.candidates_path)
    path = graph.find_path("lobby", "checkout")
    assert path.states == ("lobby", "shop", "checkout")


def test_goto_state_validates_every_transition_with_bounded_polling(tmp_path: Path) -> None:
    lobby_png, shop_png, checkout_png, _, uncertain_png, states = _four_screen_fixture()
    clock = _FakeClock()
    detector = StateDetector(states, template_matcher=PillowTemplateMatcher())
    graph = StateGraph(
        [
            GraphTransition("lobby", "checkout", InputAction.tap(1, 1), cost=10.0, name="slow_direct"),
            GraphTransition("lobby", "shop", InputAction.tap(20, 20), cost=1.5, name="enter_shop"),
            GraphTransition("shop", "checkout", InputAction.tap(100, 30), cost=2.0, name="enter_checkout"),
        ]
    )

    # Initial detect=lobby; after tap1 poll sees uncertain(loading) -> shop; after tap2 sees checkout
    adapter = _ScriptedAdapter([lobby_png, uncertain_png, shop_png, checkout_png])
    debug_dir = tmp_path / "nav_debug"
    navigator = StateNavigator(
        adapter,
        detector,
        graph,
        polling=PollingPolicy(timeout_s=5.0, interval_s=0.5, max_attempts=4),
        debug_dir=debug_dir,
        spool_root=tmp_path / "captures",
        clock=clock.monotonic,
        waiter=clock.sleep,
    )

    result = navigator.goto_state("checkout")
    assert result.success is True
    assert result.reason == "target_reached"
    assert result.start_state == "lobby"
    assert result.final_state == "checkout"
    assert result.total_cost == pytest.approx(3.5)
    assert len(result.transitions_executed) == 2
    assert result.transitions_executed[0].poll_attempts == 2
    assert result.transitions_executed[1].poll_attempts == 1
    assert adapter.actions == [InputAction.tap(20, 20), InputAction.tap(100, 30)]
    assert clock.sleeps == [0.5]
    assert result.report_path is not None and result.report_path.is_file()
    # Saved report must carry the same non-null report_path as the returned result.
    saved = json.loads(result.report_path.read_text(encoding="utf-8"))
    assert saved["report_path"] is not None
    assert Path(saved["report_path"]) == result.report_path
    assert saved["report_path"] == result.to_dict()["report_path"]


def test_graph_subpackage_exports_and_flat_aliases() -> None:
    import agent.visual_automation as top
    import agent.visual_automation.graph as graph_pkg

    assert PathPlan is GraphPath
    for name in (
        "GraphTransition",
        "PathPlan",
        "StateGraph",
        "load_state_graph",
        "load_state_graph_json",
        "NavigationEvent",
        "NavigationResult",
        "StateNavigator",
    ):
        assert name in graph_pkg.__all__
        assert getattr(top, name) is getattr(graph_pkg, name)


def test_load_state_graph_accepts_json_file(tmp_path: Path) -> None:
    graph_json = tmp_path / "graph.json"
    graph_json.write_text(
        json.dumps(
            {
                "transitions": [
                    {"from_state": "a", "to_state": "b", "action": {"kind": "tap", "x": 1, "y": 2}},
                ]
            }
        ),
        encoding="utf-8",
    )
    assert load_state_graph(graph_json).find_path("a", "b").states == ("a", "b")


def _record_phase5_candidates(tmp_path: Path):
    lobby_png, shop_png, checkout_png, _, _, states = _four_screen_fixture()
    detector = StateDetector(states, template_matcher=PillowTemplateMatcher())
    recorder = ActionRecorder(
        _ScriptedAdapter([lobby_png, shop_png, shop_png, checkout_png]),
        tmp_path / "recordings",
        session_name="e2e_seed",
        recording_id="rec-e2e-01",
        detector=detector,
    )
    recorder.record_step(InputAction.tap(20, 20), step_name="to_shop")
    recorder.record_step(InputAction.tap(100, 30), step_name="to_checkout")
    session = recorder.finalize()
    draft = generate_scenario_draft(session.recording_dir, tmp_path / "draft")
    return draft, (lobby_png, shop_png, checkout_png), states, detector


def test_end_to_end_recording_draft_candidates_to_goto_state(tmp_path: Path) -> None:
    draft, (lobby_png, shop_png, checkout_png), _, detector = _record_phase5_candidates(tmp_path)

    graph = StateGraph.from_candidates_json(draft.candidates_path)
    clock = _FakeClock()
    adapter = _ScriptedAdapter([lobby_png, shop_png, checkout_png])
    navigator = StateNavigator(
        adapter,
        detector,
        graph,
        polling=PollingPolicy(timeout_s=2.0, interval_s=0.2, max_attempts=3),
        debug_dir=tmp_path / "e2e_nav",
        clock=clock.monotonic,
        waiter=clock.sleep,
    )
    result = navigator.goto_state("checkout")
    assert result.success is True
    assert result.reason == "target_reached"
    assert result.start_state == "lobby"
    assert result.final_state == "checkout"
    assert adapter.actions == [InputAction.tap(20, 20), InputAction.tap(100, 30)]
    saved = json.loads(result.report_path.read_text(encoding="utf-8"))
    assert saved["report_path"] == str(result.report_path)
    assert saved["success"] is True


def test_cli_goto_state_candidates_end_to_end_and_mutual_exclusivity(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    import agent.visual_automation.cli as cli_module

    draft, (lobby_png, shop_png, checkout_png), _, _ = _record_phase5_candidates(tmp_path)
    capsys.readouterr()

    # Scenario JSON (states only) consumed by the CLI's StateDetector.
    templates = tmp_path / "scn" / "templates"
    templates.mkdir(parents=True)
    marks = {
        "lobby": (lobby_png, (16, 16, 26, 20), (10, 10, 38, 32)),
        "shop": (shop_png, (96, 20, 28, 22), (90, 14, 40, 34)),
        "checkout": (checkout_png, (56, 76, 36, 24), (50, 70, 48, 36)),
    }
    scenario_states = []
    for name, (png, (x, y, w, h), (rx, ry, rw, rh)) in marks.items():
        (templates / f"{name}.png").write_bytes(crop_png(png, x, y, w, h))
        scenario_states.append(
            {
                "name": name,
                "anchors": [
                    {
                        "name": f"{name}_mark",
                        "template_path": f"templates/{name}.png",
                        "threshold": 0.95,
                        "region": {"x": rx, "y": ry, "width": rw, "height": rh},
                    }
                ],
            }
        )
    scenario_path = tmp_path / "scn" / "scenario.json"
    scenario_path.write_text(
        json.dumps(
            {
                "name": "e2e_cli",
                "states": scenario_states,
                "steps": [{"name": "noop", "action": {"kind": "noop"}, "expected_after_states": ["lobby"]}],
            }
        ),
        encoding="utf-8",
    )

    adapter = _ScriptedAdapter([lobby_png, shop_png, checkout_png])
    monkeypatch.setattr(cli_module, "AdbBlackBoxAdapter", lambda **_kw: adapter)

    debug_dir = tmp_path / "cli_nav"
    exit_code = cli_main(
        [
            "goto-state",
            "--candidates",
            str(draft.candidates_path),
            "--scenario",
            str(scenario_path),
            "--target",
            "checkout",
            "--matcher",
            "pillow",
            "--interval-s",
            "0.01",
            "--debug-dir",
            str(debug_dir),
        ]
    )
    assert exit_code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["success"] is True
    assert payload["final_state"] == "checkout"
    assert payload["report_path"] is not None
    assert json.loads(Path(payload["report_path"]).read_text(encoding="utf-8"))["report_path"] == payload["report_path"]
    assert adapter.actions == [InputAction.tap(20, 20), InputAction.tap(100, 30)]

    # Mutual exclusivity: both graph file and --candidates -> clean config error (exit 2).
    graph_json = tmp_path / "graph.json"
    graph_json.write_text(json.dumps({"transitions": []}), encoding="utf-8")
    both = cli_main(
        [
            "goto-state",
            str(graph_json),
            "--candidates",
            str(draft.candidates_path),
            "--scenario",
            str(scenario_path),
            "--target",
            "checkout",
        ]
    )
    assert both == 2
    assert json.loads(capsys.readouterr().err)["error"] == "ScenarioConfigError"

    # Neither source -> same clean error.
    neither = cli_main(["goto-state", "--scenario", str(scenario_path), "--target", "checkout"])
    assert neither == 2
    assert json.loads(capsys.readouterr().err)["error"] == "ScenarioConfigError"


def test_goto_state_recovers_from_unexpected_state_by_replanning(tmp_path: Path) -> None:
    lobby_png, shop_png, checkout_png, promo_png, _, states = _four_screen_fixture()
    clock = _FakeClock()
    detector = StateDetector(states, template_matcher=PillowTemplateMatcher())
    graph = StateGraph(
        [
            GraphTransition("lobby", "shop", InputAction.tap(20, 20), cost=1.0, name="enter_shop"),
            GraphTransition("shop", "checkout", InputAction.tap(100, 30), cost=1.0, name="enter_checkout"),
            GraphTransition("promo_modal", "shop", InputAction.keyevent("KEYCODE_BACK"), cost=0.5, name="dismiss_promo"),
        ]
    )

    # Initial=lobby; tap enter_shop unexpectedly lands on promo_modal (polls 2x -> fails);
    # navigator replans promo_modal -> shop -> checkout and succeeds!
    adapter = _ScriptedAdapter([lobby_png, promo_png, promo_png, shop_png, checkout_png])
    debug_dir = tmp_path / "nav_replan"
    navigator = StateNavigator(
        adapter,
        detector,
        graph,
        polling=PollingPolicy(timeout_s=2.0, interval_s=0.5, max_attempts=2),
        max_recovery_attempts=2,
        debug_dir=debug_dir,
        clock=clock.monotonic,
        waiter=clock.sleep,
    )

    result = navigator.goto_state("checkout")
    assert result.success is True
    assert result.final_state == "checkout"
    assert len(result.recovery_events) == 1
    assert result.recovery_events[0].strategy == "replan_from_observed_state"
    assert result.recovery_events[0].observed_state == "promo_modal"
    assert result.recovery_events[0].new_path_states == ("promo_modal", "shop", "checkout")
    assert adapter.actions == [
        InputAction.tap(20, 20),
        InputAction.keyevent("KEYCODE_BACK"),
        InputAction.tap(100, 30),
    ]
    # Diagnostic PNG + JSON saved for the mismatch and replan events
    assert any(p.suffix == ".png" and p.read_bytes() == promo_png for p in result.debug_artifacts)
    assert any(p.suffix == ".json" for p in result.debug_artifacts)


def test_goto_state_bounded_recovery_on_uncertain_state_and_exhaustion(tmp_path: Path) -> None:
    lobby_png, shop_png, _, _, uncertain_png, states = _four_screen_fixture()
    detector = StateDetector(states, template_matcher=PillowTemplateMatcher())
    graph = StateGraph(
        [GraphTransition("lobby", "shop", InputAction.tap(20, 20), cost=1.0, name="enter_shop")]
    )

    # 1) Recovery action succeeds after uncertain screen -> returns to lobby -> reaches shop
    adapter_ok = _ScriptedAdapter([lobby_png, uncertain_png, uncertain_png, lobby_png, shop_png])
    nav_ok = StateNavigator(
        adapter_ok,
        detector,
        graph,
        polling=PollingPolicy(timeout_s=2.0, interval_s=0.2, max_attempts=2),
        max_recovery_attempts=2,
        recovery_actions=[InputAction.keyevent("KEYCODE_BACK")],
        debug_dir=tmp_path / "nav_rec_ok",
        clock=_FakeClock().monotonic,
        waiter=_FakeClock().sleep,
    )
    res_ok = nav_ok.goto_state("shop")
    assert res_ok.success is True
    assert len(res_ok.recovery_events) == 1
    assert res_ok.recovery_events[0].strategy == "recovery_action"
    assert adapter_ok.actions == [
        InputAction.tap(20, 20),
        InputAction.keyevent("KEYCODE_BACK"),
        InputAction.tap(20, 20),
    ]

    # 2) Permanently stuck on uncertain screen -> respects max_recovery_attempts and writes diagnostics
    adapter_stuck = _ScriptedAdapter([lobby_png, uncertain_png])
    stuck_dir = tmp_path / "nav_stuck"
    nav_stuck = StateNavigator(
        adapter_stuck,
        detector,
        graph,
        polling=PollingPolicy(timeout_s=1.0, interval_s=0.2, max_attempts=2),
        max_recovery_attempts=2,
        recovery_actions=[InputAction.keyevent("KEYCODE_BACK")],
        debug_dir=stuck_dir,
        clock=_FakeClock().monotonic,
        waiter=_FakeClock().sleep,
    )
    res_stuck = nav_stuck.goto_state("shop")
    assert res_stuck.success is False
    assert res_stuck.reason == "recovery_budget_exceeded"
    assert len(res_stuck.recovery_events) == 2
    assert len(res_stuck.debug_artifacts) >= 4
    assert res_stuck.report_path is not None and res_stuck.report_path.is_file()
    report_json = json.loads(res_stuck.report_path.read_text(encoding="utf-8"))
    assert report_json["reason"] == "recovery_budget_exceeded"


def test_goto_state_security_and_cli_spool_isolation(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    lobby_png, _, _, _, _, states = _four_screen_fixture()
    detector = StateDetector(states, template_matcher=PillowTemplateMatcher())
    graph = StateGraph([GraphTransition("lobby", "shop", InputAction.tap(20, 20), cost=1.0)])
    spool = tmp_path / "captures"
    spool.mkdir()

    # Non-black-box adapter rejected by default
    with pytest.raises(BlackBoxPolicyError):
        StateNavigator(_ScriptedAdapter([lobby_png], black_box_only=False), detector, graph)

    # debug_dir inside spool_root rejected
    with pytest.raises(CheckpointPublishError, match="outside uploader spool_root"):
        StateNavigator(
            _ScriptedAdapter([lobby_png]),
            detector,
            graph,
            debug_dir=spool / "nav_debug",
            spool_root=spool,
        )

    # CLI goto-state rejects debug_dir inside spool_root before loading files or invoking ADB
    exit_code = cli_main(
        [
            "goto-state",
            str(tmp_path / "missing_graph.json"),
            "--scenario",
            str(tmp_path / "missing_scenario.json"),
            "--target",
            "shop",
            "--debug-dir",
            str(spool / "bad_debug"),
            "--spool-root",
            str(spool),
        ]
    )
    assert exit_code == 2
    err = json.loads(capsys.readouterr().err)
    assert err["error"] == "CheckpointPublishError"
    assert not (spool / "bad_debug").exists()
