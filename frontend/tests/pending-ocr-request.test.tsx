import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ScreenshotDetail } from "../components/screenshots";
import { api, ApiError } from "../lib/api";
import { initialNavigation, navigationUrl, parseNavigation, type Navigation } from "../lib/navigation";
import { parsePendingOcrRequest } from "../lib/pending-ocr-request";
import type { CreateVerificationRun, ExpectedStrings, ProfileSummary, Screenshot } from "../lib/types";

// Synthetic fixtures follow prototype.test.tsx; only the parent executes the fixed-source cycle.
const state: Navigation = {
  ...initialNavigation, view: "detail", project: "p", build: "b", locale: "l",
  category: "c", situation: "s", id: "prototype-shot",
};
const clientRunId = "22222222-2222-4222-8222-222222222222";
const storageKey = `ocr-run-request/${state.project}/${state.id}`;
const availableProfile: ProfileSummary = {
  profile_id: "synthetic-ui-profile", profile_digest: "d".repeat(64),
  engine_name: "synthetic", engine_version: "1", model_ids: [], language_tags: ["ko"],
  coordinate_space: "original-raster-v1", normalization_version: "norm-v1",
  matching_version: "match-v1", availability: "AVAILABLE", unavailable_code: null,
};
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
const baseRequest: CreateVerificationRun = {
  protocol_version: 1, client_run_id: clientRunId, profile_id: availableProfile.profile_id,
};
type InvalidCase = { name: string; raw: string };
const duplicateCases: InvalidCase[] = [
  { name: "distinct UUIDs", raw: '{"protocol_version":1,"client_run_id":"11111111-1111-4111-8111-111111111111","client_run_id":"22222222-2222-4222-8222-222222222222","profile_id":"synthetic-ui-profile"}' },
  { name: "identical UUIDs", raw: '{"protocol_version":1,"client_run_id":"22222222-2222-4222-8222-222222222222","client_run_id":"22222222-2222-4222-8222-222222222222","profile_id":"synthetic-ui-profile"}' },
  { name: "distinct profiles", raw: '{"protocol_version":1,"client_run_id":"22222222-2222-4222-8222-222222222222","profile_id":"old-profile","profile_id":"synthetic-ui-profile"}' },
  { name: "identical profiles", raw: '{"protocol_version":1,"client_run_id":"22222222-2222-4222-8222-222222222222","profile_id":"synthetic-ui-profile","profile_id":"synthetic-ui-profile"}' },
  { name: "escaped UUID key", raw: '{"protocol_version":1,"client_run_id":"22222222-2222-4222-8222-222222222222","\\u0063lient_run_id":"22222222-2222-4222-8222-222222222222","profile_id":"synthetic-ui-profile"}' },
  { name: "escaped profile key first", raw: '{"protocol_version":1,"client_run_id":"22222222-2222-4222-8222-222222222222","\\u0070rofile_id":"old-profile","profile_id":"synthetic-ui-profile"}' },
  { name: "distinct pass thresholds", raw: '{"protocol_version":1,"client_run_id":"22222222-2222-4222-8222-222222222222","profile_id":"synthetic-ui-profile","verification":{"pass_threshold":96,"pass_threshold":97}}' },
  { name: "identical review thresholds", raw: '{"protocol_version":1,"client_run_id":"22222222-2222-4222-8222-222222222222","profile_id":"synthetic-ui-profile","verification":{"review_threshold":84,"review_threshold":84}}' },
  { name: "escaped nested threshold key", raw: '{"protocol_version":1,"client_run_id":"22222222-2222-4222-8222-222222222222","profile_id":"synthetic-ui-profile","verification":{"pass_threshold":96,"\\u0070ass_threshold":97}}' },
  { name: "overwritten verification object", raw: '{"protocol_version":1,"client_run_id":"22222222-2222-4222-8222-222222222222","profile_id":"synthetic-ui-profile","verification":{"pass_threshold":96},"verification":{}}' },
  { name: "object inside nested arrays", raw: '{"extra":[[{"key":1,"key":1}]]}' },
  { name: "escaped quote key", raw: '{"extra":{"a\\"b":1,"a\\u0022b":1}}' },
  { name: "escaped backslash key", raw: '{"extra":{"a\\\\b":1,"a\\u005cb":1}}' },
];
const invalidValue = (name: string, value: unknown): InvalidCase => ({ name, raw: JSON.stringify(value) });
const invalidCases: InvalidCase[] = [
  { name: "malformed JSON", raw: "{corrupt-json" },
  { name: "empty JSON input", raw: "" },
  ...[null, true, false, 1, "saved-request", [], [baseRequest]].map(value =>
    invalidValue(`non-object ${JSON.stringify(value)}`, value)),
  invalidValue("empty object", {}),
  invalidValue("missing protocol", { client_run_id: clientRunId, profile_id: baseRequest.profile_id }),
  invalidValue("missing UUID", { protocol_version: 1, profile_id: baseRequest.profile_id }),
  invalidValue("missing profile", { protocol_version: 1, client_run_id: clientRunId }),
  ...[2, "1", true, null].map(value => invalidValue(`protocol ${JSON.stringify(value)}`, {
    ...baseRequest, protocol_version: value,
  })),
  ...[null, 42, "not-a-uuid", "22222222-2222-1222-8222-222222222222",
    "22222222-2222-4222-7222-222222222222", `${clientRunId}\n`].map(value =>
    invalidValue(`UUID ${JSON.stringify(value)}`, { ...baseRequest, client_run_id: value })),
  // backend/app/schemas/verification.py: 1..128, ^[A-Za-z0-9][A-Za-z0-9_.-]*$
  ...[null, 42, "", "-profile", "_profile", ".profile", "profile/name", "profile name",
    "한글", "a".repeat(129), "profile\n", "profile\u0000", "profile\ud800", "profile\udfff"].map(value =>
    invalidValue(`profile ${JSON.stringify(value)}`, { ...baseRequest, profile_id: value })),
  ...[null, [], 95, "thresholds"].map(value => invalidValue(`verification ${JSON.stringify(value)}`, {
    ...baseRequest, verification: value,
  })),
  invalidValue("unknown request property", { ...baseRequest, screenshot_id: state.id }),
  invalidValue("unknown verification property", { ...baseRequest, verification: { threshold: 95 } }),
  invalidValue("null object key", { ...baseRequest, ["extra\u0000"]: true }),
  invalidValue("surrogate object key", { ...baseRequest, ["extra\ud800"]: true }),
  ...(["pass_threshold", "review_threshold"] as const).flatMap(field =>
    [null, true, "90", -0.01, 100.01, 90.001].map(value => invalidValue(
      `${field} ${JSON.stringify(value)}`, { ...baseRequest, verification: { [field]: value } },
    ))),
  // JSON.stringify would turn Infinity into null; test JSON numeric overflow directly.
  { name: "nonfinite pass", raw: JSON.stringify(baseRequest).replace(/}$/, ',"verification":{"pass_threshold":1e309}}') },
  { name: "nonfinite review", raw: JSON.stringify(baseRequest).replace(/}$/, ',"verification":{"review_threshold":-1e309}}') },
  invalidValue("equal thresholds", { ...baseRequest, verification: { pass_threshold: 85, review_threshold: 85 } }),
  invalidValue("reversed thresholds", { ...baseRequest, verification: { pass_threshold: 85, review_threshold: 95 } }),
  invalidValue("pass equal to default review", { ...baseRequest, verification: { pass_threshold: 85 } }),
  invalidValue("review equal to default pass", { ...baseRequest, verification: { review_threshold: 95 } }),
];
const validCases: { name: string; request: CreateVerificationRun }[] = [
  { name: "omitted verification preserves omission", request: baseRequest },
  { name: "empty verification preserves empty object", request: { ...baseRequest, verification: {} } },
  { name: "explicit decimal thresholds", request: { ...baseRequest, verification: { pass_threshold: 96.25, review_threshold: 84.75 } } },
  { name: "pass alone uses default review for validation", request: { ...baseRequest, verification: { pass_threshold: 85.01 } } },
  { name: "review alone uses default pass for validation", request: { ...baseRequest, verification: { review_threshold: 94.99 } } },
  { name: "inclusive zero and hundred boundaries", request: { ...baseRequest, verification: { pass_threshold: 100, review_threshold: 0 } } },
  { name: "decimal arithmetic does not reject 0.29", request: { ...baseRequest, verification: { pass_threshold: 0.29, review_threshold: 0.28 } } },
  { name: "one-character profile", request: { ...baseRequest, profile_id: "0" } },
  { name: "profile punctuation and ASCII case", request: { ...baseRequest, profile_id: "A0_profile.v1-retired" } },
  { name: "maximum profile length", request: { ...baseRequest, profile_id: "a".repeat(128) } },
];

