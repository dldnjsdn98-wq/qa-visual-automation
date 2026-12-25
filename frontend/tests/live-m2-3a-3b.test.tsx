import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { createRef } from "react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { LiveManagerView, filterBaselineCandidates, installerPathForPlatform } from "../components/live-manager";
import { LiveCanvasRoi, formatScreenResolution, type LiveCanvasRoiProps } from "../components/live/live-canvas-roi";
import { IGNORE_REGION_PRESETS, formatDualCoord, parseScenarioOverlays } from "../components/live/live-helpers";
import { RunDiffReport, isOrientationMismatch, roiStatusClass } from "../components/live/run-diff-report";
import { resolveActiveBaseline } from "../components/live/run-execution-panel";
import { ScenariosView, hasExpectedOrientationKey, hasIgnorePreset, readExpectedOrientation } from "../components/scenarios";
import { api } from "../lib/api";
import type { DeviceList, Project, ProjectProfile, QaRunList, QaRunListItem, QaRunReport, QaStepResult, ScenarioDetail, ScenarioListItem } from "../lib/types";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

// ---------- fixtures ----------

const IOS_SERIAL = "00008110-000A1B2C3D4E";

const iosOnlyDevices: DeviceList = {
  adb_available: false,
  adb_path: null,
  error: "adb missing",
  devices: [{ serial: IOS_SERIAL, state: "device", model: "iPhone 15 Pro", platform: "ios", os_version: "17.4", scale_factor: 3, capabilities: { supports_back_key: false } }],
  providers: [
    { platform: "android", available: false, backend: null, binary_path: null, device_count: 0, error: "adb missing" },
    { platform: "ios", available: true, backend: "go-ios", binary_path: "C:/tools/ios.exe", device_count: 1, error: null },
  ],
};

const androidDevices: DeviceList = {
  adb_available: true,
  adb_path: "C:/platform-tools/adb.exe",
  devices: [{ serial: "OPD2413", state: "device", model: "CPH2413", platform: "android" }],
};

const SCENARIO_YAML = `name: overlay_demo
states:
  - name: lobby
    anchors:
      - name: lobby_title
        role: required
        kind: template
        template_path: templates/lobby.png
        region: { x: 100, y: 50, width: 300, height: 80 }
steps:
  - name: open_shop
    action: {kind: tap, x: 540, y: 1600}
    expected_after_states: [lobby]
    watch_regions:
      - name: "gold_counter"
        region: { x: 540, y: 0, width: 200, height: 60 }
        check_visual: true
`;

const scenarioList: ScenarioListItem[] = [
  { filename: "overlay_demo.yaml", format: "yaml", name: "overlay_demo", state_count: 1, step_count: 1, valid: true, error: null, updated_at: "2026-12-01T00:00:00+00:00", size_bytes: 400 },
];

const scenarioDetail: ScenarioDetail = {
  filename: "overlay_demo.yaml",
  format: "yaml",
  content: SCENARIO_YAML,
  parsed_summary: { name: "overlay_demo", ambiguity_margin: 0.05, states: 1, steps: 1 },
  valid: true,
  error: null,
  updated_at: "2026-12-01T00:00:00+00:00",
};

function runItem(over: Partial<QaRunListItem>): QaRunListItem {
  return {
    run_id: "r".repeat(32),
    mode: "baseline",
    scenario_filename: "overlay_demo.yaml",
    scenario_name: "overlay_demo",
    serial: "OPD2413",
    package_name: null,
    baseline_run_id: null,
    created_at: "2026-12-01T10:00:00+00:00",
    finished_at: "2026-12-01T10:00:05+00:00",
    status: "BASELINE_SAVED",
    headline: "기준선 저장",
    has_changes: false,
    total_steps: 1,
    passed_steps: 1,
    total_rois: 1,
    regression_rois: 0,
    ...over,
  };
}

function step(over: Partial<QaStepResult> = {}): QaStepResult {
  return {
    step_index: 1,
    name: "open_shop",
    success: true,
    skipped: false,
    reason: "step_succeeded",
    error: null,
    attempts: 1,
    elapsed_s: 0.5,
    detected_state: "lobby",
    screenshot_artifact: null,
    baseline_artifact: null,
    full_diff: null,
    rois: [],
    ...over,
  };
}

