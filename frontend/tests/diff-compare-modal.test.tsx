import { act, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi, type Mock } from "vitest";
import { DIFF_BLINK_INTERVAL_MS, DiffCompareModal, swipeClipPath, type DiffCompareModalProps } from "../components/live/diff-compare-modal";
import { RunDiffReport, isStepChangedOrFailed } from "../components/live/run-diff-report";
import { ApiClient, api } from "../lib/api";
import type { QaBatchJob, QaBatchJobCreateRequest, QaRoiResult, QaRunReport, QaStepResult } from "../lib/types";

// Restore spies BEFORE uninstalling fake timers so a spy that wrapped a fake timer
// function never gets re-installed onto globalThis after the clock is gone.
afterEach(() => {
  vi.restoreAllMocks();
  vi.useRealTimers();
});

const BASE = "/img/base.png";
const CUR = "/img/cur.png";
const DIFF = "/img/diff.png";

function renderModal(overrides: Partial<DiffCompareModalProps> = {}) {
  const onClose = vi.fn();
  const utils = render(<DiffCompareModal title="Step #3: open_shop" baselineSrc={BASE} currentSrc={CUR} onClose={onClose} {...overrides} />);
  return { ...utils, onClose };
}

function blinkTab() {
  return screen.getByRole("tab", { name: "플리커 (Blink A↔B)" });
}

describe("swipeClipPath", () => {
  it("reveals the left split% of the current image and clamps out-of-range input", () => {
    expect(swipeClipPath(50)).toBe("inset(0 50% 0 0)");
    expect(swipeClipPath(30)).toBe("inset(0 70% 0 0)");
    expect(swipeClipPath(0)).toBe("inset(0 100% 0 0)");
    expect(swipeClipPath(100)).toBe("inset(0 0% 0 0)");
    expect(swipeClipPath(-25)).toBe("inset(0 100% 0 0)");
    expect(swipeClipPath(250)).toBe("inset(0 0% 0 0)");
    expect(swipeClipPath(Number.NaN)).toBe("inset(0 50% 0 0)");
    expect(swipeClipPath(Number.POSITIVE_INFINITY)).toBe("inset(0 50% 0 0)");
  });
});

