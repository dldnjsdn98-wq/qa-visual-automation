import { act, cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { DIAGNOSTICS_IOS_POLL_MS, SystemDiagnosticsView, normalizeIosDiagnostics } from "../components/system-diagnostics";
import { api } from "../lib/api";
import type { IosDiagnosticsInfo, SystemDiagnostics } from "../lib/types";

afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.restoreAllMocks();
});

const ADMIN_CMD = 'Start-Process powershell -Verb RunAs -ArgumentList \'-NoExit\',\'-Command\',\'& "C:/tools/ios.exe" tunnel start --userspace=false\'';
const IOS_TITLE = /iOS \(go-ios · WDA\)/;

function iosInfo(over: Partial<IosDiagnosticsInfo> = {}): IosDiagnosticsInfo {
  return {
    go_ios_available: true,
    go_ios_path: "C:/tools/ios.exe",
    wintun_available: true,
    wintun_path: "C:/tools/wintun.dll",
    tunnel_running: true,
    requires_admin_tunnel: true,
    admin_command: null,
    device_count: 1,
    error: null,
    ...over,
  };
}

function diagnostics(top: Partial<Omit<SystemDiagnostics, "database" | "ocr" | "adb">> = {}): SystemDiagnostics {
  return {
    app_mode: "managed",
    app_data_dir: "C:/AppData/QA",
    bundle_root: "C:/Program Files/QA",
    paths: {
      storage_root: "C:/AppData/QA/storage",
      scenarios_root: "C:/AppData/QA/scenarios",
      qa_runs_root: "C:/AppData/QA/qa_runs",
      recordings_root: "C:/AppData/QA/recordings",
    },
    checked_at: "2026-12-06T00:00:00Z",
    ...top,
    database: { status: "ok", mode: "embedded_pg", host: "127.0.0.1", port: 5432, pg_bin_available: true, pg_bin_dir: "C:/Program Files/QA/pg/bin", error: null },
    ocr: { status: "ok", python_path: "C:/AppData/QA/ocr/python.exe", python_source: "app_data", model_root: "C:/AppData/QA/ocr/models", model_source: "app_data", can_migrate_legacy_cache: false },
    adb: { status: "ok", available: true, adb_path: "C:/platform-tools/adb.exe", device_count: 2 },
  };
}

function card(title: RegExp) {
  const heading = screen.getByRole("heading", { name: title });
  const article = heading.closest("article");
  if (!article) throw new Error(`card not found: ${title}`);
  return { heading, article: article as HTMLElement };
}

/** Healthy tools and technical details are folded; open everything to check their values. */
const unfoldAll = () => document.querySelectorAll("details").forEach(details => { details.open = true; });