function report(over: Partial<QaRunReport> = {}): QaRunReport {
  return {
    run_id: "a".repeat(32),
    mode: "baseline",
    scenario_filename: "overlay_demo.yaml",
    scenario_name: "overlay_demo",
    serial: "OPD2413",
    package_name: null,
    baseline_run_id: null,
    run_ocr: true,
    ocr_language: "ko",
    created_at: "2026-12-01T10:00:00+00:00",
    finished_at: "2026-12-01T10:00:05+00:00",
    steps: [step()],
    summary: {
      status: "BASELINE_SAVED",
      headline: "기준선 저장 완료",
      total_steps: 1,
      passed_steps: 1,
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
    ...over,
  };
}

function stubLive(devices: DeviceList, runs: QaRunList = { items: [], latest_baselines: {} }) {
  const listDevices = vi.spyOn(api, "listDevices").mockResolvedValue(devices);
  vi.spyOn(api, "listDevicePackages").mockResolvedValue({ packages: [], foreground_package: null });
  vi.spyOn(api, "listScenarios").mockResolvedValue(scenarioList);
  const getScenario = vi.spyOn(api, "getScenario").mockResolvedValue(scenarioDetail);
  const listQaRuns = vi.spyOn(api, "listQaRuns").mockResolvedValue(runs);
  vi.spyOn(api, "listRecordings").mockResolvedValue({ items: [] });
  return { listDevices, getScenario, listQaRuns };
}

function canvasProps(over: Partial<LiveCanvasRoiProps> = {}): LiveCanvasRoiProps {
  const noop = () => undefined;
  return {
    selectedSerial: "OPD2413",
    busy: false,
    autoRefreshMs: 0,
    onAutoRefreshMsChange: noop,
    onRefreshFrame: noop,
    interactionMode: "roi",
    onInteractionModeChange: noop,
    onKeyevent: noop,
    screenSrc: "http://127.0.0.1:8001/api/v1/devices/OPD2413/screen",
    screenSize: { width: 1080, height: 1920 },
    screenError: null,
    imgRef: createRef<HTMLImageElement>(),
    onScreenLoad: noop,
    onScreenError: noop,
    onRetryCapture: noop,
    onStagePointerDown: noop,
    onStagePointerMove: noop,
    onStagePointerUp: noop,
    overlayBoxStyle: null,
    selectedRoi: null,
    onRoiCoordChange: noop,
    roiForm: { name: "gold_counter", targetStep: "1", expectedText: "", visualThreshold: "0.98", checkVisual: true, checkOcr: true, expectChange: false },
    onRoiFormChange: noop,
    selectedScenario: "overlay_demo.yaml",
    onAddWatchRegion: noop,
    templateName: "anchor_roi",
    onTemplateNameChange: noop,
    onCropTemplate: noop,
    cropResult: null,
    ...over,
  };
}

// ---------- M2-3a ----------

describe("M2-3a multi-platform live device bar", () => {
  it("requests providers and does not lock an iOS-only setup when adb is missing", async () => {
    const { listDevices } = stubLive(iosOnlyDevices);
    render(<LiveManagerView />);
    await waitFor(() => expect(screen.getByLabelText("연결된 기기")).toHaveValue(IOS_SERIAL));
    expect(listDevices).toHaveBeenCalledWith(undefined, { includeProviders: true });
    expect(screen.queryByText(/ADB를 찾지 못했습니다/)).toBeNull();
    const chips = screen.getByRole("list", { name: "기기 연결 제공자 상태" });
    expect(within(chips).getByText("Android · 미설치")).toBeInTheDocument();
    expect(within(chips).getByText("iOS · OK (1)")).toBeInTheDocument();
    expect(screen.getByLabelText("Bundle ID / 대상 앱")).toBeInTheDocument();
  });

  it("hides BACK on iOS, shows @3x pt resolution, and installs .ipa through install-app", async () => {
    stubLive(iosOnlyDevices);
    const installApp = vi.spyOn(api, "installDeviceApp").mockResolvedValue({ serial: IOS_SERIAL, platform: "ios", artifact_path: "storage/builds/Game.ipa", ok: true });
    const installApk = vi.spyOn(api, "installDeviceApk");
    render(<LiveManagerView />);
    const img = (await screen.findByAltText(`${IOS_SERIAL} 실시간 기기 화면`)) as HTMLImageElement;
    Object.defineProperty(img, "naturalWidth", { value: 1179, configurable: true });
    Object.defineProperty(img, "naturalHeight", { value: 2556, configurable: true });
    fireEvent.load(img);

    expect(screen.queryByRole("button", { name: "뒤로" })).toBeNull();
    expect(screen.getByRole("button", { name: "홈" })).toBeInTheDocument();
    expect(await screen.findByText("해상도 1179×2556 px (393×852 pt · @3x)")).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText("IPA 설치 경로 (.ipa)"), { target: { value: "storage/builds/Game.ipa" } });
    fireEvent.click(screen.getByRole("button", { name: "IPA 설치" }));
    await waitFor(() => expect(installApp).toHaveBeenCalledWith(IOS_SERIAL, "storage/builds/Game.ipa", "ios"));
    expect(installApk).not.toHaveBeenCalled();
    expect(await screen.findByText(/IPA 설치 완료/)).toBeInTheDocument();
  });

  it("keeps BACK for Android and the legacy resolution label without a scale factor", () => {
    expect(formatScreenResolution({ width: 1080, height: 1920 }, undefined)).toBe("1080×1920");
    expect(formatScreenResolution({ width: 1179, height: 2556 }, 3)).toBe("1179×2556 px (393×852 pt · @3x)");
    render(<LiveCanvasRoi {...canvasProps({ selectedDevice: androidDevices.devices[0] })} />);
    expect(screen.getByRole("button", { name: "뒤로" })).toBeInTheDocument();
  });

  it("shows the in-canvas ● REC banner with elapsed time and step count", () => {
    const onStop = vi.fn();
    render(
      <LiveCanvasRoi
        {...canvasProps({
          activeRecording: {
            recording_id: "rec1", name: "rec", serial: "OPD2413", package_name: null, status: "recording", screen_width: 1080, screen_height: 1920,
            frame_interval_ms: 900, created_at: "2026-12-01T00:00:00Z", finished_at: null, duration_s: 0, video_artifact: null, initial_frame: "f0.png", frames: [], steps: [],
          },
          recordingElapsedS: 4.25,
          onStopRecording: onStop,
        })}
      />,
    );
    const banner = screen.getByRole("group", { name: "녹화 진행 상태" });
    expect(banner).toHaveTextContent("●");
    expect(banner).toHaveTextContent("REC 4.3s · 0스텝");
    fireEvent.click(within(banner).getByRole("button", { name: "■ 녹화 중지" }));
    expect(onStop).toHaveBeenCalledTimes(1);
  });

  it("fills the profile bundle ID for an iOS device and never offers a .apk installer path to iOS", async () => {
    stubLive(iosOnlyDevices);
    const project: Project = { id: "11111111-1111-4111-8111-111111111111", slug: "alpha", name: "Alpha", description: null, created_at: "2026-12-01T00:00:00Z", updated_at: "2026-12-01T00:00:00Z" };
    const profile: ProjectProfile = {
      project_id: project.id, preset: "cross_platform", platform: "both", android_package: "com.example.game", ios_bundle_id: "com.example.ios",
      app_artifact_path: "C:/builds/game.apk", default_ocr_language: "en", reference_width: 1920, reference_height: 1080, expected_orientation: "any",
      visual_threshold: 0.97, notes: null, created_at: null, updated_at: null, exists: true,
    };
    vi.spyOn(api, "getProjectProfile").mockResolvedValue(profile);
    render(<LiveManagerView project={project} />);
    await waitFor(() => expect(screen.getByLabelText("Bundle ID / 대상 앱")).toHaveValue("com.example.ios"));
    expect(screen.getByLabelText("IPA 설치 경로 (.ipa)")).toHaveValue("");
    expect(installerPathForPlatform("C:/builds/game.apk", "android")).toBe("C:/builds/game.apk");
    expect(installerPathForPlatform("C:/builds/game.apk", "ios")).toBe("");
    expect(installerPathForPlatform("C:/builds/Game.IPA", "ios")).toBe("C:/builds/Game.IPA");
    expect(installerPathForPlatform("C:/builds/latest", "ios")).toBe("C:/builds/latest");
  });
});

