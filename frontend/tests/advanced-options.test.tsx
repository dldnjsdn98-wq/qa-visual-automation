import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { BatchJobPanel, type BatchJobPanelProps } from "../components/live/batch-job-panel";
import { LiveCanvasRoi, type LiveCanvasRoiProps } from "../components/live/live-canvas-roi";
import { RunExecutionPanel, type RunExecutionPanelProps } from "../components/live/run-execution-panel";
import { api } from "../lib/api";
import type { DeviceInfo, QaBatchJob, ScenarioListItem } from "../lib/types";

afterEach(() => { vi.restoreAllMocks(); window.localStorage.clear(); });

const SCENARIO: ScenarioListItem = { filename: "shop.yaml", name: "Shop", valid: true, error: null, state_count: 1, step_count: 1, format: "yaml", updated_at: "2026-12-13T00:00:00Z", size_bytes: 10 };
const DEVICES: DeviceInfo[] = [
  { serial: "AOS-01", state: "device", model: "Pad", platform: "android" },
  { serial: "IOS-01", state: "device", model: "iPad", platform: "ios" },
];

/** The collapsed options block titled `title`. */
function advanced(title: string): HTMLDetailsElement {
  return screen.getByText(title).closest("details") as HTMLDetailsElement;
}
const summaryText = (details: HTMLDetailsElement) => details.querySelector("summary")!.textContent;

function runProps(overrides: Partial<RunExecutionPanelProps> = {}): RunExecutionPanelProps {
  return {
    scenarios: [SCENARIO], selectedScenario: "shop.yaml", latestBaselines: {}, baselineRunId: "", baselineCandidates: [],
    ocrLanguage: "ko", repeatCount: 1, runOcr: true, selectedSerial: "AOS-01", busy: false,
    onRefresh: vi.fn(), onScenarioChange: vi.fn(), onBaselineRunIdChange: vi.fn(), onOcrLanguageChange: vi.fn(),
    onRepeatCountChange: vi.fn(), onRunOcrChange: vi.fn(), onExecuteRun: vi.fn(), ...overrides,
  };
}

describe("RunExecutionPanel progressive disclosure", () => {
  it("keeps scenario + run buttons in front and folds the four fine-tuning options", () => {
    const onExecuteRun = vi.fn();
    render(<RunExecutionPanel {...runProps({ onExecuteRun })} />);
    const details = advanced("실행 옵션");
    expect(details.open).toBe(false);
    expect(summaryText(details)).toBe("실행 옵션 · 자동 기준선 · OCR ko · 1회");
    for (const label of ["비교 대상 기준선", "OCR 언어", "비교 반복 횟수", "ROI OCR 데이터 비교 활성화"]) {
      expect(details).toContainElement(screen.getByLabelText(label));
      expect(screen.getByLabelText(label)).not.toBeVisible();
    }
    expect(screen.getByLabelText("실행할 시나리오")).toBeVisible();
    fireEvent.click(screen.getByRole("button", { name: "기준 화면 저장" }));
    expect(screen.getByRole("button", { name: "비교 실행" })).toBeVisible();
    expect(onExecuteRun).toHaveBeenCalledWith("baseline");
  });

  it("summarizes and highlights non-default settings while collapsed", () => {
    const { rerender } = render(<RunExecutionPanel {...runProps()} />);
    expect(document.querySelector(".live-advanced-summary")).not.toHaveClass("is-customized");
    rerender(<RunExecutionPanel {...runProps({ baselineRunId: "abcdef1234567890", runOcr: false, repeatCount: 5 })} />);
    expect(summaryText(advanced("실행 옵션"))).toBe("실행 옵션 · 기준선 abcdef12 · OCR 끔 · 5회");
    expect(document.querySelector(".live-advanced-summary")).toHaveClass("is-customized");
  });
});

describe("BatchJobPanel progressive disclosure", () => {
  const props: BatchJobPanelProps = { scenarios: [SCENARIO], selectedSerial: "AOS-01", platform: "android", packageName: "", ocrLanguage: "ja" };

  it("folds restart / popup / OCR options but still submits the edited values", async () => {
    const create = vi.spyOn(api, "createQaJob").mockResolvedValue({
      job_id: "j1", status: "SUCCEEDED", serial: "AOS-01", platform: "android", scenario_filenames: ["shop.yaml"], results: [], run_ids: [],
      total_scenarios: 1, completed_scenarios: 1, project_slug: null,
    } as unknown as QaBatchJob);
    render(<BatchJobPanel {...props} />);
    const details = advanced("고급 배치 옵션");
    expect(details.open).toBe(false);
    expect(summaryText(details)).toBe("고급 배치 옵션 · 앱 유지 · 팝업 자동 닫기 · OCR ja");
    expect(screen.getByLabelText("배치 실행 모드")).toBeVisible();
    expect(screen.getByText("실행할 시나리오를 1개 이상 체크해 주세요.")).toBeVisible();

    fireEvent.click(within(details).getByLabelText(/앱 클린 재시작/));
    expect(summaryText(details)).toContain("앱 재시작");
    fireEvent.click(screen.getByRole("checkbox", { name: /shop\.yaml/ }));
    expect(screen.queryByText("실행할 시나리오를 1개 이상 체크해 주세요.")).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "배치 실행" }));
    await waitFor(() => expect(create).toHaveBeenCalledWith(expect.objectContaining({ restart_app: true, dismiss_popups: true, run_ocr: true, ocr_language: "ja" })));
  });

  it("adds the busy-device policy only when several devices are targeted", () => {
    render(<BatchJobPanel {...props} devices={DEVICES} />);
    expect(screen.queryByLabelText("사용 중 기기 처리 정책")).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "전체 기기" }));
    const details = advanced("고급 배치 옵션");
    expect(details).toContainElement(screen.getByLabelText("사용 중 기기 처리 정책"));
    expect(summaryText(details)).toContain("사용 중 기기 건너뜀");
  });
});

describe("ROI inspector", () => {
  it("keeps the ROI inspector folded until an area is selected", () => {
    const canvas: LiveCanvasRoiProps = {
      selectedSerial: "AOS-01", busy: false, autoRefreshMs: 0, onAutoRefreshMsChange: vi.fn(), onRefreshFrame: vi.fn(), interactionMode: "roi",
      onInteractionModeChange: vi.fn(), onKeyevent: vi.fn(), screenSrc: "/s.png", screenSize: { width: 100, height: 200 }, screenError: null,
      imgRef: { current: null }, onScreenLoad: vi.fn(), onScreenError: vi.fn(), onRetryCapture: vi.fn(), onStagePointerDown: vi.fn(),
      onStagePointerMove: vi.fn(), onStagePointerUp: vi.fn(), overlayBoxStyle: null, selectedRoi: null, onRoiCoordChange: vi.fn(),
      roiForm: { name: "", targetStep: "", expectedText: "", visualThreshold: "0.98", checkVisual: true, checkOcr: true, expectChange: false },
      onRoiFormChange: vi.fn(), selectedScenario: "", onAddWatchRegion: vi.fn(), templateName: "", onTemplateNameChange: vi.fn(),
      onCropTemplate: vi.fn(), cropResult: null,
    };
    const { rerender } = render(<LiveCanvasRoi {...canvas} />);
    const inspector = document.querySelector<HTMLDetailsElement>(".live-roi-inspector")!;
    expect(inspector.open).toBe(false);
    rerender(<LiveCanvasRoi {...canvas} selectedRoi={{ x: 1, y: 2, width: 30, height: 40 }} />);
    expect(inspector.open).toBe(true);
  });
});
