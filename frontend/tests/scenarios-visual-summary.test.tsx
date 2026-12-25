import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ScenariosView } from "../components/scenarios";
import { DEMO_PRESET, NEW_SCENARIO_TEMPLATE, appendDismissPopup, appendState, appendStep, summarizeScenarioContent } from "../components/scenarios/scenario-helpers";
import { parseYamlLite } from "../components/scenarios/yaml-lite";
import { api } from "../lib/api";
import type { Project } from "../lib/types";

afterEach(() => { vi.restoreAllMocks(); });

/** Shape written by the recorder export (`yaml.safe_dump`): lists are not indented and mappings are block style. */
const RECORDED = `name: Recorded
reference_resolution: &id001
  width: 1904
  height: 3040
states:
- name: screen_01
  anchors:
  - name: anchor_01
    role: required
    region:
      x: 658
      y: 1316
      width: 588
      height: 408
  - {name: anchor_02, kind: ocr, ocr_text: "A, B: {C} # D"}
steps:
- name: open_shop
  action:
    kind: tap
    nx: 0.5
    ny: 0.8
  expected_before_states: []
  expected_after_states:
  - screen_01
  polling:
    timeout_s: 8.0
  tap_target:
    name: tap_target_01
    template_path: templates/a.png
  watch_regions:
  - name: gold
    region: *id001
  - name: title
    region: { x: 1, y: 2, width: 3, height: 4 }
- name: back # 뒤로
  action: {kind: keyevent, keycode: back}
  expected_before_states: [screen_01]
  expected_after_states: [screen_01,
    lobby]
ignore_regions:
  - normalized_region: { x: 0, y: 0, width: 1, height: 0.04 } # status_bar
`;