describe("DiffCompareModal", () => {
  it("renders an accessible modal dialog labelled by its title and focuses the close button", () => {
    renderModal();
    const dialog = screen.getByRole("dialog", { name: "Step #3: open_shop" });
    expect(dialog).toHaveAttribute("aria-modal", "true");
    expect(within(dialog).getByRole("heading", { level: 2, name: "Step #3: open_shop" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "비교 창 닫기" })).toHaveFocus();
    const tablist = within(dialog).getByRole("tablist", { name: "비교 방식" });
    expect(within(tablist).getAllByRole("tab").map(tab => tab.textContent)).toEqual(["슬라이더 커튼 (Swipe)", "플리커 (Blink A↔B)"]);
    expect(within(tablist).getByRole("tab", { name: "슬라이더 커튼 (Swipe)" })).toHaveAttribute("aria-selected", "true");
    const panel = within(dialog).getByRole("tabpanel");
    for (const tab of within(tablist).getAllByRole("tab")) expect(tab).toHaveAttribute("aria-controls", panel.id);
  });

  it("returns focus to the opener element on unmount", () => {
    const opener = document.createElement("button");
    opener.textContent = "opener";
    document.body.appendChild(opener);
    opener.focus();
    const { unmount } = renderModal();
    expect(screen.getByRole("button", { name: "비교 창 닫기" })).toHaveFocus();
    unmount();
    expect(opener).toHaveFocus();
    opener.remove();
  });

  it("Swipe mode: range slider moves the curtain and updates the clip-path percentage", () => {
    const { container } = renderModal();
    const slider = screen.getByRole("slider", { name: "슬라이더 커튼 위치" });
    expect(slider).toHaveAttribute("min", "0");
    expect(slider).toHaveAttribute("max", "100");
    expect(slider).toHaveValue("50");
    expect(screen.getByText(/커튼 위치 50%/)).toBeInTheDocument();

    const baseline = screen.getByRole("img", { name: "기준선 (A)" });
    const current = screen.getByRole("img", { name: "현재 (B)" });
    expect(baseline).toHaveAttribute("src", BASE);
    expect(current).toHaveAttribute("src", CUR);
    const divider = container.querySelector<HTMLElement>(".diff-swipe-divider");
    expect(divider).not.toBeNull();
    expect(divider?.style.left).toBe("50%");

    fireEvent.change(slider, { target: { value: "30" } });
    expect(slider).toHaveValue("30");
    expect(screen.getByText(/커튼 위치 30%/)).toBeInTheDocument();
    expect(divider?.style.left).toBe("30%");
    // jsdom's CSSStyleDeclaration may not implement clip-path; assert it whenever it is retained.
    if (current.style.clipPath) expect(current.style.clipPath).toBe(swipeClipPath(30));

    fireEvent.change(slider, { target: { value: "100" } });
    expect(screen.getByText(/커튼 위치 100%/)).toBeInTheDocument();
    expect(divider?.style.left).toBe("100%");
    if (current.style.clipPath) expect(current.style.clipPath).toBe(swipeClipPath(100));

    fireEvent.change(slider, { target: { value: "0" } });
    expect(divider?.style.left).toBe("0%");
    if (current.style.clipPath) expect(current.style.clipPath).toBe(swipeClipPath(0));
  });

  it("Blink mode: manual A↔B toggle switches Baseline (A) and Current (B) and stops auto-blink", () => {
    renderModal();
    fireEvent.click(blinkTab());
    expect(blinkTab()).toHaveAttribute("aria-selected", "true");
    expect(screen.queryByRole("slider")).not.toBeInTheDocument();

    const status = screen.getByRole("status");
    expect(status).toHaveTextContent("기준선 (A)");
    let shown = screen.getByRole("img", { name: "기준선 (A)" });
    expect(shown).toHaveAttribute("src", BASE);
    expect(shown).toHaveAttribute("data-side", "A");
    const autoButton = screen.getByRole("button", { name: "⏸ 자동 깜빡임 정지" });
    expect(autoButton).toHaveAttribute("aria-pressed", "true");

    fireEvent.click(screen.getByRole("button", { name: "A↔B 수동 전환" }));
    expect(status).toHaveTextContent("현재 (B)");
    shown = screen.getByRole("img", { name: "현재 (B)" });
    expect(shown).toHaveAttribute("src", CUR);
    expect(shown).toHaveAttribute("data-side", "B");
    expect(screen.queryByRole("img", { name: "기준선 (A)" })).not.toBeInTheDocument();
    // Manual toggling pauses auto-blink so the reviewer keeps control.
    expect(screen.getByRole("button", { name: "▶ 자동 깜빡임 시작" })).toHaveAttribute("aria-pressed", "false");

    fireEvent.click(screen.getByRole("button", { name: "A↔B 수동 전환" }));
    expect(status).toHaveTextContent("기준선 (A)");
    expect(screen.getByRole("img", { name: "기준선 (A)" })).toHaveAttribute("src", BASE);
  });

  it("Blink mode: auto-blink toggles on the timer, can be paused, and clears its interval on unmount", () => {
    vi.useFakeTimers();
    const setIntervalSpy = vi.spyOn(globalThis, "setInterval");
    const clearIntervalSpy = vi.spyOn(globalThis, "clearInterval");
    const { unmount } = renderModal();
    expect(setIntervalSpy).not.toHaveBeenCalled(); // swipe mode has no timer

    fireEvent.click(blinkTab());
    expect(setIntervalSpy).toHaveBeenCalledTimes(1);
    expect(setIntervalSpy.mock.calls[0]?.[1]).toBe(DIFF_BLINK_INTERVAL_MS);
    const status = screen.getByRole("status");
    expect(status).toHaveTextContent("기준선 (A)");

    act(() => { vi.advanceTimersByTime(DIFF_BLINK_INTERVAL_MS - 1); });
    expect(status).toHaveTextContent("기준선 (A)");
    act(() => { vi.advanceTimersByTime(1); });
    expect(status).toHaveTextContent("현재 (B)");
    expect(screen.getByRole("img", { name: "현재 (B)" })).toHaveAttribute("src", CUR);
    act(() => { vi.advanceTimersByTime(DIFF_BLINK_INTERVAL_MS); });
    expect(status).toHaveTextContent("기준선 (A)");

    // Pausing clears the interval; time passing no longer flips sides.
    const firstIntervalId: unknown = setIntervalSpy.mock.results[0]?.value;
    fireEvent.click(screen.getByRole("button", { name: "⏸ 자동 깜빡임 정지" }));
    expect(clearIntervalSpy).toHaveBeenCalledWith(firstIntervalId);
    act(() => { vi.advanceTimersByTime(DIFF_BLINK_INTERVAL_MS * 5); });
    expect(status).toHaveTextContent("기준선 (A)");

    // Resuming starts a new interval; unmount must clear exactly that one.
    fireEvent.click(screen.getByRole("button", { name: "▶ 자동 깜빡임 시작" }));
    expect(setIntervalSpy).toHaveBeenCalledTimes(2);
    act(() => { vi.advanceTimersByTime(DIFF_BLINK_INTERVAL_MS); });
    expect(status).toHaveTextContent("현재 (B)");
    const secondIntervalId: unknown = setIntervalSpy.mock.results[1]?.value;
    clearIntervalSpy.mockClear();
    unmount();
    expect(clearIntervalSpy).toHaveBeenCalledWith(secondIntervalId);
    expect(() => act(() => { vi.advanceTimersByTime(DIFF_BLINK_INTERVAL_MS * 3); })).not.toThrow();
  });

  it("Blink mode: leaving blink mode stops the timer and a custom interval is clamped to >= 100ms", () => {
    vi.useFakeTimers();
    const setIntervalSpy = vi.spyOn(globalThis, "setInterval");
    const clearIntervalSpy = vi.spyOn(globalThis, "clearInterval");
    const { unmount } = renderModal({ initialMode: "blink", blinkIntervalMs: 10 });
    expect(blinkTab()).toHaveAttribute("aria-selected", "true");
    expect(setIntervalSpy.mock.calls[0]?.[1]).toBe(100);
    const status = screen.getByRole("status");
    act(() => { vi.advanceTimersByTime(99); });
    expect(status).toHaveTextContent("기준선 (A)");
    act(() => { vi.advanceTimersByTime(1); });
    expect(status).toHaveTextContent("현재 (B)");

    const intervalId: unknown = setIntervalSpy.mock.results[0]?.value;
    fireEvent.click(screen.getByRole("tab", { name: "슬라이더 커튼 (Swipe)" }));
    expect(clearIntervalSpy).toHaveBeenCalledWith(intervalId);
    expect(screen.queryByRole("status")).not.toBeInTheDocument();
    expect(screen.getByRole("slider", { name: "슬라이더 커튼 위치" })).toBeInTheDocument();
    unmount();
  });

  it("Heatmap (Diff) tab renders diffSrc only when it is provided", () => {
    const { unmount } = renderModal({ diffSrc: DIFF });
    const heatTab = screen.getByRole("tab", { name: "히트맵 (Diff)" });
    expect(screen.queryByRole("img", { name: "차이 히트맵" })).not.toBeInTheDocument();
    fireEvent.click(heatTab);
    expect(heatTab).toHaveAttribute("aria-selected", "true");
    expect(screen.getByRole("tabpanel", { name: "히트맵 (Diff)" })).toBeInTheDocument();
    expect(screen.getByRole("img", { name: "차이 히트맵" })).toHaveAttribute("src", DIFF);
    expect(screen.queryByRole("img", { name: "기준선 (A)" })).not.toBeInTheDocument();
    expect(screen.queryByRole("slider")).not.toBeInTheDocument();
    unmount();

    renderModal({ diffSrc: DIFF, initialMode: "heatmap" });
    expect(screen.getByRole("img", { name: "차이 히트맵" })).toHaveAttribute("src", DIFF);
  });

  it("omits the Heatmap tab without diffSrc and falls back to Swipe for initialMode=heatmap", () => {
    renderModal({ diffSrc: null, initialMode: "heatmap" });
    expect(screen.queryByRole("tab", { name: "히트맵 (Diff)" })).not.toBeInTheDocument();
    expect(screen.getByRole("tab", { name: "슬라이더 커튼 (Swipe)" })).toHaveAttribute("aria-selected", "true");
    expect(screen.queryByRole("img", { name: "차이 히트맵" })).not.toBeInTheDocument();
    expect(screen.getByRole("slider", { name: "슬라이더 커튼 위치" })).toBeInTheDocument();
  });

  it("zoom selector updates the zoom level and keeps it across mode switches", () => {
    const { container } = renderModal({ diffSrc: DIFF });
    const zoomGroup = screen.getByRole("group", { name: "확대 배율" });
    const canvas = container.querySelector<HTMLElement>(".diff-modal-canvas");
    expect(canvas).not.toBeNull();
    expect(within(zoomGroup).getAllByRole("button").map(button => button.textContent)).toEqual(["100%", "150%", "200%"]);
    expect(within(zoomGroup).getByRole("button", { name: "100%" })).toHaveAttribute("aria-pressed", "true");
    expect(canvas).toHaveAttribute("data-zoom", "100");
    expect(canvas?.style.width).toBe("100%");

    fireEvent.click(within(zoomGroup).getByRole("button", { name: "200%" }));
    expect(within(zoomGroup).getByRole("button", { name: "200%" })).toHaveAttribute("aria-pressed", "true");
    expect(within(zoomGroup).getByRole("button", { name: "100%" })).toHaveAttribute("aria-pressed", "false");
    expect(canvas).toHaveAttribute("data-zoom", "200");
    expect(canvas?.style.width).toBe("200%");

    fireEvent.click(screen.getByRole("tab", { name: "히트맵 (Diff)" }));
    expect(container.querySelector(".diff-modal-canvas")).toHaveAttribute("data-zoom", "200");

    fireEvent.click(within(zoomGroup).getByRole("button", { name: "150%" }));
    expect(container.querySelector(".diff-modal-canvas")).toHaveAttribute("data-zoom", "150");
    expect(within(zoomGroup).getByRole("button", { name: "150%" })).toHaveAttribute("aria-pressed", "true");
  });

  it("Escape key invokes onClose; other keys do not; the listener is removed on unmount", () => {
    const { onClose, unmount } = renderModal();
    fireEvent.keyDown(document, { key: "Enter" });
    expect(onClose).not.toHaveBeenCalled();
    fireEvent.keyDown(document, { key: "Escape" });
    expect(onClose).toHaveBeenCalledTimes(1);
    unmount();
    fireEvent.keyDown(document, { key: "Escape" });
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it("Escape uses the latest onClose prop after a re-render", () => {
    const first = vi.fn();
    const second = vi.fn();
    const { rerender } = render(<DiffCompareModal title="t" baselineSrc={BASE} currentSrc={CUR} onClose={first} />);
    rerender(<DiffCompareModal title="t" baselineSrc={BASE} currentSrc={CUR} onClose={second} />);
    fireEvent.keyDown(document, { key: "Escape" });
    expect(first).not.toHaveBeenCalled();
    expect(second).toHaveBeenCalledTimes(1);
  });

  it("close button and backdrop click invoke onClose, but clicks inside the dialog do not", () => {
    const { onClose } = renderModal();
    fireEvent.click(screen.getByRole("dialog"));
    fireEvent.click(screen.getByRole("img", { name: "현재 (B)" }));
    fireEvent.click(screen.getByRole("tab", { name: "플리커 (Blink A↔B)" }));
    expect(onClose).not.toHaveBeenCalled();

    fireEvent.click(screen.getByRole("button", { name: "비교 창 닫기" }));
    expect(onClose).toHaveBeenCalledTimes(1);
    fireEvent.click(screen.getByTestId("diff-modal-backdrop"));
    expect(onClose).toHaveBeenCalledTimes(2);
  });
});

// ---------------------------------------------------------------------------
// RunDiffReport integration
// ---------------------------------------------------------------------------

const RUN_ID = "a".repeat(32);
const OTHER_RUN_ID = "b".repeat(32);
const SLUG = "proj-a";

function roi(name: string, status: QaRoiResult["status"]): QaRoiResult {
  return { name, region: { x: 1, y: 2, width: 30, height: 40 }, status };
}

function step(overrides: Partial<QaStepResult> & Pick<QaStepResult, "step_index" | "name">): QaStepResult {
  return {
    success: true,
    reason: "OK",
    error: null,
    attempts: 1,
    elapsed_s: 1.5,
    detected_state: "lobby",
    screenshot_artifact: null,
    baseline_artifact: null,
    full_diff: null,
    rois: [],
    ...overrides,
  };
}

/** 4 steps: #1 unchanged (compare-able), #2 full-screen change (compare-able + diff), #3 failed, #4 ROI regression. */
function fixtureSteps(): QaStepResult[] {
  return [
    step({ step_index: 1, name: "home", baseline_artifact: "s1_base.png", screenshot_artifact: "s1_cur.png", rois: [roi("gold", "UNCHANGED"), roi("banner", "EXPECTED_CHANGE")] }),
    step({
      step_index: 2,
      name: "open_shop",
      baseline_artifact: "s2_base.png",
      screenshot_artifact: "s2_cur.png",
      full_diff: { visual_similarity: 0.82, changed_pixel_ratio: 0.12, size_mismatch: false, visual_changed: true, diff_artifact: "s2_diff.png" },
    }),
    step({ step_index: 3, name: "battle", success: false, reason: "TIMEOUT", error: "state not reached" }),
    step({ step_index: 4, name: "inventory", rois: [roi("slot", "REGRESSION")] }),
  ];
}

function report(overrides: Partial<QaRunReport> = {}): QaRunReport {
  return {
    run_id: RUN_ID,
    mode: "compare",
    scenario_filename: "shop.yaml",
    scenario_name: "shop",
    serial: "emulator-5554",
    package_name: "com.example.game",
    baseline_run_id: "c".repeat(32),
    run_ocr: false,
    ocr_language: "kor+eng",
    created_at: "2026-12-07T00:00:00Z",
    finished_at: "2026-12-07T00:01:00Z",
    steps: fixtureSteps(),
    summary: {
      status: "REGRESSION",
      headline: "회귀 1건",
      total_steps: 4,
      passed_steps: 3,
      total_rois: 3,
      unchanged_rois: 1,
      ui_changed_rois: 0,
      data_changed_rois: 0,
      regression_rois: 1,
      expected_change_rois: 1,
      screen_changed_steps: 1,
      missing_baseline_steps: 0,
      has_changes: true,
    },
    platform: "android",
    ...overrides,
  };
}

function stepHeading(index: number, name: string) {
  return screen.queryByRole("heading", { level: 3, name: `Step #${index}: ${name}` });
}

function stepArticle(index: number, name: string): HTMLElement {
  const article = stepHeading(index, name)?.closest("article");
  if (!article) throw new Error(`step article #${index} not found`);
  return article;
}

const COMPARE_BUTTON = "확대 비교 (슬라이더/블링크)";

describe("isStepChangedOrFailed", () => {
  it("flags failed steps, full-screen visual changes and changed/regressed/uncaptured ROIs only", () => {
    const [unchanged, screenChanged, failed, regression] = fixtureSteps();
    if (!unchanged || !screenChanged || !failed || !regression) throw new Error("fixture");
    expect(isStepChangedOrFailed(unchanged)).toBe(false);
    expect(isStepChangedOrFailed(screenChanged)).toBe(true);
    expect(isStepChangedOrFailed(failed)).toBe(true);
    expect(isStepChangedOrFailed(regression)).toBe(true);
    for (const status of ["DATA_CHANGED", "UI_CHANGED", "NO_CAPTURE", "ERROR"]) {
      expect(isStepChangedOrFailed(step({ step_index: 9, name: "x", rois: [roi("r", status)] }))).toBe(true);
    }
    for (const status of ["UNCHANGED", "EXPECTED_CHANGE", "BASELINE", "NO_BASELINE"]) {
      expect(isStepChangedOrFailed(step({ step_index: 9, name: "x", rois: [roi("r", status)] }))).toBe(false);
    }
  });
});

describe("RunDiffReport changed/regression filter", () => {
  it("shows the count badge and keeps every step visible by default", () => {
    render(<RunDiffReport report={report()} onSelectRun={vi.fn()} />);
    const checkbox = screen.getByRole("checkbox", { name: "변경/회귀 스텝만 보기" });
    expect(checkbox).not.toBeChecked();
    expect(screen.getByText("변경/회귀 3건 / 전체 4건")).toBeInTheDocument();
    expect(screen.getAllByRole("heading", { level: 3 })).toHaveLength(4);
    expect(stepHeading(1, "home")).toBeInTheDocument();
    expect(stepHeading(2, "open_shop")).toBeInTheDocument();
    expect(stepHeading(3, "battle")).toBeInTheDocument();
    expect(stepHeading(4, "inventory")).toBeInTheDocument();
  });

  it("when checked hides unchanged steps while retaining failed/changed/regression steps, and restores on uncheck", () => {
    render(<RunDiffReport report={report()} onSelectRun={vi.fn()} />);
    const checkbox = screen.getByRole("checkbox", { name: "변경/회귀 스텝만 보기" });
    fireEvent.click(checkbox);
    expect(checkbox).toBeChecked();
    expect(stepHeading(1, "home")).not.toBeInTheDocument();
    expect(stepHeading(2, "open_shop")).toBeInTheDocument();
    expect(stepHeading(3, "battle")).toBeInTheDocument();
    expect(stepHeading(4, "inventory")).toBeInTheDocument();
    expect(screen.getAllByRole("heading", { level: 3 })).toHaveLength(3);
    // The badge always reports totals for the whole run, not the filtered view.
    expect(screen.getByText("변경/회귀 3건 / 전체 4건")).toBeInTheDocument();
    expect(screen.queryByText("변경·회귀·실패 스텝이 없습니다.")).not.toBeInTheDocument();

    fireEvent.click(checkbox);
    expect(checkbox).not.toBeChecked();
    expect(screen.getAllByRole("heading", { level: 3 })).toHaveLength(4);
    expect(stepHeading(1, "home")).toBeInTheDocument();
  });

  it("honours defaultChangesOnly and shows the empty state when nothing changed", () => {
    const [unchanged] = fixtureSteps();
    if (!unchanged) throw new Error("fixture");
    render(<RunDiffReport report={report({ steps: [unchanged] })} onSelectRun={vi.fn()} defaultChangesOnly />);
    expect(screen.getByRole("checkbox", { name: "변경/회귀 스텝만 보기" })).toBeChecked();
    expect(screen.getByText("변경/회귀 0건 / 전체 1건")).toBeInTheDocument();
    expect(screen.getByText("변경·회귀·실패 스텝이 없습니다.")).toBeInTheDocument();
    expect(screen.queryAllByRole("heading", { level: 3 })).toHaveLength(0);
  });
});

describe("RunDiffReport → DiffCompareModal", () => {
  it("renders the compare button only for steps with both baseline and current artifacts", () => {
    render(<RunDiffReport report={report()} onSelectRun={vi.fn()} />);
    expect(screen.getAllByRole("button", { name: COMPARE_BUTTON })).toHaveLength(2);
    expect(within(stepArticle(1, "home")).getByRole("button", { name: COMPARE_BUTTON })).toHaveAttribute("aria-haspopup", "dialog");
    expect(within(stepArticle(2, "open_shop")).getByRole("button", { name: COMPARE_BUTTON })).toBeInTheDocument();
    expect(within(stepArticle(3, "battle")).queryByRole("button", { name: COMPARE_BUTTON })).not.toBeInTheDocument();
    expect(within(stepArticle(4, "inventory")).queryByRole("button", { name: COMPARE_BUTTON })).not.toBeInTheDocument();
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("opens the modal with project-scoped artifact URLs and keeps it open across re-renders of the same step", () => {
    const onSelectRun = vi.fn();
    const { rerender } = render(<RunDiffReport report={report()} onSelectRun={onSelectRun} projectSlug={SLUG} />);
    fireEvent.click(within(stepArticle(2, "open_shop")).getByRole("button", { name: COMPARE_BUTTON }));

    let dialog = screen.getByRole("dialog", { name: "Step #2: open_shop" });
    expect(dialog).toHaveAttribute("aria-modal", "true");
    const baselineUrl = api.qaRunArtifactUrl(RUN_ID, "s2_base.png", SLUG);
    const currentUrl = api.qaRunArtifactUrl(RUN_ID, "s2_cur.png", SLUG);
    expect(baselineUrl).toContain("project_slug=proj-a");
    expect(within(dialog).getByRole("img", { name: "기준선 (A)" })).toHaveAttribute("src", baselineUrl);
    expect(within(dialog).getByRole("img", { name: "현재 (B)" })).toHaveAttribute("src", currentUrl);

    // Step #2 has a full-screen diff, so the heatmap tab is available and points at that artifact.
    fireEvent.click(within(dialog).getByRole("tab", { name: "히트맵 (Diff)" }));
    expect(within(dialog).getByRole("img", { name: "차이 히트맵" })).toHaveAttribute("src", api.qaRunArtifactUrl(RUN_ID, "s2_diff.png", SLUG));

    // A fresh but equivalent report object (e.g. a poll refresh) must not close or reset the modal.
    rerender(<RunDiffReport report={report()} onSelectRun={onSelectRun} projectSlug={SLUG} />);
    dialog = screen.getByRole("dialog", { name: "Step #2: open_shop" });
    expect(within(dialog).getByRole("tab", { name: "히트맵 (Diff)" })).toHaveAttribute("aria-selected", "true");
    rerender(<RunDiffReport report={report()} onSelectRun={onSelectRun} projectSlug={SLUG} busy />);
    expect(screen.getByRole("dialog", { name: "Step #2: open_shop" })).toBeInTheDocument();

    // Toggling the filter keeps the (changed) step and therefore the modal.
    fireEvent.click(screen.getByRole("checkbox", { name: "변경/회귀 스텝만 보기" }));
    expect(screen.getByRole("dialog", { name: "Step #2: open_shop" })).toBeInTheDocument();
    expect(screen.getAllByRole("dialog")).toHaveLength(1);
  });

  it("closes via the close button / Escape, and omits the heatmap tab for steps without a diff artifact", () => {
    render(<RunDiffReport report={report()} onSelectRun={vi.fn()} />);
    fireEvent.click(within(stepArticle(1, "home")).getByRole("button", { name: COMPARE_BUTTON }));
    const dialog = screen.getByRole("dialog", { name: "Step #1: home" });
    expect(within(dialog).queryByRole("tab", { name: "히트맵 (Diff)" })).not.toBeInTheDocument();
    expect(within(dialog).getByRole("img", { name: "기준선 (A)" })).toHaveAttribute("src", api.qaRunArtifactUrl(RUN_ID, "s1_base.png"));
    fireEvent.click(within(dialog).getByRole("button", { name: "비교 창 닫기" }));
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();

    fireEvent.click(within(stepArticle(2, "open_shop")).getByRole("button", { name: COMPARE_BUTTON }));
    expect(screen.getByRole("dialog", { name: "Step #2: open_shop" })).toBeInTheDocument();
    fireEvent.keyDown(document, { key: "Escape" });
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("closes the modal instead of showing stale images when a different run report is rendered", () => {
    const { rerender } = render(<RunDiffReport report={report()} onSelectRun={vi.fn()} />);
    fireEvent.click(within(stepArticle(2, "open_shop")).getByRole("button", { name: COMPARE_BUTTON }));
    expect(screen.getByRole("dialog")).toBeInTheDocument();
    rerender(<RunDiffReport report={report({ run_id: OTHER_RUN_ID })} onSelectRun={vi.fn()} />);
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    expect(stepHeading(2, "open_shop")).toBeInTheDocument();
  });

  it("disables baseline promotion on CANCELLED compare runs", () => {
    const onPromoteBaseline = vi.fn();
    const cancelled = report({
      steps: [step({ step_index: 1, name: "lobby" })],
      summary: {
        status: "CANCELLED",
        headline: "실행 취소됨",
        total_steps: 1,
        passed_steps: 0,
        total_rois: 0,
        unchanged_rois: 0,
        ui_changed_rois: 0,
        data_changed_rois: 0,
        regression_rois: 0,
        expected_change_rois: 0,
        screen_changed_steps: 0,
        missing_baseline_steps: 0,
        has_changes: false,
      },
    });
    render(<RunDiffReport report={cancelled} onSelectRun={() => {}} onPromoteBaseline={onPromoteBaseline} />);
    const promoteBtn = screen.getByRole("button", { name: "지금 화면을 새 기준으로" });
    expect(promoteBtn).toBeDisabled();
  });
});

// ---------------------------------------------------------------------------
// ApiClient M4 batch job methods
// ---------------------------------------------------------------------------

const ORIGIN = "http://127.0.0.1:8001";

function job(overrides: Partial<QaBatchJob> = {}): QaBatchJob {
  return {
    job_id: "job-1",
    status: "QUEUED",
    serial: "emulator-5554",
    platform: "android",
    project_slug: null,
    scenario_filenames: ["a.yaml", "b.yaml"],
    mode: "compare",
    package_name: null,
    baseline_run_id: null,
    restart_app: true,
    dismiss_popups: true,
    run_ocr: false,
    ocr_language: "kor+eng",
    repeat_count: 1,
    total_scenarios: 2,
    completed_scenarios: 0,
    current_scenario: null,
    current_step_index: null,
    current_step_total: null,
    current_step_name: null,
    run_ids: [],
    results: [],
    error: null,
    created_at: "2026-12-07T00:00:00Z",
    started_at: null,
    finished_at: null,
    ...overrides,
  };
}

function client(body: unknown, status = 200) {
  const fetcher = vi.fn<typeof fetch>().mockImplementation(async () => Response.json(body, { status }));
  return { fetcher, client: new ApiClient(ORIGIN, fetcher) };
}

function lastCall(fetcher: Mock<typeof fetch>): { url: URL; init: RequestInit } {
  const call = fetcher.mock.calls.at(-1);
  if (!call) throw new Error("fetch was not called");
  const [input, init] = call;
  return { url: new URL(input instanceof Request ? input.url : String(input)), init: init ?? {} };
}

describe("ApiClient M4 batch QA jobs", () => {
  it("createQaJob POSTs the JSON payload to /api/v1/qa-runs/jobs and accepts 202", async () => {
    const created = job();
    const { fetcher, client: c } = client(created, 202);
    const payload: QaBatchJobCreateRequest = { serial: "emulator-5554", scenario_filenames: ["a.yaml", "b.yaml"], mode: "compare", project_slug: SLUG, restart_app: true };
    await expect(c.createQaJob(payload)).resolves.toEqual(created);
    expect(fetcher).toHaveBeenCalledTimes(1);
    const { url, init } = lastCall(fetcher);
    expect(url.href).toBe(`${ORIGIN}/api/v1/qa-runs/jobs`);
    expect(init.method).toBe("POST");
    expect(new Headers(init.headers).get("Content-Type")).toBe("application/json");
    expect(JSON.parse(String(init.body))).toEqual(payload);
    expect(init.credentials).toBe("omit");
  });

  it("createQaJob accepts 200 but rejects an unexpected 2xx status as a contract error", async () => {
    await expect(client(job(), 200).client.createQaJob({ serial: "s", scenario_filenames: ["a.yaml"], mode: "baseline" })).resolves.toMatchObject({ job_id: "job-1" });
    await expect(client(job(), 201).client.createQaJob({ serial: "s", scenario_filenames: ["a.yaml"], mode: "baseline" })).rejects.toMatchObject({ status: 201, code: "CONTRACT_ERROR" });
  });

  it("createQaJob surfaces the backend error envelope (e.g. 409 device busy)", async () => {
    const { client: c } = client({ error: { code: "DEVICE_BUSY", message: "busy", details: [], request_id: "req-1" } }, 409);
    await expect(c.createQaJob({ serial: "s", scenario_filenames: ["a.yaml"], mode: "compare" })).rejects.toMatchObject({ status: 409, code: "DEVICE_BUSY", requestId: "req-1" });
  });

  it("listQaJobs GETs /api/v1/qa-runs/jobs with an optional project_slug query", async () => {
    const list = { items: [job()], active_serials: ["emulator-5554"] };
    const { fetcher, client: c } = client(list);
    await expect(c.listQaJobs()).resolves.toEqual(list);
    let { url, init } = lastCall(fetcher);
    expect(url.href).toBe(`${ORIGIN}/api/v1/qa-runs/jobs`);
    expect(init.method).toBe("GET");
    expect(init.body).toBeUndefined();

    await c.listQaJobs(undefined, SLUG);
    ({ url } = lastCall(fetcher));
    expect(url.pathname).toBe("/api/v1/qa-runs/jobs");
    expect(url.searchParams.get("project_slug")).toBe(SLUG);

    await c.listQaJobs(undefined, "");
    ({ url } = lastCall(fetcher));
    expect(url.search).toBe("");
    await c.listQaJobs(undefined, null);
    ({ url } = lastCall(fetcher));
    expect(url.search).toBe("");
  });

  it("getQaJob GETs the encoded job path with an optional project_slug query", async () => {
    const { fetcher, client: c } = client(job({ job_id: "job/1" }));
    await expect(c.getQaJob("job/1")).resolves.toMatchObject({ job_id: "job/1" });
    let { url, init } = lastCall(fetcher);
    expect(url.href).toBe(`${ORIGIN}/api/v1/qa-runs/jobs/job%2F1`);
    expect(init.method).toBe("GET");

    await c.getQaJob("job-1", undefined, SLUG);
    ({ url } = lastCall(fetcher));
    expect(url.pathname).toBe("/api/v1/qa-runs/jobs/job-1");
    expect(url.searchParams.get("project_slug")).toBe(SLUG);
  });

  it("forwards the caller's AbortSignal to fetch", async () => {
    const { fetcher, client: c } = client(job());
    const controller = new AbortController();
    await c.getQaJob("job-1", controller.signal);
    const { init } = lastCall(fetcher);
    expect(init.signal).toBeInstanceOf(AbortSignal);
    expect(init.signal?.aborted).toBe(false);
  });

  it("cancelQaJob POSTs /cancel with a JSON {} body and an optional project_slug query", async () => {
    const cancelling = job({ status: "CANCELLING" });
    const { fetcher, client: c } = client(cancelling, 202);
    await expect(c.cancelQaJob("job-1")).resolves.toEqual(cancelling);
    let { url, init } = lastCall(fetcher);
    expect(url.href).toBe(`${ORIGIN}/api/v1/qa-runs/jobs/job-1/cancel`);
    expect(init.method).toBe("POST");
    expect(init.body).toBe("{}");
    expect(new Headers(init.headers).get("Content-Type")).toBe("application/json");

    await c.cancelQaJob("job 1", undefined, SLUG);
    ({ url, init } = lastCall(fetcher));
    expect(url.pathname).toBe("/api/v1/qa-runs/jobs/job%201/cancel");
    expect(url.searchParams.get("project_slug")).toBe(SLUG);
    expect(init.body).toBe("{}");
  });

  it("cancelQaJob accepts 200 and rejects an unexpected 204", async () => {
    await expect(client(job({ status: "CANCELLED" }), 200).client.cancelQaJob("job-1")).resolves.toMatchObject({ status: "CANCELLED" });
    const fetcher = vi.fn<typeof fetch>().mockImplementation(async () => new Response(null, { status: 204 }));
    await expect(new ApiClient(ORIGIN, fetcher).cancelQaJob("job-1")).rejects.toMatchObject({ status: 204, code: "CONTRACT_ERROR" });
  });

  it("qaJobEventsUrl builds the SSE URL with and without project_slug", () => {
    const fetcher = vi.fn<typeof fetch>();
    const c = new ApiClient(ORIGIN, fetcher);
    expect(c.qaJobEventsUrl("job-1")).toBe(`${ORIGIN}/api/v1/qa-runs/jobs/job-1/events`);
    expect(c.qaJobEventsUrl("job-1", null)).toBe(`${ORIGIN}/api/v1/qa-runs/jobs/job-1/events`);
    expect(c.qaJobEventsUrl("job-1", "")).toBe(`${ORIGIN}/api/v1/qa-runs/jobs/job-1/events`);
    expect(c.qaJobEventsUrl("job-1", SLUG)).toBe(`${ORIGIN}/api/v1/qa-runs/jobs/job-1/events?project_slug=${SLUG}`);
    expect(c.qaJobEventsUrl("job/1", SLUG)).toBe(`${ORIGIN}/api/v1/qa-runs/jobs/job%2F1/events?project_slug=${SLUG}`);
    expect(fetcher).not.toHaveBeenCalled();
  });
});
