"use client";
import { useCallback, useEffect, useState } from "react";
import { Eye, HardDrive, Pin, Trash2 } from "lucide-react";
import { api } from "../lib/api";
import type { StorageCleanupResponse, StorageSummary } from "../lib/types";
import { ErrorBox, IsoTime } from "./common";

export function formatBytes(bytes: number): string {
  if (!Number.isFinite(bytes) || bytes <= 0) return "0 B";
  const units = ["B", "KB", "MB", "GB", "TB"];
  let idx = 0;
  let value = bytes;
  while (value >= 1024 && idx < units.length - 1) {
    value /= 1024;
    idx += 1;
  }
  return `${idx === 0 ? Math.round(value) : value.toFixed(1)} ${units[idx]}`;
}

const CATEGORY_COLORS: Record<string, string> = {
  qa_runs: "storage-seg-runs",
  recordings: "storage-seg-recordings",
  screenshots: "storage-seg-screenshots",
};

export function StorageMaintenanceCard({ refreshTick }: { refreshTick: number }) {
  const [summary, setSummary] = useState<StorageSummary | null>(null);
  const [loading, setLoading] = useState(false);
  const [olderThanDays, setOlderThanDays] = useState("30");
  const [preview, setPreview] = useState<StorageCleanupResponse | null>(null);
  const [confirmCleanup, setConfirmCleanup] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const loadSummary = useCallback((signal?: AbortSignal) => {
    if (typeof api.getStorageSummary !== "function") return;
    setLoading(true);
    api.getStorageSummary(undefined, signal)
      .then(data => {
        if (!signal?.aborted) setSummary(data);
      })
      .catch(() => {
        /* Older backends or unit tests that do not mock /system/storage keep diagnostics clean. */
      })
      .finally(() => {
        if (!signal?.aborted) setLoading(false);
      });
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    loadSummary(controller.signal);
    return () => controller.abort();
  }, [refreshTick, loadSummary]);

  async function runCleanup(dryRun: boolean) {
    const trimmed = olderThanDays.trim();
    const days = /^\d+$/.test(trimmed) ? Number(trimmed) : NaN;
    if (!Number.isInteger(days) || days < 1 || days > 3650) {
      setError(new Error("보관 일수는 1~3650 사이의 정수로 입력해 주세요."));
      return;
    }
    setBusy(true);
    setError(null);
    setNotice(null);
    try {
      const res = await api.cleanupStorage({ older_than_days: days, dry_run: dryRun });
      setPreview(res);
      setConfirmCleanup(false);
      if (!dryRun) {
        const trashed = res.trashed_count ?? 0;
        const movedBytes = res.moved_bytes ?? res.total_bytes;
        setNotice(`오래된 QA 실행 ${trashed}건(${formatBytes(movedBytes)})을 OS 휴지통으로 이동했습니다. 고정 기준선 ${res.skipped_pinned?.length ?? 0}건은 보존되었습니다.`);
        loadSummary();
      }
    } catch (issue) {
      setError(issue);
    } finally {
      setBusy(false);
    }
  }

  if (!summary && !loading) return null;

  const totalBytes = summary?.total_bytes ?? 0;
  const pinnedCount = summary?.pinned_run_ids?.length ?? 0;

  return (
    <article className="diag-card diag-storage-card" aria-labelledby="diag-storage-title">
      <h2 id="diag-storage-title">
        <span className="diag-card-title"><HardDrive size={18} aria-hidden="true" /><span>저장소 용량 &amp; 비파괴 정리</span></span>{" "}
        <span className="status-badge diag-badge-ok tabular-nums">{formatBytes(totalBytes)}</span>
      </h2>

      {summary && (
        <>
          <div className="storage-stack-bar" role="img" aria-label={`총 저장소 사용량 ${formatBytes(totalBytes)}`}>
            {summary.categories.map(cat => {
              const pct = totalBytes > 0 ? Math.max(cat.bytes > 0 ? 4 : 0, (cat.bytes / totalBytes) * 100) : 0;
              return (
                <div
                  key={cat.key}
                  className={`storage-seg ${CATEGORY_COLORS[cat.key] ?? "storage-seg-other"}`}
                  style={{ width: `${pct}%` }}
                  title={`${cat.label ?? cat.key}: ${formatBytes(cat.bytes)}`}
                />
              );
            })}
          </div>

          <dl className="storage-legend tabular-nums">
            {summary.categories.map(cat => (
              <div key={cat.key} className="storage-row-inline">
                <dt><span className={`storage-dot ${CATEGORY_COLORS[cat.key] ?? "storage-seg-other"}`} aria-hidden="true" />{cat.label ?? cat.key}</dt>
                <dd>
                  {formatBytes(cat.bytes)}
                  {typeof cat.file_count === "number" ? ` (${cat.file_count}개)` : ""}
                </dd>
              </div>
            ))}
            <div className="storage-row-inline">
              <dt><Pin size={12} aria-hidden="true" />보호된 고정 기준선 (Pin)</dt>
              <dd>{pinnedCount}개 (정리 대상에서 항상 제외)</dd>
            </div>
          </dl>

          <div className="storage-cleanup-controls">
            <label className="field">
              <span>보관 일수 (이전 미고정 QA 실행 정리)</span>
              <input
                type="number"
                min={1}
                max={3650}
                value={olderThanDays}
                disabled={busy}
                onChange={e => { setOlderThanDays(e.target.value); setPreview(null); setConfirmCleanup(false); }}
              />
            </label>
            <button type="button" disabled={busy} onClick={() => void runCleanup(true)}>
              <Eye size={15} aria-hidden="true" />{busy ? "확인 중…" : "정리 대상 미리보기"}
            </button>
          </div>

          <ErrorBox error={error} />
          {notice && <p role="status" className="success">{notice}</p>}

          {preview && (
            <section className="storage-cleanup-preview" aria-label="저장소 정리 미리보기">
              <p className="muted tabular-nums">
                {preview.dry_run ? "미리보기 (파일 미변경 · 전체 프로젝트 및 공용 공간 대상)" : "실행 완료"} · 정리 대상 {preview.candidates.length}건 ({formatBytes(preview.total_bytes)}) · 고정 기준선 보존 {preview.skipped_pinned?.length ?? 0}건
              </p>
              {preview.candidates.length > 0 && (
                <ul className="muted tabular-nums">
                  {preview.candidates.slice(0, 10).map(item => (
                    <li key={item.id}>
                      <code>{item.id.slice(0, 12)}</code> · [{item.project_slug ? item.project_slug : "공용"}] · {formatBytes(item.bytes)}{item.created_at ? <> · <IsoTime value={item.created_at} /></> : null}
                    </li>
                  ))}
                  {preview.candidates.length > 10 && <li>… 외 {preview.candidates.length - 10}건</li>}
                </ul>
              )}
              {preview.candidates.length > 0 && preview.dry_run && !confirmCleanup && (
                <button type="button" className="primary" disabled={busy} onClick={() => setConfirmCleanup(true)}>
                  <Trash2 size={15} aria-hidden="true" />선택 대상 {preview.candidates.length}건 휴지통으로 이동…
                </button>
              )}
              {confirmCleanup && (
                <div className="confirm" role="alertdialog" aria-label="휴지통 이동 확인">
                  <p>
                    <strong>모든 프로젝트 및 공용 공간</strong>의 {olderThanDays.trim()}일 이전 QA 실행 중 고정 기준선(Pin)과 최신 기준선은 보존되며,
                    나머지 {preview.candidates.length}건({formatBytes(preview.total_bytes)})은 영구 삭제 없이 OS 휴지통으로 이동합니다. 진행할까요?
                  </p>
                  <button type="button" className="primary" disabled={busy} onClick={() => void runCleanup(false)}>
                    {busy ? "이동 중…" : "휴지통 이동 확인"}
                  </button>
                  <button type="button" disabled={busy} onClick={() => setConfirmCleanup(false)}>취소</button>
                </div>
              )}
              {preview.errors && preview.errors.length > 0 && (
                <p role="alert" className="diag-error-text">일부 항목 오류: {preview.errors.map(e => `${e.id ?? "?"}: ${e.reason}`).join(", ")}</p>
              )}
            </section>
          )}
        </>
      )}
    </article>
  );
}
