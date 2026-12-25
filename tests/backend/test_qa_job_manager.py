"""Unit & HTTP tests for M4-1a/1b batch QA jobs, per-device mutex, SSE, cancel, and popups wiring."""
from __future__ import annotations

import io
import json
import threading
import time
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from agent.visual_automation.core.models import AdapterCapabilities, Frame, InputAction
from backend.app.errors import DomainError
from backend.app.main import app
from backend.app.services import device_manager, qa_job_manager, qa_runner
from backend.app.services.qa_job_manager import (
    DeviceMutexRegistry,
    JobStore,
    QaJobManager,
    surface_persisted,
)

client = TestClient(app)


def _png_bytes(color: tuple[int, int, int] = (30, 80, 160), size: tuple[int, int] = (120, 80)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, format="PNG")
    return buf.getvalue()


class _FakeAdapter:
    def __init__(self, frames: list[bytes], *, serial: str = "EMU-1") -> None:
        self._frames = list(frames)
        self._idx = 0
        self.serial = serial
        self.adapter_id = serial
        self.actions: list[InputAction] = []
        self.captures = 0
        self.capabilities = AdapterCapabilities(
            adapter_kind="fake_blackbox",
            black_box_only=True,
            supports_screencap=True,
            supports_tap=True,
            supports_swipe=True,
            supports_keyevent=True,
            supports_text=True,
        )

    def capture_screenshot(self) -> Frame:
        self.captures += 1
        data = self._frames[min(self._idx, len(self._frames) - 1)]
        self._idx += 1
        img = Image.open(io.BytesIO(data))
        return Frame(
            image_bytes=data,
            width=img.width,
            height=img.height,
            media_type="image/png",
            captured_at_monotonic=time.monotonic(),
            device_id=self.adapter_id,
            adapter_kind=self.capabilities.adapter_kind,
        )

    def perform_action(self, action: InputAction) -> None:
        self.actions.append(action)


def _write_scenario(scenarios_root: Path, filename: str, payload: dict[str, Any]) -> Path:
    scenarios_root.mkdir(parents=True, exist_ok=True)
    path = scenarios_root / filename
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path


def _setup_stub_scenarios(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, filenames: list[str], *, slug: str | None = None) -> Path:
    base = tmp_path / "scenarios"
    target = base / "projects" / slug if slug else base
    target.mkdir(parents=True, exist_ok=True)
    minimal = {
        "name": "stub",
        "states": [
            {"name": "lobby", "anchors": [{"name": "t", "role": "required", "kind": "ocr", "ocr_text": "OK", "threshold": 0.8}]}
        ],
        "steps": [
            {"name": "boot", "action": {"kind": "noop"}, "expected_after_states": ["lobby"], "polling": {"timeout_s": 1.0, "interval_s": 0.1, "max_attempts": 1}}
        ],
    }
    for name in filenames:
        _write_scenario(target, name, minimal)
    monkeypatch.setenv("QA_SCENARIOS_ROOT", str(base))
    return base


def _wait_terminal(mgr: QaJobManager, job_id: str, slug: str | None = None, timeout_s: float = 5.0) -> dict[str, Any]:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        snap = mgr.get_job(job_id, project_slug=slug)
        if snap["status"] in qa_job_manager.TERMINAL_STATUSES:
            return snap
        time.sleep(0.01)
    raise AssertionError(f"job {job_id} did not reach terminal status within {timeout_s}s")


def _parse_sse(chunks: list[str]) -> list[tuple[str, Any]]:
    raw = "".join(chunks)
    events: list[tuple[str, Any]] = []
    for block in raw.split("\n\n"):
        block = block.strip()
        if not block or block.startswith(":"):
            continue
        event_name = ""
        data_raw = ""
        for line in block.splitlines():
            if line.startswith("event:"):
                event_name = line.split(":", 1)[1].strip()
            elif line.startswith("data:"):
                data_raw = line.split(":", 1)[1].strip()
        if event_name:
            events.append((event_name, json.loads(data_raw)))
    return events


# ---------------------------------------------------------------------------
# 1. DeviceMutexRegistry & JobStore isolation/recovery
# ---------------------------------------------------------------------------


def test_device_mutex_registry_atomic_and_owner_checked() -> None:
    reg = DeviceMutexRegistry()
    assert reg.try_acquire("EMU-1", "job-a") is True
    assert reg.is_busy("EMU-1") is True
    assert reg.active_serials() == ["EMU-1"]
    assert reg.try_acquire("EMU-1", "job-b") is False
    # Wrong owner cannot release
    reg.release("EMU-1", "job-b")
    assert reg.is_busy("EMU-1") is True
    reg.release("EMU-1", "job-a")
    assert reg.is_busy("EMU-1") is False
    assert reg.active_serials() == []


