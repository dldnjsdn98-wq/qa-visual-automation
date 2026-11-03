import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ScreenshotDetail } from "../components/screenshots";
import { api, ApiError } from "../lib/api";
import { initialNavigation, navigationUrl, parseNavigation, type Navigation } from "../lib/navigation";
import type { ExpectedStrings, ProfileSummary, Run, Screenshot } from "../lib/types";

// Synthetic UI evidence only; the parent owns the fixed-source test cycle.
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

function unexpectedResult() {
  return new ApiError(409, "RUN_NOT_SUCCEEDED", "Synthetic run has no successful result");
}

beforeEach(() => {
  // No component request may escape to a real Backend or native OCR runtime.
  vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("Unexpected real fetch")));
  vi.stubGlobal("URL", class extends URL {
    static createObjectURL = vi.fn(() => "blob:synthetic-prototype-image");
    static revokeObjectURL = vi.fn();
  });
  vi.spyOn(Storage.prototype, "getItem").mockReturnValue(null);
  vi.spyOn(Storage.prototype, "setItem").mockImplementation(() => {});
  vi.spyOn(Storage.prototype, "removeItem").mockImplementation(() => {});
  vi.spyOn(crypto, "randomUUID").mockReturnValue(clientRunId);
  window.history.replaceState(null, "", navigationUrl(state));
  vi.spyOn(api, "screenshot").mockResolvedValue(screenshot);
  vi.spyOn(api, "screenshotExpected").mockResolvedValue(expected);
  vi.spyOn(api, "request").mockResolvedValue(new Blob(["synthetic-image"], { type: "image/png" }));
  vi.spyOn(api, "ocrProfiles").mockResolvedValue({ items: [availableProfile] });
  vi.spyOn(api, "verificationRuns").mockResolvedValue({ items: [], total: 0, limit: 50, offset: 0 });
  vi.spyOn(api, "verificationRunResult").mockResolvedValue({ run: pendingRun, retryAfter: "60" });
  vi.spyOn(api, "createVerificationRun").mockResolvedValue({
    run: pendingRun, status: 202, location: null, retryAfter: "60", idempotencyReplayed: false,
  });
  vi.spyOn(api, "verificationExpected").mockResolvedValue({ items: [], total: 0, limit: 50, offset: 0 });
  vi.spyOn(api, "ocrSummary").mockRejectedValue(unexpectedResult());
  vi.spyOn(api, "ocrRegions").mockRejectedValue(unexpectedResult());
  vi.spyOn(api, "verificationSummary").mockRejectedValue(unexpectedResult());
  vi.spyOn(api, "verificationItems").mockRejectedValue(unexpectedResult());
});

afterEach(() => {
  // Unmount before restoring URL mocks so object URLs and polling are cleaned up.
  cleanup();
  try { expect(fetch).not.toHaveBeenCalled(); }
  finally { vi.restoreAllMocks(); vi.unstubAllGlobals(); }
});

async function expectCurrentScreenshotVisible() {
  expect(await screen.findByRole("img", { name: screenshot.original_filename })).toBeVisible();
  expect(screen.getByRole("heading", { name: "Current Expected Strings" })).toBeVisible();
  expect(await screen.findByText(expected.items[0].text!)).toBeVisible();
}

