import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import Workspace from "../components/workspace";
import { api, ApiClient, resolveDefaultApiOrigin, type DesktopAppStatus } from "../lib/api";

afterEach(() => {
  cleanup();
  delete window.qaDesktop;
  vi.restoreAllMocks();
});

describe("Frontend desktop bridge integration", () => {
  it("prefers window.qaDesktop.apiBaseUrl over default origin while preserving explicit client origins", () => {
    expect(resolveDefaultApiOrigin()).toBe("http://127.0.0.1:8001");
    expect(api.origin).toBe("http://127.0.0.1:8001");

    window.qaDesktop = {
      apiBaseUrl: "http://127.0.0.1:8099/extra",
      getStatus: vi.fn(),
    };
    expect(resolveDefaultApiOrigin()).toBe("http://127.0.0.1:8099");
    expect(api.origin).toBe("http://127.0.0.1:8099");
    expect(new ApiClient("http://localhost:8002").origin).toBe("http://localhost:8002");

    // Malformed or non-http bridge values fall back safely.
    window.qaDesktop = {
      apiBaseUrl: "javascript:alert(1)",
      getStatus: vi.fn(),
    };
    expect(resolveDefaultApiOrigin()).toBe("http://127.0.0.1:8001");
  });

  it("keeps standalone web mode free of desktop status UI when window.qaDesktop is absent", async () => {
    vi.spyOn(api, "list").mockResolvedValue({ items: [], total: 0, limit: 100, offset: 0 } as never);
    render(<Workspace />);
    await waitFor(() => expect(screen.getByText("등록된 프로젝트 0개")).toBeVisible());
    expect(screen.queryByText(/Desktop ·/)).toBeNull();
  });

  it("displays Desktop/Backend status in Workspace and refreshes on demand", async () => {
    const unavailable: DesktopAppStatus = {
      mode: "desktop-app",
      frontendUrl: "http://127.0.0.1:3001/",
      apiBaseUrl: "http://127.0.0.1:8088",
      backendReady: false,
      backendState: "unavailable",
      backendStatusCode: 503,
      backendError: "HTTP 503",
      checkedAt: "2026-11-29T15:00:00.000Z",
    };
    const ready: DesktopAppStatus = {
      ...unavailable,
      backendReady: true,
      backendState: "ready",
      backendStatusCode: 200,
      backendError: null,
      checkedAt: "2026-11-29T15:00:05.000Z",
    };
    const getStatus = vi.fn<() => Promise<DesktopAppStatus>>()
      .mockResolvedValueOnce(unavailable)
      .mockResolvedValueOnce(ready)
      .mockRejectedValueOnce(new Error("IPC disconnected"));

    window.qaDesktop = { apiBaseUrl: "http://127.0.0.1:8088", getStatus };
    vi.spyOn(api, "list").mockResolvedValue({ items: [], total: 0, limit: 100, offset: 0 } as never);

    render(<Workspace />);
    expect(await screen.findByText("Desktop · Backend 대기 중 (HTTP 503)")).toBeVisible();
    expect(screen.getByText("http://127.0.0.1:8088")).toBeVisible();

    fireEvent.click(screen.getByRole("button", { name: "상태 새로고침" }));
    expect(await screen.findByText("Desktop · Backend 연결됨")).toBeVisible();

    fireEvent.click(screen.getByRole("button", { name: "상태 새로고침" }));
    expect(await screen.findByText("Desktop · 상태 확인 실패")).toBeVisible();
    expect(getStatus).toHaveBeenCalledTimes(3);
  });
});
