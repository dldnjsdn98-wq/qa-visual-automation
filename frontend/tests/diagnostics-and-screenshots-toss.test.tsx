import { cleanup, createEvent, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { summarizeDiagnosticsHealth } from "../components/diagnostics/diagnostics-helpers";
import { ScreenshotDetail, Upload } from "../components/screenshots";
import { SystemDiagnosticsView } from "../components/system-diagnostics";
import Workspace from "../components/workspace";
import { ApiError, api } from "../lib/api";
import { initialNavigation, type Navigation } from "../lib/navigation";
import type { IosDiagnosticsInfo, ProfileSummary, Run, Screenshot, SystemDiagnostics } from "../lib/types";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
  window.localStorage.clear();
  window.sessionStorage.clear();
  window.location.hash = "";
});

const ADB_MISSING = { status: "missing", available: false, adb_path: null, device_count: 0 } as const;

function iosInfo(over: Partial<IosDiagnosticsInfo> = {}): IosDiagnosticsInfo {
  return { go_ios_available: true, go_ios_path: "C:/tools/ios.exe", wintun_available: true, wintun_path: null, tunnel_running: true, requires_admin_tunnel: true, admin_command: null, device_count: 1, error: null, ...over };
}

function diagnostics(over: { database?: Partial<SystemDiagnostics["database"]>; ocr?: Partial<SystemDiagnostics["ocr"]>; adb?: Partial<SystemDiagnostics["adb"]>; ios?: IosDiagnosticsInfo; scrcpy_server?: SystemDiagnostics["scrcpy_server"] } = {}): SystemDiagnostics {
  return {
    app_mode: "managed", app_data_dir: "C:/AppData/QA", bundle_root: "C:/Program Files/QA",
    paths: { storage_root: "C:/AppData/QA/storage", scenarios_root: "C:/AppData/QA/scenarios", qa_runs_root: "C:/AppData/QA/qa_runs", recordings_root: "C:/AppData/QA/recordings" },
    checked_at: "2026-12-25T00:00:00Z",
    ios: over.ios, scrcpy_server: over.scrcpy_server,
    database: { status: "ok", mode: "embedded_pg", host: "127.0.0.1", port: 5432, pg_bin_available: true, pg_bin_dir: "C:/pg/bin", error: null, ...over.database },
    ocr: { status: "ok", python_path: "C:/ocr/python.exe", python_source: "app_data", model_root: "C:/ocr/models", model_source: "app_data", can_migrate_legacy_cache: false, ...over.ocr },
    adb: { status: "ok", available: true, adb_path: "C:/adb.exe", device_count: 2, ...over.adb },
  };
}

const chipsOf = (data: SystemDiagnostics) => Object.fromEntries(summarizeDiagnosticsHealth(data).chips.map(chip => [chip.key, `${chip.tone}:${chip.text}`]));

describe("summarizeDiagnosticsHealth", () => {
  it("reports every tool as ready and omits blocks the backend did not send", () => {
    const health = summarizeDiagnosticsHealth(diagnostics());
    expect(health).toMatchObject({ ready: true, title: "라이브 QA 바로 사용할 수 있어요", description: "기기 연결 도구와 검수 엔진이 모두 준비됐어요." });
    expect(health.chips.map(chip => chip.key)).toEqual(["adb", "ocr", "db"]);
    expect(health.chips.every(chip => chip.tone === "ok")).toBe(true);
  });

  it("keeps Live QA ready with warnings when only DB, OCR or optional tools are missing", () => {
    const data = diagnostics({ database: { status: "error", error: "refused" }, ocr: { status: "missing" }, ios: iosInfo({ go_ios_available: false }), scrcpy_server: { available: false, path: null, version: "3.1", setup_command: null } });
    expect(summarizeDiagnosticsHealth(data)).toMatchObject({ ready: true, description: "필요할 때 준비해도 되는 항목: scrcpy · iOS · OCR · DB" });
    expect(chipsOf(data)).toEqual({ adb: "ok:정상", scrcpy: "warn:미설치 (선택)", ios: "warn:미설치", ocr: "warn:미설치", db: "warn:연결 안 됨" });
  });

  it("is ready through iOS alone", () => {
    const data = diagnostics({ adb: ADB_MISSING, ios: iosInfo() });
    expect(summarizeDiagnosticsHealth(data).ready).toBe(true);
    expect(chipsOf(data)).toMatchObject({ adb: "warn:미설치", ios: "ok:정상" });
  });

  it("asks for a device toolchain and marks the blockers as errors when neither ADB nor iOS is ready", () => {
    const missing = diagnostics({ adb: ADB_MISSING, ios: iosInfo({ go_ios_available: false }) });
    expect(summarizeDiagnosticsHealth(missing)).toMatchObject({ ready: false, title: "기기 연결 도구를 먼저 준비해 주세요" });
    expect(chipsOf(missing)).toMatchObject({ adb: "error:미설치", ios: "error:미설치" });
    const tunnel = diagnostics({ adb: ADB_MISSING, ios: iosInfo({ tunnel_running: false }) });
    expect(summarizeDiagnosticsHealth(tunnel).ready).toBe(false);
    expect(chipsOf(tunnel).ios).toBe("warn:터널 필요");
  });

  it("claims that no device is connected only when every known count is zero", () => {
    const none = /아직 연결된 기기가 없어요/;
    expect(summarizeDiagnosticsHealth(diagnostics({ adb: { device_count: 0 } })).description).toMatch(none);
    expect(summarizeDiagnosticsHealth(diagnostics({ adb: { device_count: 0 }, ios: iosInfo({ device_count: 0 }) })).description).toMatch(none);
    expect(summarizeDiagnosticsHealth(diagnostics({ adb: { device_count: 0 }, ios: iosInfo({ tunnel_running: false, device_count: 1 }) })).description).not.toMatch(none);
    expect(summarizeDiagnosticsHealth(diagnostics({ adb: { device_count: 0 }, ios: iosInfo({ device_count: undefined }) })).description).not.toMatch(none);
  });
});

