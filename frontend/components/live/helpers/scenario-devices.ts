/** 기기 여러 대에서 함께 녹화한 시나리오: 최상위는 주 기기, `variants`는 다른 기기의 화면·좌표·앱입니다. */
import { parse } from "yaml";
import type { DevicePlatform, ScenarioDevice, ScenarioFormat, ScenarioListItem } from "../../../lib/types";

export interface DeviceTraits {
  platform: DevicePlatform;
  screenSize: { width: number; height: number } | null;
}

/** Index of the version a run on this device uses (0 = main device). Same rule as the backend's `ScenarioSpec.for_device`. */
export function versionIndexFor(versions: readonly ScenarioDevice[], device: DeviceTraits): number {
  const all = versions.map((version, index) => ({ version, index }));
  const samePlatform = all.filter(v => v.version.platform === device.platform);
  const choices = samePlatform.length > 0 ? samePlatform : all;
  const size = device.screenSize;
  if (!size || choices.length === 1) return choices[0]?.index ?? 0;
  const distance = ({ version: { screen_size: ref } }: (typeof choices)[number]): [number, number] => {
    if (!ref) return [Infinity, Infinity];
    const shape = Math.abs(Math.log((size.width / size.height) / (ref.width / ref.height)));
    return [Math.round(shape * 100) / 100, Math.abs(Math.log((size.width * size.height) / (ref.width * ref.height)))];
  };
  return choices.reduce((best, item) => {
    const [a, b] = [distance(item), distance(best)];
    return a[0] < b[0] || (a[0] === b[0] && a[1] < b[1]) ? item : best;
  }).index;
}

/** App the scenario was recorded in on this kind of device. */
export function recordedAppFor(scenario: Pick<ScenarioListItem, "app_id" | "devices"> | undefined, platform: DevicePlatform): string | null {
  const version = scenario?.devices?.find(d => d.platform === platform);
  return (version ?? scenario)?.app_id ?? null;
}

const isRecord = (value: unknown): value is Record<string, unknown> => !!value && typeof value === "object" && !Array.isArray(value);

function readVersion(raw: Record<string, unknown>): ScenarioDevice {
  const size = isRecord(raw.reference_resolution) ? raw.reference_resolution : {};
  return {
    platform: raw.platform === "android" || raw.platform === "ios" ? raw.platform : null,
    app_id: typeof raw.app_id === "string" ? raw.app_id : null,
    screen_size: typeof size.width === "number" && typeof size.height === "number" ? { width: size.width, height: size.height } : null,
  };
}

/** Every device version in a scenario document; `null` when it has only one (or cannot be read). */
function readVersions(content: string, format: ScenarioFormat): Record<string, unknown>[] | null {
  if (!content.includes("variants")) return null;
  try {
    const doc: unknown = format === "json" ? JSON.parse(content) : parse(content);
    if (!isRecord(doc) || !Array.isArray(doc.variants)) return null;
    const variants = doc.variants.filter(isRecord);
    return variants.length > 0 ? [doc, ...variants] : null;
  } catch {
    return null;
  }
}

/** The part of a scenario that a device uses, as JSON; `null` when the scenario has one version for all devices. */
export function scenarioVersionJson(content: string, format: ScenarioFormat, device: DeviceTraits): string | null {
  const versions = readVersions(content, format);
  if (!versions) return null;
  const { variants: _others, ...version } = versions[versionIndexFor(versions.map(readVersion), device)];
  return JSON.stringify(version);
}

/** Areas are pixels of one screen and are added to the main device's version, so refuse one drawn on another device. */
export function assertMainDevice(content: string, format: ScenarioFormat, device: DeviceTraits): void {
  const versions = readVersions(content, format)?.map(readVersion);
  if (!versions || versionIndexFor(versions, device) === 0) return;
  const main = versions[0];
  const size = main.screen_size ? ` ${main.screen_size.width}×${main.screen_size.height}` : "";
  throw new Error(`이 시나리오는 기기마다 화면이 따로 저장돼 있어요. 비교 영역은 먼저 녹화한 기기(${main.platform === "ios" ? "iOS" : "Android"}${size}) 화면에서 추가해 주세요.`);
}
