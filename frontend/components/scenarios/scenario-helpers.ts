/** 시나리오 편집기의 순수 로직: 템플릿, 필드 읽기/추가, 카드 요약(`summarizeScenarioContent`). React에 의존하지 않습니다. */
import type { ScenarioFormat, ScenarioUiScaleMode } from "../../lib/types";
import { IGNORE_REGION_PRESETS, UI_SCALE_MODE_OPTIONS, type IgnoreRegionPreset, type ScenarioOrientation } from "../live/live-helpers";
import {
  appendPopupRule,
  appendSectionItem,
  hasIgnorePresetEntry,
  parseScenarioDocumentModel,
  type ScenarioActionModel,
  type ScenarioDocumentModel,
  type ScenarioStepModel,
} from "./scenario-document";
export { UI_SCALE_MODE_OPTIONS };

export const NEW_SCENARIO_TEMPLATE = `name: new_scenario
ambiguity_margin: 0.05

states:

steps:
`;

export const DEMO_PRESET_FILENAME = "demo_star_tap.yaml";
export const DEMO_PRESET = `# 캐주얼 데모 게임 예제: 로비 -> 상점 -> 보상
# 템플릿 이미지는 scenarios/templates/ 아래에 실제 PNG로 준비해야 실행할 수 있습니다.
name: demo_star_tap
ambiguity_margin: 0.05

states:
  - name: lobby
    anchors:
      - name: play_button
        role: required
        kind: template
        template_path: templates/demo/lobby_play.png
        threshold: 0.9
      - name: lobby_title
        role: optional
        kind: ocr
        ocr_text: "STAR TAP"
        threshold: 0.8
    min_optional_matches: 0
  - name: shop
    anchors:
      - name: shop_header
        role: required
        kind: ocr
        ocr_text: "SHOP"
        threshold: 0.8
      - name: lobby_play_gone
        role: forbidden
        kind: template
        template_path: templates/demo/lobby_play.png
        threshold: 0.9
  - name: reward
    anchors:
      - name: claim_button
        role: required
        kind: template
        template_path: templates/demo/reward_claim.png
        threshold: 0.9

steps:
  - name: open_shop
    action: {kind: tap, x: 540, y: 1600}
    expected_before_states: [lobby]
    expected_after_states: [shop]
    polling: {timeout_s: 8.0, interval_s: 0.5, max_attempts: 16}
  - name: claim_reward
    action: {kind: tap, x: 540, y: 1200}
    expected_after_states: [reward]
    polling: {timeout_s: 8.0, interval_s: 0.5, max_attempts: 16}
  - name: back_to_lobby
    action: {kind: keyevent, keycode: BACK}
    expected_after_states: [lobby]
    polling: {timeout_s: 5.0, interval_s: 0.5, max_attempts: 10}
`;

export function formatOf(filename: string): ScenarioFormat { return filename.toLowerCase().endsWith(".json") ? "json" : "yaml"; }
export function cliCommand(filename: string): string { return `.\\.venv\\Scripts\\python.exe -m agent run-scenario scenarios/${filename.trim() || "<filename>"}`; }

function q(value: string): string { return JSON.stringify(value); }
export interface QuickState { state: string; anchor: string; role: "required" | "optional" | "forbidden"; kind: "template" | "ocr"; value: string; threshold: string }
export interface QuickStep { name: string; kind: "noop" | "tap" | "swipe" | "keyevent" | "text"; x: string; y: string; x2: string; y2: string; keycode: string; text: string; expected: string; timeout: string; interval: string; attempts: string }
export interface QuickPopup { name: string; kind: "template" | "ocr"; value: string; threshold: string; maxAttempts: string; nx: string; ny: string }

export function appendDismissPopup(content: string, format: ScenarioFormat, f: QuickPopup): string {
  const name = f.name.trim();
  const value = f.value.trim();
  if (!name || !value) throw new Error("팝업 이름과 감지 대상(템플릿 경로 또는 OCR 텍스트)을 입력하세요.");
  const rawThreshold = Number(f.threshold);
  const threshold = Number.isFinite(rawThreshold) && rawThreshold > 0 && rawThreshold <= 1 ? rawThreshold : 0.85;
  const rawMax = Math.round(Number(f.maxAttempts));
  const maxAttempts = Number.isFinite(rawMax) ? Math.min(3, Math.max(1, rawMax)) : 3;
  const nxTrim = f.nx.trim();
  const nyTrim = f.ny.trim();
  const hasTap = nxTrim !== "" || nyTrim !== "";
  let tap: { nx: number; ny: number } | undefined;
  if (hasTap) {
    if (nxTrim === "" || nyTrim === "") {
      throw new Error("팝업 탭 좌표(nx, ny)는 둘 다 0~1 사이 숫자로 입력하거나 둘 다 비워 두세요.");
    }
    const nx = Number(nxTrim);
    const ny = Number(nyTrim);
    if (!Number.isFinite(nx) || !Number.isFinite(ny) || nx < 0 || nx > 1 || ny < 0 || ny > 1) {
      throw new Error("팝업 탭 좌표(nx, ny)는 둘 다 0~1 사이 숫자로 입력하거나 둘 다 비워 두세요.");
    }
    tap = { nx: Number(nx.toFixed(4)), ny: Number(ny.toFixed(4)) };
  }
  return appendPopupRule(content, format, { name, kind: f.kind, value, threshold, maxAttempts, tap });
}

