import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import Workspace, {
  LAST_PROJECT_STORAGE_KEY,
  SHORTCUT_REFRESH_EVENT,
  SIDEBAR_COLLAPSED_STORAGE_KEY,
} from "../components/workspace";
import { appendDismissPopup, NEW_SCENARIO_TEMPLATE, ScenariosView } from "../components/scenarios";
import { StringsIoPanel } from "../components/strings-io-panel";
import { StorageMaintenanceCard } from "../components/storage-maintenance-card";
import { api } from "../lib/api";
import type { Project, ProjectProfile } from "../lib/types";

const sampleProject: Project = {
  id: "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",
  slug: "sample-game",
  name: "Sample Game",
  description: "1-클릭 빠른 시작으로 생성된 샘플 프로젝트",
  created_at: "2026-12-08T00:00:00Z",
  updated_at: "2026-12-08T00:00:00Z",
};

const sampleProfile: ProjectProfile = {
  project_id: sampleProject.id,
  preset: "landscape_game",
  platform: "both",
  android_package: null,
  ios_bundle_id: null,
  app_artifact_path: null,
  default_ocr_language: "ko",
  reference_width: 1920,
  reference_height: 1080,
  expected_orientation: "landscape",
  visual_threshold: 0.98,
  notes: null,
  created_at: "2026-12-08T00:00:00Z",
  updated_at: "2026-12-08T00:00:00Z",
  exists: true,
};

beforeEach(() => {
  window.localStorage.clear();
  window.location.hash = "";
});

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
  window.localStorage.clear();
  window.location.hash = "";
});

