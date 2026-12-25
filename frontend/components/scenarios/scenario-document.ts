/**
 * 시나리오 문서 엔진: YAML/JSON을 `yaml` AST로 읽고, 주석을 보존하면서 구조화 편집합니다. React에 의존하지 않습니다.
 * - 항목 추가·최상위 값 변경: AST 위치 정보로 필요한 줄만 끼워 넣어 나머지 텍스트를 그대로 둡니다.
 * - 스텝 순서 변경·수정·복제·삭제: AST를 고친 뒤 원본의 목록 들여쓰기·괄호 여백 습관에 맞춰 다시 출력합니다.
 * 저장·실행 검증은 항상 백엔드가 담당합니다.
 */
import {
  Document, LineCounter, YAMLMap, YAMLSeq,
  isAlias, isCollection, isMap, isNode, isScalar, isSeq, parseDocument, visit,
  type Node, type Pair,
} from "yaml";
import type { ScenarioFormat } from "../../lib/types";
import type { IgnoreRegionPreset } from "../live/helpers/scenario-yaml";

type Dict = Record<string, unknown>;
type AnyMap = YAMLMap<unknown, unknown>;
type AnySeq = YAMLSeq<unknown>;

export type ScenarioActionKind = "tap" | "swipe" | "keyevent" | "text" | "noop";
export type ScenarioCoordKey = "x" | "y" | "x2" | "y2" | "nx" | "ny" | "nx2" | "ny2";

export interface ScenarioActionModel extends Partial<Record<ScenarioCoordKey, number>> {
  /** Raw `action.kind`; may be empty or unknown while drafting. */
  kind: string;
  keycode: string;
  text: string;
}
export interface ScenarioAnchorModel { name: string; role: string; kind: string; templatePath: string | null; ocrText: string | null }
export interface ScenarioStateModel { name: string; anchors: ScenarioAnchorModel[]; anchorCount: number; /** First anchor image, used as the screen thumbnail. */ templatePath: string | null }
export interface ScenarioWatchRegionModel { name: string; checkVisual: boolean; checkOcr: boolean; expectedText: string }
export interface ScenarioStepModel {
  name: string;
  action: ScenarioActionModel;
  hasTapTarget: boolean;
  tapTargetTemplatePath: string | null;
  expectedBeforeStates: string[];
  expectedAfterStates: string[];
  watchRegions: ScenarioWatchRegionModel[];
  /** `polling.timeout_s`, or null when omitted (the runner then uses its default). */
  timeoutS: number | null;
}
export interface ScenarioDocumentModel {
  name: string;
  states: ScenarioStateModel[];
  steps: ScenarioStepModel[];
  ignoreRegions: Dict[];
  dismissPopups: Array<{ name: string; ocrText: string | null; templatePath: string | null }>;
  expectedOrientation: string | null;
  uiScaleMode: string | null;
  /** Why the content could not be read; null when usable. Not a schema validation result. */
  parseError: string | null;
}

/** Omitted fields stay untouched. Pixel and normalized coordinates are mutually exclusive; the given unit wins. */
export interface ScenarioActionPatch extends Partial<Record<ScenarioCoordKey, number>> { kind?: ScenarioActionKind; keycode?: string; text?: string }
export interface ScenarioWatchRegionPatch { index: number; checkVisual?: boolean; checkOcr?: boolean; /** "" removes the key. */ expectedText?: string }
export interface ScenarioStepPatch {
  name?: string;
  action?: ScenarioActionPatch;
  expectedAfterStates?: string[];
  /** null removes `polling.timeout_s` so the runner default applies. */
  timeoutS?: number | null;
  watchRegions?: ScenarioWatchRegionPatch[];
}

/* ---------- 값 읽기 ---------- */

const isDict = (value: unknown): value is Dict => !!value && typeof value === "object" && !Array.isArray(value);
const asDict = (value: unknown): Dict => (isDict(value) ? value : {});
const asText = (value: unknown): string => (typeof value === "string" || typeof value === "number" || typeof value === "boolean" ? String(value) : "");
const asTextOrNull = (value: unknown): string | null => asText(value) || null;
const asTextList = (value: unknown): string[] => (Array.isArray(value) ? value.map(asText).filter(Boolean) : []);
const asNumber = (value: unknown): number | undefined => (typeof value === "number" && Number.isFinite(value) ? value : undefined);
/** The backend reads YAML 1.1, where plain `on`/`off`/`yes`/`no` are booleans too. */
function asFlag(value: unknown, fallback: boolean): boolean {
  if (typeof value === "boolean") return value;
  if (typeof value !== "string") return fallback;
  return /^(?:on|yes)$/i.test(value) ? true : /^(?:off|no)$/i.test(value) ? false : fallback;
}
const COORD_KEYS: readonly ScenarioCoordKey[] = ["x", "y", "x2", "y2", "nx", "ny", "nx2", "ny2"];

/** A missing or empty section is fine while drafting; any other non-list value cannot be edited as cards. */
function sectionList(doc: Dict, key: string): unknown[] {
  const value = doc[key];
  if (value === undefined || value === null) return [];
  if (!Array.isArray(value)) throw new Error(`${key}는 목록이어야 합니다.`);
  return value;
}

