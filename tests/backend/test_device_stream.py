"""Unit & WebSocket integration tests for Stage 2 real-time device streaming (scrcpy H.264 + WDA MJPEG)."""
from __future__ import annotations

import struct
import threading
import time
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from backend.app import runtime_paths
from backend.app.main import app
from backend.app.services import device_manager as dm
from backend.app.services import device_stream as ds

client = TestClient(app)


# ---------------------------------------------------------------------------
# Codec, MJPEG parser, scrcpy framer, and origin guard
# ---------------------------------------------------------------------------


def test_binary_frame_encode_decode_roundtrip() -> None:
    payload = b"\x00\x00\x00\x01\x67\x42\x00\x1f"
    raw = ds.encode_stream_frame(ds.FRAME_H264_CONFIG, "R3CW40ABC", 1080, 2400, payload)
    kind, serial, width, height, out = ds.decode_stream_frame(raw)
    assert kind == ds.FRAME_H264_CONFIG
    assert serial == "R3CW40ABC"
    assert (width, height) == (1080, 2400)
    assert out == payload


def test_iter_mjpeg_frames_handles_boundary_splits_and_multipart_headers() -> None:
    frame1 = b"\xff\xd8\xff\xe0frame-one-bytes\xff\xd9"
    frame2 = b"\xff\xd8\xff\xe0frame-two-bytes\xff\xd9"
    wire = (
        b"--BoundaryString\r\nContent-Type: image/jpeg\r\n\r\n"
        + frame1
        + b"\r\n--BoundaryString\r\nContent-Type: image/jpeg\r\n\r\n"
        + frame2
        + b"\r\n"
    )
    # Feed 3-byte chunks so SOI/EOI markers split across chunk boundaries.
    chunks = (wire[i : i + 3] for i in range(0, len(wire), 3))
    extracted = list(ds.iter_mjpeg_frames(chunks))
    assert extracted == [frame1, frame2]


def test_scrcpy_stream_framer_parses_header_and_packet_flags() -> None:
    framer = ds.ScrcpyStreamFramer(expect_dummy_byte=True)
    dev_name = b"Pixel_8".ljust(64, b"\x00")
    header = b"\x00" + dev_name + b"h264" + struct.pack("!II", 1080, 2400)

    sps_pps = b"\x00\x00\x00\x01\x67SPS\x00\x00\x00\x01\x68PPS"
    idr = b"\x00\x00\x00\x01\x65IDR"
    delta = b"\x00\x00\x00\x01\x41DELTA"

    pkt_cfg = struct.pack("!QI", ds.SCRCPY_FLAG_CONFIG, len(sps_pps)) + sps_pps
    pkt_key = struct.pack("!QI", ds.SCRCPY_FLAG_KEYFRAME | 1000, len(idr)) + idr
    pkt_delta = struct.pack("!QI", 2000, len(delta)) + delta
    wire = header + pkt_cfg + pkt_key + pkt_delta

    # Feed in small chunks to verify partial buffering.
    frames: list[tuple[int, int, int, bytes]] = []
    for i in range(0, len(wire), 17):
        frames.extend(framer.feed(wire[i : i + 17]))

    assert framer.device_name == "Pixel_8"
    assert framer.codec_id == b"h264"
    assert (framer.width, framer.height) == (1080, 2400)
    assert frames == [
        (ds.FRAME_H264_CONFIG, 1080, 2400, sps_pps),
        (ds.FRAME_H264_KEY, 1080, 2400, idr),
        (ds.FRAME_H264_DELTA, 1080, 2400, delta),
    ]

    # Oversized packet length raises cleanly.
    bad = struct.pack("!QI", 0, ds.MAX_FRAME_BYTES + 1)
    with pytest.raises(ValueError, match="exceeds limit"):
        framer.feed(bad)


def test_ws_origin_guard_allows_loopback_and_blocks_external() -> None:
    assert ds.is_allowed_ws_origin(None) is True
    assert ds.is_allowed_ws_origin("http://localhost:3001") is True
    assert ds.is_allowed_ws_origin("http://127.0.0.1:3001") is True
    assert ds.is_allowed_ws_origin("http://[::1]:3001") is True
    assert ds.is_allowed_ws_origin("https://evil.example.com") is False
    assert ds.is_allowed_ws_origin("http://localhost.evil.com:3001") is False


# ---------------------------------------------------------------------------
# StreamInfo + WebSocket endpoint + Hub fan-out / replay / idle teardown
# ---------------------------------------------------------------------------


