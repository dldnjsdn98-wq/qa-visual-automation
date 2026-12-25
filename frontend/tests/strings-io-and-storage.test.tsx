import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { StorageMaintenanceCard } from "../components/storage-maintenance-card";
import { Strings } from "../components/strings";
import { StringsIoPanel } from "../components/strings-io-panel";
import { api } from "../lib/api";
import type { Options } from "../components/catalog";
import type { Navigation } from "../lib/navigation";
import type { StorageCleanupResponse, StorageSummary, StringImportResult } from "../lib/types";

const PROJECT_ID = "11111111-1111-4111-8111-111111111111";
const BUILD_ID = "22222222-2222-4222-8222-222222222222";
const LOCALE_ID = "33333333-3333-4333-8333-333333333333";
const SITUATION_ID = "44444444-4444-4444-8444-444444444444";

const OPTIONS: Options = {
  project_id: [{ id: PROJECT_ID, label: "Game · game" }],
  build_id: [{ id: BUILD_ID, label: "1.0.0" }],
  locale_id: [{ id: LOCALE_ID, label: "ko-KR · 한국어" }],
  category_id: [],
  situation_id: [{ id: SITUATION_ID, label: "Shop · shop" }],
};

afterEach(() => {
  vi.restoreAllMocks();
});

