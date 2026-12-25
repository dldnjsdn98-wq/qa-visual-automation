"""Stage 2 real-time device streaming hub: Android scrcpy H.264 + iOS WDA MJPEG over WebSocket.

Security & Black Box boundary:
- ``scrcpy-server`` runs strictly read-only (``control=false``, ``audio=false``); all input
  continues to flow through allowlisted ``POST /api/v1/devices/{serial}/input``.
- Every external command uses ``shell=False`` argv vectors with validated serials/ports.
- Loopback connections only (``127.0.0.1``); proxy settings are bypassed via ``http.client`` / raw sockets.
- Per-device single producer fan-out to N WebSocket consumers with per-serial mailboxes
  (control/config messages are never dropped; H.264 drops gate deltas until the next keyframe;
  JPEG uses Latest-Only) and automatic idle teardown (5s grace).
"""
from __future__ import annotations

import asyncio
import atexit
from collections import deque
from dataclasses import dataclass
import http.client
import io
import logging
import re
import secrets
import socket
import struct
import subprocess
import threading
import time
from typing import Any, Callable, Iterator, Literal

from PIL import Image

from backend.app import runtime_paths
from backend.app.errors import DomainError
from backend.app.services import device_manager

logger = logging.getLogger(__name__)

# Binary WebSocket frame kinds
FRAME_JPEG = 1
FRAME_H264_CONFIG = 2
FRAME_H264_KEY = 3
FRAME_H264_DELTA = 4

StreamProfile = Literal["wall", "focus"]
VALID_STREAM_PROFILES: frozenset[str] = frozenset({"wall", "focus"})

SCRCPY_REMOTE_PATH = "/data/local/tmp/scrcpy-server-qa.jar"


def scrcpy_remote_path_for_profile(profile: StreamProfile) -> str:
    """Profile-scoped remote JAR path so concurrent wall/focus pushes never overwrite an active JAR."""
    return f"/data/local/tmp/scrcpy-server-qa-{profile}.jar"
SCRCPY_FLAG_CONFIG = 1 << 63
SCRCPY_FLAG_KEYFRAME = 1 << 62
SCRCPY_HEADER_SIZE = 76  # 64B device_name + 4B codec_id + 4B width + 4B height
SCRCPY_PACKET_HEADER_SIZE = 12  # 8B pts_and_flags + 4B packet_size

MAX_FRAME_BYTES = 4 * 1024 * 1024  # 4 MiB safety cap per frame/packet
MAX_SUBSCRIPTIONS_PER_WS = 16
MAX_H264_BUFFERED_PER_SERIAL = 4
MAX_CONTROL_BUFFERED = 256
DEFAULT_IDLE_GRACE_S = 5.0
SCRCPY_CONNECT_TIMEOUT_S = 8.0
WDA_MJPEG_TIMEOUT_S = 5.0
_CREATE_NO_WINDOW = 0x08000000

LOOPBACK_ORIGIN_RE = re.compile(r"^https?://(localhost|127\.0\.0\.1|\[::1\])(:[0-9]+)?$", re.IGNORECASE)


@dataclass(frozen=True)
class ProfileSpec:
    max_size: int
    max_fps: int
    bit_rate: int


PROFILE_SPECS: dict[str, ProfileSpec] = {
    "wall": ProfileSpec(max_size=480, max_fps=12, bit_rate=1_500_000),
    "focus": ProfileSpec(max_size=1080, max_fps=24, bit_rate=4_000_000),
}


def is_allowed_ws_origin(origin: str | None) -> bool:
    """Allow missing Origin (native/test clients) or loopback origins matching CORS policy."""
    if not origin:
        return True
    return bool(LOOPBACK_ORIGIN_RE.fullmatch(origin.strip()))


def validate_stream_profile(profile: str | None) -> StreamProfile:
    value = (profile or "wall").strip().lower()
    if value not in VALID_STREAM_PROFILES:
        raise DomainError(400, "INVALID_REQUEST", f"Invalid stream profile: {profile!r}", field="profile")
    return value  # type: ignore[return-value]


# ---------------------------------------------------------------------------
# Binary frame codec (header + payload)
# ---------------------------------------------------------------------------

def encode_stream_frame(kind: int, serial: str, width: int, height: int, payload: bytes) -> bytes:
    """Pack one stream frame for the multiplexed binary WebSocket channel."""
    serial_bytes = serial.encode("utf-8")
    if not 1 <= len(serial_bytes) <= 128:
        raise ValueError("serial UTF-8 length must be 1..128 bytes")
    w = max(0, min(65535, int(width)))
    h = max(0, min(65535, int(height)))
    header = struct.pack("!BB", kind & 0xFF, len(serial_bytes)) + serial_bytes + struct.pack("!HH", w, h)
    return header + payload


