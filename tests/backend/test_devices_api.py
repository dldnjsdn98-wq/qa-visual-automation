"""No-DB tests for /api/v1/devices with mocked subprocess."""
import io
import subprocess

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from backend.app.main import app
from backend.app.services import device_manager as dm

BASE = "/api/v1/devices"
SERIAL = "OPD2413"
client = TestClient(app)


def _png() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (32, 64), (10, 20, 30)).save(buf, format="PNG")
    return buf.getvalue()


class FakeAdb:
    def __init__(self, responses=None):
        self.calls = []
        self.responses = responses or {}

    def __call__(self, cmd, **kwargs):
        assert kwargs.get("shell") is False
        self.calls.append(list(cmd))
        joined = " ".join(cmd[1:])
        for key, out in self.responses.items():
            if key in joined:
                return subprocess.CompletedProcess(cmd, 0, stdout=out, stderr=b"")
        return subprocess.CompletedProcess(cmd, 0, stdout=b"", stderr=b"")


@pytest.fixture
def fake(monkeypatch):
    monkeypatch.setattr(dm, "resolve_adb_executable", lambda: "adb")
    # Isolate Android-only HTTP tests from any host-installed go-ios / real iOS device.
    monkeypatch.setattr("backend.app.runtime_paths.resolve_go_ios_path", lambda: None)
    dm.get_default_registry.cache_clear()

    def install(responses=None):
        f = FakeAdb(responses)
        monkeypatch.setattr(dm.subprocess, "run", f)
        return f

    try:
        yield install
    finally:
        dm.get_default_registry.cache_clear()


def test_devices_list(fake):
    f = fake({"devices -l": b"List of devices attached\nOPD2413  device product:x model:CPH2413 transport_id:1\n"})
    body = client.get(BASE).json()
    assert body["adb_available"] is True
    assert body["devices"] == [{"serial": SERIAL, "state": "device", "model": "CPH2413"}]
    assert f.calls[0][:2] == ["adb", "devices"]


def test_devices_adb_missing(monkeypatch):
    monkeypatch.setattr(dm, "resolve_adb_executable", lambda: None)
    body = client.get(BASE).json()
    assert body == {"adb_available": False, "adb_path": None, "devices": []}


def test_screen_png_headers(fake):
    fake({"screencap": _png()})
    r = client.get(f"{BASE}/{SERIAL}/screen")
    assert r.status_code == 200
    assert r.headers["content-type"] == "image/png"
    assert r.headers["cache-control"] == "no-store"
    assert (r.headers["x-screen-width"], r.headers["x-screen-height"]) == ("32", "64")


def test_screen_invalid_serial_rejected(fake):
    fake()
    assert client.get(f"{BASE}/bad;serial/screen").status_code in (400, 404)
    assert client.get(f"{BASE}/-s/screen").status_code == 400


def test_packages_and_foreground(fake):
    fake(
        {
            "pm list packages": b"package:com.qavisual.startapquest\r\npackage:com.example.app\n",
            "dumpsys window": b"  mCurrentFocus=Window{1a2b u0 com.qavisual.startapquest/com.qavisual.startapquest.MainActivity}\n",
        }
    )
    body = client.get(f"{BASE}/{SERIAL}/packages").json()
    assert body["packages"] == ["com.example.app", "com.qavisual.startapquest"]
    assert body["foreground_package"] == "com.qavisual.startapquest"


def test_foreground_parse_fallbacks():
    assert dm.parse_foreground_package("mCurrentFocus=null\n") is None
    assert (
        dm.parse_foreground_package("  mResumedActivity: ActivityRecord{abc u0 com.foo.bar/.Main t5}")
        == "com.foo.bar"
    )


