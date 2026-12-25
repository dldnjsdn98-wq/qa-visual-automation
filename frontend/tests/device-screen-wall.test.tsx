import { act, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { LiveManagerView } from "../components/live-manager";
import { DeviceScreenWall, WALL_STAGGER_MS } from "../components/live/device-screen-wall";
import { api } from "../lib/api";
import type { DeviceInfo, QaBatchJob } from "../lib/types";

afterEach(() => {
  vi.useRealTimers();
  vi.restoreAllMocks();
});

function makeDevice(overrides: Partial<DeviceInfo> & { serial: string }): DeviceInfo {
  return {
    state: "device",
    model: overrides.serial,
    platform: "android",
    screen_size: { width: 1080, height: 2400 },
    ...overrides,
  };
}

function makeJob(serial: string): QaBatchJob {
  return {
    job_id: "a".repeat(32),
    group_id: "b".repeat(32),
    status: "RUNNING",
    serial,
    platform: "android",
    project_slug: null,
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
    completed_scenarios: 1,
    current_scenario: "b.yaml",
    current_step_index: 1,
    current_step_total: 2,
    current_step_name: "tap_shop",
    run_ids: ["run-1"],
    results: [],
    error: null,
    created_at: "2026-12-09T00:00:00Z",
    started_at: "2026-12-09T00:00:01Z",
    finished_at: null,
  };
}

describe("Multi-Device Live Wall", () => {
  it("keeps plain deviceScreenUrl unchanged and appends thumbnail params when requested", () => {
    const plain = api.deviceScreenUrl("DEV-1", 123);
    expect(plain).toMatch(/\/api\/v1\/devices\/DEV-1\/screen\?t=123$/);

    const thumb = api.deviceScreenUrl("IOS-1", 456, {
      maxWidth: 480,
      format: "jpeg",
      quality: 75,
      platform: "ios",
    });
    expect(thumb).toContain("/api/v1/devices/IOS-1/screen?");
    expect(thumb).toContain("platform=ios");
    expect(thumb).toContain("max_width=480");
    expect(thumb).toContain("format=jpeg");
    expect(thumb).toContain("quality=75");
    expect(thumb).toContain("t=456");
  });

  it("renders all connected devices simultaneously with active job overlay, isolates per-tile image errors, and drills down on click", () => {
    const onFocusDevice = vi.fn();
    const onSwitchToSingle = vi.fn();
    const devices = [
      makeDevice({ serial: "AOS-01", model: "Galaxy S24", platform: "android" }),
      makeDevice({ serial: "IOS-01", model: "iPhone 15", platform: "ios", screen_size: { width: 1179, height: 2556 } }),
      makeDevice({ serial: "AOS-02", model: "Pixel 8", platform: "android" }),
    ];

    render(
      <DeviceScreenWall
        devices={devices}
        selectedSerial="AOS-01"
        activeJobs={[makeJob("AOS-01")]}
        onFocusDevice={onFocusDevice}
        onSwitchToSingle={onSwitchToSingle}
      />,
    );

    const tiles = screen.getAllByRole("listitem");
    expect(tiles).toHaveLength(3);

    // Every tile uses lightweight JPEG thumbnail URLs.
    const imgs = screen.getAllByRole("img");
    expect(imgs).toHaveLength(3);
    expect(imgs[0]!.getAttribute("src")).toContain("max_width=480");
    expect(imgs[0]!.getAttribute("src")).toContain("format=jpeg");
    expect(imgs[1]!.getAttribute("src")).toContain("platform=ios");

    // Busy tile displays its active batch progress bar (75%).
    expect(screen.getByRole("progressbar", { name: "AOS-01 배치 진행률" })).toHaveAttribute("aria-valuenow", "75");
    expect(within(tiles[0]!).getByText(/실행 중 75%/)).toBeInTheDocument();

    // Error on tile 2 stays isolated inside tile 2 and recovers on retry.
    fireEvent.error(imgs[1]!);
    expect(within(tiles[1]!).getByText("화면을 불러오지 못했습니다.")).toBeInTheDocument();
    expect(within(tiles[0]!).getByRole("img")).toBeInTheDocument();
    fireEvent.click(within(tiles[1]!).getByRole("button", { name: "재시도" }));
    expect(within(tiles[1]!).getByRole("img")).toBeInTheDocument();

    // Clicking tile 3's screen trigger calls onFocusDevice("AOS-02").
    fireEvent.click(within(tiles[2]!).getByRole("button", { name: /Pixel 8 \(AOS-02\) 화면 확대/ }));
    expect(onFocusDevice).toHaveBeenCalledWith("AOS-02");

    // Grid columns selector switches CSS class cleanly.
    fireEvent.change(screen.getByLabelText("월 그리드 열 수"), { target: { value: "3" } });
    expect(screen.getByRole("list", { name: "연결 기기 동시 화면 목록" })).toHaveClass("wall-grid-cols-3");
  });

  it("staggers wall refresh ticks across connected devices", () => {
    vi.useFakeTimers();
    const devices = [
      makeDevice({ serial: "DEV-1" }),
      makeDevice({ serial: "DEV-2" }),
    ];
    render(
      <DeviceScreenWall
        devices={devices}
        selectedSerial="DEV-1"
        onFocusDevice={vi.fn()}
        onSwitchToSingle={vi.fn()}
      />,
    );

    const beforeSrcs = screen.getAllByRole("img").map(img => img.getAttribute("src"));
    vi.advanceTimersByTime(100);
    fireEvent.click(screen.getByRole("button", { name: "전체 새로고침" }));

    // Immediately after clicking: DEV-1 updates, DEV-2 waits for WALL_STAGGER_MS.
    const immediateSrcs = screen.getAllByRole("img").map(img => img.getAttribute("src"));
    expect(immediateSrcs[0]).not.toBe(beforeSrcs[0]);
    expect(immediateSrcs[1]).toBe(beforeSrcs[1]);

    act(() => {
      vi.advanceTimersByTime(WALL_STAGGER_MS);
    });
    const afterStaggerSrcs = screen.getAllByRole("img").map(img => img.getAttribute("src"));
    expect(afterStaggerSrcs[1]).not.toBe(beforeSrcs[1]);
  });

  it("toggles between Single View and Multi-Device Live Wall inside LiveManagerView and focuses clicked device", async () => {
    vi.spyOn(api, "listDevices").mockResolvedValue({
      adb_available: true,
      adb_path: "adb",
      devices: [
        makeDevice({ serial: "AOS-01", model: "Galaxy S24", platform: "android" }),
        makeDevice({ serial: "IOS-01", model: "iPhone 15", platform: "ios" }),
      ],
    });
    vi.spyOn(api, "listDevicePackages").mockResolvedValue({ packages: [], foreground_package: null });
    vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    vi.spyOn(api, "listQaRuns").mockResolvedValue({ items: [], latest_baselines: {} });
    vi.spyOn(api, "listRecordings").mockResolvedValue({ items: [] });

    render(<LiveManagerView />);

    const wallToggle = await screen.findByRole("button", { name: "2대 함께 보기" });
    fireEvent.click(wallToggle);

    const wallRegion = screen.getByRole("region", { name: "멀티 기기 라이브 월" });
    const tiles = within(wallRegion).getAllByRole("listitem");
    expect(tiles).toHaveLength(2);

    // Click iOS tile to drill down into single-device canvas focused on IOS-01.
    fireEvent.click(within(tiles[1]!).getByRole("button", { name: /iPhone 15 \(IOS-01\) 화면 확대/ }));

    await waitFor(() => expect(screen.queryByRole("region", { name: "멀티 기기 라이브 월" })).not.toBeInTheDocument());
    expect(screen.getByRole("button", { name: "한 대 보기" })).toHaveAttribute("aria-pressed", "true");
    expect(screen.getByLabelText("연결된 기기")).toHaveValue("IOS-01");
  });

  it("pauses auto-refresh while tab is hidden, refreshes immediately on visibility return, and scales stagger for 15 devices (M1, L8)", () => {
    vi.useFakeTimers();
    const devices = Array.from({ length: 15 }, (_, idx) => makeDevice({ serial: `DEV-${idx + 1}` }));
    render(
      <DeviceScreenWall
        devices={devices}
        selectedSerial="DEV-1"
        onFocusDevice={vi.fn()}
        onSwitchToSingle={vi.fn()}
      />,
    );

    fireEvent.change(screen.getByLabelText("월 자동 갱신 주기"), { target: { value: "2000" } });
    const initialLastSrc = screen.getAllByRole("img")[14]!.getAttribute("src");

    // Hidden tab skips interval sweep completely.
    Object.defineProperty(document, "hidden", { value: true, configurable: true });
    act(() => {
      vi.advanceTimersByTime(4000);
    });
    expect(screen.getAllByRole("img")[14]!.getAttribute("src")).toBe(initialLastSrc);

    // Returning to visible tab triggers an immediate sweep whose scaled stagger completes within 2000ms.
    Object.defineProperty(document, "hidden", { value: false, configurable: true });
    act(() => {
      document.dispatchEvent(new Event("visibilitychange"));
      vi.advanceTimersByTime(1950);
    });
    expect(screen.getAllByRole("img")[14]!.getAttribute("src")).not.toBe(initialLastSrc);
  });
});
