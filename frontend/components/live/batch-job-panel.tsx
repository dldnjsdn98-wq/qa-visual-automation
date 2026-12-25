"use client";
/** 배치 실행 컨테이너: 선택·옵션·시작/중지 상태를 관리합니다. 계산은 batch-job-helpers, 화면 조각은 batch-target-picker / batch-progress-lanes에 있습니다. */
import { useEffect, useMemo, useRef, useState } from "react";
import { api } from "../../lib/api";
import { deviceBusyMessage, isQaJobTerminal } from "../../lib/qa-job-events";
import type {
  DeviceInfo,
  DevicePlatform,
  MultiDeviceBatchCreateRequest,
  MultiDeviceOnBusy,
  MultiDeviceRejectedTarget,
  MultiDeviceTarget,
  ProjectProfile,
  QaBatchJob,
  QaBatchJobCreateRequest,
  QaRunMode,
  ScenarioListItem,
} from "../../lib/types";
import { ErrorBox } from "../common";
import { AdvancedOptions } from "./advanced-options";
import {
  deviceDisplayName,
  devicePlatform,
  hasDuplicatePlatform,
  initialResumeJobs,
  jobResultBadge,
  multiJobsAggregateProgress,
  resolveTargetApp,
  summarizeBatchOptions,
  targetAppLabel,
  type TargetApp,
} from "./batch-job-helpers";
import { MultiJobLanes, SingleJobProgress } from "./batch-progress-lanes";
import { BatchTargetPicker } from "./batch-target-picker";
import { useMultiQaJobTracker } from "./use-multi-qa-job-tracker";

// Backward-compatible re-exports (workspace header, device wall and tests import these from the panel).
export { batchScenarioRowState, multiJobsAggregateProgress, qaJobTone } from "./batch-job-helpers";

export interface BatchJobPanelProps {
  scenarios: ScenarioListItem[];
  selectedSerial: string;
  platform: DevicePlatform;
  packageName: string;
  /** `packageName` was chosen on purpose; otherwise each scenario opens the app it was recorded in. */
  packageLocked?: boolean;
  ocrLanguage: string;
  /** Project workspace slug ("" / undefined = legacy shared root; no `project_slug` is sent). */
  projectSlug?: string;
  /** Parent is busy (single run / recording / other request): starting a new batch is disabled. */
  busy?: boolean;
  /** Connected devices list; when 2+ devices are present, multi-device parallel execution controls appear. */
  devices?: DeviceInfo[];
  /** Optional project profile used to resolve per-platform package / bundle IDs in multi-device runs. */
  projectProfile?: ProjectProfile | null;
  /** Re-attach to a single still-running job (legacy prop; also merged with `resumeJobs`). */
  resumeJob?: QaBatchJob | null;
  /** Re-attach to multiple still-running jobs (e.g. after remount / F5 recovery). */
  resumeJobs?: QaBatchJob[];
  /** Called with the primary active job (or `null` when none are active). */
  onActiveJobChange?: (job: QaBatchJob | null) => void;
  /** Called with all currently active jobs on every update. */
  onActiveJobsChange?: (jobs: QaBatchJob[]) => void;
  /** Focus a specific device on the live canvas (e.g. clicking a parallel lane card). */
  onSelectDevice?: (serial: string) => void;
  /** Open one scenario's run report. */
  onRunSelect?: (runId: string) => void;
  /** Called once per job when it reaches a terminal status (e.g. to refresh the run history). */
  onJobFinished?: (job: QaBatchJob) => void;
  /** Optional 1-click preselection trigger (e.g. right after exporting a recorded scenario). */
  preselectScenario?: { filename: string; token: number; selectAllDevices?: boolean } | null;
  /** Called once `preselectScenario` is applied (or skipped while busy) so parent clears stale tokens across remounts. */
  onPreselectConsumed?: () => void;
}

