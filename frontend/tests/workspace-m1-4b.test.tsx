import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import Workspace, { LAST_PROJECT_STORAGE_KEY } from "../components/workspace";
import { api, type DesktopAppStatus, type DesktopRuntimeStatus, type QaDesktopBridge } from "../lib/api";
import type { Project, ProjectProfile, SystemDiagnostics } from "../lib/types";

const alpha: Project = { id: "11111111-1111-4111-8111-111111111111", slug: "alpha", name: "Alpha", description: null, created_at: "2026-12-01T00:00:00Z", updated_at: "2026-12-01T00:00:00Z" };
const beta: Project = { id: "22222222-2222-4222-8222-222222222222", slug: "beta", name: "Beta", description: null, created_at: "2026-12-01T00:00:00Z", updated_at: "2026-12-01T00:00:00Z" };

const profile: ProjectProfile = {
  project_id: alpha.id, preset: "landscape_game", platform: "both", android_package: null, ios_bundle_id: null, app_artifact_path: null,
  default_ocr_language: "ko", reference_width: 1920, reference_height: 1080, expected_orientation: "landscape", visual_threshold: 0.98,
  notes: null, created_at: null, updated_at: null, exists: false,
};

const diagnostics: SystemDiagnostics = {
  app_mode: "managed", app_data_dir: "C:/AppData/QA", bundle_root: "C:/Program Files/QA",
  paths: { storage_root: "C:/AppData/QA/storage", scenarios_root: "C:/AppData/QA/scenarios", qa_runs_root: "C:/AppData/QA/qa_runs", recordings_root: "C:/AppData/QA/recordings" },
  checked_at: "2026-12-01T00:00:00Z",
  database: { status: "ok", mode: "embedded_pg", host: "127.0.0.1", port: 5432, pg_bin_available: true, pg_bin_dir: "C:/pg/bin", error: null },
  ocr: { status: "ok", python_path: "C:/ocr/python.exe", python_source: "app_data", model_root: "C:/ocr/models", model_source: "app_data", can_migrate_legacy_cache: false },
  adb: { status: "ok", available: true, adb_path: "C:/platform-tools/adb.exe", device_count: 0 },
};

const readyStatus: DesktopAppStatus = {
  mode: "desktop-app", frontendUrl: "http://127.0.0.1:3001/", apiBaseUrl: "http://127.0.0.1:8088", backendReady: true,
  backendState: "ready", backendStatusCode: 200, backendError: null, checkedAt: "2026-12-01T00:00:00.000Z",
};

function mockProjects(items: Project[] = [alpha, beta]) {
  return vi.spyOn(api, "list").mockImplementation((async (resource: string) => (
    resource === "projects" ? { items, total: items.length, limit: 100, offset: 0 } : { items: [], total: 0, limit: 100, offset: 0 }
  )) as never);
}

function renderAt(hash: string) {
  window.location.hash = hash;
  return render(<Workspace />);
}

beforeEach(() => { window.localStorage.clear(); });

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
  delete window.qaDesktop;
  window.localStorage.clear();
  window.location.hash = "";
});

describe("M1-4b workspace IA (UI-UX-01)", () => {
  it("shows the four everyday links and unfolds the other two groups on demand, keeping hrefs and aria-current", async () => {
    mockProjects([]);
    renderAt("#/dashboard");
    const nav = screen.getByRole("navigation", { name: "주 메뉴" });
    const groups = within(nav).getAllByRole("group");
    expect(groups.map(group => group.getAttribute("aria-labelledby") && document.getElementById(group.getAttribute("aria-labelledby")!)?.textContent))
      .toEqual(["자동화 QA", "스크린샷 검수", "기준 정보"]);
    const linkLabels = () => groups.map(group => within(group).queryAllByRole("link").map(link => link.textContent));
    expect(linkLabels()).toEqual([["홈", "라이브 QA", "시나리오", "환경 진단"], [], []]);
    for (const name of ["스크린샷 검수", "기준 정보"]) {
      const toggle = within(nav).getByRole("button", { name });
      expect(toggle).toHaveAttribute("aria-expanded", "false");
      fireEvent.click(toggle);
      expect(toggle).toHaveAttribute("aria-expanded", "true");
    }
    expect(linkLabels()).toEqual([
      ["홈", "라이브 QA", "시나리오", "환경 진단"],
      ["문자열", "스크린샷", "스크린샷 올리기"],
      ["프로젝트", "빌드", "언어", "카테고리", "상황"],
    ]);
    const links = within(nav).getAllByRole("link");
    expect(links).toHaveLength(12);
    expect(within(nav).getByRole("link", { name: "시나리오" })).toHaveAttribute("href", "#/scenarios");
    expect(within(nav).getByRole("link", { name: "환경 진단" })).toHaveAttribute("href", "#/diagnostics");
    expect(within(nav).getByRole("link", { name: "홈" })).toHaveAttribute("aria-current", "page");
    expect(links.filter(link => link.hasAttribute("aria-current"))).toHaveLength(1);
    await waitFor(() => expect(screen.getByText(/등록된 프로젝트 0개/)).toBeVisible());
  });

  it("unfolds the group that holds the current page", async () => {
    mockProjects([]);
    renderAt("#/builds");
    const nav = screen.getByRole("navigation", { name: "주 메뉴" });
    expect(within(nav).getByRole("link", { name: "빌드" })).toHaveAttribute("aria-current", "page");
    expect(within(nav).queryByRole("link", { name: "문자열" })).toBeNull();
  });
});

