import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import {
  DEFAULT_DEMO_APK_PATH,
  LiveManagerView,
  appendWatchRegionToScenario,
  computeRoiFromDrag,
  computeTapPoint,
  formatSimilarityPercent,
} from "../components/live-manager";
import Workspace from "../components/workspace";
import { api } from "../lib/api";
import type { DeviceList, DevicePackages, QaRunList, QaRunReport, ScenarioDetail, ScenarioListItem } from "../lib/types";

afterEach(() => {
  window.location.hash = "";
  cleanup();
  vi.restoreAllMocks();
});

const devicesFixture: DeviceList = {
  adb_available: true,
  adb_path: "C:/platform-tools/adb.exe",
  devices: [{ serial: "OPD2413", state: "device", model: "CPH2413" }],
};

const packagesFixture: DevicePackages = {
  packages: ["com.qavisual.startapquest", "com.example.other"],
  foreground_package: "com.qavisual.startapquest",
};

const scenarioListFixture: ScenarioListItem[] = [
  {
    filename: "demo_star_tap.yaml",
    format: "yaml",
    name: "demo_star_tap",
    state_count: 3,
    step_count: 2,
    valid: true,
    error: null,
    updated_at: "2026-11-30T00:00:00+00:00",
    size_bytes: 320,
  },
];

const scenarioDetailFixture: ScenarioDetail = {
  filename: "demo_star_tap.yaml",
  format: "yaml",
  content: `name: demo_star_tap
states:
  - name: lobby
    anchors:
      - name: play
        role: required
        kind: ocr
        ocr_text: "PLAY"
steps:
  - name: open_shop
    action: {kind: tap, x: 540, y: 1600}
    expected_after_states: [shop]
    polling: {timeout_s: 8.0, interval_s: 0.5, max_attempts: 16}
  - name: back_to_lobby
    action: {kind: keyevent, keycode: BACK}
    expected_after_states: [lobby]
`,
  parsed_summary: { name: "demo_star_tap", ambiguity_margin: 0.05, states: 1, steps: 2 },
  valid: true,
  error: null,
  updated_at: "2026-11-30T00:00:00+00:00",
};

const qaRunsEmpty: QaRunList = { items: [], latest_baselines: {} };

const compareReportFixture: QaRunReport = {
  run_id: "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
  mode: "compare",
  scenario_filename: "demo_star_tap.yaml",
  scenario_name: "demo_star_tap",
  serial: "OPD2413",
  package_name: "com.qavisual.startapquest",
  baseline_run_id: "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  run_ocr: true,
  ocr_language: "ko",
  created_at: "2026-11-30T12:00:00+00:00",
  finished_at: "2026-11-30T12:00:02+00:00",
  steps: [
    {
      step_index: 1,
      name: "open_shop",
      success: true,
      skipped: false,
      reason: "step_succeeded",
      error: null,
      attempts: 1,
      elapsed_s: 0.42,
      detected_state: "shop",
      screenshot_artifact: "step_01_open_shop.png",
      baseline_artifact: "baseline_step_01_open_shop.png",
      full_diff: {
        visual_similarity: 0.9123,
        changed_pixel_ratio: 0.0877,
        size_mismatch: false,
        visual_changed: true,
        diff_artifact: "diff_step_01_full.png",
      },
      rois: [
        {
          name: "gold_label",
          region: { x: 100, y: 40, width: 200, height: 60 },
          status: "DATA_CHANGED",
          baseline_text: "300 G",
          current_text: "450 G",
          visual_similarity: 0.88,
          changed_pixel_ratio: 0.12,
          baseline_artifact: "baseline_roi_step_01_gold_label.png",
          current_artifact: "roi_step_01_gold_label.png",
          diff_artifact: "diff_step_01_gold_label.png",
          reason: "text changed",
        },
      ],
    },
  ],
  summary: {
    status: "CHANGED",
    headline: "기존과 달라진 점: 데이터 변경 1개, UI 변경 0개, 예상된 변경 0개, 전체화면 변경 스텝 1개",
    total_steps: 1,
    passed_steps: 1,
    total_rois: 1,
    unchanged_rois: 0,
    ui_changed_rois: 0,
    data_changed_rois: 1,
    regression_rois: 0,
    expected_change_rois: 0,
    screen_changed_steps: 1,
    missing_baseline_steps: 0,
    has_changes: true,
  },
};

