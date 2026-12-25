"use client";
import { useState, type MouseEvent } from "react";
import { api, getDesktopBridge } from "../../lib/api";
import type { QaRunReport, QaStepResult, RegisterRunScreenshotsResponse } from "../../lib/types";
import { DbRegisterModal } from "./db-register-modal";
import { DiffCompareModal } from "./diff-compare-modal";
import { formatSimilarityPercent, roiStatusLabel, roiStatusTone, runStatusLabel, runStatusTone, tapModeLabel } from "./live-helpers";

const STEP_REASON_LABELS: Record<string, string> = {
  step_succeeded: "기대한 화면이 나왔어요",
  timeout: "기다려도 기대한 화면이 나오지 않았어요",
  max_attempts_exceeded: "기다려도 기대한 화면이 나오지 않았어요",
  skipped_after_failure: "앞 스텝이 실패해서 실행하지 않았어요",
  CANCELLED: "실행을 멈췄어요",
  ORIENTATION_MISMATCH: "기기 화면 방향이 달라요",
  adapter_error: "기기와 연결이 끊겼거나 명령을 보내지 못했어요",
};

/** Runner reason code -> plain sentence; unknown codes stay as they are. */
export function stepReasonLabel(reason: string | null | undefined): string {
  if (!reason) return "이유를 알 수 없어요";
  if (reason.startsWith("precondition_failed")) return "시작 화면이 녹화 때와 달라요";
  return STEP_REASON_LABELS[reason] ?? reason;
}

export interface RunDiffReportProps {
  report: QaRunReport;
  onSelectRun: (runId: string) => void;
  /** Project workspace slug; artifact URLs carry `?project_slug=` only when non-empty. */
  projectSlug?: string | null;
  /** Pin (`true`) / unpin (`false`) this baseline run; the button renders only for `mode === "baseline"` reports. */
  onPinBaseline?: (runId: string, pinned: boolean) => void;
  /** Promote this compare run's captures into a new baseline; renders only for `mode === "compare"` reports. */
  onPromoteBaseline?: (runId: string) => void;
  /** Remember this run's changed areas (all steps, or one) as normal; resolves `true` when saved. */
  onAcceptChanges?: (runId: string, stepIndex?: number) => Promise<boolean>;
  /** Compare the whole screen again. */
  onClearAcceptedChanges?: (runId: string) => void;
  busy?: boolean;
  /** Initial state of the "변경/회귀 스텝만 보기" filter (default `false` = show every step). */
  defaultChangesOnly?: boolean;
  /** Catalog project UUID; the [DB OCR 등록] button renders only when provided (legacy shared scope has no catalog). */
  projectId?: string | null;
  /** Called after captures were registered into the DB catalog. */
  onDbRegistered?: (result: RegisterRunScreenshotsResponse) => void;
}

/** Suggested download name for the offline HTML report (the backend's Content-Disposition name wins in browsers). */
export function htmlReportFilename(runId: string): string {
  return `qa-report-${runId.slice(0, 12)}.html`;
}

/**
 * The desktop shell denies cross-origin navigation and new windows, so a plain link to the API origin would be
 * silently blocked there. In desktop mode the report is fetched and saved through a same-origin blob URL instead.
 */
async function downloadHtmlReportViaBlob(url: string, filename: string): Promise<void> {
  const response = await fetch(url, { credentials: "omit", cache: "no-store" });
  if (!response.ok) throw new Error(`HTML 리포트를 받지 못했습니다 (HTTP ${response.status}).`);
  const blobUrl = URL.createObjectURL(await response.blob());
  try {
    const anchor = document.createElement("a");
    anchor.href = blobUrl;
    anchor.download = filename;
    anchor.rel = "noopener";
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
  } finally {
    setTimeout(() => URL.revokeObjectURL(blobUrl), 30_000);
  }
}

export const ORIENTATION_MISMATCH = "ORIENTATION_MISMATCH";

