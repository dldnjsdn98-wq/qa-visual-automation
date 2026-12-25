"use client";
/**
 * 함께 조작: 한 기기에서 누르면 다른 기기에서도 같은 버튼을 누르게 합니다.
 * 켜짐 여부, 함께 움직일 기기, 버튼을 못 찾아 사용자를 기다리는 기기, 기기별로 열 앱을 관리합니다.
 */
import { useCallback, useEffect, useMemo, useState } from "react";
import { api } from "../../lib/api";
import type { DeviceInfo, MirrorTargetResult, ProjectProfile, RecordingDevice, RecordingListItem } from "../../lib/types";
import { resolveProfileAppTarget } from "../project-profile-panel";
import { devicePlatform } from "./batch-job-helpers";

/** The backend repeats an input on at most this many other devices. */
const MAX_TARGETS = 7;

export interface WaitingDevice {
  serial: string;
  /** What to do on this device, in plain words. */
  message: string;
}

export function deviceShortName(device: DeviceInfo): string {
  return device.model || device.serial;
}

/** Why a device could not follow, as the next thing the user can do. */
export function waitingMessage(reason: string | null): string {
  if (reason === "not_supported") return "이 기기에는 없는 버튼이에요. 화면에서 직접 눌러 주세요.";
  if (reason === "device_error") return "이 기기에 입력을 보내지 못했어요. 연결을 확인하고 직접 눌러 주세요.";
  if (reason === "covered") return "버튼이 다른 창에 가려져 있어요. 이 기기에서 직접 눌러 주세요.";
  if (reason === "ambiguous") return "비슷한 버튼이 여러 개예요. 이 기기에서 직접 눌러 주세요.";
  return "같은 버튼을 찾지 못했어요. 이 기기에서 직접 눌러 주세요.";
}

export function waitingDevices(results: readonly MirrorTargetResult[]): WaitingDevice[] {
  return results.filter(r => r.status === "waiting").map(r => ({ serial: r.serial, message: waitingMessage(r.reason) }));
}

export interface UseMirrorDevicesOptions {
  devices: readonly DeviceInfo[];
  selectedSerial: string;
  profile: ProjectProfile | null;
  recordings: readonly RecordingListItem[];
  /** Devices being recorded now. They stay the group, whatever is connected or on screen. */
  recordedSerials: readonly string[];
}

export function useMirrorDevices({ devices, selectedSerial, profile, recordings, recordedSerials }: UseMirrorDevicesOptions) {
  const [enabled, setEnabled] = useState(false);
  const [waiting, setWaiting] = useState<WaitingDevice[]>([]);
  const [foregroundApps, setForegroundApps] = useState<Record<string, string>>({});
  const [typedApps, setTypedApps] = useState<Record<string, string>>({});
  /** Changes after every input, so the small screens show its result. */
  const [previewTick, setPreviewTick] = useState(() => Date.now());

  const ready = useMemo(() => devices.filter(d => d.state === "device"), [devices]);
  const available = ready.length >= 2 && ready.some(d => d.serial === selectedSerial);
  const recorded = recordedSerials.length > 1 ? recordedSerials.join("|") : "";
  const active = recorded !== "" || (enabled && available);
  const others = useMemo(() => {
    // A recorded device that was unplugged stays listed: its step can still be skipped.
    const group: DeviceInfo[] = recorded
      ? recorded.split("|").map(serial => devices.find(d => d.serial === serial) ?? { serial, state: "offline", model: null })
      : active ? ready : [];
    return group.filter(d => d.serial !== selectedSerial).slice(0, MAX_TARGETS);
  }, [active, recorded, devices, ready, selectedSerial]);

  // The app on screen there is the one being recorded. An iPad does not report it.
  const lookup = others.filter(d => devicePlatform(d) === "android").map(d => d.serial).join("|");
  useEffect(() => {
    if (!lookup) return;
    const controller = new AbortController();
    for (const serial of lookup.split("|")) {
      api.listDevicePackages(serial, controller.signal)
        .then(data => setForegroundApps(prev => ({ ...prev, [serial]: data.packages.includes(data.foreground_package ?? "") ? data.foreground_package! : "" })))
        .catch(() => undefined); // Recording works without it; a run then asks for the app.
    }
    return () => controller.abort();
  }, [lookup]);

  const appFor = useCallback((device: DeviceInfo): string => {
    const typed = typedApps[device.serial];
    if (typed !== undefined) return typed;
    return resolveProfileAppTarget(profile, devicePlatform(device))?.packageOrBundleId?.trim()
      || foregroundApps[device.serial]
      || recordings.find(r => r.serial === device.serial && r.package_name)?.package_name
      || "";
  }, [typedApps, profile, foregroundApps, recordings]);

  const linkedDevices: RecordingDevice[] = others.map(d => ({
    serial: d.serial, platform: devicePlatform(d), package_name: appFor(d).trim() || null,
  }));

  const refreshPreviews = useCallback(() => setPreviewTick(Date.now()), []);

  return {
    available,
    enabled: active,
    setEnabled: (next: boolean) => { setEnabled(next); setWaiting([]); refreshPreviews(); },
    deviceCount: ready.length,
    others,
    linkedDevices,
    appFor,
    setApp: (serial: string, app: string) => setTypedApps(prev => ({ ...prev, [serial]: app })),
    waiting,
    setWaiting,
    previewTick,
    refreshPreviews,
  };
}

export type MirrorState = ReturnType<typeof useMirrorDevices>;