export function appendState(content: string, f: QuickState): string {
  return appendSectionItem(content, "yaml", "states", [
    `- name: ${q(f.state)}`,
    "  anchors:",
    `    - name: ${q(f.anchor)}`,
    `      role: ${f.role}`,
    `      kind: ${f.kind}`,
    `      ${f.kind === "template" ? "template_path" : "ocr_text"}: ${q(f.value)}`,
    `      threshold: ${Number(f.threshold) || 0.85}`,
  ]);
}
export function appendStep(content: string, f: QuickStep): string {
  const num = (v: string) => (v.trim() === "" || Number.isNaN(Number(v)) ? 0 : Number(v));
  const parts = [`kind: ${f.kind}`];
  if (f.kind === "tap") parts.push(`x: ${num(f.x)}`, `y: ${num(f.y)}`);
  if (f.kind === "swipe") parts.push(`x: ${num(f.x)}`, `y: ${num(f.y)}`, `x2: ${num(f.x2)}`, `y2: ${num(f.y2)}`, "duration_ms: 300");
  if (f.kind === "keyevent") parts.push(`keycode: ${q(f.keycode || "BACK")}`);
  if (f.kind === "text") parts.push(`text: ${q(f.text)}`);
  const expected = f.expected.split(",").map(item => item.trim()).filter(Boolean).map(q).join(", ");
  return appendSectionItem(content, "yaml", "steps", [
    `- name: ${q(f.name)}`,
    `  action: {${parts.join(", ")}}`,
    `  expected_after_states: [${expected}]`,
    `  polling: {timeout_s: ${num(f.timeout) || 10}, interval_s: ${num(f.interval) || 0.5}, max_attempts: ${Math.round(num(f.attempts)) || 20}}`,
  ]);
}

export const ORIENTATION_OPTIONS: ReadonlyArray<{ value: ScenarioOrientation; label: string }> = [
  { value: "any", label: "무관 (any)" },
  { value: "landscape", label: "가로 (landscape)" },
  { value: "portrait", label: "세로 (portrait)" },
];