def test_job_store_persists_namespaced_and_surfaces_interrupted_after_restart(tmp_path: Path) -> None:
    store = JobStore(runs_root=tmp_path)
    job_id = "a" * 32
    snap = {
        "job_id": job_id,
        "status": "RUNNING",
        "serial": "EMU-1",
        "project_slug": "proj-alpha",
        "created_at": "2026-12-07T00:00:00+00:00",
        "error": None,
    }
    store.save(snap)

    # Isolated from legacy & other projects
    assert store.load(job_id, None) is None
    assert store.load(job_id, "proj-beta") is None
    loaded = store.load(job_id, "proj-alpha")
    assert loaded is not None and loaded["status"] == "RUNNING"

    # Restart simulation: fresh manager without in-memory job surfaces INTERRUPTED
    fresh_mgr = QaJobManager(runs_root=tmp_path)
    surfaced = fresh_mgr.get_job(job_id, project_slug="proj-alpha")
    assert surfaced["status"] == "INTERRUPTED"
    assert surfaced["error"]
    assert surface_persisted({"status": "SUCCEEDED"})["status"] == "SUCCEEDED"

    with pytest.raises(DomainError) as exc:
        fresh_mgr.get_job("not-hex!")
    assert exc.value.status == 400 and exc.value.code == "INVALID_JOB_ID"


# ---------------------------------------------------------------------------
# 2. QaJobManager: sequential batch, runs_root forwarding, mutex 409, cancel, SSE
# ---------------------------------------------------------------------------


