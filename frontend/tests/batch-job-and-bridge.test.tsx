import { act, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { useState } from "react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { BatchJobPanel, type BatchJobPanelProps } from "../components/live/batch-job-panel";
import { DbRegisterModal } from "../components/live/db-register-modal";
import { DiffCompareModal } from "../components/live/diff-compare-modal";
import { LiveWorkbench, type LiveWorkbenchTab } from "../components/live/live-workbench";
import { RunDiffReport, htmlReportFilename } from "../components/live/run-diff-report";
import Workspace, { projectSwitchWarning } from "../components/workspace";
import { ApiError, api } from "../lib/api";
import type {
  Build,
  Category,
  Locale,
  Project,
  QaBatchJob,
  QaJobEvent,
  QaJobEventHandlers,
  QaRunReport,
  QaStepResult,
  RegisterRunScreenshotsResponse,
  ScenarioListItem,
  Situation,
} from "../lib/types";

// ---------------------------------------------------------------------------
// LiveManagerView is replaced by a thin stub so the Workspace header pill and the
// project-switch guard can be driven without mounting the whole Live QA screen.
// ---------------------------------------------------------------------------
const stubHooks = vi.hoisted(() => ({ job: null as unknown }));
vi.mock("../components/live-manager", () => ({
  LiveManagerView: ({ onActiveJobChange, onRecordingChange }: { onActiveJobChange?: (job: unknown) => void; onRecordingChange?: (recording: boolean) => void }) => (
    <div data-testid="live-stub">
      <button type="button" onClick={() => onActiveJobChange?.(stubHooks.job)}>stub: start batch</button>
      <button type="button" onClick={() => onRecordingChange?.(true)}>stub: start recording</button>
    </div>
  ),
}));

const SLUG = "alpha";
const RUN_ID = "a".repeat(32);
const OTHER_RUN_ID = "b".repeat(32);
const PROJECT_ID = "11111111-1111-4111-8111-111111111111";
const AUDIT = { created_at: "2026-12-07T00:00:00Z", updated_at: "2026-12-07T00:00:00Z" };

afterEach(() => {
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
  delete window.qaDesktop;
  window.location.hash = "";
});

function job(overrides: Partial<QaBatchJob> = {}): QaBatchJob {
  return {
    job_id: "job-1",
    status: "QUEUED",
    serial: "emulator-5554",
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
    current_scenario: null,
    current_step_index: null,
    current_step_total: null,
    current_step_name: null,
    run_ids: [],
    results: [],
    error: null,
    created_at: "2026-12-07T00:00:00Z",
    started_at: null,
    finished_at: null,
    ...overrides,
  };
}

function scenario(filename: string, valid = true): ScenarioListItem {
  return { filename, format: "yaml", name: null, state_count: 1, step_count: 2, valid, error: valid ? null : "bad", updated_at: "2026-12-07T00:00:00Z", size_bytes: 10 };
}

/** Captures the SSE handlers the tracker registers so tests can push events. */
function mockSse() {
  const subscriptions: Array<{ jobId: string; slug: string | null | undefined; handlers: QaJobEventHandlers; teardown: ReturnType<typeof vi.fn> }> = [];
  const spy = vi.spyOn(api, "subscribeQaJobEvents").mockImplementation((jobId, slug, handlers) => {
    const teardown = vi.fn();
    subscriptions.push({ jobId, slug, handlers, teardown });
    return teardown;
  });
  const emit = (event: QaJobEvent) => act(() => { subscriptions.at(-1)!.handlers.onEvent(event); });
  return { spy, subscriptions, emit };
}

// ---------------------------------------------------------------------------
// BatchJobPanel
// ---------------------------------------------------------------------------
describe("BatchJobPanel", () => {
  function renderPanel(overrides: Partial<BatchJobPanelProps> = {}) {
    const props: BatchJobPanelProps = {
      scenarios: [scenario("a.yaml"), scenario("b.yaml"), scenario("broken.yaml", false)],
      selectedSerial: "emulator-5554",
      platform: "android",
      packageName: "",
      ocrLanguage: "ko",
      projectSlug: SLUG,
      onActiveJobChange: vi.fn(),
      onJobFinished: vi.fn(),
      onRunSelect: vi.fn(),
      ...overrides,
    };
    return { ...render(<BatchJobPanel {...props} />), props };
  }

  it("starts a batch with the ordered valid selection and follows SSE progress through the qa-job-events reducer", async () => {
    const sse = mockSse();
    const create = vi.spyOn(api, "createQaJob").mockResolvedValue(job());
    const { props } = renderPanel();

    expect(screen.getByRole("button", { name: "배치 실행" })).toBeDisabled();
    fireEvent.click(screen.getByRole("button", { name: "전체 선택" }));
    expect(screen.getByText("실행할 시나리오 (2/2)")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "배치 실행" }));

    await waitFor(() => expect(create).toHaveBeenCalledTimes(1));
    expect(create.mock.calls[0]![0]).toEqual({
      serial: "emulator-5554",
      scenario_filenames: ["a.yaml", "b.yaml"],
      mode: "compare",
      package_name: null,
      use_scenario_app: true,
      restart_app: false,
      dismiss_popups: true,
      run_ocr: true,
      ocr_language: "ko",
      project_slug: SLUG,
    });
    await waitFor(() => expect(sse.spy).toHaveBeenCalledWith("job-1", SLUG, expect.anything()));
    expect(screen.getByText("대기 중", { selector: ".status-badge" })).toBeInTheDocument();

    sse.emit({ type: "scenario_started", data: { job_id: "job-1", scenario_index: 0, scenario_filename: "a.yaml", total_scenarios: 2 } });
    expect(screen.getByText("실행 중", { selector: ".live-card-head .status-badge" })).toBeInTheDocument();
    sse.emit({ type: "step_progress", data: { job_id: "job-1", scenario_index: 0, scenario_filename: "a.yaml", step_index: 1, total_steps: 4, step_name: "open_shop" } });
    expect(screen.getByRole("progressbar", { name: "배치 진행률" })).toHaveAttribute("aria-valuenow", "13");
    expect(screen.getByText(/스텝 1\/4/)).toBeInTheDocument();
    const rows = () => within(document.querySelector<HTMLElement>(".batch-scenario-status")!).getAllByRole("listitem");
    expect(within(rows()[0]!).getByText("실행 중")).toBeInTheDocument();
    expect(within(rows()[1]!).getByText("대기")).toBeInTheDocument();

    // Events for another job id never overwrite the job on screen.
    sse.emit({ type: "scenario_started", data: { job_id: "other", scenario_index: 1, scenario_filename: "b.yaml" } });
    expect(screen.getByText(/스텝 1\/4/)).toBeInTheDocument();

    sse.emit({ type: "scenario_finished", data: { job_id: "job-1", scenario_index: 0, completed_scenarios: 1, total_scenarios: 2, result: { scenario_filename: "a.yaml", run_id: "run-a", status: "PASSED", headline: "변경 없음", error: null } } });
    expect(screen.getByText("시나리오 1 / 2")).toBeInTheDocument();
    expect(within(rows()[0]!).getByText("PASSED")).toBeInTheDocument();
    fireEvent.click(within(rows()[0]!).getByRole("button", { name: "리포트 보기" }));
    expect(props.onRunSelect).toHaveBeenCalledWith("run-a");
    expect(props.onActiveJobChange).toHaveBeenLastCalledWith(expect.objectContaining({ job_id: "job-1", status: "RUNNING", completed_scenarios: 1 }));

    sse.emit({ type: "job_finished", data: job({ status: "SUCCEEDED", completed_scenarios: 2, results: [
      { scenario_filename: "a.yaml", run_id: "run-a", status: "PASSED", headline: null, error: null },
      { scenario_filename: "b.yaml", run_id: "run-b", status: "PASSED", headline: null, error: null },
    ] }) });
    expect(screen.getByText("완료", { selector: ".live-card-head .status-badge" })).toBeInTheDocument();
    expect(props.onActiveJobChange).toHaveBeenLastCalledWith(null);
    expect(props.onJobFinished).toHaveBeenCalledTimes(1);
    expect(sse.subscriptions[0]!.teardown).toHaveBeenCalled();
    expect(screen.getByRole("button", { name: "중지" })).toBeDisabled();
  });

  it("cancel button calls cancelQaJob, which POSTs a JSON {} body with ?project_slug=", async () => {
    const sse = mockSse();
    const fetchMock = vi.fn<typeof fetch>().mockImplementation(async () => Response.json(job({ status: "CANCELLING", current_scenario: "a.yaml" }), { status: 202 }));
    vi.stubGlobal("fetch", fetchMock);
    const cancel = vi.spyOn(api, "cancelQaJob");
    renderPanel({ resumeJob: job({ status: "RUNNING", current_scenario: "a.yaml" }) });
    await waitFor(() => expect(sse.spy).toHaveBeenCalled());

    const stop = screen.getByRole("button", { name: "중지" });
    expect(stop).toBeEnabled();
    fireEvent.click(stop);
    await waitFor(() => expect(cancel).toHaveBeenCalledWith("job-1", undefined, SLUG));
    await waitFor(() => expect(fetchMock).toHaveBeenCalledTimes(1));
    const [input, init] = fetchMock.mock.calls[0]!;
    const url = new URL(String(input));
    expect(url.pathname).toBe("/api/v1/qa-runs/jobs/job-1/cancel");
    expect(url.searchParams.get("project_slug")).toBe(SLUG);
    expect(init?.method).toBe("POST");
    expect(init?.body).toBe("{}");
    expect(new Headers(init?.headers).get("Content-Type")).toBe("application/json");
    await waitFor(() => expect(screen.getByText("중지 중", { selector: ".live-card-head .status-badge" })).toBeInTheDocument());
    expect(screen.getByRole("button", { name: "중지" })).toBeDisabled();
  });

  it("ignores a resumeJob from another project scope", () => {
    const sse = mockSse();
    renderPanel({ resumeJob: job({ status: "RUNNING", project_slug: "beta" }) });
    expect(sse.spy).not.toHaveBeenCalled();
    expect(screen.queryByRole("progressbar")).not.toBeInTheDocument();
  });

  it("shows the friendly DEVICE_BUSY notice for 409 instead of the raw error, and an ErrorBox for other errors", async () => {
    mockSse();
    const create = vi.spyOn(api, "createQaJob").mockRejectedValueOnce(new ApiError(409, "DEVICE_BUSY", "raw busy message"));
    renderPanel();
    fireEvent.click(screen.getByRole("button", { name: "전체 선택" }));
    fireEvent.click(screen.getByRole("button", { name: "배치 실행" }));
    const notice = await screen.findByText(/이 기기는 다른 배치 작업이 사용 중입니다/);
    expect(notice).toHaveAttribute("role", "alert");
    expect(screen.queryByText("raw busy message")).not.toBeInTheDocument();
    expect(screen.queryByRole("progressbar")).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "배치 실행" })).toBeEnabled();

    create.mockRejectedValueOnce(new ApiError(500, "INTERNAL", "서버 오류"));
    fireEvent.click(screen.getByRole("button", { name: "배치 실행" }));
    expect(await screen.findByText("서버 오류")).toBeInTheDocument();
    expect(screen.queryByText(/이 기기는 다른 배치 작업이 사용 중입니다/)).not.toBeInTheDocument();
  });

  it("falls back to getQaJob polling when the SSE stream closes", async () => {
    const sse = mockSse();
    const poll = vi.spyOn(api, "getQaJob").mockResolvedValue(job({ status: "RUNNING", completed_scenarios: 1 }));
    renderPanel({ resumeJob: job({ status: "RUNNING" }) });
    await waitFor(() => expect(sse.spy).toHaveBeenCalled());
    act(() => { sse.subscriptions[0]!.handlers.onError?.(new Error("진행 상황 스트림 연결이 끊어졌습니다.")); });
    expect(await screen.findByText("진행 상황 스트림 연결이 끊어졌습니다. 주기적 조회로 전환합니다.")).toBeInTheDocument();
    await waitFor(() => expect(poll).toHaveBeenCalledWith("job-1", expect.any(AbortSignal), SLUG));
    expect(await screen.findByText("시나리오 1 / 2")).toBeInTheDocument();
  });
});