/* ---------- 문서 열기·출력 ---------- */

interface OpenedScenario { doc: Document; root: AnyMap; data: Dict; text: string; format: ScenarioFormat }

const YAML_REASONS: Record<string, string> = {
  TAB_AS_INDENT: "들여쓰기에 탭을 사용할 수 없습니다",
  DUPLICATE_KEY: "같은 이름의 항목이 두 번 있습니다",
  MULTIPLE_DOCS: "여러 문서(---)가 들어 있는 파일은 지원하지 않습니다",
  TAG_RESOLVE_FAILED: "지원하지 않는 태그(!)입니다",
  BAD_INDENT: "들여쓰기나 괄호 짝이 맞지 않습니다",
  MISSING_CHAR: "따옴표·괄호·목록 기호(-) 중 빠진 것이 있습니다",
  RESOURCE_EXHAUSTION: "구조가 너무 깊게 중첩되어 있습니다",
};

function openScenario(content: string, format: ScenarioFormat, allowEmpty = true): OpenedScenario {
  const text = content.replace(/\r\n/g, "\n");
  let doc: Document;
  let data: unknown;
  if (format === "json") {
    try { data = JSON.parse(text); } catch (e) { throw new Error(`JSON 문법 오류: ${e instanceof Error ? e.message : String(e)}`); }
    doc = new Document(data);
  } else {
    const lineCounter = new LineCounter();
    doc = parseDocument(text, { merge: true, prettyErrors: false, logLevel: "error", lineCounter }) as unknown as Document;
    const problem = doc.errors[0] ?? doc.warnings.find(w => w.code === "TAG_RESOLVE_FAILED");
    if (problem) throw new Error(`YAML 문법 오류 (${lineCounter.linePos(problem.pos[0]).line}번째 줄 근처): ${YAML_REASONS[problem.code] ?? problem.message}`);
    try { data = doc.toJS(); } catch (e) { throw new Error(`YAML 별칭(*)을 해석할 수 없습니다: ${e instanceof Error ? e.message : String(e)}`); }
    if (allowEmpty && data === null) {
      doc.contents = new YAMLMap(doc.schema);
      data = {};
    }
  }
  if (!isDict(data) || !isMap(doc.contents)) throw new Error("시나리오 최상위는 `이름: 값` 형태(객체)여야 합니다.");
  return { doc, root: doc.contents as AnyMap, data, text, format };
}

const lineStart = (text: string, offset: number) => text.lastIndexOf("\n", offset - 1) + 1;
const columnOf = (text: string, offset: number) => offset - lineStart(text, offset);
const keyText = (pair: Pair) => (isScalar(pair.key) ? String(pair.key.value) : String(pair.key));
const findPair = (map: AnyMap, key: string) => map.items.find(pair => keyText(pair as Pair) === key) as Pair | undefined;
const rangeOf = (node: unknown) => (isNode(node) ? node.range ?? null : null);

/** Recorder exports (`yaml.safe_dump`) put `-` at the parent key's column; hand-written files usually indent by two. */
function usesIndentedLists({ root, text }: OpenedScenario): boolean {
  for (const pair of root.items as Pair[]) {
    const range = rangeOf(pair.value);
    if (isSeq(pair.value) && !pair.value.flow && pair.value.items.length > 0 && range) return columnOf(text, range[0]) > 0;
  }
  return true;
}

