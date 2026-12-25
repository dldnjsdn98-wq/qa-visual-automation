import { act, cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { DiagnosticsBanner, SystemDiagnosticsView } from "../components/system-diagnostics";
import { api } from "../lib/api";
import type { MigrateOcrCacheResult, SystemDiagnostics } from "../lib/types";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

function diagnostics(overrides: {
  database?: Partial<SystemDiagnostics["database"]>;
  ocr?: Partial<SystemDiagnostics["ocr"]>;
  adb?: Partial<SystemDiagnostics["adb"]>;
  top?: Partial<Omit<SystemDiagnostics, "database" | "ocr" | "adb">>;
} = {}): SystemDiagnostics {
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
    checked_at: "2026-12-01T00:00:00Z",
    ...overrides.top,
    database: { status: "ok", mode: "embedded_pg", host: "127.0.0.1", port: 5432, pg_bin_available: true, pg_bin_dir: "C:/Program Files/QA/pg/bin", error: null, ...overrides.database },
    ocr: { status: "ok", python_path: "C:/AppData/QA/ocr/python.exe", python_source: "app_data", model_root: "C:/AppData/QA/ocr/models", model_source: "app_data", can_migrate_legacy_cache: false, ...overrides.ocr },
    adb: { status: "ok", available: true, adb_path: "C:/platform-tools/adb.exe", device_count: 2, ...overrides.adb },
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

describe("SystemDiagnosticsView", () => {
  it("keeps only the tools that need attention unfolded", async () => {
    vi.spyOn(api, "getSystemDiagnostics").mockResolvedValue(diagnostics({ adb: { status: "missing", available: false, adb_path: null, device_count: 0 } }));
    render(<SystemDiagnosticsView />);
    await screen.findByText(/마지막 확인/);
    expect(card(/Android \(ADB\)/).heading).toBeVisible();
    const folded = screen.getByText("정상 항목과 경로").closest("details")!;
    expect(folded.open).toBe(false);
    expect(folded.querySelector("summary")).toHaveTextContent("정상 항목과 경로 · OCR · DB");
    for (const title of [/Database/, /OCR Engine/, /앱 모드/]) expect(folded).toContainElement(card(title).article);
  });


  it("renders the 4 cards with healthy embedded/ok values and status badges", async () => {
    vi.spyOn(api, "getSystemDiagnostics").mockResolvedValue(diagnostics());
    render(<SystemDiagnosticsView />);
    const checked = await screen.findByText(/마지막 확인:/);
    expect(checked.querySelector('time[datetime="2026-12-01T00:00:00Z"]')).toBeInTheDocument();
    unfoldAll();

    const db = card(/Database/);
    expect(within(db.heading).getByText("OK")).toHaveClass("diag-badge-ok");
    expect(within(db.article).getByText("내장 PostgreSQL")).toBeVisible();
    expect(within(db.article).getByText("127.0.0.1:5432")).toBeVisible();
    expect(within(db.article).getByText("예")).toBeVisible();
    expect(within(db.article).getByText("C:/Program Files/QA/pg/bin")).toBeVisible();

    const ocr = card(/OCR Engine/);
    expect(within(ocr.heading).getByText("OK")).toHaveClass("diag-badge-ok");
    expect(within(ocr.article).getByText("C:/AppData/QA/ocr/python.exe")).toBeVisible();
    expect(within(ocr.article).getAllByText("앱 데이터")).toHaveLength(2);
    expect(within(ocr.article).queryByRole("button")).toBeNull();

    const adb = card(/Android \(ADB\)/);
    expect(within(adb.heading).getByText("OK")).toHaveClass("diag-badge-ok");
    expect(within(adb.article).getByText("C:/platform-tools/adb.exe")).toBeVisible();
    expect(within(adb.article).getByText("2")).toBeVisible();
    expect(within(adb.article).queryByText(/QA_ADB_PATH/)).toBeNull();

    const app = card(/앱 모드/);
    expect(within(app.heading).getByText("로컬 올인원")).toBeVisible();
    for (const path of ["C:/AppData/QA", "C:/Program Files/QA", "C:/AppData/QA/storage", "C:/AppData/QA/scenarios", "C:/AppData/QA/qa_runs", "C:/AppData/QA/recordings"]) {
      expect(within(app.article).getByText(path)).toBeVisible();
    }
  });

  it("renders external DB error, legacy OCR cache, missing ADB and development mode", async () => {
    vi.spyOn(api, "getSystemDiagnostics").mockResolvedValue(diagnostics({
      database: { status: "error", mode: "external_pg", host: "db.local", port: 5434, pg_bin_available: false, pg_bin_dir: null, error: "connection refused" },
      ocr: { status: "legacy_cache", python_source: "legacy_cache", model_source: "legacy_cache", can_migrate_legacy_cache: true },
      adb: { status: "missing", available: false, adb_path: null, device_count: 0 },
      top: { app_mode: "development", bundle_root: null },
    }));
    render(<SystemDiagnosticsView />);
    await screen.findByText(/마지막 확인/);
    unfoldAll();

    const db = card(/Database/);
    expect(within(db.heading).getByText("꺼짐")).toHaveClass("diag-badge-warn");
    expect(within(db.article).getByText("외부 PostgreSQL")).toBeVisible();
    expect(within(db.article).getByText("db.local:5434")).toBeVisible();
    expect(within(db.article).getByText("아니오")).toBeVisible();
    expect(within(db.article).getByText("connection refused")).toBeVisible();

    const ocr = card(/OCR Engine/);
    expect(within(ocr.heading).getByText("레거시 캐시")).toHaveClass("diag-badge-warn");

    const adb = card(/Android \(ADB\)/);
    expect(within(adb.heading).getByText("미설치")).toHaveClass("diag-badge-error");
    expect(within(adb.article).getByText(/QA_ADB_PATH 환경 변수/)).toBeVisible();
    expect(within(adb.article).getByText("0")).toBeVisible();

    const app = card(/앱 모드/);
    expect(within(app.heading).getByText("개발 모드")).toBeVisible();
    expect(within(app.article).getAllByText("없음").length).toBeGreaterThanOrEqual(1);
  });

  it("renders missing OCR with an error badge", async () => {
    vi.spyOn(api, "getSystemDiagnostics").mockResolvedValue(diagnostics({
      ocr: { status: "missing", python_path: null, python_source: "missing", model_root: null, model_source: "missing" },
    }));
    render(<SystemDiagnosticsView />);
    await screen.findByText(/마지막 확인/);
    unfoldAll();
    const ocr = card(/OCR Engine/);
    expect(within(ocr.heading).getByText("미설치")).toHaveClass("diag-badge-error");
    expect(within(ocr.article).queryByRole("button")).toBeNull();
  });

  it("migrates the legacy OCR cache, shows the copy summary and refreshes diagnostics", async () => {
    const getDiagnostics = vi.spyOn(api, "getSystemDiagnostics")
      .mockResolvedValueOnce(diagnostics({ ocr: { status: "legacy_cache", model_source: "legacy_cache", can_migrate_legacy_cache: true } }))
      .mockResolvedValueOnce(diagnostics({ top: { checked_at: "2026-12-01T00:01:00Z" } }));
    const result: MigrateOcrCacheResult = {
      copied_files: 7, total_bytes: 1024, destination: "C:/AppData/QA/ocr/models", source: "C:/legacy/cache",
      skipped_existing: 0, python_venv_note: "Python venv는 복사되지 않았습니다.",
    };
    const migrate = vi.spyOn(api, "migrateOcrCache").mockResolvedValue(result);

    render(<SystemDiagnosticsView />);
    fireEvent.click(await screen.findByRole("button", { name: "영구 앱 데이터로 OCR 모델 복사" }));

    expect(await screen.findByText("파일 7개 복사 완료")).toBeVisible();
    expect(migrate).toHaveBeenCalledTimes(1);
    expect(migrate).toHaveBeenCalledWith();
    const summary = screen.getByText("파일 7개 복사 완료").closest(".diag-migration") as HTMLElement;
    expect(within(summary).getByText("C:/AppData/QA/ocr/models")).toBeVisible();
    expect(within(summary).getByText("Python venv는 복사되지 않았습니다.")).toBeVisible();

    await waitFor(() => expect(document.querySelector('time[datetime="2026-12-01T00:01:00Z"]')).toBeInTheDocument());
    expect(getDiagnostics).toHaveBeenCalledTimes(2);
    expect(within(card(/OCR Engine/).heading).getByText("OK")).toBeVisible();
    // The card stays in place after the copy, so its result message is not folded away.
    expect(screen.queryByRole("button", { name: "영구 앱 데이터로 OCR 모델 복사" })).toBeNull();
  });

  it("shows diagnostics load errors in ErrorBox and recovers via retry and refresh", async () => {
    const getDiagnostics = vi.spyOn(api, "getSystemDiagnostics")
      .mockRejectedValueOnce(new Error("diagnostics unavailable"))
      .mockResolvedValueOnce(diagnostics())
      .mockResolvedValueOnce(diagnostics({ top: { checked_at: "2026-12-01T00:05:00Z" } }));

    render(<SystemDiagnosticsView />);
    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent("diagnostics unavailable");
    expect(screen.queryByRole("heading", { name: /Database/ })).toBeNull();

    fireEvent.click(within(alert).getByRole("button", { name: "다시 불러오기" }));
    await waitFor(() => expect(document.querySelector('time[datetime="2026-12-01T00:00:00Z"]')).toBeInTheDocument());
    expect(screen.queryByText("diagnostics unavailable")).toBeNull();
    expect(screen.getByRole("heading", { name: /Database/ })).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "새로고침" }));
    await waitFor(() => expect(document.querySelector('time[datetime="2026-12-01T00:05:00Z"]')).toBeInTheDocument());
    expect(getDiagnostics).toHaveBeenCalledTimes(3);
  });

  it("handles migrateOcrCache failure without crashing", async () => {
    const getDiagnostics = vi.spyOn(api, "getSystemDiagnostics")
      .mockResolvedValue(diagnostics({ ocr: { status: "legacy_cache", can_migrate_legacy_cache: true } }));
    vi.spyOn(api, "migrateOcrCache").mockRejectedValue(new Error("copy failed"));

    render(<SystemDiagnosticsView />);
    const button = await screen.findByRole("button", { name: "영구 앱 데이터로 OCR 모델 복사" });
    fireEvent.click(button);

    const ocr = card(/OCR Engine/);
    expect(await within(ocr.article).findByRole("alert")).toHaveTextContent("copy failed");
    await waitFor(() => expect(within(ocr.article).getByRole("button", { name: "영구 앱 데이터로 OCR 모델 복사" })).toBeEnabled());
    expect(screen.queryByText(/복사 완료/)).toBeNull();
    expect(screen.getByRole("heading", { name: /Database/ })).toBeInTheDocument();
    expect(getDiagnostics).toHaveBeenCalledTimes(1);
  });

  it("renders scrcpy-server OK card when installed and omits setup command", async () => {
    vi.spyOn(api, "getSystemDiagnostics").mockResolvedValue(diagnostics({
      top: {
        scrcpy_server: {
          available: true,
          path: "C:/Dev/qa-visual-automation/desktop/resources/scrcpy/scrcpy-server",
          version: "3.1",
          setup_command: "powershell -ExecutionPolicy Bypass -File .\\scripts\\prepare-scrcpy.ps1",
        },
      },
    }));
    render(<SystemDiagnosticsView />);
    await screen.findByText(/마지막 확인/);
    unfoldAll();

    const scrcpy = card(/scrcpy-server \(실시간 스트림\)/);
    expect(within(scrcpy.heading).getByText("OK")).toHaveClass("diag-badge-ok");
    expect(within(scrcpy.article).getByText("C:/Dev/qa-visual-automation/desktop/resources/scrcpy/scrcpy-server")).toBeVisible();
    expect(within(scrcpy.article).getByText("v3.1")).toBeVisible();
    expect(within(scrcpy.article).getByText(/WebCodecs H\.264/)).toBeVisible();
    expect(within(scrcpy.article).queryByRole("button", { name: "설치 명령 복사" })).toBeNull();
  });

  it("renders scrcpy-server optional missing card with copyable setup command and clipboard fallback error", async () => {
    const setupCmd = "powershell -ExecutionPolicy Bypass -File .\\scripts\\prepare-scrcpy.ps1";
    const prevClipboard = Object.getOwnPropertyDescriptor(navigator, "clipboard");
    const writeText = vi.fn().mockResolvedValueOnce(undefined).mockRejectedValueOnce(new Error("denied"));
    Object.defineProperty(navigator, "clipboard", { value: { writeText }, configurable: true });
    try {
      vi.spyOn(api, "getSystemDiagnostics").mockResolvedValue(diagnostics({
        top: {
          scrcpy_server: {
            available: false,
            path: null,
            version: "3.1",
            setup_command: setupCmd,
          },
        },
      }));
      render(<SystemDiagnosticsView />);
      await screen.findByText(/마지막 확인/);
    unfoldAll();

      const scrcpy = card(/scrcpy-server \(실시간 스트림\)/);
      expect(within(scrcpy.heading).getByText("미설치 (선택)")).toHaveClass("diag-badge-warn");
      expect(within(scrcpy.article).getByText("없음")).toBeVisible();
      expect(within(scrcpy.article).getByText("v3.1")).toBeVisible();
      expect(within(scrcpy.article).getByText(/Stage 1 JPEG 스냅샷 폴백/)).toBeVisible();
      expect(within(scrcpy.article).getByText(setupCmd)).toBeVisible();
      expect(within(scrcpy.article).getByText(/QA_SCRCPY_SERVER_PATH/)).toBeVisible();

      fireEvent.click(within(scrcpy.article).getByRole("button", { name: "설치 명령 복사" }));
      await waitFor(() => expect(writeText).toHaveBeenCalledWith(setupCmd));
      expect(await within(scrcpy.article).findByRole("button", { name: "복사됨" })).toBeVisible();

      fireEvent.click(within(scrcpy.article).getByRole("button", { name: "복사됨" }));
      expect(await within(scrcpy.article).findByRole("alert")).toHaveTextContent(/복사 실패: denied/);
    } finally {
      if (prevClipboard) Object.defineProperty(navigator, "clipboard", prevClipboard);
      else delete (navigator as unknown as Record<string, unknown>).clipboard;
    }
  });

  it("omits scrcpy-server card when null and notes ADB dependency when ADB is missing", async () => {
    vi.spyOn(api, "getSystemDiagnostics").mockResolvedValueOnce(diagnostics({ top: { scrcpy_server: null } }));
    const { unmount } = render(<SystemDiagnosticsView />);
    await screen.findByText(/마지막 확인/);
    expect(screen.queryByRole("heading", { name: /scrcpy-server/ })).toBeNull();
    unmount();

    vi.spyOn(api, "getSystemDiagnostics").mockResolvedValueOnce(diagnostics({
      adb: { status: "missing", available: false, adb_path: null, device_count: 0 },
      top: {
        scrcpy_server: {
          available: true,
          path: "C:/scrcpy/scrcpy-server",
          version: "3.1",
          setup_command: null,
        },
      },
    }));
    render(<SystemDiagnosticsView />);
    await screen.findByText(/마지막 확인/);
    unfoldAll();
    const scrcpy = card(/scrcpy-server \(실시간 스트림\)/);
    expect(within(scrcpy.article).getByText(/ADB 미설치로 비활성/)).toBeVisible();
  });
});