// ---------------------------------------------------------------------------
// Report fixtures (RunDiffReport / DbRegisterModal)
// ---------------------------------------------------------------------------
function step(overrides: Partial<QaStepResult> & Pick<QaStepResult, "step_index" | "name">): QaStepResult {
  return { success: true, reason: "OK", error: null, attempts: 1, elapsed_s: 1, detected_state: "lobby", screenshot_artifact: null, baseline_artifact: null, full_diff: null, rois: [], ...overrides };
}

function report(overrides: Partial<QaRunReport> = {}): QaRunReport {
  return {
    run_id: RUN_ID,
    mode: "compare",
    scenario_filename: "shop.yaml",
    scenario_name: "shop",
    serial: "emulator-5554",
    package_name: "com.example.game",
    baseline_run_id: null,
    run_ocr: false,
    ocr_language: "ko",
    created_at: "2026-12-07T00:00:00Z",
    finished_at: "2026-12-07T00:01:00Z",
    steps: [
      step({ step_index: 1, name: "home", screenshot_artifact: "s1.png" }),
      step({ step_index: 2, name: "shop", screenshot_artifact: "s2.png" }),
      step({ step_index: 3, name: "battle", screenshot_artifact: "s3.png" }),
      step({ step_index: 4, name: "nocap", success: false, reason: "TIMEOUT" }),
    ],
    summary: {
      status: "PASSED", headline: "변경 없음", total_steps: 4, passed_steps: 3, total_rois: 0, unchanged_rois: 0, ui_changed_rois: 0,
      data_changed_rois: 0, regression_rois: 0, expected_change_rois: 0, screen_changed_steps: 0, missing_baseline_steps: 0, has_changes: false,
    },
    platform: "android",
    ...overrides,
  };
}

