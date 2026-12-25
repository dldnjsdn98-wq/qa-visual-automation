"use client";
/**
 * 라이브 캔버스 ROI 상태: 드래그·좌표 편집, 템플릿 크롭, 시나리오 감시(watch)/제외(ignore) 영역 저장.
 * 새 ROI 액션(예: 새 마스크 종류)은 여기에 핸들러를 추가하고 LiveCanvasRoi에 버튼을 연결합니다.
 */
import { useMemo, useRef, useState, type CSSProperties, type PointerEvent as ReactPointerEvent } from "react";
import { api } from "../../lib/api";
import type { CropTemplateResult, DeviceInputPayload, DevicePlatform, RoiRect } from "../../lib/types";
import type { LiveInteractionMode, RoiCoordKey, RoiWatchFormValues } from "./live-canvas-roi";
import { assertMainDevice } from "./helpers/scenario-devices";
import {
  appendIgnoreRegionToScenario,
  appendWatchRegionToScenario,
  computeRoiFromDrag,
  computeTapPoint,
  type IgnoreRegionDraft,
  type Point2D,
} from "./live-helpers";
import type { useLiveRuns } from "./use-live-runs";

const INITIAL_ROI_FORM: RoiWatchFormValues = {
  name: "gold_counter",
  targetStep: "1",
  expectedText: "",
  visualThreshold: "0.98",
  checkVisual: true,
  checkOcr: true,
  expectChange: false,
};

export interface UseLiveRoiOptions {
  slug: string;
  selectedSerial: string;
  platform: DevicePlatform;
  screenSize: { width: number; height: number } | null;
  interactionMode: LiveInteractionMode;
  /** `true` while the selected device is being recorded: presses become recorded taps instead of ROI drags. */
  recordingOnDevice: boolean;
  busyAction: string | null;
  batchActive: boolean;
  onDeviceAction: (action: DeviceInputPayload) => Promise<void>;
  runs: Pick<ReturnType<typeof useLiveRuns>, "selectedScenario" | "setScenarioSource" | "loadScenariosAndRuns">;
  setBusyAction: (label: string | null) => void;
  setError: (err: unknown) => void;
  setNotice: (msg: string | null) => void;
}