// ---------- M2-3b ----------

describe("M2-3b canvas overlays, ignore presets and dual coordinates", () => {
  it("parses watch / anchor / ignore overlays and renders them with distinct classes and a legend", () => {
    const withIgnore = `${SCENARIO_YAML.replace("steps:", "ignore_regions:\n  - normalized_region: { x: 0, y: 0, width: 1, height: 0.04 } # status_bar\n\nsteps:")}`;
    const overlays = parseScenarioOverlays(withIgnore, "yaml");
    expect(overlays.map(o => [o.kind, o.label])).toEqual([
      ["anchor", "lobby_title"],
      ["ignore", "status_bar"],
      ["watch", "gold_counter"],
    ]);
    const { container } = render(<LiveCanvasRoi {...canvasProps({ canvasOverlays: overlays })} />);
    const watch = screen.getByLabelText("비교 영역: gold_counter");
    expect(watch).toHaveClass("live-overlay", "live-overlay-watch");
    expect(watch.style.left).toBe("50%");
    expect(screen.getByLabelText("기준점: lobby_title")).toHaveClass("live-overlay-anchor");
    const ignore = screen.getByLabelText("제외 영역: status_bar");
    expect(ignore).toHaveClass("live-overlay-ignore");
    expect(ignore.style.height).toBe("4%");
    const legend = screen.getByRole("list", { name: "캔버스 오버레이 범례" });
    expect(legend).toHaveTextContent("비교 영역 (1)");
    expect(legend).toHaveTextContent("기준점 (1)");
    expect(legend).toHaveTextContent("제외 영역 (1)");
    expect(container.querySelectorAll(".live-overlay")).toHaveLength(3);
  });

  it("shows ROI coordinates as % and px together", () => {
    expect(formatDualCoord(540, 1080)).toBe("50.0% (540px)");
    expect(formatDualCoord(77, 0)).toBe("77px");
    render(<LiveCanvasRoi {...canvasProps({ selectedRoi: { x: 540, y: 96, width: 216, height: 192 } })} />);
    expect(screen.getByTestId("roi-x-dual")).toHaveTextContent("50.0% (540px)");
    expect(screen.getByTestId("roi-y-dual")).toHaveTextContent("5.0% (96px)");
    expect(screen.getByTestId("roi-width-dual")).toHaveTextContent("20.0% (216px)");
    expect(screen.getByTestId("roi-height-dual")).toHaveTextContent("10.0% (192px)");
  });

  it("adds the status bar / home bar ignore masks with one click, saves, and draws the new overlay", async () => {
    stubLive(androidDevices);
    const save = vi.spyOn(api, "saveScenario").mockResolvedValue(scenarioDetail);
    render(<LiveManagerView />);
    // Pixel-region overlays need the device frame size, which arrives with the screen image load.
    const img = (await screen.findByAltText("OPD2413 실시간 기기 화면")) as HTMLImageElement;
    Object.defineProperty(img, "naturalWidth", { value: 1080, configurable: true });
    Object.defineProperty(img, "naturalHeight", { value: 1920, configurable: true });
    fireEvent.load(img);
    expect(await screen.findByLabelText("비교 영역: gold_counter")).toHaveClass("live-overlay-watch");

    fireEvent.click(screen.getByRole("button", { name: "상단 상태바 제외 (4%)" }));
    await waitFor(() => expect(save).toHaveBeenCalledTimes(1));
    expect(save.mock.calls[0][0]).toBe("overlay_demo.yaml");
    expect(save.mock.calls[0][1]).toContain("ignore_regions:\n  - normalized_region: { x: 0, y: 0, width: 1, height: 0.04 } # status_bar");
    expect(await screen.findByLabelText("제외 영역: status_bar")).toHaveClass("live-overlay-ignore");
    expect(await screen.findByText(/비교 제외 마스크 "status_bar"를 추가·저장했습니다/)).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "하단 홈바 제외 (3.5%)" }));
    await waitFor(() => expect(save).toHaveBeenCalledTimes(2));
    expect(save.mock.calls[1][1]).toContain("normalized_region: { x: 0, y: 0.965, width: 1, height: 0.035 } # home_indicator");
  });
});