const builds: Build[] = [{ id: "b1", project_id: PROJECT_ID, label: "1.0.0", description: null, ...AUDIT }];
const locales: Locale[] = [
  { id: "l1", project_id: PROJECT_ID, code: "ko-KR", name: "Korean", ...AUDIT },
  { id: "l2", project_id: PROJECT_ID, code: "en-US", name: "English", ...AUDIT },
];
const categories: Category[] = [
  { id: "c1", project_id: PROJECT_ID, slug: "ui", name: "UI", ...AUDIT },
  { id: "c2", project_id: PROJECT_ID, slug: "shop", name: "Shop", ...AUDIT },
];
const situations: Situation[] = [
  { id: "s1", project_id: PROJECT_ID, category_id: "c1", slug: "home", name: "Home", description: null, ...AUDIT },
  { id: "s2", project_id: PROJECT_ID, category_id: "c1", slug: "menu", name: "Menu", description: null, ...AUDIT },
  { id: "s3", project_id: PROJECT_ID, category_id: "c2", slug: "store", name: "Store", description: null, ...AUDIT },
];

function mockCatalog() {
  const data: Record<string, unknown[]> = { builds, locales, categories, situations };
  return vi.spyOn(api, "list").mockImplementation((async (kind: string) => {
    const items = data[kind] ?? [];
    return { items, total: items.length, limit: 100, offset: 0 };
  }) as never);
}

