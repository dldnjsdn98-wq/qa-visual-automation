"use client";
/** 녹화 영상 확인: 프레임 단위 타임라인 플레이어 + 연속 영상(WebP) 보기. 재생 컨트롤 추가는 여기서 합니다. */
import { useEffect, useMemo, useState } from "react";
import type { RecordingDetail } from "../../lib/types";
import { Empty } from "../common";
import { recordingMediaUrl, SwipeMarkerOverlay } from "./recording-visuals";

export interface RecordingPlayerProps {
  recording: RecordingDetail;
  projectSlug?: string | null;
}

export function RecordingPlayer({ recording, projectSlug }: RecordingPlayerProps) {
  const [viewerTab, setViewerTab] = useState<"player" | "webp">("player");
  const [frameIdx, setFrameIdx] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState<number>(1);

  useEffect(() => {
    setFrameIdx(0);
    setPlaying(false);
  }, [recording]);

  const frames = useMemo(() => recording.frames || [], [recording]);
  const currentFrame = frames[Math.min(frameIdx, Math.max(0, frames.length - 1))] || null;

  // Frame-accurate playback timer respecting actual inter-frame timestamps
  useEffect(() => {
    if (!playing || frames.length <= 1) return;
    const curr = frames[frameIdx];
    const next = frames[frameIdx + 1];
    const rawDelta = curr && next ? Math.max(180, Math.min(3000, next.timestamp_ms - curr.timestamp_ms)) : 900;
    const delayMs = Math.max(120, Math.round(rawDelta / speed));
    const timer = window.setTimeout(() => {
      setFrameIdx(prev => (prev + 1 >= frames.length ? 0 : prev + 1));
    }, delayMs);
    return () => window.clearTimeout(timer);
  }, [playing, frameIdx, frames, speed]);

  const markerStyle = useMemo(() => {
    if (!currentFrame?.action_marker) return null;
    const m = currentFrame.action_marker;
    if (m.kind !== "tap" || typeof m.x !== "number" || typeof m.y !== "number") return null;
    if (!recording.screen_width || !recording.screen_height) return null;
    return {
      left: `${(m.x / recording.screen_width) * 100}%`,
      top: `${(m.y / recording.screen_height) * 100}%`,
    };
  }, [currentFrame, recording]);

  return (
    <div className="rec-player-box">
      <div className="live-card-head" style={{ marginBottom: 8 }}>
        <h3>
          녹화 영상 확인 ({recording.duration_s}초 · 프레임 {frames.length}장)
        </h3>
        <div className="tabs" role="group" aria-label="녹화 영상 보기 방식" style={{ marginBottom: 0 }}>
          <button type="button" aria-pressed={viewerTab === "player"} onClick={() => setViewerTab("player")}>
            타임라인 플레이어
          </button>
          {recording.video_artifact && (
            <button type="button" aria-pressed={viewerTab === "webp"} onClick={() => setViewerTab("webp")}>
              연속 영상 (WebP)
            </button>
          )}
        </div>
      </div>

      {viewerTab === "webp" && recording.video_artifact ? (
        <div className="rec-webp-wrap">
          <img
            src={recordingMediaUrl(recording.recording_id, recording.video_artifact, projectSlug)}
            alt={`${recording.name} 연속 녹화 영상`}
          />
          <div className="live-inline-row" style={{ marginTop: 8 }}>
            <a
              className="button"
              href={recordingMediaUrl(recording.recording_id, recording.video_artifact, projectSlug)}
              target="_blank"
              rel="noreferrer"
            >
              연속 영상 새 탭에서 열기 / 저장
            </a>
          </div>
        </div>
      ) : currentFrame ? (
        <div>
          <div className="rec-video-stage">
            <div className="live-screen-frame">
              <img
                src={recordingMediaUrl(recording.recording_id, currentFrame.filename, projectSlug)}
                alt={`프레임 ${currentFrame.index}`}
              />
              {markerStyle && <div className="rec-tap-ring" style={markerStyle} title="클릭 위치" />}
              <SwipeMarkerOverlay
                action={currentFrame.action_marker}
                width={recording.screen_width}
                height={recording.screen_height}
              />
            </div>
          </div>

          <div className="rec-controls">
            <button type="button" onClick={() => setPlaying(p => !p)} disabled={frames.length <= 1}>
              {playing ? "⏸ 일시정지" : "▶ 재생"}
            </button>
            <button type="button" onClick={() => { setPlaying(false); setFrameIdx(i => Math.max(0, i - 1)); }} disabled={frameIdx <= 0}>
              ◀ 이전
            </button>
            <button type="button" onClick={() => { setPlaying(false); setFrameIdx(i => Math.min(frames.length - 1, i + 1)); }} disabled={frameIdx >= frames.length - 1}>
              다음 ▶
            </button>
            <select
              aria-label="재생 속도"
              value={String(speed)}
              onChange={e => setSpeed(Number(e.target.value))}
              style={{ width: "auto" }}
            >
              <option value="0.5">0.5x</option>
              <option value="1">1x</option>
              <option value="2">2x</option>
            </select>
            <span className="muted">
              {(currentFrame.timestamp_ms / 1000).toFixed(2)}s / {recording.duration_s.toFixed(2)}s · 프레임 {frameIdx + 1}/{frames.length}
            </span>
          </div>

          <input
            aria-label="영상 타임라인 탐색"
            type="range"
            min={0}
            max={Math.max(0, frames.length - 1)}
            value={Math.min(frameIdx, Math.max(0, frames.length - 1))}
            onChange={e => {
              setPlaying(false);
              setFrameIdx(Number(e.target.value));
            }}
          />

          {/* Quick jump buttons for each recorded step */}
          {recording.steps.length > 0 && (
            <div className="rec-step-pins">
              <span className="muted">액션 시점 점프:</span>
              {recording.steps.map(step => {
                const targetIdx = frames.findIndex(f => f.step_index === step.step_index && f.kind === "action_before");
                return (
                  <button
                    key={step.step_index}
                    type="button"
                    onClick={() => {
                      setPlaying(false);
                      if (targetIdx >= 0) setFrameIdx(targetIdx);
                    }}
                  >
                    #{step.step_index} {step.name} ({(step.timestamp_ms / 1000).toFixed(1)}s)
                  </button>
                );
              })}
            </div>
          )}
        </div>
      ) : (
        <Empty>표시할 프레임이 없습니다.</Empty>
      )}
    </div>
  );
}
