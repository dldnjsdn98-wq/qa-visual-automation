"use client";
/** 라이브 QA 4단계의 상태 문구와 "지금 할 일" 한 줄 안내. 화면 배치는 live-workbench, 실제 조작 버튼은 각 단계 패널에 있습니다. */
import type { LiveStepStatus, LiveWorkbenchTab } from "./live-workbench";

export interface LiveProgress {
  connectedDeviceCount: number;
  /** Name of the selected device; empty while nothing is connected. */
  deviceName: string;
  recordingActive: boolean;
  recordingStepCount: number;
  recordingCount: number;
  validScenarioCount: number;
  hasBaseline: boolean;
  runCount: number;
  /** `배치 40%` while a batch job is running. */
  batchLabel?: string;
  /** Status of the report currently open. */
  reportStatus?: string;
}

/** Step to open first: the earliest one the user still has to do. */
export function firstLiveStep(p: Pick<LiveProgress, "connectedDeviceCount" | "validScenarioCount" | "batchLabel">): LiveWorkbenchTab {
  if (p.batchLabel) return "run";
  if (p.connectedDeviceCount === 0) return "connect";
  return p.validScenarioCount > 0 ? "run" : "record";
}

export function describeLiveSteps(p: LiveProgress): Record<LiveWorkbenchTab, LiveStepStatus> {
  const connected = p.connectedDeviceCount > 0;
  const hasScenario = p.validScenarioCount > 0;
  return {
    connect: {
      text: !connected ? "연결이 필요해요" : p.connectedDeviceCount > 1 ? `${p.connectedDeviceCount}대 연결됨` : p.deviceName || "연결됨",
      done: connected,
    },
    record: {
      text: p.recordingActive ? `녹화 중 · ${p.recordingStepCount}스텝` : hasScenario ? `시나리오 ${p.validScenarioCount}개` : p.recordingCount > 0 ? "저장이 필요해요" : "화면을 눌러 만들기",
      done: hasScenario,
      live: p.recordingActive,
    },
    run: {
      text: p.batchLabel ?? (!hasScenario ? "녹화 후 가능해요" : p.hasBaseline ? "비교 준비됨" : "기준 화면 저장 필요"),
      done: hasScenario && p.hasBaseline,
      live: Boolean(p.batchLabel),
    },
    report: {
      text: p.reportStatus ?? (p.runCount > 0 ? `실행 기록 ${p.runCount}건` : "아직 없어요"),
      done: Boolean(p.reportStatus),
    },
  };
}

export interface LiveStepHintProps {
  step: LiveWorkbenchTab;
  progress: LiveProgress;
  busy: boolean;
  onGoTo: (step: LiveWorkbenchTab) => void;
  onFindDevices: () => void;
}

/** One sentence for the current step, plus the single button that moves the user forward when the panel itself has none. */
export function LiveStepHint({ step, progress, busy, onGoTo, onFindDevices }: LiveStepHintProps) {
  const connected = progress.connectedDeviceCount > 0;
  if (step === "connect") {
    if (!connected) return null;
    const next = progress.validScenarioCount > 0 ? "run" : "record";
    return (
      <div className="live-step-hint">
        <span>연결됐어요. {next === "run" ? "저장된 시나리오를 바로 실행할 수 있어요." : "이제 화면을 눌러 시나리오를 만들어 보세요."}</span>
        <button type="button" className="primary" onClick={() => onGoTo(next)}>{next === "run" ? "다음: 실행" : "다음: 녹화"}</button>
      </div>
    );
  }
  if (step === "report") return null;
  if (!connected) {
    return (
      <div className="live-step-hint is-blocked">
        <span>기기가 연결되어 있지 않아요. USB로 연결한 뒤 기기를 찾아 주세요.</span>
        <button type="button" className="primary" disabled={busy} onClick={() => { onGoTo("connect"); onFindDevices(); }}>기기 찾기</button>
      </div>
    );
  }
  const text = step === "record"
    ? progress.recordingActive
      ? "기기 화면을 눌러 보세요. 누른 순서가 그대로 시나리오가 돼요."
      : "녹화를 시작하고 화면을 직접 눌러 보세요. 코드를 몰라도 시나리오가 만들어져요."
    : progress.validScenarioCount === 0
      ? "실행할 시나리오가 없어요. 먼저 녹화로 하나 만들어 주세요."
      : progress.hasBaseline
        ? "저장해 둔 정상 화면과 달라진 곳을 찾아 드려요."
        : "처음 한 번은 정상 화면을 저장해야 다음부터 비교할 수 있어요.";
  return (
    <div className="live-step-hint">
      <span>{text}</span>
      {step === "run" && progress.validScenarioCount === 0 && <button type="button" className="primary" onClick={() => onGoTo("record")}>녹화하러 가기</button>}
    </div>
  );
}
