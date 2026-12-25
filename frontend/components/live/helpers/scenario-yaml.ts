/** 시나리오 문서(YAML/JSON) 편집·해석: watch/ignore 영역 추가, 스케일·방향 설정, 오버레이 추출. 새 시나리오 키 편집기는 여기에 추가합니다. */
import type { RoiRect, ScenarioFormat, ScenarioUiScaleMode } from "../../../lib/types";
import { appendIgnoreRegionEntry, appendStepWatchRegion, setTopLevelValue, type IgnoreRegionEntry } from "../../scenarios/scenario-document";
import type { CanvasOverlayItem, CanvasOverlayKind, NormalizedRect } from "./geometry";
import { scenarioVersionJson, type DeviceTraits } from "./scenario-devices";

export interface WatchRegionDraft {
  name: string;
  region: RoiRect;
  check_visual: boolean;
  visual_threshold: number;
  check_ocr: boolean;
  expected_text: string;
  expect_change: boolean;
}

/**
 * Append a watch_region to the selected step (1-based; defaults to last step) of a YAML or JSON scenario.
 * Keeps existing formatting untouched outside the target step.
 */
export function appendWatchRegionToScenario(
  content: string,
  format: ScenarioFormat,
  draft: WatchRegionDraft,
  targetStepIndex?: number,
): string {
  if (!draft.name.trim()) throw new Error("감시 영역(ROI) 이름을 입력해 주세요.");
  const { x, y, width, height } = draft.region;
  const expected = draft.expected_text.trim();
  return appendStepWatchRegion(content, format, [
    `- name: ${JSON.stringify(draft.name.trim())}`,
    `  region: { x: ${Math.round(x)}, y: ${Math.round(y)}, width: ${Math.round(width)}, height: ${Math.round(height)} }`,
    `  check_visual: ${draft.check_visual ? "true" : "false"}`,
    `  visual_threshold: ${Number.isFinite(draft.visual_threshold) ? draft.visual_threshold : 0.98}`,
    `  check_ocr: ${draft.check_ocr ? "true" : "false"}`,
    ...(expected ? [`  expected_text: ${JSON.stringify(expected)}`] : []),
    ...(draft.expect_change ? ["  expect_change: true"] : []),
  ], targetStepIndex);
}

/** Normalized (0..1) ignore-mask preset; `name` is a UI label only and is written as a YAML comment, never as a key. */
export interface IgnoreRegionPreset {
  name: string;
  nx: number;
  ny: number;
  nw: number;
  nh: number;
}

/** Pixel-space ignore mask (e.g. the currently selected ROI). */
export interface PixelIgnoreRegion {
  name: string;
  region: RoiRect;
}

export type IgnoreRegionDraft = IgnoreRegionPreset | PixelIgnoreRegion;

export const IGNORE_REGION_PRESETS = {
  status_bar: { name: "status_bar", nx: 0, ny: 0, nw: 1, nh: 0.04 },
  home_indicator: { name: "home_indicator", nx: 0, ny: 0.965, nw: 1, nh: 0.035 },
} as const satisfies Record<string, IgnoreRegionPreset>;

export type ScenarioOrientation = "any" | "landscape" | "portrait";
const ORIENTATIONS: readonly ScenarioOrientation[] = ["any", "landscape", "portrait"];

function isPreset(draft: IgnoreRegionDraft): draft is IgnoreRegionPreset {
  return "nx" in draft;
}

function assertUnit(value: number, label: string): void {
  if (!Number.isFinite(value) || value < 0 || value > 1) throw new Error(`${label} 값은 0~1 사이여야 합니다.`);
}

function ignoreEntry(draft: IgnoreRegionDraft): IgnoreRegionEntry {
  if (isPreset(draft)) {
    [draft.nx, draft.ny, draft.nw, draft.nh].forEach(v => assertUnit(v, "Ignore 영역"));
    if (draft.nw <= 0 || draft.nh <= 0 || draft.nx + draft.nw > 1 + 1e-9 || draft.ny + draft.nh > 1 + 1e-9) throw new Error("Ignore 영역이 화면 범위를 벗어났습니다.");
    return { normalized_region: { x: draft.nx, y: draft.ny, width: draft.nw, height: draft.nh } };
  }
  const r = draft.region;
  const region = { x: Math.max(0, Math.round(r.x)), y: Math.max(0, Math.round(r.y)), width: Math.max(1, Math.round(r.width)), height: Math.max(1, Math.round(r.height)) };
  return { region };
}

