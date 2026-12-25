/** 기기 API: 연결 목록, 화면/스트림 URL, 앱 실행·설치, iOS 준비, 원격 입력. */
import type { DeviceAppAction, DeviceAppInstallResult, DeviceInputPayload, DeviceInputResult, DeviceInstallResult, DeviceLaunchResult, DeviceList, DevicePackages, DevicePlatform, DeviceStreamInfo, IosDeviceStatus, IosWdaRestartResult, MirrorInputResult } from "../types";
import { queryString, type ApiClientConstructor } from "./client";

/** adb install can exceed the default 60s request timeout. */
export const INSTALL_APK_TIMEOUT_MS = 330000;

export function withDevicesApi<TBase extends ApiClientConstructor>(Base: TBase) {
  return class DevicesApi extends Base {
    // Live device & app control (Module 1)
    /** Plain call keeps the legacy `/api/v1/devices` URL; `includeProviders` asks for providers/platform/scale/iOS devices. */
    listDevices(signal?: AbortSignal, options: { includeProviders?: boolean; platform?: DevicePlatform } = {}) {
      const query = queryString({ include_providers: options.includeProviders ? "true" : undefined, platform: options.platform });
      return this.request<DeviceList>(`/api/v1/devices${query}`, { signal });
    }
    deviceScreenUrl(
      serial: string,
      bust?: string | number,
      options?: { maxWidth?: number; format?: "png" | "jpeg" | "webp"; quality?: number; platform?: DevicePlatform },
    ): string {
      const url = new URL(`/api/v1/devices/${encodeURIComponent(serial)}/screen`, this.origin);
      if (options?.platform) url.searchParams.set("platform", options.platform);
      if (options?.maxWidth !== undefined) {
        const clampedWidth = Math.min(2160, Math.max(64, Math.round(options.maxWidth)));
        url.searchParams.set("max_width", String(clampedWidth));
      }
      if (options?.format) url.searchParams.set("format", options.format);
      if (options?.quality !== undefined) {
        const clampedQuality = Math.min(95, Math.max(30, Math.round(options.quality)));
        url.searchParams.set("quality", String(clampedQuality));
      }
      if (bust !== undefined && bust !== "") url.searchParams.set("t", String(bust));
      return url.href;
    }
    getDeviceStreamInfo(serial: string, platform?: DevicePlatform, signal?: AbortSignal) {
      const query = queryString({ platform });
      return this.request<DeviceStreamInfo>(`/api/v1/devices/${encodeURIComponent(serial)}/stream-info${query}`, { signal });
    }
    deviceStreamWsUrl(): string {
      const url = new URL("/api/v1/devices/ws/stream", this.origin);
      url.protocol = url.protocol === "https:" ? "wss:" : "ws:";
      return url.href;
    }
    listDevicePackages(serial: string, signal?: AbortSignal) { return this.request<DevicePackages>(`/api/v1/devices/${encodeURIComponent(serial)}/packages`, { signal }); }
    launchDeviceApp(serial: string, package_name: string, action: DeviceAppAction, component?: string | null, signal?: AbortSignal) {
      return this.request<DeviceLaunchResult>(`/api/v1/devices/${encodeURIComponent(serial)}/launch`, { method: "POST", body: component ? { package_name, action, component } : { package_name, action }, signal, expectedStatus: 200 });
    }
    installDeviceApk(serial: string, apk_path: string, signal?: AbortSignal) { return this.request<DeviceInstallResult>(`/api/v1/devices/${encodeURIComponent(serial)}/install-apk`, { method: "POST", body: { apk_path }, signal, expectedStatus: 200, timeoutMs: INSTALL_APK_TIMEOUT_MS }); }
    /** Platform-neutral installer (.apk / .ipa). `platform` is only sent when given so the backend keeps its default resolution. */
    installDeviceApp(serial: string, artifactPath: string, platform?: DevicePlatform | null, signal?: AbortSignal) {
      return this.request<DeviceAppInstallResult>(`/api/v1/devices/${encodeURIComponent(serial)}/install-app`, { method: "POST", body: platform ? { artifact_path: artifactPath, platform } : { artifact_path: artifactPath }, signal, expectedStatus: 200, timeoutMs: INSTALL_APK_TIMEOUT_MS });
    }
    /** UI-UX-05: USB/trust → Wintun tunnel → WDA readiness for one iOS device. */
    getIosDeviceStatus(serial: string, signal?: AbortSignal) { return this.request<IosDeviceStatus>(`/api/v1/devices/${encodeURIComponent(serial)}/ios-status`, { signal }); }
    restartIosWda(serial: string, bundleId?: string, signal?: AbortSignal) {
      return this.request<IosWdaRestartResult>(`/api/v1/devices/${encodeURIComponent(serial)}/ios-wda/restart`, { method: "POST", body: bundleId ? { bundle_id: bundleId } : {}, signal, expectedStatus: 200 });
    }
    /** Press here and press the same button on every target device. */
    mirrorDeviceInput(serial: string, targets: string[], payload: DeviceInputPayload, signal?: AbortSignal) {
      return this.request<MirrorInputResult>(`/api/v1/devices/${encodeURIComponent(serial)}/mirror-input`, { method: "POST", body: { ...payload, targets }, signal, expectedStatus: 200 });
    }
    sendDeviceInput(serial: string, payload: DeviceInputPayload, signal?: AbortSignal) { return this.request<DeviceInputResult>(`/api/v1/devices/${encodeURIComponent(serial)}/input`, { method: "POST", body: payload, signal, expectedStatus: 200 }); }
  };
}
