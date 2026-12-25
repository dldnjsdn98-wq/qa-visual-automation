"use client";
/** 시나리오 페이지 컨테이너: 목록·파일 상태·검증/저장을 관리하고 화면 조각은 `scenarios/` 모듈에 위임합니다. */
import { useEffect, useMemo, useRef, useState } from "react";
import { AlertCircle, CheckCircle2, Play, Save } from "lucide-react";
import { api } from "../lib/api";
import { rememberLivePreselect } from "../lib/live-handoff";
import { initialNavigation, navigationUrl } from "../lib/navigation";
import { SHORTCUT_REFRESH_EVENT, SHORTCUT_SAVE_EVENT } from "../lib/shortcuts";
import type { Project, ScenarioListItem, ScenarioParsedSummary } from "../lib/types";
import { Empty, ErrorBox, Loading, useRequest } from "./common";
import { AdvancedOptions } from "./live/advanced-options";
import { ProjectScopeBadge } from "./project-scope-badge";
import { addScenarioStep, duplicateScenarioStep, parseScenarioDocumentModel, removeScenarioStep, reorderScenarioSteps, updateScenarioStep } from "./scenarios/scenario-document";
import { DEMO_PRESET, DEMO_PRESET_FILENAME, NEW_SCENARIO_TEMPLATE, formatOf, summarizeScenarioModel } from "./scenarios/scenario-helpers";
import { ScenarioManualBuilder, ScenarioQuickOptions, ScenarioSourceEditor, summarizeQuickOptions } from "./scenarios/scenario-quick-forms";
import { ScenarioStepSheet, type ScenarioStepDraft } from "./scenarios/scenario-step-sheet";
import { ScenarioStoryboard } from "./scenarios/scenario-storyboard";
import { ScenarioRecordCta, ScenarioVisualSummary } from "./scenarios/scenario-visual-summary";

/** 하위 호환 re-export: 실제 구현은 `scenarios/scenario-helpers.ts`에 있습니다. */
export {
  DEMO_PRESET, DEMO_PRESET_FILENAME, IGNORE_PRESET_BUTTONS, NEW_SCENARIO_TEMPLATE, ORIENTATION_OPTIONS, UI_SCALE_MODE_OPTIONS,
  appendDismissPopup, appendState, appendStep, cliCommand, formatOf, hasExpectedOrientationKey, hasIgnorePreset, hasUiScaleModeKey,
  readExpectedOrientation, readUiScaleMode,
} from "./scenarios/scenario-helpers";
export type { QuickPopup, QuickState, QuickStep } from "./scenarios/scenario-helpers";

const NEW_SCENARIO_FILENAME = "my-scenario.yaml";