describe("SystemDiagnosticsView summary and cards", () => {
  it("shows the summary with status chips, a friendly DB hint instead of a raw error, and foldable paths", async () => {
    vi.spyOn(api, "getSystemDiagnostics").mockResolvedValue(diagnostics({ database: { status: "error", error: "connection refused" } }));
    render(<SystemDiagnosticsView />);

    const summary = screen.getByRole("region", { name: "환경 요약" });
    expect(await within(summary).findByRole("heading", { name: "라이브 QA 바로 사용할 수 있어요" })).toBeVisible();
    expect(within(summary).getAllByRole("listitem").map(item => item.textContent)).toEqual(["ADB 정상", "OCR 정상", "DB 연결 안 됨"]);

    const db = screen.getByRole("heading", { name: /Database/ }).closest("article")!;
    expect(within(db).getByText("꺼짐")).toHaveClass("diag-badge-warn");
    expect(within(db).queryByRole("alert")).toBeNull();
    // The raw driver message is one click away, not the first thing people read.
    const reason = within(db).getByText("connection refused");
    expect(reason).not.toBeVisible();
    expect(within(db).getByText("오류 내용")).toBeVisible();
    reason.closest("details")!.open = true;
    expect(reason).toBeVisible();
    expect(within(db).getByText(/DB 없이도 라이브 QA·시나리오·녹화를 바로 쓸 수 있어요/)).toBeVisible();

    const app = screen.getByRole("heading", { name: /앱 모드/ }).closest("article")!;
    const details = app.querySelector("details")!;
    expect(details.querySelector("summary")).toHaveTextContent("상세 경로 보기 · 6개");
    expect(details.querySelectorAll("dd")).toHaveLength(6);
    // Paths start visible (existing contract); a user fold must survive a data refresh.
    expect(details.open).toBe(true);
    details.open = false;
    fireEvent.click(screen.getByRole("button", { name: "새로고침" }));
    await waitFor(() => expect(api.getSystemDiagnostics).toHaveBeenCalledTimes(2));
    await waitFor(() => expect(screen.getByRole("button", { name: "새로고침" })).toBeEnabled());
    expect(details).toBeInTheDocument();
    expect(details.open).toBe(false);
  });

  it("does not claim readiness when diagnostics cannot be loaded", async () => {
    vi.spyOn(api, "getSystemDiagnostics").mockRejectedValue(new Error("offline"));
    render(<SystemDiagnosticsView />);
    expect(await screen.findByRole("heading", { name: "환경 상태를 확인하지 못했어요" })).toBeVisible();
    expect(screen.queryByRole("list", { name: "도구 상태" })).toBeNull();
  });
});

const state: Navigation = { ...initialNavigation, project: "p", build: "b", locale: "l", category: "c", situation: "s" };
const png = (name: string) => new File(["png"], name, { type: "image/png" });