/** ROI verdicts that make a step worth reviewing under the "변경/회귀 스텝만 보기" filter. */
export const CHANGED_ROI_STATUSES: readonly string[] = ["DATA_CHANGED", "UI_CHANGED", "REGRESSION", "NO_CAPTURE", "ERROR"];

/** True for failed/skipped steps, full-screen visual changes, or any changed/regressed/uncaptured ROI. */
export function isStepChangedOrFailed(step: QaStepResult): boolean {
  return !step.success || step.full_diff?.visual_changed === true || (step.rois ?? []).some(roi => CHANGED_ROI_STATUSES.includes(roi.status));
}

/** Stable per-status class (e.g. `roi-status-no_capture`) so NO_CAPTURE and REGRESSION render distinctly. */
export function roiStatusClass(status: string | null | undefined): string {
  const key = (status ?? "unknown").toLowerCase().replace(/[^a-z0-9_-]/g, "");
  return `roi-status-${key || "unknown"}`;
}

/** True when the runner refused the step's action because the live frame orientation did not match. */
export function isOrientationMismatch(step: Pick<QaStepResult, "reason" | "error">): boolean {
  return step.reason === ORIENTATION_MISMATCH || (step.error ?? "").includes(ORIENTATION_MISMATCH);
}

function platformLabel(platform: QaRunReport["platform"]): string {
  return platform === "ios" ? "iOS" : platform === "android" ? "AOS" : "";
}

