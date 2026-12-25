"use client";
/** 함께 조작 중인 다른 기기의 작은 화면. 버튼을 못 찾은 기기는 여기서 바로 이어서 누를 수 있습니다. */
import { useEffect } from "react";
import { api } from "../../lib/api";
import { deviceShortName, type MirrorState } from "./use-mirror-devices";

const PREVIEW_REFRESH_MS = 3000;

export interface MirrorPanelProps {
  mirror: MirrorState;
  recording: boolean;
  busy: boolean;
  /** Show this device large, so the user operates it. */
  onOperate: (serial: string) => void;
  /** Leave the open step out on a waiting device (recording only). */
  onSkip: (serial: string) => void;
}

export function MirrorPanel({ mirror, recording, busy, onOperate, onSkip }: MirrorPanelProps) {
  const { others, waiting, previewTick, refreshPreviews } = mirror;

  useEffect(() => {
    const timer = window.setInterval(() => { if (!document.hidden && !busy) refreshPreviews(); }, PREVIEW_REFRESH_MS);
    return () => window.clearInterval(timer);
  }, [busy, refreshPreviews]);

  if (others.length === 0) return null;
  return (
    <ul className="mirror-list" aria-label="함께 움직이는 기기">
      {others.map(device => {
        const name = deviceShortName(device);
        const wait = waiting.find(w => w.serial === device.serial);
        return (
          <li key={device.serial} className={`mirror-item ${wait ? "is-waiting" : ""}`}>
            <img
              src={api.deviceScreenUrl(device.serial, previewTick, { maxWidth: 480, format: "jpeg", quality: 75, platform: device.platform })}
              alt={`${name} 화면`}
            />
            <div className="mirror-item-text">
              <strong>{name}</strong>
              <span role={wait ? "alert" : undefined}>{wait ? wait.message : "함께 움직이고 있어요."}</span>
              <div className="live-inline-row">
                <button type="button" className={wait ? "primary" : undefined} disabled={busy} onClick={() => onOperate(device.serial)}>
                  {wait ? "이 기기에서 누르기" : "이 기기로 조작하기"}
                </button>
                {wait && recording && (
                  <button type="button" disabled={busy} onClick={() => onSkip(device.serial)}>
                    이 기기는 건너뛰기
                  </button>
                )}
              </div>
            </div>
          </li>
        );
      })}
    </ul>
  );
}
