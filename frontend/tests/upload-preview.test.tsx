import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, expect, it, vi, type Mock } from "vitest";
import { Upload } from "../components/screenshots";
import { api, ApiError } from "../lib/api";
import { initialNavigation } from "../lib/navigation";

const state = { ...initialNavigation, view: "upload" as const, project: "p", build: "b", locale: "l", category: "c", situation: "s" };
let createUrl: Mock<(blob: Blob | MediaSource) => string>;
let revokeUrl: Mock<(url: string) => void>;
let fetchTrap: Mock<() => Promise<never>>;

beforeEach(() => {
  let sequence = 0;
  createUrl = vi.fn((_blob: Blob | MediaSource) => `blob:synthetic-preview-${++sequence}`);
  revokeUrl = vi.fn((_url: string) => {});
  fetchTrap = vi.fn(async () => { throw new Error("Unexpected real fetch"); });
  vi.stubGlobal("fetch", fetchTrap);
  vi.stubGlobal("URL", class extends URL {
    static createObjectURL = createUrl;
    static revokeObjectURL = revokeUrl;
  });
  vi.spyOn(api, "request").mockRejectedValue(new Error("Unexpected HTTP request"));
  vi.spyOn(api, "createVerificationRun").mockRejectedValue(new Error("Unexpected OCR create"));
  vi.spyOn(api, "upload").mockRejectedValue(new Error("Unexpected upload"));
});
afterEach(() => {
  cleanup();
  try {
    expect(fetchTrap).not.toHaveBeenCalled();
    expect(api.request).not.toHaveBeenCalled();
    expect(api.createVerificationRun).not.toHaveBeenCalled();
  } finally { vi.restoreAllMocks(); vi.unstubAllGlobals(); }
});
const choose = (file?: File) => fireEvent.change(screen.getByLabelText("Screenshot 파일"), { target: { files: file ? [file] : [] } });
const fileA = () => new File(["original-png"], "한글 日本語 😀.png", { type: "image/png" });
const fileB = () => new File(["original-jpeg"], "교체画像.jpg", { type: "image/jpeg" });

it("previews local files without requests and releases URLs on replacement, clear and unmount", async () => {
  const go = vi.fn(), changed = vi.fn();
  const view = render(<Upload state={state} go={go} changed={changed} />);
  expect(screen.queryByRole("img")).not.toBeInTheDocument();
  const a = fileA(), b = fileB();
  choose(a);
  expect(await screen.findByRole("img", { name: a.name + " 업로드 전 미리보기" })).toHaveAttribute("src", "blob:synthetic-preview-1");
  expect(screen.getByText(a.name + " · " + a.size.toLocaleString() + " bytes")).toBeVisible();
  expect(createUrl).toHaveBeenNthCalledWith(1, a);
  choose(b);
  expect(await screen.findByRole("img", { name: b.name + " 업로드 전 미리보기" })).toHaveAttribute("src", "blob:synthetic-preview-2");
  expect(revokeUrl.mock.calls).toEqual([["blob:synthetic-preview-1"]]);
  expect(createUrl).toHaveBeenNthCalledWith(2, b);
  fireEvent.click(screen.getByRole("button", { name: "파일 선택 해제" }));
  expect(screen.queryByRole("img")).not.toBeInTheDocument();
  expect(screen.getByLabelText("Screenshot 파일")).toHaveValue("");
  expect(revokeUrl.mock.calls).toEqual([["blob:synthetic-preview-1"], ["blob:synthetic-preview-2"]]);
  choose(a);
  await screen.findByRole("img", { name: a.name + " 업로드 전 미리보기" });
  view.unmount();
  expect(revokeUrl.mock.calls).toEqual([["blob:synthetic-preview-1"], ["blob:synthetic-preview-2"], ["blob:synthetic-preview-3"]]);
  expect(api.upload).not.toHaveBeenCalled();
  expect(go).not.toHaveBeenCalled(); expect(changed).not.toHaveBeenCalled();
});

it("shows a preview-only decode error and recovers when a different file is selected", async () => {
  render(<Upload state={state} go={vi.fn()} changed={vi.fn()} />);
  const a = fileA(), b = fileB();
  choose(a);
  fireEvent.error(await screen.findByRole("img", { name: a.name + " 업로드 전 미리보기" }));
  expect(screen.getByRole("alert")).toHaveTextContent("미리보기를 표시할 수 없습니다");
  expect(screen.getByRole("alert")).toHaveTextContent("원본 파일은 변경되지 않았습니다");
  expect(screen.queryByRole("img")).not.toBeInTheDocument();
  choose(b);
  expect(await screen.findByRole("img", { name: b.name + " 업로드 전 미리보기" })).toBeVisible();
  expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  expect(revokeUrl).toHaveBeenCalledExactlyOnceWith("blob:synthetic-preview-1");
  expect(api.upload).not.toHaveBeenCalled();
});

it("releases the selected preview when the file input is cleared", async () => {
  render(<Upload state={state} go={vi.fn()} changed={vi.fn()} />);
  choose(fileA());
  await screen.findByRole("img");
  choose();
  expect(screen.queryByRole("img")).not.toBeInTheDocument();
  expect(revokeUrl).toHaveBeenCalledExactlyOnceWith("blob:synthetic-preview-1");
  expect(api.upload).not.toHaveBeenCalled();
});

it("reports object URL creation failure without triggering an upload and recovers on reselection", async () => {
  createUrl.mockImplementationOnce(() => { throw new Error("Synthetic URL unavailable"); });
  render(<Upload state={state} go={vi.fn()} changed={vi.fn()} />);
  choose(fileA());
  expect(await screen.findByRole("alert")).toHaveTextContent("미리보기를 표시할 수 없습니다");
  choose(fileB());
  expect(await screen.findByRole("img")).toBeVisible();
  expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  expect(api.upload).not.toHaveBeenCalled();
});

it("uploads the exact original File only on explicit submit and preserves ambiguous retry gating", async () => {
  const a = fileA();
  const go = vi.fn(), changed = vi.fn();
  vi.mocked(api.upload).mockRejectedValue(new ApiError(503, "DATABASE_UNAVAILABLE", "Synthetic ambiguous upload"));
  render(<Upload state={state} go={go} changed={changed} />);
  choose(a);
  const preview = await screen.findByRole("img");
  expect(api.upload).not.toHaveBeenCalled();
  fireEvent.submit(screen.getByRole("form", { name: "Screenshot Upload" }));
  await screen.findByText(/서버에 저장되었을 수 있습니다/);
  expect(api.upload).toHaveBeenCalledExactlyOnceWith(state.project, a, {
    build_id: state.build, locale_id: state.locale, category_id: state.category, situation_id: state.situation,
    source: "manual", metadata_version: 1, metadata: {},
  });
  expect(vi.mocked(api.upload).mock.calls[0][1]).toBe(a);
  expect(preview).toHaveAttribute("src", "blob:synthetic-preview-1");
  expect(screen.getByRole("button", { name: /^업로드$/ })).toBeDisabled();
  expect(createUrl).toHaveBeenCalledTimes(1);
  expect(go).not.toHaveBeenCalled(); expect(changed).not.toHaveBeenCalled();
  fireEvent.click(screen.getByRole("button", { name: "파일 선택 해제" }));
  expect(screen.getByRole("button", { name: /^업로드$/ })).toBeDisabled();
  fireEvent.click(screen.getByRole("button", { name: "목록 확인 완료 — 수동 재시도 허용" }));
  await waitFor(() => expect(screen.getByRole("button", { name: /^업로드$/ })).toBeEnabled());
  expect(api.upload).toHaveBeenCalledTimes(1);
});
