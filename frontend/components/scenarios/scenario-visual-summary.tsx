"use client";
/** 시나리오 페이지 상단: "화면 눌러서 바로 만들기" 히어로, 핵심 요약 배지, 화면 흐름(State Flow). 스토리보드는 children으로 받습니다. */
import { useId, type MouseEvent, type ReactNode } from "react";
import { AlertCircle, ChevronRight, Video } from "lucide-react";
import type { ScenarioDocumentModel } from "./scenario-document";
import type { ScenarioContentSummary } from "./scenario-helpers";

export interface ScenarioRecordCtaProps {
  href: string;
  /** Return false to keep the user on this page (e.g. unsaved edits). */
  confirmLeave: () => boolean;
  /** A scenario is already open: running it is the main action, so this one steps back. */
  quiet?: boolean;
}

export function ScenarioRecordCta({ href, confirmLeave, quiet = false }: ScenarioRecordCtaProps) {
  const nameId = useId();
  function onClick(event: MouseEvent<HTMLAnchorElement>) {
    const opensNewTab = event.ctrlKey || event.metaKey || event.shiftKey;
    if (!opensNewTab && !confirmLeave()) event.preventDefault();
  }
  return (
    <a className={quiet ? "button toss-hero-cta is-quiet" : "button primary toss-hero-cta"} href={href} onClick={onClick} aria-labelledby={nameId}>
      <Video size={22} aria-hidden />
      <span className="toss-hero-cta-text">
        <strong>{quiet ? "새로 녹화하기" : "화면 눌러서 만들기"}</strong>
        <span id={nameId}>기기에서 새 시나리오 녹화하기</span>
      </span>
    </a>
  );
}

export interface StateFlowNode { label: string; /** False when a step refers to a screen that `states` does not define (the backend rejects it). */ defined: boolean }

/** Screens in the order the steps visit them; staying on the same screen does not repeat it. */
export function buildStateFlow(model: Pick<ScenarioDocumentModel, "states" | "steps">): { path: StateFlowNode[]; unused: string[] } {
  const defined = new Set(model.states.map(state => state.name));
  const visited = new Set<string>();
  const path: StateFlowNode[] = [];
  const visit = (names: readonly string[]) => {
    if (names.length === 0) return;
    names.forEach(name => visited.add(name));
    const label = names.join(" / ");
    if (path.at(-1)?.label !== label) path.push({ label, defined: names.every(name => defined.has(name)) });
  };
  model.steps.forEach(step => { visit(step.expectedBeforeStates); visit(step.expectedAfterStates); });
  return { path, unused: model.states.map(state => state.name).filter(name => name && !visited.has(name)) };
}

function StateFlow({ model }: { model: ScenarioDocumentModel }) {
  const { path, unused } = buildStateFlow(model);
  if (path.length === 0 && unused.length === 0) return null;
  return (
    <div className="toss-flow">
      {path.length > 0 && (
        <ol className="toss-flow-path" aria-label="화면 흐름">
          {path.map((node, index) => (
            <li key={index}>
              {index > 0 && <ChevronRight size={15} aria-hidden />}
              <span className={node.defined ? "toss-flow-chip" : "toss-flow-chip is-missing"} title={node.defined ? undefined : "상태(states)에 등록되지 않은 화면입니다."}>
                {node.label}{!node.defined && <span className="sr-only"> (등록되지 않은 화면)</span>}
              </span>
            </li>
          ))}
        </ol>
      )}
      {unused.length > 0 && <p className="toss-flow-unused">아직 스텝에 연결되지 않은 화면: {unused.join(", ")}</p>}
    </div>
  );
}

export interface ScenarioVisualSummaryProps {
  summary: ScenarioContentSummary;
  model: ScenarioDocumentModel;
  /** Opens the raw source editor so an unreadable document can be fixed. */
  onFixSource: () => void;
  /** Primary call to action shown in the hero card. */
  hero: ReactNode;
  /** Storyboard; rendered only when the document is readable. */
  children: ReactNode;
}

export function ScenarioVisualSummary({ summary, model, onFixSource, hero, children }: ScenarioVisualSummaryProps) {
  const readable = summary.parseError === null;
  return (
    <section className="scenario-visual" aria-label="시나리오 한눈에 보기">
      <div className="toss-hero">
        <div className="toss-hero-copy">
          <h2>{summary.name || "시나리오 한눈에 보기"}</h2>
          {summary.steps.length === 0 && <p>기기 화면을 누르면 스텝이 자동으로 만들어져요.</p>}
          {readable && (
            <div className="toss-chip-row">
              <span className="toss-chip">스텝 {summary.steps.length}개</span>
              <span className="toss-chip">화면 {summary.states.length}개</span>
            </div>
          )}
        </div>
        {hero}
      </div>
      {readable ? <><StateFlow model={model} />{children}</> : (
        <div className="notice scenario-parse-notice">
          <AlertCircle size={18} aria-hidden />
          <span>카드로 표시할 수 없습니다. {summary.parseError}</span>
          <button type="button" onClick={onFixSource}>원본 코드 열기</button>
        </div>
      )}
    </section>
  );
}
