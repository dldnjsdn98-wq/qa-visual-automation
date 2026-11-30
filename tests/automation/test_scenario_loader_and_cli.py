"""Tests for JSON scenario loader and lightweight CLI."""

from __future__ import annotations

import json
from pathlib import Path
from uuid import uuid4

import pytest

from agent.visual_automation import ScenarioConfigError, load_scenario_json
from agent.visual_automation.cli import main as cli_main

from .conftest import make_png


def test_load_scenario_json_and_cli_validate(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    templates_dir = tmp_path / "templates"
    templates_dir.mkdir()
    tmpl_path = templates_dir / "lobby.png"
    tmpl_path.write_bytes(make_png(20, 16, bg_rgb=(40, 200, 90)))

    scenario_path = tmp_path / "lobby_check.json"
    scenario_payload = {
        "name": "lobby_smoke",
        "ambiguity_margin": 0.05,
        "states": [
            {
                "name": "lobby",
                "anchors": [
                    {
                        "name": "play_btn",
                        "role": "required",
                        "kind": "template",
                        "template_path": "templates/lobby.png",
                        "threshold": 0.9,
                        "region": {"x": 0, "y": 0, "width": 60, "height": 40},
                    }
                ],
            }
        ],
        "steps": [
            {
                "name": "verify_lobby",
                "action": {"kind": "noop"},
                "expected_after_states": ["lobby"],
                "polling": {"timeout_s": 5.0, "interval_s": 0.5, "max_attempts": 5},
                "checkpoint": {
                    "name": "lobby_cp",
                    "project_id": str(uuid4()),
                    "build_id": str(uuid4()),
                    "locale_id": str(uuid4()),
                    "category_id": str(uuid4()),
                    "situation_id": str(uuid4()),
                },
            }
        ],
    }
    scenario_path.write_text(json.dumps(scenario_payload), encoding="utf-8")

    spec = load_scenario_json(scenario_path)
    assert spec.name == "lobby_smoke"
    assert spec.states[0].anchors[0].template_path == tmpl_path.resolve()

    exit_code = cli_main(["validate-scenario", str(scenario_path), "--matcher", "pillow"])
    assert exit_code == 0
    out = json.loads(capsys.readouterr().out)
    assert out["valid"] is True
    assert out["scenario"] == "lobby_smoke"
    assert out["checkpoints"] == 1
    assert out["matcher_backend"] == "pillow_fallback"


def test_scenario_loader_blocks_template_path_traversal(tmp_path: Path) -> None:
    sub = tmp_path / "scenarios"
    sub.mkdir()
    outside = tmp_path / "secret.png"
    outside.write_bytes(make_png(16, 16))

    scenario_path = sub / "escape.json"
    scenario_path.write_text(
        json.dumps(
            {
                "name": "bad_escape",
                "states": [
                    {
                        "name": "s1",
                        "anchors": [
                            {
                                "name": "a1",
                                "template_path": "../secret.png",
                            }
                        ],
                    }
                ],
                "steps": [
                    {
                        "name": "step1",
                        "action": {"kind": "noop"},
                        "expected_after_states": ["s1"],
                    }
                ],
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(ScenarioConfigError, match="escapes scenario base directory"):
        load_scenario_json(scenario_path)


def test_scenario_loader_rejects_undefined_state_reference(tmp_path: Path) -> None:
    scenario_path = tmp_path / "bad_ref.json"
    scenario_path.write_text(
        json.dumps(
            {
                "name": "bad_ref",
                "states": [
                    {
                        "name": "lobby",
                        "anchors": [{"name": "ocr1", "kind": "ocr", "ocr_text": "Play"}],
                    }
                ],
                "steps": [
                    {
                        "name": "step1",
                        "action": {"kind": "tap", "x": 10, "y": 20},
                        "expected_after_states": ["nonexistent_state"],
                    }
                ],
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(ScenarioConfigError, match="undefined state"):
        load_scenario_json(scenario_path)


def test_cli_returns_exit_2_on_missing_scenario_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    missing = tmp_path / "missing.json"
    exit_code = cli_main(["validate-scenario", str(missing)])
    assert exit_code == 2
    err = json.loads(capsys.readouterr().err)
    assert err["error"] == "ScenarioConfigError"


def test_scenario_loader_rejects_nul_byte_in_template_path(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    scenario_path = tmp_path / "nul_path.json"
    scenario_path.write_text(
        json.dumps(
            {
                "name": "nul_case",
                "states": [
                    {
                        "name": "s1",
                        "anchors": [{"name": "a1", "template_path": "templates/a\x00b.png"}],
                    }
                ],
                "steps": [
                    {
                        "name": "step1",
                        "action": {"kind": "noop"},
                        "expected_after_states": ["s1"],
                    }
                ],
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(ScenarioConfigError, match="NUL"):
        load_scenario_json(scenario_path)

    exit_code = cli_main(["validate-scenario", str(scenario_path)])
    assert exit_code == 2
    err = json.loads(capsys.readouterr().err)
    assert err["error"] == "ScenarioConfigError"


def test_cli_run_rejects_debug_dir_inside_spool_before_init_spool(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    scenario_path = tmp_path / "simple.json"
    scenario_path.write_text(
        json.dumps(
            {
                "name": "cli_order_check",
                "states": [
                    {
                        "name": "lobby",
                        "anchors": [{"name": "ocr1", "kind": "ocr", "ocr_text": "Play"}],
                    }
                ],
                "steps": [
                    {
                        "name": "step1",
                        "action": {"kind": "noop"},
                        "expected_after_states": ["lobby"],
                    }
                ],
            }
        ),
        encoding="utf-8",
    )

    spool_root = tmp_path / "captures_uninit"
    exit_code = cli_main(
        [
            "run",
            str(scenario_path),
            "--spool-root",
            str(spool_root),
            "--backend-origin",
            "http://127.0.0.1:8001",
            "--init-spool",
            "--debug-dir",
            str(spool_root / "debug"),
            "--matcher",
            "pillow",
        ]
    )
    assert exit_code == 2
    err = json.loads(capsys.readouterr().err)
    assert err["error"] == "CheckpointPublishError"
    assert not spool_root.exists()
    assert not (spool_root / "binding.json").exists()