describe("Upload dropzone", () => {
  const zone = () => document.querySelector<HTMLElement>(".upload-dropzone")!;
  const drop = (files: File[], types = ["Files"]) => fireEvent.drop(zone(), { dataTransfer: { files, types } });
  /** jsdom has no DragEvent, so `relatedTarget` has to be attached by hand. */
  const dragLeaveTo = (target: Element) => {
    const event = createEvent.dragLeave(zone());
    Object.defineProperty(event, "relatedTarget", { value: target });
    fireEvent(zone(), event);
  };

  it("highlights while dragging, selects the dropped file and uploads only on explicit submit", async () => {
    const upload = vi.spyOn(api, "upload").mockResolvedValue({ id: "shot" } as Screenshot);
    const go = vi.fn();
    render(<Upload state={state} go={go} changed={vi.fn()} />);
    expect(screen.getByLabelText("Screenshot 파일")).toBeRequired();

    fireEvent.dragOver(zone(), { dataTransfer: { files: [], types: ["Files"] } });
    expect(zone()).toHaveClass("is-dragging");
    dragLeaveTo(zone().firstElementChild!);
    expect(zone()).toHaveClass("is-dragging");
    dragLeaveTo(document.body);
    expect(zone()).not.toHaveClass("is-dragging");

    const file = png("dropped.png");
    drop([file]);
    expect(screen.getByText(`dropped.png · ${file.size} bytes`)).toBeVisible();
    expect(upload).not.toHaveBeenCalled();
    fireEvent.submit(screen.getByRole("form", { name: "Screenshot Upload" }));
    await waitFor(() => expect(go).toHaveBeenCalledWith({ ...state, view: "detail", id: "shot" }));
    expect(upload.mock.calls[0][1]).toBe(file);
  });

  it("rejects several files at once and ignores dragged text", () => {
    render(<Upload state={state} go={vi.fn()} changed={vi.fn()} />);
    drop([], ["text/plain"]);
    expect(screen.queryByRole("alert")).toBeNull();
    drop([png("a.png"), png("b.png")]);
    expect(screen.getByRole("alert")).toHaveTextContent("한 번에 한 장만");
    expect(screen.queryByText(/a\.png/)).toBeNull();
  });

  it("ignores a drop while an upload is in flight", async () => {
    vi.spyOn(api, "upload").mockReturnValue(new Promise(() => {}));
    render(<Upload state={state} go={vi.fn()} changed={vi.fn()} />);
    drop([png("first.png")]);
    fireEvent.submit(screen.getByRole("form", { name: "Screenshot Upload" }));
    await screen.findByRole("button", { name: "업로드 중…" });
    drop([png("second.png")]);
    expect(screen.getByText(/first\.png/)).toBeVisible();
    expect(screen.queryByText(/second\.png/)).toBeNull();
  });
});