describe("DiagnosticsBanner", () => {
  it("stays hidden when every status is ok", async () => {
    const getDiagnostics = vi.spyOn(api, "getSystemDiagnostics").mockResolvedValue(diagnostics());
    const { container } = render(<DiagnosticsBanner />);
    await act(async () => { await Promise.resolve(); });
    expect(getDiagnostics).toHaveBeenCalledTimes(1);
    expect(container).toBeEmptyDOMElement();
  });

  it("stays hidden when only optional scrcpy-server is missing", async () => {
    vi.spyOn(api, "getSystemDiagnostics").mockResolvedValue(diagnostics({
      top: {
        scrcpy_server: {
          available: false,
          path: null,
          version: "3.1",
          setup_command: "powershell -ExecutionPolicy Bypass -File .\\scripts\\prepare-scrcpy.ps1",
        },
      },
    }));
    const { container } = render(<DiagnosticsBanner />);
    await act(async () => { await Promise.resolve(); });
    expect(container).toBeEmptyDOMElement();
  });

  it("stays hidden when diagnostics fail to load", async () => {
    vi.spyOn(api, "getSystemDiagnostics").mockRejectedValue(new Error("offline"));
    const { container } = render(<DiagnosticsBanner />);
    await act(async () => { await Promise.resolve(); });
    expect(container).toBeEmptyDOMElement();
  });

  it.each([
    ["OCR missing", diagnostics({ ocr: { status: "missing" } }), "OCR 미설치"],
    ["ADB missing", diagnostics({ adb: { status: "missing", available: false } }), "ADB 미설치"],
  ])("shows a link to #/diagnostics for %s", async (_label, data, issue) => {
    vi.spyOn(api, "getSystemDiagnostics").mockResolvedValue(data);
    render(<DiagnosticsBanner />);
    const link = await screen.findByRole("link", { name: "환경 진단 열기" });
    expect(link).toHaveAttribute("href", "#/diagnostics");
    expect(screen.getByText(new RegExp(`환경 점검 필요: .*${issue}`))).toBeVisible();
  });

  it.each([
    ["DB error (the No-DB banner already covers it)", diagnostics({ database: { status: "error", error: "down" } })],
    ["OCR legacy_cache (still works)", diagnostics({ ocr: { status: "legacy_cache" } })],
  ])("stays hidden for %s", async (_label, data) => {
    vi.spyOn(api, "getSystemDiagnostics").mockResolvedValue(data);
    const { container } = render(<DiagnosticsBanner />);
    await act(async () => { await Promise.resolve(); });
    expect(container).toBeEmptyDOMElement();
  });

  it("joins multiple issues and calls onOpenDiagnostics instead of navigating", async () => {
    vi.spyOn(api, "getSystemDiagnostics").mockResolvedValue(diagnostics({ ocr: { status: "missing" }, adb: { status: "missing" } }));
    const onOpen = vi.fn();
    render(<DiagnosticsBanner onOpenDiagnostics={onOpen} />);
    const link = await screen.findByRole("link", { name: "환경 진단 열기" });
    expect(screen.getByText("환경 점검 필요: OCR 미설치 · ADB 미설치")).toBeVisible();
    fireEvent.click(link);
    expect(onOpen).toHaveBeenCalledTimes(1);
  });
});
