"use client";
import { useEffect, useMemo, useRef, useState } from "react";
import { ChevronDown } from "lucide-react";
import { ApiError, api, getDesktopBridge, type DesktopAppStatus, type QaDesktopBridge } from "../lib/api";
import { isQaJobTerminal, qaJobProgressPercent, qaJobStatusLabel } from "../lib/qa-job-events";
import type { QaBatchJob } from "../lib/types";
import { changeSelection, initialNavigation, navigationTransition, navigationUrl, parseNavigation, type Navigation, type View } from "../lib/navigation";
import { SHORTCUT_REFRESH_EVENT, SHORTCUT_SAVE_EVENT } from "../lib/shortcuts";
import { Catalog, type Options } from "./catalog";
import { Empty, ErrorBox, Select, useLookup } from "./common";
import { DashboardHome } from "./dashboard-home";
import { DbRequiredCard } from "./db-required-card";
import { FirstRunBootstrapCard } from "./first-run-bootstrap";
import { LiveManagerView } from "./live-manager";
import { multiJobsAggregateProgress } from "./live/batch-job-panel";
import { useMultiQaJobTracker } from "./live/use-multi-qa-job-tracker";
import { ProjectProfilePanel } from "./project-profile-panel";
import { ScenariosView } from "./scenarios";
import { Strings } from "./strings";
import { DiagnosticsBanner, SystemDiagnosticsView } from "./system-diagnostics";
import { ScreenshotDetail, ScreenshotList, Upload } from "./screenshots";