describe("ScreenshotDetail progressive disclosure", () => {
  const screenshot: Screenshot = {
    id: "shot", project_id: "p", build_id: "b", locale_id: "l", category_id: "c", situation_id: "s", source: "agent", metadata_version: 1, metadata: { b: 1, a: 2 },
    original_filename: "detail.png", uploaded_at: "2026-12-25T00:00:00Z", media_type: "image/png", file_hash: "a".repeat(64), width: 10, height: 10, size_bytes: 10, client_upload_id: null, content_url: "/api/v1/projects/p/screenshots/shot/content",
  };
  const profile: ProfileSummary = {
    profile_id: "fixture", profile_digest: "d".repeat(64), engine_name: "fixture", engine_version: "1", model_ids: [], language_tags: ["ko"], coordinate_space: "original-raster-v1",
    normalization_version: "n", matching_version: "m", availability: "AVAILABLE", unavailable_code: null,
  };
  const emptyPage = { items: [], total: 0, limit: 50, offset: 0 };
  const detailsOf = (title: string) => screen.getByText(title, { selector: "summary strong" }).closest("details")!;

  beforeEach(() => {
    vi.spyOn(api, "screenshot").mockResolvedValue(screenshot);
    vi.spyOn(api, "screenshotExpected").mockResolvedValue({ project_id: "p", build_id: "b", locale_id: "l", situation_id: "s", catalog_mode: "current", total: 0, missing_count: 0, items: [] });
    vi.spyOn(api, "request").mockRejectedValue(new ApiError(503, "STORAGE_UNAVAILABLE", "offline"));
    vi.spyOn(api, "ocrProfiles").mockResolvedValue({ items: [profile] });
    vi.spyOn(api, "verificationRuns").mockResolvedValue(emptyPage);
  });

  it("folds metadata and thresholds, summarizes custom thresholds and still sends them", async () => {
    const create = vi.spyOn(api, "createVerificationRun").mockRejectedValue(new ApiError(422, "VALIDATION_ERROR", "임계값 오류", [{ field: "body.verification.pass_threshold", reason: "범위 초과" }]));
    render(<ScreenshotDetail state={{ ...state, view: "detail", id: "shot" }} options={{}} />);
    await waitFor(() => expect(screen.getByLabelText("OCR profile")).toHaveValue("fixture"));

    expect((await screen.findByText("Capture Metadata")).closest("details")!.open).toBe(false);
    expect(detailsOf("Capture Metadata")).toHaveTextContent("JSON 필드 2개");

    const thresholds = detailsOf("임계값 고급 설정");
    expect(thresholds.open).toBe(false);
    expect(thresholds.querySelector("summary")).toHaveTextContent("임계값 고급 설정 · 기본 95 / 85");
    fireEvent.change(screen.getByLabelText("Pass threshold (optional)"), { target: { value: "90" } });
    expect(thresholds.querySelector("summary")).toHaveTextContent("Pass 90 / Review 85");

    fireEvent.click(screen.getByRole("button", { name: "새 OCR 실행" }));
    await waitFor(() => expect(create).toHaveBeenCalledTimes(1));
    expect(create.mock.calls[0][2]).toMatchObject({ profile_id: "fixture", verification: { pass_threshold: 90 } });
    // A server-side threshold problem unfolds the section that holds the field.
    await waitFor(() => expect(thresholds.open).toBe(true));
  });

  it("unfolds the thresholds when the browser rejects an out-of-range value", async () => {
    render(<ScreenshotDetail state={{ ...state, view: "detail", id: "shot" }} options={{}} />);
    await waitFor(() => expect(screen.getByLabelText("OCR profile")).toHaveValue("fixture"));
    const input = screen.getByLabelText<HTMLInputElement>("Review threshold (optional)");
    fireEvent.change(input, { target: { value: "150" } });
    expect(detailsOf("임계값 고급 설정").open).toBe(false);
    expect(input.checkValidity()).toBe(false);
    expect(detailsOf("임계값 고급 설정").open).toBe(true);
  });

  it("puts the verdict and verification items ahead of raw evidence and run identifiers", async () => {
    const run = {
      id: "11111111-1111-4111-8111-111111111111", project_id: "p", screenshot_id: "shot", client_run_id: "22222222-2222-4222-8222-222222222222", protocol_version: 1, profile_id: "fixture", profile_digest: "d", status: "SUCCEEDED", stage: "COMPLETE",
      created_at: "2026-12-25T00:00:00Z", updated_at: "2026-12-25T00:00:00Z", started_at: null, completed_at: null, attempt_count: 1, next_attempt_at: null, verification_status: "PASS", error: null,
      snapshot: { version: 1, sha256: "c".repeat(64), captured_at: "2026-12-25T00:00:00Z", item_count: 3, missing_count: 1, locale_code: "ko-KR", ocr_language: "ko", screenshot_file_hash: "a".repeat(64), width: 10, height: 10 },
      configuration: { profile_id: "fixture", profile_digest: "d", normalization_version: "n", matching_version: "m", pass_threshold: 95, review_threshold: 85 }, ocr_result_id: "o", verification_result_id: "v",
      links: { self: "", expected: "", ocr: "", regions: "", verification: "", items: "" },
    } as Run;
    vi.spyOn(api, "verificationRunResult").mockResolvedValue({ run, retryAfter: null });
    const failed = new ApiError(503, "SYNTHETIC", "offline");
    vi.spyOn(api, "ocrSummary").mockRejectedValue(failed);
    vi.spyOn(api, "verificationSummary").mockRejectedValue(failed);
    for (const name of ["ocrRegions", "verificationItems", "verificationExpected"] as const) vi.spyOn(api, name).mockResolvedValue(emptyPage);
    render(<ScreenshotDetail state={{ ...state, view: "detail", id: "shot", run: run.id }} options={{}} />);

    const selected = screen.getByRole("region", { name: "Selected Run" });
    await within(selected).findByRole("heading", { name: "Verification Items" });
    expect(within(selected).getAllByRole("heading", { level: 3 }).map(heading => heading.textContent)).toEqual([
      "Selected Run", "Verification Summary", "Verification Items", "OCR Summary", "OCR Regions · Raw Raster Coordinates", "Run Expected Snapshot",
    ]);
    expect(within(selected).getByRole("region", { name: "Immutable Expected Snapshot" })).toHaveTextContent("항목 3개 · 누락 1개");
    expect(within(selected).getByText(run.snapshot.sha256)).toBeVisible();
  });
});

