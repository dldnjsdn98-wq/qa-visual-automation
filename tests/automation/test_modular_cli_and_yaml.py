"""Phase 4 modular layout, unified `python -m agent` router, new CLI subcommands, YAML scenarios."""

from __future__ import annotations

import importlib
import json
from pathlib import Path
import re

import pytest

from agent.visual_automation import Frame
from agent.visual_automation.core.models import AdapterCapabilities

from .conftest import crop_png, make_png

REPO_ROOT = Path(__file__).resolve().parents[2]
PACKAGE_ROOT = REPO_ROOT / "agent" / "visual_automation"


# --------------------------------------------------------------------------- layout


def test_modular_subpackages_expose_expected_symbols() -> None:
    core = importlib.import_module("agent.visual_automation.core")
    adapters = importlib.import_module("agent.visual_automation.adapters")
    vision = importlib.import_module("agent.visual_automation.vision")
    execution = importlib.import_module("agent.visual_automation.execution")
    top = importlib.import_module("agent.visual_automation")

    for name in ("ScenarioSpec", "InputAction", "ScenarioConfigError", "StateGraphError", "Frame"):
        assert hasattr(core, name)
    for name in (
        "DeviceAdapter",
        "ExternalGameAdapterBase",
        "enforce_black_box_adapter",
        "AdbBlackBoxAdapter",
        "MAX_ADB_INPUT_TEXT_LENGTH",
        "parse_adb_devices_output",
    ):
        assert hasattr(adapters, name)
    for name in (
        "StateDetector",
        "OcrHook",
        "TemplateMatcher",
        "OpenCvTemplateMatcher",
        "PillowTemplateMatcher",
        "clamp_unit_score",
        "create_default_matcher",
    ):
        assert hasattr(vision, name)
    for name in (
        "ScenarioRunner",
        "UploadSpoolCheckpointSink",
        "assert_path_outside_spool",
        "assert_debug_dir_outside_spool",
        "load_scenario",
        "load_scenario_json",
    ):
        assert hasattr(execution, name)

    recording = importlib.import_module("agent.visual_automation.recording")
    graph = importlib.import_module("agent.visual_automation.graph")
    for name in ("ActionRecorder", "RecordingReplayer", "generate_scenario_draft", "load_recording"):
        assert hasattr(recording, name)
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
        assert hasattr(graph, name)
    assert top.StateGraph is graph.StateGraph
    assert top.StateNavigator is graph.StateNavigator
    assert top.ActionRecorder is recording.ActionRecorder

    # Top-level re-exports resolve to the very same objects as the subpackages.
    assert top.ScenarioRunner is execution.ScenarioRunner
    assert top.StateDetector is vision.StateDetector
    assert top.AdbBlackBoxAdapter is adapters.AdbBlackBoxAdapter
    assert top.ScenarioSpec is core.ScenarioSpec


def test_visual_automation_never_imports_backend_or_frontend() -> None:
    pattern = re.compile(r"^\s*(?:from|import)\s+(?:backend|frontend)\b", re.MULTILINE)
    offenders = [
        str(path.relative_to(REPO_ROOT))
        for path in PACKAGE_ROOT.rglob("*.py")
        if pattern.search(path.read_text(encoding="utf-8"))
    ]
    assert offenders == []


def test_layer_dependency_direction() -> None:
    """core -> adapters -> vision -> execution; lower layers must not import upper ones."""
    forbidden = {
        "core": ("adapters", "vision", "execution", "recording", "graph"),
        "adapters": ("vision", "execution", "recording", "graph"),
        "vision": ("adapters", "execution", "recording", "graph"),
        "execution": ("recording", "graph"),
        "recording": ("graph",),
    }
    violations: list[str] = []
    for layer, uppers in forbidden.items():
        for path in (PACKAGE_ROOT / layer).glob("*.py"):
            text = path.read_text(encoding="utf-8")
            for upper in uppers:
                if re.search(rf"^\s*from\s+(?:\.\.|agent\.visual_automation\.){upper}\b", text, re.MULTILINE):
                    violations.append(f"{path.name} -> {upper}")
    assert violations == []


# --------------------------------------------------------------------------- router


def test_agent_router_forwards_screenshot_upload(monkeypatch: pytest.MonkeyPatch) -> None:
    import agent.__main__ as router
    import agent.screenshot_upload.__main__ as upload_main

    seen: list[list[str]] = []
    monkeypatch.setattr(upload_main, "main", lambda argv=None: (seen.append(list(argv or [])) or 7))
    assert router.main(["screenshot-upload", "init", "--spool", "x"]) == 7
    assert seen == [["init", "--spool", "x"]]


@pytest.mark.parametrize("command", ["devices", "run-scenario", "screenshot", "detect-state", "record", "replay"])
def test_agent_router_forwards_visual_commands(monkeypatch: pytest.MonkeyPatch, command: str) -> None:
    import agent.__main__ as router
    import agent.visual_automation.cli as cli

    seen: list[list[str]] = []
    monkeypatch.setattr(cli, "main", lambda argv=None: (seen.append(list(argv or [])) or 0))
    assert router.main([command, "--flag", "value"]) == 0
    assert seen == [[command, "--flag", "value"]]