describe("M2-3b same-platform baselines and pin / promote", () => {
  const aosBaseline = runItem({ run_id: "aos11111".padEnd(32, "0"), platform: "android" });
  const legacyBaseline = runItem({ run_id: "leg22222".padEnd(32, "0") });
  const iosBaseline = runItem({ run_id: "ios33333".padEnd(32, "0"), platform: "ios", serial: IOS_SERIAL, pinned: true });

  it("filters baseline candidates to the active platform (legacy runs count as Android)", () => {
    const runs = [aosBaseline, legacyBaseline, iosBaseline, runItem({ run_id: "cmp".padEnd(32, "0"), mode: "compare", status: "CHANGED" })];
    expect(filterBaselineCandidates(runs, "overlay_demo.yaml", "android").map(r => r.run_id)).toEqual([aosBaseline.run_id, legacyBaseline.run_id]);
    expect(filterBaselineCandidates(runs, "overlay_demo.yaml", "ios").map(r => r.run_id)).toEqual([iosBaseline.run_id]);
    expect(filterBaselineCandidates(runs, "other.yaml", "ios")).toEqual([]);
    expect(resolveActiveBaseline("overlay_demo.yaml", "ios", { latest: { "overlay_demo.yaml": legacyBaseline.run_id }, byPlatform: {}, pinned: { "overlay_demo.yaml:ios": iosBaseline.run_id } }))
      .toEqual({ runId: iosBaseline.run_id, pinned: true });
    // Legacy map is never used for iOS when the backend reports per-platform maps.
    expect(resolveActiveBaseline("overlay_demo.yaml", "ios", { latest: { "overlay_demo.yaml": legacyBaseline.run_id }, byPlatform: {} })).toBeNull();
  });

  it("shows only iOS baselines and the pinned iOS baseline when an iOS device is selected", async () => {
    stubLive(iosOnlyDevices, {
      items: [aosBaseline, legacyBaseline, iosBaseline],
      latest_baselines: { "overlay_demo.yaml": legacyBaseline.run_id },
      latest_baselines_by_platform: { "overlay_demo.yaml:android": aosBaseline.run_id, "overlay_demo.yaml:ios": iosBaseline.run_id },
      pinned_baselines: { "overlay_demo.yaml:ios": iosBaseline.run_id },
    });
    render(<LiveManagerView />);
    await waitFor(() => expect(screen.getByLabelText("실행할 시나리오")).toHaveValue("overlay_demo.yaml"));
    const select = screen.getByLabelText("비교 대상 기준선");
    await waitFor(() => expect(within(select).getAllByRole("option")).toHaveLength(2));
    const options = within(select).getAllByRole("option").map(o => o.textContent ?? "");
    expect(options[1]).toContain("📌 고정 · ios33333");
    expect(options.some(o => o.includes("aos11111") || o.includes("leg22222"))).toBe(false);
    const active = document.querySelector(".live-active-baseline");
    expect(active).toHaveTextContent("고정한 기준 화면 · iOS");
    expect(active).toHaveTextContent(iosBaseline.run_id.slice(0, 10));
  });

  it("pins and unpins a saved baseline; disables pinning for an unsaved baseline", () => {
    const onPin = vi.fn();
    const { rerender } = render(<RunDiffReport report={report()} onSelectRun={vi.fn()} onPinBaseline={onPin} onPromoteBaseline={vi.fn()} />);
    expect(screen.queryByRole("button", { name: "지금 화면을 새 기준으로" })).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "📌 이 기준 화면 고정" }));
    expect(onPin).toHaveBeenLastCalledWith("a".repeat(32), true);

    rerender(<RunDiffReport report={report({ pinned: true })} onSelectRun={vi.fn()} onPinBaseline={onPin} />);
    const unpin = screen.getByRole("button", { name: "📌 고정 해제" });
    expect(unpin).toHaveAttribute("aria-pressed", "true");
    fireEvent.click(unpin);
    expect(onPin).toHaveBeenLastCalledWith("a".repeat(32), false);

    const failed = report({ summary: { ...report().summary, status: "FAILED" } });
    rerender(<RunDiffReport report={failed} onSelectRun={vi.fn()} onPinBaseline={onPin} />);
    expect(screen.getByRole("button", { name: "📌 이 기준 화면 고정" })).toBeDisabled();
    rerender(<RunDiffReport report={report()} onSelectRun={vi.fn()} onPinBaseline={onPin} busy />);
    expect(screen.getByRole("button", { name: "📌 이 기준 화면 고정" })).toBeDisabled();
    rerender(<RunDiffReport report={report()} onSelectRun={vi.fn()} />);
    expect(screen.queryByRole("group", { name: "기준선 관리" })).toBeNull();
  });

  it("promotes a compare run (not FAILED) and hides the pin button on compare reports", () => {
    const onPromote = vi.fn();
    const compare = report({ run_id: "c".repeat(32), mode: "compare", baseline_run_id: "a".repeat(32), summary: { ...report().summary, status: "CHANGED" } });
    const { rerender } = render(<RunDiffReport report={compare} onSelectRun={vi.fn()} onPinBaseline={vi.fn()} onPromoteBaseline={onPromote} />);
    expect(screen.queryByRole("button", { name: /기준 화면 고정/ })).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "지금 화면을 새 기준으로" }));
    expect(onPromote).toHaveBeenCalledWith("c".repeat(32));
    rerender(<RunDiffReport report={{ ...compare, summary: { ...compare.summary, status: "FAILED" } }} onSelectRun={vi.fn()} onPromoteBaseline={onPromote} />);
    expect(screen.getByRole("button", { name: "지금 화면을 새 기준으로" })).toBeDisabled();
  });

  it("wires pin / promote to the API and refreshes the run list", async () => {
    const baselineId = "a".repeat(32);
    const compareId = "c".repeat(32);
    const { listQaRuns } = stubLive(androidDevices, {
      items: [runItem({ run_id: baselineId, platform: "android" }), runItem({ run_id: compareId, mode: "compare", status: "CHANGED", headline: "변경 있음", platform: "android" })],
      latest_baselines: {},
    });
    vi.spyOn(api, "getQaRun").mockImplementation(async runId => (runId === baselineId
      ? report({ run_id: baselineId, platform: "android" })
      : report({ run_id: compareId, mode: "compare", platform: "android", summary: { ...report().summary, status: "CHANGED" } })));
    const pin = vi.spyOn(api, "pinQaBaseline").mockResolvedValue({ run_id: baselineId, pinned: true, scenario_filename: "overlay_demo.yaml", platform: "android", unpinned_run_ids: [] });
    const promote = vi.spyOn(api, "promoteQaBaseline").mockResolvedValue(report({ run_id: "n".repeat(32), promoted_from_run_id: compareId, platform: "android" }));

    render(<LiveManagerView />);
    const history = await screen.findByRole("list", { hidden: false, name: (_, el) => el.classList.contains("live-run-list") });
    await waitFor(() => expect(within(history).getAllByRole("button")).toHaveLength(2));
    const callsBefore = listQaRuns.mock.calls.length;

    fireEvent.click(within(history).getAllByRole("button")[0]);
    fireEvent.click(await screen.findByRole("button", { name: "📌 이 기준 화면 고정" }));
    await waitFor(() => expect(pin).toHaveBeenCalledWith(baselineId, true));
    expect(await screen.findByRole("button", { name: "📌 고정 해제" })).toBeInTheDocument();
    expect(await screen.findByText(/AOS 고정 기준선으로 지정했습니다/)).toBeInTheDocument();
    expect(listQaRuns.mock.calls.length).toBeGreaterThan(callsBefore);

    fireEvent.click(within(history).getAllByRole("button")[1]);
    fireEvent.click(await screen.findByRole("button", { name: "지금 화면을 새 기준으로" }));
    await waitFor(() => expect(promote).toHaveBeenCalledWith(compareId));
    expect(await screen.findByText(/새 기준선 nnnnnnnnnn을\(를\) 만들었습니다/)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "📌 이 기준 화면 고정" })).toBeInTheDocument();
  });
});

