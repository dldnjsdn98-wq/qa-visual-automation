import { act, cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ScreenshotDetail } from "../components/screenshots";
import { api, ApiError } from "../lib/api";
import { initialNavigation, navigationUrl, type Navigation } from "../lib/navigation";
import type { ExpectedStrings, ProfileSummary, Run, RunReadResult, Screenshot } from "../lib/types";

// Synthetic fixtures reused from the accepted prototype test; no real API traffic.
const state: Navigation = {
  ...initialNavigation, view: "detail", project: "p", build: "b", locale: "l",
  category: "c", situation: "s", id: "prototype-shot",
};
const runId = "11111111-1111-4111-8111-111111111111";
const clientRunId = "22222222-2222-4222-8222-222222222222";
const storageKey = `ocr-run-request/${state.project}/${state.id}`;
const screenshot: Screenshot = {
  id: state.id, project_id: "p", build_id: "b", locale_id: "l", category_id: "c",
  situation_id: "s", source: "manual", metadata_version: 1, metadata: {},
  original_filename: "prototype.png", uploaded_at: "2026-10-09T00:00:00Z",
  media_type: "image/png", file_hash: "a".repeat(64), width: 320, height: 180,
  size_bytes: 68, client_upload_id: null,
  content_url: "/api/v1/projects/p/screenshots/prototype-shot/content",
};
const expected: ExpectedStrings = {
  project_id: "p", build_id: "b", locale_id: "l", situation_id: "s",
  catalog_mode: "current", total: 1, missing_count: 0,
  items: [{ string_key_id: "k", string_id: "welcome", position: 0,
    entry_id: "e", text: "초기형 현재 기대 문자열", translation_status: "present" }],
};
const availableProfile: ProfileSummary = {
  profile_id: "synthetic-ui-profile", profile_digest: "d".repeat(64),
  engine_name: "synthetic", engine_version: "1", model_ids: [], language_tags: ["ko"],
  coordinate_space: "original-raster-v1", normalization_version: "norm-v1",
  matching_version: "match-v1", availability: "AVAILABLE", unavailable_code: null,
};
const pendingRun: Run = {
  id: runId, project_id: "p", screenshot_id: state.id, client_run_id: clientRunId,
  protocol_version: 1, profile_id: availableProfile.profile_id,
  profile_digest: availableProfile.profile_digest, status: "PENDING", stage: "QUEUED",
  created_at: "2026-10-09T00:00:00Z", updated_at: "2026-10-09T00:00:00Z",
  started_at: null, completed_at: null, attempt_count: 0, next_attempt_at: null,
  verification_status: null, error: null,
  snapshot: {
    version: 1, sha256: "b".repeat(64), captured_at: "2026-10-09T00:00:00Z",
    item_count: 1, missing_count: 0, locale_code: "ko-KR", ocr_language: "ko",
    screenshot_file_hash: screenshot.file_hash, width: screenshot.width, height: screenshot.height,
  },
  configuration: {
    profile_id: availableProfile.profile_id, profile_digest: availableProfile.profile_digest,
    normalization_version: "norm-v1", matching_version: "match-v1",
    pass_threshold: 95, review_threshold: 85,
  },
  ocr_result_id: null, verification_result_id: null,
  links: { self: "", expected: "", ocr: "", regions: "", verification: "", items: "" },
};

const failure = (retryAfter: string | null) => new ApiError(503, "SYNTHETIC", "Synthetic polling error", [], null, retryAfter);