def decode_stream_frame(raw: bytes) -> tuple[int, str, int, int, bytes]:
    """Decode a binary stream frame back into ``(kind, serial, width, height, payload)``."""
    if len(raw) < 6:
        raise ValueError("stream frame too short")
    kind, serial_len = struct.unpack("!BB", raw[:2])
    if serial_len < 1 or len(raw) < 2 + serial_len + 4:
        raise ValueError("malformed stream frame header")
    serial = raw[2 : 2 + serial_len].decode("utf-8")
    width, height = struct.unpack("!HH", raw[2 + serial_len : 6 + serial_len])
    return kind, serial, width, height, raw[6 + serial_len :]


# ---------------------------------------------------------------------------
# Per-WS consumer mailbox (preserves control + H264 config; per-serial drop policy)
# ---------------------------------------------------------------------------

class StreamConsumerMailbox:
    """Event-loop-affine mailbox for one WebSocket connection.

    - JSON control messages and ``FRAME_H264_CONFIG`` are queued separately and never evicted by video traffic.
    - Video frames are buffered per-serial:
      * JPEG: Latest-Only (max 1 pending frame per serial).
      * H.264: bounded (4 frames per serial); if a frame must be dropped due to slow client
        backpressure, subsequent deltas for that serial are skipped until the next ``FRAME_H264_KEY``
        so the H.264 reference chain never corrupts.
    """

    def __init__(self, loop: asyncio.AbstractEventLoop) -> None:
        self.loop = loop
        self._control: deque[bytes | dict[str, Any]] = deque()
        self._video: dict[str, deque[bytes]] = {}
        self._needs_key: set[str] = set()
        self._order: deque[str] = deque()
        self._wake = asyncio.Event()

    def push_control(self, item: bytes | dict[str, Any]) -> None:
        """Enqueue a JSON control event or H.264 config packet (thread-safe)."""
        if self.loop.is_closed():
            return
        try:
            self.loop.call_soon_threadsafe(self._put_control_on_loop, item)
        except RuntimeError:
            pass

    def push_frame(self, serial: str, kind: int, encoded: bytes, *, gate_deltas_until_key: bool = False) -> None:
        """Enqueue a binary video frame for ``serial`` (thread-safe)."""
        if self.loop.is_closed():
            return
        try:
            self.loop.call_soon_threadsafe(self._put_frame_on_loop, serial, kind, encoded, gate_deltas_until_key)
        except RuntimeError:
            pass

    def clear_serial(self, serial: str) -> None:
        if self.loop.is_closed():
            return
        try:
            self.loop.call_soon_threadsafe(self._clear_serial_on_loop, serial)
        except RuntimeError:
            pass

    def _put_control_on_loop(self, item: bytes | dict[str, Any]) -> None:
        if len(self._control) < MAX_CONTROL_BUFFERED:
            self._control.append(item)
            self._wake.set()

    def _put_frame_on_loop(self, serial: str, kind: int, encoded: bytes, gate_deltas_until_key: bool) -> None:
        if kind == FRAME_H264_CONFIG:
            self._put_control_on_loop(encoded)
            return
        buf = self._video.get(serial)
        if buf is None:
            buf = deque()
            self._video[serial] = buf
            self._order.append(serial)
        if kind == FRAME_JPEG:
            buf.clear()
            buf.append(encoded)
            self._wake.set()
            return
        # H.264 keyframe / delta policy
        if kind == FRAME_H264_KEY:
            buf.clear()
            buf.append(encoded)
            if gate_deltas_until_key:
                # Stale replay still image shown immediately; wait for a live keyframe before deltas (M2).
                self._needs_key.add(serial)
            else:
                self._needs_key.discard(serial)
            self._wake.set()
            return
        # FRAME_H264_DELTA
        if serial in self._needs_key:
            return
        if len(buf) >= MAX_H264_BUFFERED_PER_SERIAL:
            buf.clear()
            self._needs_key.add(serial)
            return
        buf.append(encoded)
        self._wake.set()

    def _clear_serial_on_loop(self, serial: str) -> None:
        self._video.pop(serial, None)
        self._needs_key.discard(serial)

    async def get(self) -> bytes | dict[str, Any]:
        """Await the next item to send (control/config prioritized, round-robin across serials)."""
        while True:
            if self._control:
                return self._control.popleft()
            while self._order:
                serial = self._order.popleft()
                buf = self._video.get(serial)
                if not buf:
                    self._video.pop(serial, None)
                    continue
                item = buf.popleft()
                if buf:
                    self._order.append(serial)
                else:
                    self._video.pop(serial, None)
                return item
            self._wake.clear()
            await self._wake.wait()


