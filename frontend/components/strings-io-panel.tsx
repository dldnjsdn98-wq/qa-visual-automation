"use client";
import { useEffect, useState } from "react";
import { api } from "../lib/api";
import type { StringExportFormat, StringImportDiffAction, StringImportResult } from "../lib/types";
import type { Options } from "./catalog";
import { ErrorBox, Select } from "./common";

const ACTION_LABELS: Record<StringImportDiffAction, string> = {
  create_key_and_entry: "신규 키+번역",
  create: "신규 번역",
  update: "수정",
  unchanged: "변경 없음",
  error: "오류",
};

function actionTone(action: StringImportDiffAction): string {
  if (action === "error") return "quality-fail";
  if (action === "create_key_and_entry" || action === "create") return "quality-pass";
  if (action === "update") return "quality-review";
  return "quality-unknown";
}

export interface StringsIoPanelProps {
  projectId: string;
  buildId: string;
  localeId: string;
  options: Options;
  onImported: () => void;
}

export function StringsIoPanel({ projectId, buildId, localeId, options, onImported }: StringsIoPanelProps) {
  const [open, setOpen] = useState(false);
  const [importBuildId, setImportBuildId] = useState(buildId);
  const [importLocaleId, setImportLocaleId] = useState(localeId);
  const [file, setFile] = useState<File | null>(null);
  const [autoCreateKeys, setAutoCreateKeys] = useState(true);
  const [stripFormulaEscape, setStripFormulaEscape] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [preview, setPreview] = useState<StringImportResult | null>(null);
  const [appliedResult, setAppliedResult] = useState<StringImportResult | null>(null);
  const [confirmApply, setConfirmApply] = useState(false);

  // Invalidate any stale dry_run preview whenever project, Build, or Locale changes.
  useEffect(() => {
    setPreview(null);
    setAppliedResult(null);
    setConfirmApply(false);
    setError(null);
  }, [projectId]);
  useEffect(() => {
    setImportBuildId(buildId);
    setPreview(null);
    setAppliedResult(null);
    setConfirmApply(false);
  }, [buildId]);
  useEffect(() => {
    setImportLocaleId(localeId);
    setPreview(null);
    setAppliedResult(null);
    setConfirmApply(false);
  }, [localeId]);

  const exportFilters = { buildId: buildId || undefined, localeId: localeId || undefined };
  const exportButtons: ReadonlyArray<{ fmt: StringExportFormat; label: string }> = [
    { fmt: "csv", label: "CSV 내보내기" },
    { fmt: "xlsx", label: "Excel (.xlsx) 내보내기" },
    { fmt: "json", label: "JSON 내보내기" },
  ];

  async function runImport(dryRun: boolean) {
    if (!file || !importBuildId) return;
    setBusy(true);
    setError(null);
    try {
      const result = await api.importStrings(projectId, {
        file,
        build_id: importBuildId,
        locale_id: importLocaleId || null,
        auto_create_keys: autoCreateKeys,
        strip_formula_escape: stripFormulaEscape,
        dry_run: dryRun,
      });
      if (dryRun) {
        setPreview(result);
        setAppliedResult(null);
        setConfirmApply(false);
      } else {
        setAppliedResult(result);
        setPreview(result);
        setConfirmApply(false);
        onImported();
      }
    } catch (issue) {
      setError(issue);
    } finally {
      setBusy(false);
    }
  }

  const previewMatchesSelection = Boolean(
    preview
    && preview.project_id === projectId
    && preview.build_id === importBuildId
    && (preview.locale_id ?? "") === importLocaleId,
  );
  const actionableCount = preview && previewMatchesSelection ? preview.created_entries_count + preview.updated_entries_count : 0;
  const hasQuotedFormulaPrefix = Boolean(
    preview
    && !stripFormulaEscape
    && preview.diffs.some(d => d.after_text && /^'[=+\-@\t\r]/.test(d.after_text)),
  );

  return (
    <section className="strings-io-bar" aria-label="문자열 가져오기 및 내보내기">
      <div className="strings-io-actions">
        <div className="strings-io-exports" role="group" aria-label="문자열 내보내기">
          {exportButtons.map(btn => (
            <a
              key={btn.fmt}
              className="button-link"
              href={api.stringsExportUrl(projectId, btn.fmt, exportFilters)}
              download
            >
              {btn.label}
            </a>
          ))}
        </div>
        <button type="button" onClick={() => setOpen(v => !v)} aria-expanded={open}>
          {open ? "가져오기 닫기" : "CSV / Excel / JSON 가져오기"}
        </button>
      </div>

      {open && (
        <div className="strings-io-panel">
          <h3>다국어 문자열 일괄 가져오기 (Import)</h3>
          <p className="muted">
            <code>+10% 공격력</code>, <code>-50 HP</code>, <code>=VIP=</code> 같은 게임 원문은 DB에 변조 없이 그대로 저장됩니다.
            스프레드시트 수식 인젝션 방어(<code>&apos;</code> 접두)는 CSV/XLSX 내보내기 시에만 적용됩니다.
          </p>

          <div className="strings-io-controls">
            <Select label="대상 Build (필수)" value={importBuildId} onChange={v => { setImportBuildId(v); setPreview(null); setConfirmApply(false); }} items={options.build_id} required disabled={busy} />
            <Select label="기본 Locale (파일에 locale_code 없을 때)" value={importLocaleId} onChange={v => { setImportLocaleId(v); setPreview(null); setConfirmApply(false); }} items={options.locale_id} disabled={busy} />
            <label className="field">
              <span>가져올 파일 (.csv, .xlsx, .json)</span>
              <input
                type="file"
                accept=".csv,.xlsx,.json,text/csv,application/json,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                disabled={busy}
                onChange={e => {
                  setFile(e.target.files?.[0] ?? null);
                  setPreview(null);
                  setAppliedResult(null);
                  setConfirmApply(false);
                  setError(null);
                }}
              />
            </label>
          </div>

          <label className="check">
            <input
              type="checkbox"
              checked={autoCreateKeys}
              disabled={busy}
              onChange={e => { setAutoCreateKeys(e.target.checked); setPreview(null); setConfirmApply(false); }}
            />
            미등록 String Key 자동 생성 (기본 권장)
          </label>
          <label className="check">
            <input
              type="checkbox"
              checked={stripFormulaEscape}
              disabled={busy}
              onChange={e => { setStripFormulaEscape(e.target.checked); setPreview(null); setConfirmApply(false); }}
            />
            내보내기 수식 보호 접두(<code>&apos;+</code>, <code>&apos;-</code>, <code>&apos;=</code>, <code>&apos;@</code>) 자동 해제 (내보낸 CSV/Excel 왕복 편집 시)
          </label>

          {hasQuotedFormulaPrefix && (
            <p role="note" className="notice">
              감지됨: <code>&apos;+</code> / <code>&apos;-</code> / <code>&apos;=</code>로 시작하는 값이 있습니다. 내보낸 CSV/Excel을 편집해 다시 가져오는 경우 위 &quot;내보내기 수식 보호 접두 자동 해제&quot;를 체크한 뒤 미리보기를 다시 실행하세요.
            </p>
          )}

          <div className="strings-io-buttons">
            <button
              type="button"
              className="primary"
              disabled={busy || !file || !importBuildId}
              onClick={() => void runImport(true)}
            >
              {busy ? "분석 중…" : "미리보기 (dry_run)"}
            </button>
            {preview && preview.dry_run && previewMatchesSelection && actionableCount > 0 && !confirmApply && (
              <button type="button" disabled={busy} onClick={() => setConfirmApply(true)}>
                DB에 반영 ({actionableCount}건)…
              </button>
            )}
          </div>

          {confirmApply && preview && (
            <div className="confirm" role="alertdialog" aria-label="문자열 가져오기 최종 확인">
              <p>
                신규 키 {preview.created_keys_count}개, 신규 번역 {preview.created_entries_count}건, 수정 {preview.updated_entries_count}건을
                DB에 반영할까요?{preview.error_count > 0 ? ` (오류 ${preview.error_count}건은 건너뜁니다)` : ""}
              </p>
              <button type="button" className="primary" disabled={busy} onClick={() => void runImport(false)}>
                {busy ? "반영 중…" : "반영 확인"}
              </button>
              <button type="button" disabled={busy} onClick={() => setConfirmApply(false)}>취소</button>
            </div>
          )}

          <ErrorBox error={error} />

          {appliedResult && appliedResult.applied && (
            <p role="status" className="success">
              DB 반영 완료: 신규 키 {appliedResult.created_keys_count}개 · 신규 번역 {appliedResult.created_entries_count}건 · 수정 {appliedResult.updated_entries_count}건 · 유지 {appliedResult.unchanged_count}건
              {appliedResult.error_count > 0 ? ` · 오류 ${appliedResult.error_count}건` : ""}
            </p>
          )}

          {preview && (
            <section className="strings-io-diff" aria-label="가져오기 변경 미리보기">
              <p className="muted tabular-nums">
                총 {preview.total_rows}행 ({preview.format.toUpperCase()}) · 신규 키 {preview.created_keys_count} · 신규 번역 {preview.created_entries_count} · 수정 {preview.updated_entries_count} · 변경 없음 {preview.unchanged_count} · 오류 {preview.error_count}
                {preview.truncated ? " (상위 500건만 표시)" : ""}
              </p>
              {preview.diffs.length > 0 && (
                <div className="table-wrap">
                  <table>
                    <thead>
                      <tr><th>행</th><th>String ID</th><th>Locale</th><th>유형</th><th>변경 내용 (기존 → 신규)</th><th>오류</th></tr>
                    </thead>
                    <tbody>
                      {preview.diffs.map(item => (
                        <tr key={`${item.row}-${item.string_id}-${item.locale_code ?? ""}`}>
                          <td className="tabular-nums">{item.row}</td>
                          <td><code>{item.string_id || "—"}</code></td>
                          <td>{item.locale_code || "—"}</td>
                          <td><span className={`status-badge ${actionTone(item.action)}`}>{ACTION_LABELS[item.action]}</span></td>
                          <td>
                            {item.action === "update"
                              ? <><span className="diff-before">{item.before_text}</span> → <span className="diff-after">{item.after_text}</span></>
                              : item.after_text ?? item.before_text ?? "—"}
                          </td>
                          <td>{item.error ? <span className="missing">{item.error}</span> : "—"}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </section>
          )}
        </div>
      )}
    </section>
  );
}
