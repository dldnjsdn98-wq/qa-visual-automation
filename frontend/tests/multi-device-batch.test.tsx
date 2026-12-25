import { act, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { LiveManagerView } from "../components/live-manager";
import { BatchJobPanel, multiJobsAggregateProgress } from "../components/live/batch-job-panel";
import Workspace, { LiveJobPill } from "../components/workspace";
import { api } from "../lib/api";
import type {
  DeviceInfo,
  ProjectProfile,
  QaBatchJob,
  QaJobEvent,
  QaJobEventHandlers,
  ScenarioListItem,
} from "../lib/types";

const SLUG = "alpha";
const GROUP_ID = "c".repeat(32);

afterEach(() => {
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});

function makeDevice(overrides: Partial<DeviceInfo> & { serial: string }): DeviceInfo {
  return {
    state: "device",
    model: overrides.serial,
    platform: "android",
    ...overrides,
  };
}

function makeScenario(filename: string): ScenarioListItem {
  return {
    filename,
    format: "yaml",
    name: null,
    state_count: 1,
    step_count: 2,
    valid: true,
    error: null,
    updated_at: "2026-12-09T00:00:00Z",
    size_bytes: 10,
  };
}

function makeJob(overrides: Partial<QaBatchJob> & { job_id: string; serial: string }): QaBatchJob {
  return {
    group_id: GROUP_ID,
    status: "RUNNING",
    platform: "android",
    project_slug: SLUG,
    scenario_filenames: ["a.yaml", "b.yaml"],
    mode: "compare",
    package_name: null,
    baseline_run_id: null,
    restart_app: false,
    dismiss_popups: true,
    run_ocr: true,
    ocr_language: "ko",
    repeat_count: 1,
    total_scenarios: 2,
    completed_scenarios: 0,
    current_scenario: "a.yaml",
    current_step_index: null,
    current_step_total: null,
    current_step_name: null,
    run_ids: [],
    results: [],
    error: null,
    created_at: "2026-12-09T00:00:00Z",
    started_at: "2026-12-09T00:00:01Z",
    finished_at: null,
    ...overrides,
  };
}

const PROFILE: ProjectProfile = {
  project_id: "11111111-1111-4111-8111-111111111111",
  platform: "both",
  preset: "landscape_game",
  expected_orientation: "landscape",
  reference_width: 1920,
  reference_height: 1080,
  visual_threshold: 0.98,
  default_ocr_language: "ko",
  android_package: "com.demo.aos",
  ios_bundle_id: "com.demo.ios",
  app_artifact_path: null,
  notes: null,
  created_at: "2026-12-09T00:00:00Z",
  updated_at: "2026-12-09T00:00:00Z",
  exists: true,
};

function mockMultiSse() {
  const byJobId = new Map<string, { handlers: QaJobEventHandlers; teardown: ReturnType<typeof vi.fn> }>();
  const spy = vi.spyOn(api, "subscribeQaJobEvents").mockImplementation((jobId, _slug, handlers) => {
    const teardown = vi.fn();
    byJobId.set(jobId, { handlers, teardown });
    return teardown;
  });
  const emit = (jobId: string, event: QaJobEvent) => {
    act(() => {
      byJobId.get(jobId)?.handlers.onEvent(event);
    });
  };
  return { spy, byJobId, emit };
}

describe("Multi-Device Parallel Batch UI", () => {
  it("resolves per-platform package IDs from ProjectProfile, starts /jobs/multi, tracks parallel SSE lanes, switches canvas, and cancels group", async () => {
    const sse = mockMultiSse();
    const aosJob = makeJob({ job_id: "1".repeat(32), serial: "AOS-01", platform: "android", package_name: "com.demo.aos" });
    const iosJob = makeJob({ job_id: "2".repeat(32), serial: "IOS-01", platform: "ios", package_name: "com.demo.ios" });
    const createMulti = vi.spyOn(api, "createMultiQaJob").mockResolvedValue({
      group_id: GROUP_ID,
      jobs: [aosJob, iosJob],
      rejected: [{ serial: "AOS-BUSY", code: "DEVICE_BUSY", message: "busy" }],
    });
    const cancelGroup = vi.spyOn(api, "cancelQaJobGroup").mockResolvedValue({
      group_id: GROUP_ID,
      jobs: [
        { ...aosJob, status: "CANCELLING" },
        { ...iosJob, status: "CANCELLING" },
      ],
      cancelled_count: 2,
    });
    const onSelectDevice = vi.fn();
    const onActiveJobsChange = vi.fn();
    const onRunSelect = vi.fn();

    render(
      <BatchJobPanel
        scenarios={[makeScenario("a.yaml"), makeScenario("b.yaml")]}
        selectedSerial="AOS-01"
        platform="android"
        packageName="com.demo.aos"
        packageLocked
        ocrLanguage="ko"
        projectSlug={SLUG}
        devices={[
          makeDevice({ serial: "AOS-01", model: "Galaxy S24", platform: "android" }),
          makeDevice({ serial: "IOS-01", model: "iPhone 15", platform: "ios" }),
        ]}
        projectProfile={PROFILE}
        onSelectDevice={onSelectDevice}
        onActiveJobsChange={onActiveJobsChange}
        onRunSelect={onRunSelect}
      />,
    );

    // Select both devices and both scenarios.
    fireEvent.click(screen.getByRole("button", { name: "전체 기기" }));
    fireEvent.click(screen.getByRole("button", { name: "전체 선택" }));
    expect(screen.getByRole("button", { name: "멀티 병렬 실행 (2대)" })).toBeEnabled();

    fireEvent.click(screen.getByRole("button", { name: "멀티 병렬 실행 (2대)" }));
    await waitFor(() => expect(createMulti).toHaveBeenCalledTimes(1));

    expect(createMulti.mock.calls[0]![0]).toEqual({
      targets: [
        { serial: "AOS-01", platform: "android", package_name: "com.demo.aos", use_scenario_app: false },
        { serial: "IOS-01", platform: "ios", package_name: "com.demo.ios", use_scenario_app: false },
      ],
      scenario_filenames: ["a.yaml", "b.yaml"],
      mode: "compare",
      on_busy: "skip_busy",
      restart_app: false,
      dismiss_popups: true,
      run_ocr: true,
      ocr_language: "ko",
      project_slug: SLUG,
    });

    // Both jobs open independent SSE streams (2 <= 4).
    await waitFor(() => expect(sse.spy).toHaveBeenCalledTimes(2));
    expect(screen.getByText(/건너뛴 기기 \(1대\)/)).toBeInTheDocument();
    expect(screen.getByText(/AOS-BUSY · 다른 작업이 사용 중/)).toBeInTheDocument();
    expect(screen.getByText(/· 실시간/)).toBeInTheDocument();

    // Emit independent progress on AOS lane only.
    sse.emit(aosJob.job_id, {
      type: "scenario_finished",
      data: {
        job_id: aosJob.job_id,
        scenario_index: 0,
        completed_scenarios: 1,
        total_scenarios: 2,
        result: { scenario_filename: "a.yaml", run_id: "run-aos-1", status: "UNCHANGED", headline: "ok", error: null },
      },
    });
    expect(screen.getByRole("progressbar", { name: "AOS-01 진행률" })).toHaveAttribute("aria-valuenow", "50");
    expect(screen.getByRole("progressbar", { name: "IOS-01 진행률" })).toHaveAttribute("aria-valuenow", "0");
    expect(screen.getByRole("progressbar", { name: "멀티 배치 전체 진행률" })).toHaveAttribute("aria-valuenow", "25");

    // Clicking "화면 보기" on iOS lane switches live canvas device.
    const lanes = screen.getAllByRole("listitem").filter(el => el.classList.contains("multi-batch-lane"));
    expect(lanes).toHaveLength(2);
    fireEvent.click(within(lanes[1]!).getByRole("button", { name: "화면 보기" }));
    expect(onSelectDevice).toHaveBeenCalledWith("IOS-01");

    // Clicking "리포트 보기" opens that run's diff report.
    fireEvent.click(within(lanes[0]!).getByRole("button", { name: "리포트 보기" }));
    expect(onRunSelect).toHaveBeenCalledWith("run-aos-1");

    // Clicking "전체 중지" calls group cancel endpoint.
    fireEvent.click(screen.getByRole("button", { name: "전체 중지" }));
    await waitFor(() => expect(cancelGroup).toHaveBeenCalledWith(GROUP_ID, undefined, SLUG));
  });

  it("opens each scenario's recorded app unless an app was chosen for the device", async () => {
    mockMultiSse();
    const createMulti = vi.spyOn(api, "createMultiQaJob").mockResolvedValue({ group_id: GROUP_ID, jobs: [], rejected: [] });
    const createOne = vi.spyOn(api, "createQaJob").mockResolvedValue(makeJob({ job_id: "3".repeat(32), serial: "AOS-01" }));
    const devices = [makeDevice({ serial: "AOS-01", platform: "android" }), makeDevice({ serial: "IOS-01", platform: "ios" })];
    const panel = (extra: { packageLocked?: boolean; devices?: typeof devices }) => (
      <BatchJobPanel
        scenarios={[{ ...makeScenario("a.yaml"), app_id: "com.game.shop" }, makeScenario("b.yaml")]}
        selectedSerial="AOS-01" platform="android" packageName="com.demo.first" ocrLanguage="ko" devices={devices} {...extra}
      />
    );
    const { rerender } = render(panel({}));
    fireEvent.click(screen.getByRole("button", { name: "전체 기기" }));
    fireEvent.click(screen.getByRole("button", { name: "전체 선택" }));
    expect(screen.getByText("앱: 시나리오를 녹화한 앱 (없으면 com.demo.first)")).toBeInTheDocument();
    expect(screen.getByText("앱: 시나리오를 녹화한 앱")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "멀티 병렬 실행 (2대)" }));
    await waitFor(() => expect(createMulti).toHaveBeenCalledWith(expect.objectContaining({
      targets: [
        { serial: "AOS-01", platform: "android", package_name: "com.demo.first", use_scenario_app: true },
        { serial: "IOS-01", platform: "ios", use_scenario_app: true },
      ],
    })));

    // The app typed for the focused device stays; the other device still follows the scenario.
    rerender(panel({ packageLocked: true }));
    expect(screen.getByText("앱: com.demo.first")).toBeInTheDocument();
    await waitFor(() => expect(screen.getByRole("button", { name: "멀티 병렬 실행 (2대)" })).toBeEnabled());
    fireEvent.click(screen.getByRole("button", { name: "멀티 병렬 실행 (2대)" }));
    await waitFor(() => expect(createMulti).toHaveBeenLastCalledWith(expect.objectContaining({
      targets: [
        { serial: "AOS-01", platform: "android", package_name: "com.demo.first", use_scenario_app: false },
        { serial: "IOS-01", platform: "ios", use_scenario_app: true },
      ],
    })));

    // With one device there is no device list, so the app is named above the start button.
    rerender(panel({ devices: devices.slice(0, 1) }));
    expect(screen.getByText("실행할 앱: 시나리오를 녹화한 앱 (없으면 com.demo.first)")).toBeInTheDocument();
    await waitFor(() => expect(screen.getByRole("button", { name: "배치 실행" })).toBeEnabled());
    fireEvent.click(screen.getByRole("button", { name: "배치 실행" }));
    await waitFor(() => expect(createOne).toHaveBeenCalledWith(expect.objectContaining({ package_name: "com.demo.first", use_scenario_app: true })));
  });

  it("shows finished results in plain Korean and keeps a missing baseline apart from failures", async () => {
    mockMultiSse();
    const result = (scenario_filename: string, status: string, error: string | null = null) =>
      ({ scenario_filename, run_id: null, status, headline: null, error });
    const noBaseline = "BASELINE_NOT_FOUND: No baseline run exists for this scenario; run mode=baseline first";
    const done = { completed_scenarios: 2, finished_at: "2026-12-09T00:01:00Z" };
    const devices = [
      makeDevice({ serial: "AOS-01", platform: "android" }),
      makeDevice({ serial: "IOS-01", platform: "ios" }),
      makeDevice({ serial: "AOS-02", platform: "android" }),
    ];
    vi.spyOn(api, "createMultiQaJob").mockResolvedValue({
      group_id: GROUP_ID,
      rejected: [],
      jobs: [
        makeJob({ job_id: "1".repeat(32), serial: "AOS-01", ...done, status: "SUCCEEDED",
          results: [result("a.yaml", "UNCHANGED"), result("b.yaml", "NO_BASELINE", noBaseline)] }),
        makeJob({ job_id: "2".repeat(32), serial: "IOS-01", platform: "ios", ...done, status: "FAILED", error: "1 of 2 scenarios failed",
          results: [result("a.yaml", "ERROR", "GO_IOS_COMMAND_FAILED: go-ios 'launch' failed"), result("b.yaml", "CHANGED")] }),
        makeJob({ job_id: "3".repeat(32), serial: "AOS-02", ...done, status: "SUCCEEDED",
          results: [result("a.yaml", "NO_BASELINE", noBaseline), result("b.yaml", "NO_BASELINE", noBaseline)] }),
      ],
    });
    render(
      <BatchJobPanel scenarios={[makeScenario("a.yaml"), makeScenario("b.yaml")]} selectedSerial="AOS-01" platform="android"
        packageName="" ocrLanguage="ko" devices={devices} />,
    );
    fireEvent.click(screen.getByRole("button", { name: "전체 기기" }));
    fireEvent.click(screen.getByRole("button", { name: "전체 선택" }));
    fireEvent.click(screen.getByRole("button", { name: "멀티 병렬 실행 (3대)" }));

    await screen.findByRole("list", { name: "기기별 병렬 실행 현황" });
    const lanes = screen.getAllByRole("listitem").filter(el => el.classList.contains("multi-batch-lane"));
    const [partly, failed, none] = lanes.map(lane => within(lane));
    expect(partly!.getByText("완료 · 기준 화면 없음 1개")).toHaveClass("quality-unknown");
    expect(partly!.getByText("이상 없음")).toHaveClass("quality-pass");
    expect(partly!.getByText("기준 화면 없음")).toHaveClass("quality-unknown");
    expect(partly!.getByText(/시나리오 1개는 이 기기에 맞는 기준 화면이 없어 비교하지 않았어요.*시나리오만 골라/)).toBeInTheDocument();
    expect(partly!.queryByText(/실패/)).not.toBeInTheDocument();

    expect(failed!.getByText("시나리오 2개 중 1개가 실패했어요.")).toBeInTheDocument();
    expect(failed!.getByText("실행 실패")).toHaveClass("quality-fail");
    expect(failed!.getByText(/앱을 열지 못했어요/)).toHaveAttribute("title", expect.stringContaining("GO_IOS_COMMAND_FAILED"));
    expect(failed!.getByText("달라진 곳 있음")).toBeInTheDocument();

    expect(none!.getAllByText("기준 화면 없음")).toHaveLength(3); // the device badge and both scenarios
    expect(screen.queryByText(/scenarios failed|BASELINE_NOT_FOUND|ERROR|CHANGED/)).not.toBeInTheDocument();
  });

  it("switches to single listQaJobs polling when 5+ devices run concurrently to avoid HTTP/1.1 SSE starvation", async () => {
    const sse = mockMultiSse();
    const fiveJobs = [1, 2, 3, 4, 5].map(n =>
      makeJob({ job_id: `${n}`.repeat(32), serial: `DEV-${n}`, completed_scenarios: 0, total_scenarios: 2 }),
    );
    const updatedJobs = fiveJobs.map(j => ({ ...j, completed_scenarios: 1 }));
    const listSpy = vi.spyOn(api, "listQaJobs").mockResolvedValue({
      items: updatedJobs,
      active_serials: fiveJobs.map(j => j.serial),
    });

    render(
      <BatchJobPanel
        scenarios={[makeScenario("a.yaml"), makeScenario("b.yaml")]}
        selectedSerial="DEV-1"
        platform="android"
        packageName=""
        ocrLanguage="ko"
        projectSlug={SLUG}
        devices={fiveJobs.map(j => makeDevice({ serial: j.serial }))}
        resumeJobs={fiveJobs}
      />,
    );

    await waitFor(() => expect(listSpy).toHaveBeenCalled());
    expect(sse.spy).not.toHaveBeenCalled();
    expect(listSpy.mock.calls[0]![1]).toBe(SLUG);
    expect(listSpy.mock.calls[0]![2]).toBe(GROUP_ID);
    expect(screen.getByText(/몇 초마다 새로 확인/)).toBeInTheDocument();
    await waitFor(() =>
      expect(screen.getByRole("progressbar", { name: "멀티 배치 전체 진행률" })).toHaveAttribute("aria-valuenow", "50"),
    );
  });

  it("formats LiveJobPill and aggregate progress for multiple concurrent jobs", () => {
    const j1 = makeJob({ job_id: "1".repeat(32), serial: "AOS-01", completed_scenarios: 1, total_scenarios: 2 });
    const j2 = makeJob({ job_id: "2".repeat(32), serial: "IOS-01", completed_scenarios: 0, total_scenarios: 2, current_step_index: 1, current_step_total: 2 });
    const agg = multiJobsAggregateProgress([j1, j2]);
    expect(agg).toEqual({ completedScenarios: 1, totalScenarios: 4, percent: 38, activeCount: 2 });

    const onOpen = vi.fn();
    render(<LiveJobPill job={j1} jobs={[j1, j2]} onOpen={onOpen} />);
    const btn = screen.getByRole("button", { name: /멀티 배치 2대 실행 중 · 1\/4 · 38%/ });
    fireEvent.click(btn);
    expect(onOpen).toHaveBeenCalledTimes(1);
  });

  it("sends exact URLs and strict-JSON bodies for multi-device API client methods", async () => {
    const fetchMock = vi.fn().mockImplementation(() =>
      Promise.resolve(
        new Response(JSON.stringify({ group_id: GROUP_ID, jobs: [], rejected: [], items: [], active_serials: [], cancelled_count: 0 }), {
          status: 202,
          headers: { "content-type": "application/json" },
        }),
      ),
    );
    vi.stubGlobal("fetch", fetchMock);

    await api.createMultiQaJob({
      targets: [{ serial: "AOS-1" }, { serial: "IOS-1", platform: "ios" }],
      scenario_filenames: ["a.yaml"],
      mode: "compare",
      project_slug: SLUG,
    });
    expect(String(fetchMock.mock.calls[0]![0])).toContain("/api/v1/qa-runs/jobs/multi");

    await api.cancelQaJobGroup(GROUP_ID, undefined, SLUG);
    expect(String(fetchMock.mock.calls[1]![0])).toContain(`/api/v1/qa-runs/jobs/groups/${GROUP_ID}/cancel?project_slug=${SLUG}`);
    expect(fetchMock.mock.calls[1]![1]?.body).toBe("{}");

    fetchMock.mockResolvedValueOnce(
      new Response(JSON.stringify({ items: [], active_serials: [] }), {
        status: 200,
        headers: { "content-type": "application/json" },
      }),
    );
    await api.listQaJobs(undefined, SLUG, GROUP_ID);
    const listUrl = String(fetchMock.mock.calls[2]![0]);
    expect(listUrl).toContain("/api/v1/qa-runs/jobs?");
    expect(listUrl).toContain(`project_slug=${SLUG}`);
    expect(listUrl).toContain(`group_id=${GROUP_ID}`);
  });

  it("blocks same-platform multi-device baseline mode and does not revert finished multi-lanes on stale resumeJobs (M1, M3)", async () => {
    const sse = mockMultiSse();
    const aosJob = makeJob({ job_id: "3".repeat(32), serial: "AOS-01", platform: "android", completed_scenarios: 0, total_scenarios: 1, scenario_filenames: ["a.yaml"] });
    const iosJob = makeJob({ job_id: "4".repeat(32), serial: "IOS-01", platform: "ios", completed_scenarios: 0, total_scenarios: 1, scenario_filenames: ["a.yaml"] });
    const devices = [
      makeDevice({ serial: "AOS-01", platform: "android" }),
      makeDevice({ serial: "AOS-02", platform: "android" }),
      makeDevice({ serial: "IOS-01", platform: "ios" }),
    ];

    const { rerender } = render(
      <BatchJobPanel
        scenarios={[makeScenario("a.yaml")]}
        selectedSerial="AOS-01"
        platform="android"
        packageName=""
        ocrLanguage="ko"
        projectSlug={SLUG}
        devices={devices}
      />,
    );

    // M3: selecting 2 Android devices + Baseline mode disables start and shows warning.
    fireEvent.click(screen.getByRole("button", { name: "AOS만" }));
    fireEvent.click(screen.getByRole("button", { name: "전체 선택" }));
    fireEvent.change(screen.getByLabelText("배치 실행 모드"), { target: { value: "baseline" } });
    expect(screen.getByRole("button", { name: "멀티 병렬 실행 (2대)" })).toBeDisabled();
    expect(screen.getByText(/'기준 화면 저장'은 같은 종류의 기기를 함께 실행할 수 없어요/)).toBeInTheDocument();

    // M1: when all resumed jobs finish locally, a stale parent re-render with an old active resumeJobs must not wipe out the finished lanes.
    rerender(
      <BatchJobPanel
        scenarios={[makeScenario("a.yaml")]}
        selectedSerial="AOS-01"
        platform="android"
        packageName=""
        ocrLanguage="ko"
        projectSlug={SLUG}
        devices={devices}
        resumeJobs={[aosJob, iosJob]}
      />,
    );
    await waitFor(() => expect(sse.spy).toHaveBeenCalledTimes(2));

    sse.emit(aosJob.job_id, { type: "job_finished", data: { ...aosJob, status: "SUCCEEDED", completed_scenarios: 1 } });
    sse.emit(iosJob.job_id, { type: "job_finished", data: { ...iosJob, status: "SUCCEEDED", completed_scenarios: 1 } });

    // Re-render with stale active iosJob snapshot (simulating parent lag by one render).
    rerender(
      <BatchJobPanel
        scenarios={[makeScenario("a.yaml")]}
        selectedSerial="AOS-01"
        platform="android"
        packageName=""
        ocrLanguage="ko"
        projectSlug={SLUG}
        devices={devices}
        resumeJobs={[iosJob]}
      />,
    );

    const lanes = screen.getAllByRole("listitem").filter(el => el.classList.contains("multi-batch-lane"));
    expect(lanes).toHaveLength(2);
    expect(screen.getByText("병렬 완료 (2대)")).toBeInTheDocument();
  });

  it("keeps all active jobs lifted from LiveManagerView to Workspace without legacy callback clobbering (H1)", async () => {
    const sse = mockMultiSse();
    const aosJob = makeJob({ job_id: "5".repeat(32), serial: "AOS-01", platform: "android", project_slug: null });
    const iosJob = makeJob({ job_id: "6".repeat(32), serial: "IOS-01", platform: "ios", project_slug: null });
    vi.spyOn(api, "list").mockResolvedValue({ items: [], total: 0, offset: 0, limit: 50 });
    vi.spyOn(api, "listDevices").mockResolvedValue({
      adb_available: true,
      adb_path: "adb",
      devices: [
        makeDevice({ serial: "AOS-01", platform: "android" }),
        makeDevice({ serial: "IOS-01", platform: "ios" }),
      ],
    });
    vi.spyOn(api, "listDevicePackages").mockResolvedValue({ packages: [], foreground_package: null });
    vi.spyOn(api, "listScenarios").mockResolvedValue([makeScenario("a.yaml")]);
    vi.spyOn(api, "listQaRuns").mockResolvedValue({ items: [], latest_baselines: {} });
    vi.spyOn(api, "listRecordings").mockResolvedValue({ items: [] });
    vi.spyOn(api, "listQaJobs").mockResolvedValue({
      items: [aosJob, iosJob],
      active_serials: ["AOS-01", "IOS-01"],
    });

    const onActiveJobChange = vi.fn();
    const onActiveJobsChange = vi.fn();
    const { unmount } = render(
      <LiveManagerView
        resumeJobs={[aosJob, iosJob]}
        onActiveJobChange={onActiveJobChange}
        onActiveJobsChange={onActiveJobsChange}
      />,
    );
    await waitFor(() => expect(onActiveJobsChange).toHaveBeenCalled());
    expect(onActiveJobsChange.mock.calls.at(-1)![0]).toHaveLength(2);
    expect(onActiveJobChange).not.toHaveBeenCalled();
    unmount();

    // Full Workspace on #live recovers both active jobs and keeps the multi-device header pill intact.
    window.location.hash = "#live";
    render(<Workspace />);
    await waitFor(() => expect(screen.getByRole("button", { name: /멀티 배치 2대 실행 중/ })).toBeInTheDocument());
    expect(sse.spy).toHaveBeenCalled();
  });
});
