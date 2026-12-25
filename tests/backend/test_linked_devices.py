"""Operating and recording two devices together, and running the one scenario that comes out of it."""
from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient

from agent.visual_automation.adapters import ExternalGameAdapterBase
from agent.visual_automation.core.models import AdapterCapabilities, Frame
from backend.app.errors import DomainError
from backend.app.main import app
from backend.app.services import device_mirror, qa_job_manager, qa_runner, recorder
from tests.two_device_game import SIZES, Devices, boxes, spot


@pytest.fixture
def devices(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    for key, name in (("QA_RECORDINGS_ROOT", "recordings"), ("QA_SCENARIOS_ROOT", "scenarios"), ("QA_RUNS_ROOT", "runs")):
        monkeypatch.setenv(key, str(tmp_path / name))
    fake = Devices()
    monkeypatch.setattr(recorder, "CAPTURE_FN", fake.capture)
    monkeypatch.setattr(recorder, "SEND_INPUT_FN", fake.send)
    yield fake
    for rec_id in list(device_mirror._GROUPS):
        device_mirror.stop_recording(rec_id)


@pytest.fixture
def client():
    return TestClient(app)


def _tap(device: str, name: str, **extra) -> dict:
    x, y = spot(device, name)
    return {"kind": "tap", "x": x, "y": y, "settle_ms": 0, **extra}


def _start(client: TestClient) -> tuple[str, str]:
    body = {
        "serial": "tab", "name": "Buy", "package_name": "com.example.game", "platform": "android",
        "linked": [{"serial": "pad", "package_name": "com.example.gameios", "platform": "ios"}],
    }
    response = client.post("/api/v1/recordings/start", json=body)
    assert response.status_code == 200, response.text
    rec = response.json()
    return rec["recording_id"], rec["linked"][0]["recording_id"]


def _act(client: TestClient, rec_id: str, action: dict) -> dict:
    response = client.post(f"/api/v1/recordings/{rec_id}/action", json=action)
    assert response.status_code == 200, response.text
    return response.json()


def _error(response) -> str:
    body = response.json()
    return (body.get("error") or body).get("code")


# --- remote control -------------------------------------------------------------------------

def test_one_tap_presses_the_same_button_on_both_devices(client, devices) -> None:
    x, y = spot("pad", "SHOP")
    body = client.post("/api/v1/devices/pad/mirror-input", json={"kind": "tap", "x": x, "y": y, "targets": ["tab"]}).json()
    assert [t["status"] for t in body["targets"]] == ["sent"]
    assert devices.states == {"tab": "shop", "pad": "shop"}


def test_nothing_is_pressed_where_the_button_is_missing(client, devices) -> None:
    devices.states["pad"] = "lobby popup"
    x, y = spot("tab", "SHOP")
    body = client.post("/api/v1/devices/tab/mirror-input", json={"kind": "tap", "x": x, "y": y, "targets": ["pad"]}).json()
    assert body["targets"][0]["status"] == "waiting"
    assert [serial for serial, _ in devices.sent] == ["tab"]


def test_nothing_is_pressed_at_all_when_one_screen_cannot_be_seen(devices) -> None:
    devices.offline.add("pad")
    with pytest.raises(RuntimeError):
        device_mirror.mirror_input("tab", ["pad"], recorder.InputAction(kind=recorder.ActionKind.TAP, x=10, y=10))
    assert devices.sent == []


def test_busy_target_blocks_the_input(client, devices) -> None:
    with qa_job_manager.acquire_device("pad"):
        response = client.post("/api/v1/devices/tab/mirror-input", json={"kind": "tap", "x": 1, "y": 1, "targets": ["pad"]})
    assert (response.status_code, _error(response)) == (409, "DEVICE_BUSY")
    assert devices.sent == []


def test_same_device_twice_is_rejected(client, devices) -> None:
    response = client.post("/api/v1/devices/tab/mirror-input", json={"kind": "tap", "x": 1, "y": 1, "targets": ["tab"]})
    assert response.status_code == 400


# --- recording together ---------------------------------------------------------------------

def test_each_device_records_its_own_screen_and_point(client, devices) -> None:
    main_id, other_id = _start(client)
    step = _act(client, main_id, _tap("tab", "SHOP"))
    other = step["linked"][0]
    assert (other["status"], step["waiting"]) == ("recorded", [])
    left, top, right, bottom = boxes("pad")["SHOP"]
    assert left <= other["step"]["action"]["x"] < right and top <= other["step"]["action"]["y"] < bottom
    # Either device can lead.
    assert _act(client, other_id, _tap("pad", "buy Shield"))["linked"][0]["status"] == "recorded"
    assert devices.states == {"tab": "shop Shield", "pad": "shop Shield"}
    done = client.post(f"/api/v1/recordings/{main_id}/stop", json={}).json()
    pad = client.get(f"/api/v1/recordings/{other_id}").json()
    assert (done["status"], pad["status"]) == ("completed", "completed")
    assert [len(done["steps"]), len(pad["steps"])] == [2, 2]
    assert (pad["screen_width"], pad["screen_height"]) == SIZES["pad"]
    assert [s["delay_before_s"] for s in pad["steps"]] == [s["delay_before_s"] for s in done["steps"]]


def test_waiting_device_takes_the_missing_press_before_anything_else(client, devices) -> None:
    main_id, other_id = _start(client)
    devices.states["pad"] = "lobby popup"
    step = _act(client, main_id, _tap("tab", "SHOP"))
    assert [w["serial"] for w in step["waiting"]] == ["pad"]
    blocked = client.post(f"/api/v1/recordings/{main_id}/action", json=_tap("tab", "buy Bow"))
    assert (blocked.status_code, _error(blocked)) == (409, "LINKED_DEVICE_WAITING")
    assert [d["reason"] for d in blocked.json()["error"]["details"]] == ["pad"]

    helped = _act(client, other_id, _tap("pad", "ok"))
    assert (helped["waiting"], helped["linked"], helped["link_step"]) == ([], [], step["link_step"])
    assert [serial for serial, _ in devices.sent] == ["tab", "pad"]


def test_skipping_lets_the_recording_go_on(client, devices) -> None:
    main_id, other_id = _start(client)
    devices.states["tab"] = "lobby popup"
    assert _act(client, main_id, _tap("tab", "ok"))["waiting"]
    assert client.post(f"/api/v1/recordings/{other_id}/skip-step", json={}).json()["waiting"] == []
    assert _act(client, main_id, _tap("tab", "SHOP"))["linked"][0]["status"] == "recorded"
    assert devices.states == {"tab": "shop", "pad": "shop"}


def test_key_one_device_lacks_waits_there(client, devices, monkeypatch) -> None:
    main_id, _ = _start(client)

    def send(serial, action):
        if serial == "pad":
            raise DomainError(400, "INVALID_INPUT", "no back key")
        return devices.send(serial, action)

    monkeypatch.setattr(recorder, "SEND_INPUT_FN", send)
    step = _act(client, main_id, {"kind": "keyevent", "keycode": "BACK", "settle_ms": 0})
    assert [(o["status"], o["reason"]) for o in step["linked"]] == [("waiting", "not_supported")]


def test_failed_start_leaves_no_recording_running(client, devices) -> None:
    devices.offline.add("pad")
    before = set(recorder._SESSIONS)
    response = TestClient(app, raise_server_exceptions=False).post(
        "/api/v1/recordings/start", json={"serial": "tab", "linked": [{"serial": "pad"}]}
    )
    assert response.status_code == 500
    assert set(recorder._SESSIONS) == before


# --- one scenario for both ------------------------------------------------------------------

def _record_purchase(client: TestClient) -> str:
    main_id, _ = _start(client)
    _act(client, main_id, _tap("tab", "SHOP"))
    _act(client, main_id, _tap("tab", "buy Shield"))
    client.post(f"/api/v1/recordings/{main_id}/stop", json={})
    return main_id


def _export(client: TestClient, rec_id: str, tmp_path: Path) -> dict:
    result = client.post(f"/api/v1/recordings/{rec_id}/export-scenario", json={"filename": "buy.yaml"})
    assert result.status_code == 200, result.text
    assert result.json()["devices"] == 2
    return yaml.safe_load((tmp_path / "scenarios" / "buy.yaml").read_text(encoding="utf-8"))


class _Adapter(ExternalGameAdapterBase):
    adapter_id = "fake-game"
    capabilities = AdapterCapabilities(adapter_kind="fake_blackbox", black_box_only=True)

    def __init__(self, serial: str, devices: Devices) -> None:
        self.serial, self.devices = serial, devices

    def list_devices(self):
        return ()

    def capture_screenshot(self) -> Frame:
        png, width, height = self.devices.capture(self.serial)
        return Frame(image_bytes=png, width=width, height=height)

    def perform_action(self, action) -> None:
        self.devices.send(self.serial, action)


@pytest.mark.parametrize(("serial", "platform"), [("tab", "android"), ("pad", "ios")])
def test_one_scenario_runs_on_both_devices(client, devices, tmp_path, serial, platform) -> None:
    _export(client, _record_purchase(client), tmp_path)
    replay = Devices()
    report = qa_runner.execute_qa_run(
        serial=serial, scenario_filename="buy.yaml", platform=platform, mode="baseline", run_ocr=False,
        adapter=_Adapter(serial, replay),
    )
    assert (report["summary"]["passed_steps"], report["summary"]["total_steps"]) == (2, 2)
    assert replay.states[serial] == "shop Shield"
    assert report["reference_resolution"] == dict(zip(("width", "height"), SIZES[serial]))


def test_scenario_keeps_each_devices_app(client, devices, tmp_path) -> None:
    doc = _export(client, _record_purchase(client), tmp_path)
    assert (doc["platform"], doc["app_id"]) == ("android", "com.example.game")
    listed = next(i for i in client.get("/api/v1/scenarios").json()["items"] if i["filename"] == "buy.yaml")
    assert listed["valid"]
    assert [(d["platform"], d["app_id"]) for d in listed["devices"]] == [
        ("android", "com.example.game"), ("ios", "com.example.gameios"),
    ]


def test_removed_and_renamed_steps_change_on_both_devices(client, devices, tmp_path) -> None:
    rec_id = _record_purchase(client)
    patch = {"name": "Only buy", "steps": [{"step_index": 2, "name": "buy", "delay_before_s": 1.5}]}
    assert client.patch(f"/api/v1/recordings/{rec_id}", json=patch).status_code == 200
    doc = _export(client, rec_id, tmp_path)
    for version in (doc, doc["variants"][0]):
        assert [(s["name"], s["delay_before_s"]) for s in version["steps"]] == [("buy", 1.5)]


def test_device_that_skipped_every_step_is_left_out(client, devices, tmp_path) -> None:
    main_id, other_id = _start(client)
    devices.states["pad"] = "shop"
    _act(client, main_id, _tap("tab", "SHOP"))
    client.post(f"/api/v1/recordings/{other_id}/skip-step", json={})
    client.post(f"/api/v1/recordings/{main_id}/stop", json={})
    result = client.post(f"/api/v1/recordings/{main_id}/export-scenario", json={"filename": "one.yaml"}).json()
    assert result["devices"] == 1


def test_press_that_could_not_be_recorded_is_kept_on_no_device(client, devices, monkeypatch) -> None:
    main_id, other_id = _start(client)
    _act(client, main_id, _tap("tab", "SHOP"))

    def send(serial, action):
        result = devices.send(serial, action)
        if serial == "tab":
            devices.offline.add("tab")  # unplugged right after the press
        return result

    monkeypatch.setattr(recorder, "SEND_INPUT_FN", send)
    quiet = TestClient(app, raise_server_exceptions=False)
    assert quiet.post(f"/api/v1/recordings/{main_id}/action", json=_tap("tab", "buy Bow")).status_code >= 500
    monkeypatch.setattr(recorder, "SEND_INPUT_FN", devices.send)
    devices.offline.clear()

    step = _act(client, main_id, _tap("tab", "buy Shield"))
    assert (step["step_index"], step["linked"][0]["status"]) == (2, "recorded")
    main, other = (client.get(f"/api/v1/recordings/{i}").json() for i in (main_id, other_id))
    assert [s["link_step"] for s in main["steps"]] == [s["link_step"] for s in other["steps"]] == [1, 2]
    assert [f["index"] for f in other["frames"]] == list(range(len(other["frames"])))


def test_refused_main_press_moves_no_other_device(client, devices, monkeypatch) -> None:
    main_id, _ = _start(client)

    def send(serial, action):
        if serial == "tab":
            raise DomainError(502, "DEVICE_ERROR", "unplugged")
        return devices.send(serial, action)

    monkeypatch.setattr(recorder, "SEND_INPUT_FN", send)
    assert client.post(f"/api/v1/recordings/{main_id}/action", json=_tap("tab", "SHOP")).status_code == 502
    assert devices.sent == []
    monkeypatch.setattr(recorder, "SEND_INPUT_FN", devices.send)
    assert _act(client, main_id, _tap("tab", "SHOP"))["linked"][0]["status"] == "recorded"
