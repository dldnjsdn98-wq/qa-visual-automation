"use client";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { api } from "../../lib/api";
import { isQaJobTerminal, qaJobProgressPercent, qaJobStatusLabel } from "../../lib/qa-job-events";
import type { DeviceInfo, DevicePlatform, QaBatchJob } from "../../lib/types";
import { Empty } from "../common";
import { qaJobTone } from "./batch-job-helpers";
import { LiveStreamCanvas } from "./live-stream-canvas";
import { useDeviceStreamHub, type StreamSubscriptionSpec } from "./use-device-stream-hub";

/** Delay between consecutive tile refreshes during a wall sweep so USB/ADB captures do not spike at once. */
export const WALL_STAGGER_MS = 180;
export const WALL_THUMBNAIL_MAX_WIDTH = 480;
export const WALL_THUMBNAIL_QUALITY = 75;

export type WallColumnsMode = "auto" | "2" | "3" | "4";

export interface DeviceScreenWallProps {
  devices: DeviceInfo[];
  selectedSerial: string;
  activeJobs?: readonly QaBatchJob[];
  onFocusDevice: (serial: string) => void;
  /** Optional 1-click focus that keeps real-time stream active when clicking a live tile. */
  onFocusLiveStream?: (serial: string) => void;
  onSwitchToSingle: () => void;
  onRefreshDevices?: () => void;
}

function deviceTitle(device: DeviceInfo): string {
  return device.model ? `${device.model} (${device.serial})` : device.serial;
}

function deviceResolutionText(device: DeviceInfo): string | null {
  const size = device.screen_size;
  if (!size || size.width <= 0 || size.height <= 0) return null;
  return `${size.width}×${size.height}`;
}

/**
 * Multi-Device Live Wall: renders lightweight JPEG thumbnails (`max_width=480`) for every connected
 * Android / iOS device simultaneously with staggered auto-refresh, per-tile error isolation,
 * active batch status overlays, and 1-click drill-down to the single-device ROI/control canvas.
 */