def test_agent_router_rejects_unknown_and_empty(capsys: pytest.CaptureFixture[str]) -> None:
    import agent.__main__ as router

    assert router.main(["bogus"]) == 2
    assert router.main([]) == 2
    assert "usage" in capsys.readouterr().err


# --------------------------------------------------------------------------- CLI


class _FakeAdbAdapter:
    png = make_png(100, 60, bg_rgb=(20, 24, 32), rects=[(10, 10, 30, 20, (200, 50, 50))])

    def __init__(self, *, serial: str | None = None, adb_executable: str = "adb", **_: object) -> None:
        self.serial = serial
        self.capabilities = AdapterCapabilities(adapter_kind="adb_blackbox")

    @property
    def adapter_id(self) -> str:
        return self.serial or "adb:default"

    def capture_screenshot(self) -> Frame:
        return Frame(image_bytes=self.png, width=100, height=60, device_id=self.adapter_id)


@pytest.fixture
def fake_adb(monkeypatch: pytest.MonkeyPatch) -> type[_FakeAdbAdapter]:
    import agent.visual_automation.cli as cli

    monkeypatch.setattr(cli, "AdbBlackBoxAdapter", _FakeAdbAdapter)
    return _FakeAdbAdapter


def test_cli_screenshot_writes_png_atomically(
    tmp_path: Path, fake_adb: type[_FakeAdbAdapter], capsys: pytest.CaptureFixture[str]
) -> None:
    from agent.visual_automation.cli import main

    out = tmp_path / "shots" / "frame.png"
    assert main(["screenshot", "--output", str(out), "--serial", "emulator-5554"]) == 0
    assert out.read_bytes() == fake_adb.png
    assert list(out.parent.glob("*.tmp")) == []
    payload = json.loads(capsys.readouterr().out)
    assert payload["width"] == 100 and payload["height"] == 60
    assert payload["device_id"] == "emulator-5554"


def test_cli_screenshot_rejects_output_inside_spool(
    tmp_path: Path, fake_adb: type[_FakeAdbAdapter], capsys: pytest.CaptureFixture[str]
) -> None:
    from agent.visual_automation.cli import main

    spool = tmp_path / "captures"
    spool.mkdir()
    out = spool / "frame.png"
    assert main(["screenshot", "--output", str(out), "--spool-root", str(spool)]) == 2
    assert not out.exists()
    assert "CheckpointPublishError" in capsys.readouterr().err


def _write_yaml_scenario(tmp_path: Path) -> Path:
    yaml = pytest.importorskip("yaml")
    templates = tmp_path / "templates"
    templates.mkdir()
    (templates / "red.png").write_bytes(crop_png(_FakeAdbAdapter.png, 10, 10, 30, 20))
    spec = {
        "name": "yaml_detect",
        "states": [
            {
                "name": "red_screen",
                "anchors": [
                    {
                        "name": "red_box",
                        "template_path": "templates/red.png",
                        "threshold": 0.9,
                    }
                ],
            }
        ],
        "steps": [
            {"name": "verify", "action": {"kind": "noop"}, "expected_after_states": ["red_screen"]},
        ],
    }
    path = tmp_path / "scenario.yaml"
    path.write_text(yaml.safe_dump(spec), encoding="utf-8")
    return path


def test_cli_detect_state_with_yaml_scenario(
    tmp_path: Path, fake_adb: type[_FakeAdbAdapter], capsys: pytest.CaptureFixture[str]
) -> None:
    from agent.visual_automation.cli import main

    scenario = _write_yaml_scenario(tmp_path)
    assert main(["detect-state", "--scenario", str(scenario), "--matcher", "pillow"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] == "matched"
    assert payload["state_name"] == "red_screen"
    assert payload["scenario"] == "yaml_detect"
    assert payload["matcher_backend"] == "pillow_fallback"


def test_cli_run_scenario_alias_runs_yaml(
    tmp_path: Path, fake_adb: type[_FakeAdbAdapter], capsys: pytest.CaptureFixture[str]
) -> None:
    from agent.visual_automation.cli import main

    scenario = _write_yaml_scenario(tmp_path)
    assert main(["run-scenario", str(scenario), "--matcher", "pillow"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["success"] is True
    assert payload["steps"][0]["detected_state"] == "red_screen"


def test_cli_validate_yaml_scenario(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    from agent.visual_automation.cli import main

    scenario = _write_yaml_scenario(tmp_path)
    assert main(["validate-scenario", str(scenario), "--matcher", "pillow"]) == 0
    assert json.loads(capsys.readouterr().out)["valid"] is True


def test_example_yaml_scenario_is_valid(capsys: pytest.CaptureFixture[str]) -> None:
    pytest.importorskip("yaml")
    from agent.visual_automation import load_scenario
    from agent.visual_automation.cli import main

    example = REPO_ROOT / "scenarios" / "example.yaml"
    spec = load_scenario(example)
    assert spec.name == "example_lobby_check"
    assert [s.name for s in spec.states] == ["lobby"]
    assert main(["validate-scenario", str(example), "--matcher", "pillow"]) == 0
    assert json.loads(capsys.readouterr().out)["valid"] is True
