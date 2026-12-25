"use client";
import { useCallback, useEffect, useMemo, useState } from "react";
import { api } from "../../lib/api";
import { takeLivePreselect } from "../../lib/live-handoff";
import type {
  DeviceInfo,
  DevicePlatform,
  Project,
  QaRunExecuteRequest,
  QaRunListItem,
  QaRunMode,
  QaRunReport,
  ScenarioFormat,
  ScenarioListItem,
} from "../../lib/types";
import { recordedAppFor } from "./helpers/scenario-devices";
import { parseScenarioOverlays, runStatusTone, type CanvasOverlayItem } from "./live-helpers";
import { resolveActiveBaseline } from "./run-execution-panel";

/** Same-platform saved baselines for the selected scenario; runs without `platform` are legacy Android runs. */
export function filterBaselineCandidates(runs: QaRunListItem[], scenario: string, platform: DevicePlatform): QaRunListItem[] {
  return runs.filter(r =>
    r.mode === "baseline"
    && r.status === "BASELINE_SAVED"
    && (!scenario || r.scenario_filename === scenario)
    && (r.platform ?? "android") === platform,
  );
}

export interface UseLiveRunsOptions {
  project?: Project | null;
  slug: string;
  selectedSerial: string;
  selectedDevice?: DeviceInfo;
  activePlatform: DevicePlatform;
  packageName: string;
  /** `packageName` was chosen on purpose, so the scenario's recorded app must not replace it. */
  packageLocked?: boolean;
  installedPackages?: string[];
  setBusyAction: (label: string | null) => void;
  setError: (err: unknown) => void;
  setNotice: (msg: string | null) => void;
  onReportReady: () => void;
  onRefreshFrame: () => void;
}

/** iOS lists only user-installed apps, so Apple's own apps are taken as present there. */
function canOpenApp(appId: string, platform: DevicePlatform, installed: string[] = []): boolean {
  return installed.includes(appId) || (platform === "ios" && appId.startsWith("com.apple."));
}

