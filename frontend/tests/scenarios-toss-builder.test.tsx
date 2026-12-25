import { fireEvent, render, renderHook, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { IGNORE_REGION_PRESETS, appendIgnoreRegionToScenario, appendWatchRegionToScenario, setExpectedOrientationInScenario, setUiScaleModeInScenario } from "../components/live/live-helpers";
import { useLiveRuns } from "../components/live/use-live-runs";
import { ScenariosView } from "../components/scenarios";
import {
  POPUP_DISMISS_PRESETS, addScenarioStep, duplicateScenarioStep, hasPopupPreset, parseScenarioDocumentModel, removeScenarioStep,
  reorderScenarioSteps, toggleIgnorePreset, togglePopupPreset, updateScenarioStep,
} from "../components/scenarios/scenario-document";
import { DEMO_PRESET, appendDismissPopup, appendState, appendStep, hasIgnorePreset } from "../components/scenarios/scenario-helpers";
import { buildStateFlow } from "../components/scenarios/scenario-visual-summary";
import { ApiClient, api } from "../lib/api";
import { LIVE_PRESELECT_SCENARIO_KEY } from "../lib/live-handoff";
import { SHORTCUT_SAVE_EVENT } from "../lib/shortcuts";
import type { Project, ScenarioDetail, ScenarioListItem } from "../lib/types";

afterEach(() => { vi.restoreAllMocks(); window.sessionStorage.clear(); window.location.hash = ""; });

/** Recorder export shape (`yaml.safe_dump`): list dashes sit at the parent key's column. */
const RECORDED = `# 녹화 원본
name: shop_macro
states:
- name: screen_01
  anchors:
  - name: anchor_01
    role: required
    template_path: templates/rec_01.png
    threshold: 0.78
- name: screen_02
  anchors:
  - name: anchor_02
    role: required
    template_path: templates/rec_02.png
    threshold: 0.78
steps:
# 상점 버튼
- name: open_shop # 첫 화면
  action:
    kind: tap
    nx: 0.123456
    ny: 0.8
  expected_after_states:
  - screen_01
  polling:
    timeout_s: 8.0
    interval_s: 0.5
    max_attempts: 12
  tap_target:
    name: tap_target_01
    template_path: templates/rec_01_tap.png
  watch_regions:
  - name: gold
    region:
      x: 1
      y: 2
      width: 3
      height: 4
    check_ocr: true
# 검 구매
- name: buy_sword
  action:
    kind: tap
    x: 725
    y: 1070
  expected_after_states:
  - screen_02
  polling:
    timeout_s: 8.0
`;

const model = (content: string, format: "yaml" | "json" = "yaml") => {
  const parsed = parseScenarioDocumentModel(content, format);
  expect(parsed.parseError).toBeNull();
  return parsed;
};
const stepNames = (content: string, format: "yaml" | "json" = "yaml") => model(content, format).steps.map(step => step.name);
const quickStep = { name: "k", kind: "keyevent" as const, x: "", y: "", x2: "", y2: "", keycode: "BACK", text: "", expected: "screen_01", timeout: "5", interval: "0.5", attempts: "10" };
const watchDraft = { name: "title", region: { x: 1, y: 2, width: 3, height: 4 }, check_visual: true, visual_threshold: 0.9, check_ocr: false, expected_text: "12:30", expect_change: false };

describe("scenario document engine: appending", () => {
  it("keeps recorder YAML valid for every append helper and leaves the existing lines untouched", () => {
    let yaml = appendState(RECORDED, { state: "extra", anchor: "a", role: "required", kind: "ocr", value: "X", threshold: "0.8" });
    yaml = appendStep(yaml, quickStep);
    yaml = appendDismissPopup(yaml, "yaml", { name: "p", kind: "ocr", value: "닫기", threshold: "0.85", maxAttempts: "2", nx: "", ny: "" });
    yaml = appendIgnoreRegionToScenario(yaml, "yaml", IGNORE_REGION_PRESETS.status_bar);
    yaml = appendWatchRegionToScenario(yaml, "yaml", watchDraft, 1);
    yaml = appendWatchRegionToScenario(yaml, "yaml", watchDraft, 2);
    yaml = setUiScaleModeInScenario(setExpectedOrientationInScenario(yaml, "yaml", "landscape"), "yaml", "expand");
    const parsed = model(yaml);
    expect(parsed.states.map(s => s.name)).toEqual(["screen_01", "screen_02", "extra"]);
    expect(parsed.steps.map(s => [s.name, s.watchRegions.map(w => w.name)])).toEqual([["open_shop", ["gold", "title"]], ["buy_sword", ["title"]], ["k", []]]);
    expect(parsed).toMatchObject({ expectedOrientation: "landscape", uiScaleMode: "expand", dismissPopups: [{ name: "p", ocrText: "닫기" }] });
    expect(parsed.ignoreRegions).toHaveLength(1);
    const lines = yaml.split("\n");
    let at = -1;
    for (const line of RECORDED.trimEnd().split("\n")) { at = lines.indexOf(line, at + 1); expect(at, line).toBeGreaterThanOrEqual(0); }
  });

  it("extends inline lists and placeholders without losing header comments", () => {
    expect(stepNames(appendStep("steps: [{name: a, action: {kind: noop}}] # c\n", quickStep))).toEqual(["a", "k"]);
    const filled = appendStep("name: a\nsteps: [] # 할 일\n", quickStep);
    expect(filled).toContain("steps: # 할 일\n  - name: \"k\"");
    expect(model(setExpectedOrientationInScenario("---\n# head\nstates: []\n", "yaml", "portrait")).expectedOrientation).toBe("portrait");
    expect(setUiScaleModeInScenario("name: a\nui_scale_mode: expand # 유지\n", "yaml", "shrink")).toBe("name: a\nui_scale_mode: shrink # 유지\n");
  });

  it("refuses to edit unreadable content and points at the line", () => {
    expect(() => appendStep("name: a\nsteps:\n  - name: b\n   oops\n", quickStep)).toThrow(/4번째 줄/);
    expect(() => appendStep("steps: hello\n", quickStep)).toThrow("steps는 목록이어야 합니다.");
  });
});

describe("scenario document engine: step editing", () => {
  it("reads the storyboard model", () => {
    const parsed = model(RECORDED);
    expect(parsed.states[0]).toMatchObject({ name: "screen_01", anchorCount: 1, templatePath: "templates/rec_01.png" });
    expect(parsed.steps[0]).toMatchObject({
      name: "open_shop", tapTargetTemplatePath: "templates/rec_01_tap.png", expectedAfterStates: ["screen_01"], timeoutS: 8,
      action: { kind: "tap", nx: 0.123456, ny: 0.8 }, watchRegions: [{ name: "gold", checkVisual: true, checkOcr: true, expectedText: "" }],
    });
  });

  it("moves steps together with their comments and restores the file byte for byte when moved back", () => {
    const moved = reorderScenarioSteps(RECORDED, "yaml", 0, 1);
    expect(stepNames(moved)).toEqual(["buy_sword", "open_shop"]);
    expect(moved).toContain("# 상점 버튼\n- name: open_shop # 첫 화면");
    expect(moved).toContain("steps:\n# 검 구매\n- name: buy_sword");
    expect(reorderScenarioSteps(moved, "yaml", 1, 0)).toBe(RECORDED);
    expect(reorderScenarioSteps(RECORDED, "yaml", 1, 1)).toBe(RECORDED);
    expect(() => reorderScenarioSteps(RECORDED, "yaml", 0, 9)).toThrow(/10번째 스텝/);
  });

  it("updates only what the patch names", () => {
    const next = updateScenarioStep(RECORDED, "yaml", 0, { name: "상점 열기", timeoutS: 20, watchRegions: [{ index: 0, checkOcr: false, expectedText: "1,000 G" }] });
    expect(model(next).steps[0]).toMatchObject({ name: "상점 열기", timeoutS: 20, action: { nx: 0.123456 }, watchRegions: [{ checkVisual: true, checkOcr: false, expectedText: "1,000 G" }] });
    // 20s at 0.5s intervals needs 40 attempts; the recorded 12 would stop after about 6s.
    expect(next).toContain("max_attempts: 40");
    for (const comment of ["# 녹화 원본", "# 상점 버튼", "# 첫 화면", "# 검 구매"]) expect(next).toContain(comment);
    expect(updateScenarioStep(RECORDED, "yaml", 0, { name: "open_shop", timeoutS: 8, expectedAfterStates: ["screen_01"], action: { kind: "tap", nx: 0.123456, ny: 0.8 } })).toBe(RECORDED);
  });

  it("switches action kinds without leaving fields the backend rejects", () => {
    const text = updateScenarioStep(RECORDED, "yaml", 0, { action: { kind: "text", text: "12:30" } });
    expect(text).not.toContain("tap_target");
    expect(text).not.toMatch(/n[xy]:/);
    expect(text).toContain('text: "12:30"');
    const pixel = updateScenarioStep(RECORDED, "yaml", 0, { action: { x: 10.4, y: 20 } });
    expect(model(pixel).steps[0].action).toEqual({ kind: "tap", keycode: "", text: "", x: 10, y: 20 });
    const swipe = updateScenarioStep(RECORDED, "yaml", 1, { action: { kind: "swipe", nx: 0.5, ny: 0.8, nx2: 0.5, ny2: 0.2 } });
    expect(swipe).toContain("duration_ms: 300");
    expect(swipe).not.toContain("725");
    expect(() => updateScenarioStep(RECORDED, "yaml", 0, { action: { nx: 1.2, ny: 0 } })).toThrow(/0~100%/);
  });

  it("duplicates with a unique name, removes, and adds steps", () => {
    const once = duplicateScenarioStep(RECORDED, "yaml", 0);
    expect(stepNames(duplicateScenarioStep(once, "yaml", 1))).toEqual(["open_shop", "open_shop_copy", "open_shop_copy_2", "buy_sword"]);
    expect(model(once).steps[1]).toEqual({ ...model(RECORDED).steps[0], name: "open_shop_copy" });
    expect(stepNames(removeScenarioStep(RECORDED, "yaml", 0))).toEqual(["buy_sword"]);
    expect(stepNames(removeScenarioStep(removeScenarioStep(RECORDED, "yaml", 0), "yaml", 0))).toEqual([]);
    const draft = { name: "yes", action: { kind: "noop" as const }, expectedAfterStates: ["screen_01"], timeoutS: 8 };
    expect(addScenarioStep("name: a\n\nstates:\n\nsteps:\n", "yaml", draft)).toContain('- name: "yes"');
    expect(stepNames(addScenarioStep(RECORDED, "yaml", draft))).toEqual(["open_shop", "buy_sword", "yes"]);
  });

  it("expands aliases so a moved or removed step never breaks a reference", () => {
    const shared = "steps:\n- name: a\n  polling: &p\n    timeout_s: 3\n- name: b\n  polling: *p\n";
    expect(model(reorderScenarioSteps(shared, "yaml", 0, 1)).steps.map(s => [s.name, s.timeoutS])).toEqual([["b", 3], ["a", 3]]);
    expect(model(removeScenarioStep(shared, "yaml", 0)).steps).toMatchObject([{ name: "b", timeoutS: 3 }]);
  });

  it("applies the same edits to JSON scenarios", () => {
    const json = JSON.stringify({ name: "j", states: [], steps: [{ name: "a", action: { kind: "tap", x: 1, y: 2 }, expected_after_states: ["s"] }, { name: "b" }] });
    expect(stepNames(reorderScenarioSteps(json, "json", 0, 1), "json")).toEqual(["b", "a"]);
    const updated = JSON.parse(updateScenarioStep(json, "json", 0, { timeoutS: 3, expectedAfterStates: ["t"] })) as { steps: unknown[] };
    expect(updated.steps[0]).toEqual({ name: "a", action: { kind: "tap", x: 1, y: 2 }, expected_after_states: ["t"], polling: { timeout_s: 3 } });
    expect(JSON.parse(toggleIgnorePreset(json, "json", IGNORE_REGION_PRESETS.status_bar, true))).toHaveProperty("ignore_regions", [{ normalized_region: { x: 0, y: 0, width: 1, height: 0.04 } }]);
  });
});

describe("scenario document engine: one-touch presets", () => {
  it.each([["recorded", RECORDED], ["hand-written", DEMO_PRESET]])("turns masks and popups on and back off without a trace (%s)", (_label, source) => {
    const { status_bar, home_indicator } = IGNORE_REGION_PRESETS;
    const both = toggleIgnorePreset(toggleIgnorePreset(source, "yaml", status_bar, true), "yaml", home_indicator, true);
    expect([hasIgnorePreset(both, "yaml", status_bar), hasIgnorePreset(both, "yaml", home_indicator)]).toEqual([true, true]);
    const one = toggleIgnorePreset(both, "yaml", status_bar, false);
    expect([hasIgnorePreset(one, "yaml", status_bar), hasIgnorePreset(one, "yaml", home_indicator)]).toEqual([false, true]);
    expect(toggleIgnorePreset(one, "yaml", home_indicator, false)).toBe(source);

    let popups = source;
    for (const preset of POPUP_DISMISS_PRESETS) popups = togglePopupPreset(popups, "yaml", preset, true);
    expect(model(popups).dismissPopups.map(p => p.ocrText)).toEqual(["닫기", "확인", "오늘 하루 보지 않기"]);
    expect(togglePopupPreset(popups, "yaml", POPUP_DISMISS_PRESETS[0], true)).toBe(popups);
    for (const preset of POPUP_DISMISS_PRESETS) popups = togglePopupPreset(popups, "yaml", preset, false);
    expect(popups).toBe(source);
  });

  it("never reuses an existing popup rule name", () => {
    const named = appendDismissPopup(RECORDED, "yaml", { name: "popup_close", kind: "template", value: "templates/x.png", threshold: "0.9", maxAttempts: "1", nx: "", ny: "" });
    const next = togglePopupPreset(named, "yaml", POPUP_DISMISS_PRESETS[0], true);
    expect(model(next).dismissPopups.map(p => p.name)).toEqual(["popup_close", "popup_close_2"]);
    expect(hasPopupPreset(togglePopupPreset(next, "yaml", POPUP_DISMISS_PRESETS[0], false), "yaml", POPUP_DISMISS_PRESETS[0])).toBe(false);
  });
});

it("summarizes the screen flow, undefined screens and unused screens", () => {
  expect(buildStateFlow(model(DEMO_PRESET)).path.map(n => n.label)).toEqual(["lobby", "shop", "reward", "lobby"]);
  const flow = buildStateFlow(model("states:\n- name: a\n- name: b\nsteps:\n- expected_after_states: [a]\n- expected_after_states: [a]\n- expected_after_states: [zz]\n"));
  expect(flow).toEqual({ path: [{ label: "a", defined: true }, { label: "zz", defined: false }], unused: ["b"] });
});

it("builds template image URLs scoped to the project", () => {
  const client = new ApiClient("http://qa.local:9000");
  expect(client.scenarioTemplateUrl("templates/a b.png")).toBe("http://qa.local:9000/api/v1/scenarios/templates/a%20b.png");
  for (const path of ["/templates/x/상점.png", "templates/templates/x/상점.png", "x\\상점.png"]) {
    expect(client.scenarioTemplateUrl(path, "demo")).toBe(`http://qa.local:9000/api/v1/scenarios/templates/x/${encodeURIComponent("상점.png")}?project_slug=demo`);
  }
  expect(() => client.scenarioTemplateUrl("templates/../secret.png")).toThrow();
});

const listItem = (filename: string): ScenarioListItem => ({ filename, format: "yaml", name: filename, state_count: 1, step_count: 1, valid: true, error: null, updated_at: "2026-12-25T00:00:00Z", size_bytes: 1 });
const detail = (filename: string, content: string): ScenarioDetail => ({ filename, format: "yaml", content, parsed_summary: null, valid: true, error: null, updated_at: "2026-12-25T00:00:00Z" });

describe("ScenariosView storyboard", () => {
  const source = () => (screen.getByLabelText(/시나리오 내용/) as HTMLTextAreaElement).value;
  const cards = () => within(screen.getByRole("list", { name: "스텝 흐름" })).getAllByRole("listitem");
  const click = (name: string | RegExp) => fireEvent.click(screen.getByRole("button", { name }));

  async function openRecorded(project?: Project) {
    vi.spyOn(api, "listScenarios").mockResolvedValue([listItem("rec.yaml"), listItem("other.yaml")]);
    vi.spyOn(api, "getScenario").mockResolvedValue(detail("rec.yaml", RECORDED));
    render(<ScenariosView project={project} />);
    fireEvent.click(await screen.findByRole("button", { name: /rec\.yaml/ }));
    await waitFor(() => expect(source()).toBe(RECORDED));
  }

  it("draws friendly cards with real thumbnails and hides images that fail to load", async () => {
    await openRecorded({ id: "p-1", slug: "alpha", name: "Alpha" } as Project);
    const [first, second] = cards();
    for (const text of ["화면 누르기", "이미지 찾아 누르기", "감시 영역 1곳"]) expect(within(first).getByText(text)).toBeVisible();
    expect(first).toHaveTextContent("최대 8초 대기");
    expect(within(first).getByRole("img")).toHaveAttribute("src", api.scenarioTemplateUrl("templates/rec_01_tap.png", "alpha"));
    const screenImage = within(second).getByRole("img", { name: "screen_02 화면 이미지" });
    expect(screenImage).toHaveAttribute("src", api.scenarioTemplateUrl("templates/rec_02.png", "alpha"));
    fireEvent.error(screenImage);
    expect(within(second).queryByRole("img")).toBeNull();
    expect(screen.getByRole("list", { name: "화면 흐름" })).toHaveTextContent("screen_01screen_02");
    expect(screen.getByText("바로 실행할 수 있어요")).toBeVisible();
  });

  it("opens the sheet from a card, edits the step and writes it back", async () => {
    await openRecorded();
    fireEvent.click(within(cards()[0]).getByText("open_shop"));
    const sheet = within(screen.getByRole("dialog", { name: "1번 스텝 편집" }));
    expect(screen.getByRole("dialog")).toHaveAttribute("aria-modal", "true");
    expect(sheet.getByLabelText("스텝 이름")).toHaveFocus();
    expect(sheet.getByRole("img", { name: "이 스텝에서 누를 버튼" })).toBeInTheDocument();
    expect(sheet.getByLabelText("가로 위치 (%)")).toHaveValue(12.3456);
    fireEvent.change(sheet.getByLabelText("스텝 이름"), { target: { value: "상점 열기" } });
    fireEvent.click(sheet.getByRole("button", { name: "긴 로딩 20초" }));
    fireEvent.click(sheet.getByRole("button", { name: "screen_02" }));
    fireEvent.click(sheet.getByRole("switch", { name: "OCR 비교" }));
    fireEvent.change(sheet.getByLabelText("기대 텍스트"), { target: { value: "100 G" } });
    fireEvent.click(sheet.getByRole("button", { name: "스텝 적용하기" }));
    expect(screen.queryByRole("dialog")).toBeNull();
    expect(model(source()).steps[0]).toMatchObject({
      name: "상점 열기", timeoutS: 20, expectedAfterStates: ["screen_01", "screen_02"], action: { nx: 0.123456, ny: 0.8 },
      watchRegions: [{ checkVisual: true, checkOcr: false, expectedText: "100 G" }],
    });
    expect(screen.getByText("저장 전이에요")).toBeVisible();
  });

  it("changes nothing when a step is applied as is, and closes with Escape", async () => {
    await openRecorded();
    click("1번 스텝 편집");
    click("스텝 적용하기");
    expect(source()).toBe(RECORDED);
    const opener = screen.getByRole("button", { name: "2번 스텝 편집" });
    opener.focus();
    fireEvent.click(opener);
    fireEvent.keyDown(document, { key: "Escape" });
    expect(screen.queryByRole("dialog")).toBeNull();
    expect(opener).toHaveFocus();
  });

  it("adds a step through the sheet and explains missing answers in place", async () => {
    await openRecorded();
    const save = vi.spyOn(api, "saveScenario");
    click("새 스텝 추가하기");
    const sheet = within(screen.getByRole("dialog", { name: "새 스텝 추가" }));
    fireEvent.click(sheet.getByRole("button", { name: "스텝 적용하기" }));
    expect(sheet.getByRole("alert")).toHaveTextContent("스텝 이름을 입력해 주세요.");
    fireEvent.change(sheet.getByLabelText("스텝 이름"), { target: { value: "뒤로" } });
    fireEvent.click(sheet.getByRole("button", { name: "키 입력" }));
    fireEvent.click(sheet.getByRole("button", { name: "스텝 적용하기" }));
    expect(sheet.getByRole("alert")).toHaveTextContent("다음에 열릴 화면");
    // Ctrl+S must not save the document without the edits still open in the sheet.
    fireEvent(window, new Event(SHORTCUT_SAVE_EVENT));
    expect(save).not.toHaveBeenCalled();
    fireEvent.change(sheet.getByLabelText(/화면 이름 직접 입력/), { target: { value: "lobby" } });
    expect(sheet.getByText(/아직 등록되지 않은 화면/)).toBeVisible();
    fireEvent.click(sheet.getByRole("button", { name: "스텝 적용하기" }));
    expect(model(source()).steps[2]).toMatchObject({ name: "뒤로", action: { kind: "keyevent", keycode: "BACK" }, expectedAfterStates: ["lobby"], timeoutS: 8 });
    expect(within(cards()[2]).getByText("뒤로가기")).toBeVisible();
  });

  it("moves, duplicates, deletes and restores steps from the card buttons", async () => {
    await openRecorded();
    expect(screen.getByRole("button", { name: "1번 스텝 위로 이동" })).toBeDisabled();
    click("1번 스텝 아래로 이동");
    expect(stepNames(source())).toEqual(["buy_sword", "open_shop"]);
    // "Down" is disabled on the last card, so focus stays with the moved step on its "up" button.
    expect(screen.getByRole("button", { name: "2번 스텝 위로 이동" })).toHaveFocus();
    click("2번 스텝 위로 이동");
    expect(source()).toBe(RECORDED);
    click("1번 스텝 복제");
    expect(stepNames(source())).toEqual(["open_shop", "open_shop_copy", "buy_sword"]);
    click("2번 스텝 삭제");
    expect(source()).toBe(RECORDED);
    click("되돌리기");
    expect(stepNames(source())).toEqual(["open_shop", "open_shop_copy", "buy_sword"]);
    expect(screen.queryByRole("button", { name: "되돌리기" })).toBeNull();
  });

  it("toggles popup presets and ignore masks with one click", async () => {
    await openRecorded();
    click("오늘 하루 보지 않기");
    expect(source()).toContain('ocr_text: "오늘 하루 보지 않기"');
    expect(screen.getByRole("button", { name: "오늘 하루 보지 않기" })).toHaveAttribute("aria-pressed", "true");
    click("오늘 하루 보지 않기");
    expect(source()).toBe(RECORDED);
    click("+ 상단 상태바 4%");
    click("상단 상태바 4% 제외 끄기");
    expect(source()).toBe(RECORDED);
  });
});

describe("run now handoff", () => {
  const runButton = () => screen.getByRole("button", { name: /^(저장하고 실행|실행하기)$/ });
  const handedOff = () => window.sessionStorage.getItem(LIVE_PRESELECT_SCENARIO_KEY);

  async function renderDemo(existing: string[] = []) {
    vi.spyOn(api, "listScenarios").mockResolvedValue(existing.map(listItem));
    render(<ScenariosView project={{ id: "p-1", slug: "alpha", name: "Alpha" } as Project} />);
    await waitFor(() => expect(screen.queryAllByRole("button", { name: /\.yaml/ })).toHaveLength(existing.length));
    expect(runButton()).toBeDisabled();
    fireEvent.click(screen.getByRole("button", { name: "예제로 시작" }));
  }

  it("saves an unsaved scenario first, then opens Live QA in the same project", async () => {
    const save = vi.spyOn(api, "saveScenario").mockResolvedValue(detail("demo_star_tap.yaml", DEMO_PRESET));
    await renderDemo();
    fireEvent.click(runButton());
    await waitFor(() => expect(window.location.hash).toBe("#/live?project=p-1"));
    expect(save).toHaveBeenCalledWith("demo_star_tap.yaml", DEMO_PRESET, undefined, "alpha");
    const payload = JSON.parse(handedOff() || "null") as { filename: string; slug: string; savedAt: number } | null;
    expect(payload?.filename).toBe("demo_star_tap.yaml");
    expect(payload?.slug).toBe("alpha");
    expect(typeof payload?.savedAt).toBe("number");
    fireEvent.click(runButton());
    expect(save).toHaveBeenCalledTimes(1);
  });

  it("stays on the page when saving fails or an overwrite is declined", async () => {
    const save = vi.spyOn(api, "saveScenario").mockRejectedValue(new Error("검증 실패"));
    const confirm = vi.spyOn(window, "confirm").mockReturnValue(false);
    await renderDemo(["demo_star_tap.yaml"]);
    fireEvent.click(runButton());
    expect(confirm).toHaveBeenCalledTimes(1);
    expect(save).not.toHaveBeenCalled();
    confirm.mockReturnValue(true);
    fireEvent.click(runButton());
    expect(await screen.findByRole("alert")).toHaveTextContent("검증 실패");
    expect([handedOff(), window.location.hash]).toEqual([null, ""]);
  });

  function renderRuns(scenarios: string[], slug = "") {
    vi.spyOn(api, "listScenarios").mockResolvedValue(scenarios.map(listItem));
    vi.spyOn(api, "listQaRuns").mockResolvedValue({ items: [], latest_baselines: {} } as never);
    vi.spyOn(api, "getScenario").mockResolvedValue(detail("x.yaml", RECORDED));
    const noop = () => {};
    return renderHook(() => useLiveRuns({
      slug, selectedSerial: "", activePlatform: "android", packageName: "",
      setBusyAction: noop, setError: noop, setNotice: noop, onReportReady: noop, onRefreshFrame: noop,
    }));
  }

  it("preselects the handed-off scenario in Live QA exactly once for the matching project", async () => {
    window.sessionStorage.setItem(LIVE_PRESELECT_SCENARIO_KEY, JSON.stringify({ filename: "b.yaml", slug: "alpha", savedAt: Date.now() }));
    const { result } = renderRuns(["a.yaml", "b.yaml"], "alpha");
    await waitFor(() => expect(result.current.selectedScenario).toBe("b.yaml"));
    expect(handedOff()).toBeNull();
  });

  it("clears the stale key when the handed-off scenario is not listed", async () => {
    window.sessionStorage.setItem(LIVE_PRESELECT_SCENARIO_KEY, JSON.stringify({ filename: "gone.yaml", slug: "", savedAt: Date.now() }));
    const { result } = renderRuns(["a.yaml", "b.yaml"], "");
    await waitFor(() => expect(result.current.selectedScenario).toBe("a.yaml"));
    expect(handedOff()).toBeNull();
  });

  it("ignores and discards a handoff stored for a different project slug or expired TTL", async () => {
    window.sessionStorage.setItem(LIVE_PRESELECT_SCENARIO_KEY, JSON.stringify({ filename: "b.yaml", slug: "other-project", savedAt: Date.now() }));
    const { result: wrongSlug } = renderRuns(["a.yaml", "b.yaml"], "alpha");
    await waitFor(() => expect(wrongSlug.current.selectedScenario).toBe("a.yaml"));
    expect(handedOff()).toBeNull();

    window.sessionStorage.setItem(LIVE_PRESELECT_SCENARIO_KEY, JSON.stringify({ filename: "b.yaml", slug: "alpha", savedAt: Date.now() - 10 * 60 * 1000 }));
    const { result: expired } = renderRuns(["a.yaml", "b.yaml"], "alpha");
    await waitFor(() => expect(expired.current.selectedScenario).toBe("a.yaml"));
    expect(handedOff()).toBeNull();
  });
});