function stubDefaultApis() {
  vi.spyOn(api, "listDevices").mockResolvedValue(devicesFixture);
  vi.spyOn(api, "listDevicePackages").mockResolvedValue(packagesFixture);
  vi.spyOn(api, "listScenarios").mockResolvedValue(scenarioListFixture);
  vi.spyOn(api, "getScenario").mockResolvedValue(scenarioDetailFixture);
  vi.spyOn(api, "listQaRuns").mockResolvedValue(qaRunsEmpty);
  vi.spyOn(api, "listRecordings").mockResolvedValue({ items: [] });
}

describe("LiveManagerView helpers", () => {
  it("computes clamped ROI rectangles and tap points from rendered image coordinates", () => {
    expect(computeRoiFromDrag({ x: 150, y: 200 }, { x: 50, y: 100 }, 540, 960, 1080, 1920)).toEqual({
      x: 100,
      y: 200,
      width: 200,
      height: 200,
    });
    expect(computeRoiFromDrag({ x: 10, y: 10 }, { x: 11, y: 11 }, 540, 960, 1080, 1920)).toBeNull();
    expect(computeTapPoint({ x: 270, y: 480 }, 540, 960, 1080, 1920)).toEqual({ x: 540, y: 960 });
    expect(formatSimilarityPercent(0.9123)).toBe("91.23%");
    expect(formatSimilarityPercent(null)).toBe("—");
  });

  it("appends watch_regions to YAML and JSON scenarios without breaking existing steps", () => {
    const updatedYaml = appendWatchRegionToScenario(
      scenarioDetailFixture.content,
      "yaml",
      {
        name: "gold_label",
        region: { x: 10, y: 20, width: 100, height: 40 },
        check_visual: true,
        visual_threshold: 0.98,
        check_ocr: true,
        expected_text: "300 G",
        expect_change: false,
      },
      1,
    );
    expect(updatedYaml).toContain('    watch_regions:\n      - name: "gold_label"');
    expect(updatedYaml).toContain("region: { x: 10, y: 20, width: 100, height: 40 }");
    expect(updatedYaml).toContain('expected_text: "300 G"');
    expect(updatedYaml.indexOf("watch_regions:")).toBeLessThan(updatedYaml.indexOf("- name: back_to_lobby"));

    const secondAppend = appendWatchRegionToScenario(
      updatedYaml,
      "yaml",
      {
        name: "shop_title",
        region: { x: 0, y: 0, width: 200, height: 50 },
        check_visual: true,
        visual_threshold: 0.95,
        check_ocr: false,
        expected_text: "",
        expect_change: true,
      },
      1,
    );
    expect(secondAppend.match(/watch_regions:/g)?.length).toBe(1);
    expect(secondAppend).toContain('- name: "shop_title"');
    expect(secondAppend).toContain("expect_change: true");

    const jsonDoc = JSON.stringify({
      name: "j",
      states: [],
      steps: [{ name: "s1", action: { kind: "noop" }, expected_after_states: ["home"] }],
    });
    const updatedJson = JSON.parse(
      appendWatchRegionToScenario(
        jsonDoc,
        "json",
        {
          name: "hud",
          region: { x: 1, y: 2, width: 30, height: 40 },
          check_visual: true,
          visual_threshold: 0.98,
          check_ocr: true,
          expected_text: "",
          expect_change: true,
        },
        1,
      ),
    );
    expect(updatedJson.steps[0].watch_regions).toHaveLength(1);
    expect(updatedJson.steps[0].watch_regions[0].expect_change).toBe(true);
  });
});