function parseJsonScenario(content: string): Record<string, unknown> {
  const parsed: unknown = JSON.parse(content);
  if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) throw new Error("JSON 시나리오 최상위는 객체여야 합니다.");
  return parsed as Record<string, unknown>;
}

/**
 * Append a scenario-level `ignore_regions` mask (YAML or JSON). Returns the content unchanged when an
 * identical mask already exists. The preset name is kept as a YAML comment because the loader rejects extra keys.
 */
export function appendIgnoreRegionToScenario(content: string, format: ScenarioFormat, region: IgnoreRegionDraft): string {
  return appendIgnoreRegionEntry(content, format, ignoreEntry(region), region.name);
}

export const UI_SCALE_MODE_LABELS: Record<ScenarioUiScaleMode, string> = {
  stretch: "독립 축 맞춤 (stretch · 기본)",
  match_width: "너비 기준 (match_width)",
  match_height: "높이 기준 (match_height)",
  expand: "확장 (expand · Unity)",
  shrink: "축소 (shrink · Unity)",
  letterbox: "레터박스 (letterbox)",
};

export const UI_SCALE_MODE_OPTIONS: ReadonlyArray<{ value: ScenarioUiScaleMode; label: string }> = (
  Object.keys(UI_SCALE_MODE_LABELS) as ScenarioUiScaleMode[]
).map(value => ({ value, label: UI_SCALE_MODE_LABELS[value] }));

const UI_SCALE_MODES: readonly ScenarioUiScaleMode[] = Object.keys(UI_SCALE_MODE_LABELS) as ScenarioUiScaleMode[];

/** Set the scenario-level `ui_scale_mode` (YAML or JSON), replacing an existing value. */
export function setUiScaleModeInScenario(content: string, format: ScenarioFormat, mode: ScenarioUiScaleMode): string {
  if (!UI_SCALE_MODES.includes(mode)) throw new Error(`지원하지 않는 UI 스케일 모드입니다: ${String(mode)}`);
  return setTopLevelValue(content, format, "ui_scale_mode", mode);
}

/** Set the scenario-level `expected_orientation` (YAML or JSON), replacing an existing value. */
export function setExpectedOrientationInScenario(content: string, format: ScenarioFormat, orientation: ScenarioOrientation): string {
  if (!ORIENTATIONS.includes(orientation)) throw new Error(`지원하지 않는 화면 방향입니다: ${String(orientation)}`);
  return setTopLevelValue(content, format, "expected_orientation", orientation);
}

const RECT_KEYS = ["x", "y", "width", "height"] as const;

function rectFromRecord(value: unknown): NormalizedRect | null {
  if (!value || typeof value !== "object") return null;
  const obj = value as Record<string, unknown>;
  const nums = RECT_KEYS.map(k => obj[k]);
  if (!nums.every(n => typeof n === "number" && Number.isFinite(n))) return null;
  const [x, y, width, height] = nums as number[];
  return { x, y, width, height };
}

