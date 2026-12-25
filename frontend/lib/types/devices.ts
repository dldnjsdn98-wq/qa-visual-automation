/** 기기 도메인: 연결 목록·제공자·스트림·앱 제어·원격 입력·iOS 준비 상태. 기기 API 필드는 여기에 추가합니다. */
import type { Json } from "./common";

/** Mirrors backend/app/api/v1/devices.py + services/device_manager.py */
export type DevicePlatform = "android" | "ios";
export interface DeviceScreenSize { width: number; height: number }
export type DeviceStreamProfile = "wall" | "focus";
export type DeviceStreamBackend = "scrcpy_h264" | "wda_mjpeg" | "snapshot_fallback";
export type DeviceStreamCodec = "h264" | "jpeg";
export interface DeviceStreamInfo {
  serial: string;
  platform: DevicePlatform;
  supported: boolean;
  backend: DeviceStreamBackend;
  codec: DeviceStreamCodec;
  reason: string | null;
  ws_path: string;
}
export interface DeviceCapabilities { black_box_only?: boolean; supports_back_key?: boolean; supports_install?: boolean; supports_stream?: boolean }
export interface ProviderStatus { platform: DevicePlatform; available: boolean; backend: string | null; binary_path: string | null; device_count: number; error: string | null }
export interface DeviceInfo {
  serial: string;
  state: string;
  model: string | null;
  platform?: DevicePlatform;
  os_version?: string | null;
  screen_size?: DeviceScreenSize | null;
  /** Physical px per logical pt (iOS Retina @2x/@3x). */
  scale_factor?: number;
  capabilities?: DeviceCapabilities;
}
export interface DeviceList { adb_available: boolean; adb_path: string | null; devices: DeviceInfo[]; error?: string; providers?: ProviderStatus[] }
/** Mirrors POST /api/v1/devices/{serial}/install-app (platform-neutral installer). */
export interface DeviceAppInstallResult { serial: string; platform: DevicePlatform; artifact_path: string | null; ok: boolean }
export interface DevicePackages { packages: string[]; foreground_package: string | null }
export type DeviceAppAction = "start" | "stop";
export interface DeviceLaunchResult { serial: string; package_name: string; action: DeviceAppAction; ok: boolean }
export interface DeviceInstallResult { serial: string; apk_path: string; ok: boolean }
export type DeviceInputPayload =
  | { kind: "tap"; x: number; y: number }
  | { kind: "swipe"; x: number; y: number; x2: number; y2: number; duration_ms?: number }
  | { kind: "keyevent"; keycode: string };
export interface DeviceInputResult { serial: string; ok: boolean; action: { [key: string]: Json } }
/** How another device followed an input: it pressed the same button, or waits for the user to press it there. */
export interface MirrorTargetResult { serial: string; status: "sent" | "recorded" | "waiting"; reason: string | null; message: string | null }
/** Mirrors POST /api/v1/devices/{serial}/mirror-input */
export interface MirrorInputResult extends DeviceInputResult { targets: MirrorTargetResult[] }
/** Mirrors GET /api/v1/devices/{serial}/ios-status (UI-UX-05 3-step iOS setup). */
export interface IosDeviceStatus {
  serial: string;
  platform: "ios";
  usb_connected: boolean;
  trusted: boolean;
  model: string | null;
  os_version: string | null;
  go_ios_available: boolean;
  go_ios_path: string | null;
  wintun_available: boolean;
  wintun_path: string | null;
  tunnel_required: boolean;
  tunnel_running: boolean;
  requires_admin_tunnel: boolean;
  admin_command: string | null;
  wda_reachable: boolean;
  wda_url: string;
  wda_port: number;
  ready: boolean;
  error: string | null;
}
/** Mirrors POST /api/v1/devices/{serial}/ios-wda/restart */
export interface IosWdaRestartResult {
  serial: string;
  ok: boolean;
  wda_url: string;
  wda_port: number;
  bundle_id: string;
  pid: number | null;
  error: string | null;
}
