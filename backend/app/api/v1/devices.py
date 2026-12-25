"""Live device & app control API (Black Box, provider-backed). No DB access."""
from __future__ import annotations

import asyncio
import json
from typing import Any, Literal
import uuid

from fastapi import APIRouter, Query, Response, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field

from agent.visual_automation.core.errors import ScenarioConfigError
from agent.visual_automation.core.models import ActionKind, InputAction
from backend.app.errors import DomainError
from backend.app.services import device_manager as dm
from backend.app.services import device_mirror, device_stream
from backend.app.services import qa_job_manager

router = APIRouter(prefix="/devices", tags=["devices"])

Platform = Literal["android", "ios"]


class LaunchRequest(BaseModel):
    package_name: str = Field(max_length=255)
    action: Literal["start", "stop"] = "start"
    component: str | None = Field(default=None, max_length=255)


class InstallApkRequest(BaseModel):
    apk_path: str = Field(max_length=1024)


class InstallAppRequest(BaseModel):
    artifact_path: str = Field(max_length=1024)
    platform: Platform | None = None


class IosWdaRestartRequest(BaseModel):
    bundle_id: str | None = Field(default=None, max_length=255)


class InputRequest(BaseModel):
    kind: Literal["tap", "swipe", "keyevent"]
    x: int | None = None
    y: int | None = None
    x2: int | None = None
    y2: int | None = None
    duration_ms: int | None = Field(default=None, ge=0, le=10000)
    keycode: str | None = None


def _pick_platform(query_platform: str | None, body_platform: str | None) -> str | None:
    if query_platform and body_platform and query_platform != body_platform:
        message = "platform query and body do not match"
        raise DomainError(400, "INVALID_REQUEST", message, field="platform", reason=message)
    return body_platform or query_platform or None


class MirrorInputRequest(InputRequest):
    # Other devices that get the same input.
    targets: list[str] = Field(min_length=1, max_length=device_mirror.MAX_DEVICES - 1)


def _input_action(body: InputRequest) -> InputAction:
    try:
        if body.kind == "tap":
            return InputAction(kind=ActionKind.TAP, x=body.x, y=body.y)
        if body.kind == "swipe":
            return InputAction(
                kind=ActionKind.SWIPE, x=body.x, y=body.y, x2=body.x2, y2=body.y2,
                duration_ms=body.duration_ms if body.duration_ms is not None else 300,
            )
        return InputAction(kind=ActionKind.KEYEVENT, keycode=(body.keycode or "").upper())
    except ScenarioConfigError as exc:
        raise DomainError(400, "INVALID_INPUT", str(exc)) from None


@router.get("")
def get_devices(platform: Platform | None = None, include_providers: bool = False):
    return dm.list_devices(platform, include_providers=include_providers)


@router.websocket("/ws/stream")
async def device_stream_ws(websocket: WebSocket):
    """Multiplexed real-time device stream WebSocket (Android scrcpy H.264 + iOS WDA MJPEG).

    Origin is strictly validated against loopback origins to prevent CSWSH.
    """
    origin = websocket.headers.get("origin")
    if not device_stream.is_allowed_ws_origin(origin):
        await websocket.close(code=1008, reason="Origin not allowed")
        return

    await websocket.accept()
    hub = device_stream.get_hub()
    consumer_id = uuid.uuid4().hex
    loop = asyncio.get_running_loop()
    mailbox = device_stream.StreamConsumerMailbox(loop)
    subscribed: dict[str, tuple[str | None, device_stream.StreamProfile]] = {}

    async def _sender() -> None:
        while True:
            item = await mailbox.get()
            if isinstance(item, bytes):
                await websocket.send_bytes(item)
            else:
                if item.get("type") == "stream_fallback" and isinstance(item.get("serial"), str):
                    fb_serial = item["serial"]
                    fb_profile = item.get("profile")
                    cur = subscribed.get(fb_serial)
                    if cur is not None and fb_profile is not None and cur[1] != fb_profile:
                        # Drop stale fallback from an already-replaced profile so the client stays live.
                        continue
                    if cur is not None and (fb_profile is None or cur[1] == fb_profile):
                        subscribed.pop(fb_serial, None)
                await websocket.send_json(item)

    sender_task = asyncio.create_task(_sender())
    try:
        while True:
            event = await websocket.receive()
            if event.get("type") == "websocket.disconnect":
                break
            raw_text = event.get("text")
            if not isinstance(raw_text, str):
                mailbox.push_control({"type": "stream_error", "code": "INVALID_FRAME", "message": "Text JSON commands required"})
                continue
            try:
                msg = json.loads(raw_text)
            except ValueError:
                mailbox.push_control({"type": "stream_error", "code": "INVALID_JSON", "message": "Invalid JSON message"})
                continue
            if not isinstance(msg, dict):
                mailbox.push_control({"type": "stream_error", "code": "INVALID_REQUEST", "message": "Message must be a JSON object"})
                continue
            op = msg.get("op")
            serial_raw = msg.get("serial")
            if op == "ping":
                mailbox.push_control({"type": "pong"})
                continue
            if not isinstance(serial_raw, str) or not serial_raw.strip():
                mailbox.push_control({"type": "stream_error", "code": "INVALID_REQUEST", "message": "serial is required"})
                continue
            try:
                serial = dm.validate_serial(serial_raw)
            except DomainError as exc:
                mailbox.push_control({"type": "stream_error", "serial": serial_raw, "code": exc.code, "message": exc.message})
                continue

            if op == "unsubscribe":
                subscribed.pop(serial, None)
                hub.unsubscribe(consumer_id, serial)
                mailbox.push_control({"type": "stream_unsubscribed", "serial": serial})
                continue

            if op in ("subscribe", "set_profile"):
                if serial not in subscribed and len(subscribed) >= device_stream.MAX_SUBSCRIPTIONS_PER_WS:
                    mailbox.push_control({
                        "type": "stream_error",
                        "serial": serial,
                        "code": "MAX_SUBSCRIPTIONS",
                        "message": f"At most {device_stream.MAX_SUBSCRIPTIONS_PER_WS} simultaneous streams per connection",
                    })
                    continue
                platform_raw = msg.get("platform")
                if platform_raw is None and serial in subscribed:
                    platform_raw = subscribed[serial][0]
                try:
                    platform_val = dm.validate_platform(platform_raw)
                    profile_val = device_stream.validate_stream_profile(msg.get("profile"))
                except DomainError as exc:
                    mailbox.push_control({"type": "stream_error", "serial": serial, "code": exc.code, "message": exc.message})
                    continue

                prev = subscribed.get(serial)
                if prev is not None and prev[1] != profile_val:
                    hub.unsubscribe(consumer_id, serial)
                subscribed[serial] = (platform_val, profile_val)
                # Offload blocking provider/binary lookup from the asyncio event loop (M3).
                res = await asyncio.to_thread(
                    hub.subscribe,
                    consumer_id=consumer_id,
                    mailbox=mailbox,
                    serial=serial,
                    platform=platform_val,
                    profile=profile_val,
                )
                if res.get("type") == "stream_fallback":
                    cur = subscribed.get(serial)
                    if cur is not None and cur[1] == profile_val:
                        subscribed.pop(serial, None)
                continue

            mailbox.push_control({"type": "stream_error", "code": "INVALID_OP", "message": f"Unknown op: {op!r}"})
    except WebSocketDisconnect:
        pass
    finally:
        hub.unsubscribe(consumer_id)
        sender_task.cancel()
        try:
            await sender_task
        except (asyncio.CancelledError, Exception):  # noqa: BLE001
            pass


