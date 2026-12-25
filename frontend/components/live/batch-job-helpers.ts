/** 배치 실행 순수 헬퍼: 상태 배지·진행률 집계·대상 앱 결정·옵션 요약. React 상태가 필요 없는 계산은 여기에 추가합니다. */
import { recordedAppFor } from "./helpers/scenario-devices";
import { isQaJobTerminal, qaJobProgressPercent, qaJobStatusLabel } from "../../lib/qa-job-events";
import type { DeviceInfo, DevicePlatform, MultiDeviceOnBusy, ProjectProfile, QaBatchJob, QaBatchJobScenarioResult, ScenarioListItem } from "../../lib/types";
import { resolveProfileAppTarget } from "../project-profile-panel";
import { runStatusLabel, runStatusTone } from "./live-helpers";

export type ScenarioRowState = { label: string; tone: string; result: QaBatchJobScenarioResult | null };

/** Per-scenario badge: finished result -> current -> pending / not run. */
export function batchScenarioRowState(job: QaBatchJob, index: number): ScenarioRowState {
  const filename = job.scenario_filenames[index];
  const result = job.results[index] ?? null;
  if (result && result.scenario_filename === filename) {
    const status = result.status || (result.error ? "ERROR" : null);
    return { label: runStatusLabel(status), tone: runStatusTone(status === "ERROR" ? "FAILED" : status), result };
  }
  const terminal = isQaJobTerminal(job);
  if (!terminal && index === job.completed_scenarios && job.current_scenario === filename) {
    return { label: job.status === "CANCELLING" ? "중지 중" : "실행 중", tone: "processing-running", result: null };
  }
  return terminal ? { label: "미실행", tone: "quality-unknown", result: null } : { label: "대기", tone: "processing-pending", result: null };
}

/** Badge tone for a batch job status (shared with the workspace header pill). */
export function qaJobTone(status: string | null | undefined): string {
  switch (status) {
    case "QUEUED": return "processing-pending";
    case "RUNNING":
    case "CANCELLING": return "processing-running";
    case "SUCCEEDED": return "quality-pass";
    case "FAILED": return "quality-fail";
    default: return "quality-unknown";
  }
}

function countResults(job: QaBatchJob, statuses: readonly string[]): number {
  return job.results.filter(r => statuses.includes(r.status ?? "")).length;
}

/** Badge for a whole job. A job that skipped scenarios for lack of a baseline must not look like a clean pass. */
export function jobResultBadge(job: QaBatchJob): { label: string; tone: string } {
  const missing = countResults(job, ["NO_BASELINE"]);
  if (job.status === "SUCCEEDED" && missing > 0) {
    return { label: missing >= job.total_scenarios ? "기준 화면 없음" : `완료 · 기준 화면 없음 ${missing}개`, tone: "quality-unknown" };
  }
  return { label: qaJobStatusLabel(job.status), tone: qaJobTone(job.status) };
}

/**
 * Sentences under a job's progress bar: what failed or was left out, and what to do next.
 * The baseline hint names only the skipped scenarios: saving all of them would bless real changes too.
 */
export function jobResultNotes(job: QaBatchJob): { text: string; failed: boolean }[] {
  const notes: { text: string; failed: boolean }[] = [];
  const failed = countResults(job, ["ERROR", "FAILED"]);
  if (job.status === "INTERRUPTED") {
    notes.push({ text: "앱이 꺼져서 실행이 중단됐어요. 다시 실행해 주세요.", failed: true });
  } else if (isQaJobTerminal(job) && failed > 0) {
    notes.push({ text: `시나리오 ${job.total_scenarios}개 중 ${failed}개가 실패했어요.`, failed: true });
  } else if (job.error) {
    notes.push({ text: runErrorText(job.error), failed: true });
  }
  const missing = countResults(job, ["NO_BASELINE"]);
  if (missing > 0) {
    notes.push({
      text: `시나리오 ${missing}개는 이 기기에 맞는 기준 화면이 없어 비교하지 않았어요. 비교하려면 '기준 화면 없음'인 시나리오만 골라 '기준 화면 저장'으로 한 번 실행해 주세요.`,
      failed: false,
    });
  }
  return notes;
}

const RUN_ERROR_TEXTS: readonly [RegExp, string][] = [
  [/^BASELINE_NOT_FOUND/, "선택한 기준 화면을 찾지 못했어요. 다른 기준 화면을 골라 주세요."],
  [/^BASELINE_MISMATCH/, "선택한 기준 화면이 다른 종류의 기기에서 저장된 것이에요."],
  [/^GO_IOS_COMMAND_FAILED.*'launch'/, "iPhone·iPad에서 앱을 열지 못했어요. 앱이 설치돼 있는지 확인해 주세요."],
  [/^(GO_IOS|WDA)_/, "iPhone·iPad와 연결이 끊겼어요. 기기 연결 단계에서 다시 연결해 주세요."],
  [/^ADB_UNAVAILABLE/, "Android 연결 도구(ADB)를 찾지 못했어요. 환경 진단에서 확인해 주세요."],
  [/^ADB_/, "Android 기기에 명령을 보내지 못했어요. 연결과 화면 잠금을 확인해 주세요."],
  [/^SCREEN_/, "기기 화면을 가져오지 못했어요. 연결과 화면 켜짐을 확인해 주세요."],
  [/^(INVALID_SCENARIO|INVALID_FILENAME|RESOURCE_NOT_FOUND)/, "시나리오 파일을 읽지 못했어요. 시나리오 화면에서 확인해 주세요."],
  [/Invalid (package name|bundle)/i, "앱 이름 형식이 맞지 않아요. 앱 이름을 확인해 주세요."],
];