describe("StringsIoPanel (M4-4b)", () => {
  it("renders CSV/XLSX/JSON export links with active filters and runs dry_run preview -> confirmed DB apply", async () => {
    const dryRunRes: StringImportResult = {
      project_id: PROJECT_ID,
      build_id: BUILD_ID,
      locale_id: LOCALE_ID,
      format: "csv",
      dry_run: true,
      applied: false,
      auto_create_keys: true,
      total_rows: 2,
      created_keys_count: 1,
      created_entries_count: 1,
      updated_entries_count: 1,
      unchanged_count: 0,
      error_count: 0,
      truncated: false,
      diffs: [
        { row: 1, string_id: "ATK_BUFF", locale_code: "ko-KR", action: "update", before_text: "+5% 공격력", after_text: "+10% 공격력", error: null },
        { row: 2, string_id: "NEW_KEY", locale_code: "ko-KR", action: "create_key_and_entry", before_text: null, after_text: "-50 HP", error: null },
      ],
    };
    const applyRes: StringImportResult = { ...dryRunRes, dry_run: false, applied: true };
    const importSpy = vi.spyOn(api, "importStrings").mockResolvedValueOnce(dryRunRes).mockResolvedValueOnce(applyRes);
    const onImported = vi.fn();

    render(<StringsIoPanel projectId={PROJECT_ID} buildId={BUILD_ID} localeId={LOCALE_ID} options={OPTIONS} onImported={onImported} />);

    const csvLink = screen.getByRole("link", { name: "CSV 내보내기" });
    expect(csvLink.getAttribute("href")).toContain(`/api/v1/projects/${PROJECT_ID}/strings/export?format=csv&build_id=${BUILD_ID}&locale_id=${LOCALE_ID}`);
    expect(screen.getByRole("link", { name: "Excel (.xlsx) 내보내기" }).getAttribute("href")).toContain("format=xlsx");
    expect(screen.getByRole("link", { name: "JSON 내보내기" }).getAttribute("href")).toContain("format=json");

    fireEvent.click(screen.getByRole("button", { name: "CSV / Excel / JSON 가져오기" }));
    expect(screen.getByText(/\+10% 공격력/)).toBeInTheDocument();

    const fileInput = screen.getByLabelText("가져올 파일 (.csv, .xlsx, .json)") as HTMLInputElement;
    const csvFile = new File(["string_id,text\nATK_BUFF,+10% 공격력\n"], "strings.csv", { type: "text/csv" });
    fireEvent.change(fileInput, { target: { files: [csvFile] } });

    fireEvent.click(screen.getByRole("button", { name: "미리보기 (dry_run)" }));
    await waitFor(() => expect(importSpy).toHaveBeenCalledTimes(1));
    expect(importSpy.mock.calls[0]![1]).toMatchObject({ build_id: BUILD_ID, auto_create_keys: true, dry_run: true });

    const diffRegion = await screen.findByLabelText("가져오기 변경 미리보기");
    expect(within(diffRegion).getByText("+10% 공격력")).toBeInTheDocument();
    expect(within(diffRegion).getByText("-50 HP")).toBeInTheDocument();

    // Two-step confirmation before writing to DB
    fireEvent.click(screen.getByRole("button", { name: "DB에 반영 (2건)…" }));
    const dialog = screen.getByRole("alertdialog", { name: "문자열 가져오기 최종 확인" });
    fireEvent.click(within(dialog).getByRole("button", { name: "반영 확인" }));

    await waitFor(() => expect(importSpy).toHaveBeenCalledTimes(2));
    expect(importSpy.mock.calls[1]![1]).toMatchObject({ dry_run: false });
    expect(onImported).toHaveBeenCalledTimes(1);
    expect(await screen.findByText(/DB 반영 완료: 신규 키 1개/)).toBeInTheDocument();
  });

  it("clears stale dry_run preview when the parent buildId prop changes (Medium 3)", async () => {
    const OTHER_BUILD = "99999999-9999-4999-8999-999999999999";
    const previewRes: StringImportResult = {
      project_id: PROJECT_ID,
      build_id: BUILD_ID,
      locale_id: LOCALE_ID,
      format: "csv",
      dry_run: true,
      applied: false,
      auto_create_keys: true,
      total_rows: 1,
      created_keys_count: 0,
      created_entries_count: 0,
      updated_entries_count: 1,
      unchanged_count: 0,
      error_count: 0,
      truncated: false,
      diffs: [{ row: 1, string_id: "ATK_BUFF", locale_code: "ko-KR", action: "update", before_text: "+5%", after_text: "+10%", error: null }],
    };
    vi.spyOn(api, "importStrings").mockResolvedValueOnce(previewRes);
    const multiOptions: Options = {
      ...OPTIONS,
      build_id: [
        { id: BUILD_ID, label: "1.0.0" },
        { id: OTHER_BUILD, label: "2.0.0" },
      ],
    };
    const { rerender } = render(<StringsIoPanel projectId={PROJECT_ID} buildId={BUILD_ID} localeId={LOCALE_ID} options={multiOptions} onImported={vi.fn()} />);

    fireEvent.click(screen.getByRole("button", { name: "CSV / Excel / JSON 가져오기" }));
    const fileInput = screen.getByLabelText("가져올 파일 (.csv, .xlsx, .json)") as HTMLInputElement;
    fireEvent.change(fileInput, { target: { files: [new File(["string_id,text\nATK_BUFF,+10%\n"], "s.csv", { type: "text/csv" })] } });
    fireEvent.click(screen.getByRole("button", { name: "미리보기 (dry_run)" }));
    expect(await screen.findByRole("button", { name: "DB에 반영 (1건)…" })).toBeInTheDocument();

    // Parent Build selection changes -> stale preview & apply button must disappear immediately.
    rerender(<StringsIoPanel projectId={PROJECT_ID} buildId={OTHER_BUILD} localeId={LOCALE_ID} options={multiOptions} onImported={vi.fn()} />);
    expect(screen.queryByRole("button", { name: /DB에 반영/ })).not.toBeInTheDocument();
    expect(screen.queryByLabelText("가져오기 변경 미리보기")).not.toBeInTheDocument();
  });
});