describe("M4-4c UI-UX-08 workspace polish", () => {
  it("toggles collapsible sidebar via button and Ctrl+B, persists to localStorage, and keeps all 12 nav link texts intact", async () => {
    vi.spyOn(api, "list").mockResolvedValue({ items: [sampleProject], total: 1, limit: 100, offset: 0 } as never);
    vi.spyOn(api, "listQaJobs").mockResolvedValue({ items: [] } as never);
    window.location.hash = "#/dashboard";
    const { container, unmount } = render(<Workspace />);

    const root = container.querySelector(".workspace")!;
    expect(root).not.toHaveClass("workspace-collapsed");

    const toggleBtn = screen.getByRole("button", { name: /사이드바 접기/ });
    expect(toggleBtn).toHaveAttribute("aria-expanded", "true");
    fireEvent.click(toggleBtn);

    expect(root).toHaveClass("workspace-collapsed");
    expect(window.localStorage.getItem(SIDEBAR_COLLAPSED_STORAGE_KEY)).toBe("1");
    expect(screen.getByRole("button", { name: /사이드바 펼치기/ })).toHaveAttribute("aria-expanded", "false");

    // All 12 navigation links retain exact accessible text even while collapsed.
    const nav = screen.getByRole("navigation", { name: "주 메뉴" });
    expect(within(nav).getAllByRole("link")).toHaveLength(12);
    expect(within(nav).getByRole("link", { name: "라이브 QA" }).textContent).toBe("라이브 QA");

    // Remount restores collapsed state from localStorage.
    unmount();
    const second = render(<Workspace />);
    await waitFor(() => expect(second.container.querySelector(".workspace")).toHaveClass("workspace-collapsed"));

    // Ctrl+B (including Korean IME code KeyB) expands it back.
    fireEvent.keyDown(window, { key: "ㅠ", code: "KeyB", ctrlKey: true });
    await waitFor(() => expect(second.container.querySelector(".workspace")).not.toHaveClass("workspace-collapsed"));
    expect(window.localStorage.getItem(SIDEBAR_COLLAPSED_STORAGE_KEY)).toBeNull();
  });

  it("shows 0-project 1-click sample bootstrap card and provisions project + default catalog + profile", async () => {
    let projectsList: Project[] = [];
    vi.spyOn(api, "list").mockImplementation((async (resource: string) => (
      resource === "projects"
        ? { items: projectsList, total: projectsList.length, limit: 100, offset: 0 }
        : { items: [], total: 0, limit: 100, offset: 0 }
    )) as never);
    vi.spyOn(api, "listQaJobs").mockResolvedValue({ items: [] } as never);
    const createSpy = vi.spyOn(api, "create").mockImplementation((async (resource: string) => {
      if (resource === "projects") {
        projectsList = [sampleProject];
        return sampleProject;
      }
      if (resource === "categories") return { id: "cat-1", project_id: sampleProject.id, slug: "lobby", name: "로비", created_at: "", updated_at: "" };
      return { id: `${resource}-1`, project_id: sampleProject.id, created_at: "", updated_at: "" };
    }) as never);
    const saveProfileSpy = vi.spyOn(api, "saveProjectProfile").mockResolvedValue(sampleProfile);

    window.location.hash = "#/dashboard";
    render(<Workspace />);

    const bootstrapBtn = await screen.findByRole("button", { name: "샘플 프로젝트 1-클릭 생성" });
    fireEvent.click(bootstrapBtn);

    await waitFor(() => expect(saveProfileSpy).toHaveBeenCalledWith(sampleProject.id, expect.objectContaining({ preset: "landscape_game" })));
    expect(createSpy).toHaveBeenCalledWith("projects", "", expect.objectContaining({ slug: "sample-game", name: "Sample Game" }));
    expect(createSpy).toHaveBeenCalledWith("builds", sampleProject.id, expect.objectContaining({ label: "1.0.0" }));
    expect(createSpy).toHaveBeenCalledWith("locales", sampleProject.id, expect.objectContaining({ code: "ko-KR" }));
    expect(createSpy).toHaveBeenCalledWith("categories", sampleProject.id, expect.objectContaining({ slug: "lobby" }));
    expect(createSpy).toHaveBeenCalledWith("situations", sampleProject.id, expect.objectContaining({ category_id: "cat-1", slug: "main" }));

    expect(window.localStorage.getItem(LAST_PROJECT_STORAGE_KEY)).toBe(sampleProject.id);
    expect(await screen.findByText(/샘플 프로젝트 'Sample Game'와 기본 카탈로그/)).toBeInTheDocument();
    await waitFor(() => expect(screen.queryByRole("button", { name: "샘플 프로젝트 1-클릭 생성" })).toBeNull());
  });

  it("dispatches Ctrl+S to save Scenarios and Alt+R to refresh without dropping unsaved YAML drafts", async () => {
    vi.spyOn(api, "list").mockResolvedValue({ items: [sampleProject], total: 1, limit: 100, offset: 0 } as never);
    vi.spyOn(api, "listQaJobs").mockResolvedValue({ items: [] } as never);
    const listScenarios = vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    const saveScenario = vi.spyOn(api, "saveScenario").mockResolvedValue({
      filename: "my-scenario.yaml",
      format: "yaml",
      content: `${NEW_SCENARIO_TEMPLATE}# unsaved draft\n`,
      valid: true,
      error: null,
      parsed_summary: { name: "new_scenario", ambiguity_margin: 0.05, states: 0, steps: 0 },
      updated_at: "2026-12-08T00:00:00Z",
    });

    const refreshHandler = vi.fn();
    window.addEventListener(SHORTCUT_REFRESH_EVENT, refreshHandler);
    try {
      window.location.hash = `#/scenarios?project=${sampleProject.id}`;
      render(<Workspace />);
      const filenameInput = await screen.findByLabelText("파일 이름");
      const textarea = screen.getByLabelText(/시나리오 내용/) as HTMLTextAreaElement;
      const draftContent = `${NEW_SCENARIO_TEMPLATE}# unsaved draft\n`;
      fireEvent.change(textarea, { target: { value: draftContent } });
      await waitFor(() => expect(listScenarios).toHaveBeenCalledTimes(1));

      // Alt+R inside an input is ignored.
      fireEvent.keyDown(filenameInput, { key: "r", altKey: true });
      expect(refreshHandler).not.toHaveBeenCalled();

      // Alt+R on window reloads scenario list in-place while preserving unsaved draft.
      fireEvent.keyDown(window, { key: "r", altKey: true });
      expect(refreshHandler).toHaveBeenCalledTimes(1);
      await waitFor(() => expect(listScenarios).toHaveBeenCalledTimes(2));
      expect((screen.getByLabelText(/시나리오 내용/) as HTMLTextAreaElement).value).toBe(draftContent);

      // Ctrl+S (including Korean IME KeyS) inside the filename input saves the latest draft.
      fireEvent.keyDown(filenameInput, { key: "ㄴ", code: "KeyS", ctrlKey: true });
      await waitFor(() => expect(saveScenario).toHaveBeenCalledWith("my-scenario.yaml", draftContent, undefined, "sample-game"));
      expect(await screen.findByText("my-scenario.yaml 저장 완료")).toBeInTheDocument();
    } finally {
      window.removeEventListener(SHORTCUT_REFRESH_EVENT, refreshHandler);
    }
  });
});