export function useLiveRuns({
  project,
  slug,
  selectedSerial,
  selectedDevice,
  activePlatform,
  packageName,
  packageLocked = false,
  installedPackages,
  setBusyAction,
  setError,
  setNotice,
  onReportReady,
  onRefreshFrame,
}: UseLiveRunsOptions) {
  const [scenarios, setScenarios] = useState<ScenarioListItem[]>([]);
  /** True once the first list request settled, so "no scenarios" can be told apart from "still loading". */
  const [listSettled, setListSettled] = useState(false);
  const [selectedScenario, setSelectedScenario] = useState("");
  const [runOcr, setRunOcr] = useState(true);
  const [ocrLanguage, setOcrLanguage] = useState(() => (project ? "" : "ko"));
  const [repeatCount, setRepeatCount] = useState(1);
  const [baselineRunId, setBaselineRunId] = useState("");
  const [runs, setRuns] = useState<QaRunListItem[]>([]);
  const [latestBaselines, setLatestBaselines] = useState<Record<string, string>>({});
  const [latestBaselinesByPlatform, setLatestBaselinesByPlatform] = useState<Record<string, string> | undefined>(undefined);
  const [pinnedBaselines, setPinnedBaselines] = useState<Record<string, string> | undefined>(undefined);
  const [activeReport, setActiveReport] = useState<QaRunReport | null>(null);
  const [scenarioSource, setScenarioSource] = useState<{ filename: string; content: string; format: ScenarioFormat } | null>(null);

  const recordedApp = recordedAppFor(scenarios.find(s => s.filename === selectedScenario), activePlatform);
  const targetApp = !packageLocked && recordedApp && canOpenApp(recordedApp, activePlatform, installedPackages)
    ? recordedApp
    : packageName.trim();

  const loadScenariosAndRuns = useCallback(async () => {
    try {
      const scenariosRequest = slug ? api.listScenarios(undefined, slug) : api.listScenarios();
      const runsRequest = slug ? api.listQaRuns(undefined, slug) : api.listQaRuns();
      const [scenList, runList] = await Promise.all([scenariosRequest, runsRequest]);
      setScenarios(scenList);
      // One-shot request from the scenario page ("지금 바로 실행") wins over the current/default selection.
      const requested = takeLivePreselect(scenList.map(s => s.filename), slug);
      setSelectedScenario(prev => {
        if (requested) return requested;
        if (prev && scenList.some(s => s.filename === prev)) return prev;
        const preferred = scenList.find(s => s.valid) || scenList[0];
        return preferred ? preferred.filename : "";
      });
      setRuns(runList.items);
      setLatestBaselines(runList.latest_baselines || {});
      setLatestBaselinesByPlatform(runList.latest_baselines_by_platform);
      setPinnedBaselines(runList.pinned_baselines);
    } catch (err) {
      setError(err);
    } finally {
      setListSettled(true);
    }
  }, [slug, setError]);

  useEffect(() => {
    void loadScenariosAndRuns();
  }, [loadScenariosAndRuns]);

  // Selected scenario content -> canvas overlays. Overlays are optional, so load failures stay silent.
  useEffect(() => {
    if (!selectedScenario) {
      setScenarioSource(null);
      return;
    }
    const controller = new AbortController();
    const request = slug ? api.getScenario(selectedScenario, controller.signal, slug) : api.getScenario(selectedScenario, controller.signal);
    request
      .then(detail => {
        if (!controller.signal.aborted) setScenarioSource({ filename: selectedScenario, content: detail.content, format: detail.format });
      })
      .catch(() => {
        if (!controller.signal.aborted) setScenarioSource(null);
      });
    return () => controller.abort();
  }, [selectedScenario, slug]);

  const canvasOverlays = useMemo<CanvasOverlayItem[]>(
    () => (scenarioSource && scenarioSource.filename === selectedScenario ? parseScenarioOverlays(scenarioSource.content, scenarioSource.format, { platform: activePlatform, screenSize: selectedDevice?.screen_size ?? null }) : []),
    [scenarioSource, selectedScenario, activePlatform, selectedDevice?.screen_size],
  );

  const baselineCandidates = useMemo(
    () => filterBaselineCandidates(runs, selectedScenario, activePlatform),
    [runs, selectedScenario, activePlatform],
  );

  const activeBaseline = useMemo(
    () => resolveActiveBaseline(selectedScenario, activePlatform, { latest: latestBaselines, byPlatform: latestBaselinesByPlatform, pinned: pinnedBaselines }),
    [selectedScenario, activePlatform, latestBaselines, latestBaselinesByPlatform, pinnedBaselines],
  );

  useEffect(() => {
    if (baselineRunId && !baselineCandidates.some(r => r.run_id === baselineRunId)) setBaselineRunId("");
  }, [baselineRunId, baselineCandidates]);

  async function handlePinBaseline(runId: string, pinned: boolean) {
    setBusyAction(pinned ? "기준선 고정 중…" : "기준선 고정 해제 중…");
    setError(null);
    setNotice(null);
    try {
      const res = slug ? await api.pinQaBaseline(runId, pinned, undefined, slug) : await api.pinQaBaseline(runId, pinned);
      setActiveReport(prev => (prev && prev.run_id === res.run_id ? { ...prev, pinned: res.pinned } : prev));
      const platformLabel = res.platform === "ios" ? "iOS" : "AOS";
      setNotice(res.pinned
        ? `기준선 ${res.run_id.slice(0, 10)}을(를) ${platformLabel} 고정 기준선으로 지정했습니다.${res.unpinned_run_ids.length ? ` (이전 고정 ${res.unpinned_run_ids.length}건 해제)` : ""}`
        : `기준선 ${res.run_id.slice(0, 10)}의 고정을 해제했습니다.`);
      await loadScenariosAndRuns();
    } catch (err) {
      setError(err);
    } finally {
      setBusyAction(null);
    }
  }

  async function handlePromoteBaseline(runId: string) {
    setBusyAction("현재 결과를 새 기준선으로 승격 중…");
    setError(null);
    setNotice(null);
    try {
      const promoted = slug ? await api.promoteQaBaseline(runId, false, undefined, slug) : await api.promoteQaBaseline(runId);
      setActiveReport(promoted);
      onReportReady();
      setBaselineRunId("");
      setNotice(`비교 실행 ${runId.slice(0, 10)}의 캡처로 새 기준선 ${promoted.run_id.slice(0, 10)}을(를) 만들었습니다.`);
      await loadScenariosAndRuns();
    } catch (err) {
      setError(err);
    } finally {
      setBusyAction(null);
    }
  }

  /** The shown differences are normal (clock, animation): leave those areas out from the next comparison on. */
  async function handleAcceptChanges(runId: string, stepIndex?: number) {
    setBusyAction("정상적인 차이로 저장 중…");
    setError(null);
    setNotice(null);
    try {
      const res = await api.acceptQaChanges(runId, stepIndex, undefined, slug || undefined);
      setNotice(`${res.accepted_steps.length}개 스텝에서 달라진 부분을 정상으로 기억했어요. 다음 비교부터 그 부분은 빼고 볼게요.`);
      return true;
    } catch (err) {
      setError(err);
      return false;
    } finally {
      setBusyAction(null);
    }
  }

  async function handleClearAcceptedChanges(runId: string) {
    setBusyAction("비교 범위 되돌리는 중…");
    setError(null);
    setNotice(null);
    try {
      await api.clearAcceptedQaChanges(runId, undefined, slug || undefined);
      setNotice("다음 비교부터 화면 전체를 다시 비교해요.");
    } catch (err) {
      setError(err);
    } finally {
      setBusyAction(null);
    }
  }

  async function handleExecuteRun(mode: QaRunMode) {
    if (!selectedSerial) {
      setError(new Error("연결된 기기를 선택해 주세요."));
      return;
    }
    if (!selectedScenario) {
      setError(new Error("실행할 시나리오를 선택해 주세요."));
      return;
    }
    setBusyAction(mode === "baseline" ? "기준선(Baseline) 시나리오 실행 중…" : "기존과 비교 실행 중 (시각 + ROI OCR)…");
    setError(null);
    setNotice(null);
    try {
      const request: QaRunExecuteRequest = {
        serial: selectedSerial,
        scenario_filename: selectedScenario,
        package_name: targetApp || null,
        mode,
        baseline_run_id: mode === "compare" && baselineRunId ? baselineRunId : null,
        run_ocr: runOcr,
        ocr_language: ocrLanguage || "ko",
        repeat_count: mode === "compare" ? repeatCount : 1,
      };
      if (selectedDevice?.platform === "ios") request.platform = "ios";
      const report = await api.executeQaRun(slug ? { ...request, project_slug: slug } : request);
      setActiveReport(report);
      onReportReady();
      // The report shows changes and failures in their own color; a green notice would contradict that.
      if (runStatusTone(report.summary.status) === "quality-pass") setNotice(report.summary.headline);
      onRefreshFrame();
      await loadScenariosAndRuns();
    } catch (err) {
      setError(err);
    } finally {
      setBusyAction(null);
    }
  }

  async function handleSelectRun(runId: string) {
    setBusyAction("실행 리포트 불러오는 중…");
    setError(null);
    try {
      const report = slug ? await api.getQaRun(runId, undefined, slug) : await api.getQaRun(runId);
      setActiveReport(report);
      onReportReady();
    } catch (err) {
      setError(err);
    } finally {
      setBusyAction(null);
    }
  }

  return {
    scenarios,
    listSettled,
    targetApp,
    selectedScenario,
    setSelectedScenario,
    runOcr,
    setRunOcr,
    ocrLanguage,
    setOcrLanguage,
    repeatCount,
    setRepeatCount,
    baselineRunId,
    setBaselineRunId,
    runs,
    latestBaselines,
    activeReport,
    scenarioSource,
    setScenarioSource,
    canvasOverlays,
    baselineCandidates,
    activeBaseline,
    loadScenariosAndRuns,
    handlePinBaseline,
    handlePromoteBaseline,
    handleAcceptChanges,
    handleClearAcceptedChanges,
    handleExecuteRun,
    handleSelectRun,
  };
}
