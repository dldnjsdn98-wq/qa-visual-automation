import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { setUiScaleModeInScenario } from "../components/live/live-helpers";
import { RunDiffReport } from "../components/live/run-diff-report";
import { RunExecutionPanel } from "../components/live/run-execution-panel";
import { ScenariosView, hasUiScaleModeKey, readUiScaleMode } from "../components/scenarios";
import { api } from "../lib/api";
import type { QaRunListItem, QaRunReport } from "../lib/types";

describe("Cross-device Phase 3 UI rendering", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  const crossReport: QaRunReport = {
    run_id: "crossrun1234567890",
    mode: "compare",
    scenario_filename: "tablet_flow.yaml",
    scenario_name: "Tablet Flow",
    serial: "phone-20x9",
    package_name: "com.demo.game",
    baseline_run_id: "base16x10abcdef12",
    platform: "android",
    screen_size: { width: 1080, height: 2400 },
    baseline_screen_size: { width: 1904, height: 3040 },
    aspect_ratio_bucket: "portrait_20x9",
    ui_scale_mode: "match_width",
    cross_device_aspect_mismatch: true,
    run_ocr: true,
    ocr_language: "ko",
    created_at: "2026-12-11T01:00:00Z",
    finished_at: "2026-12-11T01:00:05Z",
    steps: [
      {
        step_index: 1,
        name: "tap_start",
        success: true,
        reason: "step_succeeded",
        error: null,
        attempts: 1,
        elapsed_s: 0.4,
        detected_state: "lobby",
        tap_mode: "visual_target",
        tap_target_score: 0.94,
        screenshot_artifact: "step_01_cur.png",
        baseline_artifact: "step_01_base.png",
        full_diff: {
          visual_similarity: 0.42,
          changed_pixel_ratio: 0.58,
          size_mismatch: true,
          aspect_ratio_mismatch: true,
          visual_changed: false,
          diff_artifact: "diff_step_01_full.png",
        },
        rois: [
          {
            name: "hud_box",
            region: { x: 100, y: 100, width: 200, height: 80 },
            status: "CROSS_DEVICE_UNVERIFIED",
            visual_similarity: null,
            changed_pixel_ratio: null,
            visual_changed: false,
            baseline_text: null,
            current_text: null,
            reason: "aspect ratio mismatch between baseline and current device; visual diff skipped",
          },
        ],
      },
      {
        step_index: 2,
        name: "tap_shop",
        success: true,
        reason: "step_succeeded",
        error: null,
        attempts: 1,
        elapsed_s: 0.3,
        detected_state: "shop",
        tap_mode: "coordinate_fallback",
        tap_target_score: 0.41,
        screenshot_artifact: null,
        baseline_artifact: null,
        full_diff: null,
        rois: [],
      },
    ],
    summary: {
      status: "UNCHANGED",
      headline: "변경 없음",
      total_steps: 2,
      passed_steps: 2,
      total_rois: 1,
      unchanged_rois: 0,
      ui_changed_rois: 0,
      data_changed_rois: 0,
      regression_rois: 0,
      expected_change_rois: 0,
      cross_device_unverified_rois: 1,
      screen_changed_steps: 0,
      missing_baseline_steps: 0,
      has_changes: false,
    },
  };

  it("renders tap_mode badges, scale mode, cross-aspect notice, and CROSS_DEVICE_UNVERIFIED badge", () => {
    render(<RunDiffReport report={crossReport} onSelectRun={vi.fn()} />);

    expect(screen.getByText(/match_width/)).toBeTruthy();
    expect(screen.getByRole("note").textContent).toContain("1904×3040");
    expect(screen.getByRole("note").textContent).toContain("1080×2400");
    expect(screen.getByText("비주얼 타깃 탭 94%")).toBeTruthy();
    expect(screen.getByText("좌표 폴백")).toBeTruthy();
    expect(screen.getByText("화면비 상이 (픽셀 비교 보류)")).toBeTruthy();

    const roiBadge = screen.getByText("교차 기기 미검증 (CROSS_DEVICE_UNVERIFIED)");
    expect(roiBadge.className).toContain("roi-status-cross_device_unverified");
    // Not counted as changed/regression step under filter
    expect(screen.getByText("변경/회귀 0건 / 전체 2건")).toBeTruthy();
  });

  it("shows baseline resolution in RunExecutionPanel option while keeping pin prefix", () => {
    const runs: QaRunListItem[] = [
      {
        run_id: "base20x91234",
        mode: "baseline",
        scenario_filename: "tablet_flow.yaml",
        scenario_name: "Tablet Flow",
        serial: "phone-20x9",
        package_name: "com.demo.game",
        baseline_run_id: null,
        platform: "android",
        screen_size: { width: 1080, height: 2400 },
        pinned: true,
        status: "BASELINE_SAVED",
        headline: "기준선 저장 완료",
        has_changes: false,
        total_steps: 2,
        passed_steps: 2,
        total_rois: 1,
        regression_rois: 0,
        created_at: "2026-12-11T01:00:00Z",
        finished_at: "2026-12-11T01:00:05Z",
      },
    ];
    render(
      <RunExecutionPanel
        scenarios={[
          {
            filename: "tablet_flow.yaml",
            name: "Tablet Flow",
            valid: true,
            error: null,
            state_count: 2,
            step_count: 2,
            format: "yaml",
            updated_at: "2026-12-11T01:00:00Z",
            size_bytes: 512,
          },
        ]}
        selectedScenario="tablet_flow.yaml"
        onScenarioChange={vi.fn()}
        selectedSerial="phone-20x9"
        activePlatform="android"
        baselineCandidates={runs}
        latestBaselines={{ "tablet_flow.yaml": "base20x91234" }}
        activeBaseline={{ runId: "base20x91234", pinned: true }}
        baselineRunId=""
        onBaselineRunIdChange={vi.fn()}
        runOcr={true}
        onRunOcrChange={vi.fn()}
        ocrLanguage="ko"
        onOcrLanguageChange={vi.fn()}
        repeatCount={1}
        onRepeatCountChange={vi.fn()}
        busy={false}
        onExecuteRun={vi.fn()}
        onRefresh={vi.fn()}
      />,
    );

    const opt = screen.getByRole("option", { name: /📌 고정 · base20x9.*1080×2400/ });
    expect(opt).toBeTruthy();
  });

  it("reads and updates ui_scale_mode in YAML/JSON helpers including unknown values", () => {
    const yaml = "name: demo\nstates: []\nsteps: []\n";
    expect(readUiScaleMode(yaml, "yaml")).toBeNull();
    expect(hasUiScaleModeKey(yaml, "yaml")).toBe(false);

    const updatedYaml = setUiScaleModeInScenario(yaml, "yaml", "match_width");
    expect(updatedYaml).toContain("ui_scale_mode: match_width");
    expect(readUiScaleMode(updatedYaml, "yaml")).toBe("match_width");
    expect(hasUiScaleModeKey(updatedYaml, "yaml")).toBe(true);

    const replacedYaml = setUiScaleModeInScenario(updatedYaml, "yaml", "expand");
    expect(replacedYaml).toContain("ui_scale_mode: expand");
    expect(replacedYaml).not.toContain("match_width");

    const unknownYaml = "name: demo\nui_scale_mode: custom_unknown\nstates: []\nsteps: []\n";
    expect(readUiScaleMode(unknownYaml, "yaml")).toBeNull();
    expect(hasUiScaleModeKey(unknownYaml, "yaml")).toBe(true);

    const json = JSON.stringify({ name: "demo", states: [], steps: [] }, null, 2);
    const updatedJson = setUiScaleModeInScenario(json, "json", "letterbox");
    expect(readUiScaleMode(updatedJson, "json")).toBe("letterbox");
    expect(hasUiScaleModeKey(updatedJson, "json")).toBe(true);
  });

  it("edits ui_scale_mode and displays scale mode & tap_targets in ScenariosView validation", async () => {
    vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    vi.spyOn(api, "validateScenario").mockResolvedValue({
      valid: true,
      error: null,
      summary: { name: "demo", ambiguity_margin: 0.05, states: 2, steps: 2, ui_scale_mode: "match_width", tap_targets: 2 },
    });

    render(<ScenariosView />);
    const scaleSelect = screen.getByLabelText("다른 해상도 기기 맞춤") as HTMLSelectElement;
    expect(scaleSelect.value).toBe("");
    fireEvent.change(scaleSelect, { target: { value: "match_width" } });
    const textarea = screen.getByLabelText(/시나리오 내용/) as HTMLTextAreaElement;
    expect(textarea.value).toContain("ui_scale_mode: match_width");

    fireEvent.click(screen.getByRole("button", { name: "실행 없이 검증하기" }));
    const banner = await screen.findByText(/유효함 · 상태 2개 · 스텝 2개/);
    expect(banner.textContent).toContain("스케일 match_width");
    expect(banner.textContent).toContain("타깃 탭 2개");
  });
});