// ---------------------------------------------------------------------------
// DbRegisterModal
// ---------------------------------------------------------------------------
describe("DbRegisterModal", () => {
  function renderModal() {
    const onClose = vi.fn();
    const onRegistered = vi.fn();
    render(<DbRegisterModal projectId={PROJECT_ID} projectSlug={SLUG} report={report()} onClose={onClose} onRegistered={onRegistered} />);
    return { onClose, onRegistered };
  }
  const combo = (name: string) => screen.getByRole("combobox", { name });

  it("loads builds/locales/categories/situations, pre-selects single-option catalogs and lists only captured steps", async () => {
    const list = mockCatalog();
    renderModal();
    expect(screen.getByRole("dialog", { name: `DB OCR 등록 · Run ${RUN_ID.slice(0, 12)}` })).toBeInTheDocument();
    expect(screen.getByText("카탈로그를 불러오는 중…")).toBeInTheDocument();
    await waitFor(() => expect(screen.queryByText("카탈로그를 불러오는 중…")).not.toBeInTheDocument());
    expect(list.mock.calls.map(call => call[0]).sort()).toEqual(["builds", "categories", "locales", "situations"]);
    expect(list.mock.calls.every(call => call[1] === PROJECT_ID)).toBe(true);

    expect(combo("Build")).toHaveValue("b1");
    expect(combo("Locale")).toHaveValue("");
    expect(combo("Category")).toHaveValue("");
    expect(screen.getByRole("checkbox", { name: "Step #1: home 등록" })).toBeChecked();
    expect(screen.queryByRole("checkbox", { name: "Step #4: nocap 등록" })).not.toBeInTheDocument();
    expect(combo("Step #1: home 상황")).toBeDisabled();
    expect(screen.getByRole("button", { name: "선택한 3개 스텝 등록" })).toBeDisabled();
    expect(screen.getByRole("button", { name: "+ 새 상황" })).toBeDisabled();
  });

  it("creates Build / Locale / Category inline and selects the new item", async () => {
    mockCatalog();
    const create = vi.spyOn(api, "create").mockImplementation((async (kind: string, _project: string, body: Record<string, string>) => {
      if (kind === "builds") return { id: "b-new", project_id: PROJECT_ID, label: body.label, description: null, ...AUDIT };
      if (kind === "locales") return { id: "l-new", project_id: PROJECT_ID, code: body.code, name: body.name, ...AUDIT };
      if (kind === "categories") return { id: "c-new", project_id: PROJECT_ID, slug: body.slug, name: body.name, ...AUDIT };
      return { id: "s-new", project_id: PROJECT_ID, category_id: body.category_id, slug: body.slug, name: body.name, description: null, ...AUDIT };
    }) as never);
    renderModal();
    await waitFor(() => expect(combo("Build")).toHaveValue("b1"));

    fireEvent.click(screen.getByRole("button", { name: "+ 새 빌드" }));
    fireEvent.change(screen.getByLabelText("새 빌드 라벨"), { target: { value: " 2.0.0 " } });
    fireEvent.click(screen.getByRole("button", { name: "추가" }));
    await waitFor(() => expect(combo("Build")).toHaveValue("b-new"));
    expect(create).toHaveBeenLastCalledWith("builds", PROJECT_ID, { label: "2.0.0" });

    fireEvent.click(screen.getByRole("button", { name: "+ 새 언어" }));
    fireEvent.change(screen.getByLabelText("새 언어 코드 (예: ko-KR)"), { target: { value: "ja-JP" } });
    fireEvent.click(screen.getByRole("button", { name: "추가" }));
    expect(await screen.findByText("필수 항목을 입력해 주세요.")).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText("새 언어 이름"), { target: { value: "Japanese" } });
    fireEvent.click(screen.getByRole("button", { name: "추가" }));
    await waitFor(() => expect(combo("Locale")).toHaveValue("l-new"));
    expect(create).toHaveBeenLastCalledWith("locales", PROJECT_ID, { code: "ja-JP", name: "Japanese" });

    fireEvent.click(screen.getByRole("button", { name: "+ 새 카테고리" }));
    fireEvent.change(screen.getByLabelText("새 카테고리 이름"), { target: { value: "Event" } });
    fireEvent.change(screen.getByLabelText("새 카테고리 slug"), { target: { value: "event" } });
    fireEvent.click(screen.getByRole("button", { name: "추가" }));
    await waitFor(() => expect(combo("Category")).toHaveValue("c-new"));
    expect(create).toHaveBeenLastCalledWith("categories", PROJECT_ID, { name: "Event", slug: "event" });

    // The new category has no situations yet; one can be created inline for it.
    expect(within(combo("Step #1: home 상황")).getByRole("option", { name: "이 카테고리에 상황 없음" })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "+ 새 상황" }));
    fireEvent.change(screen.getByLabelText("새 상황 이름"), { target: { value: "Banner" } });
    fireEvent.change(screen.getByLabelText("새 상황 slug"), { target: { value: "banner" } });
    fireEvent.click(screen.getByRole("button", { name: "추가" }));
    await waitFor(() => expect(within(combo("Step #1: home 상황")).getByRole("option", { name: "Banner · banner" })).toBeInTheDocument());
    expect(create).toHaveBeenLastCalledWith("situations", PROJECT_ID, { category_id: "c-new", name: "Banner", slug: "banner" });
  });

  it("maps steps to situations and submits trigger_ocr via registerRunScreenshots, then shows partial errors and the replay summary", async () => {
    mockCatalog();
    const response: RegisterRunScreenshotsResponse = {
      run_id: RUN_ID,
      project_id: PROJECT_ID,
      registered_count: 2,
      replayed_count: 1,
      verification_triggered_count: 1,
      items: [
        { step_index: 1, step_name: "home", situation_id: "s1", screenshot_id: "aaaaaaaa-0000", screenshot_replayed: false, verification_run_id: "vvvvvvvv-0001", verification_replayed: false, error: null },
        { step_index: 2, step_name: "shop", situation_id: "s2", screenshot_id: "bbbbbbbb-0000", screenshot_replayed: true, verification_run_id: "wwwwwwww-0002", verification_replayed: true, error: null },
        { step_index: 3, step_name: "battle", situation_id: "s1", screenshot_id: null, screenshot_replayed: false, verification_run_id: null, verification_replayed: null, error: "capture missing on disk" },
      ],
    };
    const register = vi.spyOn(api, "registerRunScreenshots").mockResolvedValue(response);
    const { onRegistered } = renderModal();
    await waitFor(() => expect(combo("Build")).toHaveValue("b1"));

    fireEvent.change(combo("Locale"), { target: { value: "l2" } });
    fireEvent.change(combo("Category"), { target: { value: "c1" } });
    expect(within(combo("Step #1: home 상황")).queryByRole("option", { name: "Store · store" })).not.toBeInTheDocument();
    fireEvent.change(combo("Step #1: home 상황"), { target: { value: "s1" } });
    fireEvent.change(combo("Step #2: shop 상황"), { target: { value: "s2" } });
    expect(screen.getByText("선택한 모든 스텝에 상황을 지정해 주세요.")).toBeInTheDocument();
    fireEvent.change(combo("Step #3: battle 상황"), { target: { value: "s1" } });
    expect(screen.queryByText("선택한 모든 스텝에 상황을 지정해 주세요.")).not.toBeInTheDocument();

    // Switching category clears situations from the old category.
    fireEvent.change(combo("Category"), { target: { value: "c2" } });
    expect(combo("Step #1: home 상황")).toHaveValue("");
    fireEvent.change(combo("Category"), { target: { value: "c1" } });
    fireEvent.change(combo("Step #1: home 상황"), { target: { value: "s1" } });
    fireEvent.change(combo("Step #2: shop 상황"), { target: { value: "s2" } });
    fireEvent.change(combo("Step #3: battle 상황"), { target: { value: "s1" } });

    expect(screen.getByRole("checkbox", { name: "등록 후 OCR 검증 실행 (trigger_ocr)" })).toBeChecked();
    fireEvent.click(screen.getByRole("button", { name: "선택한 3개 스텝 등록" }));
    await waitFor(() => expect(register).toHaveBeenCalledTimes(1));
    expect(register).toHaveBeenCalledWith(PROJECT_ID, RUN_ID, {
      build_id: "b1",
      locale_id: "l2",
      category_id: "c1",
      step_mappings: [{ step_index: 1, situation_id: "s1" }, { step_index: 2, situation_id: "s2" }, { step_index: 3, situation_id: "s1" }],
      trigger_ocr: true,
      project_slug: SLUG,
    });

    const result = await screen.findByRole("region", { name: "DB 등록 결과" });
    expect(within(result).getByText("신규 등록 1건 · 재사용 1건 · OCR 검증 시작 1건")).toBeInTheDocument();
    const rows = within(result).getAllByRole("row").slice(1);
    expect(within(rows[0]!).getByText("등록됨")).toBeInTheDocument();
    expect(within(rows[0]!).getByText("vvvvvvvv")).toBeInTheDocument();
    expect(within(rows[1]!).getByText("기존 재사용 (replayed)")).toBeInTheDocument();
    expect(within(rows[1]!).getByText("(재사용)")).toBeInTheDocument();
    expect(within(rows[2]!).getByText("오류")).toBeInTheDocument();
    expect(within(rows[2]!).getByText("capture missing on disk")).toBeInTheDocument();
    expect(onRegistered).toHaveBeenCalledWith(response);
  });

  it("submits trigger_ocr=false for the unchecked subset and surfaces a submit error", async () => {
    mockCatalog();
    const register = vi.spyOn(api, "registerRunScreenshots").mockRejectedValue(new ApiError(422, "VALIDATION_ERROR", "등록 요청이 올바르지 않습니다."));
    renderModal();
    await waitFor(() => expect(combo("Build")).toHaveValue("b1"));
    fireEvent.change(combo("Locale"), { target: { value: "l1" } });
    fireEvent.change(combo("Category"), { target: { value: "c1" } });
    fireEvent.click(screen.getByRole("checkbox", { name: "Step #2: shop 등록" }));
    fireEvent.click(screen.getByRole("checkbox", { name: "Step #3: battle 등록" }));
    fireEvent.change(combo("Step #1: home 상황"), { target: { value: "s2" } });
    fireEvent.click(screen.getByRole("checkbox", { name: "등록 후 OCR 검증 실행 (trigger_ocr)" }));
    fireEvent.click(screen.getByRole("button", { name: "선택한 1개 스텝 등록" }));
    await waitFor(() => expect(register).toHaveBeenCalledTimes(1));
    expect(register.mock.calls[0]![2]).toMatchObject({ step_mappings: [{ step_index: 1, situation_id: "s2" }], trigger_ocr: false });
    expect(await screen.findByText("등록 요청이 올바르지 않습니다.")).toBeInTheDocument();
    expect(screen.queryByRole("region", { name: "DB 등록 결과" })).not.toBeInTheDocument();
  });
});

