import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { LiveManagerView } from "../components/live-manager";
import { LiveStepHint, describeLiveSteps, firstLiveStep, type LiveProgress } from "../components/live/live-quick-start";
import { api } from "../lib/api";
import type { DeviceInfo, QaRunReport, ScenarioListItem } from "../lib/types";

afterEach(() => { cleanup(); vi.restoreAllMocks(); });

const EMPTY: LiveProgress = {
  connectedDeviceCount: 0, deviceName: "", recordingActive: false, recordingStepCount: 0, recordingCount: 0,
  validScenarioCount: 0, hasBaseline: false, runCount: 0,
};
const CONNECTED: LiveProgress = { ...EMPTY, connectedDeviceCount: 1, deviceName: "Pixel 8" };
const READY: LiveProgress = { ...CONNECTED, validScenarioCount: 2, recordingCount: 1 };

describe("live QA step guidance", () => {
  it("opens the earliest step the user still has to do", () => {
    expect(firstLiveStep(EMPTY)).toBe("connect");
    expect(firstLiveStep({ ...EMPTY, validScenarioCount: 3 })).toBe("connect");
    expect(firstLiveStep(CONNECTED)).toBe("record");
    expect(firstLiveStep(READY)).toBe("run");
    expect(firstLiveStep({ ...EMPTY, batchLabel: "배치 40%" })).toBe("run");
  });

  it("describes each step in a few words and marks the finished ones", () => {
    const text = (p: LiveProgress) => Object.values(describeLiveSteps(p)).map(status => status.text);
    const done = (p: LiveProgress) => Object.values(describeLiveSteps(p)).map(status => status.done);
    expect(text(EMPTY)).toEqual(["연결이 필요해요", "화면을 눌러 만들기", "녹화 후 가능해요", "아직 없어요"]);
    expect(done(EMPTY)).toEqual([false, false, false, false]);
    expect(text({ ...CONNECTED, recordingCount: 1 })).toEqual(["Pixel 8", "저장이 필요해요", "녹화 후 가능해요", "아직 없어요"]);
    expect(text(READY)).toEqual(["Pixel 8", "시나리오 2개", "기준 화면 저장 필요", "아직 없어요"]);
    const finished = { ...READY, connectedDeviceCount: 2, hasBaseline: true, runCount: 4, reportStatus: "달라진 곳 있음" };
    expect(text(finished)).toEqual(["2대 연결됨", "시나리오 2개", "비교 준비됨", "달라진 곳 있음"]);
    expect(done(finished)).toEqual([true, true, true, true]);
    expect(describeLiveSteps({ ...READY, recordingActive: true, recordingStepCount: 3 }).record).toMatchObject({ text: "녹화 중 · 3스텝", live: true });
    // Earlier runs of other scenarios do not finish this one while it still needs its baseline.
    expect(describeLiveSteps({ ...READY, runCount: 4 }).run).toMatchObject({ text: "기준 화면 저장 필요", done: false });
    expect(describeLiveSteps({ ...READY, batchLabel: "배치 40%" }).run).toMatchObject({ text: "배치 40%", live: true });
  });

  it("offers one button to the next step", () => {
    const onGoTo = vi.fn();
    const onFindDevices = vi.fn();
    const props = { busy: false, onGoTo, onFindDevices };
    const { rerender, container } = render(<LiveStepHint step="connect" progress={EMPTY} {...props} />);
    // The device panel already shows the connect guide and its own primary button.
    expect(container).toBeEmptyDOMElement();
    rerender(<LiveStepHint step="connect" progress={CONNECTED} {...props} />);
    fireEvent.click(screen.getByRole("button", { name: "다음: 녹화" }));
    expect(onGoTo).toHaveBeenLastCalledWith("record");
    rerender(<LiveStepHint step="connect" progress={READY} {...props} />);
    fireEvent.click(screen.getByRole("button", { name: "다음: 실행" }));
    expect(onGoTo).toHaveBeenLastCalledWith("run");
    rerender(<LiveStepHint step="run" progress={CONNECTED} {...props} />);
    fireEvent.click(screen.getByRole("button", { name: "녹화하러 가기" }));
    expect(onGoTo).toHaveBeenLastCalledWith("record");
    rerender(<LiveStepHint step="run" progress={EMPTY} {...props} />);
    fireEvent.click(screen.getByRole("button", { name: "기기 찾기" }));
    expect(onGoTo).toHaveBeenLastCalledWith("connect");
    expect(onFindDevices).toHaveBeenCalledTimes(1);
    rerender(<LiveStepHint step="run" progress={READY} {...props} />);
    expect(screen.getByText(/정상 화면을 저장해야/)).toBeVisible();
    expect(screen.queryByRole("button")).toBeNull();
  });
});