beforeEach(() => {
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
  vi.spyOn(api, "createVerificationRun").mockRejectedValue(
    new ApiError(503, "SYNTHETIC_UNAVAILABLE", "합성 서버 응답: 요청 결과가 아직 확정되지 않았습니다."),
  );
});

afterEach(() => {
  cleanup();
  try { expect(fetch).not.toHaveBeenCalled(); }
  finally { vi.restoreAllMocks(); vi.unstubAllGlobals(); }
});

describe("parsePendingOcrRequest runtime boundary", () => {
  it.each(duplicateCases)("rejects raw duplicate $name before collapsing members", ({ raw }) => {
    expect(() => parsePendingOcrRequest(raw)).toThrow("중복된 JSON 키");
  });

  it.each([
    { raw: '{"protocol_version":1,"client_run_id":"22222222-2222-4222-8222-222222222222","\\u0070rofile_id":"synthetic-ui-profile"}', request: baseRequest },
    { raw: '{"protocol_version":1,"client_run_id":"22222222-2222-4222-8222-222222222222","profile_id":"synthetic-\\u0075i-profile","verification":{"pass_threshold":96}}', request: { ...baseRequest, verification: { pass_threshold: 96 } } },
  ])("accepts unique escaped key/value $raw", ({ raw, request }) => {
    expect(parsePendingOcrRequest(raw)).toStrictEqual(request);
  });

  it.each([
    '{"extra":[{"key":1},{"key":2}]}',
    '{"extra":{"text":"\\\"key\\\":1,{[]},\\\\","key":1},"key":2}',
  ])("keeps object scopes and escaped string structure separate: %s", raw => {
    expect(() => parsePendingOcrRequest(raw)).toThrow("형식이 올바르지 않습니다");
  });

  it.each(invalidCases)("rejects $name", ({ raw }) => {
    expect(() => parsePendingOcrRequest(raw)).toThrow();
    expect(api.createVerificationRun).not.toHaveBeenCalled();
    expect(Storage.prototype.setItem).not.toHaveBeenCalled();
    expect(Storage.prototype.removeItem).not.toHaveBeenCalled();
    expect(crypto.randomUUID).not.toHaveBeenCalled();
  });

  it.each(validCases)("accepts $name without rewriting the payload", ({ request }) => {
    const raw = ` \n${JSON.stringify(request, null, 2)}\n `;
    expect(parsePendingOcrRequest(raw)).toStrictEqual(request);
    expect(Storage.prototype.setItem).not.toHaveBeenCalled();
    expect(Storage.prototype.removeItem).not.toHaveBeenCalled();
    expect(crypto.randomUUID).not.toHaveBeenCalled();
  });
});