export function DeviceScreenWall({
  devices,
  selectedSerial,
  activeJobs = [],
  onFocusDevice,
  onFocusLiveStream,
  onSwitchToSingle,
  onRefreshDevices,
}: DeviceScreenWallProps) {
  const [autoRefreshMs, setAutoRefreshMs] = useState<number>(3000);
  const [streamEnabled, setStreamEnabled] = useState<boolean>(true);
  const [columns, setColumns] = useState<WallColumnsMode>("auto");
  const [ticksBySerial, setTicksBySerial] = useState<Record<string, number>>({});
  const [failedSerials, setFailedSerials] = useState<ReadonlySet<string>>(() => new Set());
  const staggerTimersRef = useRef<Set<ReturnType<typeof setTimeout>>>(new Set());
  const baseTickRef = useRef<number>(Date.now());
  const devicesRef = useRef<DeviceInfo[]>(devices);
  devicesRef.current = devices;
  const devicesKey = useMemo(() => devices.map(d => d.serial).join("|"), [devices]);

  const streamSubs = useMemo<StreamSubscriptionSpec[]>(
    () => devices.map(d => ({ serial: d.serial, platform: d.platform, profile: "wall" as const })),
    [devices],
  );
  const streamHub = useDeviceStreamHub(streamSubs, streamEnabled && devices.length > 0);
  const streamStatesRef = useRef(streamHub.states);
  streamStatesRef.current = streamHub.states;

  const activeJobBySerial = useMemo(() => {
    const map = new Map<string, QaBatchJob>();
    for (const job of activeJobs) {
      if (!isQaJobTerminal(job)) map.set(job.serial, job);
    }
    return map;
  }, [activeJobs]);

  const clearStaggerTimers = useCallback(() => {
    for (const t of staggerTimersRef.current) clearTimeout(t);
    staggerTimersRef.current.clear();
  }, []);

  useEffect(() => clearStaggerTimers, [clearStaggerTimers]);

  // Prune per-serial state for disconnected devices (L10).
  useEffect(() => {
    const known = new Set(devicesRef.current.map(d => d.serial));
    setTicksBySerial(prev => {
      const entries = Object.entries(prev).filter(([serial]) => known.has(serial));
      return entries.length === Object.keys(prev).length ? prev : Object.fromEntries(entries);
    });
    setFailedSerials(prev => {
      const next = new Set([...prev].filter(serial => known.has(serial)));
      return next.size === prev.size ? prev : next;
    });
  }, [devicesKey]);

  const refreshOne = useCallback((serial: string) => {
    setFailedSerials(prev => {
      if (!prev.has(serial)) return prev;
      const next = new Set(prev);
      next.delete(serial);
      return next;
    });
    setTicksBySerial(prev => ({ ...prev, [serial]: Date.now() }));
  }, []);

  const runSweep = useCallback((options: { restart: boolean; budgetMs?: number }) => {
    // Only sweep devices not currently driven by a live WS stream.
    const list = devicesRef.current.filter(d => streamStatesRef.current[d.serial]?.phase !== "live");
    if (list.length === 0) return;
    if (!options.restart && staggerTimersRef.current.size > 0) return;
    if (options.restart) clearStaggerTimers();
    const stepMs = options.budgetMs && options.budgetMs > 0
      ? Math.min(WALL_STAGGER_MS, Math.max(20, Math.floor(options.budgetMs / list.length)))
      : WALL_STAGGER_MS;
    const sweepBase = Date.now();
    list.forEach((dev, index) => {
      const apply = () => {
        setFailedSerials(prev => {
          if (!prev.has(dev.serial)) return prev;
          const next = new Set(prev);
          next.delete(dev.serial);
          return next;
        });
        setTicksBySerial(prev => ({ ...prev, [dev.serial]: sweepBase + index }));
      };
      if (index === 0) {
        apply();
      } else {
        const timer = setTimeout(() => {
          staggerTimersRef.current.delete(timer);
          apply();
        }, index * stepMs);
        staggerTimersRef.current.add(timer);
      }
    });
  }, [clearStaggerTimers]);

  const triggerManualRefresh = useCallback(() => {
    runSweep({ restart: true });
  }, [runSweep]);

  useEffect(() => {
    if (autoRefreshMs <= 0 || !devicesKey) return;
    const interval = setInterval(() => {
      if (typeof document !== "undefined" && document.hidden) return;
      runSweep({ restart: false, budgetMs: autoRefreshMs });
    }, autoRefreshMs);
    const onVisibility = () => {
      if (typeof document !== "undefined" && !document.hidden) {
        runSweep({ restart: true, budgetMs: autoRefreshMs });
      }
    };
    if (typeof document !== "undefined") {
      document.addEventListener("visibilitychange", onVisibility);
    }
    return () => {
      clearInterval(interval);
      if (typeof document !== "undefined") {
        document.removeEventListener("visibilitychange", onVisibility);
      }
      clearStaggerTimers();
    };
  }, [autoRefreshMs, devicesKey, runSweep, clearStaggerTimers]);

  const markFailed = useCallback((serial: string) => {
    setFailedSerials(prev => (prev.has(serial) ? prev : new Set(prev).add(serial)));
  }, []);

  const markLoaded = useCallback((serial: string) => {
    setFailedSerials(prev => {
      if (!prev.has(serial)) return prev;
      const next = new Set(prev);
      next.delete(serial);
      return next;
    });
  }, []);

  const gridClass = columns === "auto" ? "wall-grid" : `wall-grid wall-grid-cols-${columns}`;

  return (
    <section className="live-card device-screen-wall" aria-label="멀티 기기 라이브 월">
      <div className="live-card-head">
        <div>
          <h2>멀티 기기 라이브 월 ({devices.length}대 동시 보기)</h2>
          <small>경량 썸네일(JPEG · {WALL_THUMBNAIL_MAX_WIDTH}px)로 모든 연결 기기를 실시간 모니터링합니다. 타일을 누르면 ROI·조작 화면으로 확대됩니다.</small>
        </div>
        <div className="wall-toolbar">
          <button
            type="button"
            className="wall-stream-toggle"
            aria-pressed={streamEnabled}
            onClick={() => setStreamEnabled(prev => !prev)}
          >
            {streamEnabled ? "● 실시간 스트림 (WS)" : "스냅샷 모드"}
          </button>
          <label className="wall-toolbar-select">
            <span>자동 갱신</span>
            <select
              aria-label="월 자동 갱신 주기"
              value={String(autoRefreshMs)}
              onChange={e => setAutoRefreshMs(Number(e.target.value))}
            >
              <option value="0">수동</option>
              <option value="2000">2초</option>
              <option value="3000">3초</option>
              <option value="5000">5초</option>
              <option value="10000">10초</option>
            </select>
          </label>
          <label className="wall-toolbar-select">
            <span>열 수</span>
            <select
              aria-label="월 그리드 열 수"
              value={columns}
              onChange={e => setColumns(e.target.value as WallColumnsMode)}
            >
              <option value="auto">자동</option>
              <option value="2">2열</option>
              <option value="3">3열</option>
              <option value="4">4열</option>
            </select>
          </label>
          <button type="button" onClick={triggerManualRefresh} disabled={devices.length === 0}>
            전체 새로고침
          </button>
          {onRefreshDevices && (
            <button type="button" onClick={onRefreshDevices}>
              기기 다시 검색
            </button>
          )}
          <button type="button" onClick={onSwitchToSingle}>
            단일 화면
          </button>
        </div>
      </div>

      {devices.length === 0 ? (
        <Empty>연결된 기기가 없습니다. USB 연결 후 [기기 다시 검색]을 눌러 주세요.</Empty>
      ) : (
        <div className={gridClass} role="list" aria-label="연결 기기 동시 화면 목록">
          {devices.map(dev => {
            const devPlatform: DevicePlatform = dev.platform === "ios" ? "ios" : "android";
            const isFocused = dev.serial === selectedSerial;
            const activeJob = activeJobBySerial.get(dev.serial) ?? null;
            const streamState = streamEnabled ? streamHub.states[dev.serial] : undefined;
            const isStreamLive = streamState?.phase === "live";
            const failed = failedSerials.has(dev.serial);
            const tick = ticksBySerial[dev.serial] ?? baseTickRef.current;
            const resText = deviceResolutionText(dev);
            const src = api.deviceScreenUrl(dev.serial, tick, {
              maxWidth: WALL_THUMBNAIL_MAX_WIDTH,
              format: "jpeg",
              quality: WALL_THUMBNAIL_QUALITY,
              platform: dev.platform,
            });
            const jobPercent = activeJob ? qaJobProgressPercent(activeJob) : 0;

            return (
              <article
                key={dev.serial}
                role="listitem"
                className={`wall-tile ${isFocused ? "is-focused" : ""}`}
              >
                <div className="wall-tile-head">
                  <div className="wall-tile-title">
                    <span className={`live-platform-badge ${devPlatform === "ios" ? "ios" : "aos"}`}>
                      {devPlatform === "ios" ? "iOS" : "AOS"}
                    </span>
                    <strong title={deviceTitle(dev)}>{deviceTitle(dev)}</strong>
                  </div>
                  <div className="wall-tile-badges">
                    {isStreamLive && (
                      <span className="status-badge stream-live-badge">
                        LIVE{streamState.fps > 0 ? ` ${streamState.fps}fps` : ""} · {streamState.codec === "h264" ? "scrcpy" : "WDA"}
                      </span>
                    )}
                    {activeJob ? (
                      <span className={`status-badge ${qaJobTone(activeJob.status)}`}>
                        {qaJobStatusLabel(activeJob.status)} {jobPercent}%
                      </span>
                    ) : (
                      <span className={`status-badge ${dev.state === "device" ? "quality-pass" : "quality-unknown"}`}>
                        {dev.state}
                      </span>
                    )}
                  </div>
                </div>

                <div className="wall-stage">
                  {isStreamLive ? (
                    <button
                      type="button"
                      className="wall-screen-trigger"
                      onClick={() => (isStreamLive && onFocusLiveStream ? onFocusLiveStream(dev.serial) : onFocusDevice(dev.serial))}
                      aria-label={`${deviceTitle(dev)} 화면 확대`}
                    >
                      <LiveStreamCanvas
                        serial={dev.serial}
                        subscribeFrames={streamHub.subscribeFrames}
                        onCodecUnsupported={reason => streamHub.markFallback(dev.serial, reason)}
                        ariaLabel={`${deviceTitle(dev)} 실시간 스트림`}
                      />
                    </button>
                  ) : failed ? (
                    <div className="wall-tile-error" role="alert">
                      <span>화면을 불러오지 못했습니다.</span>
                      <button type="button" onClick={() => refreshOne(dev.serial)}>
                        재시도
                      </button>
                    </div>
                  ) : (
                    <button
                      type="button"
                      className="wall-screen-trigger"
                      onClick={() => onFocusDevice(dev.serial)}
                      aria-label={`${deviceTitle(dev)} 화면 확대`}
                    >
                      <img
                        src={src}
                        alt={`${deviceTitle(dev)} 실시간 미리보기`}
                        loading="lazy"
                        onLoad={() => markLoaded(dev.serial)}
                        onError={() => markFailed(dev.serial)}
                      />
                    </button>
                  )}
                </div>

                {activeJob && (
                  <div className="wall-tile-job">
                    <div className="batch-progress-track" role="progressbar" aria-label={`${dev.serial} 배치 진행률`} aria-valuemin={0} aria-valuemax={100} aria-valuenow={jobPercent}>
                      <span className="batch-progress-fill" style={{ width: `${jobPercent}%` }} />
                    </div>
                    <small>
                      {activeJob.current_scenario ? <code>{activeJob.current_scenario}</code> : "대기 중"}
                      {" · "}
                      {activeJob.completed_scenarios}/{activeJob.total_scenarios}
                    </small>
                  </div>
                )}

                <div className="wall-tile-footer">
                  <small className="muted">{resText ?? dev.serial}</small>
                  <div className="wall-tile-actions">
                    <button type="button" onClick={() => refreshOne(dev.serial)}>
                      갱신
                    </button>
                    {isStreamLive && onFocusLiveStream && (
                      <button
                        type="button"
                        onClick={() => onFocusLiveStream(dev.serial)}
                      >
                        실시간 조작
                      </button>
                    )}
                    <button
                      type="button"
                      className={isFocused ? "primary" : undefined}
                      onClick={() => onFocusDevice(dev.serial)}
                    >
                      {isFocused ? "ROI · 조작 (선택됨)" : "확대 · ROI/조작"}
                    </button>
                  </div>
                </div>
              </article>
            );
          })}
        </div>
      )}
    </section>
  );
}