beforeEach(() => {
  vi.useFakeTimers();
  vi.spyOn(document, "visibilityState", "get").mockReturnValue("visible");
  vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("Unexpected real fetch")));
  vi.stubGlobal("URL", class extends URL {
    static createObjectURL = vi.fn(() => "blob:synthetic-poll");
    static revokeObjectURL = vi.fn();
  });
  vi.spyOn(Storage.prototype, "getItem").mockReturnValue(null);
  vi.spyOn(api, "screenshot").mockResolvedValue(screenshot);
  vi.spyOn(api, "screenshotExpected").mockResolvedValue(expected);
  vi.spyOn(api, "request").mockResolvedValue(new Blob(["synthetic-image"]));
  vi.spyOn(api, "ocrProfiles").mockResolvedValue({ items: [availableProfile] });
  vi.spyOn(api, "verificationRuns").mockResolvedValue({ items: [], total: 0, limit: 50, offset: 0 });
  vi.spyOn(api, "verificationExpected").mockResolvedValue({ items: [], total: 0, limit: 50, offset: 0 });
  vi.spyOn(api, "verificationRunResult").mockResolvedValue({ run: pendingRun, retryAfter: null });
  vi.spyOn(api, "createVerificationRun").mockRejectedValue(new Error("Unexpected POST"));
  vi.spyOn(api, "ocrSummary").mockRejectedValue(new ApiError(409, "SYNTHETIC", "No synthetic result"));
  vi.spyOn(api, "ocrRegions").mockResolvedValue({ items: [], total: 0, limit: 50, offset: 0 });
  vi.spyOn(api, "verificationSummary").mockRejectedValue(new ApiError(409, "SYNTHETIC", "No synthetic result"));
  vi.spyOn(api, "verificationItems").mockResolvedValue({ items: [], total: 0, limit: 50, offset: 0 });
  window.history.replaceState(null, "", navigationUrl(state));
});

afterEach(() => {
  cleanup();
  try {
    expect(fetch).not.toHaveBeenCalled();
    expect(api.createVerificationRun).not.toHaveBeenCalled();
  } finally {
    vi.useRealTimers(); vi.restoreAllMocks(); vi.unstubAllGlobals();
  }
});

async function mount() {
  let result!: ReturnType<typeof render>;
  await act(async () => { result = render(<ScreenshotDetail state={state} options={{}} selectedRunId={runId} />); });
  expect(api.verificationRunResult).toHaveBeenCalledTimes(1);
  return result;
}
async function advance(milliseconds: number) {
  await act(async () => { await vi.advanceTimersByTimeAsync(milliseconds); });
}
async function deadline(milliseconds: number, before: number) {
  await advance(milliseconds - 1);
  expect(api.verificationRunResult).toHaveBeenCalledTimes(before);
  await advance(1);
  expect(api.verificationRunResult).toHaveBeenCalledTimes(before + 1);
}

function deferred<T>() {
  let resolve!: (value: T) => void;
  let reject!: (reason: unknown) => void;
  const promise = new Promise<T>((yes, no) => { resolve = yes; reject = no; });
  return { promise, resolve, reject };
}
const newerRun: Run = { ...pendingRun, status: "RUNNING", stage: "OCR", profile_id: "synthetic-current-response", attempt_count: 2 };
const olderRun: Run = { ...pendingRun, profile_id: "synthetic-stale-response" };
const selected = () => within(screen.getByRole("region", { name: "Selected Run" }));
async function visibility(value: "hidden" | "visible") {
  vi.spyOn(document, "visibilityState", "get").mockReturnValue(value);
  await act(async () => { document.dispatchEvent(new Event("visibilitychange")); });
}
async function replacement() {
  const old = deferred<RunReadResult>();
  const fresh = deferred<RunReadResult>();
  vi.mocked(api.verificationRunResult)
    .mockReturnValueOnce(old.promise).mockReturnValueOnce(fresh.promise)
    .mockResolvedValue({ run: newerRun, retryAfter: "5" });
  const view = await mount();
  const oldSignal = vi.mocked(api.verificationRunResult).mock.calls[0][3];
  await visibility("hidden");
  expect(oldSignal?.aborted).toBe(true);
  await visibility("visible");
  expect(api.verificationRunResult).toHaveBeenCalledTimes(2);
  expect(vi.mocked(api.verificationRunResult).mock.calls[1][3]?.aborted).toBe(false);
  return { old, fresh, view };
}