describe("SystemDiagnosticsView iOS (go-ios · WDA) card", () => {
  it("omits the iOS card on legacy backends and keeps the 4 existing cards", async () => {
    vi.spyOn(api, "getSystemDiagnostics").mockResolvedValue(diagnostics());
    const { container } = render(<SystemDiagnosticsView />);
    await waitFor(() => expect(container.querySelector('time[datetime="2026-12-06T00:00:00Z"]')).toBeInTheDocument());
    unfoldAll();

    expect(container.querySelectorAll("article.diag-card")).toHaveLength(4);
    for (const title of [/Database/, /OCR Engine/, /Android \(ADB\)/, /앱 모드/]) expect(card(title).heading).toBeVisible();
    expect(screen.queryByRole("heading", { name: IOS_TITLE })).toBeNull();
    expect(container.querySelector("code.ios-admin-cmd")).toBeNull();
  });

  it("shows 미설치 with prepare-go-ios.ps1 / QA_GO_IOS_PATH guidance when go-ios is missing", async () => {
    vi.spyOn(api, "getSystemDiagnostics").mockResolvedValue(diagnostics({
      ios: iosInfo({ go_ios_available: false, go_ios_path: null, wintun_available: false, wintun_path: null, tunnel_running: false, requires_admin_tunnel: false, device_count: 0 }),
    }));
    const { container } = render(<SystemDiagnosticsView />);
    await screen.findByText(/마지막 확인/);
    unfoldAll();

    expect(container.querySelectorAll("article.diag-card")).toHaveLength(5);
    const ios = card(IOS_TITLE);
    expect(within(ios.heading).getByText("미설치")).toHaveClass("diag-badge-error");
    expect(within(ios.article).getByText("scripts/prepare-go-ios.ps1")).toBeVisible();
    expect(within(ios.article).getByText(/QA_GO_IOS_PATH/)).toBeVisible();
    expect(within(ios.article).getAllByText("없음").length).toBeGreaterThanOrEqual(2);
    expect(within(ios.article).getByText("미실행")).toBeVisible();
    expect(within(ios.article).getByText("0")).toBeVisible();
    expect(within(ios.article).queryByRole("button")).toBeNull();
  });

  it("does not poll in the background on the real Windows payload when go-ios is missing", async () => {
    vi.useFakeTimers({ toFake: ["setInterval", "clearInterval"] });
    const getDiagnostics = vi.spyOn(api, "getSystemDiagnostics").mockResolvedValue(diagnostics({
      ios: iosInfo({ go_ios_available: false, go_ios_path: null, requires_admin_tunnel: true, tunnel_running: false, admin_command: null, device_count: 0 }),
    }));
    render(<SystemDiagnosticsView />);
    await screen.findByText(/마지막 확인/);
    unfoldAll();

    const ios = card(IOS_TITLE);
    expect(within(ios.heading).getByText("미설치")).toHaveClass("diag-badge-error");
    expect(within(ios.article).queryByText("3초 간격 자동 감지 중…")).toBeNull();
    expect(ios.article.querySelector("code.ios-admin-cmd")).toBeNull();

    await act(async () => { vi.advanceTimersByTime(DIAGNOSTICS_IOS_POLL_MS * 5); });
    expect(getDiagnostics).toHaveBeenCalledTimes(1);
  });

  it("shows the iOS 17+ tunnel warning, copies the admin PowerShell command and auto-detects the tunnel every 3s", async () => {
    vi.useFakeTimers({ toFake: ["setInterval", "clearInterval"] });
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, "clipboard", { value: { writeText }, configurable: true });
    const getDiagnostics = vi.spyOn(api, "getSystemDiagnostics").mockResolvedValue(diagnostics({
      ios: iosInfo({ requires_admin_tunnel: true, tunnel_running: false, admin_command: ADMIN_CMD, device_count: 1 }),
    }));

    render(<SystemDiagnosticsView />);
    await waitFor(() => expect(document.querySelector('time[datetime="2026-12-06T00:00:00Z"]')).toBeInTheDocument());

    const ios = card(IOS_TITLE);
    // The command the user has to run is visible without unfolding anything.
    expect(ios.article.querySelector("code.ios-admin-cmd")).toBeVisible();
    unfoldAll();
    expect(within(ios.heading).getByText("터널 필요")).toHaveClass("diag-badge-warn");
    expect(within(ios.article).getByText("미실행")).toBeVisible();
    expect(within(ios.article).getByText("사용 가능")).toBeVisible();
    expect(ios.article.querySelector("code.ios-admin-cmd")?.textContent).toBe(ADMIN_CMD);
    expect(within(ios.article).getByText("3초 간격 자동 감지 중…")).toBeVisible();
    expect(within(ios.article).queryByText(/prepare-go-ios/)).toBeNull();

    fireEvent.click(within(ios.article).getByRole("button", { name: "관리자 PowerShell 명령 복사" }));
    await waitFor(() => expect(writeText).toHaveBeenCalledWith(ADMIN_CMD));
    expect(await within(ios.article).findByRole("button", { name: "복사됨" })).toBeVisible();

    // The user starts the tunnel; the next silent 3s poll picks it up and polling stops.
    getDiagnostics.mockResolvedValue(diagnostics({ checked_at: "2026-12-06T00:00:03Z", ios: iosInfo({ tunnel_running: true }) }));
    await act(async () => { vi.advanceTimersByTime(DIAGNOSTICS_IOS_POLL_MS); });
    await waitFor(() => expect(getDiagnostics).toHaveBeenCalledTimes(2));
    await waitFor(() => expect(document.querySelector('time[datetime="2026-12-06T00:00:03Z"]')).toBeInTheDocument());
    expect(within(card(IOS_TITLE).heading).getByText("OK")).toHaveClass("diag-badge-ok");
    expect(document.querySelector("code.ios-admin-cmd")).toBeNull();

    await act(async () => { vi.advanceTimersByTime(DIAGNOSTICS_IOS_POLL_MS * 3); });
    expect(getDiagnostics).toHaveBeenCalledTimes(2);
  });

  it("shows OK with Wintun, running tunnel and device count when iOS is ready (no polling)", async () => {
    vi.useFakeTimers({ toFake: ["setInterval", "clearInterval"] });
    const getDiagnostics = vi.spyOn(api, "getSystemDiagnostics").mockResolvedValue(diagnostics({
      ios: iosInfo({ go_ios_available: true, tunnel_running: true, wintun_available: true, device_count: 1 }),
    }));
    render(<SystemDiagnosticsView />);
    await screen.findByText(/마지막 확인/);
    unfoldAll();

    const ios = card(IOS_TITLE);
    expect(within(ios.heading).getByText("OK")).toHaveClass("diag-badge-ok");
    expect(within(ios.article).getByText("C:/tools/ios.exe")).toBeVisible();
    expect(within(ios.article).getByText("사용 가능")).toBeVisible();
    expect(within(ios.article).getByText("C:/tools/wintun.dll")).toBeVisible();
    expect(within(ios.article).getByText("실행 중")).toBeVisible();
    expect(within(ios.article).getByText("1")).toBeVisible();
    expect(within(ios.article).queryByRole("button")).toBeNull();
    expect(within(ios.article).queryByText(/prepare-go-ios/)).toBeNull();

    await act(async () => { vi.advanceTimersByTime(DIAGNOSTICS_IOS_POLL_MS * 2); });
    expect(getDiagnostics).toHaveBeenCalledTimes(1);
  });

  it("renders the current backend's minimal go_ios { available, path } block with unknown fields marked", async () => {
    vi.spyOn(api, "getSystemDiagnostics").mockResolvedValue(diagnostics({ go_ios: { available: true, path: "C:/bundle/go-ios/ios.exe" } }));
    render(<SystemDiagnosticsView />);
    await screen.findByText(/마지막 확인/);
    unfoldAll();

    const ios = card(IOS_TITLE);
    expect(within(ios.heading).getByText("OK")).toHaveClass("diag-badge-ok");
    expect(within(ios.article).getByText("C:/bundle/go-ios/ios.exe")).toBeVisible();
    expect(within(ios.article).getAllByText("확인 불가")).toHaveLength(3);
  });
});

describe("normalizeIosDiagnostics", () => {
  it("returns null without iOS blocks and lets the rich `ios` block win over `go_ios`", () => {
    expect(normalizeIosDiagnostics(diagnostics())).toBeNull();
    expect(normalizeIosDiagnostics(diagnostics({ go_ios: null, ios: null }))).toBeNull();
    expect(normalizeIosDiagnostics(diagnostics({ go_ios: { available: false, path: null } }))).toMatchObject({ goIosAvailable: false, goIosPath: null, deviceCount: null, tunnelRunning: null });
    const merged = normalizeIosDiagnostics(diagnostics({
      go_ios: { available: false, path: null },
      ios: iosInfo({ tunnel_running: false, admin_command: `  ${ADMIN_CMD}  ` }),
    }));
    expect(merged).toMatchObject({ goIosAvailable: true, goIosPath: "C:/tools/ios.exe", tunnelRunning: false, requiresAdminTunnel: true, adminCommand: ADMIN_CMD, deviceCount: 1 });
  });
});