describe("M4-4c Scenarios dismiss_popups quick builder", () => {
  it("appends valid dismiss_popups rules to YAML and JSON scenarios", () => {
    const withOcr = appendDismissPopup(NEW_SCENARIO_TEMPLATE, "yaml", {
      name: "close_notice",
      kind: "ocr",
      value: "닫기",
      threshold: "0.85",
      maxAttempts: "2",
      nx: "",
      ny: "",
    });
    expect(withOcr).toContain("dismiss_popups:");
    expect(withOcr).toContain('name: "close_notice"');
    expect(withOcr).toContain('ocr_text: "닫기"');
    expect(withOcr).toContain("max_attempts: 2");
    expect(withOcr).not.toContain("tap_action:");

    const withTap = appendDismissPopup(withOcr, "yaml", {
      name: "close_ad",
      kind: "template",
      value: "templates/ad_x.png",
      threshold: "0.9",
      maxAttempts: "5", // clamped to 3
      nx: "0.92",
      ny: "0.08",
    });
    expect(withTap).toContain('template_path: "templates/ad_x.png"');
    expect(withTap).toContain("tap_action: {kind: tap, nx: 0.92, ny: 0.08}");
    expect(withTap).toContain("max_attempts: 3");

    const fromEmptyList = appendDismissPopup("name: s\nstates: []\nsteps: []\ndismiss_popups: []\n", "yaml", {
      name: "p1",
      kind: "ocr",
      value: "OK",
      threshold: "0.8",
      maxAttempts: "1",
      nx: "",
      ny: "",
    });
    expect(fromEmptyList).not.toContain("dismiss_popups: []");
    expect(fromEmptyList).toContain('name: "p1"');

    const jsonOut = JSON.parse(appendDismissPopup(JSON.stringify({ name: "s", states: [], steps: [] }), "json", {
      name: "json_popup",
      kind: "ocr",
      value: "확인",
      threshold: "0.85",
      maxAttempts: "2",
      nx: "0.5",
      ny: "0.8",
    })) as { dismiss_popups: Array<Record<string, unknown>> };
    expect(jsonOut.dismiss_popups).toHaveLength(1);
    expect(jsonOut.dismiss_popups[0]).toMatchObject({
      name: "json_popup",
      max_attempts: 2,
      tap_action: { kind: "tap", nx: 0.5, ny: 0.8 },
    });

    expect(() => appendDismissPopup(NEW_SCENARIO_TEMPLATE, "yaml", {
      name: "bad_tap",
      kind: "ocr",
      value: "X",
      threshold: "0.85",
      maxAttempts: "2",
      nx: "1.5",
      ny: "0.5",
    })).toThrow(/0~1/);

    // Half-filled nx/ny must reject instead of silently turning the blank side into 0.
    expect(() => appendDismissPopup(NEW_SCENARIO_TEMPLATE, "yaml", {
      name: "half_nx",
      kind: "ocr",
      value: "X",
      threshold: "0.85",
      maxAttempts: "2",
      nx: "0.5",
      ny: "",
    })).toThrow(/둘 다/);
    expect(() => appendDismissPopup(NEW_SCENARIO_TEMPLATE, "yaml", {
      name: "half_ny",
      kind: "ocr",
      value: "X",
      threshold: "0.85",
      maxAttempts: "2",
      nx: "",
      ny: "0.2",
    })).toThrow(/둘 다/);
  });

  it("adds a dismiss_popups rule via the UI quick form", async () => {
    vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    render(<ScenariosView project={sampleProject} />);
    fireEvent.change(screen.getByLabelText("팝업 규칙 이름"), { target: { value: "close_event" } });
    fireEvent.change(screen.getByLabelText("팝업 감지 값"), { target: { value: "오늘 하루 보지 않기" } });
    fireEvent.click(screen.getByRole("button", { name: "팝업 규칙 추가" }));
    const textarea = screen.getByLabelText(/시나리오 내용/) as HTMLTextAreaElement;
    expect(textarea.value).toContain("dismiss_popups:");
    expect(textarea.value).toContain('name: "close_event"');
    expect(textarea.value).toContain('ocr_text: "오늘 하루 보지 않기"');
  });
});