class _FakeSource(ds.BaseStreamSource):
    def __init__(
        self,
        serial: str,
        platform: str,
        profile: ds.StreamProfile,
        on_frame: ds.FrameCallback,
        on_close: ds.CloseCallback,
        *,
        registry: list["_FakeSource"],
    ) -> None:
        self.serial = serial
        self.platform = platform
        self.profile = profile
        self.codec_name = "jpeg" if platform == "ios" else "h264"
        self._on_frame = on_frame
        self._on_close = on_close
        self.started = False
        self.stopped = threading.Event()
        registry.append(self)

    def start(self) -> None:
        self.started = True
        if self.codec_name == "h264":
            self._on_frame(ds.FRAME_H264_CONFIG, 480, 960, b"\x00\x00\x00\x01\x67CFG")
            self._on_frame(ds.FRAME_H264_KEY, 480, 960, b"\x00\x00\x00\x01\x65KEY")
        else:
            self._on_frame(ds.FRAME_JPEG, 480, 960, b"\xff\xd8JPEG\xff\xd9")

    def stop(self) -> None:
        self.stopped.set()


def test_http_stream_info_reports_scrcpy_and_fallback(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(dm, "resolve_adb_executable", lambda: "adb")
    monkeypatch.setattr(runtime_paths, "resolve_scrcpy_server_path", lambda: None)

    r_fb = client.get("/api/v1/devices/AOS-01/stream-info", params={"platform": "android"})
    assert r_fb.status_code == 200
    assert r_fb.json()["supported"] is False
    assert r_fb.json()["backend"] == "snapshot_fallback"
    assert r_fb.json()["reason"] == "scrcpy_server_unavailable"

    jar = tmp_path / "scrcpy-server"
    jar.write_bytes(b"PK\x03\x04")
    monkeypatch.setattr(runtime_paths, "resolve_scrcpy_server_path", lambda: jar)

    r_ok = client.get("/api/v1/devices/AOS-01/stream-info", params={"platform": "android"})
    assert r_ok.status_code == 200
    assert r_ok.json()["supported"] is True
    assert r_ok.json()["backend"] == "scrcpy_h264"
    assert r_ok.json()["codec"] == "h264"


def test_ws_stream_rejects_external_origin() -> None:
    with pytest.raises(WebSocketDisconnect) as exc_info:
        with client.websocket_connect("/api/v1/devices/ws/stream", headers={"origin": "https://evil.example"}):
            pass
    assert exc_info.value.code == 1008


def test_ws_stream_multiplexes_fanout_replays_config_switches_profile_and_stops_on_idle(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    created: list[_FakeSource] = []
    hub = ds.StreamHub(
        source_factory=lambda s, p, prof, on_f, on_c: _FakeSource(s, p, prof, on_f, on_c, registry=created),
        idle_grace_s=0.05,
    )
    monkeypatch.setattr(ds, "_HUB", hub)

    with client.websocket_connect("/api/v1/devices/ws/stream", headers={"origin": "http://localhost:3001"}) as ws1:
        ws1.send_json({"op": "ping"})
        assert ws1.receive_json() == {"type": "pong"}

        # Subscribe to AOS-01 (H.264) in wall profile
        ws1.send_json({"op": "subscribe", "serial": "AOS-01", "platform": "android", "profile": "wall"})
        sub_ack = ws1.receive_json()
        assert sub_ack["type"] == "stream_subscribed"
        assert sub_ack["codec"] == "h264"

        ready = ws1.receive_json()
        assert ready["type"] == "stream_ready"
        assert ready["width"] == 480

        cfg_frame = ds.decode_stream_frame(ws1.receive_bytes())
        key_frame = ds.decode_stream_frame(ws1.receive_bytes())
        assert cfg_frame[0] == ds.FRAME_H264_CONFIG and cfg_frame[1] == "AOS-01"
        assert key_frame[0] == ds.FRAME_H264_KEY and key_frame[1] == "AOS-01"

        # Second WS client subscribing to same (AOS-01, wall) shares the SAME producer and gets cached config+keyframe.
        with client.websocket_connect("/api/v1/devices/ws/stream") as ws2:
            ws2.send_json({"op": "subscribe", "serial": "AOS-01", "platform": "android", "profile": "wall"})
            assert ws2.receive_json()["type"] == "stream_subscribed"
            assert ws2.receive_json()["type"] == "stream_ready"
            replay_cfg = ds.decode_stream_frame(ws2.receive_bytes())
            replay_key = ds.decode_stream_frame(ws2.receive_bytes())
            assert replay_cfg[0] == ds.FRAME_H264_CONFIG
            assert replay_key[0] == ds.FRAME_H264_KEY
            assert len(created) == 1  # single producer shared by 2 consumers

        # Promote profile from wall -> focus creates a new producer for focus and schedules idle stop on wall.
        ws1.send_json({"op": "set_profile", "serial": "AOS-01", "profile": "focus"})
        assert ws1.receive_json()["profile"] == "focus"
        assert ws1.receive_json()["type"] == "stream_ready"
        assert ds.decode_stream_frame(ws1.receive_bytes())[0] == ds.FRAME_H264_CONFIG
        assert ds.decode_stream_frame(ws1.receive_bytes())[0] == ds.FRAME_H264_KEY
        assert len(created) == 2

    # After both WS clients disconnect, all producers stop within the idle grace window.
    deadline = time.monotonic() + 2.0
    while time.monotonic() < deadline and not all(src.stopped.is_set() for src in created):
        time.sleep(0.02)
    assert all(src.stopped.is_set() for src in created)
    assert hub.active_streams() == []


def test_ws_stream_emits_fallback_when_scrcpy_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    hub = ds.StreamHub(idle_grace_s=0.05)
    monkeypatch.setattr(ds, "_HUB", hub)
    monkeypatch.setattr(dm, "resolve_adb_executable", lambda: "adb")
    monkeypatch.setattr(runtime_paths, "resolve_scrcpy_server_path", lambda: None)

    with client.websocket_connect("/api/v1/devices/ws/stream") as ws:
        ws.send_json({"op": "subscribe", "serial": "AOS-NO-SCRCPY", "platform": "android", "profile": "wall"})
        msg = ws.receive_json()
        assert msg["type"] == "stream_fallback"
        assert msg["serial"] == "AOS-NO-SCRCPY"
        assert msg["reason"] == "scrcpy_server_unavailable"


def test_mailbox_preserves_control_and_config_and_gates_h264_deltas_on_drop() -> None:
    import asyncio

    async def _run() -> None:
        loop = asyncio.get_running_loop()
        mb = ds.StreamConsumerMailbox(loop)

        cfg = ds.encode_stream_frame(ds.FRAME_H264_CONFIG, "S1", 480, 960, b"CFG")
        key = ds.encode_stream_frame(ds.FRAME_H264_KEY, "S1", 480, 960, b"KEY1")
        deltas = [ds.encode_stream_frame(ds.FRAME_H264_DELTA, "S1", 480, 960, f"D{i}".encode()) for i in range(6)]
        key2 = ds.encode_stream_frame(ds.FRAME_H264_KEY, "S1", 480, 960, b"KEY2")
        ctrl = {"type": "stream_ready", "serial": "S1"}

        mb._put_control_on_loop(ctrl)
        mb._put_frame_on_loop("S1", ds.FRAME_H264_CONFIG, cfg, False)
        mb._put_frame_on_loop("S1", ds.FRAME_H264_KEY, key, False)
        # Flood > MAX_H264_BUFFERED_PER_SERIAL deltas: buffer drops and gates deltas until KEY2.
        for d in deltas:
            mb._put_frame_on_loop("S1", ds.FRAME_H264_DELTA, d, False)
        # Subsequent keyframe re-opens delivery.
        mb._put_frame_on_loop("S1", ds.FRAME_H264_KEY, key2, False)

        # Control and H264_CONFIG must NEVER be evicted.
        assert await mb.get() == ctrl
        assert await mb.get() == cfg
        assert await mb.get() == key2

    asyncio.run(_run())


def test_scrcpy_connect_probes_dummy_byte_before_returning() -> None:
    import socket as _socket

    attempts = 0

    def _server(srv: _socket.socket) -> None:
        nonlocal attempts
        # Attempt 1: accept then immediately close (simulating adb forward before app_process listens).
        c1, _ = srv.accept()
        attempts += 1
        c1.close()
        # Attempt 2: accept and send the 1-byte scrcpy dummy handshake byte.
        c2, _ = srv.accept()
        attempts += 1
        c2.sendall(b"\x00")
        time.sleep(0.2)
        c2.close()

    with _socket.socket(_socket.AF_INET, _socket.SOCK_STREAM) as srv:
        srv.bind(("127.0.0.1", 0))
        srv.listen(4)
        port = srv.getsockname()[1]
        t = threading.Thread(target=_server, args=(srv,), daemon=True)
        t.start()

        src = ds.ScrcpyStreamSource(
            "AOS-DUMMY",
            adb_path="adb",
            server_path="scrcpy-server",
            server_version="3.1",
            profile="wall",
            on_frame=lambda *a: None,
            on_close=lambda *a: None,
        )
        sock = src._connect_and_probe_dummy(port)
        assert sock is not None
        sock.close()
        t.join(timeout=2.0)
        assert attempts == 2


def test_scrcpy_version_env_validation() -> None:
    assert runtime_paths.resolve_scrcpy_server_version({"QA_SCRCPY_SERVER_VERSION": "3.1"}) == "3.1"
    assert runtime_paths.resolve_scrcpy_server_version({"QA_SCRCPY_SERVER_VERSION": "3.1.2"}) == "3.1.2"
    # Shell-injection or invalid version strings safely fall back to the default version.
    assert runtime_paths.resolve_scrcpy_server_version({"QA_SCRCPY_SERVER_VERSION": "3.1; rm -rf /"}) == runtime_paths.DEFAULT_SCRCPY_SERVER_VERSION


def test_ws_stale_fallback_does_not_evict_switched_profile(monkeypatch: pytest.MonkeyPatch) -> None:
    """Code-H1: single writer + stale wall fallback must not remove active focus subscription."""
    registry: list[_FakeSource] = []

    def factory(serial: str, platform: str, profile: ds.StreamProfile, on_frame, on_close):
        return _FakeSource(serial, platform, profile, on_frame, on_close, registry=registry)

    hub = ds.StreamHub(source_factory=factory, idle_grace_s=0.0)
    monkeypatch.setattr(ds, "_HUB", hub)

    with client.websocket_connect("/api/v1/devices/ws/stream", headers={"origin": "http://127.0.0.1:3001"}) as ws:
        ws.send_json({"op": "ping"})
        assert ws.receive_json() == {"type": "pong"}

        ws.send_json({"op": "subscribe", "serial": "AOS-SW", "platform": "android", "profile": "wall"})
        assert ws.receive_json()["profile"] == "wall"
        assert ws.receive_json()["type"] == "stream_ready"
        assert ds.decode_stream_frame(ws.receive_bytes())[0] == ds.FRAME_H264_CONFIG
        assert ds.decode_stream_frame(ws.receive_bytes())[0] == ds.FRAME_H264_KEY

        # Switch same serial to focus profile
        ws.send_json({"op": "set_profile", "serial": "AOS-SW", "platform": "android", "profile": "focus"})
        ack = ws.receive_json()
        assert ack["type"] == "stream_subscribed" and ack["profile"] == "focus"
        ready = ws.receive_json()
        assert ready["type"] == "stream_ready" and ready["profile"] == "focus"
        assert ds.decode_stream_frame(ws.receive_bytes())[0] == ds.FRAME_H264_CONFIG
        assert ds.decode_stream_frame(ws.receive_bytes())[0] == ds.FRAME_H264_KEY

        # Stale wall close/fallback arriving late must NOT evict the active focus subscription.
        wall_src = registry[0]
        wall_src._on_close("stale_wall_exit")
        focus_src = registry[1]
        focus_src._on_frame(ds.FRAME_H264_KEY, 720, 1280, b"\x00\x00\x00\x01\x65idr2")
        assert ds.decode_stream_frame(ws.receive_bytes())[1] == "AOS-SW"

        ws.send_json({"op": "unsubscribe", "serial": "AOS-SW"})
        assert ws.receive_json() == {"type": "stream_unsubscribed", "serial": "AOS-SW"}


def test_hub_immediately_stops_idle_sibling_profile_on_switch() -> None:
    """Code-H2: switching wall->focus tears down idle sibling producer immediately even with idle_grace_s > 0."""
    import asyncio

    registry: list[_FakeSource] = []

    def factory(serial: str, platform: str, profile: ds.StreamProfile, on_frame, on_close):
        return _FakeSource(serial, platform, profile, on_frame, on_close, registry=registry)

    hub = ds.StreamHub(source_factory=factory, idle_grace_s=30.0)

    async def _run() -> None:
        loop = asyncio.get_running_loop()
        mb = ds.StreamConsumerMailbox(loop)
        hub.subscribe(consumer_id="c1", mailbox=mb, serial="AOS-SIB", platform="android", profile="wall")
        hub.unsubscribe("c1", "AOS-SIB")
        # Wall producer is now idle (grace=30s)
        assert registry[0].stopped.is_set() is False
        # Subscribing to focus immediately tears down idle wall producer
        hub.subscribe(consumer_id="c1", mailbox=mb, serial="AOS-SIB", platform="android", profile="focus")
        assert registry[0].stopped.is_set() is True
        assert [s["profile"] for s in hub.active_streams()] == ["focus"]
        hub.shutdown()

    asyncio.run(_run())


def test_scrcpy_remote_path_cleanup_false_and_gop_option(monkeypatch: pytest.MonkeyPatch) -> None:
    """Code-H2 & Code-M3: per-profile remote JAR path, cleanup=false, and i-frame-interval=2."""
    assert ds.scrcpy_remote_path_for_profile("wall") != ds.scrcpy_remote_path_for_profile("focus")

    pushed: list[list[str]] = []
    spawned: list[list[str]] = []

    class _DummyProc:
        def poll(self):
            return 0
        def terminate(self):
            pass
        def wait(self, timeout=None):
            return 0

    def fake_run(cmd, **kwargs):
        pushed.append(list(cmd))
        return None

    def fake_popen(cmd, **kwargs):
        spawned.append(list(cmd))
        return _DummyProc()

    monkeypatch.setattr(ds.subprocess, "run", fake_run)
    monkeypatch.setattr(ds.subprocess, "Popen", fake_popen)

    closed_reasons: list[str | None] = []
    src = ds.ScrcpyStreamSource(
        "AOS-ARGS",
        adb_path="adb",
        server_path="scrcpy-server",
        server_version="3.1",
        profile="focus",
        on_frame=lambda *a: None,
        on_close=lambda r: closed_reasons.append(r),
    )
    src._run()
    assert pushed[0][-1] == ds.scrcpy_remote_path_for_profile("focus")
    assert spawned, "scrcpy server Popen was not invoked"
    args = spawned[0]
    assert f"CLASSPATH={ds.scrcpy_remote_path_for_profile('focus')}" in args
    assert "cleanup=false" in args
    assert "video_codec_options=i-frame-interval=2" in args


def test_wda_mjpeg_closes_conn_on_retry_error_and_updates_rotated_dimensions(monkeypatch: pytest.MonkeyPatch) -> None:
    """Code-L1: retry exceptions close HTTPConnection and rotated JPEG frames update (width, height)."""
    from io import BytesIO
    from PIL import Image

    def _make_jpeg(w: int, h: int) -> bytes:
        buf = BytesIO()
        Image.new("RGB", (w, h), (10, 20, 30)).save(buf, format="JPEG")
        return buf.getvalue()

    j_port = _make_jpeg(64, 128)
    j_land = _make_jpeg(128, 64)
    stream_payload = b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + j_port + b"\r\n--frame\r\nContent-Type: image/jpeg\r\n\r\n" + j_land + b"\r\n"

    closed_conns: list[int] = []
    attempts = 0

    class _FakeResp:
        status = 200
        def __init__(self, data: bytes) -> None:
            self._buf = BytesIO(data)
        def read1(self, n: int) -> bytes:
            return self._buf.read(n)

    class _FakeConn:
        def __init__(self, host, port, timeout=None) -> None:
            nonlocal attempts
            attempts += 1
            self._idx = attempts
        def request(self, method, path) -> None:
            if self._idx == 1:
                raise OSError("transient connection reset")
        def getresponse(self):
            return _FakeResp(stream_payload)
        def close(self) -> None:
            closed_conns.append(self._idx)

    monkeypatch.setattr(ds.http.client, "HTTPConnection", _FakeConn)
    frames: list[tuple[int, int, int]] = []
    src = ds.WdaMjpegStreamSource(
        "IOS-ROT",
        ensure_port=lambda _s: 9100,
        stop_port=lambda _s: None,
        on_frame=lambda kind, w, h, _p: frames.append((kind, w, h)),
        on_close=lambda _r: None,
    )
    src._run()
    # First failed attempt closed cleanly; second succeeded and closed in finally
    assert 1 in closed_conns
    assert 2 in closed_conns
    assert frames == [(ds.FRAME_JPEG, 64, 128), (ds.FRAME_JPEG, 128, 64)]