@router.get("/{serial}/stream-info")
def get_stream_info(serial: str, platform: Platform | None = None):
    return device_stream.get_stream_info(serial, platform=platform)


@router.get("/{serial}/screen")
def get_screen(
    serial: str,
    platform: Platform | None = None,
    max_width: int | None = Query(default=None, ge=dm.SCREEN_MIN_WIDTH, le=dm.SCREEN_MAX_WIDTH),
    format: Literal["png", "jpeg", "webp"] | None = Query(default=None),
    quality: int = Query(default=75, ge=dm.SCREEN_MIN_QUALITY, le=dm.SCREEN_MAX_QUALITY),
):
    payload, media_type, orig_w, orig_h, enc_w, enc_h = dm.capture_screen_variant(
        serial,
        platform=platform,
        max_width=max_width,
        image_format=format,
        quality=quality,
    )
    headers = {
        "Cache-Control": "no-store",
        "X-Screen-Width": str(orig_w),
        "X-Screen-Height": str(orig_h),
    }
    if max_width is not None or format in ("jpeg", "webp"):
        headers["X-Encoded-Width"] = str(enc_w)
        headers["X-Encoded-Height"] = str(enc_h)
    return Response(content=payload, media_type=media_type, headers=headers)


@router.get("/{serial}/packages")
def get_packages(serial: str, platform: Platform | None = None):
    return dm.list_packages(serial, platform=platform)


@router.post("/{serial}/launch")
def launch(serial: str, body: LaunchRequest, platform: Platform | None = None):
    qa_job_manager.ensure_device_idle(serial)
    return dm.launch_app(serial, body.package_name, body.action, body.component, platform=platform)


@router.post("/{serial}/install-apk")
def install_apk(serial: str, body: InstallApkRequest, platform: Platform | None = None):
    # Long-running mutation: hold the device mutex for the whole install so a QA job
    # cannot start on this serial mid-install (ensure_device_idle is only a point check).
    with qa_job_manager.acquire_device(serial):
        if platform not in (None, "android"):
            message = "install-apk is Android only; use install-app"
            raise DomainError(400, "INVALID_REQUEST", message, field="platform", reason=message)
        return dm.install_apk(serial, body.apk_path)


@router.post("/{serial}/install-app")
def install_app(serial: str, body: InstallAppRequest, platform: Platform | None = None):
    with qa_job_manager.acquire_device(serial):
        return dm.install_app(serial, body.artifact_path, platform=_pick_platform(platform, body.platform))


@router.get("/{serial}/ios-status")
def get_ios_status(serial: str):
    # Sync handler (threadpool): go-ios/tunnel/WDA probes are blocking with bounded timeouts.
    return dm.get_ios_status(serial)


@router.post("/{serial}/ios-wda/restart")
def restart_ios_wda(serial: str, body: IosWdaRestartRequest | None = None):
    bundle_id = body.bundle_id if body is not None else None
    with qa_job_manager.acquire_device(serial):
        return dm.restart_ios_wda(serial, bundle_id)


@router.post("/{serial}/input")
def send_input(serial: str, body: InputRequest, platform: Platform | None = None):
    qa_job_manager.ensure_device_idle(serial)
    return dm.send_input(serial, _input_action(body), platform=platform)


@router.post("/{serial}/mirror-input")
def mirror_input(serial: str, body: MirrorInputRequest):
    """Operate several devices at once: press here, and press the same button on every target."""
    for device in (serial, *body.targets):
        dm.validate_serial(device)
        qa_job_manager.ensure_device_idle(device)
    return device_mirror.mirror_input(serial, body.targets, _input_action(body))
