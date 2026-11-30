"""Cross-component Phase 7 E2E integration suite (AC-P7-02, AC-P7-03, AC-P7-04).

Wires real Phase 4 (visual automation), Phase 2 (durable screenshot uploader),
Backend multipart/schema/LocalStorage validation, and Phase 3 (OCR decode/profile
error paths + verification matching) with zero mocks of the real modules.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import threading
import time
from typing import Any, Iterable
from uuid import uuid4

import httpx
from PIL import Image, ImageDraw
import pytest

from agent.screenshot_upload.client import UploadClient
from agent.screenshot_upload.config import RuntimeConfig
from agent.screenshot_upload.manifest import load_ready_item
from agent.screenshot_upload.origin import BindingGuard
from agent.screenshot_upload.recovery import validate_intent, validate_persisted_ack
from agent.screenshot_upload.requeue import requeue_failed
from agent.screenshot_upload.spool import Spool
from agent.screenshot_upload.state import QueueStatus
from agent.screenshot_upload.state_store import StateStore
from agent.screenshot_upload.worker import UploadWorker
from agent.visual_automation import (
    AdapterCapabilities,
    AnchorKind,
    AnchorRole,
    AnchorSpec,
    CheckpointPublishError,
    CheckpointSpec,
    DeviceInfo,
    Frame,
    InputAction,
    PollingPolicy,
    Region,
    ScenarioRunner,
    ScenarioSpec,
    ScenarioStep,
    StateDetector,
    StateSpec,
    StateStatus,
    UploadSpoolCheckpointSink,
    assert_debug_dir_outside_spool,
    create_default_matcher,
)
from backend.app.errors import DomainError
from backend.app.schemas.screenshots import AgentScreenshotUpload
from backend.app.storage.local import LocalStorage
from backend.app.validation.jcs import canonicalize_fingerprint
from backend.app.validation.multipart import parse_upload
from worker.ocr import AdapterError, SAFE_ADAPTER_ERROR_CODES, ocr_execute
from worker.ocr import paddle_engine
from worker.ocr.geometry import canonicalize_regions
from worker.ocr.profiles import load_profile_document
from worker.verification import verify_execute


REPO_ROOT = Path(__file__).resolve().parents[2]
WINDOWS_PROFILE = "paddleocr-unified-medium-windows-amd64-cpython312-v1"
IDENTITY_MATRIX = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _make_png(
    width: int,
    height: int,
    bg_rgb: tuple[int, int, int] = (18, 22, 30),
    rects: Iterable[tuple[int, int, int, int, tuple[int, int, int]]] = (),
) -> bytes:
    image = Image.new("RGB", (width, height), bg_rgb)
    draw = ImageDraw.Draw(image)
    for x, y, w, h, color in rects:
        draw.rectangle([x, y, x + w - 1, y + h - 1], fill=color)
    buf = BytesIO()
    image.save(buf, format="PNG")
    return buf.getvalue()


def _crop_png(png_bytes: bytes, x: int, y: int, width: int, height: int) -> bytes:
    with Image.open(BytesIO(png_bytes)) as image:
        cropped = image.crop((x, y, x + width, y + height))
        buf = BytesIO()
        cropped.save(buf, format="PNG")
        return buf.getvalue()

VERIFICATION_CONFIG = {
    "configuration_sha256": "b" * 64,
    "pass_threshold": 95,
    "review_threshold": 85,
    "normalization_version": "norm-v1",
    "matching_version": "one-to-one-levenshtein-v1",
}


class _DeterministicClock:
    """Instant virtual clock so UploadWorker retry backoffs finish in milliseconds."""

    def __init__(self) -> None:
        self.wall_now = datetime(2026, 11, 29, 12, 0, 0, tzinfo=timezone.utc)
        self.mono_now = 0.0
        self.sleeps: list[float] = []

    def wall(self) -> datetime:
        return self.wall_now

    def monotonic(self) -> float:
        return self.mono_now

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.wall_now += timedelta(seconds=seconds)
        self.mono_now += seconds


class _BlackBoxScreenAdapter:
    """In-memory black-box device adapter implementing the Phase 4 DeviceAdapter protocol."""

    def __init__(
        self,
        frames: list[bytes],
        *,
        width: int = 160,
        height: int = 120,
        serial: str = "emulator-5554",
    ) -> None:
        self._frames = list(frames)
        self._index = 0
        self._width = width
        self._height = height
        self._serial = serial
        self._caps = AdapterCapabilities(adapter_kind="adb_blackbox_e2e", black_box_only=True)
        self.actions: list[InputAction] = []

    @property
    def adapter_id(self) -> str:
        return self._serial

    @property
    def capabilities(self) -> AdapterCapabilities:
        return self._caps

    def list_devices(self) -> list[DeviceInfo]:
        return [DeviceInfo(serial=self._serial, state="device", transport="e2e")]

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


class _LoopbackIngestServer:
    """Real loopback HTTP server backed by backend multipart/schema/LocalStorage modules."""

    _POST_RE = re.compile(r"^/api/v1/projects/([0-9a-f-]{36})/screenshots$")
    _DETAIL_RE = re.compile(r"^/api/v1/projects/([0-9a-f-]{36})/screenshots/([0-9a-f-]{36})$")
    _CONTENT_RE = re.compile(
        r"^/api/v1/projects/([0-9a-f-]{36})/screenshots/([0-9a-f-]{36})/content$"
    )

    def __init__(self, storage_root: Path) -> None:
        self.storage = LocalStorage(storage_root)
        self._lock = threading.Lock()
        self.receipts: dict[tuple[str, str], tuple[str, dict[str, Any], str]] = {}
        self.screenshots: dict[tuple[str, str], tuple[dict[str, Any], str]] = {}
        self.fault_actions: list[str] = []
        self.request_log: list[dict[str, Any]] = []
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), self._make_handler())
        self._thread = threading.Thread(
            target=self._server.serve_forever,
            name="e2e-loopback-ingest",
            daemon=True,
        )

    @property
    def origin(self) -> str:
        host, port = self._server.server_address[:2]
        return f"http://{host}:{port}"

    def start(self) -> _LoopbackIngestServer:
        self._thread.start()
        return self

    def close(self) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=5)

    def __enter__(self) -> _LoopbackIngestServer:
        return self.start()

    def __exit__(self, *_args: object) -> None:
        self.close()

    def _next_fault(self) -> str | None:
        with self._lock:
            if self.fault_actions:
                return self.fault_actions.pop(0)
            return None

    def _handle_upload(
        self,
        project_id: str,
        content_type: str,
        raw_body: bytes,
    ) -> tuple[int, dict[str, str], bytes, bool]:
        """Process upload using real backend multipart, schema, JCS, and LocalStorage."""
        fault = self._next_fault()
        request_id = str(uuid4())
        self.request_log.append(
            {"method": "POST", "project_id": project_id, "fault": fault, "request_id": request_id}
        )

        if fault == "drop_before_commit":
            return 0, {}, b"", True
        if fault == "503":
            body = json.dumps({"error": {"code": "DATABASE_UNAVAILABLE"}}).encode("utf-8")
            return 503, {"Content-Type": "application/json", "X-Request-ID": request_id}, body, False
        if fault == "429":
            body = json.dumps({"error": {"code": "RATE_LIMITED"}}).encode("utf-8")
            return (
                429,
                {
                    "Content-Type": "application/json",
                    "Retry-After": "5",
                    "X-Request-ID": request_id,
                },
                body,
                False,
            )
        if fault == "409":
            body = json.dumps({"error": {"code": "IDEMPOTENCY_CONFLICT"}}).encode("utf-8")
            return 409, {"Content-Type": "application/json", "X-Request-ID": request_id}, body, False

        try:
            values, stream, filename, media_type = parse_upload(content_type, raw_body)
            validated = AgentScreenshotUpload.model_validate(values)
        except DomainError as exc:
            body = json.dumps({"error": {"code": exc.code}}).encode("utf-8")
            return (
                exc.status_code,
                {"Content-Type": "application/json", "X-Request-ID": request_id},
                body,
                False,
            )

        staged = None
        try:
            staged = self.storage.stage(stream, 20_971_520)
            facts = self.storage.inspect(staged, media_type)
            if validated.expected_file_hash and validated.expected_file_hash != staged.sha256:
                body = json.dumps({"error": {"code": "FILE_HASH_MISMATCH"}}).encode("utf-8")
                return 422, {"Content-Type": "application/json", "X-Request-ID": request_id}, body, False

            fingerprint_payload = {
                "project_id": project_id,
                "client_upload_id": str(validated.client_upload_id),
                "build_id": str(validated.build_id),
                "locale_id": str(validated.locale_id),
                "category_id": str(validated.category_id),
                "situation_id": str(validated.situation_id),
                "source": validated.source,
                "original_filename": filename,
                "file_hash": staged.sha256,
                "metadata_version": validated.metadata_version,
                "metadata": validated.metadata,
            }
            _, fingerprint = canonicalize_fingerprint(fingerprint_payload)
            receipt_key = (project_id, str(validated.client_upload_id))

            with self._lock:
                existing = self.receipts.get(receipt_key)
                if existing is not None:
                    existing_fp, existing_payload, _ = existing
                    if existing_fp != fingerprint:
                        body = json.dumps({"error": {"code": "IDEMPOTENCY_CONFLICT"}}).encode("utf-8")
                        return (
                            409,
                            {"Content-Type": "application/json", "X-Request-ID": request_id},
                            body,
                            False,
                        )
                    location = f"/api/v1/projects/{project_id}/screenshots/{existing_payload['id']}"
                    headers = {
                        "Content-Type": "application/json",
                        "Location": location,
                        "Idempotency-Replayed": "true",
                        "X-Request-ID": request_id,
                    }
                    return 200, headers, json.dumps(existing_payload).encode("utf-8"), False

                screenshot_id = str(uuid4())
                storage_key = f"objects/{project_id}/{screenshot_id}.{facts.extension}"
                staged_sha256 = staged.sha256
                staged_size = staged.byte_count
                self.storage.publish(staged, storage_key)
                staged = None  # published; staging file already unlinked by LocalStorage.publish

                location = f"/api/v1/projects/{project_id}/screenshots/{screenshot_id}"
                payload = {
                    "id": screenshot_id,
                    "project_id": project_id,
                    "client_upload_id": str(validated.client_upload_id),
                    "build_id": str(validated.build_id),
                    "locale_id": str(validated.locale_id),
                    "category_id": str(validated.category_id),
                    "situation_id": str(validated.situation_id),
                    "source": validated.source,
                    "original_filename": filename,
                    "uploaded_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                    "file_hash": staged_sha256,
                    "media_type": facts.media_type,
                    "size_bytes": staged_size,
                    "width": facts.width,
                    "height": facts.height,
                    "metadata_version": validated.metadata_version,
                    "metadata": validated.metadata,
                    "content_url": f"{location}/content",
                }

                self.receipts[receipt_key] = (fingerprint, payload, storage_key)
                self.screenshots[(project_id, screenshot_id)] = (payload, storage_key)

            if fault == "drop_after_commit":
                return 0, {}, b"", True

            headers = {
                "Content-Type": "application/json",
                "Location": location,
                "Idempotency-Replayed": "false",
                "X-Request-ID": request_id,
            }
            return 201, headers, json.dumps(payload).encode("utf-8"), False
        finally:
            if staged is not None:
                self.storage.discard_stage(staged.token)

    def _make_handler(self) -> type[BaseHTTPRequestHandler]:
        outer = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, format: str, *args: object) -> None:  # noqa: A002
                return

            def _send(self, status: int, headers: dict[str, str], body: bytes) -> None:
                self.send_response(status)
                for key, value in headers.items():
                    self.send_header(key, value)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Connection", "close")
                self.end_headers()
                self.wfile.write(body)

            def do_POST(self) -> None:  # noqa: N802
                match = outer._POST_RE.match(self.path)
                if match is None:
                    self._send(404, {"Content-Type": "application/json"}, b'{"error":{"code":"NOT_FOUND"}}')
                    return
                content_length = int(self.headers.get("Content-Length", "0"))
                raw_body = self.rfile.read(content_length)
                status, headers, body, drop_socket = outer._handle_upload(
                    match.group(1),
                    self.headers.get("Content-Type", ""),
                    raw_body,
                )
                if drop_socket:
                    self.close_connection = True
                    try:
                        self.connection.shutdown(socket.SHUT_RDWR)
                    except OSError:
                        pass
                    self.connection.close()
                    return
                self._send(status, headers, body)

            def do_GET(self) -> None:  # noqa: N802
                detail = outer._DETAIL_RE.match(self.path)
                if detail is not None:
                    entry = outer.screenshots.get((detail.group(1), detail.group(2)))
                    if entry is None:
                        self._send(404, {"Content-Type": "application/json"}, b'{"error":{"code":"NOT_FOUND"}}')
                        return
                    payload, _ = entry
                    self._send(200, {"Content-Type": "application/json"}, json.dumps(payload).encode("utf-8"))
                    return

                content = outer._CONTENT_RE.match(self.path)
                if content is not None:
                    entry = outer.screenshots.get((content.group(1), content.group(2)))
                    if entry is None:
                        self._send(404, {"Content-Type": "application/json"}, b'{"error":{"code":"NOT_FOUND"}}')
                        return
                    payload, storage_key = entry
                    stream, _ = outer.storage.open_read(storage_key)
                    with stream:
                        data = stream.read()
                    self._send(200, {"Content-Type": payload["media_type"]}, data)
                    return

                self._send(404, {"Content-Type": "application/json"}, b'{"error":{"code":"NOT_FOUND"}}')

        return Handler


def _build_screens():
    """Build deterministic multi-screen PNGs and template-anchored StateSpecs."""
    lobby_png = _make_png(160, 120, bg_rgb=(16, 22, 34), rects=[(12, 12, 28, 20, (46, 204, 113))])
    loading_png = _make_png(160, 120, bg_rgb=(16, 22, 34))
    shop_png = _make_png(160, 120, bg_rgb=(16, 22, 34), rects=[(96, 56, 32, 24, (241, 196, 15))])
    settings_png = _make_png(160, 120, bg_rgb=(16, 22, 34), rects=[(44, 72, 30, 22, (52, 152, 219))])
    # Ambiguous/uncertain frame: has BOTH lobby and shop marks simultaneously
    uncertain_png = _make_png(
        160,
        120,
        bg_rgb=(16, 22, 34),
        rects=[
            (12, 12, 28, 20, (46, 204, 113)),
            (96, 56, 32, 24, (241, 196, 15)),
        ],
    )

    lobby_state = StateSpec(
        name="lobby",
        anchors=(
            AnchorSpec(
                name="lobby_badge",
                role=AnchorRole.REQUIRED,
                kind=AnchorKind.TEMPLATE,
                template_bytes=_crop_png(lobby_png, 12, 12, 28, 20),
                region=Region(8, 8, 36, 28),
                threshold=0.95,
            ),
        ),
    )
    shop_state = StateSpec(
        name="shop",
        anchors=(
            AnchorSpec(
                name="shop_badge",
                role=AnchorRole.REQUIRED,
                kind=AnchorKind.TEMPLATE,
                template_bytes=_crop_png(shop_png, 96, 56, 32, 24),
                region=Region(92, 52, 40, 32),
                threshold=0.95,
            ),
        ),
    )
    settings_state = StateSpec(
        name="settings",
        anchors=(
            AnchorSpec(
                name="settings_badge",
                role=AnchorRole.REQUIRED,
                kind=AnchorKind.TEMPLATE,
                template_bytes=_crop_png(settings_png, 44, 72, 30, 22),
                region=Region(40, 68, 38, 30),
                threshold=0.95,
            ),
        ),
    )
    return {
        "lobby": lobby_png,
        "loading": loading_png,
        "shop": shop_png,
        "settings": settings_png,
        "uncertain": uncertain_png,
        "states": (lobby_state, shop_state, settings_state),
    }


def _expected_snapshot(items: list[tuple[str | None, str]]) -> dict[str, Any]:
    return {
        "snapshot_version": 1,
        "sha256": "a" * 64,
        "items": [
            {
                "position": idx,
                "string_key_id": f"key-{idx}",
                "string_id": f"str.ui.{idx}",
                "entry_id": None if status == "missing" else f"entry-{idx}",
                "expected_text": text,
                "translation_status": status,
            }
            for idx, (text, status) in enumerate(items)
        ],
    }


def _drain_spool(
    spool_root: Path,
    origin: str,
    clock: _DeterministicClock,
) -> list[Any]:
    config = RuntimeConfig(spool_root=spool_root, backend_origin=origin)
    guard = BindingGuard(spool_root, origin)
    guard.check()
    spool = Spool(spool_root, guard)
    store = StateStore(guard.check)
    discovered = spool.discover()
    with UploadClient(config, guard, monotonic=clock.monotonic, wall_clock=clock.wall) as client:
        worker = UploadWorker(
            guard=guard,
            state_store=store,
            spool=spool,
            client=client,
            validate_intent=validate_intent,
            validate_persisted_ack=validate_persisted_ack,
            wall_clock=clock.wall,
            monotonic=clock.monotonic,
            sleep=clock.sleep,
            uniform=lambda low, high: low,
        )
        return worker.run(discovered)


def test_device_to_verification_happy_path_multilingual(tmp_path: Path) -> None:
    """AC-P7-03: Device capture -> spool -> loopback HTTP upload -> LocalStorage -> verification."""
    screens = _build_screens()
    spool_root = tmp_path / "captures"
    debug_dir = tmp_path / "debug_out"
    storage_root = tmp_path / "backend_storage"

    project_id = str(uuid4())
    build_id = str(uuid4())
    locale_id = str(uuid4())
    category_id = str(uuid4())
    situation_shop_id = str(uuid4())
    situation_settings_id = str(uuid4())
    run_id = str(uuid4())

    with _LoopbackIngestServer(storage_root) as server:
        # 1) Phase 4 ScenarioRunner -> Phase 2 UploadSpoolCheckpointSink
        sink = UploadSpoolCheckpointSink.for_spool(spool_root, server.origin, initialize=True)
        adapter = _BlackBoxScreenAdapter(
            [
                screens["lobby"],      # step 1 precondition
                screens["loading"],    # step 1 poll 1
                screens["shop"],       # step 1 poll 2 -> checkpoint #1
                screens["shop"],       # step 2 precondition
                screens["settings"],   # step 2 poll 1 -> checkpoint #2
            ]
        )
        detector = StateDetector(screens["states"], template_matcher=create_default_matcher())
        clock = _DeterministicClock()

        scenario = ScenarioSpec(
            name="multilingual_qa_walkthrough",
            states=screens["states"],
            steps=(
                ScenarioStep(
                    name="open_shop",
                    expected_before_states=("lobby",),
                    action=InputAction.tap(100, 65),
                    expected_after_states=("shop",),
                    polling=PollingPolicy(timeout_s=5.0, interval_s=0.25, max_attempts=5),
                    checkpoint=CheckpointSpec(
                        name="shop_main",
                        project_id=project_id,
                        build_id=build_id,
                        locale_id=locale_id,
                        category_id=category_id,
                        situation_id=situation_shop_id,
                        extra_metadata={"locale_code": "ko-KR"},
                    ),
                ),
                ScenarioStep(
                    name="open_settings",
                    expected_before_states=("shop",),
                    action=InputAction.tap(55, 80),
                    expected_after_states=("settings",),
                    polling=PollingPolicy(timeout_s=5.0, interval_s=0.25, max_attempts=5),
                    checkpoint=CheckpointSpec(
                        name="settings_main",
                        project_id=project_id,
                        build_id=build_id,
                        locale_id=locale_id,
                        category_id=category_id,
                        situation_id=situation_settings_id,
                        extra_metadata={"locale_code": "ja-JP"},
                    ),
                ),
            ),
        )

        runner = ScenarioRunner(
            adapter,
            detector,
            checkpoint_sink=sink,
            debug_dir=debug_dir,
            clock=clock.monotonic,
            waiter=clock.sleep,
        )
        run_result = runner.run(scenario, run_id=run_id)

        assert run_result.success is True
        assert len(run_result.checkpoints) == 2
        assert run_result.checkpoints[0].file_hash == sha256(screens["shop"]).hexdigest()
        assert run_result.checkpoints[1].file_hash == sha256(screens["settings"]).hexdigest()

        # 2) Phase 2 UploadWorker -> real loopback HTTP ingest -> LocalStorage
        upload_states = _drain_spool(spool_root, server.origin, clock)
        assert len(upload_states) == 2
        assert all(state.state is QueueStatus.UPLOADED for state in upload_states)
        assert all(state.attempt_count == 1 for state in upload_states)
        assert list((spool_root / "pending").iterdir()) == []
        assert len(list((spool_root / "uploaded").iterdir())) == 2

        # 3) Verify HTTP retrieval & unmodified original PNG byte identity
        uploaded_by_checkpoint: dict[str, tuple[dict[str, Any], bytes]] = {}
        with httpx.Client(base_url=server.origin, timeout=5.0, trust_env=False) as http_client:
            for state in upload_states:
                ack = state.ack
                assert ack.status == 201
                assert ack.idempotency_replayed is False
                detail_resp = http_client.get(ack.location)
                assert detail_resp.status_code == 200
                detail = detail_resp.json()
                content_resp = http_client.get(detail["content_url"])
                assert content_resp.status_code == 200
                assert content_resp.headers["content-type"] == "image/png"
                assert sha256(content_resp.content).hexdigest() == detail["file_hash"]
                uploaded_by_checkpoint[detail["metadata"]["checkpoint"]] = (detail, content_resp.content)

        assert uploaded_by_checkpoint["shop_main"][1] == screens["shop"]
        assert uploaded_by_checkpoint["settings_main"][1] == screens["settings"]

        # 4) Phase 3 geometry canonicalization + verification across PASS / REVIEW / FAIL / UNVERIFIED
        shop_detail, _ = uploaded_by_checkpoint["shop_main"]
        raw_regions_pass, _ = canonicalize_regions(
            [
                {
                    "engine_region_index": 0,
                    "text": "상점 열기",
                    "confidence": 0.98,
                    "detection_confidence": None,
                    "polygon": [[10, 10], [80, 10], [80, 30], [10, 30]],
                },
                {
                    "engine_region_index": 1,
                    "text": "Café",
                    "confidence": 0.96,
                    "detection_confidence": None,
                    "polygon": [[10, 40], [80, 40], [80, 60], [10, 60]],
                },
            ],
            width=shop_detail["width"],
            height=shop_detail["height"],
            original_to_inference_matrix3x3=IDENTITY_MATRIX,
        )
        # Expected uses NFD decomposed 'e\u0301' -> NORMALIZED PASS alongside Korean EXACT PASS
        pass_result = verify_execute(
            _expected_snapshot([("상점 열기", "present"), ("Cafe\u0301", "present")]),
            raw_regions_pass,
            VERIFICATION_CONFIG,
        )
        assert pass_result["summary"]["verification_status"] == "PASS"
        assert [item["match_method"] for item in pass_result["items"]] == ["EXACT", "NORMALIZED"]

        # Mixed multilingual verification: EXACT PASS, FUZZY REVIEW, NO_MATCH FAIL, MISSING UNVERIFIED
        settings_detail, _ = uploaded_by_checkpoint["settings_main"]
        mixed_regions, _ = canonicalize_regions(
            [
                {
                    "engine_region_index": 0,
                    "text": "設定メニュー",
                    "confidence": 0.97,
                    "detection_confidence": None,
                    "polygon": [[10, 10], [90, 10], [90, 30], [10, 30]],
                },
                {
                    "engine_region_index": 1,
                    "text": "Notification SettinX",  # 19/20 = 95%? No: 18/20 or 17/20 for REVIEW
                    "confidence": 0.91,
                    "detection_confidence": None,
                    "polygon": [[10, 40], [130, 40], [130, 60], [10, 60]],
                },
            ],
            width=settings_detail["width"],
            height=settings_detail["height"],
            original_to_inference_matrix3x3=IDENTITY_MATRIX,
        )
        # "Notification Settings" (21 chars) vs "Notification SettinX" (20 chars, dist=2 -> 19/21 = 90.476% -> REVIEW)
        mixed_result = verify_execute(
            _expected_snapshot(
                [
                    ("設定メニュー", "present"),
                    ("Notification Settings", "present"),
                    ("Audio Volume", "present"),
                    (None, "missing"),
                ]
            ),
            mixed_regions,
            VERIFICATION_CONFIG,
        )
        statuses = [item["verification_status"] for item in mixed_result["items"]]
        assert statuses == ["PASS", "REVIEW", "FAIL", "UNVERIFIED"]
        assert mixed_result["summary"]["verification_status"] == "FAIL"
        assert mixed_result["summary"]["incomplete"] is True
        assert mixed_result["summary"]["pass_count"] == 1
        assert mixed_result["summary"]["review_count"] == 1
        assert mixed_result["summary"]["fail_count"] == 1
        assert mixed_result["summary"]["unverified_count"] == 1

        # Pure UNVERIFIED summary when all expected items lack translations
        unverified_only = verify_execute(
            _expected_snapshot([(None, "missing")]),
            [],
            VERIFICATION_CONFIG,
        )
        assert unverified_only["summary"]["verification_status"] == "UNVERIFIED"
        assert unverified_only["summary"]["evaluation_reason"] == "NO_EVALUABLE_EXPECTATIONS"


def test_network_outage_retry_response_loss_and_duplicate_idempotency(tmp_path: Path) -> None:
    """AC-P7-04: Outage retry, response-loss replay idempotency, conflict & explicit requeue."""
    screens = _build_screens()
    spool_root = tmp_path / "captures"
    storage_root = tmp_path / "backend_storage"

    project_id = str(uuid4())
    build_id = str(uuid4())
    locale_id = str(uuid4())
    category_id = str(uuid4())
    situation_id = str(uuid4())

    with _LoopbackIngestServer(storage_root) as server:
        sink = UploadSpoolCheckpointSink.for_spool(spool_root, server.origin, initialize=True)
        detector = StateDetector(screens["states"], template_matcher=create_default_matcher())
        clock = _DeterministicClock()

        def _capture_checkpoint(name: str, frame_bytes: bytes, state_name: str) -> str:
            scenario = ScenarioSpec(
                name=f"scenario_{name}",
                states=screens["states"],
                steps=(
                    ScenarioStep(
                        name=f"capture_{name}",
                        action=InputAction.noop(),
                        expected_after_states=(state_name,),
                        polling=PollingPolicy(timeout_s=2.0, interval_s=0.1, max_attempts=2),
                        checkpoint=CheckpointSpec(
                            name=name,
                            project_id=project_id,
                            build_id=build_id,
                            locale_id=locale_id,
                            category_id=category_id,
                            situation_id=situation_id,
                        ),
                    ),
                ),
            )
            res = ScenarioRunner(
                _BlackBoxScreenAdapter([frame_bytes]),
                detector,
                checkpoint_sink=sink,
                clock=clock.monotonic,
                waiter=clock.sleep,
            ).run(scenario)
            assert res.success is True
            return res.checkpoints[0].client_upload_id

        # Case A: Transient outage (TCP drop before commit -> 503 -> 429 Retry-After -> 201 Created)
        upload_id_outage = _capture_checkpoint("outage_recovery", screens["shop"], "shop")
        server.fault_actions.extend(["drop_before_commit", "503", "429"])

        states_a = _drain_spool(spool_root, server.origin, clock)
        assert len(states_a) == 1
        assert states_a[0].state is QueueStatus.UPLOADED
        assert states_a[0].attempt_count == 4
        assert states_a[0].ack.status == 201
        assert states_a[0].ack.idempotency_replayed is False
        assert sum(clock.sleeps) >= 5.0  # Retry-After: 5 respected during retry backoff
        # Original PNG preserved untouched in uploaded spool directory
        uploaded_dir_a = spool_root / "uploaded" / upload_id_outage
        assert (uploaded_dir_a / "original.png").read_bytes() == screens["shop"]

        # Case B: Response loss AFTER server commit -> worker retries same client_upload_id
        # and receives 200 OK + Idempotency-Replayed: true with zero duplicate storage objects.
        upload_id_replay = _capture_checkpoint("response_loss_replay", screens["settings"], "settings")
        server.fault_actions.append("drop_after_commit")

        states_b = _drain_spool(spool_root, server.origin, clock)
        # discover() returns uploaded items too; find the newly uploaded replay item
        replay_item = Spool(spool_root, BindingGuard(spool_root, server.origin)).find(
            upload_id_replay, "uploaded"
        )
        replay_state = StateStore(BindingGuard(spool_root, server.origin).check).load(replay_item)
        assert replay_state is not None
        assert replay_state.state is QueueStatus.UPLOADED
        assert replay_state.attempt_count == 2
        assert replay_state.ack.status == 200
        assert replay_state.ack.idempotency_replayed is True
        assert (replay_item.item_dir / "original.png").read_bytes() == screens["settings"]
        # Exactly 2 distinct screenshot objects committed (zero duplicate from replay)
        assert len(server.screenshots) == 2

        # Case C: Terminal 409 moves item to captures/failed/ preserving original PNG,
        # and explicit requeue_failed() recovers it on next upload cycle.
        upload_id_failed = _capture_checkpoint("conflict_then_requeue", screens["lobby"], "lobby")
        server.fault_actions.append("409")

        _drain_spool(spool_root, server.origin, clock)
        guard = BindingGuard(spool_root, server.origin)
        spool = Spool(spool_root, guard)
        store = StateStore(guard.check)
        failed_item = spool.find(upload_id_failed, "failed")
        failed_state = store.load(failed_item)
        assert failed_state is not None
        assert failed_state.state is QueueStatus.FAILED
        assert failed_state.last_error.code == "IDEMPOTENCY_CONFLICT"
        assert (failed_item.item_dir / "original.png").read_bytes() == screens["lobby"]

        requeued_item = requeue_failed(
            failed_item,
            guard=guard,
            state_store=store,
            spool=spool,
            validate_intent=validate_intent,
        )
        assert requeued_item.item_dir.parent.name == "pending"
        requeued_state = store.load(requeued_item)
        assert requeued_state is not None
        assert requeued_state.state is QueueStatus.PENDING
        assert requeued_state.retry_epoch == 1

        _drain_spool(spool_root, server.origin, clock)
        recovered_item = spool.find(upload_id_failed, "uploaded")
        recovered_state = store.load(recovered_item)
        assert recovered_state is not None
        assert recovered_state.state is QueueStatus.UPLOADED
        assert recovered_state.ack.status == 201
        assert len(server.screenshots) == 3


def test_uncertain_screen_stops_safely_preserves_spool_and_recovers(tmp_path: Path) -> None:
    """AC-P7-04: Uncertain/ambiguous screen isolation, debug artifacts, and recovery."""
    screens = _build_screens()
    spool_root = tmp_path / "captures"
    debug_dir = tmp_path / "debug_artifacts"
    storage_root = tmp_path / "backend_storage"

    # Guard: placing debug_dir inside spool_root must be rejected before writing anything
    with pytest.raises(CheckpointPublishError):
        assert_debug_dir_outside_spool(spool_root / "debug", spool_root)

    with _LoopbackIngestServer(storage_root) as server:
        sink = UploadSpoolCheckpointSink.for_spool(spool_root, server.origin, initialize=True)
        detector = StateDetector(screens["states"], template_matcher=create_default_matcher())
        clock = _DeterministicClock()

        project_id = str(uuid4())
        build_id = str(uuid4())
        locale_id = str(uuid4())
        category_id = str(uuid4())
        situation_id = str(uuid4())

        scenario = ScenarioSpec(
            name="uncertain_screen_recovery",
            states=screens["states"],
            steps=(
                ScenarioStep(
                    name="reach_shop",
                    action=InputAction.tap(100, 65),
                    expected_after_states=("shop",),
                    polling=PollingPolicy(timeout_s=1.0, interval_s=0.3, max_attempts=3),
                    checkpoint=CheckpointSpec(
                        name="shop_after_recovery",
                        project_id=project_id,
                        build_id=build_id,
                        locale_id=locale_id,
                        category_id=category_id,
                        situation_id=situation_id,
                    ),
                ),
            ),
        )

        # First attempt sees ambiguous frame (both lobby and shop anchors match -> UNCERTAIN)
        failed_run = ScenarioRunner(
            _BlackBoxScreenAdapter([screens["uncertain"]]),
            detector,
            checkpoint_sink=sink,
            debug_dir=debug_dir,
            clock=clock.monotonic,
            waiter=clock.sleep,
        ).run(scenario)

        assert failed_run.success is False
        assert failed_run.failed_step == "reach_shop"
        assert failed_run.checkpoints == ()
        assert failed_run.steps[0].last_detection is not None
        assert failed_run.steps[0].last_detection.status is StateStatus.UNCERTAIN

        # Debug PNG + JSON written outside spool; spool binding remains intact and empty
        assert len(failed_run.steps[0].debug_artifacts) == 2
        json_artifacts = [p for p in failed_run.steps[0].debug_artifacts if p.suffix == ".json"]
        assert len(json_artifacts) == 1
        diag = json.loads(json_artifacts[0].read_text(encoding="utf-8"))
        assert diag["detection"]["status"] == "uncertain"
        assert list((spool_root / "pending").iterdir()) == []
        BindingGuard(spool_root, server.origin).check()

        # Recovery attempt: screen stabilizes to shop -> checkpoint -> upload -> verify PASS
        recovered_run = ScenarioRunner(
            _BlackBoxScreenAdapter([screens["uncertain"], screens["shop"]]),
            detector,
            checkpoint_sink=sink,
            debug_dir=debug_dir,
            clock=clock.monotonic,
            waiter=clock.sleep,
        ).run(scenario)

        assert recovered_run.success is True
        assert len(recovered_run.checkpoints) == 1
        ready = load_ready_item(recovered_run.checkpoints[0].item_dir)
        assert ready.file_hash == sha256(screens["shop"]).hexdigest()

        upload_states = _drain_spool(spool_root, server.origin, clock)
        assert len(upload_states) == 1
        assert upload_states[0].state is QueueStatus.UPLOADED

        regions, _ = canonicalize_regions(
            [
                {
                    "engine_region_index": 0,
                    "text": "Shop Ready",
                    "confidence": 0.99,
                    "detection_confidence": None,
                    "polygon": [[4, 4], [84, 4], [84, 24], [4, 24]],
                }
            ],
            width=160,
            height=120,
            original_to_inference_matrix3x3=IDENTITY_MATRIX,
        )
        verdict = verify_execute(
            _expected_snapshot([("Shop Ready", "present")]),
            regions,
            VERIFICATION_CONFIG,
        )
        assert verdict["summary"]["verification_status"] == "PASS"


def test_worker_failure_recovery_source_decode_and_model_unavailable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """AC-P7-04: Worker SOURCE_DECODE_ERROR & MODEL_UNAVAILABLE fail safely and recover."""
    import importlib.util
    from types import ModuleType

    screens = _build_screens()
    valid_png = screens["shop"]
    corrupt_bytes = b"\x89PNG\r\n\x1a\ncorrupted-truncated-payload"

    # 1) Real PIL decode failure on corrupt bytes -> safe SOURCE_DECODE_ERROR
    if importlib.util.find_spec("numpy") is None:
        # In lightweight venvs without numpy, _decode fails closed with ENGINE_UNAVAILABLE first.
        with pytest.raises(AdapterError) as no_numpy_exc:
            paddle_engine._decode(corrupt_bytes, 160, 120)
        assert no_numpy_exc.value.code == "ENGINE_UNAVAILABLE"
        assert no_numpy_exc.value.stage == "OCR"

        # Provide minimal pure-Python numpy buffer wrapper so real PIL.Image.open executes end-to-end.
        class _RgbBuffer:
            def __init__(self, image: Any) -> None:
                self._raw = image.tobytes()
                self.shape = (image.height, image.width, 3)

            def copy(self) -> _RgbBuffer:
                return self

            def tobytes(self, order: str = "C") -> bytes:
                assert order == "C"
                return self._raw

        numpy_compat = ModuleType("numpy")
        numpy_compat.uint8 = "uint8"  # type: ignore[attr-defined]
        numpy_compat.asarray = lambda img, dtype=None: _RgbBuffer(img)  # type: ignore[attr-defined]
        monkeypatch.setitem(sys.modules, "numpy", numpy_compat)

    with pytest.raises(AdapterError) as decode_exc:
        paddle_engine._decode(corrupt_bytes, 160, 120)
    assert decode_exc.value.code == "SOURCE_DECODE_ERROR"
    assert decode_exc.value.stage == "OCR"
    assert decode_exc.value.code in SAFE_ADAPTER_ERROR_CODES

    # Valid original PNG decodes cleanly immediately after the corrupt failure
    rgb, exif_orientation, pixel_sha256 = paddle_engine._decode(valid_png, 160, 120)
    assert rgb.shape == (120, 160, 3)
    assert exif_orientation is None
    assert len(pixel_sha256) == 64

    # 2) Unqualified profile manifest -> safe MODEL_UNAVAILABLE before inference
    profile = deepcopy(dict(load_profile_document(WINDOWS_PROFILE).manifest))
    profile["qualification"]["status"] = "UNQUALIFIED"
    source_facts = {
        "source_sha256": sha256(valid_png).hexdigest(),
        "size": len(valid_png),
        "width": 160,
        "height": 120,
        "mime_type": "image/png",
        "locale_code": "en-US",
        "ocr_language": "en",
    }
    with pytest.raises(AdapterError) as unqualified_exc:
        ocr_execute(valid_png, source_facts, profile)
    assert unqualified_exc.value.code == "MODEL_UNAVAILABLE"
    assert unqualified_exc.value.stage == "OCR"

    # 3) Qualified profile with missing model artifacts -> safe MODEL_UNAVAILABLE
    qualified_profile = deepcopy(dict(load_profile_document(WINDOWS_PROFILE).manifest))
    empty_model_root = tmp_path / "empty_models"
    empty_model_root.mkdir()
    with pytest.raises(AdapterError) as missing_artifacts_exc:
        paddle_engine._verify_models(qualified_profile, empty_model_root)
    assert missing_artifacts_exc.value.code == "MODEL_UNAVAILABLE"
    assert missing_artifacts_exc.value.stage == "OCR"

    # Full ocr_execute without QA_OCR_MODEL_ROOT fails safely (MODEL_UNAVAILABLE or ENGINE_UNAVAILABLE)
    monkeypatch.delenv("QA_OCR_MODEL_ROOT", raising=False)
    with pytest.raises(AdapterError) as missing_env_exc:
        ocr_execute(valid_png, source_facts, qualified_profile)
    assert missing_env_exc.value.code in {"MODEL_UNAVAILABLE", "ENGINE_UNAVAILABLE"}
    assert missing_env_exc.value.stage == "OCR"

    # 4) Downstream verification remains healthy and deterministic after worker failures
    regions, _ = canonicalize_regions(
        [
            {
                "engine_region_index": 0,
                "text": "Recovered Screen",
                "confidence": 0.95,
                "detection_confidence": None,
                "polygon": [[5, 5], [105, 5], [105, 25], [5, 25]],
            }
        ],
        width=160,
        height=120,
        original_to_inference_matrix3x3=IDENTITY_MATRIX,
    )
    recovered = verify_execute(
        _expected_snapshot([("Recovered Screen", "present")]),
        regions,
        VERIFICATION_CONFIG,
    )
    assert recovered["summary"]["verification_status"] == "PASS"


def test_live_db_api_routes_match_backend_openapi() -> None:
    """Verify every endpoint used by the opt-in live_db E2E exists in backend/openapi.json and app.openapi()."""
    from backend.app.main import app

    openapi_file = REPO_ROOT / "backend" / "openapi.json"
    specs = [("app.openapi()", app.openapi()["paths"])]
    if openapi_file.is_file():
        specs.append(("backend/openapi.json", json.loads(openapi_file.read_text(encoding="utf-8"))["paths"]))

    required_routes = [
        ("get", "/ready"),
        ("post", "/api/v1/projects"),
        ("post", "/api/v1/projects/{project_id}/builds"),
        ("post", "/api/v1/projects/{project_id}/locales"),
        ("post", "/api/v1/projects/{project_id}/categories"),
        ("post", "/api/v1/projects/{project_id}/situations"),
        ("post", "/api/v1/projects/{project_id}/string-keys"),
        ("post", "/api/v1/projects/{project_id}/strings"),
        ("put", "/api/v1/projects/{project_id}/situations/{situation_id}/expected-string-keys"),
        ("post", "/api/v1/projects/{project_id}/screenshots"),
        ("get", "/api/v1/projects/{project_id}/screenshots/{screenshot_id}/content"),
        ("get", "/api/v1/projects/{project_id}/screenshots/{screenshot_id}/expected-strings"),
    ]
    for label, paths in specs:
        for method, route in required_routes:
            assert route in paths, f"missing route in {label}: {route}"
            assert method in paths[route], f"missing method {method.upper()} in {label} on {route}"
        put_mapping = paths["/api/v1/projects/{project_id}/situations/{situation_id}/expected-string-keys"]["put"]
        query_params = {
            param["name"] for param in put_mapping.get("parameters", []) if param.get("in") == "query"
        }
        assert "build_id" in query_params, f"missing build_id query param in {label}"


@pytest.mark.live_db
def test_live_db_fresh_migration_and_device_to_verification_e2e(
    live_db_enabled: bool, tmp_path: Path
) -> None:
    """Opt-in live PostgreSQL + Alembic + real FastAPI/uvicorn E2E (AC-P7-02, AC-P7-03)."""
    if not live_db_enabled:
        pytest.skip("pass --run-live-db or set QA_RUN_LIVE_DB=1 to run live PostgreSQL E2E")

    from alembic import command
    from alembic.config import Config
    from sqlalchemy import create_engine

    from backend.app.config import get_settings

    settings = get_settings()
    base_url = settings.database_url
    db_name = "qa_integration_e2e_" + uuid4().hex
    admin = create_engine(
        base_url.set(database="postgres"),
        isolation_level="AUTOCOMMIT",
        connect_args={"connect_timeout": 5},
    )
    engine = None
    api_proc = None
    try:
        with admin.connect() as conn:
            conn.exec_driver_sql(
                f'CREATE DATABASE "{db_name}" ENCODING \'UTF8\' TEMPLATE template0'
            )
        db_url = base_url.set(database=db_name)
        engine = create_engine(db_url, connect_args={"connect_timeout": 5})

        # Fresh schema migration reproducibility (AC-P7-02)
        alembic_cfg = Config(str(REPO_ROOT / "alembic.ini"))
        alembic_cfg.set_main_option("script_location", str(REPO_ROOT / "backend" / "migrations"))
        with engine.connect() as conn:
            alembic_cfg.attributes["connection"] = conn
            command.upgrade(alembic_cfg, "head")

        port = _free_port()
        origin = f"http://127.0.0.1:{port}"
        storage_root = tmp_path / "live_backend_storage"
        env = os.environ.copy()
        env.update(
            POSTGRES_DB=db_name,
            POSTGRES_USER=db_url.username or "",
            POSTGRES_PASSWORD=db_url.password or "",
            DATABASE_HOST=db_url.host or "127.0.0.1",
            DATABASE_PORT=str(db_url.port or 5432),
            STORAGE_ROOT=str(storage_root),
        )
        api_proc = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "backend.app.main:app",
                "--host",
                "127.0.0.1",
                "--port",
                str(port),
            ],
            cwd=REPO_ROOT,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        deadline = time.monotonic() + 20.0
        while time.monotonic() < deadline:
            if api_proc.poll() is not None:
                output = api_proc.stdout.read() if api_proc.stdout else ""
                raise RuntimeError(f"uvicorn exited early: {output}")
            try:
                if httpx.get(f"{origin}/ready", timeout=0.5, trust_env=False).status_code == 200:
                    break
            except httpx.HTTPError:
                pass
            time.sleep(0.15)
        else:
            raise RuntimeError("uvicorn /ready timed out")

        with httpx.Client(base_url=origin, timeout=10.0, trust_env=False) as client:
            project_resp = client.post(
                "/api/v1/projects", json={"slug": "e2e-" + uuid4().hex, "name": "Live E2E"}
            )
            project_resp.raise_for_status()
            project = project_resp.json()
            prefix = f"/api/v1/projects/{project['id']}"

            build_resp = client.post(f"{prefix}/builds", json={"label": "1.0.0"})
            build_resp.raise_for_status()
            build = build_resp.json()

            locale_resp = client.post(f"{prefix}/locales", json={"code": "ko-KR", "name": "한국어"})
            locale_resp.raise_for_status()
            locale = locale_resp.json()

            category_resp = client.post(
                f"{prefix}/categories", json={"slug": "shop", "name": "Shop"}
            )
            category_resp.raise_for_status()
            category = category_resp.json()

            situation_resp = client.post(
                f"{prefix}/situations",
                json={"category_id": category["id"], "slug": "main", "name": "Shop Main"},
            )
            situation_resp.raise_for_status()
            situation = situation_resp.json()

            client.post(f"{prefix}/string-keys", json={"string_id": "ui.shop.title"}).raise_for_status()
            client.post(
                f"{prefix}/strings",
                json={
                    "build_id": build["id"],
                    "locale_id": locale["id"],
                    "string_id": "ui.shop.title",
                    "text": "상점",
                },
            ).raise_for_status()
            client.put(
                f"{prefix}/situations/{situation['id']}/expected-string-keys",
                params={"build_id": build["id"]},
                json={"string_ids": ["ui.shop.title"]},
            ).raise_for_status()

        screens = _build_screens()
        spool_root = tmp_path / "live_captures"
        sink = UploadSpoolCheckpointSink.for_spool(spool_root, origin, initialize=True)
        clock = _DeterministicClock()
        scenario = ScenarioSpec(
            name="live_e2e",
            states=screens["states"],
            steps=(
                ScenarioStep(
                    name="capture_shop",
                    action=InputAction.noop(),
                    expected_after_states=("shop",),
                    polling=PollingPolicy(timeout_s=2.0, interval_s=0.1, max_attempts=2),
                    checkpoint=CheckpointSpec(
                        name="shop_live",
                        project_id=project["id"],
                        build_id=build["id"],
                        locale_id=locale["id"],
                        category_id=category["id"],
                        situation_id=situation["id"],
                    ),
                ),
            ),
        )
        run_result = ScenarioRunner(
            _BlackBoxScreenAdapter([screens["shop"]]),
            StateDetector(screens["states"], template_matcher=create_default_matcher()),
            checkpoint_sink=sink,
            clock=clock.monotonic,
            waiter=clock.sleep,
        ).run(scenario)
        assert run_result.success is True

        states = _drain_spool(spool_root, origin, clock)
        assert len(states) == 1
        assert states[0].state is QueueStatus.UPLOADED
        location = states[0].ack.location

        with httpx.Client(base_url=origin, timeout=10.0, trust_env=False) as client:
            content_resp = client.get(f"{location}/content")
            assert content_resp.status_code == 200
            assert content_resp.content == screens["shop"]
            expected_resp = client.get(f"{location}/expected-strings")
            assert expected_resp.status_code == 200
            expected_data = expected_resp.json()

        snapshot = {
            "snapshot_version": 1,
            "sha256": "a" * 64,
            "items": [
                {
                    "position": item["position"],
                    "string_key_id": item["string_key_id"],
                    "string_id": item["string_id"],
                    "entry_id": item["entry_id"],
                    "expected_text": item["text"],
                    "translation_status": item["translation_status"],
                }
                for item in expected_data["items"]
            ],
        }
        regions, _ = canonicalize_regions(
            [
                {
                    "engine_region_index": 0,
                    "text": "상점",
                    "confidence": 0.99,
                    "detection_confidence": None,
                    "polygon": [[4, 4], [44, 4], [44, 24], [4, 24]],
                }
            ],
            width=160,
            height=120,
            original_to_inference_matrix3x3=IDENTITY_MATRIX,
        )
        verdict = verify_execute(snapshot, regions, VERIFICATION_CONFIG)
        assert verdict["summary"]["verification_status"] == "PASS"
    finally:
        if api_proc is not None:
            if api_proc.poll() is None:
                api_proc.terminate()
            try:
                api_proc.communicate(timeout=10)
            except subprocess.TimeoutExpired:
                api_proc.kill()
                api_proc.communicate(timeout=5)
        if engine is not None:
            engine.dispose()
        with admin.connect() as conn:
            conn.exec_driver_sql(f'DROP DATABASE IF EXISTS "{db_name}" WITH (FORCE)')
        admin.dispose()
