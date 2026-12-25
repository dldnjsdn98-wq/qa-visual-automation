"use client";
import { useEffect, useId, useMemo, useRef, useState, type FormEvent, type MouseEvent } from "react";
import { api } from "../../lib/api";
import type {
  Build,
  Category,
  Locale,
  QaRunReport,
  RegisterRunScreenshotsRequest,
  RegisterRunScreenshotsResponse,
  Resource,
  Resources,
  Situation,
} from "../../lib/types";
import { ErrorBox } from "../common";

export interface DbRegisterModalProps {
  /** Catalog project UUID (path parameter of the register endpoint). */
  projectId: string;
  /** Project workspace slug; sent as `project_slug` so the backend reads the run from the project root. */
  projectSlug?: string | null;
  report: QaRunReport;
  onClose: () => void;
  /** Called after a successful registration (e.g. to show a notice in the parent). */
  onRegistered?: (result: RegisterRunScreenshotsResponse) => void;
}

type StepDraft = { checked: boolean; situationId: string };
type QuickCreateKind = "builds" | "locales" | "categories" | "situations";

/** Fetch every page of a project catalog resource (same paging contract as `useLookup`). */
async function listAll<K extends Resource>(kind: K, projectId: string, signal: AbortSignal): Promise<Resources[K][]> {
  const items: Resources[K][] = [];
  let offset = 0;
  do {
    const page = await api.list(kind, projectId, { limit: 100, offset }, signal);
    items.push(...page.items);
    offset += page.items.length;
    if (!page.items.length || offset >= page.total) break;
  } while (!signal.aborted);
  return items;
}

/** Steps that produced a capture can be registered; the rest are listed but disabled. */
export function registrableSteps(report: QaRunReport) {
  return report.steps.filter(step => Boolean(step.screenshot_artifact));
}

/** Human label for one registration result row. */
export function registerItemLabel(item: RegisterRunScreenshotsResponse["items"][number]): string {
  if (item.error) return "오류";
  if (!item.screenshot_id) return "미등록";
  return item.screenshot_replayed ? "기존 재사용 (replayed)" : "등록됨";
}

const QUICK_CREATE_LABELS: Record<QuickCreateKind, string> = {
  builds: "+ 새 빌드",
  locales: "+ 새 언어",
  categories: "+ 새 카테고리",
  situations: "+ 새 상황",
};

/**
 * M4-4a-part2: register a QA run's captured steps into the DB catalog (Screenshot rows) and optionally
 * trigger OCR verification runs. Builds / locales / categories / situations can be created inline so an
 * empty catalog never forces the user to leave the report.
 */
const DB_MODAL_FOCUSABLE_SELECTOR = 'button:not([disabled]):not([tabindex="-1"]), [href]:not([tabindex="-1"]), input:not([disabled]):not([tabindex="-1"]), select:not([disabled]):not([tabindex="-1"]), textarea:not([disabled]):not([tabindex="-1"]), [tabindex]:not([tabindex="-1"])';