describe("M1-4b project scope wiring (UI-UX-02)", () => {
  it("shows the 공용 공간 badge and legacy calls when no project is selected", async () => {
    mockProjects();
    const listScenarios = vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    const importShared = vi.spyOn(api, "importSharedScenarios");
    renderAt("#/scenarios");
    expect(await screen.findByText("공용 공간")).toBeInTheDocument();
    await screen.findByText("저장된 시나리오가 없습니다.");
    expect(listScenarios).toHaveBeenCalledTimes(1);
    expect(listScenarios.mock.calls[0]).toHaveLength(1);
    expect(screen.queryByRole("button", { name: "공용 시나리오에서 가져오기" })).toBeNull();
    expect(importShared).not.toHaveBeenCalled();
  });

  it("passes the active project to Scenarios (project_slug) and imports shared scenarios", async () => {
    mockProjects();
    const listScenarios = vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    const importShared = vi.spyOn(api, "importSharedScenarios").mockResolvedValue({ project_slug: "alpha", imported: ["a.yaml"], skipped: [], errors: [] });
    renderAt(`#/scenarios?project=${alpha.id}`);
    expect(await screen.findByText("프로젝트 공간 · Alpha (alpha)")).toBeInTheDocument();
    await waitFor(() => expect(listScenarios).toHaveBeenCalledWith(expect.anything(), "alpha"));
    fireEvent.click(await screen.findByRole("button", { name: "공용 시나리오에서 가져오기" }));
    await waitFor(() => expect(importShared).toHaveBeenCalledWith("alpha"));
    expect(await screen.findByText(/공용 시나리오 가져오기 완료: 1개 가져옴/)).toBeInTheDocument();
    expect(listScenarios.mock.calls.every(call => call[1] === "alpha")).toBe(true);
  });

  it("does not remount Scenarios when only unrelated catalog filters change", async () => {
    mockProjects();
    const listScenarios = vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    renderAt(`#/scenarios?project=${alpha.id}`);
    await screen.findByText("프로젝트 공간 · Alpha (alpha)");
    await waitFor(() => expect(listScenarios).toHaveBeenCalledTimes(1));
    window.location.hash = `#/scenarios?project=${alpha.id}&build=b1&locale=l1`;
    window.dispatchEvent(new HashChangeEvent("hashchange"));
    await new Promise(resolve => setTimeout(resolve, 20));
    expect(listScenarios).toHaveBeenCalledTimes(1);
    expect(screen.getByText("프로젝트 공간 · Alpha (alpha)")).toBeInTheDocument();
  });

  it("never falls back to the legacy scope for an unknown project in the URL", async () => {
    mockProjects();
    const listScenarios = vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    renderAt("#/scenarios?project=33333333-3333-4333-8333-333333333333");
    expect(await screen.findByText(/선택한 프로젝트를 찾을 수 없습니다/)).toBeInTheDocument();
    expect(screen.queryByText("공용 공간")).toBeNull();
    expect(listScenarios).not.toHaveBeenCalled();
  });

  it("renders ProjectProfilePanel below the Projects catalog for the active project", async () => {
    mockProjects();
    const getProfile = vi.spyOn(api, "getProjectProfile").mockResolvedValue(profile);
    renderAt(`#/projects?project=${alpha.id}`);
    const panel = await screen.findByRole("region", { name: "프로젝트 프로필" });
    expect(within(panel).getByRole("heading", { name: "프로젝트 프로필 · Alpha" })).toBeInTheDocument();
    await waitFor(() => expect(getProfile).toHaveBeenCalledWith(alpha.id, expect.anything()));
  });

  it("omits ProjectProfilePanel on Projects when no project is selected", async () => {
    mockProjects();
    const getProfile = vi.spyOn(api, "getProjectProfile").mockResolvedValue(profile);
    renderAt("#/projects");
    await waitFor(() => expect(screen.getByLabelText("프로젝트")).not.toBeDisabled());
    expect(screen.queryByRole("region", { name: "프로젝트 프로필" })).toBeNull();
    expect(getProfile).not.toHaveBeenCalled();
  });

  it("persists the user-selected project and restores it on load only when the URL has no project", async () => {
    mockProjects();
    vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    const first = renderAt("#/scenarios");
    const select = await screen.findByLabelText("프로젝트");
    await waitFor(() => expect(select).not.toBeDisabled());
    fireEvent.change(select, { target: { value: beta.id } });
    expect(window.localStorage.getItem(LAST_PROJECT_STORAGE_KEY)).toBe(beta.id);
    expect(await screen.findByText("프로젝트 공간 · Beta (beta)")).toBeInTheDocument();
    first.unmount();

    // Fresh load without project param → restored from storage.
    renderAt("#/scenarios");
    expect(await screen.findByText("프로젝트 공간 · Beta (beta)")).toBeInTheDocument();
    expect(window.location.hash).toContain(`project=${beta.id}`);
    cleanup();

    // URL project param wins over storage.
    renderAt(`#/scenarios?project=${alpha.id}`);
    expect(await screen.findByText("프로젝트 공간 · Alpha (alpha)")).toBeInTheDocument();
    expect(window.localStorage.getItem(LAST_PROJECT_STORAGE_KEY)).toBe(beta.id);
  });

  it("restores without first mounting Scenarios in the legacy scope", async () => {
    window.localStorage.setItem(LAST_PROJECT_STORAGE_KEY, beta.id);
    mockProjects();
    const listScenarios = vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    renderAt("#/scenarios");
    expect(screen.getByText("마지막으로 선택한 프로젝트를 확인하는 중…")).toBeInTheDocument();
    expect(screen.queryByText("공용 공간")).toBeNull();
    expect(await screen.findByText("프로젝트 공간 · Beta (beta)")).toBeInTheDocument();
    await waitFor(() => expect(listScenarios).toHaveBeenCalled());
    expect(listScenarios.mock.calls.every(call => call[1] === "beta")).toBe(true);
  });

  it("leaves the skip-link hash untouched instead of restoring over it", async () => {
    window.localStorage.setItem(LAST_PROJECT_STORAGE_KEY, beta.id);
    const list = mockProjects();
    renderAt("#main-content");
    await waitFor(() => expect(list).toHaveBeenCalled());
    await waitFor(() => expect(screen.getByLabelText("프로젝트")).not.toBeDisabled());
    expect(window.location.hash).toBe("#main-content");
    expect(screen.getByLabelText("프로젝트")).toHaveValue("");
  });

  it("explains a project-list failure instead of loading forever when the URL has a project", async () => {
    vi.spyOn(api, "list").mockRejectedValue(new Error("projects unavailable"));
    const listScenarios = vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    renderAt(`#/scenarios?project=${alpha.id}`);
    expect(await screen.findByText(/프로젝트 목록을 불러오지 못했습니다/)).toBeInTheDocument();
    expect(screen.queryByText("프로젝트 정보를 불러오는 중…")).toBeNull();
    expect(listScenarios).not.toHaveBeenCalled();
  });

  it("ignores a stored project ID that no longer exists", async () => {
    window.localStorage.setItem(LAST_PROJECT_STORAGE_KEY, "44444444-4444-4444-8444-444444444444");
    mockProjects();
    vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    renderAt("#/scenarios");
    expect(await screen.findByText("공용 공간")).toBeInTheDocument();
    await waitFor(() => expect(screen.getByLabelText("프로젝트")).not.toBeDisabled());
    expect(window.location.hash).toBe("#/scenarios");
  });
});

