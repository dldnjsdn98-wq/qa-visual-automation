"""Tests for Module 5 visual macro recording API and repeat/replay QA runs."""
from __future__ import annotations

import io
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

from backend.app.main import app
from backend.app.services import qa_runner, recorder


def _make_png(color: tuple[int, int, int], text_block: tuple[int, int, int] = (255, 220, 60)) -> bytes:
    img = Image.new("RGB", (640, 360), color)
    draw = ImageDraw.Draw(img)
    draw.rectangle((80, 40, 300, 120), fill=text_block)
    draw.rectangle((380, 200, 560, 290), fill=(40, 180, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture()
def isolated_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    rec_root = tmp_path / "recordings"
    scen_root = tmp_path / "scenarios"
    runs_root = tmp_path / "qa_runs"
    monkeypatch.setenv("QA_RECORDINGS_ROOT", str(rec_root))
    monkeypatch.setenv("QA_SCENARIOS_ROOT", str(scen_root))
    monkeypatch.setenv("QA_RUNS_ROOT", str(runs_root))

    frames = [
        _make_png((15, 20, 50), (255, 200, 50)),
        _make_png((20, 45, 70), (100, 240, 140)),
        _make_png((45, 20, 65), (255, 110, 160)),
    ]
    idx = {"n": 0}
    sent_actions: list[dict] = []

    def fake_capture(_serial: str):
        png = frames[min(idx["n"], len(frames) - 1)]
        idx["n"] += 1
        return png, 640, 360

    def fake_send(_serial: str, action):
        sent_actions.append(action.to_dict())
        return {"ok": True}

    monkeypatch.setattr(recorder, "CAPTURE_FN", fake_capture)
    monkeypatch.setattr(recorder, "SEND_INPUT_FN", fake_send)
    before = set(recorder._SESSIONS)
    yield {"rec_root": rec_root, "scen_root": scen_root, "runs_root": runs_root, "sent": sent_actions}
    # Never leak background capture threads from a failed test into later tests.
    with recorder._SESSIONS_LOCK:
        leaked = [recorder._SESSIONS.pop(k) for k in list(recorder._SESSIONS) if k not in before]
    for session in leaked:
        session.stop_event.set()
        if session.thread is not None:
            session.thread.join(timeout=5.0)


def test_recording_lifecycle_edit_media_and_export(isolated_env):
    client = TestClient(app)

    # 1. Start recording
    r = client.post("/api/v1/recordings/start", json={"serial": "DEV1", "name": "상점 매크로", "package_name": "com.qavisual.startapquest"})
    assert r.status_code == 200, r.text
    started = r.json()
    rec_id = started["recording_id"]
    assert started["status"] == "recording"
    assert len(started["frames"]) == 1

    # 2. Record tap and keyevent actions
    r1 = client.post(f"/api/v1/recordings/{rec_id}/action", json={"kind": "tap", "x": 200, "y": 90, "name": "open_shop", "settle_ms": 0})
    assert r1.status_code == 200, r1.text
    step1 = r1.json()
    assert step1["step_index"] == 1
    assert step1["tap_crop"] == "step_01_tap_crop.png"
    assert step1["after_anchor"] == "step_01_after_anchor.png"
    assert step1["delay_before_s"] >= 0.0

    r2 = client.post(f"/api/v1/recordings/{rec_id}/action", json={"kind": "keyevent", "keycode": "BACK", "settle_ms": 0})
    assert r2.status_code == 200, r2.text
    assert len(isolated_env["sent"]) == 2

    # 3. Stop recording -> generates animated WebP video
    stop = client.post(f"/api/v1/recordings/{rec_id}/stop", json={})
    assert stop.status_code == 200, stop.text
    done = stop.json()
    assert done["status"] == "completed"
    assert done["video_artifact"] == "recording.webp"
    assert len(done["steps"]) == 2

    # 4. Serve WebP animation & PNG frame; reject path traversal
    media = client.get(f"/api/v1/recordings/{rec_id}/media/recording.webp")
    assert media.status_code == 200
    assert media.headers["content-type"] == "image/webp"
    assert media.content[:4] == b"RIFF"

    bad = client.get(f"/api/v1/recordings/{rec_id}/media/recording.json")
    assert bad.status_code == 400
    bad_trav = client.get(f"/api/v1/recordings/{rec_id}/media/..%2Frecording.json")
    assert bad_trav.status_code in (400, 404)

    # 5. Edit step interval & attach watch_region via PATCH
    patched = client.patch(
        f"/api/v1/recordings/{rec_id}",
        json={
            "name": "상점 매크로 v2",
            "steps": [
                {
                    "step_index": 1,
                    "name": "상점 열기",
                    "delay_before_s": 1.5,
                    "watch_regions": [
                        {"name": "gold_roi", "region": {"x": 80, "y": 40, "width": 200, "height": 80}, "check_visual": True, "visual_threshold": 0.98, "check_ocr": True}
                    ],
                },
                {"step_index": 2, "name": "뒤로가기", "delay_before_s": 0.8},
            ],
        },
    )
    assert patched.status_code == 200, patched.text
    pdata = patched.json()
    assert pdata["name"] == "상점 매크로 v2"
    assert pdata["steps"][0]["delay_before_s"] == 1.5
    assert len(pdata["steps"][0]["watch_regions"]) == 1

    # 6. Export recording to valid Phase 4 YAML scenario
    exp = client.post(f"/api/v1/recordings/{rec_id}/export-scenario", json={"filename": "macro_shop.yaml"})
    assert exp.status_code == 200, exp.text
    edata = exp.json()
    assert edata["valid"] is True
    assert edata["steps"] == 2
    assert edata["states"] == 2
    yaml_text = (isolated_env["scen_root"] / "macro_shop.yaml").read_text(encoding="utf-8")
    assert "delay_before_s: 1.5" in yaml_text
    assert "gold_roi" in yaml_text

    # 7. List recordings includes it
    listed = client.get("/api/v1/recordings").json()
    assert len(listed["items"]) == 1
    assert listed["items"][0]["recording_id"] == rec_id


# ---------------------------------------------------------------------------
# M1-2b: project_slug isolation
# ---------------------------------------------------------------------------

REC = "/api/v1/recordings"
OTHER_SCOPES = ({}, {"project_slug": "game-b"})


def _err_code(resp) -> str:
    return resp.json()["error"]["code"]


def _assert_not_found(resp, label) -> None:
    assert resp.status_code == 404, (label, resp.text)
    assert _err_code(resp) in ("RESOURCE_NOT_FOUND", "RECORDING_NOT_FOUND"), label


def test_recording_project_slug_isolation_and_export_namespace(isolated_env):
    client = TestClient(app)
    own = {"project_slug": "game-a"}
    rec_root, scen_root = isolated_env["rec_root"], isolated_env["scen_root"]

    r = client.post(f"{REC}/start", params=own, json={"serial": "DEV1", "name": "a-macro"})
    assert r.status_code == 200, r.text
    started = r.json()
    rec_id = started["recording_id"]
    assert started["project_slug"] == "game-a"
    assert (rec_root / "projects" / "game-a" / rec_id / "recording.json").is_file()
    assert not (rec_root / rec_id).exists()

    tap = {"kind": "tap", "x": 200, "y": 90, "name": "open_shop", "settle_ms": 0}
    # While active: other scopes can neither read nor drive nor stop the session.
    for params in OTHER_SCOPES:
        _assert_not_found(client.get(f"{REC}/{rec_id}", params=params), ("get-active", params))
        _assert_not_found(client.post(f"{REC}/{rec_id}/action", params=params, json=tap), ("action", params))
        _assert_not_found(client.post(f"{REC}/{rec_id}/stop", params=params, json={}), ("stop", params))
        _assert_not_found(client.get(f"{REC}/{rec_id}/media/frame_0000.png", params=params), ("media-active", params))
    assert isolated_env["sent"] == []  # no input reached the device from another project

    # The owning project still controls it (cross-project stop did not end the session).
    assert client.get(f"{REC}/{rec_id}", params=own).json()["status"] == "recording"
    step = client.post(f"{REC}/{rec_id}/action", params=own, json=tap)
    assert step.status_code == 200, step.text
    assert len(isolated_env["sent"]) == 1
    stop = client.post(f"{REC}/{rec_id}/stop", params=own, json={})
    assert stop.status_code == 200, stop.text
    assert stop.json()["status"] == "completed"

    # After stop: persisted data is only reachable from game-a.
    patch_body = {"name": "renamed", "steps": [{"step_index": 1, "delay_before_s": 1.25}]}
    export_body = {"filename": "macro_a.yaml"}
    for params in OTHER_SCOPES:
        _assert_not_found(client.get(f"{REC}/{rec_id}", params=params), ("get", params))
        _assert_not_found(client.post(f"{REC}/{rec_id}/stop", params=params, json={}), ("stop-done", params))
        _assert_not_found(client.get(f"{REC}/{rec_id}/media/frame_0000.png", params=params), ("media", params))
        _assert_not_found(client.patch(f"{REC}/{rec_id}", params=params, json=patch_body), ("patch", params))
        _assert_not_found(
            client.post(f"{REC}/{rec_id}/export-scenario", params=params, json=export_body), ("export", params)
        )
        assert client.get(REC, params=params).json()["items"] == [], params
    assert not (scen_root / "macro_a.yaml").exists()
    assert not (scen_root / "projects" / "game-b").exists()

    listed = client.get(REC, params=own).json()["items"]
    assert [i["recording_id"] for i in listed] == [rec_id]
    assert listed[0]["project_slug"] == "game-a"
    media = client.get(f"{REC}/{rec_id}/media/frame_0000.png", params=own)
    assert media.status_code == 200 and media.headers["content-type"] == "image/png"

    patched = client.patch(f"{REC}/{rec_id}", params=own, json=patch_body)
    assert patched.status_code == 200, patched.text
    assert patched.json()["name"] == "renamed"

    # Export (slug in body) writes YAML + templates into scenarios/projects/game-a only.
    exp = client.post(f"{REC}/{rec_id}/export-scenario", json={**export_body, "project_slug": "game-a"})
    assert exp.status_code == 200, exp.text
    assert exp.json()["valid"] is True
    project_scen = scen_root / "projects" / "game-a"
    yaml_text = (project_scen / "macro_a.yaml").read_text(encoding="utf-8")
    assert "delay_before_s: 1.25" in yaml_text
    assert any((project_scen / "templates").glob(f"rec_{rec_id[:8]}_step_01.png"))
    assert not (scen_root / "macro_a.yaml").exists()
    assert not (scen_root / "templates").exists()  # nothing written to the shared scenarios root


def test_recording_start_with_body_project_slug(isolated_env):
    client = TestClient(app)
    r = client.post(f"{REC}/start", json={"serial": "DEV1", "project_slug": "game-b"})
    assert r.status_code == 200, r.text
    rec_id = r.json()["recording_id"]
    assert r.json()["project_slug"] == "game-b"
    assert client.post(f"{REC}/{rec_id}/stop", params={"project_slug": "game-b"}, json={}).status_code == 200
    assert (isolated_env["rec_root"] / "projects" / "game-b" / rec_id).is_dir()
    _assert_not_found(client.get(f"{REC}/{rec_id}", params={"project_slug": "game-a"}), "get-game-a")


@pytest.mark.parametrize("slug", ["../escape", "BadSlug", "a\\b", "a/b", ".."])
def test_recording_invalid_project_slug_rejected_without_side_effects(isolated_env, slug):
    client = TestClient(app)
    rid = "0" * 32
    q = {"project_slug": slug}
    responses = [
        client.post(f"{REC}/start", json={"serial": "DEV1", "project_slug": slug}),
        client.post(f"{REC}/start", params=q, json={"serial": "DEV1"}),
        client.get(REC, params=q),
        client.get(f"{REC}/{rid}", params=q),
        client.post(f"{REC}/{rid}/action", params=q, json={"kind": "tap", "x": 1, "y": 1}),
        client.post(f"{REC}/{rid}/stop", params=q, json={}),
        client.patch(f"{REC}/{rid}", params=q, json={"name": "x"}),
        client.post(f"{REC}/{rid}/export-scenario", json={"filename": "x.yaml", "project_slug": slug}),
        client.post(f"{REC}/{rid}/export-scenario", params=q, json={"filename": "x.yaml"}),
        client.get(f"{REC}/{rid}/media/frame_0000.png", params=q),
    ]
    for resp in responses:
        assert resp.status_code == 400, (slug, resp.request.method, resp.request.url, resp.text)
        assert _err_code(resp) == "INVALID_PROJECT_SLUG"
    assert not isolated_env["rec_root"].exists()
    assert not isolated_env["scen_root"].exists()
    assert isolated_env["sent"] == []


def test_recording_query_body_project_slug_mismatch_rejected(isolated_env):
    client = TestClient(app)
    r = client.post(f"{REC}/start", params={"project_slug": "game-a"}, json={"serial": "DEV1", "project_slug": "game-b"})
    assert r.status_code == 400, r.text
    assert _err_code(r) == "INVALID_PROJECT_SLUG"
    assert not isolated_env["rec_root"].exists()

    own = {"project_slug": "game-a"}
    rec_id = client.post(f"{REC}/start", params=own, json={"serial": "DEV1"}).json()["recording_id"]
    assert client.post(f"{REC}/{rec_id}/action", params=own, json={"kind": "tap", "x": 200, "y": 90, "settle_ms": 0}).status_code == 200
    assert client.post(f"{REC}/{rec_id}/stop", params=own, json={}).status_code == 200
    mismatch = client.post(
        f"{REC}/{rec_id}/export-scenario", params=own, json={"filename": "m.yaml", "project_slug": "game-b"}
    )
    assert mismatch.status_code == 400, mismatch.text
    assert _err_code(mismatch) == "INVALID_PROJECT_SLUG"
    assert not isolated_env["scen_root"].exists()


def test_qa_run_repeat_count_and_replay_webp(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    scen_root = tmp_path / "scenarios"
    runs_root = tmp_path / "qa_runs"
    (scen_root / "templates").mkdir(parents=True)
    monkeypatch.setenv("QA_SCENARIOS_ROOT", str(scen_root))
    monkeypatch.setenv("QA_RUNS_ROOT", str(runs_root))

    png = _make_png((20, 30, 60))
    # Crop template directly from png
    with Image.open(io.BytesIO(png)) as im:
        crop = im.crop((80, 40, 240, 120))
        crop.save(scen_root / "templates" / "tpl.png", format="PNG")

    (scen_root / "repeat_demo.yaml").write_text(
        """name: repeat_demo
states:
  - name: s1
    anchors:
      - name: a1
        role: required
        template_path: templates/tpl.png
        threshold: 0.8
steps:
  - name: step1
    delay_before_s: 0.0
    action: { kind: noop }
    expected_after_states: [s1]
    polling: { timeout_s: 2, interval_s: 0.1, max_attempts: 2 }
""",
        encoding="utf-8",
    )

    from agent.visual_automation.core.models import AdapterCapabilities, Frame

    class FakeAdapter:
        adapter_id = "fake"
        capabilities = AdapterCapabilities(adapter_kind="fake_blackbox", black_box_only=True)

        def capture_screenshot(self):
            return Frame(image_bytes=png, width=640, height=360)

        def perform_action(self, action):
            return None

    monkeypatch.setattr(qa_runner, "ADAPTER_FACTORY", lambda _s: FakeAdapter())
    client = TestClient(app)

    base = client.post(
        "/api/v1/qa-runs/execute",
        json={"serial": "DEV1", "scenario_filename": "repeat_demo.yaml", "mode": "baseline", "run_ocr": False},
    )
    assert base.status_code == 200, base.text
    assert base.json()["video_artifact"] == "run_replay.webp"

    cmp_rep = client.post(
        "/api/v1/qa-runs/execute",
        json={"serial": "DEV1", "scenario_filename": "repeat_demo.yaml", "mode": "compare", "run_ocr": False, "repeat_count": 2},
    )
    assert cmp_rep.status_code == 200, cmp_rep.text
    body = cmp_rep.json()
    assert body["repeat_count"] == 2
    assert len(body["iterations"]) == 2
    assert body["video_artifact"] == "run_replay.webp"

    art = client.get(f"/api/v1/qa-runs/{body['run_id']}/artifacts/run_replay.webp")
    assert art.status_code == 200
    assert art.headers["content-type"] == "image/webp"
