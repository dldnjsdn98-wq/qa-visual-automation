import { useState } from "react";
import { act, cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { Catalog } from "../components/catalog";
import { api, ApiError } from "../lib/api";
import type { StringEntry } from "../lib/types";

const first: StringEntry = {
  id: "entry-a", project_id: "project", build_id: "build", locale_id: "locale", string_key_id: "key-a",
  string_id: "first_key", text: "원래 번역 A", created_at: "2026-10-30T00:00:00Z", updated_at: "2026-10-30T00:00:00Z",
};
const second: StringEntry = { ...first, id: "entry-b", string_key_id: "key-b", string_id: "second_key", text: "原文 B" };
const options = { build_id: [{ id: "build", label: "Build" }], locale_id: [{ id: "locale", label: "한국어" }] };

describe("string edit recovery", () => {
  it("keeps the active Unicode draft through pending-save navigation attempts, definite failure and manual retry", async () => {
    const user = userEvent.setup();
    const draft = "  e\u0301 한글 😀\nשלום\t終  ";
    const changed = vi.fn();
    const fetcher = vi.fn<typeof fetch>().mockRejectedValue(new Error("Unexpected real fetch"));
    let persisted = { ...first };
    let rejectFirst!: (reason: unknown) => void;
    const pending = new Promise<StringEntry>((_, reject) => { rejectFirst = reject; });
    const rejected = new ApiError(422, "VALIDATION_ERROR", "서버 검증 실패", [{ field: "body.text", reason: "번역 내용을 확인하세요" }], "request-a");
    const list = vi.spyOn(api, "list").mockImplementation(async () => ({ items: [persisted, { ...second }], total: 2, limit: 50, offset: 0 }) as never);
    const patch = vi.spyOn(api, "patch")
      .mockImplementationOnce(() => pending as never)
      .mockImplementationOnce(async () => { persisted = { ...first, text: draft }; return persisted as never; });
    const create = vi.spyOn(api, "create").mockRejectedValue(new Error("Unexpected create"));
    const remove = vi.spyOn(api, "remove").mockRejectedValue(new Error("Unexpected delete"));
    function Harness() {
      const [revision, setRevision] = useState(0);
      return <Catalog kind="strings" project="project" options={options} query={{ build_id: "build", locale_id: "locale" }} revision={revision} onChanged={() => { changed(); setRevision(value => value + 1); }} />;
    }
    let view: ReturnType<typeof render> | undefined;
    try {
      vi.stubGlobal("fetch", fetcher);
      view = render(<Harness />);
      const rowA = await screen.findByRole("row", { name: /first_key/ });
      const editB = within(screen.getByRole("row", { name: /second_key/ })).getByRole("button", { name: "수정" });
      const createButton = screen.getByRole("button", { name: "새 항목" });
      await user.click(within(rowA).getByRole("button", { name: "수정" }));
      fireEvent.change(screen.getByLabelText("Text"), { target: { value: draft } });
      await user.click(screen.getByRole("button", { name: /^저장$/ }));
      await waitFor(() => expect(patch).toHaveBeenCalledTimes(1));
      expect(patch).toHaveBeenLastCalledWith("strings", "project", "entry-a", { text: draft });
      expect(screen.getByLabelText("Text")).toBeDisabled();
      expect(createButton).toBeDisabled();
      expect(editB).toBeDisabled();
      await user.click(editB);
      await user.click(createButton);
      expect(screen.getByRole("form", { name: "항목 수정" })).toBeVisible();
      expect(screen.getByLabelText("String ID (변경 불가)")).toHaveValue("first_key");
      expect(screen.getByLabelText("Text")).toHaveValue(draft);
      expect(patch).toHaveBeenCalledTimes(1);

      await act(async () => { rejectFirst(rejected); await Promise.resolve(); });
      expect(await screen.findByRole("alert")).toHaveTextContent("서버 검증 실패");
      expect(screen.getByRole("alert")).toHaveTextContent("request-a");
      expect(screen.getByLabelText("Text")).toHaveValue(draft);
      expect(screen.getByLabelText("Text")).toHaveAttribute("aria-invalid", "true");
      expect(screen.getByLabelText("Text")).not.toBeDisabled();
      expect(createButton).not.toBeDisabled();
      expect(editB).not.toBeDisabled();
      expect(changed).not.toHaveBeenCalled();
      expect(list).toHaveBeenCalledTimes(1);
      expect(persisted.text).toBe(first.text);
      await act(async () => { await Promise.resolve(); });
      expect(patch).toHaveBeenCalledTimes(1); // No automatic retry after definite failure.

      await user.click(screen.getByRole("button", { name: /^저장$/ }));
      await waitFor(() => expect(changed).toHaveBeenCalledTimes(1));
      await waitFor(() => expect(list).toHaveBeenCalledTimes(2));
      expect(patch.mock.calls).toEqual([
        ["strings", "project", "entry-a", { text: draft }],
        ["strings", "project", "entry-a", { text: draft }],
      ]);
      expect(screen.queryByRole("form", { name: "항목 수정" })).not.toBeInTheDocument();
      expect((await screen.findByRole("row", { name: /first_key/ })).textContent).toContain(draft);
      expect(screen.getByRole("row", { name: /second_key/ }).textContent).toContain(second.text);
      expect(screen.getByRole("status")).toHaveTextContent("저장했습니다.");
      expect(create).not.toHaveBeenCalled();
      expect(remove).not.toHaveBeenCalled();
      expect(fetcher).not.toHaveBeenCalled();
    } finally {
      // Settle the mock even when the original-source regression assertion fails.
      await act(async () => { rejectFirst(rejected); await Promise.resolve(); });
      view?.unmount(); cleanup(); vi.unstubAllGlobals(); vi.restoreAllMocks();
    }
  });
});