export function useLiveRoi({
  slug,
  selectedSerial,
  platform,
  screenSize,
  interactionMode,
  recordingOnDevice,
  busyAction,
  batchActive,
  onDeviceAction,
  runs: { selectedScenario, setScenarioSource, loadScenariosAndRuns },
  setBusyAction,
  setError,
  setNotice,
}: UseLiveRoiOptions) {
  const imgRef = useRef<HTMLImageElement | null>(null);
  const [dragStart, setDragStart] = useState<Point2D | null>(null);
  const [dragCurrent, setDragCurrent] = useState<Point2D | null>(null);
  const [dragBox, setDragBox] = useState<{ width: number; height: number } | null>(null);
  const [selectedRoi, setSelectedRoi] = useState<RoiRect | null>(null);
  const [templateName, setTemplateName] = useState("anchor_roi");
  const [cropResult, setCropResult] = useState<CropTemplateResult | null>(null);
  const [roiForm, setRoiForm] = useState<RoiWatchFormValues>(INITIAL_ROI_FORM);

  function getRelativePoint(event: ReactPointerEvent<HTMLDivElement>): { point: Point2D; width: number; height: number } | null {
    const img = imgRef.current;
    if (!img) return null;
    const rect = img.getBoundingClientRect();
    if (rect.width <= 0 || rect.height <= 0) return null;
    return {
      point: { x: event.clientX - rect.left, y: event.clientY - rect.top },
      width: rect.width,
      height: rect.height,
    };
  }

  async function handleStagePointerDown(event: ReactPointerEvent<HTMLDivElement>) {
    if (event.button !== 0) return;
    if (!selectedSerial || !screenSize) return;
    const rel = getRelativePoint(event);
    if (!rel) return;

    if (interactionMode === "tap" || recordingOnDevice) {
      if (busyAction || batchActive) return;
      const tap = computeTapPoint(rel.point, rel.width, rel.height, screenSize.width, screenSize.height);
      if (!tap) return;
      await onDeviceAction({ kind: "tap", x: tap.x, y: tap.y });
      return;
    }

    event.currentTarget.setPointerCapture?.(event.pointerId);
    setDragStart(rel.point);
    setDragCurrent(rel.point);
    setDragBox({ width: rel.width, height: rel.height });
  }

  function handleStagePointerMove(event: ReactPointerEvent<HTMLDivElement>) {
    if (interactionMode !== "roi" || !dragStart) return;
    const rel = getRelativePoint(event);
    if (!rel) return;
    setDragCurrent(rel.point);
    setDragBox({ width: rel.width, height: rel.height });
  }

  function handleStagePointerUp(event: ReactPointerEvent<HTMLDivElement>) {
    if (interactionMode !== "roi" || !dragStart || !screenSize) return;
    const rel = getRelativePoint(event);
    const endPoint = rel?.point || dragCurrent || dragStart;
    if (rel) {
      const roi = computeRoiFromDrag(dragStart, endPoint, rel.width, rel.height, screenSize.width, screenSize.height);
      if (roi) {
        setSelectedRoi(roi);
        setNotice(`영역 선택됨: x=${roi.x}, y=${roi.y}, ${roi.width}×${roi.height}px`);
      }
    }
    setDragStart(null);
    setDragCurrent(null);
    setDragBox(null);
  }

  function handleStagePointerCancel() {
    setDragStart(null);
    setDragCurrent(null);
    setDragBox(null);
  }

  async function handleCropTemplate() {
    if (!selectedSerial || !selectedRoi) {
      setError(new Error("화면에서 드래그하여 영역을 먼저 지정해 주세요."));
      return;
    }
    if (!templateName.trim()) {
      setError(new Error("템플릿 이름을 입력해 주세요."));
      return;
    }
    setBusyAction("템플릿 크롭 저장 중…");
    setError(null);
    setNotice(null);
    try {
      const res = slug
        ? await api.cropScenarioTemplate(selectedSerial, templateName.trim(), selectedRoi, undefined, slug)
        : await api.cropScenarioTemplate(selectedSerial, templateName.trim(), selectedRoi);
      setCropResult(res);
      setNotice(`템플릿 저장 완료: ${res.template_path} (${res.width}×${res.height})`);
    } catch (err) {
      setError(err);
    } finally {
      setBusyAction(null);
    }
  }

  async function handleAddWatchRegionToScenario() {
    if (!selectedScenario || !selectedRoi) {
      setError(new Error("시나리오를 선택하고 화면에서 감시 영역(ROI)을 먼저 지정해 주세요."));
      return;
    }
    setBusyAction("시나리오에 감시 영역(ROI) 저장 중…");
    setError(null);
    setNotice(null);
    try {
      const detail = slug ? await api.getScenario(selectedScenario, undefined, slug) : await api.getScenario(selectedScenario);
      assertMainDevice(detail.content, detail.format, { platform, screenSize });
      const parsedStep = Number.parseInt(roiForm.targetStep, 10);
      const updated = appendWatchRegionToScenario(
        detail.content,
        detail.format,
        {
          name: roiForm.name,
          region: selectedRoi,
          check_visual: roiForm.checkVisual,
          visual_threshold: Number.parseFloat(roiForm.visualThreshold) || 0.98,
          check_ocr: roiForm.checkOcr,
          expected_text: roiForm.expectedText,
          expect_change: roiForm.expectChange,
        },
        Number.isFinite(parsedStep) && parsedStep > 0 ? parsedStep : undefined,
      );
      if (slug) await api.saveScenario(selectedScenario, updated, undefined, slug);
      else await api.saveScenario(selectedScenario, updated);
      setScenarioSource({ filename: selectedScenario, content: updated, format: detail.format });
      setNotice(`${selectedScenario}의 스텝 #${Number.isFinite(parsedStep) && parsedStep > 0 ? parsedStep : "마지막"}에 감시 영역 "${roiForm.name.trim()}"을 추가·저장했습니다.`);
      await loadScenariosAndRuns();
    } catch (err) {
      setError(err);
    } finally {
      setBusyAction(null);
    }
  }

  async function handleAddIgnoreRegion(draft: IgnoreRegionDraft) {
    if (!selectedScenario) {
      setError(new Error("비교 제외 마스크를 추가할 시나리오를 먼저 선택해 주세요."));
      return;
    }
    const scenario = selectedScenario;
    setBusyAction("시나리오에 비교 제외 마스크(ignore_regions) 저장 중…");
    setError(null);
    setNotice(null);
    try {
      const detail = slug ? await api.getScenario(scenario, undefined, slug) : await api.getScenario(scenario);
      assertMainDevice(detail.content, detail.format, { platform, screenSize });
      const updated = appendIgnoreRegionToScenario(detail.content, detail.format, draft);
      if (updated === detail.content) {
        setScenarioSource({ filename: scenario, content: detail.content, format: detail.format });
        setNotice(`${scenario}에 같은 비교 제외 마스크 "${draft.name}"가 이미 있습니다.`);
        return;
      }
      if (slug) await api.saveScenario(scenario, updated, undefined, slug);
      else await api.saveScenario(scenario, updated);
      setScenarioSource({ filename: scenario, content: updated, format: detail.format });
      setNotice(`${scenario}에 비교 제외 마스크 "${draft.name}"를 추가·저장했습니다.`);
      await loadScenariosAndRuns();
    } catch (err) {
      setError(err);
    } finally {
      setBusyAction(null);
    }
  }

  function handleRoiCoordChange(coord: RoiCoordKey, val: number) {
    setSelectedRoi(prev => ({
      x: prev?.x ?? 0,
      y: prev?.y ?? 0,
      width: prev?.width ?? 100,
      height: prev?.height ?? 60,
      [coord]: Math.max(coord === "width" || coord === "height" ? 1 : 0, val),
    }));
  }

  const overlayBoxStyle = useMemo<CSSProperties | null>(() => {
    if (dragStart && dragCurrent && dragBox && dragBox.width > 0 && dragBox.height > 0) {
      const left = (Math.min(dragStart.x, dragCurrent.x) / dragBox.width) * 100;
      const top = (Math.min(dragStart.y, dragCurrent.y) / dragBox.height) * 100;
      const width = (Math.abs(dragCurrent.x - dragStart.x) / dragBox.width) * 100;
      const height = (Math.abs(dragCurrent.y - dragStart.y) / dragBox.height) * 100;
      return { left: `${left}%`, top: `${top}%`, width: `${width}%`, height: `${height}%` };
    }
    if (selectedRoi && screenSize && screenSize.width > 0 && screenSize.height > 0) {
      return {
        left: `${(selectedRoi.x / screenSize.width) * 100}%`,
        top: `${(selectedRoi.y / screenSize.height) * 100}%`,
        width: `${(selectedRoi.width / screenSize.width) * 100}%`,
        height: `${(selectedRoi.height / screenSize.height) * 100}%`,
      };
    }
    return null;
  }, [dragStart, dragCurrent, dragBox, selectedRoi, screenSize]);

  return {
    imgRef,
    selectedRoi,
    overlayBoxStyle,
    roiForm,
    updateRoiForm: (patch: Partial<RoiWatchFormValues>) => setRoiForm(prev => ({ ...prev, ...patch })),
    templateName,
    setTemplateName,
    cropResult,
    handleStagePointerDown,
    handleStagePointerMove,
    handleStagePointerUp,
    handleStagePointerCancel,
    handleRoiCoordChange,
    handleCropTemplate,
    handleAddWatchRegionToScenario,
    handleAddIgnoreRegion,
  };
}

export type LiveRoiState = ReturnType<typeof useLiveRoi>;
