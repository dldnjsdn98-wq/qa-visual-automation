"use client";
import { useEffect, useState, type CSSProperties, type PointerEvent as ReactPointerEvent, type Ref } from "react";
import type { CropTemplateResult, DeviceInfo, RecordingDetail, RoiRect } from "../../lib/types";
import { Empty } from "../common";
import { formatScaleFactor } from "./device-panel";
import {
  IGNORE_REGION_PRESETS,
  formatDualCoord,
  overlayBoxPercent,
  type CanvasOverlayItem,
  type CanvasOverlayKind,
  type IgnoreRegionDraft,
} from "./live-helpers";

export type LiveInteractionMode = "roi" | "tap";

export type RoiCoordKey = "x" | "y" | "width" | "height";

/** Form values for adding the selected ROI as a scenario `watch_regions` entry. */
export interface RoiWatchFormValues {
  name: string;
  targetStep: string;
  expectedText: string;
  visualThreshold: string;
  checkVisual: boolean;
  checkOcr: boolean;
  expectChange: boolean;
}

export interface LiveCanvasRoiProps {
  selectedSerial: string;
  busy: boolean;
  // Refresh / mode / keyevent bar
  autoRefreshMs: number;
  onAutoRefreshMsChange: (ms: number) => void;
  onRefreshFrame: () => void;
  interactionMode: LiveInteractionMode;
  onInteractionModeChange: (mode: LiveInteractionMode) => void;
  onKeyevent: (keycode: string) => void;
  // Live screen stage
  screenSrc: string;
  screenSize: { width: number; height: number } | null;
  screenError: string | null;
  imgRef: Ref<HTMLImageElement>;
  onScreenLoad: (naturalWidth: number, naturalHeight: number) => void;
  onScreenError: () => void;
  onRetryCapture: () => void;
  onStagePointerDown: (event: ReactPointerEvent<HTMLDivElement>) => void;
  onStagePointerMove: (event: ReactPointerEvent<HTMLDivElement>) => void;
  onStagePointerUp: (event: ReactPointerEvent<HTMLDivElement>) => void;
  onStagePointerCancel?: () => void;
  overlayBoxStyle: CSSProperties | null;
  // ROI coordinate editor
  selectedRoi: RoiRect | null;
  onRoiCoordChange: (coord: RoiCoordKey, value: number) => void;
  // watch_regions fieldset
  roiForm: RoiWatchFormValues;
  onRoiFormChange: (patch: Partial<RoiWatchFormValues>) => void;
  selectedScenario: string;
  onAddWatchRegion: () => void;
  // Anchor template crop fieldset
  templateName: string;
  onTemplateNameChange: (value: string) => void;
  onCropTemplate: () => void;
  cropResult: CropTemplateResult | null;
  // Platform-adaptive controls & in-canvas recording banner (all optional for backward compatibility)
  selectedDevice?: DeviceInfo;
  activeRecording?: RecordingDetail | null;
  recordingElapsedS?: number;
  onStopRecording?: () => void;
  // Scenario overlays (watch / anchor / ignore) and 1-click ignore mask presets (optional)
  canvasOverlays?: CanvasOverlayItem[];
  onAddIgnoreRegion?: (draft: IgnoreRegionDraft) => void;
}

export const OVERLAY_KIND_LABELS: Record<CanvasOverlayKind, string> = { watch: "비교 영역", anchor: "기준점", ignore: "제외 영역" };

/** `1179×2556 px (393×852 pt · @3x)` when a Retina scale is known, otherwise the legacy `1179×2556`. */
export function formatScreenResolution(size: { width: number; height: number }, scale: number | undefined): string {
  const scaleLabel = formatScaleFactor(scale);
  if (!scaleLabel || typeof scale !== "number") return `${size.width}×${size.height}`;
  return `${size.width}×${size.height} px (${Math.round(size.width / scale)}×${Math.round(size.height / scale)} pt · ${scaleLabel})`;
}