# ---------------------------------------------------------------------------
# Pure stream parsers (MJPEG & scrcpy v2/v3 H.264 framing)
# ---------------------------------------------------------------------------

_JPEG_SOI = b"\xff\xd8"
_JPEG_EOI = b"\xff\xd9"


def iter_mjpeg_frames(chunks: Iterator[bytes], *, max_frame_bytes: int = MAX_FRAME_BYTES) -> Iterator[bytes]:
    """Extract complete JPEG frames (SOI..EOI) from a chunked MJPEG byte stream."""
    buf = bytearray()
    for chunk in chunks:
        if not chunk:
            continue
        buf.extend(chunk)
        while True:
            start = buf.find(_JPEG_SOI)
            if start < 0:
                if len(buf) > 1:
                    del buf[:-1]
                break
            if start > 0:
                del buf[:start]
            end = buf.find(_JPEG_EOI, 2)
            if end < 0:
                if len(buf) > max_frame_bytes:
                    buf.clear()
                break
            frame_end = end + 2
            frame = bytes(buf[:frame_end])
            del buf[:frame_end]
            if len(frame) <= max_frame_bytes:
                yield frame


def _probe_jpeg_size(jpeg_bytes: bytes) -> tuple[int, int]:
    try:
        with Image.open(io.BytesIO(jpeg_bytes)) as img:
            return img.size
    except Exception:  # noqa: BLE001
        return 0, 0


class ScrcpyStreamFramer:
    """Stateful parser for scrcpy v2/v3 video socket stream (meta header + framed H.264 packets)."""

    def __init__(self, *, expect_dummy_byte: bool = True, max_packet_bytes: int = MAX_FRAME_BYTES) -> None:
        self._expect_dummy = expect_dummy_byte
        self._max_packet_bytes = max_packet_bytes
        self._buf = bytearray()
        self._header_parsed = False
        self.device_name: str = ""
        self.codec_id: bytes = b""
        self.width: int = 0
        self.height: int = 0

    def feed(self, data: bytes) -> list[tuple[int, int, int, bytes]]:
        """Feed socket bytes and return ``[(kind, width, height, payload), ...]``."""
        if data:
            self._buf.extend(data)
        out: list[tuple[int, int, int, bytes]] = []

        if self._expect_dummy:
            if len(self._buf) < 1:
                return out
            del self._buf[:1]
            self._expect_dummy = False

        if not self._header_parsed:
            if len(self._buf) < SCRCPY_HEADER_SIZE:
                return out
            hdr = bytes(self._buf[:SCRCPY_HEADER_SIZE])
            del self._buf[:SCRCPY_HEADER_SIZE]
            self.device_name = hdr[:64].split(b"\x00", 1)[0].decode("utf-8", errors="replace")
            self.codec_id = hdr[64:68]
            self.width, self.height = struct.unpack("!II", hdr[68:76])
            self._header_parsed = True

        while len(self._buf) >= SCRCPY_PACKET_HEADER_SIZE:
            pts_flags, pkt_size = struct.unpack("!QI", self._buf[:SCRCPY_PACKET_HEADER_SIZE])
            if pkt_size > self._max_packet_bytes:
                raise ValueError(f"scrcpy packet exceeds limit ({pkt_size} > {self._max_packet_bytes})")
            total = SCRCPY_PACKET_HEADER_SIZE + pkt_size
            if len(self._buf) < total:
                break
            payload = bytes(self._buf[SCRCPY_PACKET_HEADER_SIZE:total])
            del self._buf[:total]
            if pkt_size == 0:
                continue
            if pts_flags & SCRCPY_FLAG_CONFIG:
                kind = FRAME_H264_CONFIG
            elif pts_flags & SCRCPY_FLAG_KEYFRAME:
                kind = FRAME_H264_KEY
            else:
                kind = FRAME_H264_DELTA
            out.append((kind, self.width, self.height, payload))
        return out


# ---------------------------------------------------------------------------
# Stream Sources (abstract + iOS WDA MJPEG + Android scrcpy H.264)
# ---------------------------------------------------------------------------

FrameCallback = Callable[[int, int, int, bytes], None]
CloseCallback = Callable[[str | None], None]


def _pick_free_loopback_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


