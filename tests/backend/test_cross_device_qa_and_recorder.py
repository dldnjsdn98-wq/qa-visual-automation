"""Backend integration tests for cross-device Phase 1-3 (recorder export + qa_runner)."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw
import pytest

from agent.visual_automation.adapters import ExternalGameAdapterBase
from agent.visual_automation.core.models import AdapterCapabilities, Frame, InputAction
from agent.visual_automation.execution.scenario_loader import load_scenario
from backend.app.services import qa_runner, recorder


def _png(img: Image.Image) -> bytes:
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


def _textured_button(w: int, h: int, fill: tuple[int, int, int] = (30, 80, 170)) -> Image.Image:
    img = Image.new("RGB", (w, h), fill)
    draw = ImageDraw.Draw(img)
    draw.rectangle((2, 2, w - 3, h - 3), outline=(255, 210, 60), width=3)
    for x in range(8, w - 8, 12):
        draw.line((x, 8, x + 6, h - 8), fill=(110, 230, 255), width=2)
    draw.ellipse((w // 4, h // 4, 3 * w // 4, 3 * h // 4), fill=(240, 90, 50), outline=(255, 255, 255), width=2)
    return img


def _screen(w: int, h: int, btn: Image.Image, cx: int, cy: int, bg: tuple[int, int, int] = (20, 24, 32)) -> bytes:
    canvas = Image.new("RGB", (w, h), bg)
    draw = ImageDraw.Draw(canvas)
    for y in range(0, h, 36):
        draw.line((0, y, w, y), fill=(32, 38, 52), width=1)
    bx = max(0, min(w - btn.width, cx - btn.width // 2))
    by = max(0, min(h - btn.height, cy - btn.height // 2))
    canvas.paste(btn, (bx, by))
    return _png(canvas)


def test_recorder_export_emits_proportional_padding_and_tap_target(tmp_path: Path) -> None:
    rec_root = tmp_path / "recordings"
    scen_root = tmp_path / "scenarios"
    rec_id = "0123456789abcdef0123456789abcdef"
    rec_dir = rec_root / rec_id
    rec_dir.mkdir(parents=True)

    # Simulated 1904x3040 recording with tap_crop + after_anchor
    tap_crop_bytes = _png(_textured_button(180, 180))
    anchor_bytes = _png(_textured_button(360, 180, fill=(40, 130, 70)))
    (rec_dir / "step_01_tap.png").write_bytes(tap_crop_bytes)
    (rec_dir / "step_01_after_anchor.png").write_bytes(anchor_bytes)

    meta = {
        "recording_id": rec_id,
        "name": "Tablet Flow",
        "serial": "tablet-01",
        "platform": "android",
        "status": "stopped",
        "screen_width": 1904,
        "screen_height": 3040,
        "steps": [
            {
                "step_index": 1,
                "name": "tap_start",
                "action": {"kind": "tap", "x": 952, "y": 1520},
                "tap_crop": "step_01_tap.png",
                "tap_crop_region": {"x": 862, "y": 1430, "width": 180, "height": 180},
                "after_anchor": "step_01_after_anchor.png",
                "after_anchor_region": {"x": 772, "y": 900, "width": 360, "height": 180},
                "delay_before_s": 0.5,
            }
        ],
    }
    import json

    (rec_dir / "recording.json").write_text(json.dumps(meta), encoding="utf-8")

    exported = recorder.export_recording_to_scenario(
        rec_id,
        filename="tablet_flow.yaml",
        scenario_name="Tablet Flow",
        recordings_root=rec_root,
        scenarios_root=scen_root,
    )
    yaml_path = scen_root / exported["filename"]
    spec = load_scenario(yaml_path)

    # Phase 1: proportional anchor search padding (6% of 1904 = 114px, > fixed 48px)
    anchor_reg = spec.states[0].anchors[0].region
    assert anchor_reg is not None
    expected_pad = round(1904 * 0.06)
    assert anchor_reg.width == 360 + 2 * expected_pad
    assert anchor_reg.height == 180 + 2 * expected_pad

    # Phase 2: Find-then-Tap exported on tap step with fallback action kept intact
    step = spec.steps[0]
    assert step.tap_target is not None
    assert step.tap_target.template_path is not None
    assert step.tap_target.template_path.is_file()
    assert step.tap_target.region is not None
    expected_tap_pad = round(1904 * 0.14)
    assert step.tap_target.region.width == 180 + 2 * expected_tap_pad
    assert step.action.kind.value == "tap"


def test_qa_runner_tap_target_aspect_baseline_isolation_and_cross_aspect_guard(tmp_path: Path) -> None:
    scen_root = tmp_path / "scenarios"
    runs_root = tmp_path / "qa_runs"
    tpl_dir = scen_root / "templates"
    tpl_dir.mkdir(parents=True)

    tap_btn = _textured_button(100, 50)
    done_badge = _textured_button(90, 60, fill=(35, 135, 85))
    (tpl_dir / "tap_btn.png").write_bytes(_png(tap_btn))
    (tpl_dir / "done_badge.png").write_bytes(_png(done_badge))

    scenario_yaml = """