describe("selected run ignores cancelled polling responses", () => {
  it("keeps a replacement success authoritative after old success arrives", async () => {
    const { old, fresh } = await replacement();
    await act(async () => { fresh.resolve({ run: newerRun, retryAfter: "5" }); });
    expect(selected().getByText(newerRun.profile_id)).toBeVisible();
    await act(async () => { old.resolve({ run: olderRun, retryAfter: "1" }); });
    expect(selected().getByText(newerRun.profile_id)).toBeVisible();
    expect(selected().queryByText(olderRun.profile_id)).not.toBeInTheDocument();
  });
  it("does not add a stale-success timer beside the replacement timer", async () => {
    const { old, fresh } = await replacement();
    await act(async () => { fresh.resolve({ run: newerRun, retryAfter: "5" }); });
    await act(async () => { old.resolve({ run: olderRun, retryAfter: "1" }); });
    await deadline(5000, 2);
    await deadline(5000, 3);
  });
  it("keeps a terminal replacement stopped after late old success", async () => {
    const { old, fresh } = await replacement();
    await act(async () => { fresh.resolve({ run: { ...newerRun, status: "FAILED" }, retryAfter: null }); });
    await act(async () => { old.resolve({ run: olderRun, retryAfter: "1" }); });
    expect(selected().getByText("FAILED")).toBeVisible();
    await advance(60000);
    expect(api.verificationRunResult).toHaveBeenCalledTimes(2);
    await visibility("hidden"); await visibility("visible");
    expect(api.verificationRunResult).toHaveBeenCalledTimes(2);
  });
  it("ignores a late failure without replacing state or the current timer", async () => {
    const { old, fresh } = await replacement();
    await act(async () => { fresh.resolve({ run: newerRun, retryAfter: "5" }); });
    await act(async () => { old.reject(new ApiError(503, "STALE", "Synthetic stale error", [], null, "1")); });
    expect(selected().getByText(newerRun.profile_id)).toBeVisible();
    expect(screen.queryByText("Synthetic stale error")).not.toBeInTheDocument();
    await deadline(5000, 2);
  });
  it("does not let stale success clear a replacement error or its backoff", async () => {
    const { old, fresh } = await replacement();
    await act(async () => { fresh.reject(new ApiError(503, "CURRENT", "Synthetic current error")); });
    await act(async () => { old.resolve({ run: olderRun, retryAfter: "1" }); });
    expect(selected().getByText("Synthetic current error")).toBeVisible();
    expect(selected().queryByText(olderRun.profile_id)).not.toBeInTheDocument();
    await deadline(5000, 2);
  });
  it("ignores an aborted success arriving while hidden and fetches again when visible", async () => {
    const old = deferred<RunReadResult>();
    vi.mocked(api.verificationRunResult).mockReturnValueOnce(old.promise);
    await mount();
    await visibility("hidden");
    await act(async () => { old.resolve({ run: { ...olderRun, status: "FAILED" }, retryAfter: null }); });
    expect(selected().queryByText(olderRun.profile_id)).not.toBeInTheDocument();
    await advance(60000);
    expect(api.verificationRunResult).toHaveBeenCalledTimes(1);
    await visibility("visible");
    expect(api.verificationRunResult).toHaveBeenCalledTimes(2);
  });
  it.each(["success", "failure"] as const)("does not restart after unmount and late %s", async outcome => {
    const old = deferred<RunReadResult>();
    vi.mocked(api.verificationRunResult).mockReturnValueOnce(old.promise);
    const view = await mount();
    view.unmount();
    expect(vi.mocked(api.verificationRunResult).mock.calls[0][3]?.aborted).toBe(true);
    await act(async () => {
      if (outcome === "success") old.resolve({ run: olderRun, retryAfter: "1" });
      else old.reject(new ApiError(503, "STALE", "Synthetic late unmount error"));
    });
    await advance(60000);
    expect(api.verificationRunResult).toHaveBeenCalledTimes(1);
  });
});
