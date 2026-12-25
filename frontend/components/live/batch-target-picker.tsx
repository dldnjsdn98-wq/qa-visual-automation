"use client";
/** 배치 대상 기기 선택: 빠른 선택 버튼 + 기기별 체크박스. 기기가 2대 이상일 때만 표시됩니다. */
import type { DeviceInfo } from "../../lib/types";
import { deviceDisplayName, devicePlatform } from "./batch-job-helpers";

export interface BatchTargetPickerProps {
  devices: DeviceInfo[];
  selectedSerials: ReadonlySet<string>;
  /** Device focused on the live canvas ("현재 기기만"). */
  selectedSerial: string;
  /** Devices that already run a batch job; they cannot be toggled. */
  busySerials: ReadonlySet<string>;
  disabled: boolean;
  /** Text for the app that will open on a device; `null` hides the line. */
  appLabel: (device: DeviceInfo) => string | null;
  onSelectionChange: (serials: string[]) => void;
}

export function BatchTargetPicker({ devices, selectedSerials, selectedSerial, busySerials, disabled, appLabel, onSelectionChange }: BatchTargetPickerProps) {
  function toggle(serial: string, checked: boolean) {
    const others = [...selectedSerials].filter(s => s !== serial);
    onSelectionChange(checked ? [...others, serial] : others);
  }

  return (
    <fieldset className="multi-device-picker" disabled={disabled}>
      <legend>대상 기기 선택 ({devices.filter(d => selectedSerials.has(d.serial)).length}/{devices.length}대)</legend>
      <div className="multi-device-quick-actions">
        <button type="button" onClick={() => onSelectionChange(devices.map(d => d.serial))}>
          전체 기기
        </button>
        <button type="button" onClick={() => onSelectionChange(devices.filter(d => (d.platform ?? "android") === "android").map(d => d.serial))}>
          AOS만
        </button>
        <button type="button" onClick={() => onSelectionChange(devices.filter(d => d.platform === "ios").map(d => d.serial))}>
          iOS만
        </button>
        {selectedSerial && (
          <button type="button" onClick={() => onSelectionChange([selectedSerial])}>
            현재 기기만
          </button>
        )}
      </div>
      <ul className="multi-device-list" aria-label="멀티 기기 대상 목록">
        {devices.map(dev => {
          const devPlatform = devicePlatform(dev);
          const isBusy = busySerials.has(dev.serial);
          const app = appLabel(dev);
          return (
            <li key={dev.serial} className={`multi-device-item ${selectedSerials.has(dev.serial) ? "is-selected" : ""}`}>
              <label className="check">
                <input
                  type="checkbox"
                  checked={selectedSerials.has(dev.serial)}
                  disabled={isBusy}
                  onChange={e => toggle(dev.serial, e.target.checked)}
                />
                <span className={`live-platform-badge ${devPlatform === "ios" ? "ios" : "aos"}`}>
                  {devPlatform === "ios" ? "iOS" : "AOS"}
                </span>
                <span className="multi-device-name">{deviceDisplayName(dev, dev.serial)}</span>
                {isBusy && <span className="status-badge processing-running">실행 중</span>}
              </label>
              {app && <small className="multi-device-pkg">앱: {app}</small>}
            </li>
          );
        })}
      </ul>
    </fieldset>
  );
}