name: Cross Device QA
ui_scale_mode: stretch
reference_resolution:
  width: 480
  height: 760
states:
  - name: done_state
    anchors:
      - name: done_anchor
        role: required
        template_path: templates/done_badge.png
        threshold: 0.78
steps:
  - name: tap_button
    action:
      kind: tap
      x: 240
      y: 380
    tap_target:
      name: play_target
      role: required
      template_path: templates/tap_btn.png
      threshold: 0.78
    expected_after_states: [done_state]
    polling:
      timeout_s: 2.0
      interval_s: 0.0
      max_attempts: 2
    watch_regions:
      - name: visual_hud
        normalized_region: {x: 0.1, y: 0.1, width: 0.4, height: 0.15}
        check_visual: true
        check_ocr: false
      - name: gold_ocr
        normalized_region: {x: 0.5, y: 0.1, width: 0.4, height: 0.15}
        check_visual: true
        check_ocr: true
        expected_text: "500G"
"""
    (scen_root / "cross.yaml").write_text(scenario_yaml.strip(), encoding="utf-8")

    # 16:10 device frames (480x760)
    f16_before = Frame(_screen(480, 760, tap_btn, 240, 380), 480, 760)
    f16_after = Frame(_screen(480, 760, done_badge, 240, 380, bg=(24, 30, 44)), 480, 760)

    # 20:9 device frames (270x600) — button scaled (~0.66x) and shifted downward to y=360
    s20 = 0.66
    btn_20 = tap_btn.resize((round(100 * s20), round(50 * s20)), Image.Resampling.LANCZOS)
    done_20 = done_badge.resize((round(90 * s20), round(60 * s20)), Image.Resampling.LANCZOS)
    f20_before = Frame(_screen(270, 600, btn_20, 145, 360), 270, 600)
    f20_after = Frame(_screen(270, 600, done_20, 135, 300, bg=(60, 28, 36)), 270, 600)

    # 1) Save 16:10 baseline and pin it
    base_16 = qa_runner.execute_qa_run(
        serial="tablet-16x10",
        scenario_filename="cross.yaml",
        mode="baseline",
        adapter=_ScriptedAdapter(frames=[f16_before, f16_after]),
        ocr_extractor=lambda _png, _reg, language="ko": ("500G", None),
        scenarios_root=scen_root,
        runs_root=runs_root,
    )
    assert base_16["summary"]["status"] == "BASELINE_SAVED"
    assert base_16["aspect_ratio_bucket"] == "portrait_16x10"
    assert base_16["steps"][0]["tap_mode"] == "visual_target"
    qa_runner.pin_baseline(base_16["run_id"], pinned=True, runs_root=runs_root)

    # 2) Compare on 20:9 device with ONLY 16:10 baseline available -> Find-then-Tap works + diff protected!
    adapter_20 = _ScriptedAdapter(frames=[f20_before, f20_after])
    cmp_cross = qa_runner.execute_qa_run(
        serial="phone-20x9",
        scenario_filename="cross.yaml",
        mode="compare",
        adapter=adapter_20,
        ocr_extractor=lambda _png, _reg, language="ko": ("500G", None),
        scenarios_root=scen_root,
        runs_root=runs_root,
    )
    assert cmp_cross["baseline_run_id"] == base_16["run_id"]
    assert cmp_cross["aspect_ratio_bucket"] == "portrait_20x9"
    assert cmp_cross["cross_device_aspect_mismatch"] is True
    assert cmp_cross["steps"][0]["tap_mode"] == "visual_target"
    assert abs((adapter_20.actions[0].y or 0) - 360) <= 3
    assert cmp_cross["steps"][0]["full_diff"]["aspect_ratio_mismatch"] is True
    assert cmp_cross["steps"][0]["full_diff"]["visual_changed"] is False
    rois_by_name = {r["name"]: r for r in cmp_cross["steps"][0]["rois"]}
    assert rois_by_name["visual_hud"]["status"] == "CROSS_DEVICE_UNVERIFIED"
    assert rois_by_name["gold_ocr"]["status"] == "CROSS_DEVICE_UNVERIFIED"
    assert cmp_cross["summary"]["cross_device_unverified_rois"] == 2
    assert cmp_cross["summary"]["regression_rois"] == 0
    assert cmp_cross["summary"]["status"] == "UNCHANGED"
    assert "보류" in cmp_cross["summary"]["headline"]

    # 3) OCR expected_text failure on 20:9 MUST still trigger REGRESSION!
    cmp_ocr_fail = qa_runner.execute_qa_run(
        serial="phone-20x9",
        scenario_filename="cross.yaml",
        mode="compare",
        adapter=_ScriptedAdapter(frames=[f20_before, f20_after]),
        ocr_extractor=lambda _png, _reg, language="ko": ("0G", None),
        scenarios_root=scen_root,
        runs_root=runs_root,
    )
    assert cmp_ocr_fail["summary"]["status"] == "REGRESSION"
    assert cmp_ocr_fail["summary"]["regression_rois"] == 1

    # 4) Save a 20:9 baseline and pin it -> must NOT unpin 16:10 baseline (separate aspect buckets)
    base_20 = qa_runner.execute_qa_run(
        serial="phone-20x9",
        scenario_filename="cross.yaml",
        mode="baseline",
        adapter=_ScriptedAdapter(frames=[f20_before, f20_after]),
        ocr_extractor=lambda _png, _reg, language="ko": ("500G", None),
        scenarios_root=scen_root,
        runs_root=runs_root,
    )
    pin_20 = qa_runner.pin_baseline(base_20["run_id"], pinned=True, runs_root=runs_root)
    assert pin_20["unpinned_run_ids"] == []

    # 5) Auto-compare on 20:9 now selects the 20:9 baseline (zero aspect mismatch, UNCHANGED)!
    cmp_matched_20 = qa_runner.execute_qa_run(
        serial="phone-20x9",
        scenario_filename="cross.yaml",
        mode="compare",
        adapter=_ScriptedAdapter(frames=[f20_before, f20_after]),
        ocr_extractor=lambda _png, _reg, language="ko": ("500G", None),
        scenarios_root=scen_root,
        runs_root=runs_root,
    )
    assert cmp_matched_20["baseline_run_id"] == base_20["run_id"]
    assert cmp_matched_20["cross_device_aspect_mismatch"] is False
    assert cmp_matched_20["summary"]["status"] == "UNCHANGED"
    assert cmp_matched_20["summary"]["unchanged_rois"] == 2

    # 6) Auto-compare on 16:10 still selects the 16:10 baseline!
    cmp_matched_16 = qa_runner.execute_qa_run(
        serial="tablet-16x10",
        scenario_filename="cross.yaml",
        mode="compare",
        adapter=_ScriptedAdapter(frames=[f16_before, f16_after]),
        ocr_extractor=lambda _png, _reg, language="ko": ("500G", None),
        scenarios_root=scen_root,
        runs_root=runs_root,
    )
    assert cmp_matched_16["baseline_run_id"] == base_16["run_id"]
    assert cmp_matched_16["cross_device_aspect_mismatch"] is False
    assert cmp_matched_16["summary"]["status"] == "UNCHANGED"


def test_recorder_export_skips_edge_clamped_and_flat_tap_targets(tmp_path: Path) -> None:
    import json

    rec_root = tmp_path / "recordings"
    scen_root = tmp_path / "scenarios"
    rec_id = "fedcba9876543210fedcba9876543210"
    rec_dir = rec_root / rec_id
    rec_dir.mkdir(parents=True)

    anchor_bytes = _png(_textured_button(200, 100, fill=(40, 120, 70)))
    textured_tap = _png(_textured_button(108, 120))
    flat_tap = _png(Image.new("RGB", (108, 120), (35, 35, 40)))
    (rec_dir / "step_01_after_anchor.png").write_bytes(anchor_bytes)
    (rec_dir / "step_01_tap.png").write_bytes(textured_tap)
    (rec_dir / "step_02_after_anchor.png").write_bytes(anchor_bytes)
    (rec_dir / "step_02_tap.png").write_bytes(flat_tap)

    meta = {
        "recording_id": rec_id,
        "name": "Edge And Flat Guards",
        "serial": "phone-01",
        "platform": "android",
        "status": "stopped",
        "screen_width": 1080,
        "screen_height": 2400,
        "steps": [
            {
                # Edge-clamped corner tap at x=1060: crop spans 972..1080 (center=1026, drift=34px)
                "step_index": 1,
                "name": "corner_close",
                "action": {"kind": "tap", "x": 1060, "y": 80},
                "tap_crop": "step_01_tap.png",
                "tap_crop_region": {"x": 972, "y": 20, "width": 108, "height": 120},
                "after_anchor": "step_01_after_anchor.png",
                "after_anchor_region": {"x": 400, "y": 400, "width": 200, "height": 100},
                "delay_before_s": 0.2,
            },
            {
                # Centered tap on flat blank area (stddev == 0)
                "step_index": 2,
                "name": "flat_dismiss",
                "action": {"kind": "tap", "x": 540, "y": 1200},
                "tap_crop": "step_02_tap.png",
                "tap_crop_region": {"x": 486, "y": 1140, "width": 108, "height": 120},
                "after_anchor": "step_02_after_anchor.png",
                "after_anchor_region": {"x": 400, "y": 400, "width": 200, "height": 100},
                "delay_before_s": 0.2,
            },
        ],
    }
    (rec_dir / "recording.json").write_text(json.dumps(meta), encoding="utf-8")

    exported = recorder.export_recording_to_scenario(
        rec_id,
        filename="edge_flat.yaml",
        scenario_name="Edge Flat",
        recordings_root=rec_root,
        scenarios_root=scen_root,
    )
    spec = load_scenario(scen_root / exported["filename"])
    assert spec.steps[0].tap_target is None  # edge-clamped skipped -> exact coordinate kept
    assert spec.steps[1].tap_target is None  # low-texture skipped -> no false match drift


def test_resolve_baseline_prefers_compatible_aspect_across_bucket_boundary(tmp_path: Path) -> None:
    import json
    from agent.visual_automation.core.coordinates import Resolution

    runs_root = tmp_path / "qa_runs"
    for run_id, w, h, ts in (
        ("a" * 32, 1904, 3040, "2026-12-13T10:00:00Z"),  # portrait_16x10 (incompatible with 20:9)
        ("b" * 32, 1080, 2460, "2026-12-13T09:00:00Z"),  # portrait_21x9 (compatible with 1080x2400: 2.4% diff)
    ):
        d = runs_root / run_id
        d.mkdir(parents=True)
        (d / "report.json").write_text(
            json.dumps(
                {
                    "run_id": run_id,
                    "mode": "baseline",
                    "scenario_filename": "cross.yaml",
                    "platform": "android",
                    "screen_size": {"width": w, "height": h},
                    "pinned": run_id == "a" * 32,  # even when 16:10 is pinned, compatible 21:9 wins!
                    "created_at": ts,
                    "summary": {"status": "BASELINE_SAVED"},
                }
            ),
            encoding="utf-8",
        )

    chosen_id, _ = qa_runner._resolve_baseline(
        runs_root,
        "cross.yaml",
        None,
        "android",
        target_screen_size=Resolution(1080, 2400),
    )
    assert chosen_id == "b" * 32


def test_scenarios_validate_summary_reports_ui_scale_mode_and_tap_targets(tmp_path: Path, monkeypatch) -> None:
    from fastapi.testclient import TestClient
    from backend.app.main import app
    from backend.app.api.v1 import scenarios as scen_api

    monkeypatch.setattr(scen_api, "scenarios_root", lambda: tmp_path)
    content = """