describe("LiveManagerView step flow", () => {
  const device: DeviceInfo = { serial: "AOS-01", state: "device", model: "Pixel 8", platform: "android" };
  const scenario: ScenarioListItem = { filename: "shop.yaml", name: "상점", valid: true, error: null, state_count: 1, step_count: 1, format: "yaml", updated_at: "2026-12-13T00:00:00Z", size_bytes: 10 };

  function stub(devices: DeviceInfo[], scenarios: ScenarioListItem[]) {
    vi.spyOn(api, "listDevices").mockResolvedValue({ adb_available: true, adb_path: "adb", devices });
    vi.spyOn(api, "listDevicePackages").mockResolvedValue({ packages: [], foreground_package: null });
    vi.spyOn(api, "getScenario").mockRejectedValue(new Error("not needed"));
    vi.spyOn(api, "listQaRuns").mockResolvedValue({ items: [], latest_baselines: {} });
    vi.spyOn(api, "listRecordings").mockResolvedValue({ items: [] });
    return vi.spyOn(api, "listScenarios").mockResolvedValue(scenarios);
  }
  const current = () => screen.getAllByRole("tab").find(tab => tab.getAttribute("aria-selected") === "true")!.querySelector("strong")!.textContent;

  it.each([
    ["no device", [] as DeviceInfo[], [scenario], "기기 연결"],
    ["a device but no scenario", [device], [] as ScenarioListItem[], "녹화"],
    ["a device and a scenario", [device], [scenario], "실행"],
  ])("starts on the right step with %s", async (_label, devices, scenarios, expected) => {
    const list = stub(devices, scenarios);
    render(<LiveManagerView />);
    await waitFor(() => expect(list).toHaveBeenCalled());
    await waitFor(() => expect(current()).toBe(expected));
  });

  it("stays on the step the user chose when the lists change", async () => {
    const list = stub([device], []);
    render(<LiveManagerView />);
    await waitFor(() => expect(current()).toBe("녹화"));
    list.mockResolvedValue([scenario]);
    fireEvent.click(screen.getByRole("button", { name: "목록 새로고침", hidden: true }));
    await waitFor(() => expect(screen.getByRole("option", { name: "상점 (shop.yaml)", hidden: true })).toBeInTheDocument());
    expect(current()).toBe("녹화");
    // Recording means pressing the device; choosing compare areas belongs to the run step.
    expect(screen.getByRole("button", { name: "화면 누르기" })).toHaveAttribute("aria-pressed", "true");
    fireEvent.click(screen.getByRole("tab", { name: /실행/ }));
    expect(screen.getByRole("button", { name: "영역 지정" })).toHaveAttribute("aria-pressed", "true");
  });

  it("explains a failed run in plain words and never as a green notice", async () => {
    stub([device], [scenario]);
    const step = { screenshot_artifact: null, baseline_artifact: null, full_diff: null, rois: [], success: false, error: null, detected_state: null };
    const failed = {
      run_id: "f".repeat(32), mode: "baseline", scenario_filename: "shop.yaml", scenario_name: "상점", serial: "AOS-01",
      package_name: null, baseline_run_id: null, run_ocr: true, ocr_language: "ko", created_at: "2026-12-25T00:00:00Z", finished_at: "2026-12-25T00:00:22Z",
      steps: [
        { ...step, step_index: 1, name: "open_shop", reason: "timeout", attempts: 7, elapsed_s: 22.4, skipped: false },
        { ...step, step_index: 2, name: "buy", reason: "skipped_after_failure", attempts: 0, elapsed_s: 0, skipped: true },
      ],
      summary: {
        status: "FAILED", total_steps: 2, passed_steps: 0, total_rois: 0, unchanged_rois: 0, ui_changed_rois: 0, data_changed_rois: 0,
        regression_rois: 0, screen_changed_steps: 0, missing_baseline_steps: 0, has_changes: false, headline: "실행 실패: 스텝 0/2 통과",
      },
    } as unknown as QaRunReport;
    vi.spyOn(api, "executeQaRun").mockResolvedValue(failed);
    const { container } = render(<LiveManagerView />);
    await waitFor(() => expect(current()).toBe("실행"));
    fireEvent.click(screen.getByRole("button", { name: "기준 화면 저장" }));
    await waitFor(() => expect(current()).toBe("결과"));
    expect(screen.getByText(/기다려도 기대한 화면이 나오지 않았어요 · 22.4초/)).toBeInTheDocument();
    expect(screen.getByText("앞 스텝이 실패해서 실행하지 않았어요")).toBeInTheDocument();
    expect(container.querySelector("p.success")).toBeNull();
  });

  it("opens the app the scenario was recorded in, not the previous device's game", async () => {
    const pad: DeviceInfo = { serial: "IPAD-01", state: "device", model: "iPad", platform: "ios" };
    stub([device, pad], [{ ...scenario, app_id: "com.apple.mobilesafari" }]);
    vi.spyOn(api, "listDevicePackages").mockImplementation(async serial => serial === "AOS-01"
      ? { packages: ["com.qavisual.startapquest"], foreground_package: null }
      : { packages: ["com.someone.chat"], foreground_package: null });
    const run = vi.spyOn(api, "executeQaRun").mockRejectedValue(new Error("stop here"));
    render(<LiveManagerView />);
    const appName = (label: RegExp) => screen.getByLabelText(label, { selector: "input" }) as HTMLInputElement;
    await waitFor(() => expect(appName(/패키지/).value).toBe("com.qavisual.startapquest"));

    fireEvent.change(screen.getByLabelText(/연결된 기기/), { target: { value: "IPAD-01" } });
    // Neither the tablet's game nor an unrelated installed app is offered on the iPad.
    await waitFor(() => expect(appName(/Bundle ID/).value).toBe(""));
    expect(screen.getByText("com.apple.mobilesafari")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "기준 화면 저장", hidden: true }));
    await waitFor(() => expect(run).toHaveBeenLastCalledWith(expect.objectContaining({ package_name: "com.apple.mobilesafari" })));

    // A name the user typed wins over the recorded one.
    await waitFor(() => expect(appName(/Bundle ID/)).toBeEnabled());
    fireEvent.change(appName(/Bundle ID/), { target: { value: "com.company.Game" } });
    fireEvent.click(screen.getByRole("button", { name: "기준 화면 저장", hidden: true }));
    await waitFor(() => expect(run).toHaveBeenLastCalledWith(expect.objectContaining({ package_name: "com.company.Game" })));
  });

  it("remembers normal differences with one press and can take it back", async () => {
    stub([device], [scenario]);
    const changed = { visual_similarity: 0.999, changed_pixel_ratio: 0.001, size_mismatch: false, visual_changed: true, diff_artifact: "d.png", changed_regions: [{ x: 1, y: 1, width: 9, height: 9 }], moving_regions: 0 };
    const step = { screenshot_artifact: "s.png", baseline_artifact: "b.png", rois: [], success: true, error: null, detected_state: "a", reason: "step_succeeded", attempts: 1, elapsed_s: 1 };
    const summary = { status: "CHANGED", total_steps: 2, passed_steps: 2, total_rois: 0, unchanged_rois: 0, ui_changed_rois: 0, data_changed_rois: 0, regression_rois: 0, screen_changed_steps: 2, missing_baseline_steps: 0, has_changes: true, headline: "기존과 달라진 점: 화면이 달라진 스텝 2개" };
    const report = {
      run_id: "c".repeat(32), mode: "compare", scenario_filename: "shop.yaml", scenario_name: "상점", serial: "AOS-01", package_name: null,
      baseline_run_id: "b".repeat(32), run_ocr: true, ocr_language: "ko", created_at: "2026-12-25T00:00:00Z", finished_at: "2026-12-25T00:00:22Z",
      steps: [{ ...step, step_index: 1, name: "one", full_diff: changed }, { ...step, step_index: 2, name: "two", full_diff: { ...changed, moving_regions: 2 } }], summary,
    } as unknown as QaRunReport;
    vi.spyOn(api, "executeQaRun").mockResolvedValue(report);
    const accept = vi.spyOn(api, "acceptQaChanges").mockImplementation(async (run_id, stepIndex) => ({ run_id, baseline_run_id: "b", accepted_steps: stepIndex ? [stepIndex] : [1, 2] }));
    const clear = vi.spyOn(api, "clearAcceptedQaChanges").mockResolvedValue({ cleared_steps: [1, 2] });
    render(<LiveManagerView />);
    await waitFor(() => expect(current()).toBe("실행"));
    fireEvent.click(screen.getByRole("button", { name: "비교 실행" }));
    const single = await screen.findAllByRole("button", { name: "이 차이는 정상이에요" });
    expect(single).toHaveLength(2);
    fireEvent.click(single[0]);
    await waitFor(() => expect(accept).toHaveBeenLastCalledWith(report.run_id, 1, undefined, undefined));
    expect(await screen.findByText("정상으로 기억했어요")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "모두 정상이에요" }));
    await waitFor(() => expect(accept).toHaveBeenLastCalledWith(report.run_id, undefined, undefined, undefined));
    await waitFor(() => expect(screen.queryByRole("button", { name: /정상이에요/ })).toBeNull());

    fireEvent.click(screen.getByRole("button", { name: "전체 다시 비교하기" }));
    await waitFor(() => expect(clear).toHaveBeenCalledWith(report.run_id, undefined, undefined));
  });
});