// ---------------------------------------------------------------------------
// LiveWorkbench
// ---------------------------------------------------------------------------
describe("LiveWorkbench", () => {
  function Harness({ initial = "run" as LiveWorkbenchTab }) {
    const [tab, setTab] = useState<LiveWorkbenchTab>(initial);
    return (
      <LiveWorkbench
        activeTab={tab}
        onTabChange={setTab}
        statuses={{ connect: { text: "Pixel 8", done: true }, record: { text: "녹화 중 · 3스텝", done: true, live: true } }}
        panels={{ connect: <p>connect panel</p>, record: <p>record panel</p>, run: <p>run panel</p>, report: <p>report panel</p> }}
      />
    );
  }

  it("renders the 4 steps in order with their status and switches by click while keeping every panel mounted", () => {
    render(<Harness />);
    const tablist = screen.getByRole("tablist", { name: "라이브 QA 단계" });
    const tabs = within(tablist).getAllByRole("tab");
    expect(tabs.map(tab => tab.querySelector("strong")?.textContent)).toEqual(["기기 연결", "녹화", "실행", "결과"]);
    expect(tabs[0]).toHaveTextContent("Pixel 8");
    expect(tabs[0]).toHaveClass("is-done");
    expect(tabs[1]).toHaveTextContent("녹화 중 · 3스텝");
    expect(tabs[1]).toHaveClass("is-live");
    // A finished step shows a check mark; a running or open one keeps its number.
    expect(tabs.map(tab => tab.querySelector(".live-step-num")!.textContent)).toEqual(["", "2", "3", "4"]);
    expect(tabs[2]).toHaveAttribute("aria-selected", "true");
    expect(tabs[2]).toHaveAttribute("tabIndex", "0");
    expect(tabs[3]).toHaveAttribute("tabIndex", "-1");

    const panels = screen.getAllByRole("tabpanel", { hidden: true });
    expect(panels).toHaveLength(4);
    panels.forEach((panel, index) => expect(panel).toHaveAttribute("aria-labelledby", tabs[index]!.id));
    expect(screen.getByText("record panel")).toBeInTheDocument();

    fireEvent.click(tabs[3]!);
    expect(tabs[3]).toHaveAttribute("aria-selected", "true");
    expect(tabs[2]).toHaveAttribute("aria-selected", "false");
    expect(document.querySelector('[data-tab="report"]')).toHaveClass("is-active");
    expect(document.querySelector('[data-tab="run"]')).not.toHaveClass("is-active");
    expect(screen.getByText("run panel")).toBeInTheDocument();
  });

  it("supports roving focus with ArrowRight / ArrowLeft / Home / End", () => {
    render(<Harness initial="connect" />);
    const tablist = screen.getByRole("tablist");
    const tabs = within(tablist).getAllByRole("tab");
    fireEvent.keyDown(tablist, { key: "ArrowLeft" });
    expect(tabs[3]).toHaveAttribute("aria-selected", "true");
    expect(tabs[3]).toHaveFocus();
    fireEvent.keyDown(tablist, { key: "ArrowRight" });
    expect(tabs[0]).toHaveAttribute("aria-selected", "true");
    fireEvent.keyDown(tablist, { key: "End" });
    expect(tabs[3]).toHaveAttribute("aria-selected", "true");
    fireEvent.keyDown(tablist, { key: "Home" });
    expect(tabs[0]).toHaveAttribute("aria-selected", "true");
    fireEvent.keyDown(tablist, { key: "a" });
    expect(tabs[0]).toHaveAttribute("aria-selected", "true");
  });
});

