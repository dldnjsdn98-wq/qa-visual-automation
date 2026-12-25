---
name: mobile-ios-aos-blackbox
description: Black-Box mobile device automation design guide for unified Android (ADB) and iOS (WebDriverAgent + pymobiledevice3 tunnel) adapters, resolution-independent coordinates, orientation alignment, and Retina scale handling. Use for M2/M3 adapter, coordinate, and device-control work.
license: MIT
metadata:
  references:
    - https://github.com/mobile-next/mobile-mcp (Apache-2.0 — coordinate mapping & WDA HTTP patterns)
    - https://github.com/doronz88/pymobiledevice3 (GPL-3.0 — external CLI/tunnel reference only; keep strictly out-of-process)
  adapted_for: qa-visual-automation
---

# Mobile iOS & Android Black-Box Automation Guide

Use this skill when designing or implementing **M2 (MobileDeviceProvider + resolution-independent coordinates)** and **M3 (iOS WDA adapter)**.

## 1. Strict Black-Box & Licensing Boundaries
- **Black-Box ONLY**: Capture screenshots and inject allowlisted user inputs (`tap`, `swipe`, `keyevent`, `text`, app launch/stop, APK/IPA install).
- **Forbidden**: Game internal APIs, memory inspection, Unity/Unreal object hooks, Android `uiautomator` / `resource-id`, iOS WDA `/source` accessibility element trees. (Even though WDA exposes `/source`, do NOT rely on element trees for game QA automation.)
- **Subprocess & license hygiene**:
  - Always invoke external CLIs (`adb`, `pymobiledevice3`) with `subprocess.run(..., shell=False)` and strict argument allowlists.
  - Note `pymobiledevice3` is **GPL-3.0**: invoke it strictly as an optional external CLI/subprocess (never copy GPL source into this repo or statically link it).
  - Never commit iOS pairing records, UDIDs, crash logs, or developer certificates.

## 2. Coordinate Mapping, Orientation & Retina Scale (Critical for Games!)
A very common failure mode across phones, tablets, and landscape games:
- **Orientation mismatch**: A screenshot always reflects the *current display rotation* (e.g., landscape `2532x1170`), whereas `wm size` (Android) or `/wda/screen` (iOS) may report the *natural portrait* dimensions (`1170x2532` or `390x844`).
  - Always align reported logical screen dimensions to match the screenshot's orientation (`isLandscape(screen) === isLandscape(screenshot)`; otherwise swap `width`/`height`).
- **iOS physical pixels vs logical points**:
  - iOS screenshots are captured in **physical pixels** (e.g., 3x Retina `1179x2556`), while WDA touch coordinates operate in **logical points** (`393x852`).
  - Always store/compute:
    - Normalized coordinates `(nx, ny) in [0.0, 1.0]` relative to screenshot dimensions (or `reference_resolution` + auto-scale)
    - Map screenshot pixel `(px, py)` -> WDA logical point `(round(px * screen_w / img_w), round(py * screen_h / img_h))` after orientation alignment.
- **Ignore Masks (`ignore_regions`)**: Exclude dynamic OS chrome (status bar clock, battery, notch/Dynamic Island, home indicator) from full-screen visual diff comparisons.

## 3. Unified Mobile Provider Contract (`platform: "android" | "ios"`)
Keep shared scenario/vision/diff/recording logic 100% platform-agnostic behind `MobileDeviceProvider`:
- `list_devices()` -> `{ serial, platform, state, model, os_version?, screen_size?, capabilities }`
- `capture_screenshot(serial)` -> `(png_bytes, img_width, img_height)`
- `send_input(serial, action)` -> `tap` / `swipe` / `keyevent` (`HOME`, `BACK` where supported)
- `list_apps(serial)` -> `{ apps: string[], foreground_app: string | None }` (Android package / iOS bundle ID)
- `launch_app(serial, app_id, action: "start" | "stop")`
- `install_app(serial, artifact_path)` (`.apk` for Android, `.ipa` for iOS; allowlisted directories only)

## 4. iOS WebDriverAgent (WDA) HTTP Reference
WDA runs on loopback (via USB port forwarding `usbmux` / `pymobiledevice3` tunnel on Windows or macOS, default port `8100`):
- Health: `GET /status`
- Session: `POST /session` (`{"capabilities": {}}`), `DELETE /session/{id}`
- Logical screen size: `GET /session/{id}/wda/screen` (returns `{ width, height }` in points)
- Screenshot: `GET /screenshot` (returns base64 PNG in physical pixels)
- Touch / Swipe (W3C Actions): `POST /session/{id}/actions` (`type: "pointer"`, `pointerType: "touch"`, `pointerMove` -> `pointerDown` -> `pause` -> `pointerUp`)
- Hardware button: `POST /session/{id}/wda/pressButton` (`{"name": "home"}`)
- App lifecycle: `POST /session/{id}/wda/apps/launch` & `/wda/apps/terminate` (`{"bundleId": "..."}`)
- **iOS 17+ prerequisite check**: Surface clear diagnostics for (1) USB device detected (`usbmux`), (2) Developer Mode / DDI / RSD tunnel ready, (3) WDA `/status` reachable on loopback. Never silently hang if WDA is not started.

## 5. Android ADB Hygiene
- Validate `serial` and `package_name` with strict regex before invoking ADB.
- Auto-detect `adb`: `QA_ADB_PATH` -> `PATH` -> WinGet `Google.PlatformTools*` -> Android SDK `platform-tools`.
- Always bound command timeouts and map subprocess failures to structured `DomainError` (never raw stack traces).
