import { act, cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { IOS_STATUS_POLL_MS, LiveManagerView } from "../components/live-manager";
import { IosSetupGuide, tunnelStepState, usbStepState, wdaStepState } from "../components/live/ios-setup-guide";
import { api } from "../lib/api";
import type { DeviceList, IosDeviceStatus } from "../lib/types";

afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.restoreAllMocks();
});

const IOS_SERIAL = "00008110-000A1B2C3D4E";
const ADMIN_CMD = 'Start-Process ios.exe -ArgumentList "tunnel start" -Verb RunAs';

function iosStatus(over: Partial<IosDeviceStatus> = {}): IosDeviceStatus {
  return {
    serial: IOS_SERIAL,
    platform: "ios",
    usb_connected: true,
    trusted: true,
    model: "iPhone 15 Pro",
    os_version: "17.4",
    go_ios_available: true,
    go_ios_path: "C:/tools/ios.exe",
    wintun_available: true,
    wintun_path: "C:/tools/wintun.dll",
    tunnel_required: true,
    tunnel_running: false,
    requires_admin_tunnel: true,
    admin_command: ADMIN_CMD,
    wda_reachable: false,
    wda_url: "http://127.0.0.1:8100",
    wda_port: 8100,
    ready: false,
    error: null,
    ...over,
  };
}

const readyStatus = iosStatus({ tunnel_running: true, wda_reachable: true, ready: true, admin_command: null });

const iosDevices: DeviceList = {
  adb_available: false,
  adb_path: null,
  devices: [{ serial: IOS_SERIAL, state: "device", model: "iPhone 15 Pro", platform: "ios", os_version: "17.4", scale_factor: 3 }],
  providers: [{ platform: "ios", available: true, backend: "go-ios", binary_path: "C:/tools/ios.exe", device_count: 1, error: null }],
};

const androidDevices: DeviceList = {
  adb_available: true,
  adb_path: "C:/platform-tools/adb.exe",
  devices: [{ serial: "OPD2413", state: "device", model: "CPH2413", platform: "android" }],
};

function stubLive(devices: DeviceList) {
  vi.spyOn(api, "listDevices").mockResolvedValue(devices);
  vi.spyOn(api, "listDevicePackages").mockResolvedValue({ packages: [], foreground_package: null });
  vi.spyOn(api, "listScenarios").mockResolvedValue([]);
  vi.spyOn(api, "listQaRuns").mockResolvedValue({ items: [], latest_baselines: {} });
  vi.spyOn(api, "listRecordings").mockResolvedValue({ items: [] });
}

describe("UI-UX-05 IosSetupGuide", () => {
  it("derives per-step states", () => {
    expect(usbStepState(null)).toBe("warn");
    expect(usbStepState(iosStatus({ usb_connected: false, trusted: false }))).toBe("error");
    expect(usbStepState(iosStatus({ trusted: false }))).toBe("warn");
    expect(tunnelStepState(iosStatus({ tunnel_required: false }))).toBe("ok");
    expect(tunnelStepState(iosStatus({ wintun_available: false }))).toBe("error");
    expect(wdaStepState(iosStatus())).toBe("warn");
    expect(wdaStepState(iosStatus({ tunnel_running: true }))).toBe("error");
    expect(wdaStepState(readyStatus)).toBe("ok");
  });

  it("shows the admin tunnel command with 1-click copy, polling indicator and WDA restart", async () => {
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, "clipboard", { value: { writeText }, configurable: true });
    const onRestartWda = vi.fn();
    const onRefresh = vi.fn();
    const { container, rerender } = render(
      <IosSetupGuide serial={IOS_SERIAL} status={iosStatus()} pollingActive onRefresh={onRefresh} onRestartWda={onRestartWda} />,
    );
    expect(screen.getByText("iOS 연결 준비 필요")).toBeInTheDocument();
    expect(container.querySelector("details")?.open).toBe(true);
    expect(container.querySelectorAll("ol.ios-stepper > li.ios-step-card")).toHaveLength(3);
    expect(container.querySelector("code.ios-admin-cmd")?.textContent).toBe(ADMIN_CMD);
    expect(screen.getAllByText("3초 간격 자동 감지 중…")).toHaveLength(1);

    fireEvent.click(screen.getByRole("button", { name: "관리자 PowerShell 명령 복사" }));
    await waitFor(() => expect(writeText).toHaveBeenCalledWith(ADMIN_CMD));
    expect(await screen.findByRole("button", { name: "복사됨" })).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "WDA 재기동" }));
    expect(onRestartWda).toHaveBeenCalledTimes(1);
    fireEvent.click(screen.getByRole("button", { name: "상태 새로고침" }));
    expect(onRefresh).toHaveBeenCalledTimes(1);

    rerender(<IosSetupGuide serial={IOS_SERIAL} status={iosStatus()} busy onRefresh={onRefresh} onRestartWda={onRestartWda} />);
    expect(screen.getByRole("button", { name: "WDA 재기동" })).toBeDisabled();
    expect(screen.queryByText("3초 간격 자동 감지 중…")).toBeNull();
  });

  it("collapses with a ready badge and the WDA url once ready", () => {
    const { container } = render(<IosSetupGuide serial={IOS_SERIAL} status={readyStatus} onRefresh={() => undefined} onRestartWda={() => undefined} />);
    expect(screen.getByText("iOS 준비 완료")).toBeInTheDocument();
    expect(container.querySelector("details")?.open).toBe(false);
    expect(screen.getByText("http://127.0.0.1:8100")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "WDA 재기동" })).toBeNull();
    expect(container.querySelector("code.ios-admin-cmd")).toBeNull();
  });
});