describe("M1-4b desktop controls (UI-UX-07)", () => {
  it("keeps status labels and shows Backend 재시작 only when bridge.restartBackend exists", async () => {
    mockProjects([]);
    const getStatus = vi.fn<() => Promise<DesktopAppStatus>>().mockResolvedValue(readyStatus);
    window.qaDesktop = { apiBaseUrl: "http://127.0.0.1:8088", getStatus };
    const view = renderAt("#/dashboard");
    expect(await screen.findByText("Desktop · Backend 연결됨")).toBeVisible();
    expect(screen.getByRole("button", { name: "상태 새로고침" })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Backend 재시작" })).toBeNull();
    view.unmount();

    const restartBackend = vi.fn<() => Promise<DesktopRuntimeStatus>>().mockResolvedValue({} as DesktopRuntimeStatus);
    const bridge: QaDesktopBridge = { apiBaseUrl: "http://127.0.0.1:8088", getStatus, restartBackend };
    window.qaDesktop = bridge;
    getStatus.mockClear();
    renderAt("#/dashboard");
    expect(await screen.findByText("Desktop · Backend 연결됨")).toBeVisible();
    expect(screen.getByText("http://127.0.0.1:8088")).toBeVisible();
    const restart = screen.getByRole("button", { name: "Backend 재시작" });
    await waitFor(() => expect(restart).not.toBeDisabled());
    expect(getStatus).toHaveBeenCalledTimes(1);
    fireEvent.click(restart);
    await waitFor(() => expect(restartBackend).toHaveBeenCalledTimes(1));
    await waitFor(() => expect(getStatus).toHaveBeenCalledTimes(2));
  });

  it("reports a failed restart without hiding the status controls", async () => {
    mockProjects([]);
    const getStatus = vi.fn<() => Promise<DesktopAppStatus>>().mockResolvedValue(readyStatus);
    const restartBackend = vi.fn<() => Promise<DesktopRuntimeStatus>>().mockRejectedValue(new Error("supervisor busy"));
    window.qaDesktop = { apiBaseUrl: "http://127.0.0.1:8088", getStatus, restartBackend };
    renderAt("#/dashboard");
    const restart = await screen.findByRole("button", { name: "Backend 재시작" });
    await waitFor(() => expect(restart).not.toBeDisabled());
    fireEvent.click(restart);
    expect(await screen.findByText("Backend 재시작 실패: supervisor busy")).toBeInTheDocument();
    const refresh = screen.getByRole("button", { name: "상태 새로고침" });
    // The automatic post-restart status check must not hide the failure.
    await waitFor(() => expect(getStatus).toHaveBeenCalledTimes(2));
    await waitFor(() => expect(refresh).not.toBeDisabled());
    expect(screen.getByText("Backend 재시작 실패: supervisor busy")).toBeInTheDocument();
    // A manual refresh dismisses it.
    fireEvent.click(refresh);
    await waitFor(() => expect(screen.queryByText(/Backend 재시작 실패/)).toBeNull());
    expect(await screen.findByText("Desktop · Backend 연결됨")).toBeVisible();
  });

  it("shows SystemDiagnosticsView folder buttons when bridge.openPath exists", async () => {
    mockProjects([]);
    vi.spyOn(api, "getSystemDiagnostics").mockResolvedValue(diagnostics);
    const openPath = vi.fn(async (target: "data" | "logs" | "project") => ({ ok: true, path: `C:/AppData/QA/${target}` }));
    window.qaDesktop = { apiBaseUrl: "http://127.0.0.1:8088", getStatus: vi.fn().mockResolvedValue(readyStatus), openPath };
    renderAt("#/diagnostics");
    const group = await screen.findByRole("group", { name: "로컬 폴더 열기" });
    expect(within(group).getAllByRole("button").map(button => button.textContent)).toEqual(["데이터 폴더 열기", "로그 폴더 열기", "프로젝트 폴더 열기"]);
    fireEvent.click(within(group).getByRole("button", { name: "로그 폴더 열기" }));
    await waitFor(() => expect(openPath).toHaveBeenCalledWith("logs"));
    expect(await screen.findByText(/C:\/AppData\/QA\/logs/)).toBeInTheDocument();
  });
});
