"use client";
import type { DeviceInfo, DeviceList, DevicePackages, IosDeviceStatus, ProviderStatus } from "../../lib/types";
import { Empty, Loading } from "../common";
import { IosSetupGuide } from "./ios-setup-guide";
import { AdvancedOptions } from "./advanced-options";
import { DEFAULT_DEMO_APK_PATH } from "./live-helpers";

export interface DevicePanelProps {
  deviceData: DeviceList | null;
  devicesLoading: boolean;
  selectedSerial: string;
  selectedDevice: DeviceInfo | undefined;
  packagesData: DevicePackages | null;
  packagesLoading: boolean;
  packageName: string;
  apkPath: string;
  busy: boolean;
  onRefreshDevices: () => void;
  onSelectSerial: (serial: string) => void;
  onPackageNameChange: (value: string) => void;
  onAppAction: (action: "start" | "stop") => void;
  onRefreshPackages: () => void;
  onApkPathChange: (value: string) => void;
  onInstallApk: () => void;
  /** Present only when the desktop bridge exposes a native installer file picker. */
  onPickInstallerFile?: () => void;
  /** UI-UX-05 iOS setup guide (all optional; the guide renders only when both handlers are given). */
  iosStatus?: IosDeviceStatus | null;
  iosStatusLoading?: boolean;
  iosStatusError?: string | null;
  iosPollingActive?: boolean;
  onRefreshIosStatus?: () => void;
  onRestartIosWda?: () => void;
}

/** Retina scale suffix (`@2x` / `@3x`) only when the device reports a logical scale above 1. */
export function formatScaleFactor(scale: number | undefined): string | null {
  if (typeof scale !== "number" || !Number.isFinite(scale) || scale <= 1) return null;
  return `@${Number.isInteger(scale) ? scale : Number(scale.toFixed(2))}x`;
}

function providerLabel(provider: ProviderStatus): string {
  const name = provider.platform === "ios" ? "iOS" : "Android";
  if (provider.available) return `${name} · OK${provider.device_count > 0 ? ` (${provider.device_count})` : ""}`;
  return `${name} · ${provider.platform === "ios" ? "미연결" : "미설치"}`;
}

function ProviderChips({ providers }: { providers: ProviderStatus[] | undefined }) {
  if (!providers || providers.length === 0) return null;
  return (
    <ul className="live-provider-chips" aria-label="기기 연결 제공자 상태">
      {providers.map(provider => (
        <li
          key={provider.platform}
          className={`live-provider-chip ${provider.available ? "ok" : "off"}`}
          title={provider.error || provider.binary_path || provider.backend || undefined}
        >
          {providerLabel(provider)}
        </li>
      ))}
    </ul>
  );
}

function deviceOptionLabel(device: DeviceInfo): string {
  const platform = device.platform === "ios" ? "iOS · " : device.platform === "android" ? "AOS · " : "";
  const name = device.model ? `${device.model} (${device.serial})` : device.serial;
  return `${platform}${name} · ${device.state}`;
}