describe("UI-UX-05 LiveManagerView iOS status polling", () => {
  it("polls every 3s until ready, then stops", async () => {
    vi.useFakeTimers({ toFake: ["setInterval", "clearInterval"] });
    stubLive(iosDevices);
    const getStatus = vi.spyOn(api, "getIosDeviceStatus").mockResolvedValue(iosStatus());
    render(<LiveManagerView />);
    await waitFor(() => expect(getStatus).toHaveBeenCalledTimes(1));
    expect(getStatus).toHaveBeenCalledWith(IOS_SERIAL, expect.anything());
    expect(await screen.findByText("iOS 연결 준비 필요")).toBeInTheDocument();
    expect(screen.getByText("3초 간격 자동 감지 중…")).toBeInTheDocument();

    getStatus.mockResolvedValue(readyStatus);
    await act(async () => { vi.advanceTimersByTime(IOS_STATUS_POLL_MS); });
    await waitFor(() => expect(getStatus).toHaveBeenCalledTimes(2));
    expect(await screen.findByText("iOS 준비 완료")).toBeInTheDocument();
    expect(screen.queryByText("3초 간격 자동 감지 중…")).toBeNull();

    await act(async () => { vi.advanceTimersByTime(IOS_STATUS_POLL_MS * 3); });
    expect(getStatus).toHaveBeenCalledTimes(2);
  });

  it("keeps status errors inside the guide and restarts WDA then re-checks", async () => {
    stubLive(iosDevices);
    const getStatus = vi.spyOn(api, "getIosDeviceStatus")
      .mockRejectedValueOnce(new Error("backend offline"))
      .mockResolvedValue(iosStatus({ tunnel_running: true }));
    const restart = vi.spyOn(api, "restartIosWda").mockResolvedValue({ serial: IOS_SERIAL, ok: true, wda_url: "http://127.0.0.1:8100", wda_port: 8100, bundle_id: "com.facebook.WebDriverAgentRunner.xctrunner", pid: 4242, error: null });
    render(<LiveManagerView />);
    expect(await screen.findByText("iOS 상태 확인 실패: backend offline")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "상태 새로고침" }));
    const restartButton = await screen.findByRole("button", { name: "WDA 재기동" });
    expect(screen.queryByText(/iOS 상태 확인 실패/)).toBeNull();
    const callsBefore = getStatus.mock.calls.length;
    fireEvent.click(restartButton);
    await waitFor(() => expect(restart).toHaveBeenCalledWith(IOS_SERIAL));
    await waitFor(() => expect(getStatus.mock.calls.length).toBeGreaterThan(callsBefore));
    expect(await screen.findByText(/WDA 재기동 요청 완료/)).toBeInTheDocument();
  });

  it("never requests iOS status for Android devices", async () => {
    stubLive(androidDevices);
    const getStatus = vi.spyOn(api, "getIosDeviceStatus");
    render(<LiveManagerView />);
    await waitFor(() => expect(screen.getByLabelText("연결된 기기")).toHaveValue("OPD2413"));
    expect(getStatus).not.toHaveBeenCalled();
    expect(screen.queryByText("iOS 연결 준비 필요")).toBeNull();
  });
});