describe("saved pending OCR request recovery", () => {
  it.each([
    invalidValue("null", null),
    invalidValue("array", [baseRequest]),
    invalidValue("invalid UUID field", { ...baseRequest, client_run_id: "wrong" }),
    invalidValue("invalid nested threshold", { ...baseRequest, verification: { review_threshold: 99 } }),
    ...duplicateCases.slice(0, 10),
  ])("preserves $name and blocks repeated submissions", async ({ raw }) => {
    const saved = raw;
    vi.mocked(Storage.prototype.getItem).mockImplementation(key => key === storageKey ? saved : null);
    render(<ScreenshotDetail state={state} options={{}} />);
    const form = screen.getByRole("form", { name: "Create OCR verification run" });
    const error = await within(form).findByRole("alert");
    expect(error).toBeVisible();
    expect(error).toHaveTextContent("저장된 OCR 요청을 읽지 못했습니다");
    const profile = screen.getByLabelText("OCR profile");
    await within(profile).findByRole("option", {
      name: `${availableProfile.profile_id} · ${availableProfile.engine_name}`,
    });
    expect(Storage.prototype.getItem).toHaveBeenCalledWith(storageKey);
    for (let submission = 0; submission < 2; submission += 1) {
      fireEvent.submit(form);
      expect(within(form).getByRole("alert")).toBeVisible();
      expect(within(form).getByRole("alert")).toHaveTextContent("저장된 OCR 요청을 읽지 못했습니다");
      expect(within(form).getByRole("button", { name: "새 OCR 실행" })).toBeDisabled();
      expect(profile).toBeDisabled();
      expect(within(form).queryByRole("button", { name: "같은 요청 재시도" })).not.toBeInTheDocument();
      expect(within(form).queryByText(/결과가 확정되지 않은 요청이 저장되어 있습니다/)).not.toBeInTheDocument();
      expect(api.createVerificationRun).not.toHaveBeenCalled();
      expect(Storage.prototype.setItem).not.toHaveBeenCalled();
      expect(Storage.prototype.removeItem).not.toHaveBeenCalled();
      expect(crypto.randomUUID).not.toHaveBeenCalled();
      expect(sessionStorage.getItem(storageKey)).toBe(raw);
    }
    expect(parseNavigation(window.location.hash).run).toBe("");
    expect(await screen.findByRole("img", { name: screenshot.original_filename })).toBeVisible();
    expect(await screen.findByText(expected.items[0].text!)).toBeVisible();
  });

  it.each(["available", "retired"] as const)(
    "recovers the exact %s-profile payload and retries only on explicit action", async availability => {
      const request: CreateVerificationRun = {
        ...baseRequest,
        profile_id: availability === "retired" ? "retired-ui-profile.v1" : availableProfile.profile_id,
        verification: { pass_threshold: 96.25, review_threshold: 84.75 },
      };
      // Whitespace and key order differ from JSON.stringify(request) to detect premature rewrites.
      const raw = ` \n${JSON.stringify({ verification: request.verification, profile_id: request.profile_id,
        client_run_id: request.client_run_id, protocol_version: request.protocol_version }, null, 2)}\n `;
      let saved = raw;
      vi.mocked(Storage.prototype.getItem).mockImplementation(key => key === storageKey ? saved : null);
      vi.mocked(Storage.prototype.setItem).mockImplementation((key, value) => {
        if (key === storageKey) saved = value;
      });
      render(<ScreenshotDetail state={state} options={{}} />);
      const form = screen.getByRole("form", { name: "Create OCR verification run" });
      const retry = await within(form).findByRole("button", { name: "같은 요청 재시도" });
      await waitFor(() => expect(screen.getByLabelText("OCR profile")).toHaveValue(availableProfile.profile_id));
      expect(retry).toBeEnabled();
      expect(within(form).getByText(clientRunId)).toBeVisible();
      expect(within(form).getByRole("button", { name: "새 OCR 실행" })).toBeDisabled();
      if (availability === "retired") {
        expect(screen.queryByRole("option", { name: /retired-ui-profile/ })).not.toBeInTheDocument();
      }
      fireEvent.submit(form);
      expect(api.createVerificationRun).not.toHaveBeenCalled();
      expect(Storage.prototype.setItem).not.toHaveBeenCalled();
      expect(Storage.prototype.removeItem).not.toHaveBeenCalled();
      expect(crypto.randomUUID).not.toHaveBeenCalled();
      expect(sessionStorage.getItem(storageKey)).toBe(raw);

      fireEvent.click(retry);
      expect(await within(form).findByText("합성 서버 응답: 요청 결과가 아직 확정되지 않았습니다.")).toBeVisible();
      await waitFor(() => expect(retry).toBeEnabled());
      expect(api.createVerificationRun).toHaveBeenCalledTimes(1);
      expect(vi.mocked(api.createVerificationRun).mock.calls[0]).toStrictEqual([state.project, state.id, request]);
      expect(Storage.prototype.setItem).not.toHaveBeenCalled();
      expect(saved).toBe(raw);
      expect(Storage.prototype.removeItem).not.toHaveBeenCalled();
      expect(crypto.randomUUID).not.toHaveBeenCalled();
      expect(within(form).getByText(clientRunId)).toBeVisible();
      expect(within(form).getByRole("button", { name: "새 OCR 실행" })).toBeDisabled();
      expect(parseNavigation(window.location.hash).run).toBe("");
    },
  );
});