export function DbRegisterModal({ projectId, projectSlug, report, onClose, onRegistered }: DbRegisterModalProps) {
  const titleId = useId();
  const dialogRef = useRef<HTMLDivElement>(null);
  const closeRef = useRef<HTMLButtonElement>(null);
  const onCloseRef = useRef(onClose);
  useEffect(() => { onCloseRef.current = onClose; }, [onClose]);

  const [builds, setBuilds] = useState<Build[]>([]);
  const [locales, setLocales] = useState<Locale[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [situations, setSituations] = useState<Situation[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<unknown>(null);

  const [buildId, setBuildId] = useState("");
  const [localeId, setLocaleId] = useState("");
  const [categoryId, setCategoryId] = useState("");
  const [triggerOcr, setTriggerOcr] = useState(true);
  const steps = useMemo(() => registrableSteps(report), [report]);
  const [drafts, setDrafts] = useState<Record<number, StepDraft>>(() =>
    Object.fromEntries(registrableSteps(report).map(step => [step.step_index, { checked: true, situationId: "" }])),
  );

  const [creating, setCreating] = useState<QuickCreateKind | null>(null);
  const [createFields, setCreateFields] = useState({ primary: "", secondary: "" });
  const [createBusy, setCreateBusy] = useState(false);
  const [createError, setCreateError] = useState<unknown>(null);

  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<unknown>(null);
  const [result, setResult] = useState<RegisterRunScreenshotsResponse | null>(null);

  // Escape closes, Tab/Shift+Tab stays trapped inside the dialog, and focus returns to opener on unmount.
  useEffect(() => {
    const opener = typeof document !== "undefined" ? (document.activeElement as HTMLElement | null) : null;
    closeRef.current?.focus();
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        onCloseRef.current();
        return;
      }
      if (event.key === "Tab" && dialogRef.current) {
        const focusables = Array.from(dialogRef.current.querySelectorAll<HTMLElement>(DB_MODAL_FOCUSABLE_SELECTOR));
        if (focusables.length === 0) return;
        const first = focusables[0];
        const last = focusables[focusables.length - 1];
        const active = document.activeElement as HTMLElement | null;
        if (event.shiftKey) {
          if (!active || active === first || !dialogRef.current.contains(active)) {
            event.preventDefault();
            last.focus();
          }
        } else if (!active || active === last || !dialogRef.current.contains(active)) {
          event.preventDefault();
          first.focus();
        }
      }
    };
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("keydown", onKey);
      opener?.focus?.();
    };
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    setLoading(true);
    setLoadError(null);
    Promise.all([
      listAll("builds", projectId, controller.signal),
      listAll("locales", projectId, controller.signal),
      listAll("categories", projectId, controller.signal),
      listAll("situations", projectId, controller.signal),
    ])
      .then(([b, l, c, s]) => {
        if (controller.signal.aborted) return;
        setBuilds(b);
        setLocales(l);
        setCategories(c);
        setSituations(s);
        // Single-option catalogs are pre-selected to save clicks; otherwise the user chooses explicitly.
        setBuildId(prev => prev || (b.length === 1 ? b[0].id : ""));
        setLocaleId(prev => prev || (l.length === 1 ? l[0].id : ""));
        setCategoryId(prev => prev || (c.length === 1 ? c[0].id : ""));
      })
      .catch(err => { if (!controller.signal.aborted) setLoadError(err); })
      .finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
  }, [projectId]);

  const categorySituations = useMemo(() => situations.filter(s => s.category_id === categoryId), [situations, categoryId]);

  // A situation from another category is never submitted: clear selections that left the filtered list.
  useEffect(() => {
    setDrafts(prev => {
      const allowed = new Set(categorySituations.map(s => s.id));
      let changed = false;
      const next: Record<number, StepDraft> = {};
      for (const [key, draft] of Object.entries(prev)) {
        if (draft.situationId && !allowed.has(draft.situationId)) {
          next[Number(key)] = { ...draft, situationId: "" };
          changed = true;
        } else next[Number(key)] = draft;
      }
      return changed ? next : prev;
    });
  }, [categorySituations]);

  const checkedSteps = steps.filter(step => drafts[step.step_index]?.checked);
  const missingSituation = checkedSteps.some(step => !drafts[step.step_index]?.situationId);
  const canSubmit = Boolean(buildId && localeId && categoryId) && checkedSteps.length > 0 && !missingSituation && !submitting && !loading;

  function patchDraft(stepIndex: number, patch: Partial<StepDraft>) {
    setDrafts(prev => ({ ...prev, [stepIndex]: { ...(prev[stepIndex] ?? { checked: false, situationId: "" }), ...patch } }));
  }

  function openCreate(kind: QuickCreateKind) {
    setCreating(prev => (prev === kind ? null : kind));
    setCreateFields({ primary: "", secondary: "" });
    setCreateError(null);
  }

  async function handleQuickCreate(event: FormEvent) {
    event.preventDefault();
    if (!creating || createBusy) return;
    const primary = createFields.primary.trim();
    const secondary = createFields.secondary.trim();
    const needsSecondary = creating !== "builds";
    if (!primary || (needsSecondary && !secondary)) {
      setCreateError(new Error("필수 항목을 입력해 주세요."));
      return;
    }
    if (creating === "situations" && !categoryId) {
      setCreateError(new Error("상황을 만들 카테고리를 먼저 선택해 주세요."));
      return;
    }
    setCreateBusy(true);
    setCreateError(null);
    try {
      if (creating === "builds") {
        const created = await api.create("builds", projectId, { label: primary });
        setBuilds(prev => [...prev, created]);
        setBuildId(created.id);
      } else if (creating === "locales") {
        const created = await api.create("locales", projectId, { code: primary, name: secondary });
        setLocales(prev => [...prev, created]);
        setLocaleId(created.id);
      } else if (creating === "categories") {
        const created = await api.create("categories", projectId, { name: primary, slug: secondary });
        setCategories(prev => [...prev, created]);
        setCategoryId(created.id);
      } else {
        const created = await api.create("situations", projectId, { category_id: categoryId, name: primary, slug: secondary });
        setSituations(prev => [...prev, created]);
      }
      setCreating(null);
      setCreateFields({ primary: "", secondary: "" });
    } catch (err) {
      setCreateError(err);
    } finally {
      setCreateBusy(false);
    }
  }

  async function handleSubmit() {
    if (!canSubmit) return;
    const body: RegisterRunScreenshotsRequest = {
      build_id: buildId,
      locale_id: localeId,
      category_id: categoryId,
      step_mappings: checkedSteps.map(step => ({ step_index: step.step_index, situation_id: drafts[step.step_index].situationId })),
      trigger_ocr: triggerOcr,
    };
    if (projectSlug) body.project_slug = projectSlug;
    setSubmitting(true);
    setSubmitError(null);
    try {
      const res = await api.registerRunScreenshots(projectId, report.run_id, body);
      setResult(res);
      onRegistered?.(res);
    } catch (err) {
      setSubmitError(err);
    } finally {
      setSubmitting(false);
    }
  }

  const onBackdrop = (event: MouseEvent<HTMLDivElement>) => {
    if (event.target === event.currentTarget && !submitting) onClose();
  };

  function quickCreateForm(kind: QuickCreateKind) {
    if (creating !== kind) return null;
    const fields: Record<QuickCreateKind, [string, string | null]> = {
      builds: ["새 빌드 라벨", null],
      locales: ["새 언어 코드 (예: ko-KR)", "새 언어 이름"],
      categories: ["새 카테고리 이름", "새 카테고리 slug"],
      situations: ["새 상황 이름", "새 상황 slug"],
    };
    const [primaryLabel, secondaryLabel] = fields[kind];
    return (
      <form className="db-quick-create" onSubmit={event => void handleQuickCreate(event)} aria-label={`${QUICK_CREATE_LABELS[kind].replace("+ ", "")} 만들기`}>
        <label>
          {primaryLabel}
          <input value={createFields.primary} onChange={e => setCreateFields(prev => ({ ...prev, primary: e.target.value }))} autoFocus />
        </label>
        {secondaryLabel && (
          <label>
            {secondaryLabel}
            <input value={createFields.secondary} onChange={e => setCreateFields(prev => ({ ...prev, secondary: e.target.value }))} />
          </label>
        )}
        <button type="submit" className="primary" disabled={createBusy} aria-busy={createBusy || undefined}>추가</button>
        <button type="button" onClick={() => setCreating(null)} disabled={createBusy}>취소</button>
        <ErrorBox error={createError} />
      </form>
    );
  }

  function catalogSelect(
    kind: Exclude<QuickCreateKind, "situations">,
    label: string,
    value: string,
    onChange: (value: string) => void,
    items: Array<{ id: string; label: string }>,
  ) {
    const id = `${titleId}-${kind}`;
    return (
      <div className="db-catalog-field">
        <div className="field">
          <label htmlFor={id}>{label}</label>
          <select id={id} value={value} onChange={e => onChange(e.target.value)} disabled={loading || submitting}>
            <option value="">{items.length ? "선택" : "등록된 항목 없음"}</option>
            {items.map(item => <option key={item.id} value={item.id}>{item.label}</option>)}
          </select>
        </div>
        <button type="button" className="db-quick-create-toggle" onClick={() => openCreate(kind)} aria-expanded={creating === kind} disabled={submitting}>
          {QUICK_CREATE_LABELS[kind]}
        </button>
        {quickCreateForm(kind)}
      </div>
    );
  }

  return (
    <div className="diff-modal-backdrop" data-testid="db-register-backdrop" onClick={onBackdrop}>
      <div ref={dialogRef} className="diff-modal db-register-modal" role="dialog" aria-modal="true" aria-labelledby={titleId}>
        <header className="diff-modal-head">
          <h2 id={titleId}>DB OCR 등록 · Run <code>{report.run_id.slice(0, 12)}</code></h2>
          <button ref={closeRef} type="button" className="diff-modal-close" onClick={onClose} aria-label="DB 등록 창 닫기">✕</button>
        </header>

        <p className="muted">
          실행 캡처를 Screenshot 카탈로그에 등록하고, 선택하면 OCR 검증 실행을 바로 시작합니다. 같은 캡처를 다시 등록하면 기존 항목을 재사용합니다.
        </p>
        {loading && <p role="status" className="muted">카탈로그를 불러오는 중…</p>}
        <ErrorBox error={loadError} />

        <div className="db-catalog-grid">
          {catalogSelect("builds", "Build", buildId, setBuildId, builds.map(b => ({ id: b.id, label: b.label })))}
          {catalogSelect("locales", "Locale", localeId, setLocaleId, locales.map(l => ({ id: l.id, label: `${l.code} · ${l.name}` })))}
          {catalogSelect("categories", "Category", categoryId, setCategoryId, categories.map(c => ({ id: c.id, label: `${c.name} · ${c.slug}` })))}
        </div>

        <section className="db-step-mapping" aria-label="스텝 → 상황 매핑">
          <div className="db-step-mapping-head">
            <h3>스텝 → 상황(Situation) 매핑</h3>
            <button
              type="button"
              className="db-quick-create-toggle"
              onClick={() => openCreate("situations")}
              aria-expanded={creating === "situations"}
              disabled={!categoryId || submitting}
              title={categoryId ? undefined : "카테고리를 먼저 선택해 주세요."}
            >
              {QUICK_CREATE_LABELS.situations}
            </button>
          </div>
          {quickCreateForm("situations")}
          {steps.length === 0 ? (
            <p className="muted">캡처가 저장된 스텝이 없어 등록할 수 없습니다.</p>
          ) : (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr><th>등록</th><th>스텝</th><th>상황 (Situation)</th></tr>
                </thead>
                <tbody>
                  {steps.map(step => {
                    const draft = drafts[step.step_index] ?? { checked: false, situationId: "" };
                    const stepLabel = `Step #${step.step_index}: ${step.name}`;
                    return (
                      <tr key={step.step_index}>
                        <td>
                          <input
                            type="checkbox"
                            aria-label={`${stepLabel} 등록`}
                            checked={draft.checked}
                            onChange={e => patchDraft(step.step_index, { checked: e.target.checked })}
                            disabled={submitting}
                          />
                        </td>
                        <td><strong>{stepLabel}</strong></td>
                        <td>
                          <select
                            aria-label={`${stepLabel} 상황`}
                            value={draft.situationId}
                            onChange={e => patchDraft(step.step_index, { situationId: e.target.value })}
                            disabled={!draft.checked || !categoryId || submitting}
                          >
                            <option value="">{categoryId ? (categorySituations.length ? "상황 선택" : "이 카테고리에 상황 없음") : "카테고리 먼저 선택"}</option>
                            {categorySituations.map(s => <option key={s.id} value={s.id}>{s.name} · {s.slug}</option>)}
                          </select>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </section>

        <div className="db-register-footer">
          <label className="check">
            <input type="checkbox" checked={triggerOcr} onChange={e => setTriggerOcr(e.target.checked)} disabled={submitting} />
            등록 후 OCR 검증 실행 (trigger_ocr)
          </label>
          <button type="button" className="primary" onClick={() => void handleSubmit()} disabled={!canSubmit} aria-busy={submitting || undefined}>
            {submitting ? "등록 중…" : `선택한 ${checkedSteps.length}개 스텝 등록`}
          </button>
          {checkedSteps.length > 0 && missingSituation && <small className="missing">선택한 모든 스텝에 상황을 지정해 주세요.</small>}
        </div>
        <ErrorBox error={submitError} />

        {result && (
          <section className="db-register-result" aria-label="DB 등록 결과" aria-live="polite">
            <p role="status" className="success">
              신규 등록 {Math.max(0, result.registered_count - result.replayed_count)}건 · 재사용 {result.replayed_count}건 · OCR 검증 시작 {result.verification_triggered_count}건
            </p>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr><th>스텝</th><th>결과</th><th>Screenshot</th><th>검증 실행 (verification_run_id)</th><th>오류</th></tr>
                </thead>
                <tbody>
                  {result.items.map(item => (
                    <tr key={`${item.step_index}-${item.situation_id}`}>
                      <td>#{item.step_index}{item.step_name ? ` ${item.step_name}` : ""}</td>
                      <td><span className={`status-badge ${item.error ? "quality-fail" : "quality-pass"}`}>{registerItemLabel(item)}</span></td>
                      <td>{item.screenshot_id ? <code>{item.screenshot_id.slice(0, 8)}</code> : "—"}</td>
                      <td>
                        {item.verification_run_id ? <code>{item.verification_run_id.slice(0, 8)}</code> : "—"}
                        {item.verification_replayed ? <small> (재사용)</small> : null}
                      </td>
                      <td>{item.error ? <span className="missing">{item.error}</span> : "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        )}
      </div>
    </div>
  );
}
