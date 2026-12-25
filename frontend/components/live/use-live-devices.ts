"use client";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { api, getDesktopBridge, type QaDesktopBridge } from "../../lib/api";
import type {
  DeviceInfo,
  DeviceList,
  DevicePackages,
  DevicePlatform,
  IosDeviceStatus,
  Project,
  ProjectProfile,
} from "../../lib/types";
import { resolveProfileAppTarget } from "../project-profile-panel";
import { DEFAULT_DEMO_APK_PATH } from "./live-helpers";

/** UI-UX-05: iOS readiness is re-checked at this interval until the device reports `ready`. */
export const IOS_STATUS_POLL_MS = 3000;

/**
 * Profile installer path for the device platform: a path with a known installer extension is only
 * offered to the matching platform (`.apk` -> Android, `.ipa` -> iOS); other paths are platform-neutral.
 */
export function installerPathForPlatform(path: string, platform: DevicePlatform): string {
  const lower = path.trim().toLowerCase();
  if (lower.endsWith(".apk")) return platform === "android" ? path.trim() : "";
  if (lower.endsWith(".ipa")) return platform === "ios" ? path.trim() : "";
  return path.trim();
}

export interface UseLiveDevicesOptions {
  project?: Project | null;
  projectId: string;
  setBusyAction: (label: string | null) => void;
  setError: (err: unknown) => void;
  setNotice: (msg: string | null) => void;
  onProfileOcrLanguage: (lang: string) => void;
  onRefreshFrame: () => void;
  onResetScreenError: () => void;
}