describe("FRONTEND-OCR-001 prototype ScreenshotDetail", () => {
  it.each(["getItem throws", "corrupt JSON"] as const)(
    "preserves the storage-read error and blocks repeated form submissions when %s",
    async failure => {
      if (failure === "getItem throws") {
        vi.mocked(Storage.prototype.getItem).mockImplementation(() => {
          throw new DOMException("Synthetic storage access denied", "SecurityError");
        });
      } else {
        vi.mocked(Storage.prototype.getItem).mockReturnValue("{corrupt-json");
      }
      render(<ScreenshotDetail state={state} options={{}} />);

      const form = screen.getByRole("form", { name: "Create OCR verification run" });
      const errorMessage = "저장된 OCR 요청을 읽지 못했습니다";
      expect(await within(form).findByRole("alert")).toHaveTextContent(errorMessage);
      const profile = screen.getByLabelText("OCR profile");
      expect(await within(profile).findByRole("option", {
        name: `${availableProfile.profile_id} · ${availableProfile.engine_name}`,
      })).toBeInTheDocument();
      expect(Storage.prototype.getItem).toHaveBeenCalledWith(storageKey);

      for (let submission = 0; submission < 2; submission += 1) {
        // Exercise the handler even though the disabled fieldset prevents user submission.
        fireEvent.submit(form);
        expect(within(form).getByRole("alert")).toBeVisible();
        expect(within(form).getByRole("alert")).toHaveTextContent(errorMessage);
        expect(within(form).getByRole("button", { name: "새 OCR 실행" })).toBeDisabled();
        expect(profile).toBeDisabled();
        expect(within(form).queryByRole("button", { name: "요청 중…" })).not.toBeInTheDocument();
        expect(within(form).queryByRole("button", { name: "같은 요청 재시도" })).not.toBeInTheDocument();
        expect(within(form).queryByText(/결과가 확정되지 않은 요청이 저장되어 있습니다/)).not.toBeInTheDocument();
        expect(api.createVerificationRun).not.toHaveBeenCalled();
        expect(Storage.prototype.setItem).not.toHaveBeenCalled();
        expect(Storage.prototype.removeItem).not.toHaveBeenCalled();
      }
      expect(parseNavigation(window.location.hash).run).toBe("");
      await expectCurrentScreenshotVisible();
    },
  );

  it("explains all unavailable profiles while keeping the image and current expectations visible", async () => {
    const unavailableProfiles: ProfileSummary[] = [
      { ...availableProfile, profile_id: "runtime-missing", availability: "UNAVAILABLE", unavailable_code: "RUNTIME_UNAVAILABLE" },
      { ...availableProfile, profile_id: "model-missing", availability: "UNAVAILABLE", unavailable_code: "MODEL_UNAVAILABLE" },
    ];
    vi.mocked(api.ocrProfiles).mockResolvedValue({ items: unavailableProfiles });
    render(<ScreenshotDetail state={state} options={{}} />);

    expect(await screen.findByText(/현재 사용할 수 있는 OCR profile이 없습니다/)).toBeVisible();
    for (const profile of unavailableProfiles) {
      // A disabled option alone is not a visible explanation of readiness.
      const notices = screen.getAllByText(new RegExp(profile.unavailable_code!), { selector: ":not(option)" });
      expect(notices.some(notice => notice.tagName !== "SELECT")).toBe(true);
      for (const notice of notices) expect(notice).toBeVisible();
    }
    expect(screen.getByRole("button", { name: "새 OCR 실행" })).toBeDisabled();
    await expectCurrentScreenshotVisible();
    expect(api.createVerificationRun).not.toHaveBeenCalled();
  });

  it("reports browser persistence failure before making a request and leaves the form usable", async () => {
    vi.mocked(Storage.prototype.setItem).mockImplementation(() => {
      throw new DOMException("Synthetic storage quota exceeded", "QuotaExceededError");
    });
    render(<ScreenshotDetail state={state} options={{}} />);
    await waitFor(() => expect(screen.getByLabelText("OCR profile")).toHaveValue(availableProfile.profile_id));
    fireEvent.click(screen.getByRole("button", { name: "새 OCR 실행" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("요청을 브라우저에 저장하지 못했습니다");
    expect(Storage.prototype.setItem).toHaveBeenCalledWith(storageKey, expect.any(String));
    expect(api.createVerificationRun).not.toHaveBeenCalled();
    expect(screen.getByRole("button", { name: "새 OCR 실행" })).toBeEnabled();
    expect(screen.getByLabelText("OCR profile")).toBeEnabled();
    expect(screen.queryByRole("button", { name: "요청 중…" })).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "같은 요청 재시도" })).not.toBeInTheDocument();
    expect(parseNavigation(window.location.hash).run).toBe("");
    await expectCurrentScreenshotVisible();
  });

  it("selects the returned run in the hash after a successful HTTP 202 creation", async () => {
    render(<ScreenshotDetail state={state} options={{}} />);
    await waitFor(() => expect(screen.getByLabelText("OCR profile")).toHaveValue(availableProfile.profile_id));
    fireEvent.click(screen.getByRole("button", { name: "새 OCR 실행" }));

    await waitFor(() => expect(parseNavigation(window.location.hash)).toEqual({ ...state, run: runId }));
    expect(api.createVerificationRun).toHaveBeenCalledTimes(1);
    expect(api.createVerificationRun).toHaveBeenCalledWith("p", state.id, {
      protocol_version: 1, client_run_id: clientRunId, profile_id: availableProfile.profile_id,
    });
    expect(Storage.prototype.setItem).toHaveBeenCalledWith(storageKey, JSON.stringify({
      protocol_version: 1, client_run_id: clientRunId, profile_id: availableProfile.profile_id,
    }));
    expect(Storage.prototype.removeItem).toHaveBeenCalledWith(storageKey);
    expect(screen.getByRole("button", { name: "새 OCR 실행" })).toBeEnabled();
    expect(screen.queryByRole("button", { name: "같은 요청 재시도" })).not.toBeInTheDocument();
  });

  it("shows a selected failed run's persisted error without success results or inferred quality FAIL", async () => {
    const failedRun: Run = {
      ...pendingRun, status: "FAILED", stage: "OCR", attempt_count: 1,
      completed_at: "2026-10-09T00:01:00Z",
      error: {
        code: "OCR_RUNTIME_FAILED", message: "저장된 합성 OCR 처리 오류", cause_code: "ENGINE_ERROR",
        correlation_id: "33333333-3333-4333-8333-333333333333",
        stage: "OCR", retryable: false, attempt: 1,
      },
    };
    vi.mocked(api.verificationRuns).mockImplementation(async (_project, _screenshot, query) => ({
      items: query?.selection === "succeeded" ? [] : [failedRun],
      total: query?.selection === "succeeded" ? 0 : 1, limit: query?.limit ?? 50, offset: 0,
    }));
    vi.mocked(api.verificationRunResult).mockResolvedValue({ run: failedRun, retryAfter: null });
    const selectedState = { ...state, run: runId };
    window.history.replaceState(null, "", navigationUrl(selectedState));
    render(<ScreenshotDetail state={selectedState} options={{}} selectedRunId={runId} />);

    const selected = within(screen.getByRole("region", { name: "Selected Run" }));
    const error = await selected.findByRole("alert");
    expect(error).toHaveTextContent("Persisted processing error: OCR_RUNTIME_FAILED");
    expect(error).toHaveTextContent(failedRun.error!.message);
    expect(error).toHaveTextContent(failedRun.error!.correlation_id);
    expect(error).toHaveTextContent("attempt 1 · retryable no");
    expect(selected.getByText("FAILED", { exact: true })).toBeVisible();
    expect(selected.getByText(/품질 FAIL로 해석하지 않습니다/)).toBeVisible();
    expect(selected.queryByText("FAIL", { exact: true })).not.toBeInTheDocument();
    for (const name of ["OCR Summary", "Verification Summary", "OCR Regions · Raw Raster Coordinates", "Verification Items"]) {
      expect(screen.queryByRole("heading", { name })).not.toBeInTheDocument();
    }
    expect(api.ocrSummary).not.toHaveBeenCalled();
    expect(api.ocrRegions).not.toHaveBeenCalled();
    expect(api.verificationSummary).not.toHaveBeenCalled();
    expect(api.verificationItems).not.toHaveBeenCalled();
    expect(api.createVerificationRun).not.toHaveBeenCalled();
    await expectCurrentScreenshotVisible();
  });
});