describe("summarizeScenarioContent", () => {
  it("summarizes recorder-style YAML: tap_target, normalized taps, watch regions, states", () => {
    expect(summarizeScenarioContent(RECORDED, "yaml")).toEqual({
      name: "Recorded",
      states: [{ name: "screen_01", anchorCount: 2 }],
      steps: [
        { index: 1, name: "open_shop", actionKind: "tap", actionSummary: "탭 (비율 50%, 80%)", hasTapTarget: true, expectedBeforeStates: [], expectedAfterStates: ["screen_01"], watchRegionCount: 2, timeoutS: 8 },
        { index: 2, name: "back", actionKind: "keyevent", actionSummary: "키 BACK", hasTapTarget: false, expectedBeforeStates: ["screen_01"], expectedAfterStates: ["screen_01", "lobby"], watchRegionCount: 0, timeoutS: null },
      ],
      ignoreRegionCount: 1,
      dismissPopupCount: 0,
      lineCount: 41,
      parseError: null,
    });
  });

  it("gives JSON and CRLF YAML the same result as the equivalent YAML", () => {
    const yaml = summarizeScenarioContent(DEMO_PRESET, "yaml");
    expect(yaml.steps.map(s => s.actionSummary)).toEqual(["탭 (540, 1600)", "탭 (540, 1200)", "키 BACK"]);
    expect(yaml.states).toEqual([{ name: "lobby", anchorCount: 2 }, { name: "shop", anchorCount: 2 }, { name: "reward", anchorCount: 1 }]);
    expect(summarizeScenarioContent(DEMO_PRESET.replace(/\n/g, "\r\n"), "yaml")).toEqual(yaml);
    const json = JSON.stringify(parseYamlLite(DEMO_PRESET));
    expect(summarizeScenarioContent(json, "json")).toEqual({ ...yaml, lineCount: 1 });
  });

  it("reads back everything the quick forms write", () => {
    let yaml = appendState(NEW_SCENARIO_TEMPLATE, { state: "로비: 메인", anchor: "a", role: "required", kind: "ocr", value: 'HI "you"', threshold: "0.8" });
    yaml = appendStep(yaml, { name: "drag", kind: "swipe", x: "1", y: "2", x2: "3", y2: "4", keycode: "", text: "", expected: "로비: 메인", timeout: "5", interval: "0.5", attempts: "3" });
    yaml = appendStep(yaml, { name: "type", kind: "text", x: "", y: "", x2: "", y2: "", keycode: "", text: "a, b", expected: "x, y", timeout: "", interval: "", attempts: "" });
    yaml = appendDismissPopup(yaml, "yaml", { name: "p", kind: "ocr", value: "닫기", threshold: "0.85", maxAttempts: "2", nx: "0.5", ny: "0.1" });
    const summary = summarizeScenarioContent(yaml, "yaml");
    expect(summary).toMatchObject({ parseError: null, dismissPopupCount: 1, states: [{ name: "로비: 메인", anchorCount: 1 }] });
    expect(summary.steps.map(s => [s.actionSummary, s.expectedAfterStates, s.timeoutS])).toEqual([
      ["스와이프 (1, 2) → (3, 4)", ["로비: 메인"], 5],
      ['텍스트 입력 "a, b"', ["x", "y"], 10],
    ]);
  });

  it("treats missing or empty sections as an unfinished draft, not an error", () => {
    expect(summarizeScenarioContent(NEW_SCENARIO_TEMPLATE, "yaml")).toMatchObject({ name: "new_scenario", states: [], steps: [], lineCount: 6, parseError: null });
    const partial = summarizeScenarioContent("steps:\n  - name: a\n  -\n  - action: {kind: tap}\n  - action: {kind: fly}\n", "yaml");
    expect(partial.parseError).toBeNull();
    expect(partial.steps.map(s => [s.index, s.name, s.actionSummary])).toEqual([
      [1, "a", "동작 미지정"], [2, "", "동작 미지정"], [3, "", "탭 (좌표 미지정)"], [4, "", "알 수 없는 동작 (fly)"],
    ]);
  });

  it.each([
    ["broken JSON", "{not json", "json"],
    ["JSON array root", "[]", "json"],
    ["JSON null", "null", "json"],
    ["empty JSON", "", "json"],
    ["empty YAML", "", "yaml"],
    ["scalar YAML", "just text", "yaml"],
    ["unclosed flow", "name: a\nsteps: [", "yaml"],
    ["unclosed quote", 'name: "a\nsteps:\n', "yaml"],
    ["tab indent", "steps:\n\t- name: a\n", "yaml"],
    ["mixed list indentation", "steps:\n- name: a\n  - name: b\n", "yaml"],
    ["unknown alias", "steps: *nope\n", "yaml"],
    ["unsupported tag", "name: !!python/object x\n", "yaml"],
    ["steps is not a list", "steps: hello\n", "yaml"],
    ["very deep nesting", `steps: ${"[".repeat(200_000)}`, "yaml"],
  ] as const)("returns parseError instead of throwing for %s", (_label, content, format) => {
    const summary = summarizeScenarioContent(content, format);
    expect(summary.parseError).toEqual(expect.any(String));
    expect(summary.parseError).not.toBe("");
    expect(summary).toMatchObject({ states: [], steps: [], ignoreRegionCount: 0, dismissPopupCount: 0 });
  });

  it("reads wrapped strings, block scalars and flow anchors the way PyYAML writes them", () => {
    const yaml = 'a: "one\\\n  \\ two\\u0041"\nb: \'it\'\'s\n\n  ok\'\nc: plain\n  text # note\nd: >-\n  x\n  y\ne: {k: &id001 [say\n    "hi", 2], m: *id001}\n';
    expect(JSON.parse(JSON.stringify(parseYamlLite(yaml)))).toEqual({
      a: "one twoA", b: "it's\nok", c: "plain text", d: "x y", e: { k: ['say "hi"', 2], m: ['say "hi"', 2] },
    });
  });

  it("points at the line of a YAML syntax problem", () => {
    expect(summarizeScenarioContent("name: a\nsteps:\n  - name: b\n   oops\n", "yaml").parseError).toMatch(/4번째 줄/);
  });
});