describe("LiveManagerView component", () => {
  it("renders workspace Live QA tab without requiring a Project", async () => {
    window.location.hash = "#/live";
    vi.spyOn(api, "list").mockResolvedValue({ items: [], total: 0, limit: 100, offset: 0 } as never);
    stubDefaultApis();
    render(<Workspace />);
    expect(await screen.findByRole("heading", { name: "라이브 QA" })).toBeVisible();
    expect((await screen.findAllByText(/com\.qavisual\.startapquest/))[0]).toBeVisible();
  });

  it("controls app launch, stop, and APK installation", async () => {
    stubDefaultApis();
    const launch = vi.spyOn(api, "launchDeviceApp").mockResolvedValue({
      serial: "OPD2413",
      package_name: "com.qavisual.startapquest",
      action: "start",
      ok: true,
    });
    const install = vi.spyOn(api, "installDeviceApk").mockResolvedValue({
      serial: "OPD2413",
      apk_path: DEFAULT_DEMO_APK_PATH,
      ok: true,
    });

    render(<LiveManagerView />);
    await waitFor(() =>
      expect(screen.getByLabelText("설치된 앱 / 대상 패키지")).toHaveValue("com.qavisual.startapquest"),
    );

    fireEvent.click(screen.getByRole("button", { name: "앱 시작" }));
    await waitFor(() => expect(launch).toHaveBeenCalledWith("OPD2413", "com.qavisual.startapquest", "start"));

    fireEvent.click(screen.getByRole("button", { name: "앱 종료" }));
    await waitFor(() => expect(launch).toHaveBeenCalledWith("OPD2413", "com.qavisual.startapquest", "stop"));

    fireEvent.click(screen.getByRole("button", { name: "APK 설치" }));
    await waitFor(() => expect(install).toHaveBeenCalledWith("OPD2413", DEFAULT_DEMO_APK_PATH));
    expect(await screen.findByText(/APK 설치 완료/)).toBeVisible();
  });

  it("supports drag ROI selection, template cropping, remote tap, and adding watch_regions", async () => {
    stubDefaultApis();
    const crop = vi.spyOn(api, "cropScenarioTemplate").mockResolvedValue({
      template_path: "templates/anchor_roi.png",
      width: 270,
      height: 480,
      sha256: "a".repeat(64),
    });
    const save = vi.spyOn(api, "saveScenario").mockResolvedValue(scenarioDetailFixture);
    const sendInput = vi.spyOn(api, "sendDeviceInput").mockResolvedValue({
      serial: "OPD2413",
      ok: true,
      action: { kind: "tap", x: 540, y: 960 },
    });

    render(<LiveManagerView />);
    const img = (await screen.findByAltText("OPD2413 실시간 기기 화면")) as HTMLImageElement;
    Object.defineProperty(img, "naturalWidth", { value: 1080, configurable: true });
    Object.defineProperty(img, "naturalHeight", { value: 1920, configurable: true });
    img.getBoundingClientRect = () => ({
      left: 0,
      top: 0,
      width: 540,
      height: 960,
      right: 540,
      bottom: 960,
      x: 0,
      y: 0,
      toJSON: () => ({}),
    });

    fireEvent.load(img);
    const stage = screen.getByRole("region", { name: "실시간 기기 화면 캔버스" });
    fireEvent.pointerDown(stage, { clientX: 50, clientY: 100 });
    fireEvent.pointerMove(stage, { clientX: 185, clientY: 340 });
    fireEvent.pointerUp(stage, { clientX: 185, clientY: 340 });

    expect(screen.getByLabelText("X")).toHaveValue(100);
    expect(screen.getByLabelText("Y")).toHaveValue(200);
    expect(screen.getByLabelText("WIDTH")).toHaveValue(270);
    expect(screen.getByLabelText("HEIGHT")).toHaveValue(480);

    fireEvent.click(screen.getByRole("button", { name: "템플릿 크롭 저장" }));
    await waitFor(() =>
      expect(crop).toHaveBeenCalledWith("OPD2413", "anchor_roi", { x: 100, y: 200, width: 270, height: 480 }),
    );
    expect(await screen.findByText("templates/anchor_roi.png")).toBeVisible();

    fireEvent.change(screen.getByLabelText("영역 이름"), { target: { value: "gold_hud" } });
    fireEvent.click(screen.getByRole("button", { name: "선택 시나리오에 감시 영역 추가 & 저장" }));
    await waitFor(() => expect(save).toHaveBeenCalledTimes(1));
    expect(save.mock.calls[0][1]).toContain('name: "gold_hud"');
    expect(await screen.findByText(/감시 영역 "gold_hud"을 추가·저장/)).toBeVisible();

    fireEvent.click(screen.getByRole("button", { name: "화면 누르기" }));
    fireEvent.pointerDown(stage, { clientX: 270, clientY: 480 });
    await waitFor(() => expect(sendInput).toHaveBeenCalledWith("OPD2413", { kind: "tap", x: 540, y: 960 }));
  });

  it("executes compare run and renders visual diff and ROI text changes", async () => {
    stubDefaultApis();
    const execute = vi.spyOn(api, "executeQaRun").mockResolvedValue(compareReportFixture);
    vi.spyOn(api, "listQaRuns")
      .mockResolvedValueOnce(qaRunsEmpty)
      .mockResolvedValueOnce({
        items: [
          {
            run_id: compareReportFixture.run_id,
            mode: "compare",
            scenario_filename: "demo_star_tap.yaml",
            scenario_name: "demo_star_tap",
            serial: "OPD2413",
            package_name: "com.qavisual.startapquest",
            baseline_run_id: "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            created_at: compareReportFixture.created_at,
            finished_at: compareReportFixture.finished_at,
            status: "CHANGED",
            headline: compareReportFixture.summary.headline,
            has_changes: true,
            total_steps: 1,
            passed_steps: 1,
            total_rois: 1,
            regression_rois: 0,
          },
        ],
        latest_baselines: {},
      });

    render(<LiveManagerView />);
    await waitFor(() => expect(screen.getByLabelText("실행할 시나리오")).toHaveValue("demo_star_tap.yaml"));
    await waitFor(() =>
      expect(screen.getByLabelText("설치된 앱 / 대상 패키지")).toHaveValue("com.qavisual.startapquest"),
    );

    fireEvent.click(screen.getByRole("button", { name: "비교 실행" }));
    await waitFor(() =>
      expect(execute).toHaveBeenCalledWith({
        serial: "OPD2413",
        scenario_filename: "demo_star_tap.yaml",
        package_name: "com.qavisual.startapquest",
        mode: "compare",
        baseline_run_id: null,
        run_ocr: true,
        ocr_language: "ko",
        repeat_count: 1,
      }),
    );

    expect(await screen.findByText(compareReportFixture.summary.headline, { selector: ".live-headline-banner strong" })).toBeVisible();
    expect(screen.getByText("데이터 변경 (DATA_CHANGED)")).toBeVisible();
    expect(screen.getByText("300 G")).toBeVisible();
    expect(screen.getByText("450 G")).toBeVisible();
    expect(screen.getByText("88.00%")).toBeVisible();
    expect(screen.getByAltText("open_shop 차이 히트맵")).toHaveAttribute(
      "src",
      expect.stringContaining("/api/v1/qa-runs/bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb/artifacts/diff_step_01_full.png"),
    );
  });

  it("shows an explicit notice when adb is unavailable", async () => {
    vi.spyOn(api, "listDevices").mockResolvedValue({
      adb_available: false,
      adb_path: null,
      devices: [],
      error: "adb missing",
    });
    vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    vi.spyOn(api, "listQaRuns").mockResolvedValue(qaRunsEmpty);
    vi.spyOn(api, "listRecordings").mockResolvedValue({ items: [] });
    render(<LiveManagerView />);
    expect(await screen.findByText(/ADB를 찾지 못했습니다/)).toBeVisible();
    expect(screen.getByText(/기기를 선택하면 실시간 화면이 표시됩니다/)).toBeVisible();
  });

  it("records start/stop, renders video player & step intervals, and exports YAML scenario", async () => {
    stubDefaultApis();
    const recId = "11223344556677889900aabbccddeeff";
    const startSpy = vi.spyOn(api, "startRecording").mockResolvedValue({
      recording_id: recId,
      name: "상점 녹화",
      serial: "OPD2413",
      package_name: "com.qavisual.startapquest",
      status: "recording",
      screen_width: 1920,
      screen_height: 1080,
      frame_interval_ms: 900,
      created_at: "2026-11-30T14:30:00+00:00",
      finished_at: null,
      duration_s: 0,
      video_artifact: null,
      initial_frame: "frame_0000.png",
      frames: [{ index: 0, timestamp_ms: 0, filename: "frame_0000.png", kind: "start", step_index: null, action_marker: null }],
      steps: [],
    });
    const completed = {
      recording_id: recId,
      name: "상점 녹화",
      serial: "OPD2413",
      package_name: "com.qavisual.startapquest",
      status: "completed",
      screen_width: 1920,
      screen_height: 1080,
      frame_interval_ms: 900,
      created_at: "2026-11-30T14:30:00+00:00",
      finished_at: "2026-11-30T14:30:04+00:00",
      duration_s: 3.4,
      video_artifact: "recording.webp",
      initial_frame: "frame_0000.png",
      frames: [
        { index: 0, timestamp_ms: 0, filename: "frame_0000.png", kind: "start", step_index: null, action_marker: null },
        { index: 1, timestamp_ms: 1400, filename: "step_01_before.png", kind: "action_before", step_index: 1, action_marker: { kind: "tap", x: 500, y: 300 } },
        { index: 2, timestamp_ms: 2000, filename: "step_01_after.png", kind: "action_after", step_index: 1, action_marker: null },
      ],
      steps: [
        {
          step_index: 1,
          name: "open_shop",
          timestamp_ms: 1400,
          after_timestamp_ms: 2000,
          delay_before_s: 1.4,
          action: { kind: "tap", x: 500, y: 300 },
          before_frame: "step_01_before.png",
          after_frame: "step_01_after.png",
          tap_crop: "step_01_tap_crop.png",
          tap_crop_region: { x: 420, y: 260, width: 160, height: 80 },
          after_anchor: "step_01_after_anchor.png",
          after_anchor_region: { x: 100, y: 100, width: 200, height: 100 },
          watch_regions: [],
        },
      ],
    };
    const stopSpy = vi.spyOn(api, "stopRecording").mockResolvedValue(completed);
    const updateSpy = vi.spyOn(api, "updateRecording").mockResolvedValue(completed);
    const exportSpy = vi.spyOn(api, "exportRecordingScenario").mockResolvedValue({
      filename: "rec_test.yaml",
      name: "상점 녹화",
      states: 1,
      steps: 1,
      valid: true,
    });

    render(<LiveManagerView />);
    await waitFor(() => expect(screen.getByLabelText("연결된 기기")).toHaveValue("OPD2413"));

    fireEvent.click(screen.getByRole("button", { name: "● 녹화 시작" }));
    await waitFor(() => expect(startSpy).toHaveBeenCalledTimes(1));

    fireEvent.click(await screen.findByRole("button", { name: "■ 녹화 끝내기" }));
    await waitFor(() => expect(stopSpy).toHaveBeenCalledWith(recId));

    // The video and the step tuning are optional, so they start folded behind the export card.
    const video = (await screen.findByText("녹화 영상 보기")).closest("details")!;
    expect(video.open).toBe(false);
    video.open = true;
    expect(await screen.findByText(/녹화 영상 확인/)).toBeVisible();
    expect(await screen.findByLabelText("이전 화면 후 대기 간격(초):")).toHaveValue(1.4);
    expect(screen.getByRole("button", { name: "연속 영상 (WebP)" })).toBeVisible();

    fireEvent.change(screen.getByLabelText("시나리오 이름"), { target: { value: "rec_test.yaml" } });
    fireEvent.click(screen.getByRole("button", { name: "시나리오로 저장" }));
    await waitFor(() => expect(updateSpy).toHaveBeenCalledTimes(1));
    await waitFor(() => expect(exportSpy).toHaveBeenCalledWith(recId, "rec_test.yaml"));
  });
});
