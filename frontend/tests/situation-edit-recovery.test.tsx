// @vitest-environment jsdom
import { useState } from "react";
import { act, cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { Strings } from "../components/strings";
import { api, ApiError } from "../lib/api";
import { initialNavigation } from "../lib/navigation";
import type { ExpectedStrings, StringEntry } from "../lib/types";

const state = { ...initialNavigation, view: "strings" as const, project: "project", build: "build", locale: "locale", situation: "situation" };
const options = {
  build_id: [{ id: "build", label: "Build" }], locale_id: [{ id: "locale", label: "한국어" }],
  situation_id: [{ id: "situation", label: "현재 상황" }],
};
const original: ExpectedStrings = {
  project_id: "project", build_id: "build", locale_id: "locale", situation_id: "situation", catalog_mode: "current",
  total: 3, missing_count: 1, items: [
    { string_key_id: "key-a", string_id: "existing_key", position: 0, entry_id: "entry-a", text: "기존 번역 A", translation_status: "present" },
    { string_key_id: "key-b", string_id: "other_key", position: 1, entry_id: "entry-b", text: "原文 B", translation_status: "present" },
    { string_key_id: "key-c", string_id: "missing_key", position: 2, entry_id: null, text: null, translation_status: "missing" },
  ],
};

describe("Situation translation edit recovery through Strings", () => {
  it.each(["patch", "create"] as const)("keeps the %s editor across pending row switches, definitive rejection and explicit retry", async mode => {
    const user = userEvent.setup();
    const key = mode === "patch" ? "existing_key" : "missing_key";
    const entryId = mode === "patch" ? "entry-a" : "entry-new";
    const draft = "  e\u0301 한글 😀\nשלום\t終  ";
    const changed = vi.fn();
    let current: ExpectedStrings = { ...original, items: original.items.map(item => ({ ...item })) };
    const saved: StringEntry = {
      id: entryId, project_id: "project", build_id: "build", locale_id: "locale",
      string_key_id: mode === "patch" ? "key-a" : "key-c", string_id: key, text: draft,
      created_at: "2026-10-31T00:00:00Z", updated_at: "2026-10-31T00:00:00Z",
    };
    let rejectPending!: (reason: unknown) => void;
    const pending = new Promise<StringEntry>((_, reject) => { rejectPending = reject; });
    const rejection = new ApiError(422, "VALIDATION_ERROR", "번역 저장 검증 실패", [{ field: "body.text", reason: "입력을 확인하세요" }], "situation-request");
    const mutate = vi.fn<() => Promise<StringEntry>>()
      .mockImplementationOnce(() => pending)
      .mockImplementationOnce(async () => {
        current = { ...current, missing_count: mode === "create" ? 0 : 1, items: current.items.map(item =>
          item.string_id === key ? { ...item, entry_id: entryId, text: draft, translation_status: "present" } : item) };
        return saved;
      });
    const expected = vi.spyOn(api, "expected").mockImplementation(async () => ({ ...current, items: current.items.map(item => ({ ...item })) }));
    const patch = vi.spyOn(api, "patch").mockImplementation(() => mutate() as never);
    const create = vi.spyOn(api, "create").mockImplementation(() => mutate() as never);
    const mapping = vi.spyOn(api, "mapping").mockRejectedValue(new Error("Unexpected mapping read"));
    const setMapping = vi.spyOn(api, "setMapping").mockRejectedValue(new Error("Unexpected mapping write"));
    const list = vi.spyOn(api, "list").mockRejectedValue(new Error("Unexpected Catalog path"));
    const remove = vi.spyOn(api, "remove").mockRejectedValue(new Error("Unexpected delete"));
    const fetcher = vi.fn<typeof fetch>().mockRejectedValue(new Error("Unexpected real fetch"));
    function Harness() {
      const [revision, setRevision] = useState(0);
      return <Strings state={state} options={options} revision={revision} changed={() => { changed(); setRevision(value => value + 1); }} />;
    }
    let view: ReturnType<typeof render> | undefined;
    try {
      vi.stubGlobal("fetch", fetcher);
      view = render(<Harness />);
      const targetRow = await screen.findByRole("row", { name: new RegExp(key) });
      await user.click(within(targetRow).getByRole("button", { name: mode === "patch" ? "수정" : "번역 등록" }));
      fireEvent.change(screen.getByLabelText("Text"), { target: { value: draft } });
      await user.click(screen.getByRole("button", { name: /^저장$/ }));
      await waitFor(() => expect(mutate).toHaveBeenCalledTimes(1));

      const editOther = within(screen.getByRole("row", { name: /other_key/ })).getByRole("button", { name: "수정" });
      const registerMissing = within(screen.getByRole("row", { name: /missing_key/ })).getByRole("button", { name: "번역 등록" });
      for (const button of screen.getAllByRole("button", { name: /^(수정|번역 등록)$/ })) expect(button).toBeDisabled();
      await user.click(editOther); await user.click(registerMissing);
      expect(screen.getByRole("form", { name: mode === "patch" ? "항목 수정" : "항목 생성" })).toBeVisible();
      expect(screen.getByLabelText(mode === "patch" ? "String ID (변경 불가)" : "String ID")).toHaveValue(key);
      expect(screen.getByLabelText("Text")).toHaveValue(draft);
      expect(expected).toHaveBeenCalledTimes(1);

      await act(async () => { rejectPending(rejection); await Promise.resolve(); });
      expect(await screen.findByRole("alert")).toHaveTextContent("번역 저장 검증 실패");
      expect(screen.getByRole("alert")).toHaveTextContent("situation-request");
      expect(screen.getByLabelText("Text")).toHaveValue(draft);
      expect(screen.getByLabelText("Text")).toHaveAttribute("aria-invalid", "true");
      expect(screen.getByLabelText("Text")).not.toBeDisabled();
      expect(editOther).not.toBeDisabled(); expect(registerMissing).not.toBeDisabled();
      expect(changed).not.toHaveBeenCalled();
      expect(expected).toHaveBeenCalledTimes(1);
      await act(async () => { await Promise.resolve(); });
      expect(mutate).toHaveBeenCalledTimes(1);

      await user.click(screen.getByRole("button", { name: /^저장$/ }));
      await waitFor(() => expect(changed).toHaveBeenCalledTimes(1));
      await waitFor(() => expect(expected).toHaveBeenCalledTimes(2));
      const refreshed = await screen.findByRole("row", { name: new RegExp(key) });
      expect(refreshed.textContent).toContain(draft);
      expect(screen.queryByRole("form")).not.toBeInTheDocument();
      expect(within(screen.getByRole("table")).getAllByRole("row").slice(1).map(row => row.querySelector("td code")?.textContent))
        .toEqual(["existing_key", "other_key", "missing_key"]);
      expect(screen.getByRole("row", { name: /other_key/ }).textContent).toContain("原文 B");
      expect(screen.getByText(/현재 카탈로그/)).toHaveTextContent(`번역 누락 ${mode === "create" ? 0 : 1}개`);
      expect(expected).toHaveBeenLastCalledWith("project", "situation", "build", "locale", expect.any(AbortSignal));
      if (mode === "patch") {
        expect(patch.mock.calls).toEqual(Array.from({ length: 2 }, () => ["strings", "project", "entry-a", { text: draft }]));
        expect(create).not.toHaveBeenCalled();
      } else {
        expect(create.mock.calls).toEqual(Array.from({ length: 2 }, () => ["strings", "project", { build_id: "build", locale_id: "locale", string_id: "missing_key", text: draft }]));
        expect(patch).not.toHaveBeenCalled();
      }
      expect(mapping).not.toHaveBeenCalled(); expect(setMapping).not.toHaveBeenCalled();
      expect(list).not.toHaveBeenCalled(); expect(remove).not.toHaveBeenCalled(); expect(fetcher).not.toHaveBeenCalled();
    } finally {
      await act(async () => { rejectPending(rejection); await Promise.resolve(); });
      view?.unmount(); cleanup(); vi.unstubAllGlobals(); vi.restoreAllMocks();
    }
  });
});
