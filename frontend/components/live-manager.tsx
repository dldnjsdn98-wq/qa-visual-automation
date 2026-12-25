"use client";
/**
 * 라이브 QA 컨테이너: 도메인 훅을 조립하고 4단계 화면(기기 연결 → 녹화 → 실행 → 결과)에 연결만 합니다.
 * - 기기/앱: use-live-devices · 실행/기준선: use-live-runs · 녹화: use-live-recordings
 * - 화면/스트림/입력: use-live-stage · ROI/감시 영역: use-live-roi · 화면 렌더링: live-stage-section
 */
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { DeviceInfo, Project, QaBatchJob } from "../lib/types";
import { isQaJobTerminal, qaJobProgressPercent } from "../lib/qa-job-events";
import { ErrorBox } from "./common";
import { ProjectScopeBadge } from "./project-scope-badge";
import { BatchJobPanel, multiJobsAggregateProgress } from "./live/batch-job-panel";
import { AdvancedOptions } from "./live/advanced-options";
import { DevicePanel } from "./live/device-panel";
import type { LiveInteractionMode } from "./live/live-canvas-roi";
import { LiveStepHint, describeLiveSteps, firstLiveStep, type LiveProgress } from "./live/live-quick-start";
import { LiveStageSection } from "./live/live-stage-section";
import { LiveWorkbench, type LiveWorkbenchTab } from "./live/live-workbench";
import { RunDiffReport } from "./live/run-diff-report";
import { RunExecutionPanel, RunHistory } from "./live/run-execution-panel";
import { runStatusLabel } from "./live/live-helpers";
import { useLiveDevices } from "./live/use-live-devices";
import { useLiveRecordings } from "./live/use-live-recordings";
import { useLiveRoi } from "./live/use-live-roi";
import { useLiveRuns } from "./live/use-live-runs";
import { useLiveFrame, useLiveStage } from "./live/use-live-stage";
import { useMirrorDevices } from "./live/use-mirror-devices";
import { RecordingStudio } from "./recording-studio";

// Backward-compatible re-exports (tests and external imports use `./live-manager`).
export {
  DEFAULT_DEMO_APK_PATH,
  appendWatchRegionToScenario,
  computeRoiFromDrag,
  computeTapPoint,
  formatSimilarityPercent,
  IGNORE_REGION_PRESETS,
  appendIgnoreRegionToScenario,
  parseScenarioOverlays,
  setExpectedOrientationInScenario,
} from "./live/live-helpers";
export type { CanvasOverlayItem, IgnoreRegionDraft, Point2D, ScenarioOrientation, WatchRegionDraft } from "./live/live-helpers";
export { ProjectScopeBadge } from "./project-scope-badge";
export { IOS_STATUS_POLL_MS, installerPathForPlatform } from "./live/use-live-devices";
export { filterBaselineCandidates } from "./live/use-live-runs";

const NO_DEVICES: DeviceInfo[] = [];

export interface LiveManagerViewProps {
  project?: Project | null;
  /** Still-running batch job to re-attach to after a remount (used only when its project matches). */
  resumeJob?: QaBatchJob | null;
  /** Multiple still-running batch jobs to re-attach to after a remount / F5 recovery. */
  resumeJobs?: QaBatchJob[];
  /** Active (non-terminal) batch job on every update, `null` once it finished or was cleared. */
  onActiveJobChange?: (job: QaBatchJob | null) => void;
  /** All currently active (non-terminal) batch jobs on every update. */
  onActiveJobsChange?: (jobs: QaBatchJob[]) => void;
  /** `true` while a macro recording is in progress in this view; `false` when it stops or the view unmounts. */
  onRecordingChange?: (recording: boolean) => void;
}