function DesktopConnectionStatus() {
  const [bridge, setBridge] = useState<QaDesktopBridge>();
  const [status, setStatus] = useState<DesktopAppStatus>();
  const [loading, setLoading] = useState(false);
  const [failed, setFailed] = useState(false);
  const [tick, setTick] = useState(0);
  const [restarting, setRestarting] = useState(false);
  const [restartError, setRestartError] = useState<string>();
  const mounted = useRef(true);

  useEffect(() => { mounted.current = true; return () => { mounted.current = false; }; }, []);
  useEffect(() => {
    setBridge(getDesktopBridge());
  }, []);

  useEffect(() => {
    if (!bridge) return;
    let cancelled = false;
    setLoading(true);
    setFailed(false);
    bridge.getStatus()
      .then(result => {
        if (cancelled) return;
        setStatus(result);
        setFailed(false);
      })
      .catch(() => {
        if (cancelled) return;
        setStatus(undefined);
        setFailed(true);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => { cancelled = true; };
  }, [bridge, tick]);

  if (!bridge) return null;

  const restartBackend = bridge.restartBackend;
  async function restart() {
    if (!bridge || !restartBackend || restarting) return;
    setRestarting(true);
    setRestartError(undefined);
    try {
      await restartBackend.call(bridge);
    } catch (issue) {
      if (mounted.current) setRestartError(issue instanceof Error ? issue.message : String(issue));
    } finally {
      if (mounted.current) {
        setRestarting(false);
        setTick(value => value + 1);
      }
    }
  }

  const tone = loading ? "checking" : failed || !status?.backendReady ? "unavailable" : "ready";
  const label = loading
    ? "Desktop · Backend 확인 중…"
    : failed
      ? "Desktop · 상태 확인 실패"
      : status?.backendReady
        ? "Desktop · Backend 연결됨"
        : `Desktop · Backend 대기 중${status?.backendError ? ` (${status.backendError})` : ""}`;

  return (
    <div className={`desktop-status desktop-status-${tone}`} role="status" aria-live="polite">
      <span className="desktop-status-label">{label}</span>
      <code className="desktop-status-url">{status?.apiBaseUrl || bridge.apiBaseUrl}</code>
      {/* A manual refresh dismisses a stale restart failure; the automatic post-restart refresh keeps it visible. */}
      <button type="button" onClick={() => { setRestartError(undefined); setTick(value => value + 1); }} disabled={loading}>상태 새로고침</button>
      {restartBackend && <button type="button" onClick={() => void restart()} disabled={loading || restarting} aria-busy={restarting || undefined}>Backend 재시작</button>}
      {restartError && <span className="desktop-status-error" role="alert">{`Backend 재시작 실패: ${restartError}`}</span>}
    </div>
  );
}

/**
 * Keeps following active batch job(s) while the Live QA view that started them is not mounted
 * (other page or other project), so the header pill stays current and clears itself once terminal.
 */
function BackgroundQaJobWatcher({ jobs, onChange }: { jobs: QaBatchJob[]; onChange: (jobs: QaBatchJob[]) => void }) {
  const { jobs: tracked } = useMultiQaJobTracker(jobs);
  const onChangeRef = useRef(onChange);
  const initialRef = useRef(tracked);
  useEffect(() => { onChangeRef.current = onChange; });
  useEffect(() => {
    if (tracked === initialRef.current) return;
    initialRef.current = tracked;
    onChangeRef.current(tracked.filter(item => !isQaJobTerminal(item)));
  }, [tracked]);
  return null;
}

/** Compact header pill for queued / running / cancelling batch job(s); clicking it opens Live QA. */
export function LiveJobPill({ job, jobs, onOpen }: { job: QaBatchJob; jobs?: QaBatchJob[]; onOpen: () => void }) {
  const activeList = jobs && jobs.length > 0 ? jobs : [job];
  const isMulti = activeList.length > 1;
  const agg = multiJobsAggregateProgress(activeList);
  const label = isMulti
    ? `멀티 배치 ${agg.activeCount}대 실행 중 · ${agg.completedScenarios}/${agg.totalScenarios} · ${agg.percent}%`
    : `배치 ${qaJobStatusLabel(job.status)} · ${job.completed_scenarios}/${job.total_scenarios} · ${qaJobProgressPercent(job)}%`;
  return (
    <button
      type="button"
      className="live-job-pill"
      onClick={onOpen}
      aria-label={`${label} — 라이브 QA에서 보기`}
      title={isMulti ? activeList.map(j => `${j.serial}: ${j.current_scenario || qaJobStatusLabel(j.status)}`).join("\n") : (job.current_scenario ? `현재 ${job.current_scenario}` : undefined)}
    >
      <span className="live-job-pill-dot" aria-hidden="true" />
      <span>{label}</span>
    </button>
  );
}

/** Confirmation copy for switching projects while Live QA work is in progress; `null` when nothing is running. */
export function projectSwitchWarning(recording: boolean, batchActive: boolean): string | null {
  if (!recording && !batchActive) return null;
  const lines = ["프로젝트를 전환할까요?"];
  if (recording) lines.push("· 진행 중인 매크로 녹화는 전환 후 이 화면에서 중지·저장할 수 없습니다.");
  if (batchActive) lines.push("· 배치 실행은 중단되지 않고 계속되며, 상단 진행 표시로 확인할 수 있습니다.");
  return lines.join("\n");
}

const titles: Record<View, string> = { dashboard: "홈", live: "라이브 QA", scenarios: "시나리오", diagnostics: "환경 진단", strings: "문자열", screenshots: "스크린샷", upload: "스크린샷 올리기", projects: "프로젝트", builds: "빌드", locales: "언어", categories: "카테고리", situations: "상황", detail: "스크린샷 상세" };
/** Compact 2-character badges shown via CSS ::before when the sidebar rail is collapsed (56px). */
const navShortLabels: Record<View, string> = { dashboard: "DB", live: "LV", scenarios: "SC", strings: "ST", screenshots: "SS", upload: "UP", projects: "PJ", builds: "BD", locales: "LC", categories: "CT", situations: "SI", diagnostics: "DG", detail: "DT" };
interface NavGroup { id: string; title: string; views: readonly View[]; /** Folded until needed: these pages require PostgreSQL and a project. */ foldable?: boolean }
/** UI-UX-01 sidebar IA: every navigable view appears exactly once; only the four everyday pages are always visible. */
const navGroups: readonly NavGroup[] = [
  { id: "main", title: "자동화 QA", views: ["dashboard", "live", "scenarios", "diagnostics"] },
  { id: "l10n", title: "스크린샷 검수", views: ["strings", "screenshots", "upload"], foldable: true },
  { id: "catalog", title: "기준 정보", views: ["projects", "builds", "locales", "categories", "situations"], foldable: true },
];

function SidebarGroup({ group, state, expanded }: { group: NavGroup; state: Navigation; expanded: boolean }) {
  /** `null` follows the page: a group opens by itself when it holds the current page. */
  const [choice, setChoice] = useState<boolean | null>(null);
  const holdsCurrent = group.views.includes(state.view);
  const open = !group.foldable || expanded || (choice ?? holdsCurrent);
  const titleId = `nav-group-${group.id}`;
  return (
    <div className="nav-group" role="group" aria-labelledby={titleId}>
      {group.foldable
        ? <button type="button" className="nav-group-title nav-group-toggle" id={titleId} aria-expanded={open} tabIndex={expanded ? -1 : undefined} onClick={() => setChoice(!open)}>{group.title}<ChevronDown size={14} aria-hidden /></button>
        : <p className="nav-group-title" id={titleId}>{group.title}</p>}
      {open && group.views.map(view => (
        <a key={view} data-short={navShortLabels[view]} title={titles[view]} href={navigationUrl({ ...state, view, id: "" })} aria-current={state.view === view ? "page" : undefined}><span className="nav-label">{titles[view]}</span></a>
      ))}
    </div>
  );
}

/** UI-UX-02: last user-selected project ID (local preference only; never trusted without a projects.data match). */
export const LAST_PROJECT_STORAGE_KEY = "qa_visual_last_project_id";
/** UI-UX-08: collapsible sidebar rail preference (`"1"` = collapsed 56px rail for half-screen emulator docking). */
export const SIDEBAR_COLLAPSED_STORAGE_KEY = "qa_visual_sidebar_collapsed";
/** UI-UX-08: custom window events dispatched by global workspace keyboard shortcuts. */
export { SHORTCUT_SAVE_EVENT, SHORTCUT_REFRESH_EVENT };

function readLastProject(): string {
  try { return window.localStorage.getItem(LAST_PROJECT_STORAGE_KEY) ?? ""; } catch { return ""; }
}
function writeLastProject(id: string) {
  try {
    if (id) window.localStorage.setItem(LAST_PROJECT_STORAGE_KEY, id);
    else window.localStorage.removeItem(LAST_PROJECT_STORAGE_KEY);
  } catch { /* storage unavailable (private mode / quota): selection still works for this session */ }
}
function readSidebarCollapsed(): boolean {
  try { return window.localStorage.getItem(SIDEBAR_COLLAPSED_STORAGE_KEY) === "1"; } catch { return false; }
}
function writeSidebarCollapsed(collapsed: boolean) {
  try {
    if (collapsed) window.localStorage.setItem(SIDEBAR_COLLAPSED_STORAGE_KEY, "1");
    else window.localStorage.removeItem(SIDEBAR_COLLAPSED_STORAGE_KEY);
  } catch { /* storage unavailable */ }
}
function isEditableTarget(target: EventTarget | null): boolean {
  if (!(target instanceof HTMLElement)) return false;
  if (target.isContentEditable) return true;
  const tag = target.tagName;
  return tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT";
}

export default function Workspace() {
  const [state, setState] = useState<Navigation>(initialNavigation); const [revision, setRevision] = useState(0);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [bootstrapNotice, setBootstrapNotice] = useState("");
  useEffect(() => { setSidebarCollapsed(readSidebarCollapsed()); }, []);
  const toggleSidebar = () => {
    setSidebarCollapsed(prev => {
      const next = !prev;
      writeSidebarCollapsed(next);
      return next;
    });
  };
  useEffect(() => { const read = () => { if (window.location.hash !== "#main-content") setState(parseNavigation(window.location.hash)); }; read(); window.addEventListener("hashchange", read); return () => window.removeEventListener("hashchange", read); }, []);
  function go(next: Navigation) { const transitioned = navigationTransition(state, next); setState(transitioned); window.location.hash = navigationUrl(transitioned); }
  const changed = () => setRevision(value => value + 1);
  // UI-UX-08: global keyboard shortcuts (Ctrl+B sidebar toggle, Ctrl+S scenario save, Alt+R refresh).
  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.defaultPrevented || event.repeat) return;
      const key = event.key.toLowerCase();
      const code = event.code;
      if ((event.ctrlKey || event.metaKey) && !event.altKey && !event.shiftKey) {
        if (key === "b" || code === "KeyB") {
          if (event.target instanceof HTMLElement && event.target.isContentEditable) return;
          event.preventDefault();
          toggleSidebar();
          return;
        }
        if ((key === "s" || code === "KeyS") && state.view === "scenarios") {
          event.preventDefault();
          window.dispatchEvent(new CustomEvent(SHORTCUT_SAVE_EVENT));
          return;
        }
      }
      if (event.altKey && !event.ctrlKey && !event.metaKey && !event.shiftKey && (key === "r" || code === "KeyR")) {
        if (isEditableTarget(event.target)) return;
        event.preventDefault();
        // Keep Live QA / Scenarios mounted (never drop unsaved drafts or live sessions on Alt+R).
        if (state.view !== "live" && state.view !== "scenarios") {
          setRevision(value => value + 1);
        }
        window.dispatchEvent(new CustomEvent(SHORTCUT_REFRESH_EVENT));
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [state.view]);
  // M4-4a + Multi-Device: Live QA busy state lifted for the header pill and the project-switch guard.
  const [liveJobs, setLiveJobs] = useState<QaBatchJob[]>([]);
  const [liveRecording, setLiveRecording] = useState(false);
  const activeLiveJobs = useMemo(() => liveJobs.filter(item => !isQaJobTerminal(item)), [liveJobs]);
  const liveJob = activeLiveJobs[0] ?? null;
  const liveJobActive = activeLiveJobs.length > 0;
  const handleLegacyActiveJobChange = (job: QaBatchJob | null) => {
    setLiveJobs(job && !isQaJobTerminal(job) ? [job] : []);
  };
  /** Ask before a project switch would unmount an in-progress recording / batch view. Returns `false` to cancel. */
  const confirmProjectSwitch = (nextProject: string) => {
    if (nextProject === state.project) return true;
    const warning = projectSwitchWarning(liveRecording, liveJobActive);
    return warning === null || window.confirm(warning);
  };
  const projects = useLookup("projects", "", revision);
  const activeProject = projects.data?.find(p => p.id === state.project) ?? null;
  // true until the one-time initial restore is decided; Live QA / Scenarios wait so they never mount in the legacy scope first.
  // Starts true on server and client alike (no hydration mismatch); resolved right after mount when nothing is stored.
  const [restorePending, setRestorePending] = useState(true);
  const restoreChecked = useRef(false);
  useEffect(() => {
    if (restoreChecked.current) return;
    const finish = () => { restoreChecked.current = true; setRestorePending(false); };
    // Restore only on initial load, only when the URL carries no project (the skip-link hash is left untouched),
    // and only for a stored project that still exists in projects.data.
    const hash = window.location.hash;
    const stored = readLastProject();
    if (hash === "#main-content" || state.project || parseNavigation(hash).project || !stored) { finish(); return; }
    if (!projects.data) { if (projects.error) finish(); return; }
    if (projects.data.some(project => project.id === stored)) go(changeSelection(state, "project", stored));
    finish();
  }, [projects.data, projects.error, state.project]); // decided once; later state changes are user navigation
  // Recover any in-flight batch job(s) for the active project scope after a full page reload (F5).
  const activeSlug = activeProject?.slug ?? "";
  useEffect(() => {
    if (restorePending || (state.project && !activeProject)) return;
    if (liveJobActive) return;
    const controller = new AbortController();
    api.listQaJobs(controller.signal, activeSlug || null)
      .then(result => {
        if (controller.signal.aborted) return;
        const activeList = (result?.items ?? []).filter(item => !isQaJobTerminal(item));
        if (activeList.length > 0) {
          setLiveJobs(prev => (prev.some(item => !isQaJobTerminal(item)) ? prev : activeList));
        }
      })
      .catch(() => { /* Backend unavailable or legacy mocked test without listQaJobs: keep silent */ });
    return () => controller.abort();
  }, [restorePending, state.project, activeProject, activeSlug, liveJobActive]);
  const builds = useLookup("builds", state.project, revision);
  const locales = useLookup("locales", state.project, revision); const categories = useLookup("categories", state.project, revision); const situations = useLookup("situations", state.project, revision);
  const options: Options = {
    project_id: projects.data?.map(item => ({ id: item.id, label: `${item.name} · ${item.slug}` })) || [],
    build_id: builds.data?.map(item => ({ id: item.id, label: item.label })) || [],
    locale_id: locales.data?.map(item => ({ id: item.id, label: `${item.code} · ${item.name}` })) || [],
    category_id: categories.data?.map(item => ({ id: item.id, label: `${item.name} · ${item.slug}` })) || [],
    situation_id: situations.data?.filter(item => !state.category || item.category_id === state.category).map(item => ({ id: item.id, label: `${item.name} · ${item.slug}` })) || [],
  };
  const scoped = !["dashboard", "live", "projects", "scenarios", "diagnostics"].includes(state.view);
  const needsFilters = ["strings", "screenshots", "upload"].includes(state.view);
  const selection = (key: "project" | "build" | "locale" | "category" | "situation", value: string) => {
    if (key === "project") {
      if (!confirmProjectSwitch(value)) return;
      writeLastProject(value);
    }
    go(changeSelection(state, key, value));
  };
  // Live QA / Scenarios depend only on the project; unrelated catalog filters must not remount them.
  const pageKey = state.view === "live" || state.view === "scenarios"
    ? `${state.view}/${state.project}`
    : `${state.view}/${state.project}/${state.build}/${state.locale}/${state.category}/${state.situation}/${state.id}/${state.run}`;
  // A project in the URL that is not resolved yet (or no longer exists) must not fall back to the shared legacy scope.
  const projectUnresolved = Boolean(state.project) && !activeProject;
  const scopeMessage = !state.project && restorePending
    ? "마지막으로 선택한 프로젝트를 확인하는 중…"
    : !projectUnresolved
      ? null
      : projects.error
        ? "프로젝트 목록을 불러오지 못했습니다. 위의 '다시 불러오기'로 재시도하세요."
        : projects.loading || !projects.data
          ? "프로젝트 정보를 불러오는 중…"
          : "선택한 프로젝트를 찾을 수 없습니다. 상단에서 다시 선택하세요.";
  // With the DB off the project can never resolve and its selector is hidden, so offer the way out here.
  const canLeaveProject = projectUnresolved && projects.error instanceof ApiError && projects.error.code === "DATABASE_UNAVAILABLE";
  const projectScopedView = (view: "live" | "scenarios") => canLeaveProject
    ? <div className="standalone-mode-banner" role="status">
        <span><strong>DB가 꺼져 있어 선택한 프로젝트를 열 수 없어요.</strong> 라이브 QA와 시나리오는 공용 공간에서 바로 쓸 수 있어요.</span>
        <button type="button" className="primary" onClick={() => go(changeSelection(state, "project", ""))}>프로젝트 없이 계속하기</button>
      </div>
    : scopeMessage
    ? <p role="status" className="muted">{scopeMessage}</p>
    : view === "live"
      ? <LiveManagerView project={activeProject} resumeJob={liveJob} resumeJobs={activeLiveJobs} onActiveJobChange={handleLegacyActiveJobChange} onActiveJobsChange={setLiveJobs} onRecordingChange={setLiveRecording} />
      : <ScenariosView project={activeProject} />;
  // While the owning Live view is mounted its BatchJobPanel tracks the jobs; otherwise the header watcher does.
  const liveOwnsJob = liveJobActive && state.view === "live" && !scopeMessage && activeLiveJobs.every(j => (j.project_slug ?? "") === (activeProject?.slug ?? ""));
  const screenshotDetailProps = {
    state,
    options: { ...options, situation_id: situations.data?.map(item => ({ id: item.id, label: `${item.name} · ${item.slug}` })) || [] },
    selectedRunId: state.run,
  };
  const projectsDbUnavailable = projects.error instanceof ApiError && projects.error.code === "DATABASE_UNAVAILABLE";
  const standaloneDbFreeView = !state.project && (state.view === "dashboard" || state.view === "live" || state.view === "scenarios" || state.view === "diagnostics");
  const isStandaloneDbUnavailable = standaloneDbFreeView && projectsDbUnavailable;
  // DB-only pages explain the No-DB mode instead of showing a raw 503. The verdict is held while a re-check is in
  // flight so the card does not flicker away; any other API error still goes to ErrorBox.
  const dbDownRef = useRef(false);
  if (!projects.loading) dbDownRef.current = projectsDbUnavailable;
  const showDbRequired = ((scoped && !state.project) || state.view === "projects") && dbDownRef.current;
  const lookups = [builds, locales, categories, situations];
  return <div className={sidebarCollapsed ? "workspace workspace-collapsed" : "workspace"}><a className="skip" href="#main-content">본문 바로가기</a><aside><div className="brand-row"><div className="brand">GAME QA<span>게임 화면 자동 검수</span></div><button type="button" className="sidebar-toggle" aria-expanded={!sidebarCollapsed} aria-label={sidebarCollapsed ? "사이드바 펼치기 (Ctrl+B)" : "사이드바 접기 (Ctrl+B)"} title={sidebarCollapsed ? "사이드바 펼치기 (Ctrl+B)" : "사이드바 접기 (Ctrl+B)"} onClick={toggleSidebar}>{sidebarCollapsed ? "»" : "«"}</button></div><nav aria-label="주 메뉴">{navGroups.map(group => <SidebarGroup key={group.id} group={group} state={state} expanded={sidebarCollapsed} />)}</nav><p className="sidebar-note"><small className="sidebar-shortcuts">Ctrl+S 저장 · Alt+R 새로고침</small></p></aside>
    <div className="content"><header><div><h1>{titles[state.view]}</h1><DesktopConnectionStatus />{liveJob && liveJobActive && <LiveJobPill job={liveJob} jobs={activeLiveJobs} onOpen={() => go({ ...state, view: "live", id: "" })} />}</div>{!dbDownRef.current && <Select label="프로젝트" value={state.project} onChange={value => selection("project", value)} items={options.project_id} disabled={projects.loading} />}</header>
      {liveJobActive && !liveOwnsJob && <BackgroundQaJobWatcher key={activeLiveJobs.map(j => j.job_id).join(",")} jobs={activeLiveJobs} onChange={setLiveJobs} />}
      {isStandaloneDbUnavailable ? (
        <div className="standalone-mode-banner" role="status">
          <span>
            <strong>로컬 독립 모드</strong> · DB 없이도 라이브 QA와 시나리오를 그대로 쓸 수 있어요.
          </span>
          <button type="button" onClick={projects.reload}>DB 연결 다시 확인</button>
        </div>
      ) : !showDbRequired && (
        <ErrorBox error={projects.error} retry={projects.reload} />
      )}
      {projects.loading && !dbDownRef.current && (scoped || state.view === "projects") && <p role="status" className="muted">프로젝트를 불러오는 중…</p>}
      {state.project && <>{lookups.map((lookup, index) => <ErrorBox key={index} error={lookup.error} retry={lookup.reload} />)}{lookups.some(lookup => lookup.loading) && <p role="status" className="muted">프로젝트 선택 항목을 불러오는 중…</p>}</>}
      <main id="main-content" tabIndex={-1}>
        {needsFilters && state.project && <section className="filters" aria-label="데이터 필터">{(["build", "locale", "category", "situation"] as const).map(key => <Select key={key} label={key[0].toUpperCase() + key.slice(1)} value={state[key]} onChange={value => selection(key, value)} items={options[`${key}_id`]} required={state.view === "upload"} disabled={lookups.some(lookup => lookup.loading)} />)}<button onClick={() => go({ ...initialNavigation, view: state.view, project: state.project })}>필터 초기화</button></section>}
        {showDbRequired && <DbRequiredCard checking={projects.loading} onOpenLive={() => go({ ...state, view: "live", id: "" })} onOpenDiagnostics={() => go({ ...state, view: "diagnostics", id: "" })} onRetry={state.view === "projects" ? changed : projects.reload} />}
        {scoped && !state.project ? !showDbRequired && <Empty>오른쪽 위에서 프로젝트를 고르거나 [기준 정보 → 프로젝트]에서 새로 만들어 주세요.</Empty> : <div key={pageKey}>
          {state.view === "dashboard" && <><DiagnosticsBanner onOpenDiagnostics={() => go({ ...state, view: "diagnostics", id: "" })} />{bootstrapNotice && <p role="status" className="success">{bootstrapNotice}</p>}{projects.data && projects.data.length === 0 && <FirstRunBootstrapCard onCreated={(project, message) => { writeLastProject(project.id); setBootstrapNotice(message); changed(); go(changeSelection(state, "project", project.id)); }} />}<DashboardHome hrefFor={view => navigationUrl({ ...state, view, id: "" })} projectCount={projects.data?.length} /></>}
          {state.view === "live" && projectScopedView("live")}
          {state.view === "projects" && <><Catalog kind="projects" project="" options={options} revision={revision} onChanged={changed} onSelectProject={id => { if (!confirmProjectSwitch(id)) return; writeLastProject(id); go({ ...initialNavigation, project: id, view: "builds" }); }} />{activeProject && <ProjectProfilePanel project={activeProject} />}</>}
          {(["builds", "locales", "categories", "situations"] as string[]).includes(state.view) && <Catalog kind={state.view as "builds" | "locales" | "categories" | "situations"} project={state.project} options={options} defaults={{ category_id: state.category }} revision={revision} onChanged={changed} />}
          {state.view === "strings" && <Strings state={state} options={options} revision={revision} changed={changed} />}
          {state.view === "screenshots" && <ScreenshotList state={state} options={options} revision={revision} />}
          {state.view === "upload" && <Upload state={state} go={go} changed={changed} />}
          {state.view === "scenarios" && projectScopedView("scenarios")}
          {state.view === "diagnostics" && <SystemDiagnosticsView />}
          {state.view === "detail" && <ScreenshotDetail {...screenshotDetailProps} />}
        </div>}
      </main>
    </div></div>;
}
