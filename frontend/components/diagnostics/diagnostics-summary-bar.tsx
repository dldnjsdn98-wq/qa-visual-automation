"use client";
/** 환경 진단 상단 종합 요약: "지금 라이브 QA를 쓸 수 있는가"를 한 문장과 1줄 상태 칩으로 보여 줍니다. */
import { AlertTriangle, CheckCircle2, Database, HardDrive, MonitorPlay, RefreshCw, ScanText, Smartphone, type LucideIcon } from "lucide-react";
import type { SystemDiagnostics } from "../../lib/types";
import { IsoTime } from "../common";
import { summarizeDiagnosticsHealth, type HealthChipKey } from "./diagnostics-helpers";

const chipIcons: Record<HealthChipKey, LucideIcon> = { adb: Smartphone, scrcpy: MonitorPlay, ios: Smartphone, ocr: ScanText, db: Database };

export function DiagnosticsSummaryBar({ data, loading, onRefresh }: { data?: SystemDiagnostics; loading: boolean; onRefresh: () => void }) {
  const health = data ? summarizeDiagnosticsHealth(data) : null;
  const Icon = !health ? HardDrive : health.ready ? CheckCircle2 : AlertTriangle;
  const tone = !health ? "idle" : health.ready ? "ok" : "warn";

  return <section className="diag-summary" aria-label="환경 요약">
    <span className={`diag-summary-icon diag-summary-icon-${tone}`}><Icon size={24} aria-hidden="true" /></span>
    <div className="diag-summary-copy">
      <h2>{health ? health.title : loading ? "환경을 확인하고 있어요" : "환경 상태를 확인하지 못했어요"}</h2>
      {health && <p>{health.description}</p>}
      {health && <ul className="diag-chip-row" aria-label="도구 상태">
        {health.chips.map(chip => {
          const ChipIcon = chipIcons[chip.key];
          return <li key={chip.key} className={`diag-chip diag-badge-${chip.tone}`}><ChipIcon size={14} aria-hidden="true" /><strong>{chip.label}</strong> {chip.text}</li>;
        })}
      </ul>}
    </div>
    <div className="diag-summary-actions">
      <button type="button" onClick={onRefresh} disabled={loading}><RefreshCw size={15} aria-hidden="true" />새로고침</button>
      <span className="muted" role="status" aria-live="polite">{loading ? "진단 정보를 확인하는 중…" : data ? <>마지막 확인: <IsoTime value={data.checked_at} /></> : ""}</span>
    </div>
  </section>;
}