class BaseStreamSource:
    codec_name: str = "jpeg"

    def start(self) -> None:
        raise NotImplementedError

    def stop(self) -> None:
        raise NotImplementedError


class WdaMjpegStreamSource(BaseStreamSource):
    """Reads loopback WDA MJPEG stream (``http://127.0.0.1:<port>``) and emits JPEG frames."""

    codec_name = "jpeg"

    def __init__(
        self,
        serial: str,
        *,
        ensure_port: Callable[[str], int],
        stop_port: Callable[[str], None] | None,
        on_frame: FrameCallback,
        on_close: CloseCallback,
        timeout_s: float = WDA_MJPEG_TIMEOUT_S,
    ) -> None:
        self._serial = serial
        self._ensure_port = ensure_port
        self._stop_port = stop_port
        self._on_frame = on_frame
        self._on_close = on_close
        self._timeout_s = timeout_s
        self._stop_event = threading.Event()
        self._conn: http.client.HTTPConnection | None = None
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        self._thread = threading.Thread(target=self._run, name=f"wda-mjpeg-{self._serial[:8]}", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        conn = self._conn
        if conn is not None:
            try:
                conn.close()
            except Exception:  # noqa: BLE001
                pass

    def _run(self) -> None:
        reason: str | None = None
        acquired_port = False
        try:
            host_port = self._ensure_port(self._serial)
            acquired_port = True
            resp = None
            deadline = time.monotonic() + 3.0
            last_err: Exception | None = None
            while not self._stop_event.is_set() and time.monotonic() < deadline:
                conn: http.client.HTTPConnection | None = None
                try:
                    conn = http.client.HTTPConnection("127.0.0.1", host_port, timeout=self._timeout_s)
                    self._conn = conn
                    conn.request("GET", "/")
                    resp = conn.getresponse()
                    if resp.status == 200:
                        break
                    last_err = RuntimeError(f"WDA MJPEG HTTP {resp.status}")
                    conn.close()
                    self._conn = None
                    resp = None
                except Exception as exc:  # noqa: BLE001
                    last_err = exc
                    if conn is not None:
                        try:
                            conn.close()
                        except Exception:  # noqa: BLE001
                            pass
                        if self._conn is conn:
                            self._conn = None
                self._stop_event.wait(0.2)
            if resp is None:
                reason = f"wda_mjpeg_unavailable: {last_err}" if last_err else "wda_mjpeg_unavailable"
                return

            def _chunks() -> Iterator[bytes]:
                read_fn = getattr(resp, "read1", None) or resp.read
                while not self._stop_event.is_set():
                    data = read_fn(32768)
                    if not data:
                        break
                    yield data

            width = 0
            height = 0
            for jpeg_bytes in iter_mjpeg_frames(_chunks()):
                if self._stop_event.is_set():
                    break
                probed_w, probed_h = _probe_jpeg_size(jpeg_bytes)
                if probed_w > 0 and probed_h > 0:
                    width, height = probed_w, probed_h
                self._on_frame(FRAME_JPEG, width, height, jpeg_bytes)
        except Exception as exc:  # noqa: BLE001
            if not self._stop_event.is_set():
                reason = f"wda_mjpeg_error: {type(exc).__name__}"
                logger.debug("WDA MJPEG stream stopped for %s: %s", self._serial, exc)
        finally:
            if self._conn is not None:
                try:
                    self._conn.close()
                except Exception:  # noqa: BLE001
                    pass
            # Always release refcounted go-ios forward in _run finally (even on EOF/error).
            if acquired_port and self._stop_port is not None:
                try:
                    self._stop_port(self._serial)
                except Exception:  # noqa: BLE001
                    pass
            self._on_close(reason)


class ScrcpyStreamSource(BaseStreamSource):
    """Launches read-only ``scrcpy-server`` via adb forward and emits Annex-B H.264 NAL packets."""

    codec_name = "h264"

    def __init__(
        self,
        serial: str,
        *,
        adb_path: str,
        server_path: str,
        server_version: str,
        profile: StreamProfile,
        on_frame: FrameCallback,
        on_close: CloseCallback,
    ) -> None:
        self._serial = serial
        self._adb_path = adb_path
        self._server_path = server_path
        self._server_version = server_version
        self._profile = profile
        self._remote_path = scrcpy_remote_path_for_profile(profile)
        self._spec = PROFILE_SPECS[profile]
        self._on_frame = on_frame
        self._on_close = on_close
        self._stop_event = threading.Event()
        self._proc: subprocess.Popen[bytes] | None = None
        self._sock: socket.socket | None = None
        self._local_port: int | None = None
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        self._thread = threading.Thread(target=self._run, name=f"scrcpy-{self._serial[:8]}", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        sock = self._sock
        if sock is not None:
            try:
                sock.close()
            except Exception:  # noqa: BLE001
                pass
        proc = self._proc
        if proc is not None and proc.poll() is None:
            try:
                proc.terminate()
                proc.wait(timeout=2.0)
            except Exception:  # noqa: BLE001
                try:
                    proc.kill()
                except Exception:  # noqa: BLE001
                    pass

    def _run(self) -> None:
        reason: str | None = None
        local_port: int | None = None
        creationflags = _CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
        try:
            scid = f"{secrets.randbelow(0x7FFFFFFF):08x}"
            if self._stop_event.is_set():
                return
            subprocess.run(
                [self._adb_path, "-s", self._serial, "push", self._server_path, self._remote_path],
                capture_output=True,
                shell=False,
                timeout=15.0,
                check=True,
                creationflags=creationflags,
            )
            if self._stop_event.is_set():
                return
            local_port = _pick_free_loopback_port()
            self._local_port = local_port
            subprocess.run(
                [self._adb_path, "-s", self._serial, "forward", f"tcp:{local_port}", f"localabstract:scrcpy_{scid}"],
                capture_output=True,
                shell=False,
                timeout=10.0,
                check=True,
                creationflags=creationflags,
            )
            if self._stop_event.is_set():
                return
            server_args = [
                self._adb_path,
                "-s",
                self._serial,
                "shell",
                f"CLASSPATH={self._remote_path}",
                "app_process",
                "/",
                "com.genymobile.scrcpy.Server",
                self._server_version,
                f"scid={scid}",
                "tunnel_forward=true",
                "audio=false",
                "control=false",
                "cleanup=false",
                "video_codec=h264",
                "video_codec_options=i-frame-interval=2",
                f"max_size={self._spec.max_size}",
                f"max_fps={self._spec.max_fps}",
                f"video_bit_rate={self._spec.bit_rate}",
                "send_device_meta=true",
                "send_frame_meta=true",
                "send_codec_meta=true",
                "send_dummy_byte=true",
            ]
            # DEVNULL prevents adb shell stdout/stderr pipe buffer deadlocks on long sessions (M4).
            self._proc = subprocess.Popen(
                server_args,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                shell=False,
                creationflags=creationflags,
            )

            # Connect AND probe the 1-byte dummy byte so adb forward never fools us before app_process listens (H1).
            sock = self._connect_and_probe_dummy(local_port)
            if sock is None:
                if not self._stop_event.is_set():
                    reason = "scrcpy_connect_timeout"
                return
            self._sock = sock
            sock.settimeout(2.0)
            framer = ScrcpyStreamFramer(expect_dummy_byte=False)

            while not self._stop_event.is_set():
                try:
                    chunk = sock.recv(65536)
                except socket.timeout:
                    if self._proc is not None and self._proc.poll() is not None:
                        reason = "scrcpy_server_exited"
                        break
                    continue
                if not chunk:
                    reason = "scrcpy_eof" if not self._stop_event.is_set() else None
                    break
                for kind, width, height, payload in framer.feed(chunk):
                    if self._stop_event.is_set():
                        break
                    self._on_frame(kind, width, height, payload)
        except Exception as exc:  # noqa: BLE001
            if not self._stop_event.is_set():
                reason = f"scrcpy_error: {type(exc).__name__}"
                logger.debug("scrcpy stream stopped for %s: %s", self._serial, exc)
        finally:
            self.stop()
            if local_port is not None:
                try:
                    subprocess.run(
                        [self._adb_path, "-s", self._serial, "forward", "--remove", f"tcp:{local_port}"],
                        capture_output=True,
                        shell=False,
                        timeout=5.0,
                        creationflags=creationflags,
                    )
                except Exception:  # noqa: BLE001
                    pass
            self._on_close(reason)

    def _connect_and_probe_dummy(self, port: int) -> socket.socket | None:
        """Connect to adb-forwarded scrcpy socket and confirm the 1-byte dummy handshake."""
        deadline = time.monotonic() + SCRCPY_CONNECT_TIMEOUT_S
        while not self._stop_event.is_set() and time.monotonic() < deadline:
            if self._proc is not None and self._proc.poll() is not None:
                return None
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            try:
                sock.settimeout(0.5)
                sock.connect(("127.0.0.1", port))
                dummy = sock.recv(1)
                if len(dummy) == 1:
                    return sock
                sock.close()
            except OSError:
                sock.close()
            self._stop_event.wait(0.15)
        return None


# ---------------------------------------------------------------------------
# StreamHub: per-(serial, profile) single producer -> N async WS consumers
# ---------------------------------------------------------------------------

SourceFactory = Callable[[str, str, StreamProfile, FrameCallback, CloseCallback], BaseStreamSource]


@dataclass
class _Consumer:
    consumer_id: str
    mailbox: StreamConsumerMailbox


class _ActiveProducer:
    def __init__(self, serial: str, platform: str, profile: StreamProfile, codec: str) -> None:
        self.serial = serial
        self.platform = platform
        self.profile = profile
        self.codec = codec
        self.source: BaseStreamSource | None = None
        self.consumers: dict[str, _Consumer] = {}
        self.last_config: bytes | None = None
        self.last_keyframe: bytes | None = None
        self.last_width: int = 0
        self.last_height: int = 0
        self.ready_sent: bool = False
        self.idle_timer: threading.Timer | None = None
        self.closed: bool = False


class StreamHub:
    """Manages per-device real-time stream producers and fans out frames to WebSocket consumers."""

    def __init__(
        self,
        *,
        source_factory: SourceFactory | None = None,
        idle_grace_s: float = DEFAULT_IDLE_GRACE_S,
    ) -> None:
        self._lock = threading.Lock()
        self._producers: dict[tuple[str, StreamProfile], _ActiveProducer] = {}
        self._source_factory = source_factory
        self._idle_grace_s = max(0.0, float(idle_grace_s))

    def get_stream_info(self, serial: str, platform: str | None = None) -> dict[str, Any]:
        """Inspect whether real-time streaming is available for ``serial`` without starting a stream."""
        validated = device_manager.validate_serial(serial)
        validated_platform = device_manager.validate_platform(platform)
        resolved_platform = validated_platform or self._infer_platform(validated)

        if resolved_platform == "ios":
            ios_provider = device_manager._ios_provider()
            if ios_provider.is_available():
                return {
                    "serial": validated,
                    "platform": "ios",
                    "supported": True,
                    "backend": "wda_mjpeg",
                    "codec": "jpeg",
                    "reason": None,
                    "ws_path": "/api/v1/devices/ws/stream",
                }
            return {
                "serial": validated,
                "platform": "ios",
                "supported": False,
                "backend": "snapshot_fallback",
                "codec": "jpeg",
                "reason": "go_ios_unavailable",
                "ws_path": "/api/v1/devices/ws/stream",
            }

        adb = device_manager.resolve_adb_executable()
        server = runtime_paths.resolve_scrcpy_server_path()
        if adb and server:
            return {
                "serial": validated,
                "platform": "android",
                "supported": True,
                "backend": "scrcpy_h264",
                "codec": "h264",
                "reason": None,
                "ws_path": "/api/v1/devices/ws/stream",
            }
        reason = "adb_unavailable" if not adb else "scrcpy_server_unavailable"
        return {
            "serial": validated,
            "platform": "android",
            "supported": False,
            "backend": "snapshot_fallback",
            "codec": "jpeg",
            "reason": reason,
            "ws_path": "/api/v1/devices/ws/stream",
        }

    def _infer_platform(self, serial: str) -> str:
        try:
            provider, _ = device_manager._registry().resolve_for_serial(serial, None)
            return provider.platform
        except DomainError:
            return "android"

    def _build_source(
        self,
        serial: str,
        platform: str,
        profile: StreamProfile,
        on_frame: FrameCallback,
        on_close: CloseCallback,
    ) -> BaseStreamSource | None:
        if self._source_factory is not None:
            return self._source_factory(serial, platform, profile, on_frame, on_close)
        if platform == "ios":
            ios_provider = device_manager._ios_provider()
            if not ios_provider.is_available():
                return None
            return WdaMjpegStreamSource(
                serial,
                ensure_port=ios_provider.ensure_mjpeg_forward,
                stop_port=ios_provider.stop_mjpeg_forward,
                on_frame=on_frame,
                on_close=on_close,
            )
        adb = device_manager.resolve_adb_executable()
        server = runtime_paths.resolve_scrcpy_server_path()
        if not adb or not server:
            return None
        return ScrcpyStreamSource(
            serial,
            adb_path=adb,
            server_path=str(server),
            server_version=runtime_paths.resolve_scrcpy_server_version(),
            profile=profile,
            on_frame=on_frame,
            on_close=on_close,
        )

    def subscribe(
        self,
        *,
        consumer_id: str,
        mailbox: StreamConsumerMailbox,
        serial: str,
        platform: str | None = None,
        profile: StreamProfile = "wall",
    ) -> dict[str, Any]:
        """Attach a WS consumer to ``(serial, profile)``; resolves tooling outside the hub lock (M3)."""
        validated = device_manager.validate_serial(serial)
        validated_platform = device_manager.validate_platform(platform)
        prof = validate_stream_profile(profile)
        resolved_platform = validated_platform or self._infer_platform(validated)
        key = (validated, prof)
        consumer = _Consumer(consumer_id=consumer_id, mailbox=mailbox)

        # Pre-check availability outside self._lock so slow FS/registry probes never stall live frames.
        info = self.get_stream_info(validated, resolved_platform) if self._source_factory is None else {
            "supported": True,
            "codec": "jpeg" if resolved_platform == "ios" else "h264",
            "reason": None,
        }

        to_start: BaseStreamSource | None = None
        idle_siblings_to_stop: list[BaseStreamSource] = []
        with self._lock:
            # Immediately tear down any idle sibling profile for the same serial so wall<->focus
            # transitions never run dual hardware encoders on one device (Code-H2).
            for sibling_key, sibling_prod in list(self._producers.items()):
                if sibling_key[0] == validated and sibling_key[1] != prof and not sibling_prod.consumers:
                    if sibling_prod.idle_timer is not None:
                        sibling_prod.idle_timer.cancel()
                        sibling_prod.idle_timer = None
                    sibling_prod.closed = True
                    self._producers.pop(sibling_key, None)
                    if sibling_prod.source is not None:
                        idle_siblings_to_stop.append(sibling_prod.source)

            prod = self._producers.get(key)
            if prod is not None and not prod.closed:
                if prod.idle_timer is not None:
                    prod.idle_timer.cancel()
                    prod.idle_timer = None
                prod.consumers[consumer_id] = consumer
                codec = prod.codec
                ack = {
                    "type": "stream_subscribed",
                    "serial": validated,
                    "platform": prod.platform,
                    "profile": prof,
                    "codec": codec,
                }
                # Enqueue ack + replay while holding self._lock so live frames never overtake them (M2).
                mailbox.push_control(ack)
                if prod.ready_sent:
                    mailbox.push_control({
                        "type": "stream_ready",
                        "serial": validated,
                        "platform": prod.platform,
                        "profile": prof,
                        "codec": prod.codec,
                        "width": prod.last_width,
                        "height": prod.last_height,
                    })
                if prod.last_config is not None:
                    mailbox.push_control(prod.last_config)
                if prod.last_keyframe is not None:
                    replay_kind = FRAME_JPEG if prod.codec == "jpeg" else FRAME_H264_KEY
                    mailbox.push_frame(
                        validated,
                        replay_kind,
                        prod.last_keyframe,
                        gate_deltas_until_key=(prod.codec == "h264"),
                    )
            else:
                if not info["supported"]:
                    fallback = {
                        "type": "stream_fallback",
                        "serial": validated,
                        "platform": resolved_platform,
                        "profile": prof,
                        "reason": info["reason"] or "stream_unavailable",
                    }
                    mailbox.push_control(fallback)
                    ack = fallback
                else:
                    codec = str(info["codec"])
                    prod = _ActiveProducer(validated, resolved_platform, prof, codec)
                    prod.consumers[consumer_id] = consumer

                    def on_frame(kind: int, width: int, height: int, payload: bytes, _prod: _ActiveProducer = prod) -> None:
                        self._handle_frame(_prod, kind, width, height, payload)

                    def on_close(reason: str | None, _key: tuple[str, StreamProfile] = key, _prod: _ActiveProducer = prod) -> None:
                        self._handle_close(_key, _prod, reason)

                    source = self._build_source(validated, resolved_platform, prof, on_frame, on_close)
                    if source is None:
                        fallback = {
                            "type": "stream_fallback",
                            "serial": validated,
                            "platform": resolved_platform,
                            "profile": prof,
                            "reason": "stream_source_unavailable",
                        }
                        mailbox.push_control(fallback)
                        ack = fallback
                    else:
                        prod.codec = source.codec_name
                        prod.source = source
                        self._producers[key] = prod
                        to_start = source
                        codec = source.codec_name
                        ack = {
                            "type": "stream_subscribed",
                            "serial": validated,
                            "platform": resolved_platform,
                            "profile": prof,
                            "codec": codec,
                        }
                        mailbox.push_control(ack)

        for sibling_src in idle_siblings_to_stop:
            try:
                sibling_src.stop()
            except Exception:  # noqa: BLE001
                pass

        if to_start is not None:
            to_start.start()

        return ack

    def _handle_frame(self, prod: _ActiveProducer, kind: int, width: int, height: int, payload: bytes) -> None:
        encoded = encode_stream_frame(kind, prod.serial, width, height, payload)
        with self._lock:
            if prod.closed:
                return
            if width > 0 and height > 0:
                prod.last_width = width
                prod.last_height = height
            if kind == FRAME_H264_CONFIG:
                prod.last_config = encoded
            elif kind in (FRAME_H264_KEY, FRAME_JPEG):
                prod.last_keyframe = encoded
            ready_msg: dict[str, Any] | None = None
            if not prod.ready_sent:
                prod.ready_sent = True
                ready_msg = {
                    "type": "stream_ready",
                    "serial": prod.serial,
                    "platform": prod.platform,
                    "profile": prod.profile,
                    "codec": prod.codec,
                    "width": prod.last_width,
                    "height": prod.last_height,
                }
            # Non-blocking call_soon_threadsafe under self._lock preserves strict FIFO ordering vs late-join replay.
            for consumer in prod.consumers.values():
                if ready_msg is not None:
                    consumer.mailbox.push_control(ready_msg)
                if kind == FRAME_H264_CONFIG:
                    consumer.mailbox.push_control(encoded)
                else:
                    consumer.mailbox.push_frame(prod.serial, kind, encoded)

    def _handle_close(self, key: tuple[str, StreamProfile], prod: _ActiveProducer, reason: str | None) -> None:
        with self._lock:
            prod.closed = True
            if self._producers.get(key) is prod:
                self._producers.pop(key, None)
            if prod.idle_timer is not None:
                prod.idle_timer.cancel()
                prod.idle_timer = None
            targets = list(prod.consumers.values())
            prod.consumers.clear()
        if reason:
            msg = {
                "type": "stream_fallback",
                "serial": prod.serial,
                "platform": prod.platform,
                "profile": prod.profile,
                "reason": reason,
            }
            for consumer in targets:
                consumer.mailbox.push_control(msg)

    def unsubscribe(self, consumer_id: str, serial: str | None = None) -> None:
        """Detach ``consumer_id`` from one serial (or all serials if ``serial is None``)."""
        with self._lock:
            for key, prod in list(self._producers.items()):
                if serial is not None and key[0] != serial:
                    continue
                removed = prod.consumers.pop(consumer_id, None)
                if removed is not None:
                    removed.mailbox.clear_serial(key[0])
                    if not prod.consumers and not prod.closed:
                        self._schedule_idle_stop_locked(key, prod)

    def _schedule_idle_stop_locked(self, key: tuple[str, StreamProfile], prod: _ActiveProducer) -> None:
        if prod.idle_timer is not None:
            prod.idle_timer.cancel()
        if self._idle_grace_s <= 0:
            self._producers.pop(key, None)
            prod.closed = True
            src = prod.source
            if src is not None:
                threading.Thread(target=src.stop, daemon=True).start()
            return

        def _expire() -> None:
            src_to_stop: BaseStreamSource | None = None
            with self._lock:
                if prod.consumers or prod.closed:
                    return
                if self._producers.get(key) is prod:
                    self._producers.pop(key, None)
                prod.closed = True
                prod.idle_timer = None
                src_to_stop = prod.source
            if src_to_stop is not None:
                src_to_stop.stop()

        timer = threading.Timer(self._idle_grace_s, _expire)
        timer.daemon = True
        prod.idle_timer = timer
        timer.start()

    def active_streams(self) -> list[dict[str, Any]]:
        with self._lock:
            return [
                {
                    "serial": p.serial,
                    "platform": p.platform,
                    "profile": p.profile,
                    "codec": p.codec,
                    "subscribers": len(p.consumers),
                }
                for p in self._producers.values()
                if not p.closed
            ]

    def shutdown(self) -> None:
        with self._lock:
            producers = list(self._producers.values())
            self._producers.clear()
            for prod in producers:
                prod.closed = True
                if prod.idle_timer is not None:
                    prod.idle_timer.cancel()
                    prod.idle_timer = None
                prod.consumers.clear()
        for prod in producers:
            if prod.source is not None:
                try:
                    prod.source.stop()
                except Exception:  # noqa: BLE001
                    pass


_HUB = StreamHub()
atexit.register(_HUB.shutdown)


def get_hub() -> StreamHub:
    return _HUB


def get_stream_info(serial: str, platform: str | None = None) -> dict[str, Any]:
    return _HUB.get_stream_info(serial, platform=platform)