def test_launch_start_and_stop(fake):
    f = fake()
    r = client.post(f"{BASE}/{SERIAL}/launch", json={"package_name": "com.qavisual.startapquest", "action": "start"})
    assert r.status_code == 200
    assert f.calls[-1] == [
        "adb", "-s", SERIAL, "shell", "monkey", "-p", "com.qavisual.startapquest",
        "-c", "android.intent.category.LAUNCHER", "1",
    ]
    r = client.post(f"{BASE}/{SERIAL}/launch", json={"package_name": "com.qavisual.startapquest", "action": "stop"})
    assert r.status_code == 200
    assert f.calls[-1] == ["adb", "-s", SERIAL, "shell", "am", "force-stop", "com.qavisual.startapquest"]


@pytest.mark.parametrize("pkg", ["com.x; rm -rf /", "nodots", "1bad.pkg", "com.x$(id)", "com..x", ""])
def test_launch_rejects_invalid_package(fake, pkg):
    f = fake()
    r = client.post(f"{BASE}/{SERIAL}/launch", json={"package_name": pkg, "action": "start"})
    assert r.status_code in (400, 422)
    assert f.calls == []


def test_launch_rejects_invalid_action(fake):
    fake()
    r = client.post(f"{BASE}/{SERIAL}/launch", json={"package_name": "com.a.b", "action": "wipe"})
    assert r.status_code in (400, 422)


def test_install_apk_path_validation(fake, tmp_path, monkeypatch):
    f = fake({"install": b"Performing Streamed Install\nSuccess\n"})
    (tmp_path / "demo_game").mkdir()
    (tmp_path / "other").mkdir()
    good = tmp_path / "demo_game" / "game.apk"
    good.write_bytes(b"PK\x03\x04")
    (tmp_path / "other" / "evil.apk").write_bytes(b"PK")
    (tmp_path / "demo_game" / "note.txt").write_text("x")
    monkeypatch.setattr(dm, "REPO_ROOT", tmp_path)

    for bad in [
        "../other/evil.apk",
        "demo_game/../other/evil.apk",
        str(tmp_path / "other" / "evil.apk"),
        "demo_game/note.txt",
        "demo_game",
        "/etc/passwd.apk",
    ]:
        r = client.post(f"{BASE}/{SERIAL}/install-apk", json={"apk_path": bad})
        assert r.status_code in (400, 404), bad
    assert f.calls == []

    r = client.post(f"{BASE}/{SERIAL}/install-apk", json={"apk_path": "demo_game/game.apk"})
    assert r.status_code == 200
    assert f.calls[-1] == ["adb", "-s", SERIAL, "install", "-r", str(good.resolve())]


def test_install_apk_allows_managed_storage_and_apps_dir(fake, tmp_path, monkeypatch):
    f = fake({"install": b"Performing Streamed Install\nSuccess\n"})
    ad = tmp_path / "appdata"
    apps_apk = ad / "apps" / "sample.apk"
    apps_apk.parent.mkdir(parents=True)
    apps_apk.write_bytes(b"PK\x03\x04")
    storage_apk = ad / "storage" / "builds" / "sample2.apk"
    storage_apk.parent.mkdir(parents=True)
    storage_apk.write_bytes(b"PK\x03\x04")
    evil_apk = ad / "other" / "evil.apk"
    evil_apk.parent.mkdir(parents=True)
    evil_apk.write_bytes(b"PK")

    monkeypatch.setenv("QA_APP_DATA_DIR", str(ad))
    assert client.post(f"{BASE}/{SERIAL}/install-apk", json={"apk_path": str(evil_apk)}).status_code == 400
    assert client.post(f"{BASE}/{SERIAL}/install-apk", json={"apk_path": "apps/sample.apk"}).status_code == 200
    assert f.calls[-1] == ["adb", "-s", SERIAL, "install", "-r", str(apps_apk.resolve())]
    assert client.post(f"{BASE}/{SERIAL}/install-apk", json={"apk_path": str(storage_apk)}).status_code == 200
    assert f.calls[-1] == ["adb", "-s", SERIAL, "install", "-r", str(storage_apk.resolve())]


# ---------------------------------------------------------------------------
# M2-1b: provider-aware device listing and platform-routed install-app
# ---------------------------------------------------------------------------