describe("Wave 3 low-nit hardening checks", () => {
  it("invalidates StringsIoPanel preview when projectId changes and shows candidate project_slug in StorageMaintenanceCard", async () => {
    vi.spyOn(api, "importStrings").mockResolvedValue({
      project_id: "proj-1",
      build_id: "b-1",
      locale_id: "l-1",
      format: "csv",
      dry_run: true,
      applied: false,
      auto_create_keys: true,
      total_rows: 1,
      created_keys_count: 1,
      created_entries_count: 1,
      updated_entries_count: 0,
      unchanged_count: 0,
      error_count: 0,
      truncated: false,
      diffs: [{ row: 2, string_id: "HUD_OK", locale_code: "ko-KR", action: "create_key_and_entry", before_text: null, after_text: "확인", error: null }],
    });

    const opts = {
      project_id: [],
      build_id: [{ id: "b-1", label: "1.0.0" }],
      locale_id: [{ id: "l-1", label: "ko-KR" }],
      category_id: [],
      situation_id: [],
    };
    const { rerender } = render(<StringsIoPanel projectId="proj-1" buildId="b-1" localeId="l-1" options={opts} onImported={vi.fn()} />);
    fireEvent.click(screen.getByRole("button", { name: "CSV / Excel / JSON 가져오기" }));
    const fileInput = screen.getByLabelText(/가져올 파일/);
    fireEvent.change(fileInput, { target: { files: [new File(["string_id,text\nHUD_OK,확인\n"], "s.csv", { type: "text/csv" })] } });
    fireEvent.click(screen.getByRole("button", { name: "미리보기 (dry_run)" }));
    expect(await screen.findByRole("button", { name: /DB에 반영 \(1건\)/ })).toBeInTheDocument();

    // Switching projectId clears stale preview immediately.
    rerender(<StringsIoPanel projectId="proj-2" buildId="b-1" localeId="l-1" options={opts} onImported={vi.fn()} />);
    expect(screen.queryByRole("button", { name: /DB에 반영/ })).toBeNull();

    cleanup();

    vi.spyOn(api, "getStorageSummary").mockResolvedValue({
      total_bytes: 4096,
      categories: [{ key: "qa_runs", label: "QA 실행 결과", bytes: 4096, file_count: 2 }],
      pinned_run_ids: [],
    });
    vi.spyOn(api, "cleanupStorage").mockResolvedValue({
      dry_run: true,
      candidates: [
        { kind: "qa_run", id: "run-1234567890ab", project_slug: "alpha-game", bytes: 2048, created_at: "2026-10-01" },
        { kind: "qa_run", id: "run-9999999999cd", project_slug: null, bytes: 1024, created_at: "2026-10-02" },
      ],
      total_bytes: 3072,
      skipped_pinned: [],
    });
    render(<StorageMaintenanceCard refreshTick={0} />);
    fireEvent.click(await screen.findByRole("button", { name: "정리 대상 미리보기" }));
    expect(await screen.findByText(/\[alpha-game\]/)).toBeInTheDocument();
    expect(screen.getByText(/\[공용\]/)).toBeInTheDocument();
  });
});
