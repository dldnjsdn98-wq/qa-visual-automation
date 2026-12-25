import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { BatchJobPanel } from "../components/live/batch-job-panel";
import { DeviceScreenWall } from "../components/live/device-screen-wall";
import { FocusStreamPanel } from "../components/live/focus-stream-panel";
import { IosSetupGuide } from "../components/live/ios-setup-guide";
import { RunExecutionPanel } from "../components/live/run-execution-panel";
import { LiveManagerView } from "../components/live-manager";
import { RecordingStudio } from "../components/recording-studio";
import { resolveExportTarget, scenarioFilenameFor } from "../components/recording/recording-export-card";
import { ScenariosView } from "../components/scenarios";
import Workspace from "../components/workspace";
import { ApiError, api } from "../lib/api";
import type { DeviceInfo, IosDeviceStatus, RecordingDetail, ScenarioListItem } from "../lib/types";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
  window.localStorage.clear();
  window.location.hash = "";
});

const SAMPLE_RECORDING: RecordingDetail = {
  recording_id: "a".repeat(32),
  name: "Shop Purchase",
  serial: "AOS-01",
  package_name: "com.demo.game",
  status: "stopped",
  screen_width: 1080,
  screen_height: 2400,
  frame_interval_ms: 900,
  created_at: "2026-12-13T05:00:00Z",
  finished_at: "2026-12-13T05:00:10Z",
  duration_s: 10,
  video_artifact: null,
  initial_frame: "frame_0000.png",
  frames: [{ index: 0, timestamp_ms: 0, filename: "frame_0000.png", kind: "start", step_index: null, action_marker: null }],
  steps: [
    {
      step_index: 1,
      name: "tap_buy",
      timestamp_ms: 500,
      after_timestamp_ms: 1000,
      action: { kind: "tap", x: 540, y: 1200 },
      delay_before_s: 0.5,
      before_frame: "frame_0000.png",
      after_frame: "frame_0000.png",
      after_anchor: "step_01_after_anchor.png",
      after_anchor_region: { x: 400, y: 400, width: 200, height: 100 },
      tap_crop: null,
      tap_crop_region: null,
      watch_regions: [],
    },
  ],
};

const SAMPLE_SCENARIOS: ScenarioListItem[] = [
  { filename: "other.yaml", name: "Other", valid: true, error: null, state_count: 1, step_count: 1, format: "yaml", updated_at: "2026-12-13T00:00:00Z", size_bytes: 120 },
  { filename: "shop_flow.yaml", name: "Shop Flow", valid: true, error: null, state_count: 1, step_count: 1, format: "yaml", updated_at: "2026-12-13T01:00:00Z", size_bytes: 200 },
];

const TWO_DEVICES: DeviceInfo[] = [
  { serial: "AOS-01", state: "device", model: "OPD2413", platform: "android" },
  { serial: "IOS-01", state: "device", model: "iPad11,3", platform: "ios" },
];