describe("Strings Expected key picker (M4-4b)", () => {
  it("searches project string-keys and appends clicked key into Expected String IDs without duplicates", async () => {
    vi.spyOn(api, "mapping").mockResolvedValue({
      project_id: PROJECT_ID,
      build_id: BUILD_ID,
      situation_id: SITUATION_ID,
      items: [{ string_key_id: "k1", string_id: "TITLE_MAIN", position: 0 }],
    });
    vi.spyOn(api, "expected").mockResolvedValue({
      project_id: PROJECT_ID,
      build_id: BUILD_ID,
      locale_id: LOCALE_ID,
      situation_id: SITUATION_ID,
      catalog_mode: "current",
      items: [],
      total: 0,
      missing_count: 0,
    });
    vi.spyOn(api, "list").mockImplementation((async (kind: string) => {
      if (kind === "string-keys") {
        return {
          items: [
            { id: "k1", project_id: PROJECT_ID, string_id: "TITLE_MAIN", description: "Main title", created_at: "", updated_at: "" },
            { id: "k2", project_id: PROJECT_ID, string_id: "SHOP_BUY_BTN", description: "Buy button", created_at: "", updated_at: "" },
          ],
          total: 2,
          limit: 100,
          offset: 0,
        };
      }
      return { items: [], total: 0, limit: 50, offset: 0 };
    }) as typeof api.list);

    const nav: Navigation = { view: "strings", project: PROJECT_ID, build: BUILD_ID, locale: LOCALE_ID, category: "", situation: SITUATION_ID, id: "", run: "" };
    render(<Strings state={nav} options={OPTIONS} revision={0} changed={vi.fn()} />);

    fireEvent.click(screen.getByRole("button", { name: "Expected 설정" }));
    const searchInput = await screen.findByLabelText("등록된 String Key 검색 후 클릭 추가");
    fireEvent.change(searchInput, { target: { value: "SHOP" } });

    const chip = await screen.findByRole("button", { name: /\+ SHOP_BUY_BTN/ });
    fireEvent.click(chip);

    const textarea = screen.getByLabelText("String IDs (순서대로)") as HTMLTextAreaElement;
    expect(textarea.value).toBe("TITLE_MAIN\nSHOP_BUY_BTN");
    expect(screen.getByRole("button", { name: /✓ SHOP_BUY_BTN/ })).toBeDisabled();
  });
});

describe("StorageMaintenanceCard (M4-4b / PLAN-GAP-03)", () => {
  it("renders storage usage breakdown and executes dry_run preview -> confirmed Recycle Bin cleanup", async () => {
    const summary: StorageSummary = {
      project_slug: null,
      total_bytes: 3 * 1024 * 1024,
      categories: [
        { key: "qa_runs", label: "QA runs", bytes: 2 * 1024 * 1024, file_count: 5 },
        { key: "recordings", label: "Recordings", bytes: 512 * 1024, file_count: 2 },
        { key: "screenshots", label: "Screenshots (shared)", bytes: 512 * 1024, file_count: null },
      ],
      pinned_run_ids: ["a".repeat(32)],
      checked_at: "2026-12-08T00:00:00Z",
    };
    const previewRes: StorageCleanupResponse = {
      dry_run: true,
      candidates: [{ kind: "qa_run", id: "b".repeat(32), bytes: 1024 * 1024, created_at: "2026-10-01T00:00:00Z" }],
      total_bytes: 1024 * 1024,
      trashed_count: 0,
      skipped_pinned: ["a".repeat(32)],
      errors: [],
    };
    const runRes: StorageCleanupResponse = { ...previewRes, dry_run: false, trashed_count: 1 };

    const sumSpy = vi.spyOn(api, "getStorageSummary").mockResolvedValue(summary);
    const cleanSpy = vi.spyOn(api, "cleanupStorage").mockResolvedValueOnce(previewRes).mockResolvedValueOnce(runRes);

    render(<StorageMaintenanceCard refreshTick={0} />);

    expect(await screen.findByText("3.0 MB")).toBeInTheDocument();
    expect(screen.getByText(/1개 \(정리 대상에서 항상 제외\)/)).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "정리 대상 미리보기" }));
    await waitFor(() => expect(cleanSpy).toHaveBeenCalledWith({ older_than_days: 30, dry_run: true }));
    expect(await screen.findByText(/정리 대상 1건 \(1\.0 MB\) · 고정 기준선 보존 1건/)).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "선택 대상 1건 휴지통으로 이동…" }));
    const dialog = screen.getByRole("alertdialog", { name: "휴지통 이동 확인" });
    fireEvent.click(within(dialog).getByRole("button", { name: "휴지통 이동 확인" }));

    await waitFor(() => expect(cleanSpy).toHaveBeenCalledWith({ older_than_days: 30, dry_run: false }));
    expect(await screen.findByText(/오래된 QA 실행 1건\(1\.0 MB\)을 OS 휴지통으로 이동했습니다/)).toBeInTheDocument();
    expect(sumSpy).toHaveBeenCalledTimes(2);
  });
});