/** M4-4a + Multi-Device: run scenarios sequentially on 1 device or in parallel across N devices with SSE/poll tracking. */
export function BatchJobPanel({
  scenarios,
  selectedSerial,
  platform,
  packageName,
  packageLocked = false,
  ocrLanguage,
  projectSlug = "",
  busy = false,
  devices,
  projectProfile = null,
  resumeJob,
  resumeJobs,
  onActiveJobChange,
  onActiveJobsChange,
  onSelectDevice,
  onRunSelect,
  onJobFinished,
  preselectScenario = null,
  onPreselectConsumed,
}: BatchJobPanelProps) {
  const sectionRef = useRef<HTMLElement | null>(null);
  const [selected, setSelected] = useState<ReadonlySet<string>>(() => new Set());
  const [selectedSerials, setSelectedSerials] = useState<ReadonlySet<string>>(() => (selectedSerial ? new Set([selectedSerial]) : new Set()));
  const [mode, setMode] = useState<QaRunMode>("compare");
  const [onBusy, setOnBusy] = useState<MultiDeviceOnBusy>("skip_busy");
  const [restartApp, setRestartApp] = useState(false);
  const [dismissPopups, setDismissPopups] = useState(true);
  const [runOcr, setRunOcr] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [cancellingIds, setCancellingIds] = useState<ReadonlySet<string>>(() => new Set());
  const [cancellingGroup, setCancellingGroup] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [busyNotice, setBusyNotice] = useState<string | null>(null);
  const [rejectedTargets, setRejectedTargets] = useState<MultiDeviceRejectedTarget[]>([]);

  const { jobs, setJobs, activeJobs, mode: transportMode, streamError } = useMultiQaJobTracker(
    initialResumeJobs(resumeJobs, resumeJob, projectSlug),
  );
  const active = activeJobs.length > 0;
  const singleJob = jobs.length === 1 ? jobs[0]! : null;
  const isMultiView = jobs.length >= 2;

  const connectedDevices = useMemo(() => devices ?? [], [devices]);
  const multiDeviceAvailable = connectedDevices.length >= 2;
  const deviceBySerial = useMemo(() => new Map(connectedDevices.map(d => [d.serial, d])), [connectedDevices]);
  const activeSerialsSet = useMemo(() => new Set(activeJobs.map(j => j.serial)), [activeJobs]);

  const deviceSelectionInitRef = useRef(false);
  // Keep multi-device selection valid as devices connect/disconnect; auto-select selectedSerial only on first init.
  useEffect(() => {
    if (!multiDeviceAvailable) {
      deviceSelectionInitRef.current = false;
      return;
    }
    setSelectedSerials(prev => {
      const known = new Set(connectedDevices.map(d => d.serial));
      const next = new Set([...prev].filter(s => known.has(s)));
      if (!deviceSelectionInitRef.current) {
        deviceSelectionInitRef.current = true;
        if (next.size === 0 && selectedSerial && known.has(selectedSerial)) next.add(selectedSerial);
      }
      if (next.size === prev.size && [...next].every(s => prev.has(s))) return prev;
      return next;
    });
  }, [multiDeviceAvailable, connectedDevices, selectedSerial]);

  // Adopt recovered active jobs that arrive asynchronously after mount (e.g. F5 directly on #/live),
  // ignoring any job IDs already known or finished locally so stale parent props never clobber terminal lanes.
  const finishedIdsRef = useRef<Set<string>>(new Set());
  useEffect(() => {
    const incoming = initialResumeJobs(resumeJobs, resumeJob, projectSlug).filter(
      item => !finishedIdsRef.current.has(item.job_id),
    );
    if (incoming.length === 0) return;
    setJobs(prev => {
      if (prev.some(item => !isQaJobTerminal(item))) return prev;
      const existingIds = new Set(prev.map(item => item.job_id));
      const fresh = incoming.filter(item => !existingIds.has(item.job_id));
      return fresh.length > 0 ? fresh : prev;
    });
  }, [resumeJobs, resumeJob, projectSlug, setJobs]);

  // Lift active jobs to parent (header pill / project-switch guard). Refs keep callbacks out of deps.
  const onActiveRef = useRef(onActiveJobChange);
  const onActiveListRef = useRef(onActiveJobsChange);
  const onFinishedRef = useRef(onJobFinished);
  useEffect(() => {
    onActiveRef.current = onActiveJobChange;
    onActiveListRef.current = onActiveJobsChange;
    onFinishedRef.current = onJobFinished;
  });
  useEffect(() => {
    if (jobs.length === 0) return;
    const stillActive = jobs.filter(j => !isQaJobTerminal(j));
    onActiveListRef.current?.(stillActive);
    onActiveRef.current?.(stillActive[0] ?? null);
    for (const item of jobs) {
      if (isQaJobTerminal(item) && !finishedIdsRef.current.has(item.job_id)) {
        finishedIdsRef.current.add(item.job_id);
        onFinishedRef.current?.(item);
      }
    }
  }, [jobs]);

  // Drop selections of scenarios that disappeared (project switch / file renamed).
  useEffect(() => {
    setSelected(prev => {
      const known = new Set(scenarios.filter(s => s.valid).map(s => s.filename));
      const next = new Set([...prev].filter(name => known.has(name)));
      return next.size === prev.size ? prev : next;
    });
  }, [scenarios]);

  // Apply 1-click scenario (+ all devices) preselection requested by parent (e.g. post-recording export).
  const lastPreselectTokenRef = useRef<number | null>(null);
  const onPreselectConsumedRef = useRef(onPreselectConsumed);
  useEffect(() => { onPreselectConsumedRef.current = onPreselectConsumed; });
  useEffect(() => {
    if (!preselectScenario || preselectScenario.token === lastPreselectTokenRef.current) return;
    lastPreselectTokenRef.current = preselectScenario.token;
    if (!active) {
      setSelected(new Set([preselectScenario.filename]));
      if (preselectScenario.selectAllDevices && connectedDevices.length >= 2) {
        setSelectedSerials(new Set(connectedDevices.map(d => d.serial)));
      }
      sectionRef.current?.scrollIntoView?.({ behavior: "smooth", block: "nearest" });
    }
    onPreselectConsumedRef.current?.();
  }, [preselectScenario, active, connectedDevices]);

  const selectable = scenarios.filter(s => s.valid);
  const allSelected = selectable.length > 0 && selectable.every(s => selected.has(s.filename));
  const pickedScenarios = scenarios.filter(s => selected.has(s.filename));
  const orderedSelection = pickedScenarios.map(s => s.filename);

  // Ordered target devices when multi-device picker is visible; otherwise falls back to selectedSerial.
  const chosenDevices = useMemo(
    () => (multiDeviceAvailable ? connectedDevices.filter(d => selectedSerials.has(d.serial)) : []),
    [multiDeviceAvailable, connectedDevices, selectedSerials],
  );
  const multiTargetMode = multiDeviceAvailable && chosenDevices.length >= 2;
  const baselinePlatformConflict = multiTargetMode && mode === "baseline" && hasDuplicatePlatform(chosenDevices);
  const effectiveSingleSerial = multiDeviceAvailable
    ? (chosenDevices[0]?.serial ?? "")
    : selectedSerial;
  const hasTargetDevice = multiTargetMode || Boolean(effectiveSingleSerial);
  const canStart = hasTargetDevice && orderedSelection.length > 0 && !baselinePlatformConflict && !active && !busy && !submitting;

  const typedApp: TargetApp = { packageName: packageName.trim() || null, chosen: packageLocked };
  const singleAppLabel = !multiDeviceAvailable && pickedScenarios.length > 0 ? targetAppLabel(typedApp, pickedScenarios, platform) : null;
  const resolveApp = (device: DeviceInfo) => resolveTargetApp(device, selectedSerial, platform, packageName, packageLocked, projectProfile);

  function toggleScenario(filename: string, checked: boolean) {
    setSelected(prev => {
      const next = new Set(prev);
      if (checked) next.add(filename); else next.delete(filename);
      return next;
    });
  }

  async function handleStart() {
    if (!canStart) return;
    setSubmitting(true);
    setError(null);
    setBusyNotice(null);
    setRejectedTargets([]);

    try {
      if (multiTargetMode) {
        const targets: MultiDeviceTarget[] = chosenDevices.map(dev => {
          const app = resolveApp(dev);
          const entry: MultiDeviceTarget = { serial: dev.serial, platform: devicePlatform(dev), use_scenario_app: !app.chosen };
          if (app.packageName) entry.package_name = app.packageName;
          return entry;
        });
        const request: MultiDeviceBatchCreateRequest = {
          targets,
          scenario_filenames: orderedSelection,
          mode,
          on_busy: onBusy,
          restart_app: restartApp,
          dismiss_popups: dismissPopups,
          run_ocr: runOcr,
          ocr_language: ocrLanguage || "ko",
        };
        if (projectSlug) request.project_slug = projectSlug;
        const created = await api.createMultiQaJob(request);
        finishedIdsRef.current.clear();
        setJobs(created.jobs);
        setRejectedTargets(created.rejected ?? []);
      } else {
        const singleDevice = multiDeviceAvailable ? chosenDevices[0] : undefined;
        const singlePlatform = singleDevice ? devicePlatform(singleDevice) : platform;
        const singleApp = singleDevice ? resolveApp(singleDevice) : typedApp;
        const request: QaBatchJobCreateRequest = {
          serial: effectiveSingleSerial,
          scenario_filenames: orderedSelection,
          mode,
          package_name: singleApp.packageName,
          use_scenario_app: !singleApp.chosen,
          restart_app: restartApp,
          dismiss_popups: dismissPopups,
          run_ocr: runOcr,
          ocr_language: ocrLanguage || "ko",
        };
        // Only iOS sends `platform`, mirroring the single-run payload.
        if (singlePlatform === "ios") request.platform = "ios";
        if (projectSlug) request.project_slug = projectSlug;
        const created = await api.createQaJob(request);
        finishedIdsRef.current.clear();
        setJobs([created]);
      }
    } catch (err) {
      const friendly = deviceBusyMessage(err);
      if (friendly) setBusyNotice(friendly);
      else setError(err);
    } finally {
      setSubmitting(false);
    }
  }

  async function handleCancelOne(target: QaBatchJob) {
    if (isQaJobTerminal(target) || cancellingIds.has(target.job_id)) return;
    setCancellingIds(prev => new Set(prev).add(target.job_id));
    setError(null);
    try {
      const snapshot = await api.cancelQaJob(target.job_id, undefined, target.project_slug);
      setJobs(prev => prev.map(item => (item.job_id === snapshot.job_id && !isQaJobTerminal(item) ? snapshot : item)));
    } catch (err) {
      setError(err);
    } finally {
      setCancellingIds(prev => {
        const next = new Set(prev);
        next.delete(target.job_id);
        return next;
      });
    }
  }

  async function handleCancelAll() {
    if (!active || cancellingGroup) return;
    setCancellingGroup(true);
    setError(null);
    try {
      const firstGroupId = activeJobs[0]?.group_id ?? null;
      const sharedGroup = Boolean(firstGroupId) && activeJobs.every(j => j.group_id === firstGroupId);
      if (sharedGroup && firstGroupId) {
        const res = await api.cancelQaJobGroup(firstGroupId, undefined, activeJobs[0]?.project_slug);
        const byId = new Map(res.jobs.map(j => [j.job_id, j]));
        setJobs(prev => prev.map(item => {
          const next = byId.get(item.job_id);
          return next && !isQaJobTerminal(item) ? next : item;
        }));
      } else {
        // Sequential fallback avoids bursting past the backend's 4-slot buffered-body middleware cap.
        const updates = new Map<string, QaBatchJob>();
        let firstError: unknown = null;
        for (const item of activeJobs) {
          try {
            const snap = await api.cancelQaJob(item.job_id, undefined, item.project_slug);
            updates.set(snap.job_id, snap);
          } catch (err) {
            if (firstError === null) firstError = err;
          }
        }
        if (updates.size > 0) {
          setJobs(prev => prev.map(item => {
            const next = updates.get(item.job_id);
            return next && !isQaJobTerminal(item) ? next : item;
          }));
        }
        if (firstError !== null) setError(firstError);
      }
    } catch (err) {
      setError(err);
    } finally {
      setCancellingGroup(false);
    }
  }

  const agg = multiJobsAggregateProgress(jobs);
  const multiHeaderTone = active
    ? "processing-running"
    : jobs.every(j => jobResultBadge(j).tone === "quality-pass")
      ? "quality-pass"
      : jobs.some(j => j.status === "FAILED")
        ? "quality-fail"
        : "quality-unknown";
  const singleBadge = singleJob && jobResultBadge(singleJob);
  const headerBadge = singleBadge
    ? <span className={`status-badge ${singleBadge.tone}`}>{singleBadge.label}</span>
    : isMultiView
      ? <span className={`status-badge ${multiHeaderTone}`}>
        {active ? `병렬 실행 중 (${agg.activeCount}/${jobs.length}대)` : `병렬 완료 (${jobs.length}대)`}
      </span>
      : null;

  return (
    <section ref={sectionRef} className="live-card batch-job-panel" aria-label="배치 실행">
      <div className="live-card-head">
        <h2>{multiDeviceAvailable ? "배치 실행 (단일 · 멀티 기기 병렬)" : "배치 실행 (여러 시나리오 연속)"}</h2>
        {headerBadge}
      </div>

      {multiDeviceAvailable && (
        <BatchTargetPicker
          devices={connectedDevices}
          selectedSerials={selectedSerials}
          selectedSerial={selectedSerial}
          busySerials={activeSerialsSet}
          disabled={active}
          appLabel={device => targetAppLabel(resolveApp(device), pickedScenarios, devicePlatform(device))}
          onSelectionChange={serials => setSelectedSerials(new Set(serials))}
        />
      )}

      <fieldset className="batch-scenarios" disabled={active}>
        <legend>실행할 시나리오 ({orderedSelection.length}/{selectable.length})</legend>
        {scenarios.length === 0 ? (
          <p className="muted">선택할 수 있는 시나리오가 없습니다.</p>
        ) : (
          <>
            <button
              type="button"
              className="batch-select-all"
              onClick={() => setSelected(allSelected ? new Set() : new Set(selectable.map(s => s.filename)))}
              disabled={selectable.length === 0}
            >
              {allSelected ? "전체 해제" : "전체 선택"}
            </button>
            <ul className="batch-scenario-list">
              {scenarios.map(s => (
                <li key={s.filename}>
                  <label className="check">
                    <input type="checkbox" checked={selected.has(s.filename)} disabled={!s.valid} onChange={e => toggleScenario(s.filename, e.target.checked)} />
                    <span>{s.filename}{s.name ? ` (${s.name})` : ""}{s.valid ? "" : " [오류]"}</span>
                  </label>
                </li>
              ))}
            </ul>
          </>
        )}
      </fieldset>

      <div className="field batch-mode-field">
        <label htmlFor="batch-mode-select">배치 실행 모드</label>
        <select id="batch-mode-select" value={mode} onChange={e => setMode(e.target.value as QaRunMode)} disabled={active}>
          <option value="compare">기준 화면과 비교</option>
          <option value="baseline">기준 화면 저장</option>
        </select>
      </div>

      {singleAppLabel && <p className="muted">실행할 앱: {singleAppLabel}</p>}

      <div className="live-run-buttons">
        <button type="button" className="primary" onClick={() => void handleStart()} disabled={!canStart} aria-busy={submitting || undefined}>
          {multiTargetMode ? `멀티 병렬 실행 (${chosenDevices.length}대)` : "배치 실행"}
        </button>
        {singleJob ? (
          <button
            type="button"
            onClick={() => void handleCancelOne(singleJob)}
            disabled={!active || cancellingIds.has(singleJob.job_id) || singleJob.status === "CANCELLING"}
          >
            중지
          </button>
        ) : (
          <button
            type="button"
            onClick={() => void handleCancelAll()}
            disabled={!active || cancellingGroup || activeJobs.every(j => j.status === "CANCELLING")}
          >
            {isMultiView ? "전체 중지" : "중지"}
          </button>
        )}
        {!hasTargetDevice
          ? <small>기기를 먼저 선택해 주세요.</small>
          : !active && selectable.length > 0 && orderedSelection.length === 0 && <small>실행할 시나리오를 1개 이상 체크해 주세요.</small>}
      </div>

      <AdvancedOptions
        title="고급 배치 옵션"
        summary={summarizeBatchOptions({ restartApp, dismissPopups, runOcr, ocrLanguage, onBusy: multiTargetMode ? onBusy : null })}
        customized={restartApp || !dismissPopups || !runOcr || (multiTargetMode && onBusy !== "skip_busy")}
      >
        {multiTargetMode && (
          <div className="field">
            <label htmlFor="batch-on-busy-select">사용 중 기기 처리 정책</label>
            <select id="batch-on-busy-select" value={onBusy} onChange={e => setOnBusy(e.target.value as MultiDeviceOnBusy)} disabled={active}>
              <option value="skip_busy">유휴 기기만 병렬 실행 (skip_busy)</option>
              <option value="fail_all">사용 중 기기 있으면 전체 중단 (fail_all)</option>
            </select>
          </div>
        )}
        <div className="live-check-row">
          <label className="check"><input type="checkbox" checked={restartApp} onChange={e => setRestartApp(e.target.checked)} disabled={active} />앱 클린 재시작 (restart_app)</label>
          <label className="check"><input type="checkbox" checked={dismissPopups} onChange={e => setDismissPopups(e.target.checked)} disabled={active} />팝업 자동 닫기 (dismiss_popups)</label>
          <label className="check"><input type="checkbox" checked={runOcr} onChange={e => setRunOcr(e.target.checked)} disabled={active} />ROI OCR 비교 (run_ocr)</label>
        </div>
      </AdvancedOptions>

      {baselinePlatformConflict && (
        <p role="alert" className="notice">
          '기준 화면 저장'은 같은 종류의 기기를 함께 실행할 수 없어요. 종류마다 1대(예: AOS 1대 + iOS 1대)만 고르거나 '기준 화면과 비교'로 바꿔 주세요.
        </p>
      )}
      {busyNotice && <p role="alert" className="notice batch-device-busy">{busyNotice}</p>}
      {rejectedTargets.length > 0 && (
        <div role="status" className="notice multi-batch-rejected">
          <strong>건너뛴 기기 ({rejectedTargets.length}대):</strong>{" "}
          {rejectedTargets.map(r => `${deviceDisplayName(deviceBySerial.get(r.serial), r.serial)} · ${r.code === "DEVICE_BUSY" ? "다른 작업이 사용 중" : r.message}`).join(", ")}
        </div>
      )}
      <ErrorBox error={error} />
      {streamError && active && <p role="status" className="muted">{streamError}</p>}

      {singleJob && <SingleJobProgress job={singleJob} onRunSelect={onRunSelect} />}
      {isMultiView && (
        <MultiJobLanes
          jobs={jobs}
          deviceBySerial={deviceBySerial}
          selectedSerial={selectedSerial}
          transportMode={transportMode}
          cancellingIds={cancellingIds}
          onCancelJob={job => void handleCancelOne(job)}
          onSelectDevice={onSelectDevice}
          onRunSelect={onRunSelect}
        />
      )}
    </section>
  );
}