name: ui_scale_summary_demo
ui_scale_mode: expand
states:
  - name: s1
    anchors:
      - name: a1
        role: required
        kind: ocr
        ocr_text: "OK"
steps:
  - name: step1
    action: {kind: tap, x: 100, y: 200}
    tap_target:
      name: t1
      role: required
      kind: ocr
      ocr_text: "PLAY"
    expected_after_states: [s1]
    polling: {timeout_s: 2.0, interval_s: 0.2, max_attempts: 3}
"""
    res = TestClient(app).post("/api/v1/scenarios/validate", json={"format": "yaml", "content": content})
    assert res.status_code == 200
    body = res.json()
    assert body["valid"] is True
    assert body["summary"]["ui_scale_mode"] == "expand"
    assert body["summary"]["tap_targets"] == 1


def test_recorder_export_persists_ui_scale_mode_via_service_and_api(tmp_path: Path, monkeypatch) -> None:
    import json
    from fastapi.testclient import TestClient
    from backend.app.main import app

    rec_root = tmp_path / "recordings"
    scen_root = tmp_path / "scenarios"
    rec_id = "e" * 32
    rec_dir = rec_root / rec_id
    rec_dir.mkdir(parents=True)
    scen_root.mkdir(parents=True)

    anchor_bytes = _png(Image.new("RGB", (200, 100), color=(40, 100, 200)))
    (rec_dir / "step_01_after_anchor.png").write_bytes(anchor_bytes)
    meta = {
        "recording_id": rec_id,
        "name": "Unity Expand Export",
        "serial": "phone-01",
        "platform": "android",
        "status": "stopped",
        "screen_width": 1080,
        "screen_height": 2400,
        "steps": [
            {
                "step_index": 1,
                "name": "tap_play",
                "action": {"kind": "tap", "x": 540, "y": 1200},
                "after_anchor": "step_01_after_anchor.png",
                "after_anchor_region": {"x": 400, "y": 400, "width": 200, "height": 100},
                "delay_before_s": 0.2,
            }
        ],
    }
    (rec_dir / "recording.json").write_text(json.dumps(meta), encoding="utf-8")

    # Service default (stretch) omits ui_scale_mode key from YAML while returning 'stretch'
    default_res = recorder.export_recording_to_scenario(
        rec_id,
        filename="default_scale.yaml",
        recordings_root=rec_root,
        scenarios_root=scen_root,
    )
    assert default_res["ui_scale_mode"] == "stretch"
    assert "ui_scale_mode:" not in (scen_root / "default_scale.yaml").read_text(encoding="utf-8")

    # API with explicit ui_scale_mode="expand" writes ui_scale_mode to YAML and reloads identically
    monkeypatch.setenv("QA_RECORDINGS_ROOT", str(rec_root))
    monkeypatch.setenv("QA_SCENARIOS_ROOT", str(scen_root))
    res = TestClient(app).post(
        f"/api/v1/recordings/{rec_id}/export-scenario",
        json={"filename": "unity_expand.yaml", "ui_scale_mode": "expand"},
    )
    assert res.status_code == 200
    assert res.json()["ui_scale_mode"] == "expand"
    spec = load_scenario(scen_root / "unity_expand.yaml")
    assert spec.ui_scale_mode.value == "expand"
