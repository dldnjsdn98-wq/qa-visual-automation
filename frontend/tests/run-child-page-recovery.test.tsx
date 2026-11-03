import { act, cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import { ScreenshotDetail } from "../components/screenshots";
import { api, ApiError } from "../lib/api";
import { initialNavigation, navigationUrl, type Navigation } from "../lib/navigation";
import type { ExpectedItem, ExpectedStrings, OcrSummary, Page, ProfileSummary, Run, Screenshot, VerificationItem, VerificationSummary } from "../lib/types";

const runId = "11111111-1111-4111-8111-111111111111";
const time = "2026-10-30T00:00:00Z";
const state: Navigation = { ...initialNavigation, view: "detail", project: "p", build: "b", locale: "l", category: "c", situation: "s", id: "synthetic-shot", run: runId };
const screenshot: Screenshot = {
  id: state.id, project_id: state.project, build_id: state.build, locale_id: state.locale, category_id: state.category,
  situation_id: state.situation, source: "manual", metadata_version: 1, metadata: {}, original_filename: "synthetic-child-page.png",
  uploaded_at: time, media_type: "image/png", file_hash: "a".repeat(64), width: 10, height: 10, size_bytes: 10,
  client_upload_id: null, content_url: "/api/v1/projects/p/screenshots/synthetic-shot/content",
};
const current: ExpectedStrings = {
  project_id: state.project, build_id: state.build, locale_id: state.locale, situation_id: state.situation,
  catalog_mode: "current", total: 1, missing_count: 0,
  items: [{ string_key_id: "current-key", string_id: "current-only", position: 0, entry_id: "current-entry", text: "현재 카탈로그만의 문자열", translation_status: "present" }],
};
const profile: ProfileSummary = {
  profile_id: "synthetic-profile", profile_digest: "d".repeat(64), engine_name: "synthetic", engine_version: "1", model_ids: [],
  language_tags: ["ko"], coordinate_space: "original-raster-v1", normalization_version: "norm-v1",
  matching_version: "match-v1", availability: "AVAILABLE", unavailable_code: null,
};
const run: Run = {
  id: runId, project_id: state.project, screenshot_id: state.id, client_run_id: "22222222-2222-4222-8222-222222222222",
  protocol_version: 1, profile_id: profile.profile_id, profile_digest: profile.profile_digest, status: "SUCCEEDED", stage: "COMPLETE",
  created_at: time, updated_at: time, started_at: time, completed_at: time, attempt_count: 1, next_attempt_at: null,
  verification_status: "FAIL", error: null,
  snapshot: { version: 1, sha256: "b".repeat(64), captured_at: time, item_count: 51, missing_count: 0,
    locale_code: "ko-KR", ocr_language: "ko", screenshot_file_hash: screenshot.file_hash, width: screenshot.width, height: screenshot.height },
  configuration: { profile_id: profile.profile_id, profile_digest: profile.profile_digest, normalization_version: "norm-v1", matching_version: "match-v1", pass_threshold: 95, review_threshold: 85 },
  ocr_result_id: "synthetic-ocr", verification_result_id: "synthetic-verification",
  links: { self: "", expected: "", ocr: "", regions: "", verification: "", items: "" },
};
const entries: ExpectedItem[] = Array.from({ length: 51 }, (_, position) => ({
  position, string_key_id: "snapshot-key-" + position, string_id: "snapshot-id-" + position,
  entry_id: "snapshot-entry-" + position, expected_text: "과거 스냅샷 " + position, translation_status: "present",
}));
const page0: Page<ExpectedItem> = { items: entries.slice(0, 50), total: 51, offset: 0, limit: 50 };
const page50: Page<ExpectedItem> = { items: entries.slice(50), total: 51, offset: 50, limit: 50 };
const ocr: OcrSummary = {
  id: "synthetic-ocr", run_id: runId, project_id: state.project, screenshot_id: state.id, coordinate_space: "original-raster-v1",
  width: 10, height: 10, region_count: 0, no_text: true, profile_id: profile.profile_id, profile_digest: profile.profile_digest,
  engine_name: "synthetic", engine_version: "1", ocr_language: "ko", runtime_manifest: {},
  preprocessing: { exif_policy: "ignored-v1", exif_orientation: null, pixel_sha256: "e".repeat(64), steps: [],
    original_to_inference_matrix3x3: [[1, 0, 0], [0, 1, 0], [0, 0, 1]] },
  output_sha256: "f".repeat(64), created_at: time,
};
const verification: VerificationSummary = {
  id: "synthetic-verification", run_id: runId, project_id: state.project, screenshot_id: state.id, ocr_result_id: ocr.id,
  snapshot_sha256: run.snapshot.sha256, configuration_sha256: "c".repeat(64), matching_version: "match-v1", normalization_version: "norm-v1",
  verification_status: "FAIL", evaluation_reason: "EVALUATED", incomplete: false, total_count: 51, evaluated_count: 51,
  unverified_count: 0, pass_count: 0, review_count: 0, fail_count: 51, unmatched_region_count: 0, pass_threshold: 95, review_threshold: 85, created_at: time,
};
const items: VerificationItem[] = entries.slice(0, 50).map(entry => ({
  expected_position: entry.position, string_key_id: entry.string_key_id, string_id: entry.string_id, entry_id: entry.entry_id,
  expected_text: entry.expected_text, normalized_expected: entry.expected_text, translation_status: "present", region_index: null,
  observed_text: null, normalized_observed: null, match_method: "NONE", match_score: 0, score_numerator: 0, score_denominator: 1,
  verification_status: "FAIL", reason: "NO_MATCH",
}));

it("retains screenshot/current catalog/selected run when a child page errors and retries only that same page", async () => {
  const unexpected = vi.fn();
  const trap = (name: string): never => { unexpected(name); throw new Error("Unexpected API: " + name); };
  const fetchTrap = vi.fn().mockRejectedValue(new Error("Unexpected real fetch"));
  const storage = { getItem: vi.fn(() => null), setItem: vi.fn(), removeItem: vi.fn() };
  const createUrl = vi.fn(() => "blob:synthetic-child-page-image"), revokeUrl = vi.fn();
  try {
    vi.stubGlobal("fetch", fetchTrap); vi.stubGlobal("sessionStorage", storage);
    vi.stubGlobal("URL", class extends URL { static createObjectURL = createUrl; static revokeObjectURL = revokeUrl; });
    for (const name of ["list", "create", "patch", "remove", "mapping", "setMapping", "expected", "screenshots", "verificationRun", "createVerificationRun", "upload"] as const) {
      vi.spyOn(api, name).mockImplementation(() => trap(name));
    }
    const shot = vi.spyOn(api, "screenshot").mockResolvedValue(screenshot);
    const catalog = vi.spyOn(api, "screenshotExpected").mockResolvedValue(current);
    const profiles = vi.spyOn(api, "ocrProfiles").mockResolvedValue({ items: [profile] });
    const history = vi.spyOn(api, "verificationRuns").mockImplementation(async (_project, _screenshot, query) => ({
      items: [], total: 0, limit: query?.limit ?? 50, offset: query?.offset ?? 0,
    }));
    const selectedRun = vi.spyOn(api, "verificationRunResult").mockResolvedValue({ run, retryAfter: null });
    const ocrRead = vi.spyOn(api, "ocrSummary").mockResolvedValue(ocr);
    const verificationRead = vi.spyOn(api, "verificationSummary").mockResolvedValue(verification);
    const regions = vi.spyOn(api, "ocrRegions").mockResolvedValue({ items: [], total: 0, limit: 50, offset: 0 });
    const verificationItems = vi.spyOn(api, "verificationItems").mockResolvedValue({ items, total: 51, limit: 50, offset: 0 });
    const content = vi.spyOn(api, "request").mockResolvedValue(new Blob(["synthetic-image"], { type: "image/png" }));
    const childError = new ApiError(503, "SYNTHETIC_CHILD_PAGE_ERROR", "합성 하위 페이지 오류", [], "synthetic-page-request");
    const expectedPage = vi.spyOn(api, "verificationExpected")
      .mockResolvedValueOnce(page0).mockRejectedValueOnce(childError).mockResolvedValueOnce(page50)
      .mockImplementation(() => trap("extra child request"));
    window.history.replaceState(null, "", navigationUrl(state));
    const view = render(<ScreenshotDetail state={state} options={{}} selectedRunId={runId} />);
    const image = await screen.findByRole("img", { name: screenshot.original_filename });
    const selected = within(await screen.findByRole("region", { name: "Selected Run" }));
    const child = within(screen.getByRole("heading", { name: "Run Expected Snapshot" }).closest("section")!);
    const reads = [shot, catalog, profiles, history, selectedRun, ocrRead, verificationRead, regions, verificationItems, content];
    await waitFor(() => {
      reads.forEach(read => expect(read).toHaveBeenCalledTimes(read === history ? 2 : 1));
      expect(child.getAllByRole("row")).toHaveLength(51);
      expect(screen.getByLabelText("OCR profile")).toHaveValue(profile.profile_id);
    });
    expect(history.mock.calls).toEqual([
      [state.project, state.id, { selection: "all", limit: 50, offset: 0 }, expect.any(AbortSignal)],
      [state.project, state.id, { selection: "succeeded", limit: 1, offset: 0 }, expect.any(AbortSignal)],
    ]);
    expect(content).toHaveBeenCalledExactlyOnceWith(api.contentUrl(screenshot.content_url), { binary: true, signal: expect.any(AbortSignal) });
    const baseline = reads.map(read => read.mock.calls.length);
    const hash = window.location.hash;
    const unchanged = () => {
      expect(screen.getByRole("img", { name: screenshot.original_filename })).toBe(image);
      expect(image).toHaveAttribute("src", "blob:synthetic-child-page-image");
      expect(image).toBeVisible();
      expect(screen.getByText(current.items[0].text!)).toBeVisible();
      expect(selected.getByText(runId)).toBeVisible();
      expect(selected.getByText(run.snapshot.sha256)).toBeVisible();
      expect(selected.getByText(screenshot.file_hash)).toBeVisible();
      expect(selected.getByText("SUCCEEDED")).toBeVisible();
      expect(window.location.hash).toBe(hash);
      expect(hash).toContain("run=" + runId);
      reads.forEach((read, index) => expect(read).toHaveBeenCalledTimes(baseline[index]));
      expect(createUrl).toHaveBeenCalledTimes(1); expect(revokeUrl).not.toHaveBeenCalled();
    };
    unchanged();
    expect(expectedPage).toHaveBeenCalledTimes(1);
    fireEvent.click(child.getByRole("button", { name: "다음" }));
    const alert = await child.findByRole("alert");
    expect(alert).toHaveTextContent(childError.message);
    expect(alert).toHaveTextContent(childError.code);
    await act(async () => {});
    expect(expectedPage).toHaveBeenCalledTimes(2);
    unchanged();
    fireEvent.click(within(alert).getByRole("button", { name: /^다시 불러오기$/ }));
    expect(await child.findByText(entries[50].expected_text!)).toBeVisible();
    expect(child.queryByRole("alert")).not.toBeInTheDocument();
    expect(child.getByText("51–51 / 51")).toBeVisible();
    expect(child.getAllByRole("row")).toHaveLength(2);
    expect(expectedPage.mock.calls).toEqual([
      [state.project, state.id, runId, { offset: 0, limit: 50 }, expect.any(AbortSignal)],
      [state.project, state.id, runId, { offset: 50, limit: 50 }, expect.any(AbortSignal)],
      [state.project, state.id, runId, { offset: 50, limit: 50 }, expect.any(AbortSignal)],
    ]);
    unchanged();
    view.unmount();
  } finally {
    try {
      cleanup();
      await act(async () => {});
      expect(unexpected).not.toHaveBeenCalled();
      expect(fetchTrap).not.toHaveBeenCalled();
      expect(api.createVerificationRun).not.toHaveBeenCalled();
      expect(api.upload).not.toHaveBeenCalled();
      expect(storage.setItem).not.toHaveBeenCalled(); expect(storage.removeItem).not.toHaveBeenCalled();
    } finally { vi.restoreAllMocks(); vi.unstubAllGlobals(); }
  }
});