/** Section 1: connected device (Android adb / iOS provider) selection, app control and installer. */
export function DevicePanel({
  deviceData,
  devicesLoading,
  selectedSerial,
  selectedDevice,
  packagesData,
  packagesLoading,
  packageName,
  apkPath,
  busy,
  onRefreshDevices,
  onSelectSerial,
  onPackageNameChange,
  onAppAction,
  onRefreshPackages,
  onApkPathChange,
  onInstallApk,
  onPickInstallerFile,
  iosStatus = null,
  iosStatusLoading = false,
  iosStatusError = null,
  iosPollingActive = false,
  onRefreshIosStatus,
  onRestartIosWda,
}: DevicePanelProps) {
  const devices = deviceData?.devices ?? [];
  const providers = deviceData?.providers;
  const anyProviderAvailable = Boolean(providers?.some(p => p.available));
  // Only lock the panel on missing ADB when no other provider (e.g. iOS) can supply devices.
  const adbLockout = !deviceData?.adb_available && devices.length === 0 && !anyProviderAvailable;
  const isIos = selectedDevice?.platform === "ios";
  const scaleLabel = formatScaleFactor(selectedDevice?.scale_factor);
  const installerLabel = isIos ? "IPA 설치" : "APK 설치";

  return (
    <section className="live-card live-device-bar" aria-label="연결 기기 및 앱 제어">
      <div className="live-card-head">
        <h2>{devices.length > 0 ? "어떤 기기로 할까요?" : "기기를 연결해 주세요"}</h2>
        <div className="live-inline-row">
          <ProviderChips providers={providers} />
          <button type="button" className={devices.length === 0 ? "primary" : undefined} onClick={onRefreshDevices} disabled={devicesLoading || busy}>
            기기 새로고침
          </button>
        </div>
      </div>

      {devicesLoading ? (
        <Loading />
      ) : adbLockout ? (
        <Empty>
          ADB를 찾지 못했습니다. Android Platform-Tools를 설치하거나 <code>QA_ADB_PATH</code>를 설정해 주세요.
          {deviceData?.error ? ` (${deviceData.error})` : ""}
        </Empty>
      ) : devices.length === 0 ? (
        <div className="live-connect-guide">
          <ol>
            <li>휴대폰을 USB 케이블로 PC에 연결해요.</li>
            <li>Android는 휴대폰에 뜨는 <strong>USB 디버깅 허용</strong>을, iPhone은 <strong>이 컴퓨터 신뢰</strong>를 눌러요.</li>
            <li>위의 <strong>기기 새로고침</strong>을 누르면 자동으로 찾아요.</li>
          </ol>
          <p className="muted">
          {deviceData?.adb_available
            ? <>연결된 ADB 기기가 없습니다. USB 디버깅을 켠 Android 기기를 연결한 뒤 &ldquo;기기 새로고침&rdquo;을 눌러 주세요.</>
            : <>연결된 기기가 없습니다. iOS 기기를 연결·신뢰한 뒤 &ldquo;기기 새로고침&rdquo;을 눌러 주세요.</>}
          </p>
        </div>
      ) : (
        <div className="live-device-grid">
          <div className="field">
            <label htmlFor="live-device-select">연결된 기기</label>
            <select
              id="live-device-select"
              value={selectedSerial}
              onChange={e => onSelectSerial(e.target.value)}
            >
              {devices.map(device => (
                <option key={device.serial} value={device.serial}>
                  {deviceOptionLabel(device)}
                </option>
              ))}
            </select>
            {selectedDevice && (
              <small className="live-device-meta">
                {selectedDevice.platform && (
                  <span className={`live-platform-badge ${isIos ? "ios" : "aos"}`}>{isIos ? "iOS" : "AOS"}</span>
                )}
                {scaleLabel && (
                  <span className="live-scale-chip" title="물리 픽셀(px) ↔ 논리 포인트(pt) 배율">
                    {scaleLabel} · px ↔ pt
                  </span>
                )}
                {selectedDevice.os_version && <span>{isIos ? "iOS" : "Android"} {selectedDevice.os_version}</span>}
                <span>
                  상태: <strong>{selectedDevice.state}</strong> · 현재 실행 앱:{" "}
                  <code>{packagesData?.foreground_package || (packagesLoading ? "조회 중…" : "확인 불가")}</code>
                </span>
              </small>
            )}
          </div>

          <div className="field">
            <label htmlFor="live-package-select">{isIos ? "Bundle ID / 대상 앱" : "설치된 앱 / 대상 패키지"}</label>
            <div className="live-inline-row">
              <input
                id="live-package-select"
                list="live-installed-packages"
                value={packageName}
                onChange={e => onPackageNameChange(e.target.value)}
                placeholder={isIos ? "com.company.Game" : "com.qavisual.startapquest"}
              />
              <datalist id="live-installed-packages">
                {(packagesData?.packages || []).map(pkg => (
                  <option key={pkg} value={pkg} />
                ))}
              </datalist>
              <button type="button" className="primary" onClick={() => onAppAction("start")} disabled={!selectedSerial || !packageName.trim() || busy}>
                앱 시작
              </button>
              <button type="button" onClick={() => onAppAction("stop")} disabled={!selectedSerial || !packageName.trim() || busy}>
                앱 종료
              </button>
              <button type="button" onClick={onRefreshPackages} disabled={!selectedSerial || packagesLoading}>
                앱 목록 ({packagesData?.packages.length ?? 0})
              </button>
            </div>
          </div>

          <div className="live-span-2">
            <AdvancedOptions title={`새 앱 설치 (${isIos ? "IPA" : "APK"})`} summary={[]}>
              <div className="field">
                <label htmlFor="live-apk-path">
                  {isIos ? "IPA 설치 경로 (.ipa)" : "APK 설치 경로 (demo_game/ 또는 storage/ 내 .apk)"}
                </label>
                <div className="live-inline-row">
                  <input
                    id="live-apk-path"
                    value={apkPath}
                    onChange={e => onApkPathChange(e.target.value)}
                    placeholder={isIos ? "storage/builds/Game.ipa" : DEFAULT_DEMO_APK_PATH}
                  />
                  {onPickInstallerFile && (
                    <button type="button" onClick={onPickInstallerFile} disabled={busy}>
                      파일 선택
                    </button>
                  )}
                  <button type="button" onClick={onInstallApk} disabled={!selectedSerial || !apkPath.trim() || busy}>
                    {installerLabel}
                  </button>
                </div>
              </div>
            </AdvancedOptions>
          </div>

          {isIos && selectedSerial !== "" && onRefreshIosStatus && onRestartIosWda && (
            <div className="live-span-2">
              <IosSetupGuide
                serial={selectedSerial}
                status={iosStatus}
                loading={iosStatusLoading}
                error={iosStatusError}
                busy={busy}
                pollingActive={iosPollingActive}
                onRefresh={onRefreshIosStatus}
                onRestartWda={onRestartIosWda}
              />
            </div>
          )}
        </div>
      )}
    </section>
  );
}