describe("M2-3b ORIENTATION_MISMATCH and ROI status classes", () => {
  it("flags orientation mismatch by reason or error text only", () => {
    expect(isOrientationMismatch({ reason: "ORIENTATION_MISMATCH", error: null })).toBe(true);
    expect(isOrientationMismatch({ reason: "step_failed", error: "runner: ORIENTATION_MISMATCH expected landscape" })).toBe(true);
    expect(isOrientationMismatch({ reason: "step_failed", error: null })).toBe(false);
    expect(roiStatusClass("NO_CAPTURE")).toBe("roi-status-no_capture");
    expect(roiStatusClass(null)).toBe("roi-status-unknown");
  });

  it("renders the warning chip only on mismatched steps", () => {
    const r = report({
      mode: "compare",
      summary: { ...report().summary, status: "FAILED" },
      steps: [
        step({ step_index: 1, name: "rotate_first", success: false, reason: "ORIENTATION_MISMATCH", error: "expected landscape orientation before dispatching tap, live frame is portrait" }),
        step({ step_index: 2, name: "legacy_error", success: false, reason: "step_failed", error: "ORIENTATION_MISMATCH" }),
        step({ step_index: 3, name: "fine" }),
      ],
    });
    const { container } = render(<RunDiffReport report={r} onSelectRun={vi.fn()} />);
    const chips = container.querySelectorAll(".live-orientation-warn");
    expect(chips).toHaveLength(2);
    expect(chips[0]).toHaveTextContent("화면 방향 불일치 (ORIENTATION_MISMATCH)");
    const cards = container.querySelectorAll(".live-step-card");
    expect(cards[2].querySelector(".live-orientation-warn")).toBeNull();
  });
});