export function ScenariosView({ project }: { project?: Project | null } = {}) {
  /** Non-empty slug only; "" keeps every legacy call byte-identical (no trailing project_slug args). */
  const slug = project?.slug ? project.slug : "";
  const list = useRequest<ScenarioListItem[]>(slug ? `scenarios/${slug}` : "scenarios", signal => (slug ? api.listScenarios(signal, slug) : api.listScenarios(signal)));
  const [importing, setImporting] = useState(false);
  const [importNotice, setImportNotice] = useState("");
  const [importError, setImportError] = useState<unknown>();
  const [filename, setFilename] = useState(NEW_SCENARIO_FILENAME);
  const [content, setContent] = useState(NEW_SCENARIO_TEMPLATE);
  const [savedBaseline, setSavedBaseline] = useState({ filename: NEW_SCENARIO_FILENAME, content: NEW_SCENARIO_TEMPLATE });
  const [selected, setSelected] = useState("");
  const [error, setError] = useState<unknown>();
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState<{ valid: boolean; error: string | null; summary: ScenarioParsedSummary | null } | null>(null);
  const [saved, setSaved] = useState("");
  /** Step sheet: `index` null adds a new step. */
  const [sheet, setSheet] = useState<{ index: number | null } | null>(null);
  const [removed, setRemoved] = useState<{ name: string; content: string } | null>(null);
  const devToolsRef = useRef<HTMLDetailsElement>(null);
  const sourceRef = useRef<HTMLDetailsElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const format = formatOf(filename);
  const model = useMemo(() => parseScenarioDocumentModel(content, format), [content, format]);
  const summary = useMemo(() => summarizeScenarioModel(model, content), [model, content]);
  const liveHref = navigationUrl({ ...initialNavigation, view: "live", project: project?.id ?? "" });
  const isDirty = content !== savedBaseline.content || filename !== savedBaseline.filename;
  const edit = (next: string) => { setContent(next); setResult(null); setSaved(""); setRemoved(null); };
  const reset = () => { setError(undefined); setResult(null); setSaved(""); setRemoved(null); };
  /** Built-in templates and the demo preset exist only in the browser until the first save. */
  const needsSave = isDirty || !selected;
  const unreadable = summary.parseError !== null;
  const hasSteps = summary.steps.length > 0;
  const openedItem = selected ? list.data?.find(item => item.filename === selected) : undefined;
  /** Nothing opened and nothing typed yet: offer the two ways to begin instead of warning about an empty draft. */
  const pristine = !selected && !isDirty && !hasSteps && !unreadable;
  const status = unreadable || result?.valid === false ? "attention" : isDirty || (needsSave && hasSteps) ? "unsaved" : hasSteps ? "ready" : "attention";

  function confirmDiscardIfDirty(actionLabel: string): boolean {
    if (!isDirty) return true;
    if (typeof window === "undefined" || typeof window.confirm !== "function") return true;
    return window.confirm(`저장하지 않은 시나리오 변경 내용이 있습니다. 버리고 ${actionLabel}할까요?`);
  }

  useEffect(() => {
    if (!isDirty) return;
    const onBeforeUnload = (event: BeforeUnloadEvent) => {
      event.preventDefault();
      event.returnValue = "";
    };
    window.addEventListener("beforeunload", onBeforeUnload);
    return () => window.removeEventListener("beforeunload", onBeforeUnload);
  }, [isDirty]);

  async function open(name: string) {
    if (!confirmDiscardIfDirty(`"${name}" 파일을 열기`)) return;
    reset(); setBusy(true);
    try { const detail = slug ? await api.getScenario(name, undefined, slug) : await api.getScenario(name); setFilename(detail.filename); setContent(detail.content); setSavedBaseline({ filename: detail.filename, content: detail.content }); setSelected(detail.filename); if (!detail.valid) setResult({ valid: false, error: detail.error, summary: null }); }
    catch (e) { setError(e); } finally { setBusy(false); }
  }
  async function validate() {
    reset(); setBusy(true);
    try { setResult(slug ? await api.validateScenario(content, format, undefined, slug) : await api.validateScenario(content, format)); } catch (e) { setError(e); } finally { setBusy(false); }
  }
  /** Resolves to the saved filename, or null when nothing was saved. */
  async function save(): Promise<string | null> {
    const name = filename.trim();
    if (busy || !name) return null;
    if (name !== selected && list.data?.some(item => item.filename.toLowerCase() === name.toLowerCase())
      && !window.confirm(`"${name}" 파일이 이미 있습니다. 지금 내용으로 덮어쓸까요?`)) return null;
    reset(); setBusy(true);
    try { const detail = slug ? await api.saveScenario(name, content, undefined, slug) : await api.saveScenario(name, content); setSelected(detail.filename); setFilename(detail.filename); setSavedBaseline({ filename: detail.filename, content }); setSaved(`${detail.filename} 저장 완료`); list.reload(); return detail.filename; }
    catch (e) { setError(e); return null; } finally { setBusy(false); }
  }
  /** Hand the scenario to Live QA, saving first because runs always use the stored file. */
  async function runNow() {
    if (busy || !filename.trim()) return;
    const draft = content;
    let target: string | null = selected;
    if (needsSave) target = await save();
    // Stay here when saving failed, the user left meanwhile, or kept typing during the save.
    if (!target || !mountedRef.current || contentRef.current !== draft) return;
    rememberLivePreselect(target, slug);
    window.location.hash = liveHref;
  }
  // An open step sheet holds edits that are not in the document yet, so Ctrl+S must not save without them.
  const saveFromShortcut = () => { if (!sheet) void save(); };
  const saveRef = useRef(saveFromShortcut);
  const reloadListRef = useRef(list.reload);
  const contentRef = useRef(content);
  const mountedRef = useRef(true);
  useEffect(() => { saveRef.current = saveFromShortcut; reloadListRef.current = list.reload; contentRef.current = content; });
  useEffect(() => { mountedRef.current = true; return () => { mountedRef.current = false; }; }, []);
  useEffect(() => {
    const onShortcutSave = () => { saveRef.current(); };
    const onShortcutRefresh = () => { reloadListRef.current(); };
    window.addEventListener(SHORTCUT_SAVE_EVENT, onShortcutSave);
    window.addEventListener(SHORTCUT_REFRESH_EVENT, onShortcutRefresh);
    return () => {
      window.removeEventListener(SHORTCUT_SAVE_EVENT, onShortcutSave);
      window.removeEventListener(SHORTCUT_REFRESH_EVENT, onShortcutRefresh);
    };
  }, []);
  async function importShared() {
    if (!slug || importing) return;
    setImporting(true); setImportError(undefined); setImportNotice("");
    try {
      const outcome = await api.importSharedScenarios(slug);
      const failed = outcome.errors.length ? ` · 실패 ${outcome.errors.length}개 (${outcome.errors.map(item => `${item.filename}: ${item.reason}`).join(", ")})` : "";
      setImportNotice(`공용 시나리오 가져오기 완료: ${outcome.imported.length}개 가져옴 · 건너뜀 ${outcome.skipped.length}개${failed}`);
      list.reload();
    } catch (e) { setImportError(e); } finally { setImporting(false); }
  }
  /** Replace the draft with a built-in document (blank template or demo preset). */
  function startFrom(name: string, text: string, actionLabel: string) {
    if (!confirmDiscardIfDirty(actionLabel)) return;
    reset(); setSelected(""); setFilename(name); setContent(text); setSavedBaseline({ filename: name, content: text });
  }
  /** First unused `my-scenario*.yaml`, so a second new scenario does not start on top of the first. */
  function newScenarioFilename(): string {
    const taken = new Set((list.data ?? []).map(item => item.filename.toLowerCase()));
    let name = NEW_SCENARIO_FILENAME;
    for (let n = 2; taken.has(name); n += 1) name = NEW_SCENARIO_FILENAME.replace(".yaml", `-${n}.yaml`);
    return name;
  }
  /** Unfold the raw editor and move focus into it, so an error can be fixed right away. */
  function openSource() {
    if (devToolsRef.current) devToolsRef.current.open = true;
    if (sourceRef.current) sourceRef.current.open = true;
    textareaRef.current?.focus();
  }
  /** Apply a content transform from the quick controls; parse/format errors surface in the error box instead of throwing. */
  function applyQuick(transform: (current: string) => string): boolean {
    try {
      const next = transform(content);
      setError(undefined);
      if (next !== content) edit(next);
      return next !== content;
    } catch (e) { setError(e); return false; }
  }
  function applyStep(draft: ScenarioStepDraft) {
    const index = sheet?.index ?? null;
    const next = index === null ? addScenarioStep(content, format, draft) : updateScenarioStep(content, format, index, draft);
    setError(undefined);
    if (next !== content) edit(next);
    setSheet(null);
  }
  function removeStep(index: number) {
    const name = model.steps[index]?.name || `${index + 1}번 스텝`;
    if (applyQuick(current => removeScenarioStep(current, format, index))) setRemoved({ name, content });
  }

  return <div className="scenarios-page">
    <ProjectScopeBadge project={project} />
    <div className="scenarios-layout">
    <section className="scenarios-list" aria-label="저장된 시나리오">
      <h2>저장된 시나리오</h2>
      <div className="row-actions">
        <button type="button" className="primary" onClick={() => startFrom(newScenarioFilename(), NEW_SCENARIO_TEMPLATE, "새 시나리오로 전환")}>새 시나리오</button>
        <button type="button" onClick={() => startFrom(DEMO_PRESET_FILENAME, DEMO_PRESET, "데모 게임 예제로 전환")}>예제로 시작</button>
      </div>
      <ErrorBox error={list.error} retry={list.reload} />
      {list.loading && <Loading />}
      <ErrorBox error={importError} />
      {importNotice && <div role="status" className="success">{importNotice}</div>}
      {list.data && (list.data.length === 0 ? <>
        <Empty>저장된 시나리오가 없습니다.</Empty>
        {slug && !list.loading && <div className="scenario-onboarding">
          <p className="muted">이 프로젝트 공간은 비어 있습니다. 공용(Legacy) 시나리오를 복사해 시작할 수 있습니다.</p>
          <button type="button" className="primary" onClick={() => void importShared()} disabled={importing}>{importing ? "가져오는 중…" : "공용 시나리오에서 가져오기"}</button>
        </div>}
      </> : <ul>{list.data.map(item => <li key={item.filename}>
        <button type="button" aria-current={selected === item.filename} onClick={() => void open(item.filename)}>
          <strong>{item.name || item.filename}</strong>
          <span className="muted scenario-list-meta"><span>{item.filename}</span><span>{item.step_count ?? "-"}스텝</span>{(item.devices?.length ?? 0) > 1 && <span>기기 {item.devices?.length}대</span>}{!item.valid && <> <span className="badge badge-invalid">오류</span></>}</span>
        </button></li>)}</ul>)}
    </section>

    <section className="scenarios-editor" aria-label="시나리오 편집기">
      <ScenarioVisualSummary
        summary={summary}
        model={model}
        onFixSource={openSource}
        hero={<ScenarioRecordCta quiet={hasSteps} href={liveHref} confirmLeave={() => confirmDiscardIfDirty("라이브 QA로 이동")} />}
      >
        <ScenarioStoryboard
          model={model}
          steps={summary.steps}
          slug={slug}
          onEdit={index => setSheet({ index })}
          onAdd={() => setSheet({ index: null })}
          onMove={(from, to) => applyQuick(current => reorderScenarioSteps(current, format, from, to))}
          onDuplicate={index => applyQuick(current => duplicateScenarioStep(current, format, index))}
          onRemove={removeStep}
        />
      </ScenarioVisualSummary>
      {(openedItem?.devices?.length ?? 0) > 1 && <p className="notice">
        기기 {openedItem?.devices?.length}대에서 함께 녹화한 시나리오예요. 여기서 고친 스텝은 먼저 녹화한 기기에만 적용돼요. 모두 바꾸려면 새로 녹화해 주세요.
      </p>}
      <AdvancedOptions title="설정" summary={[filename, ...summarizeQuickOptions(content, format, summary)]}>
        <div className="field">
          <label htmlFor="scenario-filename">파일 이름</label>
          <input id="scenario-filename" value={filename} onChange={e => { setFilename(e.target.value); setResult(null); setSaved(""); }} placeholder="my-scenario.yaml" />
        </div>
        <ScenarioQuickOptions content={content} format={format} onApply={applyQuick} />
      </AdvancedOptions>
      <AdvancedOptions title="개발자 도구" summary={["원본 코드", "수동 추가", "검증"]} customized={unreadable || result?.valid === false} detailsRef={devToolsRef}>
        <div className="scenario-advanced-stack">
        <button type="button" className="scenario-validate-btn" onClick={() => void validate()} disabled={busy}>실행 없이 검증하기</button>
        <ScenarioManualBuilder format={format} summary={summary} onApply={applyQuick} />
        <ScenarioSourceEditor
          filename={filename}
          format={format}
          content={content}
          lineCount={summary.lineCount}
          dirty={isDirty}
          invalid={summary.parseError !== null || result?.valid === false}
          onChange={edit}
          detailsRef={sourceRef}
          textareaRef={textareaRef}
        />
        </div>
      </AdvancedOptions>

      <div className="scenario-sticky-bar">
        <div className="scenario-sticky-messages">
          <ErrorBox error={error} />
          {result && (result.valid && result.summary
            ? <div role="status" className="success">
                유효함 · 상태 {result.summary.states}개 · 스텝 {result.summary.steps}개
                {result.summary.ui_scale_mode && result.summary.ui_scale_mode !== "stretch" ? ` · 스케일 ${result.summary.ui_scale_mode}` : ""}
                {(result.summary.tap_targets ?? 0) > 0 ? ` · 타깃 탭 ${result.summary.tap_targets}개` : ""}
              </div>
            : <div role="alert" className="error">
                <strong>유효하지 않음</strong><div>{result.error}</div>
                <button type="button" className="scenario-fix-btn" onClick={openSource}>원본 코드에서 수정하기</button>
              </div>)}
          {saved && <div role="status" className="success">{saved}</div>}
          {removed && <div role="status" className="toss-undo"><span>‘{removed.name}’ 스텝을 삭제했습니다.</span><button type="button" onClick={() => edit(removed.content)}>되돌리기</button></div>}
        </div>
        <span className={`toss-status ${pristine ? "is-idle" : `is-${status}`}`} aria-live="polite">
          {status === "ready" ? <CheckCircle2 size={16} aria-hidden /> : <AlertCircle size={16} aria-hidden />}
          <span>{status === "ready" ? "바로 실행할 수 있어요" : pristine ? "스텝을 추가하면 실행할 수 있어요" : status === "unsaved" ? "저장 전이에요" : "확인이 필요해요"}</span>
        </span>
        <div className="scenario-sticky-actions">
          <button type="button" title="시나리오 저장 (Ctrl+S)" onClick={() => void save()} disabled={busy || !filename.trim()}><Save size={16} aria-hidden />저장</button>
          <button type="button" className="primary" title={hasSteps ? "저장한 뒤 라이브 QA에서 이 시나리오를 바로 고릅니다." : "스텝을 먼저 추가해 주세요."} onClick={() => void runNow()} disabled={busy || unreadable || !hasSteps || !filename.trim()}><Play size={16} aria-hidden />{needsSave ? "저장하고 실행" : "실행하기"}</button>
        </div>
      </div>
    </section>
    </div>
    {sheet && (
      <ScenarioStepSheet
        step={sheet.index === null ? null : model.steps[sheet.index] ?? null}
        position={(sheet.index ?? model.steps.length) + 1}
        states={model.states}
        slug={slug}
        onClose={() => setSheet(null)}
        onApply={applyStep}
      />
    )}
  </div>;
}