/** Extract `{ x, y, width, height }` from a YAML flow/block snippet (numbers only). */
function rectFromYamlText(text: string): NormalizedRect | null {
  const found: Partial<Record<(typeof RECT_KEYS)[number], number>> = {};
  for (const m of text.matchAll(/(?:^|[\s{,])(x|y|width|height)\s*:\s*(-?\d+(?:\.\d+)?)/g)) {
    const k = m[1] as (typeof RECT_KEYS)[number];
    if (found[k] === undefined) found[k] = Number(m[2]);
  }
  return RECT_KEYS.every(k => found[k] !== undefined) ? (found as NormalizedRect) : null;
}

function regionOverlay(kind: CanvasOverlayKind, label: string, obj: Record<string, unknown>): CanvasOverlayItem | null {
  const normalized = rectFromRecord(obj.normalized_region);
  if (normalized) return { kind, label, normalizedRegion: normalized };
  const pixel = rectFromRecord(obj.region);
  if (pixel) return { kind, label, region: pixel };
  if (kind === "ignore") {
    const bare = rectFromRecord(obj);
    if (bare) return obj.normalized === true ? { kind, label, normalizedRegion: bare } : { kind, label, region: bare };
  }
  return null;
}

function parseJsonOverlays(content: string): CanvasOverlayItem[] {
  const doc = parseJsonScenario(content);
  const items: CanvasOverlayItem[] = [];
  const records = (value: unknown) => (Array.isArray(value) ? value.filter((v): v is Record<string, unknown> => !!v && typeof v === "object") : []);
  records(doc.steps).forEach(step => records(step.watch_regions).forEach(w => {
    const item = regionOverlay("watch", typeof w.name === "string" ? w.name : "watch", w);
    if (item) items.push(item);
  }));
  records(doc.states).forEach(state => records(state.anchors).forEach(a => {
    const item = regionOverlay("anchor", typeof a.name === "string" ? a.name : "anchor", a);
    if (item) items.push(item);
  }));
  records(doc.ignore_regions).forEach((r, i) => {
    const item = regionOverlay("ignore", `ignore #${i + 1}`, r);
    if (item) items.push(item);
  });
  return items;
}

const SECTION_RE = /^(\s*)(?:-\s+)?(watch_regions|anchors|ignore_regions):\s*(?:#.*)?$/;
const REGION_KEY_RE = /(?:^|[\s{,-])(normalized_region|region):/;

/** Line-based YAML scan for watch_regions / anchors / ignore_regions rectangles (no YAML dependency). */
function parseYamlOverlays(content: string): CanvasOverlayItem[] {
  const lines = content.replace(/\r\n/g, "\n").split("\n");
  const items: CanvasOverlayItem[] = [];
  let section: { kind: CanvasOverlayKind; indent: number } | null = null;
  let label = "";
  let ignoreCount = 0;
  const indentOf = (line: string) => line.length - line.trimStart().length;
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith("#")) continue;
    const indent = indentOf(line);
    if (section && (indent < section.indent || (indent === section.indent && !trimmed.startsWith("- ")))) section = null;
    const header = SECTION_RE.exec(line);
    if (header) {
      section = { kind: header[2] === "watch_regions" ? "watch" : header[2] === "anchors" ? "anchor" : "ignore", indent: header[1].length };
      label = "";
      continue;
    }
    if (!section) continue;
    const nameMatch = /(?:^|[\s{,-])name:\s*("([^"]*)"|'([^']*)'|[^,}#]+)/.exec(trimmed);
    if (nameMatch) label = (nameMatch[2] ?? nameMatch[3] ?? nameMatch[1]).trim();
    const keyMatch = REGION_KEY_RE.exec(trimmed);
    const isIgnoreItem = section.kind === "ignore" && trimmed.startsWith("-");
    if (!keyMatch && !isIgnoreItem) continue;
    // Gather a block-style mapping (`region:` followed by deeper-indented x/y/width/height lines).
    let text = trimmed.replace(/\s+#.*$/, "");
    let j = i + 1;
    while (!rectFromYamlText(text) && j < lines.length && (lines[j].trim() === "" || indentOf(lines[j]) > indent) && !SECTION_RE.test(lines[j])) {
      text += ` ${lines[j].trim()}`;
      j++;
    }
    const rect = rectFromYamlText(text);
    if (!rect) continue;
    i = Math.max(i, j - 1);
    if (section.kind === "ignore") {
      ignoreCount++;
      const comment = /#\s*(.+)$/.exec(trimmed);
      const ignoreLabel = comment ? comment[1].trim() : `ignore #${ignoreCount}`;
      const normalized = keyMatch?.[1] === "normalized_region" || /normalized:\s*true/.test(text);
      items.push(normalized ? { kind: "ignore", label: ignoreLabel, normalizedRegion: rect } : { kind: "ignore", label: ignoreLabel, region: rect });
    } else {
      const fallback = section.kind === "watch" ? "watch" : "anchor";
      items.push(keyMatch?.[1] === "normalized_region"
        ? { kind: section.kind, label: label || fallback, normalizedRegion: rect }
        : { kind: section.kind, label: label || fallback, region: rect });
    }
  }
  return items;
}

/** Best-effort overlay extraction for the live canvas; malformed content yields an empty list. `device` picks its own version. */
export function parseScenarioOverlays(content: string, format: ScenarioFormat, device?: DeviceTraits): CanvasOverlayItem[] {
  try {
    const version = device ? scenarioVersionJson(content, format, device) : null;
    if (version) return parseJsonOverlays(version);
    return format === "json" ? parseJsonOverlays(content) : parseYamlOverlays(content);
  } catch {
    return [];
  }
}