/** Section 2: live device screen with ROI drag / remote tap stage, ROI editor, watch_region and template crop forms. */
export function LiveCanvasRoi({
  selectedSerial,
  busy,
  autoRefreshMs,
  onAutoRefreshMsChange,
  onRefreshFrame,
  interactionMode,
  onInteractionModeChange,
  onKeyevent,
  screenSrc,
  screenSize,
  screenError,
  imgRef,
  onScreenLoad,
  onScreenError,
  onRetryCapture,
  onStagePointerDown,
  onStagePointerMove,
  onStagePointerUp,
  onStagePointerCancel,
  overlayBoxStyle,
  selectedRoi,
  onRoiCoordChange,
  roiForm,
  onRoiFormChange,
  selectedScenario,
  onAddWatchRegion,
  templateName,
  onTemplateNameChange,
  onCropTemplate,
  cropResult,
  selectedDevice,
  activeRecording,
  recordingElapsedS = 0,
  onStopRecording,
  canvasOverlays,
  onAddIgnoreRegion,
}: LiveCanvasRoiProps) {
  const [coordDrafts, setCoordDrafts] = useState<Partial<Record<RoiCoordKey, string>>>({});
  const hasRoi = selectedRoi !== null;
  // Collapsed until a ROI exists so the screen stays the focus; it opens by itself once an area is dragged.
  const [inspectorOpen, setInspectorOpen] = useState(hasRoi);
  useEffect(() => { if (hasRoi) setInspectorOpen(true); }, [hasRoi]);
  useEffect(() => { setCoordDrafts({}); }, [selectedRoi?.x, selectedRoi?.y, selectedRoi?.width, selectedRoi?.height]);
  const overlays = canvasOverlays ?? [];
  const axisTotal = (coord: "x" | "y" | "width" | "height") => (screenSize ? (coord === "x" || coord === "width" ? screenSize.width : screenSize.height) : 0);
  const roiBoxLabel = selectedRoi
    ? screenSize
      ? `${selectedRoi.width}×${selectedRoi.height}px · ${((selectedRoi.width / screenSize.width) * 100).toFixed(1)}%×${((selectedRoi.height / screenSize.height) * 100).toFixed(1)}%`
      : `${selectedRoi.width}×${selectedRoi.height}`
    : null;
  const supportsBack = selectedDevice?.platform !== "ios" && selectedDevice?.capabilities?.supports_back_key !== false;
  return (
    <section className="live-card" aria-label="실시간 기기 화면 및 ROI 지정">
      {activeRecording && (
        <div className="live-rec-banner" role="group" aria-live="polite" aria-label="녹화 진행 상태">
          <span className="live-rec-label">
            <span className="live-rec-dot" aria-hidden="true">●</span> REC {recordingElapsedS.toFixed(1)}s · {activeRecording.steps.length}스텝
          </span>
          {onStopRecording && (
            <button type="button" onClick={onStopRecording} disabled={busy}>
              ■ 녹화 중지
            </button>
          )}
        </div>
      )}
      <div className="live-card-head">
        <h2>기기 화면</h2>
        <div className="live-inline-row">
          <button type="button" onClick={onRefreshFrame} disabled={!selectedSerial}>
            화면 새로고침
          </button>
          <select
            aria-label="화면 자동 갱신 주기"
            value={String(autoRefreshMs)}
            onChange={e => onAutoRefreshMsChange(Number(e.target.value))}
            style={{ width: "auto" }}
          >
            <option value="0">수동 갱신</option>
            <option value="1500">1.5초 자동</option>
            <option value="3000">3초 자동</option>
          </select>
        </div>
      </div>

      <div className="live-mode-bar">
        <div className="tabs" style={{ marginBottom: 0 }}>
          <button type="button" aria-pressed={interactionMode === "roi"} onClick={() => onInteractionModeChange("roi")}>
            영역 지정
          </button>
          <button type="button" aria-pressed={interactionMode === "tap"} onClick={() => onInteractionModeChange("tap")}>
            화면 누르기
          </button>
        </div>
        <div className="live-inline-row">
          {supportsBack && (
            <button type="button" onClick={() => onKeyevent("BACK")} disabled={!selectedSerial || busy}>
              뒤로
            </button>
          )}
          <button type="button" onClick={() => onKeyevent("HOME")} disabled={!selectedSerial || busy}>
            홈
          </button>
          {screenSize && <small>해상도 {formatScreenResolution(screenSize, selectedDevice?.scale_factor)}</small>}
        </div>
      </div>

      {!selectedSerial ? (
        <Empty>기기를 선택하면 실시간 화면이 표시됩니다.</Empty>
      ) : (
        <div
          className={`live-screen-stage mode-${interactionMode}`}
          onPointerDown={onStagePointerDown}
          onPointerMove={onStagePointerMove}
          onPointerUp={onStagePointerUp}
          onPointerCancel={onStagePointerCancel}
          role="region"
          aria-label="실시간 기기 화면 캔버스"
        >
          {screenError ? (
            <div className="state">
              <p>{screenError}</p>
              <button type="button" onClick={onRetryCapture}>
                다시 캡처
              </button>
            </div>
          ) : (
            <div className="live-screen-frame">
              <img
                ref={imgRef}
                src={screenSrc}
                alt={`${selectedSerial} 실시간 기기 화면`}
                draggable={false}
                onLoad={e => {
                  const img = e.currentTarget;
                  onScreenLoad(img.naturalWidth, img.naturalHeight);
                }}
                onError={onScreenError}
              />
              {overlays.map((item, index) => {
                const box = overlayBoxPercent(item, screenSize);
                if (!box) return null;
                return (
                  <div
                    key={`${item.kind}-${index}`}
                    className={`live-overlay live-overlay-${item.kind}`}
                    style={{ left: `${box.left}%`, top: `${box.top}%`, width: `${box.width}%`, height: `${box.height}%` }}
                    aria-label={`${OVERLAY_KIND_LABELS[item.kind]}: ${item.label}`}
                    title={`${OVERLAY_KIND_LABELS[item.kind]}: ${item.label}`}
                  >
                    <span>{item.label}</span>
                  </div>
                );
              })}
              {overlayBoxStyle && (
                <div className="live-roi-box" style={overlayBoxStyle} aria-label="선택된 감시 영역">
                  {roiBoxLabel && <span>{roiBoxLabel}</span>}
                </div>
              )}
            </div>
          )}
        </div>
      )}
      {overlays.length > 0 && (
        <ul className="live-overlay-legend" aria-label="캔버스 오버레이 범례">
          {(["watch", "anchor", "ignore"] as const).map(kind => (
            <li key={kind}>
              <span className={`live-overlay-swatch live-overlay-${kind}`} aria-hidden="true" />
              {OVERLAY_KIND_LABELS[kind]} ({overlays.filter(item => item.kind === kind).length})
            </li>
          ))}
        </ul>
      )}

      {/* Selected ROI editor & actions */}
      <details className="live-roi-panel live-roi-inspector" open={inspectorOpen} onToggle={e => setInspectorOpen(e.currentTarget.open)}>
        <summary>
          <h3>{hasRoi ? "지정한 영역 · 시나리오에 추가" : "비교할 영역 · 제외할 영역"}</h3>
          {!hasRoi && <span className="muted">화면을 드래그하면 자동으로 펼쳐집니다</span>}
        </summary>
        <div className="live-coord-grid">
          {(["x", "y", "width", "height"] as const).map(coord => (
            <div className="field" key={coord}>
              <label htmlFor={`roi-${coord}`}>{coord.toUpperCase()}</label>
              <input
                id={`roi-${coord}`}
                type="number"
                min={coord === "width" || coord === "height" ? 1 : 0}
                value={coordDrafts[coord] !== undefined ? coordDrafts[coord] : (selectedRoi ? String(selectedRoi[coord]) : "")}
                placeholder="드래그"
                onChange={e => {
                  const raw = e.target.value;
                  if (raw === "") {
                    setCoordDrafts(prev => ({ ...prev, [coord]: "" }));
                    return;
                  }
                  const val = Number.parseInt(raw, 10);
                  if (!Number.isFinite(val)) return;
                  setCoordDrafts(prev => {
                    const next = { ...prev };
                    delete next[coord];
                    return next;
                  });
                  onRoiCoordChange(coord, val);
                }}
                onBlur={() => {
                  setCoordDrafts(prev => {
                    if (!(coord in prev)) return prev;
                    const next = { ...prev };
                    delete next[coord];
                    return next;
                  });
                }}
              />
              {selectedRoi && screenSize && (
                <small className="live-coord-dual" data-testid={`roi-${coord}-dual`}>{formatDualCoord(selectedRoi[coord], axisTotal(coord))}</small>
              )}
            </div>
          ))}
        </div>

        {onAddIgnoreRegion && (
          <div className="live-ignore-presets" role="group" aria-label="비교 제외 마스크 (ignore_regions) 1-클릭 추가">
            <button type="button" onClick={() => onAddIgnoreRegion(IGNORE_REGION_PRESETS.status_bar)} disabled={!selectedScenario || busy}>
              상단 상태바 제외 (4%)
            </button>
            <button type="button" onClick={() => onAddIgnoreRegion(IGNORE_REGION_PRESETS.home_indicator)} disabled={!selectedScenario || busy}>
              하단 홈바 제외 (3.5%)
            </button>
            <button
              type="button"
              onClick={() => { if (selectedRoi) onAddIgnoreRegion({ name: roiForm.name.trim() || "selected_roi", region: selectedRoi }); }}
              disabled={!selectedRoi || !selectedScenario || busy}
            >
              선택 ROI 제외 마스크 추가
            </button>
          </div>
        )}

        <div className="live-roi-actions-grid">
          <fieldset className="live-subbox">
            <legend>시나리오 감시 영역(watch_regions)으로 추가</legend>
            <div className="form-grid">
              <div className="field">
                <label htmlFor="roi-name">영역 이름</label>
                <input id="roi-name" value={roiForm.name} onChange={e => onRoiFormChange({ name: e.target.value })} placeholder="gold_counter" />
              </div>
              <div className="field">
                <label htmlFor="roi-step">대상 스텝 번호</label>
                <input id="roi-step" type="number" min={1} value={roiForm.targetStep} onChange={e => onRoiFormChange({ targetStep: e.target.value })} />
              </div>
              <div className="field">
                <label htmlFor="roi-expected">기대 텍스트 (선택)</label>
                <input id="roi-expected" value={roiForm.expectedText} onChange={e => onRoiFormChange({ expectedText: e.target.value })} placeholder="비워두면 Baseline 대비 변경 감지" />
              </div>
              <div className="field">
                <label htmlFor="roi-threshold">시각 유사도 기준 (0~1)</label>
                <input id="roi-threshold" value={roiForm.visualThreshold} onChange={e => onRoiFormChange({ visualThreshold: e.target.value })} />
              </div>
            </div>
            <div className="live-check-row">
              <label className="check">
                <input type="checkbox" checked={roiForm.checkVisual} onChange={e => onRoiFormChange({ checkVisual: e.target.checked })} />
                UI 시각 비교
              </label>
              <label className="check">
                <input type="checkbox" checked={roiForm.checkOcr} onChange={e => onRoiFormChange({ checkOcr: e.target.checked })} />
                OCR 텍스트/데이터 비교
              </label>
              <label className="check">
                <input type="checkbox" checked={roiForm.expectChange} onChange={e => onRoiFormChange({ expectChange: e.target.checked })} />
                데이터 변경 예상 (점수/골드 등)
              </label>
            </div>
            <button
              type="button"
              className="primary"
              onClick={onAddWatchRegion}
              disabled={!selectedRoi || !selectedScenario || busy}
            >
              선택 시나리오에 감시 영역 추가 &amp; 저장
            </button>
          </fieldset>

          <fieldset className="live-subbox">
            <legend>앵커 템플릿 PNG 크롭 저장</legend>
            <div className="field">
              <label htmlFor="live-template-name">템플릿 이름</label>
              <input id="live-template-name" value={templateName} onChange={e => onTemplateNameChange(e.target.value)} placeholder="lobby_title" />
            </div>
            <button
              type="button"
              onClick={onCropTemplate}
              disabled={!selectedSerial || !selectedRoi || busy}
            >
              템플릿 크롭 저장
            </button>
            {cropResult && (
              <small>
                저장됨: <code>{cropResult.template_path}</code> ({cropResult.width}×{cropResult.height})
              </small>
            )}
          </fieldset>
        </div>
      </details>
    </section>
  );
}
