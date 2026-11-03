import { act, cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import { ScreenshotDetail } from "../components/screenshots";
import { api } from "../lib/api";
import { initialNavigation, type Navigation } from "../lib/navigation";
import type { ExpectedStrings, ProfileSummary, Screenshot } from "../lib/types";

const state: Navigation = { ...initialNavigation, view: "detail", project: "p", build: "b", locale: "l", category: "c", situation: "s", id: "synthetic-shot", run: "" };
const screenshot: Screenshot = {
  id: state.id, project_id: "p", build_id: "b", locale_id: "l", category_id: "c", situation_id: "s",
  source: "manual", metadata_version: 1, metadata: {}, original_filename: "synthetic.png",
  uploaded_at: "2026-10-30T00:00:00Z", media_type: "image/png", file_hash: "a".repeat(64),
  width: 10, height: 10, size_bytes: 10, client_upload_id: null,
  content_url: "/api/v1/projects/p/screenshots/synthetic-shot/content",
};
const expectations: ExpectedStrings = {
  project_id: "p", build_id: "b", locale_id: "l", situation_id: "s", catalog_mode: "current", total: 1, missing_count: 0,
  items: [{ string_key_id: "k", string_id: "welcome", position: 0, entry_id: "e", text: "합성 현재 기대 문자열", translation_status: "present" }],
};
const profile: ProfileSummary = {
  profile_id: "synthetic-profile", profile_digest: "d".repeat(64), engine_name: "synthetic", engine_version: "1",
  model_ids: [], language_tags: ["ko"], coordinate_space: "original-raster-v1",
  normalization_version: "norm-v1", matching_version: "match-v1", availability: "AVAILABLE", unavailable_code: null,
};
function deferred<T>() {
  let resolve!: (value: T) => void;
  const promise = new Promise<T>(yes => { resolve = yes; });
  return { promise, resolve };
}

it("recovers from an image error through one manual reload and releases both Blob URLs", async () => {
  const unexpected = vi.fn();
  const trap = (name: string): never => { unexpected(name); throw new Error(`Unexpected API: ${name}`); };
  const blobA = new Blob(["synthetic-a"], { type: "image/png" });
  const blobB = new Blob(["synthetic-b"], { type: "image/png" });
  const pendingB = deferred<Blob>();
  const urlA = "blob:synthetic-image-first", urlB = "blob:synthetic-image-second";
  const createUrl = vi.fn((blob: Blob) => blob === blobA ? urlA : blob === blobB ? urlB : trap("unknown Blob"));
  const revokeUrl = vi.fn();
  const fetchTrap = vi.fn(() => Promise.reject(new Error("Unexpected real fetch")));
  const storage = { getItem: vi.fn(() => null), setItem: vi.fn(), removeItem: vi.fn() };
  try {
    vi.stubGlobal("fetch", fetchTrap);
    vi.stubGlobal("sessionStorage", storage);
    vi.stubGlobal("URL", class extends URL { static createObjectURL = createUrl; static revokeObjectURL = revokeUrl; });
    for (const name of ["list", "create", "patch", "remove", "mapping", "setMapping", "expected", "screenshots",
      "verificationRun", "verificationRunResult", "createVerificationRun", "verificationExpected",
      "ocrSummary", "ocrRegions", "verificationSummary", "verificationItems", "upload"] as const) {
      vi.spyOn(api, name).mockImplementation(() => trap(name));
    }
    const shot = vi.spyOn(api, "screenshot").mockResolvedValue(screenshot);
    const expected = vi.spyOn(api, "screenshotExpected").mockResolvedValue(expectations);
    const profiles = vi.spyOn(api, "ocrProfiles").mockResolvedValue({ items: [profile] });
    const history = vi.spyOn(api, "verificationRuns").mockResolvedValue({ items: [], total: 0, limit: 50, offset: 0 });
    const contentUrl = api.contentUrl(screenshot.content_url);
    let contentCalls = 0;
    const content = vi.spyOn(api, "request").mockImplementation(<T,>(path: string, options?: Parameters<typeof api.request>[1]) => {
      if (path !== contentUrl || options?.binary !== true || !(options.signal instanceof AbortSignal) || options.signal.aborted) trap("unexpected content request");
      contentCalls += 1;
      return (contentCalls === 1 ? Promise.resolve(blobA) : contentCalls === 2 ? pendingB.promise : trap("extra content request")) as Promise<T>;
    });
    const view = render(<ScreenshotDetail state={state} options={{}} />);
    const image = await screen.findByRole("img", { name: screenshot.original_filename });
    const imagePanel = image.closest("section")!;
    const panel = within(imagePanel);
    const expectText = () => expect(screen.getByText(expectations.items[0].text!)).toBeVisible();
    await waitFor(() => {
      expectText();
      expect(screen.getByLabelText("OCR profile")).toHaveValue(profile.profile_id);
      expect(screen.getByText("완료된 실행이 없습니다.")).toBeVisible();
      expect(screen.getByText("요청된 실행이 없습니다.")).toBeVisible();
      expect(history).toHaveBeenCalledTimes(2);
    });
    expect(shot).toHaveBeenCalledTimes(1);
    expect(expected).toHaveBeenCalledTimes(1);
    expect(profiles).toHaveBeenCalledTimes(1);
    expect(history.mock.calls).toEqual([
      [state.project, state.id, { selection: "all", limit: 50, offset: 0 }, expect.any(AbortSignal)],
      [state.project, state.id, { selection: "succeeded", limit: 1, offset: 0 }, expect.any(AbortSignal)],
    ]);
    const baseline = { screenshot: shot.mock.calls.length, expectations: expected.mock.calls.length, profiles: profiles.mock.calls.length, history: history.mock.calls.length };
    const noOtherReload = () => {
      expect(shot).toHaveBeenCalledTimes(baseline.screenshot);
      expect(expected).toHaveBeenCalledTimes(baseline.expectations);
      expect(profiles).toHaveBeenCalledTimes(baseline.profiles);
      expect(history).toHaveBeenCalledTimes(baseline.history);
    };
    expect(image).toHaveAttribute("src", urlA);
    expect(createUrl).toHaveBeenCalledExactlyOnceWith(blobA);
    expect(revokeUrl).not.toHaveBeenCalled();
    expect(content).toHaveBeenCalledTimes(1);

    fireEvent.error(image);
    const alert = await panel.findByRole("alert");
    expect(alert).toHaveTextContent("이미지를 표시할 수 없습니다.");
    expect(content).toHaveBeenCalledTimes(1);
    expectText();
    // Scope to the exact image alert: there can be other reload buttons on Detail.
    fireEvent.click(within(alert).getByRole("button", { name: "다시 불러오기", exact: true }));
    await waitFor(() => {
      expect(content).toHaveBeenCalledTimes(2);
      expect(revokeUrl).toHaveBeenCalledExactlyOnceWith(urlA);
      expect(panel.queryByRole("img")).not.toBeInTheDocument();
      expect(panel.getByRole("status")).toHaveTextContent("불러오는 중");
    });
    expect(panel.getByRole("alert")).toHaveTextContent("이미지를 표시할 수 없습니다.");
    expect(createUrl).toHaveBeenCalledTimes(1);
    expectText(); noOtherReload();

    await act(async () => { pendingB.resolve(blobB); });
    expect(await panel.findByRole("img", { name: screenshot.original_filename })).toHaveAttribute("src", urlB);
    expect(panel.queryByRole("alert")).not.toBeInTheDocument();
    expect(panel.queryByRole("status")).not.toBeInTheDocument();
    expect(createUrl.mock.calls).toEqual([[blobA], [blobB]]);
    expect(revokeUrl.mock.calls).toEqual([[urlA]]);
    expect(content).toHaveBeenCalledTimes(2);
    expectText(); noOtherReload();
    for (const call of content.mock.calls) {
      expect(call).toEqual([contentUrl, { binary: true, signal: expect.any(AbortSignal) }]);
    }
    view.unmount();
    expect(revokeUrl.mock.calls).toEqual([[urlA], [urlB]]);
    expect(content).toHaveBeenCalledTimes(2);
    noOtherReload();
  } finally {
    // Also on assertion failure, unmount before settling the deferred and restoring real functions.
    try {
      cleanup();
      await act(async () => { pendingB.resolve(blobB); });
      expect(unexpected).not.toHaveBeenCalled();
      expect(fetchTrap).not.toHaveBeenCalled();
      expect(storage.setItem).not.toHaveBeenCalled();
      expect(storage.removeItem).not.toHaveBeenCalled();
      expect(api.createVerificationRun).not.toHaveBeenCalled();
      expect(api.upload).not.toHaveBeenCalled();
    } finally {
      vi.restoreAllMocks();
      vi.unstubAllGlobals();
    }
  }
});