/** Scenario-level `ui_scale_mode` currently written in the content, or null when absent/unparseable. */
export function readUiScaleMode(content: string, format: ScenarioFormat): ScenarioUiScaleMode | null {
  let raw: unknown = null;
  if (format === "json") {
    try {
      const parsed: unknown = JSON.parse(content);
      if (parsed && typeof parsed === "object" && !Array.isArray(parsed)) raw = (parsed as Record<string, unknown>).ui_scale_mode;
    } catch {
      return null;
    }
  } else {
    const m = /^ui_scale_mode:\s*["']?([A-Za-z_]+)["']?\s*(?:#.*)?$/m.exec(content.replace(/\r\n/g, "\n"));
    raw = m ? m[1] : null;
  }
  return UI_SCALE_MODE_OPTIONS.some(o => o.value === raw) ? (raw as ScenarioUiScaleMode) : null;
}

/** True when a top-level `ui_scale_mode` key exists (even with an unrecognised value). */
export function hasUiScaleModeKey(content: string, format: ScenarioFormat): boolean {
  if (format === "json") {
    try {
      const parsed: unknown = JSON.parse(content);
      return !!parsed && typeof parsed === "object" && !Array.isArray(parsed) && "ui_scale_mode" in parsed;
    } catch {
      return false;
    }
  }
  return /^ui_scale_mode:/m.test(content.replace(/\r\n/g, "\n"));
}

export const IGNORE_PRESET_BUTTONS: ReadonlyArray<{ preset: IgnoreRegionPreset; label: string }> = [
  { preset: IGNORE_REGION_PRESETS.status_bar, label: "상단 상태바 4%" },
  { preset: IGNORE_REGION_PRESETS.home_indicator, label: "하단 홈바 3.5%" },
];

/** Scenario-level `expected_orientation` currently written in the content, or null when absent/unparseable. */
export function readExpectedOrientation(content: string, format: ScenarioFormat): ScenarioOrientation | null {
  let raw: unknown = null;
  if (format === "json") {
    try {
      const parsed: unknown = JSON.parse(content);
      if (parsed && typeof parsed === "object" && !Array.isArray(parsed)) raw = (parsed as Record<string, unknown>).expected_orientation;
    } catch {
      return null;
    }
  } else {
    const m = /^expected_orientation:\s*["']?([A-Za-z]+)["']?\s*(?:#.*)?$/m.exec(content.replace(/\r\n/g, "\n"));
    raw = m ? m[1] : null;
  }
  return ORIENTATION_OPTIONS.some(o => o.value === raw) ? (raw as ScenarioOrientation) : null;
}

/** True when a top-level `expected_orientation` key exists (even with an unrecognised value). */
export function hasExpectedOrientationKey(content: string, format: ScenarioFormat): boolean {
  if (format === "json") {
    try {
      const parsed: unknown = JSON.parse(content);
      return !!parsed && typeof parsed === "object" && !Array.isArray(parsed) && "expected_orientation" in parsed;
    } catch {
      return false;
    }
  }
  return /^expected_orientation:/m.test(content.replace(/\r\n/g, "\n"));
}

/** True when the content already has an identical normalized ignore mask; false for unreadable content. */
export function hasIgnorePreset(content: string, format: ScenarioFormat, preset: IgnoreRegionPreset): boolean {
  return hasIgnorePresetEntry(content, format, preset);
}

export interface ScenarioStateSummary { name: string; anchorCount: number }
export interface ScenarioStepSummary {
  /** 1-based step number shown on the card. */
  index: number;
  name: string;
  actionKind: string;
  /** Readable Korean action, e.g. `탭 (540, 1600)`, `탭 (비율 50%, 80%)`, `키 BACK`. */
  actionSummary: string;
  hasTapTarget: boolean;
  expectedBeforeStates: string[];
  expectedAfterStates: string[];
  watchRegionCount: number;
  /** `polling.timeout_s`, or null when omitted (the runner then uses its default). */
  timeoutS: number | null;
}
export interface ScenarioContentSummary {
  name: string;
  states: ScenarioStateSummary[];
  steps: ScenarioStepSummary[];
  ignoreRegionCount: number;
  dismissPopupCount: number;
  lineCount: number;
  /** Why the content could not be summarized; null when the summary is usable. Not a schema validation result. */
  parseError: string | null;
}

function pointSummary(action: ScenarioActionModel, suffix: "" | "2"): string {
  const nx = action[`nx${suffix}`];
  const ny = action[`ny${suffix}`];
  if (nx !== undefined && ny !== undefined) {
    const percent = (value: number) => `${Math.round(value * 1000) / 10}%`;
    return `(비율 ${percent(nx)}, ${percent(ny)})`;
  }
  const x = action[`x${suffix}`];
  const y = action[`y${suffix}`];
  return x !== undefined && y !== undefined ? `(${x}, ${y})` : "(좌표 미지정)";
}

function summarizeAction(action: ScenarioActionModel): string {
  switch (action.kind) {
    case "tap": return `탭 ${pointSummary(action, "")}`;
    case "swipe": return `스와이프 ${pointSummary(action, "")} → ${pointSummary(action, "2")}`;
    case "keyevent": return `키 ${action.keycode.toUpperCase() || "미지정"}`;
    case "text": return `텍스트 입력 "${action.text}"`;
    case "noop": return "조작 없이 화면 확인";
    case "": return "동작 미지정";
    default: return `알 수 없는 동작 (${action.kind})`;
  }
}

function summarizeStep(step: ScenarioStepModel, position: number): ScenarioStepSummary {
  return {
    index: position + 1,
    name: step.name,
    actionKind: step.action.kind,
    actionSummary: summarizeAction(step.action),
    hasTapTarget: step.hasTapTarget,
    expectedBeforeStates: step.expectedBeforeStates,
    expectedAfterStates: step.expectedAfterStates,
    watchRegionCount: step.watchRegions.length,
    timeoutS: step.timeoutS,
  };
}

/** Same as `summarizeScenarioContent` for an already parsed model, so the page parses each edit only once. */
export function summarizeScenarioModel(model: ScenarioDocumentModel, content: string): ScenarioContentSummary {
  return {
    name: model.name,
    states: model.states.map(state => ({ name: state.name, anchorCount: state.anchorCount })),
    steps: model.steps.map(summarizeStep),
    ignoreRegionCount: model.ignoreRegions.length,
    dismissPopupCount: model.dismissPopups.length,
    lineCount: content === "" ? 0 : content.replace(/\r?\n$/, "").split("\n").length,
    parseError: model.parseError,
  };
}

/** Summarize a scenario for the visual cards. Never throws: unreadable content yields an empty summary with `parseError`. */
export function summarizeScenarioContent(content: string, format: ScenarioFormat): ScenarioContentSummary {
  return summarizeScenarioModel(parseScenarioDocumentModel(content, format), content);
}
