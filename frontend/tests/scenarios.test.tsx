import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ScenariosView, appendState, appendStep, DEMO_PRESET, NEW_SCENARIO_TEMPLATE } from "../components/scenarios";
import { api, ApiClient } from "../lib/api";
import type { ScenarioDetail, ScenarioListItem } from "../lib/types";

afterEach(() => { cleanup(); vi.restoreAllMocks(); });

const item = (over: Partial<ScenarioListItem> = {}): ScenarioListItem => ({ filename: "example.yaml", format: "yaml", name: "example_lobby_check", state_count: 1, step_count: 1, valid: true, error: null, updated_at: "2026-11-01T00:00:00+00:00", size_bytes: 100, ...over });
const detail = (over: Partial<ScenarioDetail> = {}): ScenarioDetail => ({ filename: "example.yaml", format: "yaml", content: "name: example_lobby_check\nstates: []\nsteps: []\n", parsed_summary: { name: "example_lobby_check", ambiguity_margin: 0.05, states: 1, steps: 1 }, valid: true, error: null, updated_at: "2026-11-01T00:00:00+00:00", ...over });

describe("Scenario editor", () => {
  it("lists saved scenarios by name and flags only the broken ones", async () => {
    vi.spyOn(api, "listScenarios").mockResolvedValue([item(), item({ filename: "bad.yaml", name: null, state_count: null, step_count: null, valid: false, error: "boom" })]);
    render(<ScenariosView />);
    expect(await screen.findByText("example.yaml")).toBeInTheDocument();
    expect(screen.getByText("example_lobby_check")).toBeInTheDocument();
    const [good, bad] = within(screen.getByRole("region", { name: "저장된 시나리오" })).getAllByRole("listitem");
    expect(good).toHaveTextContent("1스텝");
    expect(within(good).queryByText("오류")).toBeNull();
    expect(within(bad).getByText("오류")).toHaveClass("badge-invalid");
  });

  it("loads a scenario into the editor and shows the CLI command", async () => {
    vi.spyOn(api, "listScenarios").mockResolvedValue([item()]);
    const get = vi.spyOn(api, "getScenario").mockResolvedValue(detail());
    render(<ScenariosView />);
    fireEvent.click(await screen.findByText("example.yaml"));
    await waitFor(() => expect(screen.getByLabelText(/시나리오 내용/)).toHaveValue(detail().content));
    expect(get).toHaveBeenCalledWith("example.yaml");
    expect(screen.getByLabelText("파일 이름")).toHaveValue("example.yaml");
    expect(screen.getByLabelText("CLI 명령")).toHaveTextContent(".\\.venv\\Scripts\\python.exe -m agent run-scenario scenarios/example.yaml");
  });

  it("asks before saving over another scenario and starts new ones on a free file name", async () => {
    vi.spyOn(api, "listScenarios").mockResolvedValue([item({ filename: "my-scenario.yaml" })]);
    const save = vi.spyOn(api, "saveScenario").mockResolvedValue(detail({ filename: "my-scenario.yaml" }));
    const confirm = vi.spyOn(window, "confirm").mockReturnValue(false);
    render(<ScenariosView />);
    await screen.findByText("my-scenario.yaml");
    expect(screen.getByLabelText("파일 이름")).toHaveValue("my-scenario.yaml");
    fireEvent.click(screen.getByRole("button", { name: "저장" }));
    expect(confirm).toHaveBeenCalledTimes(1);
    expect(save).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole("button", { name: "새 시나리오" }));
    expect(screen.getByLabelText("파일 이름")).toHaveValue("my-scenario-2.yaml");
    fireEvent.click(screen.getByRole("button", { name: "저장" }));
    await waitFor(() => expect(save).toHaveBeenCalledWith("my-scenario-2.yaml", expect.any(String)));
    expect(confirm).toHaveBeenCalledTimes(1);
  });

  it("quick-add forms append a state and a step to the YAML", async () => {
    vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    render(<ScenariosView />);
    await screen.findByText("저장된 시나리오가 없습니다.");
    fireEvent.change(screen.getByLabelText("상태 이름"), { target: { value: "lobby" } });
    fireEvent.change(screen.getByLabelText("앵커 이름"), { target: { value: "play" } });
    fireEvent.change(screen.getByLabelText("템플릿 경로 또는 OCR 텍스트"), { target: { value: "templates/play.png" } });
    fireEvent.click(screen.getByRole("button", { name: "상태 추가" }));
    fireEvent.change(screen.getByLabelText("스텝 이름"), { target: { value: "go" } });
    fireEvent.change(screen.getByLabelText("기대 상태 (쉼표 구분)"), { target: { value: "lobby" } });
    fireEvent.click(screen.getByRole("button", { name: "스텝 추가" }));
    const text = (screen.getByLabelText(/시나리오 내용/) as HTMLTextAreaElement).value;
    expect(text).toContain('- name: "lobby"');
    expect(text).toContain('template_path: "templates/play.png"');
    expect(text).toContain('expected_after_states: ["lobby"]');
    expect(text.indexOf("states:")).toBeLessThan(text.indexOf("steps:"));
    expect(text.indexOf('- name: "lobby"')).toBeLessThan(text.indexOf("steps:"));
    expect(text.indexOf('- name: "go"')).toBeGreaterThan(text.indexOf("steps:"));
  });

  it("helpers keep sections ordered and create missing ones", () => {
    const s = appendState(NEW_SCENARIO_TEMPLATE, { state: "a", anchor: "x", role: "forbidden", kind: "ocr", value: "HI", threshold: "0.7" });
    expect(s).toContain("ocr_text: \"HI\"");
    expect(s.indexOf("ocr_text")).toBeLessThan(s.indexOf("steps:"));
    expect(appendStep("name: n\n", { name: "k", kind: "keyevent", x: "", y: "", x2: "", y2: "", keycode: "BACK", text: "", expected: "a, b", timeout: "5", interval: "0.5", attempts: "10" })).toContain('steps:\n  - name: "k"');
  });

  it("validates: green summary for valid, exact red error for invalid", async () => {
    vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    const validate = vi.spyOn(api, "validateScenario")
      .mockResolvedValueOnce({ valid: true, error: null, summary: { name: "n", ambiguity_margin: 0.05, states: 3, steps: 2 } })
      .mockResolvedValueOnce({ valid: false, error: "scenario.states[0].anchors must be a list", summary: null });
    render(<ScenariosView />);
    await screen.findByText("저장된 시나리오가 없습니다.");
    fireEvent.click(screen.getByRole("button", { name: "실행 없이 검증하기" }));
    expect(await screen.findByText("유효함 · 상태 3개 · 스텝 2개")).toBeInTheDocument();
    expect(validate).toHaveBeenCalledWith(NEW_SCENARIO_TEMPLATE, "yaml");
    fireEvent.click(screen.getByRole("button", { name: "실행 없이 검증하기" }));
    expect(await screen.findByText("scenario.states[0].anchors must be a list")).toBeInTheDocument();
    expect(screen.queryByText(/유효함/)).not.toBeInTheDocument();
  });

  it("saves, shows a success banner and refreshes the list", async () => {
    const list = vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    const save = vi.spyOn(api, "saveScenario").mockResolvedValue(detail({ filename: "my-scenario.yaml" }));
    render(<ScenariosView />);
    await screen.findByText("저장된 시나리오가 없습니다.");
    fireEvent.click(screen.getByRole("button", { name: "저장" }));
    expect(await screen.findByText("my-scenario.yaml 저장 완료")).toBeInTheDocument();
    expect(save).toHaveBeenCalledWith("my-scenario.yaml", NEW_SCENARIO_TEMPLATE);
    await waitFor(() => expect(list).toHaveBeenCalledTimes(2));
  });

  it("loads the casual demo game preset with lobby/shop/reward states", async () => {
    vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    render(<ScenariosView />);
    await screen.findByText("저장된 시나리오가 없습니다.");
    fireEvent.click(screen.getByRole("button", { name: "예제로 시작" }));
    expect(screen.getByLabelText("파일 이름")).toHaveValue("demo_star_tap.yaml");
    const text = (screen.getByLabelText(/시나리오 내용/) as HTMLTextAreaElement).value;
    expect(text).toBe(DEMO_PRESET);
    for (const name of ["lobby", "shop", "reward"]) expect(text).toContain(`- name: ${name}`);
  });
});

describe("Scenario API client", () => {
  it("sends JSON requests to /api/v1/scenarios", async () => {
    const fetcher = vi.fn(async () => new Response(JSON.stringify({ items: [] }), { status: 200 }));
    const client = new ApiClient("http://127.0.0.1:8001", fetcher as unknown as typeof fetch);
    await client.listScenarios();
    await client.validateScenario("a: 1", "yaml");
    await client.saveScenario("a b.yaml", "x");
    const calls = fetcher.mock.calls as unknown as [URL, RequestInit][];
    expect(calls[0][0].pathname).toBe("/api/v1/scenarios");
    expect(calls[1][0].pathname).toBe("/api/v1/scenarios/validate");
    expect(calls[1][1].method).toBe("POST");
    expect(calls[1][1].headers).toEqual({ "Content-Type": "application/json" });
    expect(JSON.parse(calls[1][1].body as string)).toEqual({ content: "a: 1", format: "yaml" });
    expect(calls[2][0].pathname).toBe("/api/v1/scenarios/a%20b.yaml");
    expect(calls[2][1].method).toBe("PUT");
    expect(calls[2][1].headers).toEqual({ "Content-Type": "application/json" });
  });
});