/** Plain-Korean reason for a backend `CODE: message` error; an unknown one keeps its original text. */
export function runErrorText(error: string): string {
  return RUN_ERROR_TEXTS.find(([pattern]) => pattern.test(error))?.[1] ?? `실행 중 문제가 생겼어요. (${error})`;
}

/** Aggregate progress across 1..N tracked jobs. */
export function multiJobsAggregateProgress(jobs: readonly QaBatchJob[]): {
  completedScenarios: number;
  totalScenarios: number;
  percent: number;
  activeCount: number;
} {
  let completedScenarios = 0;
  let totalScenarios = 0;
  let sumPercent = 0;
  let activeCount = 0;
  for (const j of jobs) {
    completedScenarios += Math.max(0, j.completed_scenarios || 0);
    totalScenarios += Math.max(0, j.total_scenarios || 0);
    sumPercent += qaJobProgressPercent(j);
    if (!isQaJobTerminal(j)) activeCount += 1;
  }
  const percent = jobs.length > 0 ? Math.round(sumPercent / jobs.length) : 0;
  return { completedScenarios, totalScenarios, percent, activeCount };
}

function sameScope(job: QaBatchJob | null | undefined, slug: string): job is QaBatchJob {
  return Boolean(job) && (job!.project_slug ?? "") === slug;
}

/** Still-running jobs of the current project scope that the panel should re-attach to. */
export function initialResumeJobs(resumeJobs: QaBatchJob[] | undefined, resumeJob: QaBatchJob | null | undefined, slug: string): QaBatchJob[] {
  const source = resumeJobs && resumeJobs.length > 0 ? resumeJobs : resumeJob ? [resumeJob] : [];
  return source.filter(item => sameScope(item, slug) && !isQaJobTerminal(item));
}

export interface TargetApp {
  /** Package / bundle ID to launch, or the fallback when `chosen` is false. */
  packageName: string | null;
  /** Picked by the user or the project profile, so a scenario's recorded app must not replace it. */
  chosen: boolean;
}

/** App to launch on one target device. */
export function resolveTargetApp(
  device: DeviceInfo,
  selectedSerial: string,
  activePlatform: DevicePlatform,
  activePackageName: string,
  packageLocked: boolean,
  profile: ProjectProfile | null | undefined,
): TargetApp {
  const targetPlatform: DevicePlatform = device.platform === "ios" ? "ios" : "android";
  const typed = activePackageName.trim();
  // Prefer user's typed package for the currently focused device; otherwise resolve per-platform from profile.
  if (device.serial === selectedSerial && typed) return { packageName: typed, chosen: packageLocked };
  const fromProfile = resolveProfileAppTarget(profile, targetPlatform)?.packageOrBundleId?.trim();
  if (fromProfile) return { packageName: fromProfile, chosen: true };
  if (targetPlatform === activePlatform && typed) return { packageName: typed, chosen: packageLocked };
  return { packageName: null, chosen: false };
}

/** Short text for the app a device will open, given the scenarios picked for the batch. */
export function targetAppLabel(app: TargetApp, picked: readonly ScenarioListItem[], platform: DevicePlatform): string | null {
  if (app.chosen) return app.packageName;
  const recorded = new Set(picked.flatMap(s => recordedAppFor(s, platform) ?? []));
  if (recorded.size === 0 || (recorded.size === 1 && recorded.has(app.packageName ?? ""))) return app.packageName;
  return `시나리오를 녹화한 앱${app.packageName ? ` (없으면 ${app.packageName})` : ""}`;
}

export function deviceDisplayName(device: DeviceInfo | undefined, fallbackSerial: string): string {
  if (!device) return fallbackSerial;
  return device.model ? `${device.model} (${device.serial})` : device.serial;
}

/** Devices without an explicit platform are legacy Android devices. */
export function devicePlatform(device: DeviceInfo): DevicePlatform {
  return device.platform === "ios" ? "ios" : "android";
}

/** Baseline runs are stored per platform, so two same-platform devices would overwrite each other's baseline. */
export function hasDuplicatePlatform(devices: readonly DeviceInfo[]): boolean {
  return new Set(devices.map(devicePlatform)).size < devices.length;
}

export interface BatchOptionValues {
  restartApp: boolean;
  dismissPopups: boolean;
  runOcr: boolean;
  ocrLanguage: string;
  /** `null` when the policy does not apply (single target). */
  onBusy: MultiDeviceOnBusy | null;
}

/** One-line summary shown while the advanced batch options are collapsed. */
export function summarizeBatchOptions({ restartApp, dismissPopups, runOcr, ocrLanguage, onBusy }: BatchOptionValues): string[] {
  const parts = [
    restartApp ? "앱 재시작" : "앱 유지",
    dismissPopups ? "팝업 자동 닫기" : "팝업 유지",
    runOcr ? `OCR ${ocrLanguage || "ko"}` : "OCR 끔",
  ];
  if (onBusy) parts.push(onBusy === "skip_busy" ? "사용 중 기기 건너뜀" : "사용 중이면 전체 중단");
  return parts;
}