export function LiveManagerView({
  project,
  resumeJob,
  resumeJobs,
  onActiveJobChange,
  onActiveJobsChange,
  onRecordingChange,
}: LiveManagerViewProps = {}) {
  /** Non-empty slug only; "" keeps every legacy call byte-identical (no trailing project_slug args). */
  const slug = project?.slug ? project.slug : "";
  const projectId = project?.id ?? "";

  // Shared UI chrome and workbench state
  /** `null` until the first step is decided from devices/scenarios (or the user picks one). */
  const [chosenStep, setChosenStep] = useState<LiveWorkbenchTab | null>(null);
  const batchOptionsRef = useRef<HTMLDetailsElement>(null);
  const [interactionMode, setInteractionMode] = useState<LiveInteractionMode>("roi");
  const [batchPreselect, setBatchPreselect] = useState<{ filename: string; token: number; selectAllDevices?: boolean } | null>(null);
  const [batchJobs, setBatchJobs] = useState<QaBatchJob[]>([]);
  const activeBatchJobs = useMemo(() => batchJobs.filter(j => !isQaJobTerminal(j)), [batchJobs]);
  const batchJob = activeBatchJobs[0] ?? null;
  const batchActive = activeBatchJobs.length > 0;
  const onActiveJobRef = useRef(onActiveJobChange);
  const onActiveJobsRef = useRef(onActiveJobsChange);
  useEffect(() => {
    onActiveJobRef.current = onActiveJobChange;
    onActiveJobsRef.current = onActiveJobsChange;
  });
  const handleActiveJobsChange = useCallback((jobs: QaBatchJob[]) => {
    setBatchJobs(jobs);
    if (onActiveJobsRef.current) {
      onActiveJobsRef.current(jobs);
    } else {
      onActiveJobRef.current?.(jobs[0] ?? null);
    }
  }, []);

  const goToStep = useCallback((step: LiveWorkbenchTab) => {
    setChosenStep(step);
    // Pressing the screen is what recording is about; selecting areas belongs to running and comparing.
    if (step === "record") setInteractionMode("tap");
    else if (step === "run") setInteractionMode("roi");
    else if (step === "connect") setInteractionMode("tap");
  }, []);

  const [busyAction, setBusyAction] = useState<string | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const frame = useLiveFrame();
  const setOcrLanguageRef = useRef<(updater: (prev: string) => string) => void>(() => {});
  const handleProfileOcrLanguage = useCallback((lang: string) => {
    setOcrLanguageRef.current(prev => prev || lang);
  }, []);

  // 1. Device, packages, profile & iOS readiness hook
  const devices = useLiveDevices({
    project,
    projectId,
    setBusyAction,
    setError,
    setNotice,
    onProfileOcrLanguage: handleProfileOcrLanguage,
    onRefreshFrame: frame.refreshFrame,
    onResetScreenError: frame.resetScreenError,
  });

  // 2. Scenarios, single QA runs, baselines & report hook
  const runsState = useLiveRuns({
    project,
    slug,
    selectedSerial: devices.selectedSerial,
    selectedDevice: devices.selectedDevice,
    activePlatform: devices.activePlatform,
    packageName: devices.packageName,
    packageLocked: devices.packageLocked,
    installedPackages: devices.packagesData?.packages,
    setBusyAction,
    setError,
    setNotice,
    onReportReady: () => goToStep("report"),
    onRefreshFrame: frame.refreshFrame,
  });
  setOcrLanguageRef.current = runsState.setOcrLanguage;

  // 3. Visual macro recording hook
  const recording = useLiveRecordings({
    slug,
    selectedSerial: devices.selectedSerial,
    appToRecord: devices.appToRecord,
    onRecordingChange,
    setBusyAction,
    setError,
    setNotice,
    onRecordingStartedUi: () => {
      goToStep("record");
    },
    onScenarioExported: async filename => {
      runsState.setSelectedScenario(filename);
      await runsState.loadScenariosAndRuns();
    },
  });

  const mirror = useMirrorDevices({
    devices: devices.deviceData?.devices ?? NO_DEVICES,
    selectedSerial: devices.selectedSerial,
    profile: devices.profile,
    recordings: recording.recordings,
    recordedSerials: recording.activeRecordings.map(r => r.serial),
  });

  // 4. Live screen, focus stream & remote input hook
  const stage = useLiveStage({ slug, frame, devices, recording, mirror, busyAction, batchActive, setBusyAction, setError, setNotice });

  // 5. ROI drag, template crop & watch/ignore region hook
  const roi = useLiveRoi({
    slug,
    selectedSerial: devices.selectedSerial,
    platform: devices.activePlatform,
    screenSize: stage.screenSize,
    interactionMode,
    recordingOnDevice: stage.activeRecordingForDevice !== null,
    busyAction,
    batchActive,
    onDeviceAction: stage.handleDeviceAction,
    runs: runsState,
    setBusyAction,
    setError,
    setNotice,
  });

  const connectedDeviceCount = stage.connectedDeviceCount;
  const busy = Boolean(busyAction);
  const openRecordTab = () => goToStep("record");

  function handleStopRecording() {
    openRecordTab();
    mirror.setWaiting([]);
    void recording.handleStopRecording();
  }

  function handleStartRecording(name: string) {
    stage.setCanvasViewMode("single");
    if (devices.selectedDevice?.capabilities?.supports_stream) stage.openFocusStream();
    mirror.setWaiting([]);
    if (mirror.enabled) void recording.handleStartRecording(name, { platform: devices.activePlatform }, mirror.linkedDevices);
    else void recording.handleStartRecording(name);
  }

  function prepareMultiBatch(filename: string) {
    runsState.setSelectedScenario(filename);
    setBatchPreselect({ filename, token: Date.now(), selectAllDevices: true });
    if (batchOptionsRef.current) batchOptionsRef.current.open = true;
    goToStep("run");
  }

  const batchLabel = !batchActive
    ? undefined
    : activeBatchJobs.length > 1
      ? `배치 ${activeBatchJobs.length}대 · ${multiJobsAggregateProgress(activeBatchJobs).percent}%`
      : `배치 ${qaJobProgressPercent(batchJob!)}%`;
  const progress: LiveProgress = {
    connectedDeviceCount,
    deviceName: devices.selectedDevice?.model || devices.selectedSerial,
    recordingActive: recording.recordingActive,
    recordingStepCount: recording.activeRecording?.steps.length ?? 0,
    recordingCount: recording.recordings.length,
    validScenarioCount: runsState.scenarios.filter(s => s.valid).length,
    hasBaseline: Boolean(runsState.activeBaseline || runsState.baselineRunId),
    runCount: runsState.runs.length,
    batchLabel,
    reportStatus: runsState.activeReport ? runStatusLabel(runsState.activeReport.summary.status) : undefined,
  };
  const step = chosenStep ?? firstLiveStep(progress);
  // Once a device is there and the lists are known, stay on that step: saving the first scenario must not move the user.
  const settled = runsState.listSettled && !devices.devicesLoading && connectedDeviceCount > 0;
  useEffect(() => {
    if (chosenStep === null && settled) goToStep(step);
  }, [chosenStep, settled, step, goToStep]);
  // A running batch lives in the folded multi-run section; unfold it so its progress is visible.
  useEffect(() => {
    if (batchActive && batchOptionsRef.current) batchOptionsRef.current.open = true;
  }, [batchActive]);

  return (
    <div className="live-manager">
      <ProjectScopeBadge project={project} />
      <ErrorBox error={error} />
      {busyAction && <p role="status" className="notice live-status-line">{busyAction}</p>}
      {notice && !busyAction && <p role="status" className="success live-status-line">{notice}</p>}

      <LiveWorkbench
        activeTab={step}
        onTabChange={goToStep}
        statuses={describeLiveSteps(progress)}
        hint={<LiveStepHint step={step} progress={progress} busy={busy} onGoTo={goToStep} onFindDevices={() => void devices.loadDevices()} />}
        stageVisible={step !== "report" && connectedDeviceCount > 0}
        stage={
          <LiveStageSection
            stage={stage}
            mirror={mirror}
            roi={roi}
            devices={devices}
            runs={runsState}
            recording={recording}
            activeJobs={activeBatchJobs}
            busy={busy}
            batchActive={batchActive}
            interactionMode={interactionMode}
            onInteractionModeChange={setInteractionMode}
            onStopRecording={handleStopRecording}
            onOpenRecordTab={openRecordTab}
          />
        }
        panels={{
          connect: (
            <DevicePanel
              deviceData={devices.deviceData}
              devicesLoading={devices.devicesLoading}
              selectedSerial={devices.selectedSerial}
              selectedDevice={devices.selectedDevice}
              packagesData={devices.packagesData}
              packagesLoading={devices.packagesLoading}
              packageName={devices.packageName}
              apkPath={devices.apkPath}
              busy={busy}
              onRefreshDevices={() => void devices.loadDevices()}
              onSelectSerial={devices.setSelectedSerial}
              onPackageNameChange={devices.editPackageName}
              onAppAction={action => void devices.handleAppAction(action)}
              onRefreshPackages={() => void devices.loadPackages(devices.selectedSerial)}
              onApkPathChange={devices.setApkPath}
              onInstallApk={() => void devices.handleInstallApk()}
              onPickInstallerFile={devices.selectInstallerFile ? () => void devices.handlePickInstallerFile() : undefined}
              iosStatus={devices.iosStatus}
              iosStatusLoading={devices.iosStatusLoading}
              iosStatusError={devices.iosStatusError}
              iosPollingActive={devices.iosPollingActive}
              onRefreshIosStatus={() => void devices.refreshIosStatus(devices.iosSerial)}
              onRestartIosWda={() => void devices.handleRestartIosWda()}
            />
          ),
          run: (
            <div className="live-workbench-stack">
              <RunExecutionPanel
                scenarios={runsState.scenarios}
                selectedScenario={runsState.selectedScenario}
                latestBaselines={runsState.latestBaselines}
                activeBaseline={runsState.activeBaseline}
                activePlatform={devices.activePlatform}
                baselineCandidates={runsState.baselineCandidates}
                baselineRunId={runsState.baselineRunId}
                runOcr={runsState.runOcr}
                ocrLanguage={runsState.ocrLanguage}
                repeatCount={runsState.repeatCount}
                selectedSerial={devices.selectedSerial}
                targetApp={runsState.targetApp}
                busy={busy || batchActive}
                onRefresh={() => void runsState.loadScenariosAndRuns()}
                onScenarioChange={filename => {
                  runsState.setSelectedScenario(filename);
                  runsState.setBaselineRunId("");
                }}
                onBaselineRunIdChange={runsState.setBaselineRunId}
                onRunOcrChange={runsState.setRunOcr}
                onOcrLanguageChange={runsState.setOcrLanguage}
                onRepeatCountChange={runsState.setRepeatCount}
                onExecuteRun={mode => void runsState.handleExecuteRun(mode)}
              />
              <AdvancedOptions
                title="여러 개 한 번에 실행"
                summary={[connectedDeviceCount > 1 ? `시나리오 여러 개 · 기기 ${connectedDeviceCount}대 동시` : "시나리오 여러 개 이어서"]}
                detailsRef={batchOptionsRef}
              >
                <BatchJobPanel
                  scenarios={runsState.scenarios}
                  selectedSerial={devices.selectedSerial}
                  platform={devices.activePlatform}
                  packageName={devices.packageName}
                  packageLocked={devices.packageLocked}
                  ocrLanguage={runsState.ocrLanguage || "ko"}
                  projectSlug={slug || undefined}
                  busy={busy || recording.recordingActive}
                  devices={devices.deviceData?.devices}
                  projectProfile={devices.profile}
                  resumeJob={resumeJob}
                  resumeJobs={resumeJobs}
                  onActiveJobsChange={handleActiveJobsChange}
                  onSelectDevice={serial => {
                    devices.setSelectedSerial(serial);
                    frame.refreshFrame();
                  }}
                  onRunSelect={runId => void runsState.handleSelectRun(runId)}
                  onJobFinished={() => void runsState.loadScenariosAndRuns()}
                  preselectScenario={batchPreselect}
                  onPreselectConsumed={() => setBatchPreselect(null)}
                />
              </AdvancedOptions>
            </div>
          ),
          record: (
            <RecordingStudio
              selectedSerial={devices.selectedSerial}
              packageName={devices.packageName}
              mirror={mirror}
              activeRecording={recording.activeRecording}
              recordingElapsedS={recording.recordingElapsedS}
              recordings={recording.recordings}
              selectedRecording={recording.selectedRecording}
              selectedRoi={roi.selectedRoi}
              // A batch that starts meanwhile (e.g. from another tab) must not lock the stop button.
              busy={busy || (batchActive && !recording.recordingActive)}
              existingScenarios={runsState.scenarios}
              onStartRecording={handleStartRecording}
              onStopRecording={handleStopRecording}
              onSelectRecording={id => void recording.handleSelectRecording(id)}
              onRefreshRecordings={() => void recording.loadRecordings()}
              onSaveEdits={recording.handleSaveRecordingEdits}
              onExportScenario={recording.handleExportRecordingScenario}
              connectedDeviceCount={connectedDeviceCount}
              onGoToRun={filename => {
                runsState.setSelectedScenario(filename);
                goToStep("run");
              }}
              onGoToMultiBatch={prepareMultiBatch}
              projectSlug={slug || undefined}
            />
          ),
          report: (
            <div className="live-workbench-stack">
              {runsState.activeReport && (
                <RunDiffReport
                  report={runsState.activeReport}
                  onSelectRun={runId => void runsState.handleSelectRun(runId)}
                  projectSlug={slug || undefined}
                  projectId={projectId || null}
                  onPinBaseline={(runId, pinned) => void runsState.handlePinBaseline(runId, pinned)}
                  onPromoteBaseline={runId => void runsState.handlePromoteBaseline(runId)}
                  onAcceptChanges={runsState.handleAcceptChanges}
                  onClearAcceptedChanges={runId => void runsState.handleClearAcceptedChanges(runId)}
                  onDbRegistered={result => setNotice(`DB 등록 완료: 신규 ${Math.max(0, result.registered_count - result.replayed_count)}건 · 재사용 ${result.replayed_count}건 · OCR 검증 시작 ${result.verification_triggered_count}건`)}
                  busy={busy}
                />
              )}
              <RunHistory
                runs={runsState.runs}
                activeRunId={runsState.activeReport?.run_id ?? null}
                onSelectRun={runId => void runsState.handleSelectRun(runId)}
              />
            </div>
          ),
        }}
      />
    </div>
  );
}