describe("ScenariosView visual summary", () => {
  const fold = (title: string) => screen.getByText(title).closest("details") as HTMLDetailsElement;
  const foldText = (title: string) => fold(title).querySelector("summary")!.textContent;
  const setContent = (value: string) => fireEvent.change(screen.getByLabelText(/시나리오 내용/), { target: { value } });

  async function renderView(project?: Project) {
    vi.spyOn(api, "listScenarios").mockResolvedValue([]);
    render(<ScenariosView project={project} />);
    await screen.findByText("저장된 시나리오가 없습니다.");
  }

  it("draws one card per step and keeps badges in sync with the source", async () => {
    await renderView();
    expect(screen.getByText(/라이브 QA에서 화면을 클릭해 녹화하거나/)).toBeVisible();
    setContent(RECORDED);
    const region = screen.getByRole("region", { name: "시나리오 한눈에 보기" });
    for (const badge of ["스텝 2개", "화면 1개"]) expect(within(region).getByText(badge)).toBeVisible();
    // Counts that only matter while tuning live in the folded settings line.
    expect(foldText("설정")).toContain("제외 영역 1개");
    expect(foldText("설정")).not.toContain("팝업");
    const [first, second] = within(within(region).getByRole("list", { name: "스텝 흐름" })).getAllByRole("listitem");
    for (const text of ["Step 1", "open_shop", "탭 (비율 50%, 80%)", "시각 타깃 자동 탐색", "감시 ROI 2개", "screen_01", "8초"]) expect(within(first).getByText(text)).toBeVisible();
    for (const text of ["Step 2", "키 BACK", "시작 화면", "screen_01, lobby", "기본값"]) expect(within(second).getByText(text)).toBeVisible();
    expect(within(second).queryByText("시각 타깃 자동 탐색")).toBeNull();
    expect(screen.queryByText(/라이브 QA에서 화면을 클릭해 녹화하거나/)).toBeNull();
  });

  it("links to live recording, keeps the project scope and guards unsaved edits", async () => {
    const confirm = vi.spyOn(window, "confirm").mockReturnValue(false);
    await renderView();
    const link = screen.getByRole("link", { name: "기기에서 새 시나리오 녹화하기" });
    expect(link).toHaveAttribute("href", "#/live");
    // fireEvent returns false when the click was cancelled.
    expect(fireEvent.click(link)).toBe(true);
    expect(confirm).not.toHaveBeenCalled();
    setContent("name: edited\n");
    expect(fireEvent.click(link)).toBe(false);
    expect(confirm).toHaveBeenCalledTimes(1);
  });

  it("carries the active project into the recording link", async () => {
    await renderView({ id: "p-1", slug: "alpha", name: "Alpha" } as Project);
    expect(screen.getByRole("link", { name: /녹화하기/ })).toHaveAttribute("href", "#/live?project=p-1");
  });

  it("keeps saving and running visible and folds settings and developer tools", async () => {
    await renderView();
    const builder = fold("상태·스텝·팝업 수동 추가");
    const source = fold("원본 YAML 직접 편집");
    const settings = fold("설정");
    const devTools = fold("개발자 도구");
    expect([settings.open, devTools.open, builder.open, source.open]).toEqual([false, false, false, false]);
    expect(foldText("설정")).toBe("설정 · my-scenario.yaml");
    for (const name of ["저장", "저장하고 실행"]) expect(screen.getByRole("button", { name })).toBeVisible();
    settings.open = true;
    devTools.open = true;
    expect(foldText("상태·스텝·팝업 수동 추가")).toBe("상태·스텝·팝업 수동 추가 · 상태 0개 · 스텝 0개 · 팝업 0개");
    expect(foldText("원본 YAML 직접 편집")).toBe("원본 YAML 직접 편집 · 6줄 · CLI 명령");
    for (const label of ["상태 이름", "스텝 이름", "팝업 규칙 이름"]) expect(builder).toContainElement(screen.getByLabelText(label));
    for (const label of [/시나리오 내용/, "CLI 명령"]) expect(source).toContainElement(screen.getByLabelText(label));
    for (const label of ["파일 이름", "화면 방향", "다른 해상도 기기 맞춤"]) expect(screen.getByLabelText(label)).toBeVisible();
    for (const name of ["실행 없이 검증하기", "+ 상단 상태바 4%"]) expect(screen.getByRole("button", { name })).toBeVisible();

    setContent(DEMO_PRESET);
    expect(foldText("상태·스텝·팝업 수동 추가")).toContain("상태 3개 · 스텝 3개 · 팝업 0개");
    expect(source.querySelector(".live-advanced-summary")).toHaveClass("is-customized");
    expect(foldText("원본 YAML 직접 편집")).toContain("저장 안 됨");
  });

  it("highlights a failed validation and jumps into the source editor in one click", async () => {
    vi.spyOn(api, "validateScenario").mockResolvedValue({ valid: false, error: "scenario.steps is bad", summary: null });
    await renderView();
    fireEvent.click(screen.getByRole("button", { name: "실행 없이 검증하기" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("scenario.steps is bad");
    expect(foldText("원본 YAML 직접 편집")).toContain("오류 확인 필요");
    fireEvent.click(screen.getByRole("button", { name: "원본 코드에서 수정하기" }));
    expect([fold("개발자 도구").open, fold("원본 YAML 직접 편집").open]).toEqual([true, true]);
    await waitFor(() => expect(screen.getByLabelText(/시나리오 내용/)).toHaveFocus());
  });

  it("explains unreadable content calmly and offers the source editor", async () => {
    await renderView();
    setContent("steps: [");
    expect(screen.getByText(/카드로 표시할 수 없습니다/)).toBeVisible();
    expect(screen.queryByRole("alert")).toBeNull();
    expect(foldText("상태·스텝·팝업 수동 추가")).toContain("개수 확인 불가");
    fireEvent.click(screen.getByRole("button", { name: "원본 코드 열기" }));
    expect(fold("원본 YAML 직접 편집").open).toBe(true);
  });
});