// ---------------------------------------------------------------------------
// RunDiffReport export actions
// ---------------------------------------------------------------------------
describe("RunDiffReport export actions", () => {
  const failedSummary = { ...report().summary, status: "FAILED", headline: "실패" };

  it("links the HTML report download to qaRunReportHtmlUrl with ?project_slug= only when scoped", () => {
    const { rerender } = render(<RunDiffReport report={report()} onSelectRun={vi.fn()} projectSlug={SLUG} />);
    const link = screen.getByRole("link", { name: "⬇ 리포트 저장" });
    const scopedUrl = api.qaRunReportHtmlUrl(RUN_ID, SLUG);
    expect(scopedUrl).toMatch(new RegExp(`/api/v1/qa-runs/${RUN_ID}/report\\.html\\?project_slug=alpha$`));
    expect(link).toHaveAttribute("href", scopedUrl);
    expect(link).toHaveAttribute("download", htmlReportFilename(RUN_ID));
    expect(htmlReportFilename(RUN_ID)).toBe(`qa-report-${RUN_ID.slice(0, 12)}.html`);

    rerender(<RunDiffReport report={report()} onSelectRun={vi.fn()} projectSlug="" />);
    const legacy = screen.getByRole("link", { name: "⬇ 리포트 저장" }).getAttribute("href")!;
    expect(new URL(legacy).search).toBe("");
    expect(legacy).toBe(api.qaRunReportHtmlUrl(RUN_ID));
  });

  it("in the desktop shell downloads via fetch and reports HTTP failures inline", async () => {
    window.qaDesktop = { apiBaseUrl: "http://127.0.0.1:8001", getStatus: vi.fn() };
    const fetchMock = vi.fn<typeof fetch>().mockResolvedValue(new Response("nope", { status: 500 }));
    vi.stubGlobal("fetch", fetchMock);
    render(<RunDiffReport report={report()} onSelectRun={vi.fn()} projectSlug={SLUG} />);
    fireEvent.click(screen.getByRole("link", { name: "⬇ 리포트 저장" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("HTML 리포트를 받지 못했습니다 (HTTP 500).");
    expect(String(fetchMock.mock.calls[0]![0])).toBe(api.qaRunReportHtmlUrl(RUN_ID, SLUG));
  });

  it("shows [스크린샷 검수에 등록] only with a catalog project, opens the register dialog and closes it on report switch", async () => {
    mockCatalog();
    const { rerender } = render(<RunDiffReport report={report()} onSelectRun={vi.fn()} projectSlug={SLUG} />);
    expect(screen.queryByRole("button", { name: "스크린샷 검수에 등록" })).not.toBeInTheDocument();

    rerender(<RunDiffReport report={report()} onSelectRun={vi.fn()} projectSlug={SLUG} projectId={PROJECT_ID} busy />);
    expect(screen.getByRole("button", { name: "스크린샷 검수에 등록" })).toBeDisabled();

    rerender(<RunDiffReport report={report()} onSelectRun={vi.fn()} projectSlug={SLUG} projectId={PROJECT_ID} />);
    const open = screen.getByRole("button", { name: "스크린샷 검수에 등록" });
    expect(open).toHaveAttribute("aria-haspopup", "dialog");
    fireEvent.click(open);
    expect(screen.getByRole("dialog", { name: `DB OCR 등록 · Run ${RUN_ID.slice(0, 12)}` })).toBeInTheDocument();
    await waitFor(() => expect(screen.queryByText("카탈로그를 불러오는 중…")).not.toBeInTheDocument());

    rerender(<RunDiffReport report={report({ run_id: OTHER_RUN_ID })} onSelectRun={vi.fn()} projectSlug={SLUG} projectId={PROJECT_ID} />);
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "스크린샷 검수에 등록" }));
    fireEvent.click(screen.getByRole("button", { name: "DB 등록 창 닫기" }));
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("explains why promotion is disabled for FAILED runs and describes it when enabled", () => {
    const { rerender } = render(<RunDiffReport report={report({ summary: failedSummary })} onSelectRun={vi.fn()} onPromoteBaseline={vi.fn()} />);
    const disabled = screen.getByRole("button", { name: "지금 화면을 새 기준으로" });
    expect(disabled).toBeDisabled();
    expect(disabled).toHaveAttribute("title", "실패하거나 취소된 실행은 기준선으로 승격할 수 없습니다.");

    const onPromote = vi.fn();
    rerender(<RunDiffReport report={report()} onSelectRun={vi.fn()} onPromoteBaseline={onPromote} />);
    const enabled = screen.getByRole("button", { name: "지금 화면을 새 기준으로" });
    expect(enabled).toBeEnabled();
    expect(enabled).toHaveAttribute("title", "현재 비교 실행의 캡처로 새 기준선을 만듭니다 (원본 비교 결과는 유지).");
    fireEvent.click(enabled);
    expect(onPromote).toHaveBeenCalledWith(RUN_ID);
  });
});

// ---------------------------------------------------------------------------
// DiffCompareModal heatmap reset
// ---------------------------------------------------------------------------
describe("DiffCompareModal heatmap → swipe reset", () => {
  it("falls back to swipe when diffSrc becomes null while the heatmap tab is active", () => {
    const props = { title: "Step #2: shop", baselineSrc: "/a.png", currentSrc: "/b.png", onClose: vi.fn() };
    const { rerender } = render(<DiffCompareModal {...props} diffSrc="/diff.png" />);
    fireEvent.click(screen.getByRole("tab", { name: "히트맵 (Diff)" }));
    expect(screen.getByRole("img", { name: "차이 히트맵" })).toHaveAttribute("src", "/diff.png");

    rerender(<DiffCompareModal {...props} diffSrc={null} />);
    expect(screen.queryByRole("tab", { name: "히트맵 (Diff)" })).not.toBeInTheDocument();
    expect(screen.getByRole("tab", { name: "슬라이더 커튼 (Swipe)" })).toHaveAttribute("aria-selected", "true");
    expect(screen.getByRole("slider", { name: "슬라이더 커튼 위치" })).toBeInTheDocument();
    expect(screen.queryByRole("img", { name: "차이 히트맵" })).not.toBeInTheDocument();
    expect(screen.getByRole("img", { name: "현재 (B)" })).toHaveAttribute("src", "/b.png");
  });

  it("starts in swipe when initialMode is heatmap but no diff is available", () => {
    render(<DiffCompareModal title="t" baselineSrc="/a.png" currentSrc="/b.png" onClose={vi.fn()} initialMode="heatmap" />);
    expect(screen.getByRole("tab", { name: "슬라이더 커튼 (Swipe)" })).toHaveAttribute("aria-selected", "true");
  });
});

// ---------------------------------------------------------------------------
// Workspace header pill + project-switch guard
// ---------------------------------------------------------------------------
describe("projectSwitchWarning", () => {
  it("returns null when idle and lists each in-progress activity on its own line", () => {
    expect(projectSwitchWarning(false, false)).toBeNull();
    const both = projectSwitchWarning(true, true)!;
    expect(both.split("\n")).toEqual([
      "프로젝트를 전환할까요?",
      "· 진행 중인 매크로 녹화는 전환 후 이 화면에서 중지·저장할 수 없습니다.",
      "· 배치 실행은 중단되지 않고 계속되며, 상단 진행 표시로 확인할 수 있습니다.",
    ]);
    expect(projectSwitchWarning(true, false)!.split("\n")).toHaveLength(2);
    expect(projectSwitchWarning(false, true)!).toContain("배치 실행은 중단되지 않고");
  });
});

describe("Workspace live job pill and project-switch guard", () => {
  const alpha: Project = { id: PROJECT_ID, slug: "alpha", name: "Alpha", description: null, ...AUDIT };
  const beta: Project = { id: "22222222-2222-4222-8222-222222222222", slug: "beta", name: "Beta", description: null, ...AUDIT };

  beforeEach(() => {
    window.localStorage.clear();
    vi.spyOn(api, "list").mockImplementation((async (resource: string) => (
      resource === "projects" ? { items: [alpha, beta], total: 2, limit: 100, offset: 0 } : { items: [], total: 0, limit: 100, offset: 0 }
    )) as never);
    vi.spyOn(api, "getSystemDiagnostics").mockRejectedValue(new Error("offline"));
  });
  afterEach(() => { window.localStorage.clear(); });

  async function renderLive() {
    window.location.hash = `#/live?project=${alpha.id}`;
    render(<Workspace />);
    await screen.findByTestId("live-stub");
  }
  const projectSelect = () => screen.getByRole("combobox", { name: "프로젝트" });

  it("shows a clickable header pill for the active batch, keeps it current in the background and clears it when finished", async () => {
    const sse = mockSse();
    stubHooks.job = job({ job_id: "job-ws", status: "RUNNING", completed_scenarios: 1, current_scenario: "b.yaml" });
    await renderLive();
    expect(screen.queryByRole("button", { name: /라이브 QA에서 보기/ })).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "stub: start batch" }));
    const pill = screen.getByRole("button", { name: "배치 실행 중 · 1/2 · 50% — 라이브 QA에서 보기" });
    expect(pill).toHaveAttribute("title", "현재 b.yaml");
    // The Live view owns the job while mounted: no background watcher subscription.
    expect(sse.spy).not.toHaveBeenCalled();

    act(() => {
      window.location.hash = `#/dashboard?project=${alpha.id}`;
      window.dispatchEvent(new HashChangeEvent("hashchange"));
    });
    expect(await screen.findByRole("heading", { level: 1, name: "홈" })).toBeInTheDocument();
    await waitFor(() => expect(sse.spy).toHaveBeenCalledWith("job-ws", SLUG, expect.anything()));

    sse.emit({ type: "scenario_finished", data: { job_id: "job-ws", scenario_index: 1, completed_scenarios: 2, total_scenarios: 3, result: { scenario_filename: "b.yaml", run_id: "r", status: "PASSED", headline: null, error: null } } });
    const updated = await screen.findByRole("button", { name: /배치 실행 중 · 2\/3 · 67%/ });

    fireEvent.click(updated);
    expect(await screen.findByRole("heading", { level: 1, name: "라이브 QA" })).toBeInTheDocument();
    expect(window.location.hash).toBe(`#/live?project=${alpha.id}`);
    await screen.findByTestId("live-stub");
    await waitFor(() => expect(sse.subscriptions[0]!.teardown).toHaveBeenCalled());

    // Back in the background, job_finished clears the pill.
    act(() => {
      window.location.hash = `#/dashboard?project=${alpha.id}`;
      window.dispatchEvent(new HashChangeEvent("hashchange"));
    });
    await waitFor(() => expect(sse.subscriptions).toHaveLength(2));
    sse.emit({ type: "job_finished", data: job({ job_id: "job-ws", status: "SUCCEEDED", completed_scenarios: 3, total_scenarios: 3 }) });
    await waitFor(() => expect(screen.queryByRole("button", { name: /라이브 QA에서 보기/ })).not.toBeInTheDocument());
  });

  it("switches projects without confirmation when nothing is running", async () => {
    const confirm = vi.spyOn(window, "confirm");
    await renderLive();
    fireEvent.change(projectSelect(), { target: { value: beta.id } });
    expect(confirm).not.toHaveBeenCalled();
    await waitFor(() => expect(window.location.hash).toContain(beta.id));
  });

  it("asks window.confirm before switching projects while recording / batch is active and honours cancel", async () => {
    mockSse();
    stubHooks.job = job({ job_id: "job-ws", status: "RUNNING" });
    const confirm = vi.spyOn(window, "confirm").mockReturnValueOnce(false).mockReturnValueOnce(true);
    await renderLive();
    fireEvent.click(screen.getByRole("button", { name: "stub: start recording" }));
    fireEvent.click(screen.getByRole("button", { name: "stub: start batch" }));

    fireEvent.change(projectSelect(), { target: { value: beta.id } });
    expect(confirm).toHaveBeenCalledTimes(1);
    expect(confirm).toHaveBeenLastCalledWith(projectSwitchWarning(true, true));
    expect(projectSelect()).toHaveValue(alpha.id);
    expect(window.location.hash).toBe(`#/live?project=${alpha.id}`);
    expect(screen.getByTestId("live-stub")).toBeInTheDocument();

    fireEvent.change(projectSelect(), { target: { value: beta.id } });
    expect(confirm).toHaveBeenCalledTimes(2);
    await waitFor(() => expect(window.location.hash).toContain(beta.id));
    expect(window.localStorage.getItem("qa_visual_last_project_id")).toBe(beta.id);
  });

  it("recovers an active batch job via api.listQaJobs on mount (F5 reload)", async () => {
    const sse = mockSse();
    const listSpy = vi.spyOn(api, "listQaJobs").mockResolvedValue({
      items: [job({ job_id: "job-recovered", status: "RUNNING", completed_scenarios: 1, total_scenarios: 3, current_scenario: "b.yaml" })],
      active_serials: ["emulator-5554"],
    });
    window.location.hash = `#/dashboard?project=${alpha.id}`;
    vi.spyOn(api, "list").mockImplementation((async (kind: string) => {
      if (kind === "projects") return { items: [alpha, beta], total: 2, limit: 100, offset: 0 };
      return { items: [], total: 0, limit: 100, offset: 0 };
    }) as typeof api.list);
    render(<Workspace />);
    await waitFor(() => expect(listSpy).toHaveBeenCalledWith(expect.any(AbortSignal), SLUG));
    expect(await screen.findByRole("button", { name: /배치 실행 중 · 1\/3 · 33% — 라이브 QA에서 보기/ })).toBeInTheDocument();
    await waitFor(() => expect(sse.spy).toHaveBeenCalledWith("job-recovered", SLUG, expect.anything()));
  });

  it("BatchJobPanel adopts a recovered resumeJob that arrives asynchronously after mount (#/live F5)", async () => {
    const sse = mockSse();
    const onActiveJobChange = vi.fn();
    const baseProps: BatchJobPanelProps = {
      scenarios: [scenario("a.yaml"), scenario("b.yaml")],
      selectedSerial: "emulator-5554",
      platform: "android",
      packageName: "",
      ocrLanguage: "ko",
      projectSlug: SLUG,
      resumeJob: null,
      onActiveJobChange,
      onJobFinished: vi.fn(),
      onRunSelect: vi.fn(),
    };
    const { rerender } = render(<BatchJobPanel {...baseProps} />);
    expect(sse.spy).not.toHaveBeenCalled();

    const recovered = job({ job_id: "job-live-f5", status: "RUNNING", completed_scenarios: 1, total_scenarios: 2, current_scenario: "b.yaml" });
    rerender(<BatchJobPanel {...baseProps} resumeJob={recovered} />);

    await waitFor(() => expect(sse.spy).toHaveBeenCalledWith("job-live-f5", SLUG, expect.anything()));
    expect(screen.getByText("시나리오 1 / 2")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "중지" })).toBeEnabled();
  });
});