describe("Workspace DB-only menus in No-DB standalone mode", () => {
  const TITLE = "이 메뉴는 PostgreSQL DB 연결이 필요해요";
  const dbDown = () => new ApiError(503, "DATABASE_UNAVAILABLE", "Database unavailable");

  beforeEach(() => { vi.spyOn(api, "listQaJobs").mockResolvedValue({ items: [], active_serials: [] }); });

  it.each(["screenshots", "upload", "strings", "builds", "locales", "categories", "situations", "detail"])("explains the DB requirement on #/%s instead of a red error", async view => {
    vi.spyOn(api, "list").mockRejectedValue(dbDown());
    window.location.hash = `#/${view}`;
    render(<Workspace />);
    const card = (await screen.findByRole("heading", { name: TITLE })).closest(".db-required-card") as HTMLElement;
    expect(card).toHaveAttribute("role", "status");
    expect(card).toHaveTextContent("실기기 라이브 QA·시나리오·녹화는 DB 없이도 바로 쓸 수 있고");
    expect(screen.queryByRole("alert")).toBeNull();
    expect(screen.queryByText(/오른쪽 위에서 프로젝트를 고르거나/)).toBeNull();
  });

  it("navigates to Live QA and diagnostics from the card", async () => {
    vi.spyOn(api, "list").mockRejectedValue(dbDown());
    vi.spyOn(api, "getSystemDiagnostics").mockResolvedValue(diagnostics());
    window.location.hash = "#/strings";
    const first = render(<Workspace />);
    fireEvent.click(await screen.findByRole("button", { name: "환경 진단 보기" }));
    expect(window.location.hash).toMatch(/^#\/diagnostics/);
    expect(await screen.findByRole("region", { name: "환경 요약" })).toBeInTheDocument();
    expect(screen.queryByText(TITLE)).toBeNull();
    first.unmount();

    window.location.hash = "#/upload";
    render(<Workspace />);
    fireEvent.click(await screen.findByRole("button", { name: "라이브 QA로 이동" }));
    expect(window.location.hash).toMatch(/^#\/live/);
    expect(await screen.findByRole("heading", { level: 1, name: "라이브 QA" })).toBeInTheDocument();
  });

  it("re-checks in place without flicker and returns to the normal page once the DB is back", async () => {
    const list = vi.spyOn(api, "list").mockRejectedValue(dbDown());
    window.location.hash = "#/screenshots";
    render(<Workspace />);
    const retry = await screen.findByRole("button", { name: "DB 연결 다시 확인" });
    let resolve!: (value: never) => void;
    list.mockImplementation(() => new Promise(done => { resolve = done; }) as never);
    fireEvent.click(retry);
    await waitFor(() => expect(retry).toBeDisabled());
    expect(screen.getByText(TITLE)).toBeInTheDocument();
    resolve({ items: [], total: 0, limit: 100, offset: 0 } as never);
    expect(await screen.findByText(/오른쪽 위에서 프로젝트를 고르거나/)).toBeInTheDocument();
    expect(screen.queryByText(TITLE)).toBeNull();
  });

  it("shows the card on Projects and re-checks the project table together with the lookup", async () => {
    const list = vi.spyOn(api, "list").mockRejectedValue(dbDown());
    window.location.hash = "#/projects";
    render(<Workspace />);
    const retry = await screen.findByRole("button", { name: "DB 연결 다시 확인" });
    list.mockResolvedValue({ items: [], total: 0, limit: 100, offset: 0 } as never);
    fireEvent.click(retry);
    await waitFor(() => expect(screen.queryByText(TITLE)).toBeNull());
    await waitFor(() => expect(screen.queryByRole("alert")).toBeNull());
  });

  it.each([
    ["500", new ApiError(500, "INTERNAL_ERROR", "서버 내부 오류")],
    ["network", new ApiError(0, "NETWORK_ERROR", "네트워크 오류")],
  ])("keeps the regular ErrorBox for a %s failure", async (_name, issue) => {
    vi.spyOn(api, "list").mockRejectedValue(issue);
    window.location.hash = "#/screenshots";
    render(<Workspace />);
    expect(await screen.findByRole("alert")).toHaveTextContent(issue.message);
    expect(screen.queryByText(TITLE)).toBeNull();
    expect(screen.getByText(/오른쪽 위에서 프로젝트를 고르거나/)).toBeInTheDocument();
  });
});