function render(opened: OpenedScenario): string {
  if (opened.format === "json") return `${JSON.stringify(opened.doc.toJS(), null, 2)}\n`;
  const count = (re: RegExp) => opened.text.match(re)?.length ?? 0;
  const result = opened.doc.toString({
    lineWidth: 0,
    nullStr: "",
    indentSeq: usesIndentedLists(opened),
    flowCollectionPadding: count(/\{ +\S/g) > count(/\{[^\s}]/g),
  });
  return result.endsWith("\n") ? result : `${result}\n`;
}

/** Replace `*alias` nodes with copies so steps can be moved or removed without breaking references. */
function expandAliases(doc: Document): void {
  let found = false;
  visit(doc, { Alias: () => { found = true; return visit.BREAK; } });
  if (!found) return;
  visit(doc, { Alias: (_key, node) => (node.resolve(doc)?.clone() as Node | undefined) ?? undefined });
  visit(doc, { Node: (_key, node) => { if (!isAlias(node)) delete node.anchor; } });
}

/** `yes`, `12:30`, `2026-01-01` … would change type in the backend's YAML 1.1 reader, so only obvious words stay unquoted. */
const PLAIN_SAFE_RE = /^[A-Za-z_가-힣][\w가-힣-]*(?: [\w가-힣-]+)*$/;
const YAML_RESERVED_RE = /^(?:y|n|yes|no|on|off|true|false|null)$/i;

function newScalar(doc: Document, value: string | number | boolean): Node {
  const node = doc.createNode(value) as unknown as Node;
  if (typeof value === "string" && isScalar(node)) node.type = PLAIN_SAFE_RE.test(value) && !YAML_RESERVED_RE.test(value) ? "PLAIN" : "QUOTE_DOUBLE";
  return node;
}

/** Set a scalar in place (keeping its trailing comment); equal values are left byte-identical. */
function setScalar(doc: Document, map: AnyMap, key: string, value: string | number | boolean): void {
  const current = map.get(key, true);
  if (isScalar(current)) {
    if (current.value === value || (typeof value === "string" && asText(current.value) === value && value !== "")) return;
    const next = newScalar(doc, value);
    if (isScalar(next)) {
      current.value = value;
      delete current.source;
      const keepsQuotes = current.type === "QUOTE_DOUBLE" || current.type === "QUOTE_SINGLE";
      if (typeof value !== "string" || !keepsQuotes) current.type = next.type;
      return;
    }
  }
  map.set(key, newScalar(doc, value));
}

function createFlowMap(doc: Document): AnyMap {
  const map = new YAMLMap(doc.schema);
  map.flow = true;
  return map;
}

/** Child map for `key`, created in compact `{...}` style when missing. */
function childMap(doc: Document, map: AnyMap, key: string): AnyMap {
  const current = map.get(key, true);
  if (isMap(current)) return current as AnyMap;
  const created = createFlowMap(doc);
  map.set(key, created);
  return created;
}

/* ---------- 모델 ---------- */

function readAnchor(raw: unknown): ScenarioAnchorModel {
  const anchor = asDict(raw);
  return {
    name: asText(anchor.name),
    role: asText(anchor.role) || "required",
    kind: asText(anchor.kind) || "template",
    templatePath: asTextOrNull(anchor.template_path),
    ocrText: asTextOrNull(anchor.ocr_text),
  };
}

function readStep(raw: unknown): ScenarioStepModel {
  const step = asDict(raw);
  const action = asDict(step.action);
  const model: ScenarioActionModel = { kind: asText(action.kind), keycode: asText(action.keycode), text: asText(action.text) };
  for (const key of COORD_KEYS) {
    const value = asNumber(action[key]);
    if (value !== undefined) model[key] = value;
  }
  return {
    name: asText(step.name),
    action: model,
    hasTapTarget: isDict(step.tap_target),
    tapTargetTemplatePath: asTextOrNull(asDict(step.tap_target).template_path),
    expectedBeforeStates: asTextList(step.expected_before_states),
    expectedAfterStates: asTextList(step.expected_after_states),
    watchRegions: (Array.isArray(step.watch_regions) ? step.watch_regions : []).map(item => {
      const watch = asDict(item);
      return { name: asText(watch.name), checkVisual: asFlag(watch.check_visual, true), checkOcr: asFlag(watch.check_ocr, true), expectedText: asText(watch.expected_text) };
    }),
    timeoutS: asNumber(asDict(step.polling).timeout_s) ?? null,
  };
}

/** The page asks several questions about the same text on every render; remember the latest answer. */
let latest: { content: string; format: ScenarioFormat; model: ScenarioDocumentModel } | null = null;

/** Read a scenario for the visual builder (treat the result as read-only). Never throws: unreadable content yields an empty model with `parseError`. */
export function parseScenarioDocumentModel(content: string, format: ScenarioFormat): ScenarioDocumentModel {
  if (latest?.content !== content || latest.format !== format) latest = { content, format, model: readModel(content, format) };
  return latest.model;
}

function readModel(content: string, format: ScenarioFormat): ScenarioDocumentModel {
  try {
    const { data } = openScenario(content, format, false);
    return {
      name: asText(data.name),
      states: sectionList(data, "states").map(raw => {
        const state = asDict(raw);
        const anchors = (Array.isArray(state.anchors) ? state.anchors : []).map(readAnchor);
        return { name: asText(state.name), anchors, anchorCount: anchors.length, templatePath: anchors.find(a => a.templatePath)?.templatePath ?? null };
      }),
      steps: sectionList(data, "steps").map(readStep),
      ignoreRegions: sectionList(data, "ignore_regions").map(asDict),
      dismissPopups: sectionList(data, "dismiss_popups").map(raw => {
        const anchor = readAnchor(asDict(raw).anchor);
        return { name: asText(asDict(raw).name), ocrText: anchor.ocrText, templatePath: anchor.templatePath };
      }),
      expectedOrientation: asTextOrNull(data.expected_orientation),
      uiScaleMode: asTextOrNull(data.ui_scale_mode),
      parseError: null,
    };
  } catch (e) {
    return { name: "", states: [], steps: [], ignoreRegions: [], dismissPopups: [], expectedOrientation: null, uiScaleMode: null, parseError: e instanceof Error ? e.message : String(e) };
  }
}

/* ---------- 항목 추가 (필요한 줄만 삽입) ---------- */

/** Offset just past the last real character of a block node (comments and trailing newlines excluded). */
function contentEnd(node: unknown, text: string, fallback: number): number {
  if (isCollection(node) && !node.flow && node.items.length > 0) {
    const last = node.items[node.items.length - 1];
    if (isMap(node)) {
      const pair = last as Pair;
      return contentEnd(pair.value, text, contentEnd(pair.key, text, fallback));
    }
    return contentEnd(last, text, fallback);
  }
  const range = rangeOf(node);
  if (!range) return fallback;
  let end = range[1];
  while (end > range[0] && /\s/.test(text[end - 1])) end--;
  return Math.max(end, fallback);
}

/** Start of the line after `end`, also skipping comment lines that belong to that item (indented deeper than `column`). */
function nextLineAfter(text: string, end: number, column: number): number {
  let at = text.indexOf("\n", end);
  if (at < 0) return text.length;
  at++;
  for (;;) {
    const comment = /^( *)#[^\n]*(?:\n|$)/.exec(text.slice(at, at + 2000));
    if (!comment || comment[1].length <= column) return at;
    at += comment[0].length;
  }
}

function insertLines(text: string, at: number, lines: readonly string[]): string {
  const head = text.slice(0, at);
  return `${head}${head && !head.endsWith("\n") ? "\n" : ""}${lines.join("\n")}\n${text.slice(at)}`;
}

interface AppendTarget {
  /** Step index whose child list is edited; omit for a top-level section. */
  stepIndex?: number;
  key: string;
  /** Create a missing top-level section in front of states/steps instead of at the end of the file. */
  beforeStates?: boolean;
}

function ownerMap({ root, doc }: OpenedScenario, stepIndex: number | undefined): AnyMap | null {
  if (stepIndex === undefined) return root;
  const steps = root.get("steps", true);
  const step = isSeq(steps) ? steps.items[stepIndex] : undefined;
  const resolved = isAlias(step) ? step.resolve(doc) : step;
  return isMap(resolved) ? (resolved as AnyMap) : null;
}

function spliceItem(opened: OpenedScenario, owner: AnyMap, target: AppendTarget, item: readonly string[]): string | null {
  const { text, root } = opened;
  if (owner.flow || (target.stepIndex !== undefined && owner.items.length === 0)) return null;
  const firstKey = rangeOf((owner.items[0] as Pair | undefined)?.key);
  const ownerColumn = target.stepIndex === undefined ? 0 : firstKey ? columnOf(text, firstKey[0]) : -1;
  if (ownerColumn < 0) return null;
  const listColumn = ownerColumn + (usesIndentedLists(opened) ? 2 : 0);
  const at = (column: number, lines: readonly string[]) => lines.map(line => `${" ".repeat(column)}${line}`);
  const pair = findPair(owner, target.key);

  if (!pair) {
    const block = [...at(ownerColumn, [`${target.key}:`]), ...at(listColumn, item)];
    if (target.stepIndex !== undefined) return insertLines(text, nextLineAfter(text, contentEnd(owner, text, 0), ownerColumn - 1), block);
    const anchor = target.beforeStates ? (root.items as Pair[]).find(p => ["states", "steps"].includes(keyText(p))) : undefined;
    const anchorRange = rangeOf(anchor?.key);
    if (anchorRange) {
      const start = lineStart(text, anchorRange[0]);
      // Files that separate sections with blank lines keep doing so; compact recorder output stays compact.
      return insertLines(text, start, /\n[ \t]*\n$/.test(text.slice(0, start)) ? [...block, ""] : block);
    }
    if (target.beforeStates) return insertLines(text.trimEnd(), text.trimEnd().length, block);
    return insertLines(text, text.length, text.trim() ? ["", ...block] : block);
  }

  const keyRange = rangeOf(pair.key);
  const valueRange = rangeOf(pair.value);
  if (!keyRange) return null;
  if (isSeq(pair.value) && !pair.value.flow && pair.value.items.length > 0 && valueRange) {
    const column = columnOf(text, valueRange[0]);
    return insertLines(text, nextLineAfter(text, contentEnd(pair.value, text, 0), column), at(column, item));
  }
  const isEmptyList = isSeq(pair.value) && pair.value.items.length === 0;
  const isNull = pair.value === null || (isScalar(pair.value) && pair.value.value === null);
  if (!isEmptyList && !isNull) return null;
  // `key:` / `key: []` / `key: null` -> keep the header (and its comment), drop the placeholder value.
  const cleared = valueRange && valueRange[1] > valueRange[0]
    ? `${text.slice(0, valueRange[0]).trimEnd()}${text.slice(valueRange[1])}`
    : text;
  return insertLines(cleared, nextLineAfter(cleared, keyRange[1], Number.MAX_SAFE_INTEGER), at(listColumn, item));
}

const countItems = (data: Dict, target: AppendTarget): number => {
  const owner = target.stepIndex === undefined ? data : asDict((Array.isArray(data.steps) ? data.steps : [])[target.stepIndex]);
  const list = owner[target.key];
  return Array.isArray(list) ? list.length : 0;
};

/**
 * Append one list item, given as unindented YAML lines (`- name: …`). The new lines follow the file's own list
 * indentation; layouts that cannot be extended line by line (e.g. `steps: [{…}]`) are re-rendered from the AST.
 */
function appendItem(content: string, format: ScenarioFormat, target: AppendTarget, item: readonly string[]): string {
  const opened = openScenario(content, format);
  const existing = target.stepIndex === undefined ? opened.data[target.key] : undefined;
  if (existing != null && !Array.isArray(existing)) throw new Error(`${target.key}는 목록이어야 합니다.`);
  if (format === "yaml") {
    const owner = ownerMap(opened, target.stepIndex);
    const spliced = owner && spliceItem(opened, owner, target, item);
    if (spliced) {
      try {
        if (countItems(openScenario(spliced, format).data, target) === countItems(opened.data, target) + 1) return spliced;
      } catch { /* fall through to the AST renderer */ }
    }
  }
  expandAliases(opened.doc);
  const owner = ownerMap(opened, target.stepIndex);
  if (!owner) throw new Error("선택한 스텝을 편집할 수 없습니다.");
  const list = owner.get(target.key, true);
  const parsed = parseDocument(item.join("\n")).contents;
  if (!isSeq(parsed)) throw new Error("추가할 항목 형식이 올바르지 않습니다.");
  if (isSeq(list)) list.items.push(parsed.items[0]);
  else owner.set(target.key, parsed);
  return render(opened);
}

/** Append an item to a top-level list section, creating the section when needed. */
export function appendSectionItem(content: string, format: ScenarioFormat, key: "states" | "steps" | "dismiss_popups", item: readonly string[]): string {
  return appendItem(content, format, { key }, item);
}

/** Append a watch region to a step (1-based; anything out of range means the last step). */
export function appendStepWatchRegion(content: string, format: ScenarioFormat, item: readonly string[], stepNumber?: number): string {
  const steps = openScenario(content, format).data.steps;
  if (!Array.isArray(steps) || steps.length === 0) throw new Error("시나리오에 스텝(steps)이 없습니다. 먼저 시나리오 탭에서 스텝을 추가해 주세요.");
  const stepIndex = stepNumber && stepNumber >= 1 && stepNumber <= steps.length ? stepNumber - 1 : steps.length - 1;
  return appendItem(content, format, { key: "watch_regions", stepIndex }, item);
}

/** Set a top-level identifier value such as `expected_orientation: landscape`; new keys go right below `name`. */
export function setTopLevelValue(content: string, format: ScenarioFormat, key: string, value: string): string {
  const opened = openScenario(content, format);
  const { doc, root, text } = opened;
  const pair = findPair(root, key);
  if (format === "yaml" && !root.flow) {
    let next: string | null = null;
    const keyRange = rangeOf(pair?.key);
    const valueRange = rangeOf(pair?.value);
    if (pair) {
      if (keyRange && valueRange && isScalar(pair.value)) next = `${text.slice(0, keyRange[1])}: ${value}${text.slice(Math.max(valueRange[1], text.indexOf(":", keyRange[1]) + 1))}`;
    } else {
      const namePair = findPair(root, "name");
      const firstRange = rangeOf((root.items[0] as Pair | undefined)?.key);
      const at = namePair ? nextLineAfter(text, contentEnd(namePair.value, text, contentEnd(namePair.key, text, 0)), 0) : firstRange ? lineStart(text, firstRange[0]) : text.length;
      next = insertLines(text, at, [`${key}: ${value}`]);
    }
    if (next !== null) {
      if (!next.endsWith("\n")) next += "\n";
      try { if (openScenario(next, format).data[key] === value) return next; } catch { /* fall through to the AST renderer */ }
    }
  }
  root.set(key, newScalar(doc, value));
  return render(opened);
}

/* ---------- 스텝 편집 ---------- */

function editSteps(content: string, format: ScenarioFormat, edit: (doc: Document, steps: AnySeq) => void): string {
  const opened = openScenario(content, format);
  expandAliases(opened.doc);
  const steps = opened.root.get("steps", true);
  if (!isSeq(steps)) throw new Error("시나리오에 스텝(steps)이 없습니다.");
  // The parser stores a comment above the first step on the list itself; keep it with its step.
  const first = steps.items[0];
  if (steps.commentBefore && isNode(first)) {
    first.commentBefore = [steps.commentBefore, first.commentBefore].filter(Boolean).join("\n");
    steps.commentBefore = null;
  }
  edit(opened.doc, steps as AnySeq);
  return render(opened);
}

function assertStepIndex(steps: AnySeq, index: number): void {
  if (!Number.isInteger(index) || index < 0 || index >= steps.items.length) throw new Error(`${index + 1}번째 스텝을 찾을 수 없습니다.`);
}

/** Blank lines belong to list positions, not to steps, so spacing stays even after a move. */
function keepSpacing(steps: AnySeq, change: () => void): void {
  const gaps = steps.items.map(item => (isNode(item) ? item.spaceBefore : undefined));
  change();
  steps.items.forEach((item, i) => { if (isNode(item)) item.spaceBefore = gaps[Math.min(i, gaps.length - 1)]; });
}

export function reorderScenarioSteps(content: string, format: ScenarioFormat, fromIndex: number, toIndex: number): string {
  if (fromIndex === toIndex) return content;
  return editSteps(content, format, (_doc, steps) => {
    assertStepIndex(steps, fromIndex);
    assertStepIndex(steps, toIndex);
    keepSpacing(steps, () => { steps.items.splice(toIndex, 0, ...steps.items.splice(fromIndex, 1)); });
  });
}

const POINT_KEYS: Record<"pixel" | "ratio", readonly ScenarioCoordKey[]> = { pixel: ["x", "y"], ratio: ["nx", "ny"] };
const PATH_KEYS: Record<"pixel" | "ratio", readonly ScenarioCoordKey[]> = { pixel: ["x", "y", "x2", "y2"], ratio: ["nx", "ny", "nx2", "ny2"] };

function applyAction(doc: Document, step: AnyMap, patch: ScenarioActionPatch): void {
  const action = childMap(doc, step, "action");
  const previousKind = asText(action.get("kind"));
  const kind = patch.kind ?? previousKind;
  const has = (keys: readonly ScenarioCoordKey[]) => keys.some(key => patch[key] !== undefined);
  const unit = has(PATH_KEYS.ratio) ? "ratio" : has(PATH_KEYS.pixel) ? "pixel" : action.has("nx") ? "ratio" : "pixel";
  const allowed: readonly string[] = kind === "tap" ? POINT_KEYS[unit]
    : kind === "swipe" ? [...PATH_KEYS[unit], "duration_ms"]
      : kind === "keyevent" ? ["keycode"]
        : kind === "text" ? ["text"] : [];
  if (kind) setScalar(doc, action, "kind", kind);
  for (const key of [...COORD_KEYS, "duration_ms", "keycode", "text"]) if (!allowed.includes(key)) action.delete(key);
  for (const key of COORD_KEYS) {
    const value = patch[key];
    if (value === undefined || !allowed.includes(key)) continue;
    if (!Number.isFinite(value) || value < 0 || (unit === "ratio" && value > 1)) throw new Error(unit === "ratio" ? "비율 좌표는 0~100% 사이여야 합니다." : "좌표는 0 이상의 숫자여야 합니다.");
    setScalar(doc, action, key, unit === "ratio" ? value : Math.round(value));
  }
  if (patch.keycode !== undefined && kind === "keyevent") setScalar(doc, action, "keycode", patch.keycode);
  if (patch.text !== undefined && kind === "text") setScalar(doc, action, "text", patch.text);
  if (kind === "swipe" && previousKind !== "swipe" && !action.has("duration_ms")) setScalar(doc, action, "duration_ms", 300);
  // The loader rejects a visual tap target on anything but a tap.
  if (kind !== "tap") step.delete("tap_target");
}

const DEFAULT_INTERVAL_S = 0.5;
const DEFAULT_MAX_ATTEMPTS = 20;

function applyTimeout(doc: Document, step: AnyMap, timeoutS: number | null): void {
  if (timeoutS === null) {
    const polling = step.get("polling", true);
    if (isMap(polling)) polling.delete("timeout_s");
    return;
  }
  if (!Number.isFinite(timeoutS) || timeoutS <= 0) throw new Error("대기 시간은 0보다 큰 숫자여야 합니다.");
  const polling = childMap(doc, step, "polling");
  if (asNumber(polling.get("timeout_s")) === timeoutS) return;
  setScalar(doc, polling, "timeout_s", timeoutS);
  // The runner stops at whichever limit comes first, so a longer wait also needs enough attempts.
  const interval = asNumber(polling.get("interval_s")) ?? DEFAULT_INTERVAL_S;
  const needed = interval > 0 ? Math.ceil(timeoutS / interval) : 0;
  if (needed > (asNumber(polling.get("max_attempts")) ?? DEFAULT_MAX_ATTEMPTS)) setScalar(doc, polling, "max_attempts", needed);
}

function applyWatchRegions(doc: Document, step: AnyMap, patches: readonly ScenarioWatchRegionPatch[]): void {
  const regions = step.get("watch_regions", true);
  for (const patch of patches) {
    const region = isSeq(regions) ? regions.items[patch.index] : undefined;
    if (!isMap(region)) throw new Error(`${patch.index + 1}번째 감시 영역을 찾을 수 없습니다.`);
    const map = region as AnyMap;
    const flags = [["check_visual", patch.checkVisual], ["check_ocr", patch.checkOcr]] as const;
    for (const [key, value] of flags) if (value !== undefined && value !== asFlag(map.get(key), true)) setScalar(doc, map, key, value);
    if (patch.expectedText === "") map.delete("expected_text");
    else if (patch.expectedText !== undefined) setScalar(doc, map, "expected_text", patch.expectedText);
  }
}

function applyStepPatch(doc: Document, step: AnyMap, patch: ScenarioStepPatch): void {
  if (patch.name !== undefined) {
    if (!patch.name.trim()) throw new Error("스텝 이름을 입력해 주세요.");
    setScalar(doc, step, "name", patch.name.trim());
  }
  if (patch.action) applyAction(doc, step, patch.action);
  if (patch.expectedAfterStates) {
    const current = step.get("expected_after_states", true);
    const before = isSeq(current) ? asTextList(current.toJS(doc)) : null;
    if (before === null || before.join("\n") !== patch.expectedAfterStates.join("\n")) {
      const list = new YAMLSeq(doc.schema);
      list.flow = isSeq(current) && current.items.length > 0 ? current.flow : true;
      list.items = patch.expectedAfterStates.map(name => newScalar(doc, name));
      step.set("expected_after_states", list);
    }
  }
  if (patch.timeoutS !== undefined) applyTimeout(doc, step, patch.timeoutS);
  if (patch.watchRegions) applyWatchRegions(doc, step, patch.watchRegions);
}

export function updateScenarioStep(content: string, format: ScenarioFormat, stepIndex: number, patch: ScenarioStepPatch): string {
  return editSteps(content, format, (doc, steps) => {
    assertStepIndex(steps, stepIndex);
    const step = steps.items[stepIndex];
    if (!isMap(step)) throw new Error(`${stepIndex + 1}번째 스텝은 비어 있어 편집할 수 없습니다. 삭제하고 새로 추가해 주세요.`);
    applyStepPatch(doc, step as AnyMap, patch);
  });
}

/** Add a step at the end; `steps` is created when missing. */
export function addScenarioStep(content: string, format: ScenarioFormat, step: ScenarioStepPatch & { name: string; action: ScenarioActionPatch; expectedAfterStates: string[] }): string {
  const opened = openScenario(content, format);
  const { doc, root } = opened;
  const current = root.get("steps", true);
  if (!isSeq(current) && opened.data.steps != null) throw new Error("steps는 목록이어야 합니다.");
  const list: AnySeq = isSeq(current) ? (current as AnySeq) : new YAMLSeq(doc.schema);
  if (!isSeq(current)) root.set("steps", list);
  const created = new YAMLMap(doc.schema);
  applyStepPatch(doc, created, step);
  const last = list.items[list.items.length - 1];
  if (list.items.length > 1 && isNode(last)) created.spaceBefore = last.spaceBefore;
  if (list.items.length === 0) list.flow = false;
  list.items.push(created);
  return render(opened);
}

function uniqueName(base: string, taken: ReadonlySet<string>): string {
  if (!taken.has(base)) return base;
  let n = 2;
  while (taken.has(`${base}_${n}`)) n++;
  return `${base}_${n}`;
}

/** Insert a copy right below the original, named `<name>_copy` (then `_copy_2`, …). */
export function duplicateScenarioStep(content: string, format: ScenarioFormat, stepIndex: number): string {
  return editSteps(content, format, (doc, steps) => {
    assertStepIndex(steps, stepIndex);
    const source = steps.items[stepIndex];
    if (!isMap(source)) throw new Error(`${stepIndex + 1}번째 스텝은 비어 있어 복제할 수 없습니다.`);
    const nameOf = (item: unknown) => (isMap(item) ? asText(item.get("name")) : "");
    const base = `${(nameOf(source) || "step").replace(/_copy(?:_\d+)?$/, "")}_copy`;
    const copy = source.clone() as AnyMap;
    copy.commentBefore = null;
    visit(copy, { Node: (_key, node) => { if (!isAlias(node)) delete node.anchor; } });
    setScalar(doc, copy, "name", uniqueName(base, new Set(steps.items.map(nameOf))));
    keepSpacing(steps, () => { steps.items.splice(stepIndex + 1, 0, copy); });
  });
}

export function removeScenarioStep(content: string, format: ScenarioFormat, stepIndex: number): string {
  return editSteps(content, format, (_doc, steps) => {
    assertStepIndex(steps, stepIndex);
    keepSpacing(steps, () => { steps.items.splice(stepIndex, 1); });
  });
}

/* ---------- 원터치 프리셋: 제외 마스크 · 팝업 ---------- */

/** Remove top-level list items; an emptied section disappears while a comment above it is kept. */
function removeSectionItems(content: string, format: ScenarioFormat, key: "ignore_regions" | "dismiss_popups", matches: (item: Dict) => boolean): string {
  const opened = openScenario(content, format);
  const items = sectionList(opened.data, key);
  const doomed = new Set(items.flatMap((item, i) => (matches(asDict(item)) ? [i] : [])));
  if (doomed.size === 0) return content;
  expandAliases(opened.doc);
  const { root } = opened;
  const list = root.get(key, true);
  if (!isSeq(list)) return content;
  list.items = list.items.filter((_item, i) => !doomed.has(i));
  if (list.items.length === 0) {
    const pairs = root.items as Pair[];
    const at = pairs.findIndex(pair => keyText(pair) === key);
    const comment = isNode(pairs[at].key) ? (pairs[at].key as Node).commentBefore : null;
    const nextKey = pairs[at + 1]?.key;
    if (comment && isNode(nextKey)) nextKey.commentBefore = [comment, nextKey.commentBefore].filter(Boolean).join("\n");
    root.items.splice(at, 1);
  }
  return render(opened);
}

export interface RegionRect { x: number; y: number; width: number; height: number }
/** Backend `ignore_regions` entry: only the `normalized_region` / `region` wrapper keys are accepted. */
export type IgnoreRegionEntry = { normalized_region: RegionRect } | { region: RegionRect };

const RECT_KEYS = ["x", "y", "width", "height"] as const;

function sameIgnoreRegion(item: Dict, entry: IgnoreRegionEntry): boolean {
  const normalized = "normalized_region" in entry;
  const wanted = normalized ? entry.normalized_region : entry.region;
  const bareMatchesUnit = asFlag(item.normalized, false) === normalized;
  const wrapped = item[normalized ? "normalized_region" : "region"];
  const actual = isDict(wrapped) ? wrapped : "normalized_region" in item || "region" in item || !bareMatchesUnit ? null : item;
  return actual !== null && RECT_KEYS.every(key => typeof actual[key] === "number" && Math.abs((actual[key] as number) - wanted[key]) < 1e-6);
}

export function hasIgnoreRegionEntry(content: string, format: ScenarioFormat, entry: IgnoreRegionEntry): boolean {
  return parseScenarioDocumentModel(content, format).ignoreRegions.some(item => sameIgnoreRegion(item, entry));
}

/** Append an ignore mask unless an identical one exists. The label is kept as a comment because extra keys are rejected. */
export function appendIgnoreRegionEntry(content: string, format: ScenarioFormat, entry: IgnoreRegionEntry, label: string): string {
  if (hasIgnoreRegionEntry(content, format, entry)) return content;
  const [key, rect] = "normalized_region" in entry ? ["normalized_region", entry.normalized_region] as const : ["region", entry.region] as const;
  const comment = label.replace(/[\r\n#]/g, " ").trim();
  return appendItem(content, format, { key: "ignore_regions", beforeStates: true }, [
    `- ${key}: { x: ${rect.x}, y: ${rect.y}, width: ${rect.width}, height: ${rect.height} }${comment ? ` # ${comment}` : ""}`,
  ]);
}

const presetEntry = (preset: IgnoreRegionPreset): IgnoreRegionEntry => ({ normalized_region: { x: preset.nx, y: preset.ny, width: preset.nw, height: preset.nh } });

/** True when an identical normalized mask exists; false for unreadable content. */
export function hasIgnorePresetEntry(content: string, format: ScenarioFormat, preset: IgnoreRegionPreset): boolean {
  return hasIgnoreRegionEntry(content, format, presetEntry(preset));
}

export function toggleIgnorePreset(content: string, format: ScenarioFormat, preset: IgnoreRegionPreset, enabled: boolean): string {
  const entry = presetEntry(preset);
  return enabled
    ? appendIgnoreRegionEntry(content, format, entry, preset.name)
    : removeSectionItems(content, format, "ignore_regions", item => sameIgnoreRegion(item, entry));
}

export interface PopupRule {
  name: string;
  kind: "template" | "ocr";
  value: string;
  threshold: number;
  maxAttempts: number;
  tap?: { nx: number; ny: number };
}

export function appendPopupRule(content: string, format: ScenarioFormat, rule: PopupRule): string {
  return appendSectionItem(content, format, "dismiss_popups", [
    `- name: ${JSON.stringify(rule.name)}`,
    "  anchor:",
    `    name: ${JSON.stringify(`${rule.name}_anchor`)}`,
    "    role: required",
    `    kind: ${rule.kind}`,
    `    ${rule.kind === "template" ? "template_path" : "ocr_text"}: ${JSON.stringify(rule.value)}`,
    `    threshold: ${rule.threshold}`,
    ...(rule.tap ? [`  tap_action: {kind: tap, nx: ${rule.tap.nx}, ny: ${rule.tap.ny}}`] : []),
    `  max_attempts: ${rule.maxAttempts}`,
  ]);
}

export interface PopupDismissPreset { name: string; text: string }
export const POPUP_DISMISS_PRESETS: readonly PopupDismissPreset[] = [
  { name: "popup_close", text: "닫기" },
  { name: "popup_confirm", text: "확인" },
  { name: "popup_skip_today", text: "오늘 하루 보지 않기" },
];

export function hasPopupPreset(content: string, format: ScenarioFormat, preset: PopupDismissPreset): boolean {
  return parseScenarioDocumentModel(content, format).dismissPopups.some(popup => popup.ocrText === preset.text);
}

/** ON adds an OCR rule that taps the matched text; OFF removes every rule looking for exactly that text. */
export function togglePopupPreset(content: string, format: ScenarioFormat, preset: PopupDismissPreset, enabled: boolean): string {
  if (!enabled) return removeSectionItems(content, format, "dismiss_popups", item => asText(asDict(item.anchor).ocr_text) === preset.text);
  const popups = sectionList(openScenario(content, format).data, "dismiss_popups").map(asDict);
  if (popups.some(item => asText(asDict(item.anchor).ocr_text) === preset.text)) return content;
  const name = uniqueName(preset.name, new Set(popups.map(item => asText(item.name))));
  return appendPopupRule(content, format, { name, kind: "ocr", value: preset.text, threshold: 0.85, maxAttempts: 2 });
}
