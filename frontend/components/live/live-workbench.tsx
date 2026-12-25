"use client";
import { useId, useRef, type KeyboardEvent, type ReactNode } from "react";
import { Check } from "lucide-react";

/** Live QA is one 4-step flow; exactly one step is on screen at a time. */
export type LiveWorkbenchTab = "connect" | "record" | "run" | "report";

export const LIVE_WORKBENCH_TABS: readonly LiveWorkbenchTab[] = ["connect", "record", "run", "report"];

export const LIVE_WORKBENCH_LABELS: Record<LiveWorkbenchTab, string> = {
  connect: "기기 연결",
  record: "녹화",
  run: "실행",
  report: "결과",
};

export interface LiveStepStatus {
  /** Short state under the step name, e.g. `Pixel 8`, `녹화 중 · 3스텝`. */
  text: string;
  done: boolean;
  /** Something is running right now (recording, batch). */
  live?: boolean;
}

export interface LiveWorkbenchProps {
  activeTab: LiveWorkbenchTab;
  onTabChange: (tab: LiveWorkbenchTab) => void;
  statuses?: Partial<Record<LiveWorkbenchTab, LiveStepStatus>>;
  /** One line telling the user what to do on this step. */
  hint?: ReactNode;
  /** Live device screen shown next to the step panel. */
  stage?: ReactNode;
  /** `false` gives the panel the full width; the stage stays mounted so streams and ROI drafts survive. */
  stageVisible?: boolean;
  panels: Record<LiveWorkbenchTab, ReactNode>;
}

/**
 * WAI-ARIA tabs with roving focus (←/→/Home/End). Every panel stays mounted so in-progress state
 * (batch SSE tracker, recording edits, report filters) survives step changes; inactive panels are
 * hidden by the `.live-workbench-panel:not(.is-active)` stylesheet rule.
 */
export function LiveWorkbench({ activeTab, onTabChange, statuses, hint, stage, stageVisible = true, panels }: LiveWorkbenchProps) {
  const baseId = useId();
  const tabRefs = useRef<Partial<Record<LiveWorkbenchTab, HTMLButtonElement | null>>>({});
  const tabId = (tab: LiveWorkbenchTab) => `${baseId}-tab-${tab}`;
  const panelId = (tab: LiveWorkbenchTab) => `${baseId}-panel-${tab}`;

  function onKeyDown(event: KeyboardEvent<HTMLDivElement>) {
    const index = LIVE_WORKBENCH_TABS.indexOf(activeTab);
    const last = LIVE_WORKBENCH_TABS.length - 1;
    const next = event.key === "ArrowRight" ? (index + 1) % LIVE_WORKBENCH_TABS.length
      : event.key === "ArrowLeft" ? (index - 1 + LIVE_WORKBENCH_TABS.length) % LIVE_WORKBENCH_TABS.length
        : event.key === "Home" ? 0
          : event.key === "End" ? last
            : -1;
    if (next < 0) return;
    event.preventDefault();
    const tab = LIVE_WORKBENCH_TABS[next];
    onTabChange(tab);
    tabRefs.current[tab]?.focus();
  }

  return (
    <div className="live-workbench">
      <div className="live-steps" role="tablist" aria-label="라이브 QA 단계" onKeyDown={onKeyDown}>
        {LIVE_WORKBENCH_TABS.map((tab, index) => {
          const status = statuses?.[tab];
          const active = activeTab === tab;
          return (
            <button
              key={tab}
              ref={node => { tabRefs.current[tab] = node; }}
              type="button"
              role="tab"
              id={tabId(tab)}
              aria-selected={active}
              aria-controls={panelId(tab)}
              tabIndex={active ? 0 : -1}
              className={`live-step${status?.done ? " is-done" : ""}${status?.live ? " is-live" : ""}`}
              onClick={() => onTabChange(tab)}
            >
              <span className="live-step-num" aria-hidden="true">{status?.done && !status.live ? <Check size={15} /> : index + 1}</span>
              <span className="live-step-copy">
                <strong>{LIVE_WORKBENCH_LABELS[tab]}</strong>
                {status && <small>{status.text}</small>}
              </span>
            </button>
          );
        })}
      </div>
      {hint}
      <div className={`live-workbench-body${stage && stageVisible ? " has-stage" : ""}`}>
        {stage && <div className={`live-workbench-stage${stageVisible ? "" : " is-hidden"}`}>{stage}</div>}
        <div className="live-workbench-panels">
          {LIVE_WORKBENCH_TABS.map(tab => (
            <div
              key={tab}
              id={panelId(tab)}
              role="tabpanel"
              aria-labelledby={tabId(tab)}
              data-tab={tab}
              data-active={activeTab === tab}
              className={`live-workbench-panel${activeTab === tab ? " is-active" : ""}`}
            >
              {panels[tab]}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