describe("M2-3b scenario editor orientation / ignore quick controls", () => {
  it("reads expected_orientation and existing ignore presets from YAML and JSON", () => {
    expect(readExpectedOrientation("name: a\nexpected_orientation: landscape\nsteps:\n", "yaml")).toBe("landscape");
    expect(readExpectedOrientation("name: a\nexpected_orientation: sideways\n", "yaml")).toBeNull();
    expect(hasExpectedOrientationKey("name: a\nexpected_orientation: sideways\n", "yaml")).toBe(true);
    expect(readExpectedOrientation('{"name":"a","expected_orientation":"portrait"}', "json")).toBe("portrait");
    expect(readExpectedOrientation("{broken", "json")).toBeNull();
    const yaml = "name: a\nignore_regions:\n  - normalized_region: { x: 0, y: 0, width: 1, height: 0.04 } # status_bar\nsteps:\n";
    expect(hasIgnorePreset(yaml, "yaml", IGNORE_REGION_PRESETS.status_bar)).toBe(true);
    expect(hasIgnorePreset(yaml, "yaml", IGNORE_REGION_PRESETS.home_indicator)).toBe(false);
  });

  it("sets orientation and adds ignore presets with one click in the editor", async () => {
    vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    render(<ScenariosView />);
    await screen.findByText("저장된 시나리오가 없습니다.");
    const select = screen.getByLabelText("화면 방향");
    expect(select).toHaveValue("");
    fireEvent.change(select, { target: { value: "landscape" } });
    const textarea = screen.getByLabelText(/시나리오 내용/) as HTMLTextAreaElement;
    expect(textarea.value).toContain("name: new_scenario\nexpected_orientation: landscape\n");
    expect(select).toHaveValue("landscape");

    fireEvent.change(select, { target: { value: "portrait" } });
    expect(textarea.value.match(/expected_orientation:/g)).toHaveLength(1);
    expect(textarea.value).toContain("expected_orientation: portrait");

    fireEvent.click(screen.getByRole("button", { name: "+ 상단 상태바 4%" }));
    expect(textarea.value).toContain("ignore_regions:\n  - normalized_region: { x: 0, y: 0, width: 1, height: 0.04 } # status_bar");
    const added = screen.getByRole("button", { name: "✓ 상단 상태바 4%" });
    expect(added).toBeDisabled();
    expect(added).toHaveAttribute("aria-pressed", "true");

    fireEvent.click(screen.getByRole("button", { name: "+ 하단 홈바 3.5%" }));
    expect(textarea.value).toContain("normalized_region: { x: 0, y: 0.965, width: 1, height: 0.035 } # home_indicator");
    expect(textarea.value.match(/^ignore_regions:/gm)).toHaveLength(1);
  });

  it("surfaces an error instead of throwing for invalid JSON and warns about JSON reformatting", async () => {
    vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    render(<ScenariosView />);
    await screen.findByText("저장된 시나리오가 없습니다.");
    fireEvent.change(screen.getByLabelText("파일 이름"), { target: { value: "broken.json" } });
    fireEvent.change(screen.getByLabelText(/시나리오 내용/), { target: { value: "{not json" } });
    expect(screen.getByText(/2칸 들여쓰기 JSON으로 다시 정렬됩니다/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "+ 상단 상태바 4%" }));
    expect(await screen.findByRole("alert")).toBeInTheDocument();
    expect(screen.getByLabelText(/시나리오 내용/)).toHaveValue("{not json");
  });
});