describe("UX & workflow improvements", () => {
  it("exports recording with selected ui_scale_mode and reveals 1-click run/multi-batch actions", async () => {
    const onSaveEdits = vi.fn().mockResolvedValue(undefined);
    const onExportScenario = vi.fn().mockResolvedValue("shop_flow.yaml");
    const onGoToRun = vi.fn();
    const onGoToMultiBatch = vi.fn();

    render(
      <RecordingStudio
        selectedSerial="AOS-01"
        packageName="com.demo.game"
        activeRecording={null}
        recordingElapsedS={0}
        recordings={[]}
        selectedRecording={SAMPLE_RECORDING}
        selectedRoi={null}
        busy={false}
        connectedDeviceCount={2}
        onStartRecording={vi.fn()}
        onStopRecording={vi.fn()}
        onSelectRecording={vi.fn()}
        onRefreshRecordings={vi.fn()}
        onSaveEdits={onSaveEdits}
        onExportScenario={onExportScenario}
        onGoToRun={onGoToRun}
        onGoToMultiBatch={onGoToMultiBatch}
      />,
    );

    fireEvent.change(screen.getByLabelText("시나리오 이름"), { target: { value: "shop_flow.yaml" } });
    fireEvent.change(screen.getByLabelText("UI 스케일 모드"), { target: { value: "expand" } });
    fireEvent.click(screen.getByRole("button", { name: "시나리오로 저장" }));

    await waitFor(() => expect(onExportScenario).toHaveBeenCalledWith("a".repeat(32), "shop_flow.yaml", "expand"));

    const goRunBtn = await screen.findByRole("button", { name: "다음: 실행" });
    const goBatchBtn = screen.getByRole("button", { name: "2대에서 함께 실행" });
    fireEvent.click(goRunBtn);
    expect(onGoToRun).toHaveBeenCalledWith("shop_flow.yaml");
    fireEvent.click(goBatchBtn);
    expect(onGoToMultiBatch).toHaveBeenCalledWith("shop_flow.yaml");
  });

  it("preselects the exported scenario and all connected devices in BatchJobPanel and notifies onPreselectConsumed", async () => {
    const onPreselectConsumed = vi.fn();
    render(
      <BatchJobPanel
        scenarios={SAMPLE_SCENARIOS}
        selectedSerial="AOS-01"
        platform="android"
        packageName=""
        ocrLanguage="ko"
        devices={TWO_DEVICES}
        preselectScenario={{ filename: "shop_flow.yaml", token: 1, selectAllDevices: true }}
        onPreselectConsumed={onPreselectConsumed}
      />,
    );

    const shopCheckbox = screen.getByRole("checkbox", { name: /shop_flow\.yaml/ }) as HTMLInputElement;
    const otherCheckbox = screen.getByRole("checkbox", { name: /other\.yaml/ }) as HTMLInputElement;
    const aosCheckbox = screen.getByRole("checkbox", { name: /OPD2413/ }) as HTMLInputElement;
    const iosCheckbox = screen.getByRole("checkbox", { name: /iPad11,3/ }) as HTMLInputElement;

    await waitFor(() => expect(shopCheckbox.checked).toBe(true));
    expect(otherCheckbox.checked).toBe(false);
    expect(aosCheckbox.checked).toBe(true);
    expect(iosCheckbox.checked).toBe(true);
    expect(onPreselectConsumed).toHaveBeenCalledTimes(1);
  });

  it("keeps snapshot wall tile clicks on onFocusDevice rather than forcing onFocusLiveStream", () => {
    const onFocusDevice = vi.fn();
    const onFocusLiveStream = vi.fn();
    render(
      <DeviceScreenWall
        devices={TWO_DEVICES}
        selectedSerial="AOS-01"
        onFocusDevice={onFocusDevice}
        onFocusLiveStream={onFocusLiveStream}
        onSwitchToSingle={vi.fn()}
      />,
    );

    fireEvent.click(screen.getByRole("button", { name: /iPad11,3 \(IOS-01\) 화면 확대/ }));
    expect(onFocusDevice).toHaveBeenCalledWith("IOS-01");
    expect(onFocusLiveStream).not.toHaveBeenCalled();
  });

  it("shows manual resolution probe retry button in FocusStreamPanel when probe fails", () => {
    const onRetryProbe = vi.fn();
    render(
      <FocusStreamPanel
        serial="AOS-01"
        device={TWO_DEVICES[0]}
        streamState={{ phase: "live", codec: "h264", fps: 20, width: 540, height: 960, reason: null }}
        subscribeFrames={() => () => {}}
        frozen={false}
        busy={false}
        deviceScreenSize={null}
        activeRecording={null}
        probeFailed={true}
        onRetryProbe={onRetryProbe}
        onCodecUnsupported={vi.fn()}
        onSwitchToSnapshot={vi.fn()}
        onDeviceAction={vi.fn()}
        onStopRecording={vi.fn()}
      />,
    );

    expect(screen.getByText(/기기 화면 크기를 읽지 못했어요/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "해상도 다시 동기화" }));
    expect(onRetryProbe).toHaveBeenCalledTimes(1);
  });

  it("promotes Baseline CTA with hint when no baseline exists on the active platform", () => {
    const baseProps = {
      scenarios: SAMPLE_SCENARIOS,
      selectedScenario: "shop_flow.yaml",
      latestBaselines: {},
      baselineRunId: "",
      baselineCandidates: [],
      ocrLanguage: "ko",
      repeatCount: 1,
      runOcr: true,
      selectedSerial: "IOS-01",
      activePlatform: "ios" as const,
      busy: false,
      onRefresh: vi.fn(),
      onScenarioChange: vi.fn(),
      onBaselineRunIdChange: vi.fn(),
      onOcrLanguageChange: vi.fn(),
      onRepeatCountChange: vi.fn(),
      onRunOcrChange: vi.fn(),
      onExecuteRun: vi.fn(),
    };

    const { rerender } = render(<RunExecutionPanel {...baseProps} activeBaseline={null} />);
    expect(screen.getByText(/아직 저장된 기준 화면이 없어요 · iOS/)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "기준 화면 저장" })).toHaveClass("primary");
    expect(screen.getByRole("button", { name: "비교 실행" })).not.toHaveClass("primary");

    rerender(<RunExecutionPanel {...baseProps} activeBaseline={{ runId: "base12345678", pinned: false }} />);
    expect(screen.queryByText(/아직 저장된 기준 화면이 없어요/)).toBeNull();
    expect(screen.getByRole("button", { name: "기준 화면 저장" })).not.toHaveClass("primary");
    expect(screen.getByRole("button", { name: "비교 실행" })).toHaveClass("primary");
  });

  it("attaches beforeunload dirty guard in ScenariosView when content is modified", async () => {
    vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    render(<ScenariosView />);

    const cleanEvent = new Event("beforeunload", { cancelable: true });
    window.dispatchEvent(cleanEvent);
    expect(cleanEvent.defaultPrevented).toBe(false);

    const textarea = screen.getByLabelText(/시나리오 내용/) as HTMLTextAreaElement;
    fireEvent.change(textarea, { target: { value: `${textarea.value}\n# unsaved edit` } });

    const dirtyEvent = new Event("beforeunload", { cancelable: true });
    window.dispatchEvent(dirtyEvent);
    expect(dirtyEvent.defaultPrevented).toBe(true);
  });

  it("shows Windows Apple Devices and WDA auto-discovery guidance in IosSetupGuide", () => {
    const base: IosDeviceStatus = {
      serial: "IOS-01",
      platform: "ios",
      usb_connected: false,
      trusted: false,
      model: null,
      os_version: null,
      go_ios_available: true,
      go_ios_path: "ios.exe",
      wintun_available: true,
      wintun_path: "wintun.dll",
      tunnel_required: true,
      tunnel_running: false,
      requires_admin_tunnel: true,
      admin_command: "ios.exe tunnel start",
      wda_reachable: false,
      wda_url: "http://127.0.0.1:8100",
      wda_port: 8100,
      ready: false,
      error: null,
    };

    const { rerender } = render(<IosSetupGuide serial="IOS-01" status={base} onRefresh={vi.fn()} onRestartWda={vi.fn()} />);
    expect(screen.getByText(/Apple Devices\(Apple 기기\)/)).toBeInTheDocument();
    expect(screen.getByText("127.0.0.1:27015")).toBeInTheDocument();

    rerender(
      <IosSetupGuide
        serial="IOS-01"
        status={{ ...base, usb_connected: true, trusted: true, tunnel_running: true }}
        onRefresh={vi.fn()}
        onRestartWda={vi.fn()}
      />,
    );
    expect(screen.getByText(/서명된 WDA 번들 ID 자동 탐색/)).toBeInTheDocument();
  });

  it("replaces scary Database unavailable alert with calm standalone strip on DB-free routes", async () => {
    const listSpy = vi.spyOn(api, "list").mockRejectedValue(new ApiError(503, "DATABASE_UNAVAILABLE", "Database unavailable"));
    vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    vi.spyOn(api, "listQaJobs").mockResolvedValue({ items: [], active_serials: [] });
    window.location.hash = "#/scenarios";
    render(<Workspace />);

    expect(await screen.findByText(/로컬 독립 모드/)).toBeInTheDocument();
    expect(screen.queryByRole("alert")).toBeNull();
    const retryBtn = screen.getByRole("button", { name: "DB 연결 다시 확인" });
    const callsBefore = listSpy.mock.calls.length;
    fireEvent.click(retryBtn);
    await waitFor(() => expect(listSpy.mock.calls.length).toBeGreaterThan(callsBefore));

    cleanup();
    window.location.hash = "#/projects";
    render(<Workspace />);
    const alerts = await screen.findAllByRole("alert");
    expect(alerts.some(el => el.textContent?.includes("Database unavailable"))).toBe(true);
  });

  it("clears Android default .apk path when switching to an iOS device in standalone mode", async () => {
    vi.spyOn(api, "listDevices").mockResolvedValue({
      adb_available: true,
      adb_path: "adb",
      devices: TWO_DEVICES,
    });
    vi.spyOn(api, "listDevicePackages").mockResolvedValue({ packages: [], foreground_package: null });
    vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    vi.spyOn(api, "listQaRuns").mockResolvedValue({ items: [], latest_baselines: {} });
    vi.spyOn(api, "listRecordings").mockResolvedValue({ items: [] });
    vi.spyOn(api, "getIosDeviceStatus").mockResolvedValue({
      serial: "IOS-01",
      platform: "ios",
      usb_connected: true,
      trusted: true,
      model: "iPad11,3",
      os_version: "26.7.3",
      go_ios_available: true,
      go_ios_path: "ios.exe",
      wintun_available: true,
      wintun_path: "wintun.dll",
      tunnel_required: true,
      tunnel_running: true,
      requires_admin_tunnel: false,
      admin_command: null,
      wda_reachable: true,
      wda_url: "http://127.0.0.1:8100",
      wda_port: 8100,
      ready: true,
      error: null,
    });

    render(<LiveManagerView />);
    const devSelect = await screen.findByLabelText("연결된 기기");
    expect((screen.getByLabelText(/APK 설치 경로/) as HTMLInputElement).value).toContain(".apk");

    fireEvent.change(devSelect, { target: { value: "IOS-01" } });
    await waitFor(() => {
      const ipaInput = screen.getByLabelText(/IPA 설치 경로/) as HTMLInputElement;
      expect(ipaInput.value).toBe("");
    });

    fireEvent.change(devSelect, { target: { value: "AOS-01" } });
    await waitFor(() => {
      const apkInput = screen.getByLabelText(/APK 설치 경로/) as HTMLInputElement;
      expect(apkInput.value).toContain(".apk");
    });
  });

  it("accepts a Korean scenario name, stores it under a safe unique file name and never exports unsaved edits", async () => {
    const onSaveEdits = vi.fn().mockResolvedValue(true);
    const onExportScenario = vi.fn().mockResolvedValue("rec_aaaaaa.yaml");
    render(
      <RecordingStudio
        selectedSerial="AOS-01" packageName="" activeRecording={null} recordingElapsedS={0} recordings={[]}
        selectedRecording={SAMPLE_RECORDING} selectedRoi={null} busy={false}
        onStartRecording={vi.fn()} onStopRecording={vi.fn()} onSelectRecording={vi.fn()} onRefreshRecordings={vi.fn()}
        onSaveEdits={onSaveEdits} onExportScenario={onExportScenario}
      />,
    );
    const name = screen.getByLabelText("시나리오 이름");
    expect(name).toHaveValue("Shop Purchase");
    fireEvent.change(name, { target: { value: "상점 구매" } });
    fireEvent.click(screen.getByRole("button", { name: "시나리오로 저장" }));
    await waitFor(() => expect(onExportScenario).toHaveBeenCalledWith("a".repeat(32), "rec_aaaaaa.yaml", "stretch"));
    expect(onSaveEdits).toHaveBeenCalledWith("a".repeat(32), "상점 구매", expect.anything());

    onSaveEdits.mockResolvedValue(false);
    onExportScenario.mockClear();
    fireEvent.click(screen.getByRole("button", { name: "시나리오로 저장" }));
    await waitFor(() => expect(onSaveEdits).toHaveBeenCalledTimes(2));
    await Promise.resolve();
    expect(onExportScenario).not.toHaveBeenCalled();
  });

  it("derives backend-safe file names from any typed scenario name", () => {
    const id = "abcdef0123456789";
    expect(scenarioFilenameFor(id, "shop_flow.yaml")).toBe("shop_flow.yaml");
    expect(scenarioFilenameFor(id, "Shop Purchase")).toBe("Shop_Purchase_abcdef.yaml");
    expect(scenarioFilenameFor(id, "상점 2")).toBe("2_abcdef.yaml");
    expect(scenarioFilenameFor(id, "상점 구매.yaml")).toBe("rec_abcdef.yaml");
    for (const odd of ["../secret.yaml", "a..b.yaml", "x/y", "a".repeat(200)]) {
      expect(scenarioFilenameFor(id, odd)).toMatch(/^[A-Za-z0-9][A-Za-z0-9_-]{0,60}\.yaml$/);
    }
  });

  it("never replaces another scenario silently", async () => {
    const id = SAMPLE_RECORDING.recording_id;
    const existing = [{ filename: "rec_aaaaaa.yaml", name: "상점 구매" }, { filename: "Shop.yaml", name: "Shop" }];
    expect(resolveExportTarget(id, "전투 시작", existing)).toEqual({ filename: "rec_aaaaaa_2.yaml", replaces: false });
    expect(resolveExportTarget(id, "상점 구매", existing)).toEqual({ filename: "rec_aaaaaa.yaml", replaces: true });
    expect(resolveExportTarget(id, "shop.yaml", existing)).toEqual({ filename: "shop.yaml", replaces: true });
    expect(resolveExportTarget(id, "new.yaml", existing)).toEqual({ filename: "new.yaml", replaces: false });

    const confirm = vi.spyOn(window, "confirm").mockReturnValue(false);
    const onExportScenario = vi.fn().mockResolvedValue("rec_aaaaaa.yaml");
    render(
      <RecordingStudio
        selectedSerial="AOS-01" packageName="" activeRecording={null} recordingElapsedS={0} recordings={[]}
        selectedRecording={SAMPLE_RECORDING} selectedRoi={null} busy={false} existingScenarios={existing}
        onStartRecording={vi.fn()} onStopRecording={vi.fn()} onSelectRecording={vi.fn()} onRefreshRecordings={vi.fn()}
        onSaveEdits={vi.fn().mockResolvedValue(true)} onExportScenario={onExportScenario}
      />,
    );
    fireEvent.change(screen.getByLabelText("시나리오 이름"), { target: { value: "상점 구매" } });
    fireEvent.click(screen.getByRole("button", { name: "시나리오로 저장" }));
    expect(confirm).toHaveBeenCalledTimes(1);
    expect(onExportScenario).not.toHaveBeenCalled();
    confirm.mockReturnValue(true);
    fireEvent.click(screen.getByRole("button", { name: "시나리오로 저장" }));
    await waitFor(() => expect(onExportScenario).toHaveBeenCalledTimes(1));
  });

  it("offers a way out when the URL holds a project but the DB is off", async () => {
    vi.spyOn(api, "list").mockRejectedValue(new ApiError(503, "DATABASE_UNAVAILABLE", "Database unavailable"));
    vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    vi.spyOn(api, "listQaJobs").mockResolvedValue({ items: [], active_serials: [] });
    window.location.hash = "#/scenarios?project=11111111-1111-4111-8111-111111111111";
    render(<Workspace />);
    fireEvent.click(await screen.findByRole("button", { name: "프로젝트 없이 계속하기" }));
    expect(await screen.findByText("저장된 시나리오가 없습니다.")).toBeInTheDocument();
    expect(window.location.hash).toBe("#/scenarios");
  });

  it("preserves custom scenario name in RecordingStudio across same-recording refetches", () => {
    const props = {
      selectedSerial: "AOS-01",
      packageName: "com.demo.game",
      activeRecording: null,
      recordingElapsedS: 0,
      recordings: [],
      selectedRecording: SAMPLE_RECORDING,
      selectedRoi: null,
      busy: false,
      onStartRecording: vi.fn(),
      onStopRecording: vi.fn(),
      onSelectRecording: vi.fn(),
      onRefreshRecordings: vi.fn(),
      onSaveEdits: vi.fn().mockResolvedValue(undefined),
      onExportScenario: vi.fn().mockResolvedValue("custom_flow.yaml"),
    };
    const { rerender } = render(<RecordingStudio {...props} />);
    const input = screen.getByLabelText("시나리오 이름") as HTMLInputElement;
    fireEvent.change(input, { target: { value: "custom_flow.yaml" } });
    expect(input.value).toBe("custom_flow.yaml");

    // Simulate onSaveEdits returning a fresh object with the same recording_id
    rerender(<RecordingStudio {...props} selectedRecording={{ ...SAMPLE_RECORDING }} />);
    expect((screen.getByLabelText("시나리오 이름") as HTMLInputElement).value).toBe("custom_flow.yaml");
  });
});