/** Section 4: "기존과 달라진 점" diff report for the active QA run (summary, iterations, per-step images and ROI table). */
export function RunDiffReport({ report, onSelectRun, projectSlug, onPinBaseline, onPromoteBaseline, onAcceptChanges, onClearAcceptedChanges, busy = false, defaultChangesOnly = false, projectId, onDbRegistered }: RunDiffReportProps) {
  const [changesOnly, setChangesOnly] = useState(defaultChangesOnly);
  const [compareKey, setCompareKey] = useState<string | null>(null);
  /** Run id the DB register dialog was opened for; a report switch closes it instead of registering another run. */
  const [dbRegisterRunId, setDbRegisterRunId] = useState<string | null>(null);
  const [htmlError, setHtmlError] = useState<string | null>(null);
  const [htmlDownloading, setHtmlDownloading] = useState(false);
  const htmlReportUrl = api.qaRunReportHtmlUrl(report.run_id, projectSlug || undefined);
  const dbRegisterOpen = Boolean(projectId) && dbRegisterRunId === report.run_id;
  async function handleHtmlReportClick(event: MouseEvent<HTMLAnchorElement>) {
    // Browsers download via the backend's `Content-Disposition: attachment`; only the desktop shell needs the blob path.
    if (!getDesktopBridge()) return;
    event.preventDefault();
    if (htmlDownloading) return;
    setHtmlDownloading(true);
    setHtmlError(null);
    try {
      await downloadHtmlReportViaBlob(htmlReportUrl, htmlReportFilename(report.run_id));
    } catch (err) {
      setHtmlError(err instanceof Error ? err.message : String(err));
    } finally {
      setHtmlDownloading(false);
    }
  }
  /** `${run_id}:${step_index}` of the differences confirmed as normal in this view. */
  const [accepted, setAccepted] = useState<ReadonlySet<string>>(new Set());
  const acceptKey = (step: QaStepResult) => `${report.run_id}:${step.step_index}`;
  const canAccept = (step: QaStepResult) => Boolean(onAcceptChanges) && step.success
    && step.full_diff?.visual_changed === true && !step.full_diff.size_mismatch && (step.full_diff.changed_regions?.length ?? 0) > 0;
  // After a failure the whole run is not "all normal"; single steps can still be confirmed.
  const acceptable = report.summary.passed_steps === report.summary.total_steps
    ? report.steps.filter(step => canAccept(step) && !accepted.has(acceptKey(step)))
    : [];
  const leftOut = report.steps.reduce((count, step) => count + (step.full_diff?.moving_regions ?? 0), 0);
  async function accept(steps: QaStepResult[], stepIndex?: number) {
    if (await onAcceptChanges?.(report.run_id, stepIndex)) setAccepted(prev => new Set([...prev, ...steps.map(acceptKey)]));
  }
  const artifactUrl = (filename: string) =>
    projectSlug ? api.qaRunArtifactUrl(report.run_id, filename, projectSlug) : api.qaRunArtifactUrl(report.run_id, filename);
  const stepKey = (step: QaStepResult) => `${report.run_id}:${step.step_index}:${step.name}`;
  const changedCount = report.steps.filter(isStepChangedOrFailed).length;
  const visibleSteps = changesOnly ? report.steps.filter(isStepChangedOrFailed) : report.steps;
  // Resolve by run+step key so switching to another report closes the modal instead of showing stale images.
  const activeCompare = compareKey === null ? undefined : report.steps.find(step => stepKey(step) === compareKey);
  const pinned = report.pinned === true;
  // Backend contract: only BASELINE_SAVED baselines can be pinned (unpin is always allowed); FAILED/CANCELLED compares cannot be promoted.
  const canPin = pinned || report.summary.status === "BASELINE_SAVED";
  const canPromote = report.summary.status !== "FAILED" && report.summary.status !== "CANCELLED";
  const showPin = report.mode === "baseline" && onPinBaseline;
  const showPromote = report.mode === "compare" && onPromoteBaseline;
  const platform = platformLabel(report.platform);
  return (
    <section className="live-card live-report" aria-label="기존과 달라진 점 변경 보고서">
      <div className="live-card-head">
        <div>
          <h2>달라진 점</h2>
          <small>
            Run <code>{report.run_id.slice(0, 12)}</code> · 시나리오 <code>{report.scenario_filename}</code>
            {platform && <> · {platform}</>}
            {report.package_name && <> · 앱 <code>{report.package_name}</code></>}
            {report.baseline_run_id && <> · 기준선 <code>{report.baseline_run_id.slice(0, 12)}</code></>}
            {report.ui_scale_mode && report.ui_scale_mode !== "stretch" && <> · 스케일 <code>{report.ui_scale_mode}</code></>}
            {report.promoted_from_run_id && <> · 승격 원본 <code>{report.promoted_from_run_id.slice(0, 12)}</code></>}
            {pinned && <span className="live-pin-badge">📌 고정 기준선</span>}
          </small>
        </div>
        <span className={`status-badge ${runStatusTone(report.summary.status)}`}>
          {runStatusLabel(report.summary.status)}
        </span>
      </div>

      <div className={`live-headline-banner ${runStatusTone(report.summary.status)}`}>
        <strong>{report.summary.headline}</strong>
        {(report.repeat_count ?? 0) > 1 && (
          <span> · 총 {report.repeat_count}회 반복 실행됨</span>
        )}
      </div>

      {acceptable.length > 0 && (
        <div className="live-accept-changes" role="group" aria-label="정상적인 차이 처리">
          <p>시계나 움직이는 배너처럼 <strong>원래 바뀌는 부분</strong>만 달라졌나요? 한 번 알려 주면 다음부터 그 부분은 빼고 비교해요.</p>
          <button type="button" onClick={() => void accept(acceptable)} disabled={busy}>모두 정상이에요</button>
        </div>
      )}
      {leftOut > 0 && onClearAcceptedChanges && (
        <div className="live-accept-changes" role="group" aria-label="빼고 비교한 부분">
          <p>원래 바뀌는 부분 {leftOut}곳은 빼고 비교했어요. 회색으로 표시돼요.</p>
          <button type="button" onClick={() => onClearAcceptedChanges(report.run_id)} disabled={busy}>전체 다시 비교하기</button>
        </div>
      )}

      <div className="live-report-toolbar">
      {(showPin || showPromote) && (
        <div className="live-baseline-actions" role="group" aria-label="기준선 관리">
          {showPin && (
            <button
              type="button"
              aria-pressed={pinned}
              onClick={() => onPinBaseline?.(report.run_id, !pinned)}
              disabled={busy || !canPin}
              title={canPin ? undefined : "저장 완료(BASELINE_SAVED)된 기준선만 고정할 수 있습니다."}
            >
              {pinned ? "📌 고정 해제" : "📌 이 기준 화면 고정"}
            </button>
          )}
          {showPromote && (
            <button
              type="button"
              onClick={() => onPromoteBaseline?.(report.run_id)}
              disabled={busy || !canPromote}
              title={canPromote ? "현재 비교 실행의 캡처로 새 기준선을 만듭니다 (원본 비교 결과는 유지)." : "실패하거나 취소된 실행은 기준선으로 승격할 수 없습니다."}
            >
              지금 화면을 새 기준으로
            </button>
          )}
        </div>
      )}

      <div className="live-report-export-actions" role="group" aria-label="리포트 내보내기">
        <a
          className="button live-report-html-link"
          href={htmlReportUrl}
          download={htmlReportFilename(report.run_id)}
          onClick={event => void handleHtmlReportClick(event)}
          aria-busy={htmlDownloading || undefined}
          title="이미지가 포함된 단일 오프라인 HTML 리포트를 내려받습니다."
        >
          ⬇ 리포트 저장
        </a>
        {projectId && (
          <button
            type="button"
            onClick={() => setDbRegisterRunId(report.run_id)}
            disabled={busy}
            aria-haspopup="dialog"
            title="실행 캡처를 프로젝트 Screenshot 카탈로그에 등록하고 OCR 검증을 시작합니다."
          >
            스크린샷 검수에 등록
          </button>
        )}
        {htmlError && <span className="missing" role="alert">{htmlError}</span>}
      </div>
      </div>

      {report.cross_device_aspect_mismatch && (
        <div className="live-cross-aspect-note" role="note">
          기준선
          {report.baseline_screen_size
            ? ` (${report.baseline_screen_size.width}×${report.baseline_screen_size.height})`
            : ""}
          과 현재 기기
          {report.screen_size ? ` (${report.screen_size.width}×${report.screen_size.height})` : ""}
          의 화면비가 달라 왜곡 픽셀 비교를 보류(CROSS_DEVICE_UNVERIFIED)했습니다. OCR 텍스트 검증과 스텝 전환은 정상 평가되었습니다.
        </div>
      )}

      {report.video_artifact && (
        <details className="rec-run-replay">
          <summary>실행 영상 다시 보기</summary>
          <div className="rec-webp-wrap" style={{ marginTop: 8 }}>
            <img
              src={artifactUrl(report.video_artifact)}
              alt="시나리오 실행 리플레이 영상"
            />
          </div>
        </details>
      )}

      {report.iterations && report.iterations.length > 1 && (
        <div className="table-wrap" style={{ marginBottom: 14 }}>
          <table>
            <thead>
              <tr>
                <th>회차</th>
                <th>판정</th>
                <th>통과 스텝</th>
                <th>요약</th>
              </tr>
            </thead>
            <tbody>
              {report.iterations.map(it => (
                <tr key={it.run_id}>
                  <td><strong>{it.iteration}회차</strong></td>
                  <td><span className={`status-badge ${runStatusTone(it.status)}`}>{it.status}</span></td>
                  <td>{it.passed_steps} / {it.total_steps}</td>
                  <td>
                    <button type="button" onClick={() => onSelectRun(it.run_id)}>
                      상세 보기
                    </button>{" "}
                    {it.headline}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <div className="live-summary-metrics metrics-numeric">
        <div className="live-metric">
          <span>통과 스텝</span>
          <strong>{report.summary.passed_steps} / {report.summary.total_steps}</strong>
        </div>
        <div className="live-metric">
          <span>감시 영역(ROI)</span>
          <strong>{report.summary.total_rois}개</strong>
        </div>
        <div className="live-metric">
          <span>데이터 변경</span>
          <strong>{report.summary.data_changed_rois}개</strong>
        </div>
        <div className="live-metric">
          <span>UI 시각 변경</span>
          <strong>{report.summary.ui_changed_rois}개</strong>
        </div>
        <div className="live-metric">
          <span>회귀 (REGRESSION)</span>
          <strong>{report.summary.regression_rois}개</strong>
        </div>
        <div className="live-metric">
          <span>전체화면 변경</span>
          <strong>{report.summary.screen_changed_steps} 스텝</strong>
        </div>
      </div>

      <div className="live-report-filter-bar" role="group" aria-label="스텝 필터">
        <label>
          <input type="checkbox" checked={changesOnly} onChange={event => setChangesOnly(event.target.checked)} />
          변경/회귀 스텝만 보기
        </label>
        <span className="live-report-filter-count" aria-live="polite">
          변경/회귀 {changedCount}건 / 전체 {report.steps.length}건
        </span>
      </div>
      {changesOnly && visibleSteps.length === 0 && (
        <p className="muted live-report-filter-empty">변경·회귀·실패 스텝이 없습니다.</p>
      )}

      {visibleSteps.map(step => (
        <article key={`${step.step_index}-${step.name}`} className="live-step-card">
          <div className="live-step-head">
            <div>
              <h3>
                Step #{step.step_index}: {step.name}
              </h3>
              <small>
                {stepReasonLabel(step.reason)}{step.skipped ? "" : ` · ${step.elapsed_s}초`}
                {step.error ? ` (${step.error})` : ""}
                {(() => {
                  const label = tapModeLabel(step.tap_mode, step.tap_target_score);
                  if (!label) return null;
                  const toneClass = step.tap_mode === "visual_target" ? "live-tap-mode-visual" : "live-tap-mode-fallback";
                  return <span className={`live-tap-mode-badge ${toneClass}`}>{label}</span>;
                })()}
              </small>
              {isOrientationMismatch(step) && (
                <span className="live-orientation-warn" role="note" title={step.error ?? undefined}>
                  ⟲ 화면 방향 불일치 (ORIENTATION_MISMATCH) — 기기를 시나리오 expected_orientation 방향으로 돌린 뒤 다시 실행하세요.
                </span>
              )}
            </div>
            <span className={`status-badge ${!step.success ? "quality-fail" : step.full_diff?.visual_changed ? "quality-review" : "quality-pass"}`}>
              {!step.success ? (step.skipped ? "건너뜀" : "실패") : step.full_diff?.visual_changed ? "화면 달라짐" : "성공"}
            </span>
          </div>

          {/* Side-by-side full screenshot comparison */}
          <div className="live-diff-images">
            {step.baseline_artifact && (
              <figure>
                <figcaption>기준선 (Baseline)</figcaption>
                <img src={artifactUrl(step.baseline_artifact)} alt={`${step.name} 기준선`} />
              </figure>
            )}
            {step.screenshot_artifact && (
              <figure>
                <figcaption>현재 화면 (Current)</figcaption>
                <img src={artifactUrl(step.screenshot_artifact)} alt={`${step.name} 현재 화면`} />
              </figure>
            )}
            {step.full_diff?.diff_artifact && (
              <figure>
                <figcaption>
                  {step.full_diff.aspect_ratio_mismatch
                    ? "화면비 상이 (픽셀 비교 보류)"
                    : <>차이 강조 (유사도 {formatSimilarityPercent(step.full_diff.visual_similarity)}, 변경 픽셀{" "}
                      {formatSimilarityPercent(step.full_diff.changed_pixel_ratio)})</>}
                </figcaption>
                <img src={artifactUrl(step.full_diff.diff_artifact)} alt={`${step.name} 차이 히트맵`} />
              </figure>
            )}
          </div>
          {step.baseline_artifact && step.screenshot_artifact && (
            <div className="live-step-compare-actions">
              <button type="button" onClick={() => setCompareKey(stepKey(step))} aria-haspopup="dialog">
                확대 비교 (슬라이더/블링크)
              </button>
              {canAccept(step) && (accepted.has(acceptKey(step))
                ? <span className="muted">정상으로 기억했어요</span>
                : <button type="button" onClick={() => void accept([step], step.step_index)} disabled={busy}>이 차이는 정상이에요</button>)}
            </div>
          )}

          {/* ROI Data & Visual Change Table */}
          {step.rois.length > 0 && (
            <div className="table-wrap" style={{ marginTop: 12 }}>
              <table>
                <thead>
                  <tr>
                    <th>감시 영역 (ROI)</th>
                    <th>판정</th>
                    <th>기준선 데이터 → 현재 데이터 (OCR)</th>
                    <th>시각 유사도</th>
                    <th>크롭 / 디프</th>
                    <th>상세 사유</th>
                  </tr>
                </thead>
                <tbody>
                  {step.rois.map(roi => (
                    <tr key={roi.name}>
                      <td>
                        <strong>{roi.name}</strong>
                        <small>
                          ({roi.region.x}, {roi.region.y}) {roi.region.width}×{roi.region.height}
                        </small>
                        {roi.expected_text && <small>기대값: <code>{roi.expected_text}</code></small>}
                      </td>
                      <td>
                        <span className={`status-badge ${roiStatusTone(roi.status)} ${roiStatusClass(roi.status)}`}>
                          {roiStatusLabel(roi.status)}
                        </span>
                      </td>
                      <td>
                        {report.mode === "compare" ? (
                          <div className="live-ocr-diff">
                            <span className="muted">기존:</span>{" "}
                            <code className="raw-text">{roi.baseline_text ?? "—"}</code>
                            <br />
                            <span className="muted">현재:</span>{" "}
                            <code className="raw-text">{roi.current_text ?? "—"}</code>
                          </div>
                        ) : (
                          <code className="raw-text">{roi.current_text ?? "—"}</code>
                        )}
                        {roi.ocr_error && <small className="missing">OCR: {roi.ocr_error}</small>}
                      </td>
                      <td>
                        {formatSimilarityPercent(roi.visual_similarity)}
                        {typeof roi.changed_pixel_ratio === "number" && (
                          <small>변경 {formatSimilarityPercent(roi.changed_pixel_ratio)}</small>
                        )}
                      </td>
                      <td>
                        <div className="live-roi-thumbs">
                          {roi.baseline_artifact && (
                            <img src={artifactUrl(roi.baseline_artifact)} alt={`${roi.name} 기준선`} title="기준선 ROI" />
                          )}
                          {roi.current_artifact && (
                            <img src={artifactUrl(roi.current_artifact)} alt={`${roi.name} 현재`} title="현재 ROI" />
                          )}
                          {roi.diff_artifact && (
                            <img src={artifactUrl(roi.diff_artifact)} alt={`${roi.name} 디프`} title="차이 강조 ROI" />
                          )}
                        </div>
                      </td>
                      <td>{roi.reason || "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </article>
      ))}

      {activeCompare?.baseline_artifact && activeCompare.screenshot_artifact && (
        <DiffCompareModal
          title={`Step #${activeCompare.step_index}: ${activeCompare.name}`}
          baselineSrc={artifactUrl(activeCompare.baseline_artifact)}
          currentSrc={artifactUrl(activeCompare.screenshot_artifact)}
          diffSrc={activeCompare.full_diff?.diff_artifact ? artifactUrl(activeCompare.full_diff.diff_artifact) : null}
          onClose={() => setCompareKey(null)}
        />
      )}
      {dbRegisterOpen && projectId && (
        <DbRegisterModal
          key={report.run_id}
          projectId={projectId}
          projectSlug={projectSlug}
          report={report}
          onClose={() => setDbRegisterRunId(null)}
          onRegistered={onDbRegistered}
        />
      )}
    </section>
  );
}