export function useLiveDevices({
  project,
  projectId,
  setBusyAction,
  setError,
  setNotice,
  onProfileOcrLanguage,
  onRefreshFrame,
  onResetScreenError,
}: UseLiveDevicesOptions) {
  const [deviceData, setDeviceData] = useState<DeviceList | null>(null);
  const [devicesLoading, setDevicesLoading] = useState(true);
  const [selectedSerial, setSelectedSerial] = useState("");
  const [packagesData, setPackagesData] = useState<DevicePackages | null>(null);
  const [packagesLoading, setPackagesLoading] = useState(false);
  const [packageName, setPackageName] = useState("");
  /** The user typed the app name, so a scenario's own app must not replace it. */
  const [packageEdited, setPackageEdited] = useState(false);
  const packagesSerialRef = useRef("");
  const [apkPath, setApkPath] = useState(() => (project ? "" : DEFAULT_DEMO_APK_PATH));
  const autoPackageRef = useRef("");
  const profilePackageRef = useRef("");
  const autoApkRef = useRef("");
  const profileFilledPackageRef = useRef("");
  const [profile, setProfile] = useState<ProjectProfile | null>(null);

  const [desktopBridge, setDesktopBridge] = useState<QaDesktopBridge | undefined>(undefined);
  useEffect(() => { setDesktopBridge(getDesktopBridge()); }, []);

  const onProfileOcrRef = useRef(onProfileOcrLanguage);
  const onRefreshFrameRef = useRef(onRefreshFrame);
  const onResetScreenErrorRef = useRef(onResetScreenError);
  useEffect(() => {
    onProfileOcrRef.current = onProfileOcrLanguage;
    onRefreshFrameRef.current = onRefreshFrame;
    onResetScreenErrorRef.current = onResetScreenError;
  });

  const loadDevices = useCallback(async () => {
    setDevicesLoading(true);
    try {
      const data = await api.listDevices(undefined, { includeProviders: true });
      setDeviceData(data);
      setSelectedSerial(prev => {
        if (prev && data.devices.some(d => d.serial === prev)) return prev;
        const ready = data.devices.find(d => d.state === "device") || data.devices[0];
        return ready ? ready.serial : "";
      });
    } catch (err) {
      setError(err);
    } finally {
      setDevicesLoading(false);
    }
  }, [setError]);

  const loadPackages = useCallback(async (serial: string) => {
    if (!serial) {
      setPackagesData(null);
      return;
    }
    setPackagesLoading(true);
    try {
      const data = await api.listDevicePackages(serial);
      setPackagesData(data);
      const sameDevice = packagesSerialRef.current === serial;
      packagesSerialRef.current = serial;
      if (!sameDevice) setPackageEdited(false);
      setPackageName(prev => {
        // Another device may not have this app: launching it there would only fail.
        if (prev && (sameDevice || prev === profilePackageRef.current || data.packages.includes(prev))) return prev;
        if (projectId) {
          const guess = profilePackageRef.current || data.foreground_package || "";
          autoPackageRef.current = guess;
          return guess;
        }
        if (data.packages.includes("com.qavisual.startapquest")) return "com.qavisual.startapquest";
        // Never guess from the installed list: on a personal device that opens an unrelated app.
        return data.foreground_package || "";
      });
    } catch (err) {
      setError(err);
    } finally {
      setPackagesLoading(false);
    }
  }, [projectId, setError]);

  // Project profile is loaded once per project; app target defaults are applied per device platform below.
  useEffect(() => {
    setProfile(null);
    profileFilledPackageRef.current = "";
    autoApkRef.current = "";
    if (!projectId) return;
    const controller = new AbortController();
    api.getProjectProfile(projectId, controller.signal)
      .then(loaded => {
        if (controller.signal.aborted) return;
        setProfile(loaded);
        onProfileOcrRef.current(resolveProfileAppTarget(loaded).ocrLanguage);
      })
      .catch(() => {
        if (!controller.signal.aborted) onProfileOcrRef.current("ko");
      });
    return () => controller.abort();
  }, [projectId]);

  /** Chosen by the user or the project profile. */
  const packageLocked = Boolean(packageName) && (packageEdited || packageName === profilePackageRef.current);

  /** App a new recording belongs to: the one on screen now, unless the user or the project chose one. */
  async function appToRecord(): Promise<string> {
    if (packageLocked || activePlatform !== "android") return packageName;
    try {
      const { packages, foreground_package: onScreen } = await api.listDevicePackages(selectedSerial);
      // The home screen and system windows are not in the installed list.
      if (!onScreen || !packages.includes(onScreen)) return packageName;
      setPackageName(onScreen);
      return onScreen;
    } catch {
      return packageName;
    }
  }

  useEffect(() => {
    void loadDevices();
  }, [loadDevices]);

  useEffect(() => {
    if (!selectedSerial) return;
    void loadPackages(selectedSerial);
    onRefreshFrameRef.current();
    onResetScreenErrorRef.current();
  }, [selectedSerial, loadPackages]);

  const selectedDevice: DeviceInfo | undefined = useMemo(
    () => deviceData?.devices.find(d => d.serial === selectedSerial),
    [deviceData, selectedSerial],
  );

  /** Devices without a reported platform are legacy adb (Android) devices. */
  const activePlatform: DevicePlatform = selectedDevice?.platform ?? "android";

  // UI-UX-05 iOS 3-step readiness (USB/trust -> Wintun tunnel -> WDA).
  const iosSerial = selectedDevice?.platform === "ios" && selectedSerial ? selectedSerial : "";
  const [iosStatus, setIosStatus] = useState<IosDeviceStatus | null>(null);
  const [iosStatusLoading, setIosStatusLoading] = useState(false);
  const [iosStatusError, setIosStatusError] = useState<string | null>(null);
  const iosSerialRef = useRef("");
  const iosAbortRef = useRef<AbortController | null>(null);

  const refreshIosStatus = useCallback(async (serial: string, mode: "manual" | "poll" = "manual") => {
    if (!serial || typeof api.getIosDeviceStatus !== "function") return;
    if (mode === "poll" && iosAbortRef.current) return;
    iosAbortRef.current?.abort();
    const controller = new AbortController();
    iosAbortRef.current = controller;
    if (mode === "manual") setIosStatusLoading(true);
    try {
      const status = await api.getIosDeviceStatus(serial, controller.signal);
      if (controller.signal.aborted || iosSerialRef.current !== serial) return;
      setIosStatus(status);
      setIosStatusError(null);
    } catch (err) {
      if (controller.signal.aborted || iosSerialRef.current !== serial) return;
      setIosStatusError(err instanceof Error ? err.message : String(err));
    } finally {
      if (iosAbortRef.current === controller) {
        iosAbortRef.current = null;
        setIosStatusLoading(false);
      }
    }
  }, []);

  useEffect(() => {
    iosSerialRef.current = iosSerial;
    iosAbortRef.current?.abort();
    iosAbortRef.current = null;
    setIosStatus(null);
    setIosStatusError(null);
    setIosStatusLoading(false);
    if (!iosSerial) return;
    void refreshIosStatus(iosSerial);
    return () => {
      iosAbortRef.current?.abort();
      iosAbortRef.current = null;
    };
  }, [iosSerial, refreshIosStatus]);

  const iosReady = Boolean(iosStatus?.ready);
  const iosPollingActive = iosSerial !== "" && !iosReady;
  useEffect(() => {
    if (!iosSerial || iosReady) return;
    const timer = window.setInterval(() => { void refreshIosStatus(iosSerial, "poll"); }, IOS_STATUS_POLL_MS);
    return () => window.clearInterval(timer);
  }, [iosSerial, iosReady, refreshIosStatus]);

  // Profile -> package / bundle ID and installer path for the active device platform.
  useEffect(() => {
    if (!profile) return;
    const target = resolveProfileAppTarget(profile, activePlatform);
    profilePackageRef.current = target.packageOrBundleId;
    const next = target.packageOrBundleId;
    const autoSnap = autoPackageRef.current;
    const filledSnap = profileFilledPackageRef.current;
    if (next) {
      autoPackageRef.current = next;
      profileFilledPackageRef.current = next;
      setPackageName(prev => (!prev || prev === autoSnap ? next : prev));
    } else {
      if (autoSnap === filledSnap) autoPackageRef.current = "";
      profileFilledPackageRef.current = "";
      setPackageName(prev => (prev && filledSnap && prev === filledSnap && prev === autoSnap ? "" : prev));
    }
    const artifact = installerPathForPlatform(target.artifactPath, activePlatform);
    const apkSnap = autoApkRef.current;
    autoApkRef.current = artifact;
    setApkPath(prev => (!prev || prev === apkSnap ? artifact : prev));
  }, [profile, activePlatform]);

  // In standalone / legacy mode without a project profile, never leave the Android default .apk path inside an iOS .ipa box.
  useEffect(() => {
    if (profile) return;
    if (activePlatform === "ios") {
      setApkPath(prev => (prev === DEFAULT_DEMO_APK_PATH ? "" : prev));
    } else if (!projectId) {
      setApkPath(prev => (prev === "" ? DEFAULT_DEMO_APK_PATH : prev));
    }
  }, [profile, projectId, activePlatform]);

  async function handleAppAction(action: "start" | "stop") {
    if (!selectedSerial || !packageName.trim()) {
      setError(new Error("기기와 대상 패키지 이름을 선택해 주세요."));
      return;
    }
    setBusyAction(action === "start" ? "앱 시작 중…" : "앱 종료 중…");
    setError(null);
    setNotice(null);
    try {
      await api.launchDeviceApp(selectedSerial, packageName.trim(), action);
      setNotice(action === "start" ? `${packageName.trim()} 앱을 시작했습니다.` : `${packageName.trim()} 앱을 종료했습니다.`);
      window.setTimeout(() => {
        onRefreshFrameRef.current();
        void loadPackages(selectedSerial);
      }, 600);
    } catch (err) {
      setError(err);
    } finally {
      setBusyAction(null);
    }
  }

  async function handleInstallApk() {
    const isIos = selectedDevice?.platform === "ios";
    const kind = isIos ? "IPA" : "APK";
    if (!selectedSerial || !apkPath.trim()) {
      setError(new Error(`기기와 ${kind} 경로를 입력해 주세요.`));
      return;
    }
    const serial = selectedSerial;
    setBusyAction(`${kind} 설치 중…`);
    setError(null);
    setNotice(null);
    try {
      if (isIos) {
        const res = await api.installDeviceApp(serial, apkPath.trim(), "ios");
        setNotice(`IPA 설치 완료: ${res.artifact_path ?? apkPath.trim()}`);
      } else {
        const res = await api.installDeviceApk(serial, apkPath.trim());
        setNotice(`APK 설치 완료: ${res.apk_path}`);
      }
      await loadPackages(serial);
    } catch (err) {
      setError(err);
    } finally {
      setBusyAction(null);
    }
  }

  async function handleRestartIosWda() {
    const serial = iosSerial;
    if (!serial) return;
    setBusyAction("iOS WDA 재기동 중…");
    setError(null);
    setNotice(null);
    try {
      const res = await api.restartIosWda(serial);
      if (res.ok) setNotice(`WDA 재기동 요청 완료: ${res.wda_url}${res.pid !== null ? ` (pid ${res.pid})` : ""}`);
      else setError(new Error(`WDA 재기동 실패: ${res.error || "알 수 없는 오류"}`));
    } catch (err) {
      setError(err);
    } finally {
      setBusyAction(null);
    }
    if (iosSerialRef.current !== serial) return;
    await refreshIosStatus(serial);
    onRefreshFrameRef.current();
  }

  const selectInstallerFile = desktopBridge?.selectInstallerFile;
  async function handlePickInstallerFile() {
    if (!desktopBridge || !selectInstallerFile) return;
    try {
      const selected = await selectInstallerFile.call(desktopBridge);
      if (selected) setApkPath(selected);
    } catch (err) {
      setError(err);
    }
  }

  return {
    deviceData,
    devicesLoading,
    selectedSerial,
    setSelectedSerial,
    selectedDevice,
    activePlatform,
    packagesData,
    packagesLoading,
    packageName,
    editPackageName: (name: string) => {
      setPackageEdited(true);
      setPackageName(name);
    },
    packageLocked,
    appToRecord,
    profile,
    apkPath,
    setApkPath,
    iosSerial,
    iosStatus,
    iosStatusLoading,
    iosStatusError,
    iosPollingActive,
    selectInstallerFile,
    loadDevices,
    loadPackages,
    refreshIosStatus,
    handleAppAction,
    handleInstallApk,
    handleRestartIosWda,
    handlePickInstallerFile,
  };
}