DEVICES_OUT = b"List of devices attached\nOPD2413  device product:x model:CPH2413 transport_id:1\n"
INSTALL_OK = b"Performing Streamed Install\nSuccess\n"


def _assert_extended_android_device(item):
    assert item["serial"] == SERIAL and item["state"] == "device" and item["model"] == "CPH2413"
    assert item["platform"] == "android"
    assert item["scale_factor"] == 1.0
    caps = item["capabilities"]
    assert isinstance(caps, dict)
    assert caps["black_box_only"] is True
    assert caps["supports_screencap"] is True and caps["supports_tap"] is True
    assert caps["supports_install"] is True


def test_devices_plain_call_keeps_legacy_shape(fake):
    # Contract (device_manager.list_devices): the platform-aware shape is opt-in so
    # existing clients keep the exact legacy keys.
    fake({"devices -l": DEVICES_OUT})
    body = client.get(BASE).json()
    assert set(body) == {"adb_available", "adb_path", "devices"}
    assert "providers" not in body


def test_devices_include_providers_lists_providers_and_extended_items(fake):
    f = fake({"devices -l": DEVICES_OUT})
    r = client.get(BASE, params={"include_providers": "true"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["adb_available"] is True
    assert body["adb_path"] == "adb"
    assert len(body["devices"]) == 1
    _assert_extended_android_device(body["devices"][0])

    providers = body["providers"]
    assert isinstance(providers, list) and [p["platform"] for p in providers] == ["android"]
    android = providers[0]
    assert android["available"] is True
    assert android["backend"] == "adb_subprocess"  # placeholder "adb" never takes the adbutils fast path
    assert android["device_count"] == 1
    assert android["error"] is None
    assert all(call[0] == "adb" for call in f.calls)


def test_devices_platform_android_filter_returns_extended_shape(fake):
    fake({"devices -l": DEVICES_OUT})
    r = client.get(BASE, params={"platform": "android"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["adb_available"] is True
    assert [p["platform"] for p in body["providers"]] == ["android"]
    assert len(body["devices"]) == 1
    _assert_extended_android_device(body["devices"][0])


def test_devices_platform_ios_without_provider_is_empty_not_crash(fake):
    fake({"devices -l": DEVICES_OUT})
    r = client.get(BASE, params={"platform": "ios"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["devices"] == []  # android devices never leak into an ios listing
    assert body["providers"] == []  # only the android status exists and it is filtered out
    assert "error" in body  # unregistered ios provider is reported, not raised


@pytest.mark.parametrize("bad", ["windows", "ANDROID", "", "android;ios"])
def test_devices_invalid_platform_rejected_422(fake, bad):
    f = fake({"devices -l": DEVICES_OUT})
    r = client.get(BASE, params={"platform": bad})
    assert r.status_code == 422, (bad, r.text)
    assert f.calls == []


@pytest.fixture
def apk_repo(tmp_path, monkeypatch):
    (tmp_path / "demo_game").mkdir()
    (tmp_path / "other").mkdir()
    good = tmp_path / "demo_game" / "game.apk"
    good.write_bytes(b"PK\x03\x04")
    (tmp_path / "other" / "evil.apk").write_bytes(b"PK")
    (tmp_path / "demo_game" / "note.txt").write_text("x")
    monkeypatch.setattr(dm, "REPO_ROOT", tmp_path)
    return {"root": tmp_path, "good": good}


@pytest.mark.parametrize(
    "query,body_platform",
    [(None, None), (None, "android"), ("android", None), ("android", "android")],
)
def test_install_app_valid_apk(fake, apk_repo, query, body_platform):
    f = fake({"install": INSTALL_OK})
    body = {"artifact_path": "demo_game/game.apk"}
    if body_platform is not None:
        body["platform"] = body_platform
    params = {"platform": query} if query else None
    r = client.post(f"{BASE}/{SERIAL}/install-app", json=body, params=params)
    assert r.status_code == 200, r.text
    resolved = str(apk_repo["good"].resolve())
    assert r.json() == {"serial": SERIAL, "platform": "android", "artifact_path": resolved, "ok": True}
    assert f.calls == [["adb", "-s", SERIAL, "install", "-r", resolved]]


def test_install_app_rejects_invalid_paths_before_adb(fake, apk_repo):
    f = fake({"install": INSTALL_OK})
    root = apk_repo["root"]
    for bad in [
        "../other/evil.apk",
        "demo_game/../other/evil.apk",
        str(root / "other" / "evil.apk"),
        "demo_game/note.txt",
        "demo_game",
        "demo_game/missing.apk",
        "/etc/passwd.apk",
        "",
    ]:
        r = client.post(f"{BASE}/{SERIAL}/install-app", json={"artifact_path": bad, "platform": "android"})
        assert r.status_code in (400, 404), (bad, r.text)
        assert "error" in r.json(), bad
    assert f.calls == []


def test_install_app_rejects_invalid_platform_cleanly(fake, apk_repo):
    f = fake({"install": INSTALL_OK})
    url = f"{BASE}/{SERIAL}/install-app"
    good = {"artifact_path": "demo_game/game.apk"}

    # Unknown platform values never reach the service.
    assert client.post(url, json={**good, "platform": "windows"}).status_code == 422
    assert client.post(url, json=good, params={"platform": "windows"}).status_code == 422

    # Query/body disagreement is an explicit 400.
    mismatch = client.post(url, json={**good, "platform": "android"}, params={"platform": "ios"})
    assert mismatch.status_code == 400, mismatch.text
    assert mismatch.json()["error"]["code"] == "INVALID_REQUEST"

    # iOS is a valid platform name but has no registered provider yet: clean 400.
    ios = client.post(url, json={**good, "platform": "ios"})
    assert ios.status_code == 400, ios.text
    assert ios.json()["error"]["code"] == "INVALID_REQUEST"

    # Invalid serial is rejected before routing.
    assert client.post(f"{BASE}/-s/install-app", json=good).status_code == 400
    assert f.calls == []


def test_install_app_adb_failure_is_502(fake, apk_repo):
    f = fake({"install": b"Failure [INSTALL_FAILED_VERSION_DOWNGRADE]\n"})
    r = client.post(f"{BASE}/{SERIAL}/install-app", json={"artifact_path": "demo_game/game.apk"})
    assert r.status_code == 502, r.text
    assert r.json()["error"]["code"] == "ADB_INSTALL_FAILED"
    assert len(f.calls) == 1


def test_install_apk_rejects_non_android_platform(fake, apk_repo):
    f = fake({"install": INSTALL_OK})
    r = client.post(f"{BASE}/{SERIAL}/install-apk", json={"apk_path": "demo_game/game.apk"}, params={"platform": "ios"})
    assert r.status_code == 400, r.text
    assert f.calls == []


def test_input_tap_swipe_keyevent(fake):
    f = fake()
    assert client.post(f"{BASE}/{SERIAL}/input", json={"kind": "tap", "x": 10, "y": 20}).status_code == 200
    assert f.calls[-1] == ["adb", "-s", SERIAL, "shell", "input", "tap", "10", "20"]
    assert client.post(
        f"{BASE}/{SERIAL}/input", json={"kind": "swipe", "x": 1, "y": 2, "x2": 3, "y2": 4}
    ).status_code == 200
    assert client.post(f"{BASE}/{SERIAL}/input", json={"kind": "keyevent", "keycode": "KEYCODE_BACK"}).status_code == 200


@pytest.mark.parametrize(
    "payload",
    [
        {"kind": "tap"},
        {"kind": "tap", "x": -1, "y": 5},
        {"kind": "swipe", "x": 1, "y": 2},
        {"kind": "keyevent", "keycode": "BACK; reboot"},
        {"kind": "keyevent"},
        {"kind": "text", "x": 1},
    ],
)
def test_input_validation(fake, payload):
    f = fake()
    r = client.post(f"{BASE}/{SERIAL}/input", json=payload)
    assert r.status_code in (400, 422)
    assert f.calls == []


# ---------------------------------------------------------------------------
# Multi-Device Live Wall: lightweight thumbnail API & single-flight cache
# ---------------------------------------------------------------------------


def _large_png(size=(960, 480), mode="RGBA") -> bytes:
    buf = io.BytesIO()
    color = (20, 90, 180, 255) if mode == "RGBA" else (20, 90, 180)
    Image.new(mode, size, color).save(buf, format="PNG")
    return buf.getvalue()


def test_screen_thumbnail_jpeg_and_webp_resize_without_upscaling(fake):
    dm.clear_screen_preview_cache()
    fake({"screencap": _large_png((960, 480), mode="RGBA")})

    r_jpeg = client.get(f"{BASE}/{SERIAL}/screen", params={"max_width": 480, "format": "jpeg", "quality": 70})
    assert r_jpeg.status_code == 200, r_jpeg.text
    assert r_jpeg.headers["content-type"] == "image/jpeg"
    assert r_jpeg.headers["cache-control"] == "no-store"
    assert (r_jpeg.headers["x-screen-width"], r_jpeg.headers["x-screen-height"]) == ("960", "480")
    assert (r_jpeg.headers["x-encoded-width"], r_jpeg.headers["x-encoded-height"]) == ("480", "240")
    with Image.open(io.BytesIO(r_jpeg.content)) as img:
        assert img.format == "JPEG"
        assert img.size == (480, 240)

    # Requesting max_width larger than original width must not upscale.
    r_webp = client.get(f"{BASE}/{SERIAL}/screen", params={"max_width": 1600, "format": "webp"})
    assert r_webp.status_code == 200, r_webp.text
    assert r_webp.headers["content-type"] == "image/webp"
    assert (r_webp.headers["x-encoded-width"], r_webp.headers["x-encoded-height"]) == ("960", "480")
    with Image.open(io.BytesIO(r_webp.content)) as img:
        assert img.format == "WEBP"
        assert img.size == (960, 480)


def test_screen_thumbnail_validation_rejects_bad_params(fake):
    fake({"screencap": _png()})
    assert client.get(f"{BASE}/{SERIAL}/screen", params={"max_width": 16}).status_code == 422
    assert client.get(f"{BASE}/{SERIAL}/screen", params={"max_width": 9999}).status_code == 422
    assert client.get(f"{BASE}/{SERIAL}/screen", params={"format": "gif"}).status_code == 422
    assert client.get(f"{BASE}/{SERIAL}/screen", params={"quality": 5}).status_code == 422


def test_screen_thumbnail_single_flight_and_ttl_coalesces_concurrent_requests(monkeypatch):
    import threading
    import time

    dm.clear_screen_preview_cache()
    raw = _large_png((640, 320), mode="RGB")
    calls = 0
    calls_lock = threading.Lock()
    entered = threading.Event()
    release = threading.Event()

    def slow_capture(serial: str, platform=None):
        nonlocal calls
        with calls_lock:
            calls += 1
        entered.set()
        release.wait(timeout=3.0)
        return raw, 640, 320

    monkeypatch.setattr(dm, "capture_screen", slow_capture)

    results = []
    errors = []

    def worker():
        try:
            results.append(dm.capture_screen_variant(SERIAL, max_width=320, image_format="jpeg", ttl_s=2.0))
        except BaseException as exc:
            errors.append(exc)

    threads = [threading.Thread(target=worker) for _ in range(4)]
    for t in threads:
        t.start()
    assert entered.wait(timeout=2.0)
    time.sleep(0.05)
    release.set()
    for t in threads:
        t.join(timeout=5.0)

    assert errors == []
    assert len(results) == 4
    assert calls == 1
    assert all(r[1] == "image/jpeg" and (r[4], r[5]) == (320, 160) for r in results)

    # Plain raw PNG capture bypasses the preview cache and always hits capture_screen fresh.
    dm.capture_screen_variant(SERIAL)
    assert calls == 2