def test_job_manager_runs_batch_forwards_options_and_streams_sse(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _setup_stub_scenarios(tmp_path, monkeypatch, ["one.json", "two.json"], slug="alpha")
    recorded_calls: list[dict[str, Any]] = []

    def fake_execute(**kwargs: Any) -> dict[str, Any]:
        recorded_calls.append(kwargs)
        cb = kwargs.get("on_step_progress")
        if cb:
            cb({"step_index": 1, "total_steps": 1, "step_name": "boot", "status": "RUNNING", "elapsed_s": 0.0, "detected_state": None, "success": None})
            cb({"step_index": 1, "total_steps": 1, "step_name": "boot", "status": "PASSED", "elapsed_s": 0.12, "detected_state": "lobby", "success": True})
        return {
            "run_id": f"run-{len(recorded_calls)}",
            "summary": {"status": "UNCHANGED", "headline": f"ok {kwargs['scenario_filename']}"},
        }

    mgr = QaJobManager(execute_fn=fake_execute, runs_root=tmp_path / "runs", keepalive_s=0.1)
    created = mgr.create_job(
        serial="EMU-1",
        scenario_filenames=["one.json", "two.json"],
        mode="compare",
        package_name="com.example.game",
        restart_app=True,
        dismiss_popups=False,
        project_slug="alpha",
    )
    assert created["status"] in ("QUEUED", "RUNNING", "SUCCEEDED")
    assert created["current_step_index"] is None
    assert created["current_step_total"] is None

    stream_chunks = list(mgr.stream_job_events(created["job_id"], project_slug="alpha"))
    final = _wait_terminal(mgr, created["job_id"], slug="alpha")

    assert final["status"] == "SUCCEEDED"
    assert final["completed_scenarios"] == 2
    assert final["run_ids"] == ["run-1", "run-2"]
    assert final["current_step_index"] is None
    assert final["current_step_total"] is None
    assert len(recorded_calls) == 2
    assert recorded_calls[0]["runs_root"] == tmp_path / "runs"
    assert recorded_calls[0]["restart_app"] is True
    assert recorded_calls[0]["dismiss_popups"] is False
    assert mgr.is_device_busy("EMU-1") is False

    parsed = _parse_sse(stream_chunks)
    names = [name for name, _ in parsed]
    assert names[0] == "job_snapshot"
    assert names[-1] == "job_finished"
    assert parsed[-1][1]["status"] == "SUCCEEDED"


def test_job_manager_mutex_blocks_concurrent_serial_and_releases_on_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _setup_stub_scenarios(tmp_path, monkeypatch, ["a.json", "b.json"])
    started = threading.Event()
    release = threading.Event()

    def slow_execute(**kwargs: Any) -> dict[str, Any]:
        started.set()
        release.wait(timeout=3.0)
        raise DomainError(500, "BOOM", "simulated crash")

    mgr = QaJobManager(execute_fn=slow_execute, runs_root=tmp_path / "runs")
    job = mgr.create_job(serial="EMU-LOCK", scenario_filenames=["a.json"], mode="compare")
    assert started.wait(timeout=2.0)
    assert mgr.is_device_busy("EMU-LOCK") is True
    assert "EMU-LOCK" in mgr.active_serials()

    with pytest.raises(DomainError) as exc:
        mgr.create_job(serial="EMU-LOCK", scenario_filenames=["b.json"], mode="compare")
    assert exc.value.status == 409 and exc.value.code == "DEVICE_BUSY"

    release.set()
    final = _wait_terminal(mgr, job["job_id"])
    assert final["status"] == "FAILED"
    assert mgr.is_device_busy("EMU-LOCK") is False


def test_job_manager_cancel_transitions_cleanly_without_race(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _setup_stub_scenarios(tmp_path, monkeypatch, ["a.json", "b.json"])
    entered = threading.Event()

    def cancellable_execute(**kwargs: Any) -> dict[str, Any]:
        entered.set()
        check = kwargs["cancel_check"]
        deadline = time.monotonic() + 2.0
        while not check() and time.monotonic() < deadline:
            time.sleep(0.01)
        return {"run_id": "r-cancel", "summary": {"status": "CANCELLED", "headline": "cancelled"}}

    mgr = QaJobManager(execute_fn=cancellable_execute, runs_root=tmp_path / "runs")
    created = mgr.create_job(serial="EMU-CAN", scenario_filenames=["a.json", "b.json"], mode="compare")
    assert entered.wait(timeout=2.0)

    cancelled_resp = mgr.cancel_job(created["job_id"])
    assert cancelled_resp["status"] in ("CANCELLING", "CANCELLED")

    final = _wait_terminal(mgr, created["job_id"])
    assert final["status"] == "CANCELLED"
    assert final["completed_scenarios"] == 1  # second scenario skipped
    assert mgr.is_device_busy("EMU-CAN") is False


# ---------------------------------------------------------------------------
# 3. qa_runner: cooperative cancel, popups budget, and CANCELLED promote block
# ---------------------------------------------------------------------------


def test_qa_runner_cooperative_cancel_skips_action_and_blocks_promote(tmp_path: Path) -> None:
    scenarios_root = tmp_path / "scenarios"
    runs_root = tmp_path / "runs"
    tpl_dir = scenarios_root / "templates"
    tpl_dir.mkdir(parents=True)
    red = _png_bytes((200, 20, 20))
    (tpl_dir / "red.png").write_bytes(red)

    scenario = {
        "name": "cancel_demo",
        "expected_orientation": "landscape",
        "states": [
            {
                "name": "lobby",
                "anchors": [
                    {"name": "red", "role": "required", "kind": "template", "template_path": "templates/red.png", "threshold": 0.9}
                ],
            }
        ],
        "steps": [
            {
                "name": "step_one",
                "action": {"kind": "tap", "x": 10, "y": 10},
                "expected_after_states": ["lobby"],
                "polling": {"timeout_s": 5.0, "interval_s": 0.05, "max_attempts": 10},
                "continue_on_failure": True,
            },
            {
                "name": "step_two",
                "action": {"kind": "tap", "x": 20, "y": 20},
                "expected_after_states": ["lobby"],
                "polling": {"timeout_s": 5.0, "interval_s": 0.05, "max_attempts": 10},
            },
        ],
    }
    _write_scenario(scenarios_root, "cancel.json", scenario)

    # First save a valid baseline
    base = qa_runner.execute_qa_run(
        serial="EMU-1",
        scenario_filename="cancel.json",
        mode="baseline",
        run_ocr=False,
        adapter=_FakeAdapter([red, red, red]),
        scenarios_root=scenarios_root,
        runs_root=runs_root,
    )
    assert base["summary"]["status"] == "BASELINE_SAVED"

    # Now run compare with cancel_check returning True immediately
    adapter = _FakeAdapter([red])
    progress_events: list[dict[str, Any]] = []
    cancelled_run = qa_runner.execute_qa_run(
        serial="EMU-1",
        scenario_filename="cancel.json",
        mode="compare",
        run_ocr=False,
        adapter=adapter,
        scenarios_root=scenarios_root,
        runs_root=runs_root,
        cancel_check=lambda: True,
        on_step_progress=progress_events.append,
    )
    assert cancelled_run["summary"]["status"] == "CANCELLED"
    assert adapter.actions == []  # never tapped after cancel
    assert adapter.captures == 0  # never fell back to extra capture after cancel
    assert all(s["reason"] == "CANCELLED" for s in cancelled_run["steps"])
    assert any(ev["status"] == "CANCELLED" for ev in progress_events)

    # Promoting a CANCELLED compare run MUST be blocked (409)
    with pytest.raises(DomainError) as exc:
        qa_runner.promote_run_to_baseline(cancelled_run["run_id"], runs_root=runs_root)
    assert exc.value.status == 409 and exc.value.code == "BASELINE_PROMOTION_INVALID"


# ---------------------------------------------------------------------------
# 4. FastAPI HTTP routes: /qa-runs/jobs*, /execute options, and devices 409
# ---------------------------------------------------------------------------


def test_http_jobs_lifecycle_sse_cancel_and_415_middleware(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _setup_stub_scenarios(tmp_path, monkeypatch, ["demo.json"])
    entered = threading.Event()
    proceed = threading.Event()

    def stub_execute(**kwargs: Any) -> dict[str, Any]:
        entered.set()
        proceed.wait(timeout=3.0)
        return {"run_id": "r-http-1", "summary": {"status": "UNCHANGED", "headline": "http ok"}}

    mgr = QaJobManager(execute_fn=stub_execute, runs_root=tmp_path / "runs", keepalive_s=0.1)
    monkeypatch.setattr(qa_job_manager, "_MANAGER", mgr)

    # 202 Created
    resp = client.post(
        "/api/v1/qa-runs/jobs",
        json={"serial": "EMU-HTTP", "scenario_filenames": ["demo.json"], "mode": "compare", "restart_app": True},
    )
    assert resp.status_code == 202, resp.text
    job_id = resp.json()["job_id"]
    assert entered.wait(timeout=2.0)

    # Listing shows active serial
    listed = client.get("/api/v1/qa-runs/jobs")
    assert listed.status_code == 200
    assert "EMU-HTTP" in listed.json()["active_serials"]

    # Device mutation routes AND sync /execute MUST fail with 409 DEVICE_BUSY while job owns EMU-HTTP
    for method_path, payload in [
        ("/api/v1/devices/EMU-HTTP/input", {"kind": "tap", "x": 10, "y": 10}),
        ("/api/v1/devices/EMU-HTTP/launch", {"package_name": "com.example.app", "action": "start"}),
        ("/api/v1/devices/EMU-HTTP/install-apk", {"apk_path": "demo_game/a.apk"}),
        ("/api/v1/devices/EMU-HTTP/install-app", {"artifact_path": "demo_game/a.apk"}),
        ("/api/v1/devices/EMU-HTTP/ios-wda/restart", {}),
        ("/api/v1/qa-runs/execute", {"serial": "EMU-HTTP", "scenario_filename": "demo.yaml", "mode": "compare"}),
    ]:
        r = client.post(method_path, json=payload)
        assert r.status_code == 409, f"{method_path} expected 409, got {r.status_code}: {r.text}"
        assert r.json()["error"]["code"] == "DEVICE_BUSY"

    # Bodyless POST to /cancel rejected by strict JSON middleware (415)
    r_415 = client.post(f"/api/v1/qa-runs/jobs/{job_id}/cancel")
    assert r_415.status_code == 415

    # Valid JSON {} cancel returns 200
    r_cancel = client.post(f"/api/v1/qa-runs/jobs/{job_id}/cancel", json={})
    assert r_cancel.status_code == 200
    assert r_cancel.json()["status"] in ("CANCELLING", "CANCELLED")

    proceed.set()
    _wait_terminal(mgr, job_id)

    # GET detail & SSE stream on finished job
    detail = client.get(f"/api/v1/qa-runs/jobs/{job_id}")
    assert detail.status_code == 200
    assert detail.json()["status"] == "CANCELLED"

    sse = client.get(f"/api/v1/qa-runs/jobs/{job_id}/events")
    assert sse.status_code == 200
    assert sse.headers["content-type"].startswith("text/event-stream")
    events = _parse_sse([sse.text])
    assert events[0][0] == "job_snapshot"
    assert events[-1][0] == "job_finished"

    # Unknown job_id fails eagerly with 404 before streaming
    missing = client.get(f"/api/v1/qa-runs/jobs/{'f' * 32}/events")
    assert missing.status_code == 404


def test_http_execute_forwards_restart_app_and_dismiss_popups(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    captured: dict[str, Any] = {}

    def fake_exec(**kwargs: Any) -> dict[str, Any]:
        captured.update(kwargs)
        return {"run_id": "r-sync", "summary": {"status": "UNCHANGED", "headline": "sync ok"}}

    mgr = QaJobManager(runs_root=tmp_path)
    monkeypatch.setattr(qa_job_manager, "_MANAGER", mgr)
    monkeypatch.setattr(qa_runner, "execute_qa_run", fake_exec)

    resp = client.post(
        "/api/v1/qa-runs/execute",
        json={
            "serial": "EMU-SYNC",
            "scenario_filename": "demo.yaml",
            "mode": "compare",
            "restart_app": True,
            "dismiss_popups": False,
        },
    )
    assert resp.status_code == 200, resp.text
    assert captured["restart_app"] is True
    assert captured["dismiss_popups"] is False
    # Mutex released after sync execute
    assert mgr.is_device_busy("EMU-SYNC") is False


# ---------------------------------------------------------------------------
# Multi-device parallel fan-out (/jobs/multi, /jobs/groups/{id}/cancel) & OCR cap
# ---------------------------------------------------------------------------


def test_mutex_try_acquire_many_is_atomic() -> None:
    reg = DeviceMutexRegistry()
    assert reg.try_acquire("DEV-1", "job-existing") is True

    busy = reg.try_acquire_many([("DEV-2", "job-a"), ("DEV-1", "job-b"), ("DEV-3", "job-c")])
    assert busy == ["DEV-1"]
    assert reg.is_busy("DEV-2") is False
    assert reg.is_busy("DEV-3") is False

    assert reg.try_acquire_many([("DEV-2", "job-a"), ("DEV-3", "job-c")]) == []
    assert reg.active_serials() == ["DEV-1", "DEV-2", "DEV-3"]


def test_http_multi_job_runs_parallel_across_platforms_and_filters_by_group_id(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _setup_stub_scenarios(tmp_path, monkeypatch, ["demo.json"], slug="alpha")
    both_running = threading.Barrier(2, timeout=3.0)
    calls: dict[str, dict[str, Any]] = {}
    calls_lock = threading.Lock()

    def fake_exec(**kwargs: Any) -> dict[str, Any]:
        # Barrier proves both device workers truly execute concurrently.
        both_running.wait()
        with calls_lock:
            calls[kwargs["serial"]] = {
                "platform": kwargs["platform"],
                "package_name": kwargs["package_name"],
                "project_slug": kwargs["project_slug"],
            }
        return {"run_id": f"r-{kwargs['serial']}", "summary": {"status": "UNCHANGED", "headline": "ok"}}

    mgr = QaJobManager(execute_fn=fake_exec, runs_root=tmp_path / "runs")
    monkeypatch.setattr(qa_job_manager, "_MANAGER", mgr)

    resp = client.post(
        "/api/v1/qa-runs/jobs/multi",
        json={
            "targets": [
                {"serial": "AOS-01", "platform": "android", "package_name": "com.demo.aos"},
                {"serial": "IOS-01", "platform": "ios", "package_name": "com.demo.ios"},
            ],
            "scenario_filenames": ["demo.json"],
            "mode": "compare",
            "project_slug": "alpha",
        },
    )
    assert resp.status_code == 202, resp.text
    body = resp.json()
    group_id = body["group_id"]
    assert len(body["jobs"]) == 2
    assert body["rejected"] == []
    assert {j["serial"] for j in body["jobs"]} == {"AOS-01", "IOS-01"}
    assert all(j["group_id"] == group_id for j in body["jobs"])

    for item in body["jobs"]:
        done = _wait_terminal(mgr, item["job_id"], slug="alpha")
        assert done["status"] == "SUCCEEDED"

    assert calls["AOS-01"] == {"platform": "android", "package_name": "com.demo.aos", "project_slug": "alpha"}
    assert calls["IOS-01"] == {"platform": "ios", "package_name": "com.demo.ios", "project_slug": "alpha"}

    # Start an unrelated single job in the same project to verify ?group_id filtering.
    other = client.post(
        "/api/v1/qa-runs/jobs",
        json={"serial": "AOS-02", "scenario_filenames": ["demo.json"], "project_slug": "alpha"},
    )
    assert other.status_code == 202
    _wait_terminal(mgr, other.json()["job_id"], slug="alpha")

    filtered = client.get(f"/api/v1/qa-runs/jobs?project_slug=alpha&group_id={group_id}")
    assert filtered.status_code == 200
    assert len(filtered.json()["items"]) == 2
    assert all(j["group_id"] == group_id for j in filtered.json()["items"])

    bad_gid = client.get("/api/v1/qa-runs/jobs?group_id=not-a-hex-id")
    assert bad_gid.status_code == 400
    assert bad_gid.json()["error"]["code"] == "INVALID_GROUP_ID"


def test_http_multi_job_on_busy_policies_and_duplicate_serial(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _setup_stub_scenarios(tmp_path, monkeypatch, ["demo.json"])
    entered = threading.Event()
    proceed = threading.Event()

    def fake_exec(**kwargs: Any) -> dict[str, Any]:
        if kwargs["serial"] == "DEV-BUSY":
            entered.set()
            proceed.wait(timeout=5.0)
        return {"run_id": f"r-{kwargs['serial']}", "summary": {"status": "UNCHANGED", "headline": "ok"}}

    mgr = QaJobManager(execute_fn=fake_exec, runs_root=tmp_path / "runs")
    monkeypatch.setattr(qa_job_manager, "_MANAGER", mgr)

    blocker = client.post("/api/v1/qa-runs/jobs", json={"serial": "DEV-BUSY", "scenario_filenames": ["demo.json"]})
    assert blocker.status_code == 202
    assert entered.wait(timeout=2.0)

    try:
        # Duplicate serial rejected with 400 DUPLICATE_SERIAL
        dup = client.post(
            "/api/v1/qa-runs/jobs/multi",
            json={
                "targets": [{"serial": "DEV-IDLE"}, {"serial": "DEV-IDLE"}],
                "scenario_filenames": ["demo.json"],
            },
        )
        assert dup.status_code == 400
        assert dup.json()["error"]["code"] == "DUPLICATE_SERIAL"

        # fail_all rejects without locking DEV-IDLE
        fail_all = client.post(
            "/api/v1/qa-runs/jobs/multi",
            json={
                "targets": [{"serial": "DEV-BUSY"}, {"serial": "DEV-IDLE"}],
                "scenario_filenames": ["demo.json"],
                "on_busy": "fail_all",
            },
        )
        assert fail_all.status_code == 409
        assert fail_all.json()["error"]["code"] == "DEVICE_BUSY"
        assert mgr.is_device_busy("DEV-IDLE") is False

        # skip_busy when ALL targets are busy returns 409
        all_busy = client.post(
            "/api/v1/qa-runs/jobs/multi",
            json={
                "targets": [{"serial": "DEV-BUSY"}],
                "scenario_filenames": ["demo.json"],
                "on_busy": "skip_busy",
            },
        )
        assert all_busy.status_code == 409

        # skip_busy starts idle targets and reports busy targets in rejected
        partial = client.post(
            "/api/v1/qa-runs/jobs/multi",
            json={
                "targets": [{"serial": "DEV-BUSY"}, {"serial": "DEV-IDLE"}],
                "scenario_filenames": ["demo.json"],
                "on_busy": "skip_busy",
            },
        )
        assert partial.status_code == 202, partial.text
        body = partial.json()
        assert [j["serial"] for j in body["jobs"]] == ["DEV-IDLE"]
        assert len(body["rejected"]) == 1
        assert body["rejected"][0]["serial"] == "DEV-BUSY"
        assert body["rejected"][0]["code"] == "DEVICE_BUSY"
        _wait_terminal(mgr, body["jobs"][0]["job_id"])
    finally:
        proceed.set()
        _wait_terminal(mgr, blocker.json()["job_id"])


def test_http_cancel_job_group_cancels_all_and_enforces_project_isolation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _setup_stub_scenarios(tmp_path, monkeypatch, ["demo.json"], slug="alpha")
    started_count = 0
    started_lock = threading.Lock()
    both_started = threading.Event()
    release = threading.Event()

    def fake_exec(**kwargs: Any) -> dict[str, Any]:
        nonlocal started_count
        with started_lock:
            started_count += 1
            if started_count == 2:
                both_started.set()
        release.wait(timeout=5.0)
        return {"run_id": f"r-{kwargs['serial']}", "summary": {"status": "CANCELLED", "headline": "cancelled"}}

    mgr = QaJobManager(execute_fn=fake_exec, runs_root=tmp_path / "runs")
    monkeypatch.setattr(qa_job_manager, "_MANAGER", mgr)

    created = client.post(
        "/api/v1/qa-runs/jobs/multi",
        json={
            "targets": [{"serial": "GRP-1"}, {"serial": "GRP-2"}],
            "scenario_filenames": ["demo.json"],
            "project_slug": "alpha",
        },
    )
    assert created.status_code == 202
    group_id = created.json()["group_id"]
    assert both_started.wait(timeout=2.0)

    # Cross-project cancel must return 404
    wrong_scope = client.post(f"/api/v1/qa-runs/jobs/groups/{group_id}/cancel?project_slug=beta", json={})
    assert wrong_scope.status_code == 404

    # Correct project cancels all active jobs in the group
    cancelled = client.post(f"/api/v1/qa-runs/jobs/groups/{group_id}/cancel?project_slug=alpha", json={})
    assert cancelled.status_code == 200, cancelled.text
    c_body = cancelled.json()
    assert c_body["group_id"] == group_id
    assert c_body["cancelled_count"] == 2
    assert all(j["status"] in ("CANCELLING", "CANCELLED") for j in c_body["jobs"])

    release.set()
    for item in created.json()["jobs"]:
        done = _wait_terminal(mgr, item["job_id"], slug="alpha")
        assert done["status"] == "CANCELLED"


def test_ocr_semaphore_caps_concurrent_subprocesses(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from types import SimpleNamespace
    from agent.visual_automation.core.models import Region

    fake_python = tmp_path / "python.exe"
    fake_python.write_text("", encoding="utf-8")
    fake_models = tmp_path / "models"
    fake_models.mkdir()
    monkeypatch.setattr(qa_runner, "_ocr_python", lambda: fake_python)
    monkeypatch.setattr(qa_runner, "_ocr_model_root", lambda: fake_models)

    active = 0
    peak = 0
    counter_lock = threading.Lock()

    def fake_run(*args: Any, **kwargs: Any) -> Any:
        nonlocal active, peak
        with counter_lock:
            active += 1
            peak = max(peak, active)
        time.sleep(0.06)
        with counter_lock:
            active -= 1
        out = json.dumps({"ok": True, "regions": [{"text": "GOLD", "bbox": {"x": 0, "y": 0, "width": 10, "height": 10}}]}).encode("utf-8")
        return SimpleNamespace(returncode=0, stdout=out, stderr=b"")

    monkeypatch.setattr(qa_runner.subprocess, "run", fake_run)
    qa_runner.reset_ocr_semaphore(2)
    try:
        png = _png_bytes()
        region = Region(x=0, y=0, width=60, height=40)
        results: list[tuple[str | None, str | None]] = []
        results_lock = threading.Lock()

        def worker() -> None:
            res = qa_runner.extract_roi_ocr_text(png, region, language="ko")
            with results_lock:
                results.append(res)

        threads = [threading.Thread(target=worker) for _ in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=5.0)

        assert len(results) == 4
        assert all(text == "GOLD" and err is None for text, err in results)
        assert peak == 2
    finally:
        qa_runner.reset_ocr_semaphore()


def test_multi_job_baseline_rejects_same_platform_and_allows_cross_platform(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _setup_stub_scenarios(tmp_path, monkeypatch, ["demo.json"])
    mgr = QaJobManager(
        execute_fn=lambda **kw: {"run_id": f"r-{kw['serial']}", "summary": {"status": "BASELINE_SAVED", "headline": "ok"}},
        runs_root=tmp_path / "runs",
    )
    monkeypatch.setattr(qa_job_manager, "_MANAGER", mgr)

    # Same platform (2x android) in baseline mode is rejected with 400 BASELINE_PLATFORM_CONFLICT
    conflict = client.post(
        "/api/v1/qa-runs/jobs/multi",
        json={
            "targets": [
                {"serial": "AOS-1", "platform": "android"},
                {"serial": "AOS-2", "platform": "android"},
            ],
            "scenario_filenames": ["demo.json"],
            "mode": "baseline",
        },
    )
    assert conflict.status_code == 400
    assert conflict.json()["error"]["code"] == "BASELINE_PLATFORM_CONFLICT"

    # Cross platform (1 android + 1 ios) in baseline mode succeeds
    ok = client.post(
        "/api/v1/qa-runs/jobs/multi",
        json={
            "targets": [
                {"serial": "AOS-1", "platform": "android"},
                {"serial": "IOS-1", "platform": "ios"},
            ],
            "scenario_filenames": ["demo.json"],
            "mode": "baseline",
        },
    )
    assert ok.status_code == 202, ok.text
    for item in ok.json()["jobs"]:
        done = _wait_terminal(mgr, item["job_id"])
        assert done["status"] == "SUCCEEDED"


def test_multi_job_partial_start_failure_cancels_already_started_jobs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _setup_stub_scenarios(tmp_path, monkeypatch, ["demo.json"])
    entered = threading.Event()
    release = threading.Event()

    def fake_exec(**kwargs: Any) -> dict[str, Any]:
        entered.set()
        release.wait(timeout=5.0)
        return {"run_id": f"r-{kwargs['serial']}", "summary": {"status": "CANCELLED", "headline": "cancelled"}}

    mgr = QaJobManager(execute_fn=fake_exec, runs_root=tmp_path / "runs")
    original_save = mgr._store.save
    def fail_on_dev_b(snapshot: dict[str, Any]) -> None:
        if snapshot.get("serial") == "DEV-B":
            raise OSError("disk full on second job")
        original_save(snapshot)

    monkeypatch.setattr(mgr._store, "save", fail_on_dev_b)

    with pytest.raises(OSError, match="disk full on second job"):
        mgr.create_multi_job(
            targets=[{"serial": "DEV-A"}, {"serial": "DEV-B"}, {"serial": "DEV-C"}],
            scenario_filenames=["demo.json"],
            on_busy="fail_all",
        )

    # Unstarted targets must NOT remain locked, and the first started job must be cancelling/cancelled.
    assert mgr.is_device_busy("DEV-B") is False
    assert mgr.is_device_busy("DEV-C") is False
    listed = mgr.list_jobs()["items"]
    assert len(listed) == 1
    assert listed[0]["serial"] == "DEV-A"
    assert listed[0]["status"] in ("CANCELLING", "CANCELLED")
    release.set()
    _wait_terminal(mgr, listed[0]["job_id"])
    assert mgr.is_device_busy("DEV-A") is False


def test_list_jobs_with_indexed_group_id_skips_full_disk_scan(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _setup_stub_scenarios(tmp_path, monkeypatch, ["demo.json"])
    mgr = QaJobManager(
        execute_fn=lambda **kw: {"run_id": f"r-{kw['serial']}", "summary": {"status": "UNCHANGED", "headline": "ok"}},
        runs_root=tmp_path / "runs",
    )
    created = mgr.create_multi_job(
        targets=[{"serial": "FAST-1"}, {"serial": "FAST-2"}],
        scenario_filenames=["demo.json"],
    )
    gid = created["group_id"]
    for item in created["jobs"]:
        _wait_terminal(mgr, item["job_id"])

    load_all_called = False

    def forbidden_load_all(slug: str | None) -> list[dict[str, Any]]:
        nonlocal load_all_called
        load_all_called = True
        return []

    monkeypatch.setattr(mgr._store, "load_all", forbidden_load_all)
    result = mgr.list_jobs(group_id=gid)
    assert load_all_called is False
    assert len(result["items"]) == 2


def test_evict_locked_prunes_group_jobs_index(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Code-L2: evicting terminal jobs from memory also removes stale entries from _group_jobs."""
    _setup_stub_scenarios(tmp_path, monkeypatch, ["demo.json"])
    monkeypatch.setattr(qa_job_manager, "MAX_MEMORY_TERMINAL_JOBS", 1)
    mgr = QaJobManager(
        execute_fn=lambda **kw: {"run_id": f"r-{kw['serial']}", "summary": {"status": "UNCHANGED", "headline": "ok"}},
        runs_root=tmp_path / "runs",
    )
    g1 = mgr.create_multi_job(targets=[{"serial": "EV-1"}], scenario_filenames=["demo.json"])
    _wait_terminal(mgr, g1["jobs"][0]["job_id"])
    gid1 = g1["group_id"]
    assert (None, gid1) in mgr._group_jobs

    g2 = mgr.create_multi_job(targets=[{"serial": "EV-2"}], scenario_filenames=["demo.json"])
    _wait_terminal(mgr, g2["jobs"][0]["job_id"])
    g3 = mgr.create_multi_job(targets=[{"serial": "EV-3"}], scenario_filenames=["demo.json"])
    _wait_terminal(mgr, g3["jobs"][0]["job_id"])

    # Trigger eviction with one more job -> gid1 must be pruned from _group_jobs
    assert (None, gid1) not in mgr._group_jobs


def test_extract_roi_ocr_text_cancels_while_waiting_for_semaphore(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Code-L3: OCR semaphore wait honors cancel_check promptly instead of blocking indefinitely."""
    from io import BytesIO
    from PIL import Image
    from agent.visual_automation.core.models import Region

    buf = BytesIO()
    Image.new("RGB", (64, 64), (255, 255, 255)).save(buf, format="PNG")
    fake_py = tmp_path / "python.exe"
    fake_py.write_bytes(b"py")
    fake_models = tmp_path / "models"
    fake_models.mkdir()
    monkeypatch.setattr(qa_runner, "_ocr_python", lambda: fake_py)
    monkeypatch.setattr(qa_runner, "_ocr_model_root", lambda: fake_models)

    sem = threading.BoundedSemaphore(1)
    sem.acquire()
    monkeypatch.setattr(qa_runner, "_OCR_SEMAPHORE", sem)

    checks = 0

    def cancel_after_one_poll() -> bool:
        nonlocal checks
        checks += 1
        return checks >= 2

    text, err = qa_runner.extract_roi_ocr_text(
        buf.getvalue(), Region(0, 0, 32, 32), cancel_check=cancel_after_one_poll
    )
    assert text is None
    assert err == "cancelled"
    assert checks >= 2


def _run_with_recorded_apps(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, installed: Any, **options: Any,
) -> tuple[list[str | None], list[str], dict[str, Any]]:
    """Run shop.json (recorded in com.game.shop), pad.json (Safari) and plain.json (no app)."""
    base = _setup_stub_scenarios(tmp_path, monkeypatch, ["shop.json", "pad.json", "plain.json"])
    for name, app_id in (("shop.json", "com.game.shop"), ("pad.json", "com.apple.mobilesafari")):
        doc = json.loads((base / name).read_text(encoding="utf-8"))
        _write_scenario(base, name, {**doc, "app_id": app_id})
    lookups: list[str] = []

    def list_packages(serial: str, platform: str | None = None) -> dict[str, Any]:
        lookups.append(serial)
        if isinstance(installed, Exception):
            raise installed
        return {"packages": installed, "foreground_package": None}

    monkeypatch.setattr(device_manager, "list_packages", list_packages)
    opened: list[str | None] = []

    def fake_execute(**kwargs: Any) -> dict[str, Any]:
        opened.append(kwargs["package_name"])
        return {"run_id": f"run-{len(opened)}", "summary": {"status": "UNCHANGED", "headline": "ok"}}

    mgr = QaJobManager(execute_fn=fake_execute, runs_root=tmp_path / "runs", keepalive_s=0.1)
    job = mgr.create_job(serial="EMU-1", scenario_filenames=["shop.json", "pad.json", "plain.json"], **options)
    return opened, lookups, _wait_terminal(mgr, job["job_id"])


def test_batch_opens_the_app_each_scenario_was_recorded_in(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    opened, lookups, final = _run_with_recorded_apps(
        tmp_path, monkeypatch, installed=["com.game.shop", "com.other"], package_name="com.other", use_scenario_app=True,
    )
    # Safari is not on this Android device, and plain.json has no recorded app: both use the fallback.
    assert opened == ["com.game.shop", "com.other", "com.other"]
    assert lookups == ["EMU-1"]  # the app list is read once per job
    assert final["status"] == "SUCCEEDED"


def test_batch_keeps_the_chosen_app_by_default(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    opened, lookups, final = _run_with_recorded_apps(
        tmp_path, monkeypatch, installed=["com.game.shop"], package_name="com.other",
    )
    assert opened == ["com.other"] * 3
    assert lookups == []
    assert final["use_scenario_app"] is False


def test_batch_on_ios_opens_apple_apps_that_the_device_does_not_list(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    opened, _, _ = _run_with_recorded_apps(
        tmp_path, monkeypatch, installed=[], platform="ios", use_scenario_app=True,
    )
    assert opened == [None, "com.apple.mobilesafari", None]


def test_batch_still_tries_the_recorded_app_when_the_app_list_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    opened, _, _ = _run_with_recorded_apps(
        tmp_path, monkeypatch, installed=RuntimeError("adb gone"), package_name="com.other", use_scenario_app=True,
    )
    assert opened == ["com.game.shop", "com.apple.mobilesafari", "com.other"]


def test_http_batch_requests_forward_use_scenario_app(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[dict[str, Any]] = []
    monkeypatch.setattr(qa_job_manager, "create_job", lambda **kw: seen.append(kw) or {})
    monkeypatch.setattr(qa_job_manager, "create_multi_job", lambda **kw: seen.append(kw) or {})
    shared = {"scenario_filenames": ["a.json"]}
    assert client.post("/api/v1/qa-runs/jobs", json={**shared, "serial": "EMU-1", "use_scenario_app": True}).status_code == 202
    targets = [{"serial": "EMU-1", "use_scenario_app": True}, {"serial": "EMU-2"}]
    assert client.post("/api/v1/qa-runs/jobs/multi", json={**shared, "targets": targets}).status_code == 202
    assert seen[0]["use_scenario_app"] is True
    assert [t["use_scenario_app"] for t in seen[1]["targets"]] == [True, False]


@pytest.mark.parametrize(
    ("baseline_run_id", "result_status", "job_status"),
    [(None, "NO_BASELINE", "SUCCEEDED"), ("a" * 32, "ERROR", "FAILED")],
)
def test_missing_baseline_is_not_a_failure_unless_one_was_named(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, baseline_run_id: str | None, result_status: str, job_status: str,
) -> None:
    _setup_stub_scenarios(tmp_path, monkeypatch, ["one.json"])

    def fake_execute(**_: Any) -> dict[str, Any]:
        raise DomainError(409, "BASELINE_NOT_FOUND", "No baseline run exists")

    mgr = QaJobManager(execute_fn=fake_execute, runs_root=tmp_path / "runs", keepalive_s=0.1)
    job = mgr.create_job(serial="EMU-1", scenario_filenames=["one.json"], baseline_run_id=baseline_run_id)
    final = _wait_terminal(mgr, job["job_id"])
    assert (final["results"][0]["status"], final["status"]) == (result_status, job_status)
    assert final["results"][0]["error"].startswith("BASELINE_NOT_FOUND")


def test_real_failure_still_fails_a_job_that_also_misses_a_baseline(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _setup_stub_scenarios(tmp_path, monkeypatch, ["one.json", "two.json"])

    def fake_execute(**kwargs: Any) -> dict[str, Any]:
        if kwargs["scenario_filename"] == "one.json":
            raise DomainError(409, "BASELINE_NOT_FOUND", "No baseline run exists")
        raise RuntimeError("device gone")

    mgr = QaJobManager(execute_fn=fake_execute, runs_root=tmp_path / "runs", keepalive_s=0.1)
    job = mgr.create_job(serial="EMU-1", scenario_filenames=["one.json", "two.json"])
    final = _wait_terminal(mgr, job["job_id"])
    assert [r["status"] for r in final["results"]] == ["NO_BASELINE", "ERROR"]
    assert (final["status"], final["error"]) == ("FAILED", "1 of 2 scenarios failed")
