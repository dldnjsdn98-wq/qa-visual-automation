"use client";
/**
 * OCR 실행 요청·폴링·결과 표시. 요청은 전송 전에 sessionStorage에 기록해 같은 Client Run ID로만 재시도하고,
 * 폴링은 Retry-After와 탭 가시성을 따릅니다. 이 두 규칙은 중복 실행 방지 계약이므로 표시 변경과 분리해 다룹니다.
 */
import { useEffect, useRef, useState, type FormEvent } from "react";
import { ScanText } from "lucide-react";
import { api, ApiError } from "../../lib/api";
import { navigationUrl, type Navigation } from "../../lib/navigation";
import { parsePendingOcrRequest } from "../../lib/pending-ocr-request";
import { pollDelay } from "../../lib/poll-delay";
import type { CreateVerificationRun, ExpectedItem, OcrRegion, Run, RunSummary, VerificationItem } from "../../lib/types";
import { Empty, ErrorBox, Field, IsoTime, Loading, useRequest } from "../common";
import { AdvancedOptions } from "../live/advanced-options";
import { itemReasons, known, matchMethods, PageControls, PagedResult, RawText, stages, StatusBadge, terminalStates } from "./screenshot-helpers";

const coordinateSpaces = new Set(["original-raster-v1"]);
const evaluationReasons = new Set(["EVALUATED", "PARTIAL_UNVERIFIED", "NO_EVALUABLE_EXPECTATIONS", "NO_EXPECTATIONS"]);
const translationStates = new Set(["present", "missing"]);

/** Verdict first, then the evidence: verification items, OCR summary, raw regions and the captured expectations. */
export function SuccessfulRunResults({ project, screenshot, run }: { project: string; screenshot: string; run: Run }) {
  const ocr = useRequest(`ocr-summary/${run.id}`, signal => api.ocrSummary(project, screenshot, run.id, signal));
  const verification = useRequest(`verification-summary/${run.id}`, signal => api.verificationSummary(project, screenshot, run.id, signal));
  return <div className="run-results">
    <section className="run-verdict">
      <h3>Verification Summary</h3>
      <ErrorBox error={verification.error} retry={verification.reload} />
      {verification.loading && <Loading />}
      {verification.data && <>
        <StatusBadge value={verification.data.verification_status} kind="quality" />
        <dl className="metadata">
          <div><dt>PASS / REVIEW / FAIL</dt><dd>{verification.data.pass_count} / {verification.data.review_count} / {verification.data.fail_count}</dd></div>
          <div><dt>Evaluated</dt><dd>{verification.data.evaluated_count} / {verification.data.total_count}</dd></div>
          <div><dt>Unverified</dt><dd>{verification.data.unverified_count}</dd></div>
          <div><dt>Unmatched regions</dt><dd>{verification.data.unmatched_region_count}</dd></div>
          <div><dt>Evaluation reason</dt><dd>{known(verification.data.evaluation_reason, evaluationReasons)}</dd></div>
        </dl>
      </>}
    </section>
    <PagedResult<VerificationItem>
      title="Verification Items"
      load={(offset, signal) => api.verificationItems(project, screenshot, run.id, { offset, limit: 50 }, signal)}
      render={items => <div className="table-wrap"><table>
        <thead><tr><th>Position</th><th>String ID</th><th>Expected raw</th><th>Observed raw</th><th>Region</th><th>Method</th><th>Score</th><th>Quality</th><th>Reason</th></tr></thead>
        <tbody>{items.map(item => <tr key={`${item.expected_position}/${item.string_key_id}`}>
          <td>{item.expected_position}</td>
          <td>{item.string_id}</td>
          <td><RawText value={item.expected_text} /></td>
          <td><RawText value={item.observed_text} /></td>
          <td>{item.region_index === null ? "Unassigned" : item.region_index}</td>
          <td>{known(item.match_method, matchMethods)}</td>
          <td>{item.match_score === null ? "Not scored" : item.match_score}</td>
          <td><StatusBadge value={item.verification_status} kind="quality" /></td>
          <td>{known(item.reason, itemReasons)}</td>
        </tr>)}</tbody>
      </table></div>}
    />
    <section className="run-result-section">
      <h3>OCR Summary</h3>
      <ErrorBox error={ocr.error} retry={ocr.reload} />
      {ocr.loading && <Loading />}
      {ocr.data && <dl className="metadata">
        <div><dt>Coordinate space</dt><dd>{known(ocr.data.coordinate_space, coordinateSpaces)}</dd></div>
        <div><dt>Raster</dt><dd>{ocr.data.width} × {ocr.data.height}</dd></div>
        <div><dt>Regions</dt><dd>{ocr.data.region_count}</dd></div>
        <div><dt>No text</dt><dd>{ocr.data.no_text ? "Yes" : "No"}</dd></div>
        <div><dt>Engine</dt><dd>{ocr.data.engine_name} {ocr.data.engine_version}</dd></div>
      </dl>}
    </section>
    <div className="notice">OCR 좌표는 EXIF 방향을 적용하지 않은 original-raster-v1 기준입니다. 브라우저의 원본 방향 매핑을 보장할 수 없어 오버레이는 표시하지 않습니다. 아래 좌표표가 기준입니다.</div>
    <div className="notice"><strong>OCR 정확도 지원 범위:</strong> 0°/180° 텍스트는 선택한 프로필의 실제 적격성 검증(qualification)이 전제입니다. 90°/270° 회전 텍스트와 일본어 세로쓰기는 기능 탐색(capability probe) 대상이며, 선언된 v1 정확도 지원 범위에 포함되지 않습니다. 이 안내는 이미지 방향의 자동 검출이나 현재 선택한 프로필의 적격성 검증 완료를 의미하지 않습니다.</div>
    <PagedResult<OcrRegion>
      title="OCR Regions · Raw Raster Coordinates"
      load={(offset, signal) => api.ocrRegions(project, screenshot, run.id, { offset, limit: 50 }, signal)}
      render={items => <div className="table-wrap"><table>
        <thead><tr><th>Index</th><th>Raw text</th><th>Confidence</th><th>Detection</th><th>BBox x, y, width, height</th><th>Polygon</th><th>Clipped</th></tr></thead>
        <tbody>{items.map(region => <tr key={region.region_index}>
          <td>{region.region_index}</td>
          <td><RawText value={region.text} /></td>
          <td>{region.confidence}</td>
          <td>{region.detection_confidence === null ? "Not exposed" : region.detection_confidence}</td>
          <td>{region.bbox.x}, {region.bbox.y}, {region.bbox.width}, {region.bbox.height}</td>
          <td><code>{region.polygon.map(([x, y]) => `(${x}, ${y})`).join(" ")}</code></td>
          <td>{region.clipped ? "Yes" : "No"}</td>
        </tr>)}</tbody>
      </table></div>}
    />
    <PagedResult<ExpectedItem>
      title="Run Expected Snapshot"
      load={(offset, signal) => api.verificationExpected(project, screenshot, run.id, { offset, limit: 50 }, signal)}
      render={items => <div className="table-wrap"><table>
        <thead><tr><th>Position</th><th>String ID</th><th>Expected raw text</th><th>Translation</th></tr></thead>
        <tbody>{items.map(item => <tr key={`${item.position}/${item.string_key_id}`}>
          <td>{item.position}</td>
          <td>{item.string_id}</td>
          <td><RawText value={item.expected_text} /></td>
          <td>{known(item.translation_status, translationStates)}</td>
        </tr>)}</tbody>
      </table></div>}
    />
  </div>;
}

/** Follows one run until it reaches a terminal state; pauses while the tab is hidden and honours Retry-After. */
export function RunDetail({ project, screenshot, runId }: { project: string; screenshot: string; runId: string }) {
  const [run, setRun] = useState<Run>();
  const [error, setError] = useState<unknown>();
  const [loading, setLoading] = useState(true);
  const [retryTick, setRetryTick] = useState(0);
  useEffect(() => {
    let stopped = false;
    let done = false;
    let timer: ReturnType<typeof setTimeout> | undefined;
    let failures = 0;
    let controller: AbortController | undefined;
    const load = async () => {
      timer = undefined;
      controller?.abort();
      const current = new AbortController();
      controller = current;
      try {
        const result = await api.verificationRunResult(project, screenshot, runId, current.signal);
        const next = result.run;
        if (stopped || current.signal.aborted || controller !== current) return;
        setRun(next);
        setError(undefined);
        setLoading(false);
        failures = 0;
        done = terminalStates.has(next.status);
        const delay = pollDelay(result.retryAfter, 2000);
        if (!terminalStates.has(next.status) && document.visibilityState !== "hidden") timer = setTimeout(load, delay);
      } catch (issue) {
        if (stopped || current.signal.aborted || controller !== current) return;
        setError(issue);
        setLoading(false);
        failures += 1;
        const delay = pollDelay(issue instanceof ApiError ? issue.retryAfter : null, [5000, 10000, 20000, 30000][Math.min(failures - 1, 3)]);
        if (document.visibilityState !== "hidden") timer = setTimeout(load, delay);
      }
    };
    const visible = () => {
      if (document.visibilityState === "hidden") {
        if (timer) clearTimeout(timer);
        timer = undefined;
        controller?.abort();
        return;
      }
      if (!timer && !done) load();
    };
    load();
    document.addEventListener("visibilitychange", visible);
    return () => {
      stopped = true;
      if (timer) clearTimeout(timer);
      controller?.abort();
      document.removeEventListener("visibilitychange", visible);
    };
  }, [project, screenshot, runId, retryTick]);

  return <section className="selected-run" aria-labelledby="selected-run-heading">
    <h3 id="selected-run-heading">Selected Run</h3>
    <ErrorBox error={error} retry={() => { setLoading(true); setRun(undefined); setRetryTick(value => value + 1); }} />
    {loading && <Loading />}
    {run && <>
      <div className="run-status-line">
        <StatusBadge value={run.status} kind="processing" />
        <span>Stage: {known(run.stage, stages)}</span>
        <span>Quality: <StatusBadge value={run.verification_status} kind="quality" /></span>
      </div>
      {run.error && <div role="alert" className="error">
        <strong>Persisted processing error: {run.error.code}</strong>
        <p>{run.error.message}</p>
        <small>Stage {known(run.error.stage, stages)} · attempt {run.error.attempt} · retryable {run.error.retryable ? "yes" : "no"} · correlation {run.error.correlation_id}</small>
      </div>}
      {run.status === "FAILED" && <Empty>처리가 실패했습니다. 품질 FAIL로 해석하지 않습니다. 새 실행은 별도로 요청하세요.</Empty>}
      {run.status === "SUCCEEDED" && <SuccessfulRunResults project={project} screenshot={screenshot} run={run} />}
      <dl className="metadata">
        <div><dt>Run ID</dt><dd>{run.id}</dd></div>
        <div><dt>Client Run ID</dt><dd>{run.client_run_id}</dd></div>
        <div><dt>Profile</dt><dd>{run.profile_id}</dd></div>
        <div><dt>Requested</dt><dd><IsoTime value={run.created_at} /></dd></div>
        <div><dt>Completed</dt><dd>{run.completed_at ? <IsoTime value={run.completed_at} /> : "Not completed"}</dd></div>
        <div><dt>Attempts</dt><dd>{run.attempt_count}</dd></div>
        {run.next_attempt_at && <div><dt>Next attempt</dt><dd><IsoTime value={run.next_attempt_at} /></dd></div>}
        <div><dt>Pass / review thresholds</dt><dd>{run.configuration.pass_threshold} / {run.configuration.review_threshold}</dd></div>
        <div><dt>Normalization / matching</dt><dd>{run.configuration.normalization_version} / {run.configuration.matching_version}</dd></div>
      </dl>
      <section className="run-snapshot" aria-label="Immutable Expected Snapshot">
        {/* Open by default: the snapshot hashes are audit evidence that must be visible without a click. */}
        <AdvancedOptions title="Immutable Expected Snapshot" summary={[`항목 ${run.snapshot.item_count}개`, `누락 ${run.snapshot.missing_count}개`]} defaultOpen>
          <dl className="metadata">
            <div><dt>Captured</dt><dd><IsoTime value={run.snapshot.captured_at} /></dd></div>
            <div><dt>SHA-256</dt><dd><code>{run.snapshot.sha256}</code></dd></div>
            <div><dt>Items / missing</dt><dd>{run.snapshot.item_count} / {run.snapshot.missing_count}</dd></div>
            <div><dt>Locale / OCR language</dt><dd>{run.snapshot.locale_code} / {run.snapshot.ocr_language}</dd></div>
            <div><dt>Source screenshot hash</dt><dd><code>{run.snapshot.screenshot_file_hash}</code></dd></div>
          </dl>
        </AdvancedOptions>
      </section>
    </>}
  </section>;
}

export function LatestCompleted({ state, run }: { state: Navigation; run: RunSummary }) {
  const summary = useRequest(`latest-completed-summary/${run.id}`, signal => api.verificationSummary(state.project, state.id, run.id, signal));
  return <div>
    <p><a href={navigationUrl({ ...state, view: "detail", run: run.id })}>{run.id}</a> · <StatusBadge value={run.verification_status} kind="quality" /> · evaluated {summary.data ? `${summary.data.evaluated_count}/${summary.data.total_count}` : summary.loading ? "loading…" : "unavailable"}</p>
    <ErrorBox error={summary.error} retry={summary.reload} />
  </div>;
}

export function VerificationRuns({ state, selectedRunId }: { state: Navigation; selectedRunId: string }) {
  const profiles = useRequest(`ocr-profiles/${state.project}`, signal => api.ocrProfiles(state.project, signal));
  const [historyOffset, setHistoryOffset] = useState(0);
  const history = useRequest(`verification-runs/${state.project}/${state.id}/${historyOffset}`, signal => api.verificationRuns(state.project, state.id, { selection: "all", limit: 50, offset: historyOffset }, signal));
  const completed = useRequest(`verification-runs-completed/${state.project}/${state.id}`, signal => api.verificationRuns(state.project, state.id, { selection: "succeeded", limit: 1, offset: 0 }, signal));
  const [profileId, setProfileId] = useState("");
  const [passThreshold, setPassThreshold] = useState("");
  const [reviewThreshold, setReviewThreshold] = useState("");
  const [createError, setCreateError] = useState<unknown>();
  const [creating, setCreating] = useState(false);
  const [pending, setPending] = useState<CreateVerificationRun>();
  const [storageReady, setStorageReady] = useState(false);
  const thresholdOptions = useRef<HTMLDetailsElement>(null);
  const storageKey = `ocr-run-request/${state.project}/${state.id}`;

  useEffect(() => {
    setStorageReady(false);
    setPending(undefined);
    try {
      const raw = sessionStorage.getItem(storageKey);
      if (raw !== null) setPending(parsePendingOcrRequest(raw));
      setStorageReady(true);
    } catch {
      setCreateError(new Error("저장된 OCR 요청을 읽지 못했습니다. 원본 저장값은 보존됐으며 실행과 재시도가 차단됩니다. 브라우저 저장소를 확인한 뒤 다시 불러오세요."));
    }
  }, [storageKey]);
  useEffect(() => {
    if (profileId) return;
    const available = profiles.data?.items.find(item => item.availability === "AVAILABLE");
    if (available) setProfileId(available.profile_id);
  }, [profiles.data, profileId]);
  useEffect(() => {
    if (!selectedRunId && history.data?.items[0] && state.view === "detail") window.location.hash = navigationUrl({ ...state, run: history.data.items[0].id }).slice(1);
  }, [history.data, selectedRunId, state]);

  // A folded field cannot show its problem (and browsers silently refuse to submit it), so reveal the thresholds first.
  const revealThresholds = () => { if (thresholdOptions.current) thresholdOptions.current.open = true; };
  useEffect(() => {
    if (createError instanceof ApiError && createError.details.some(detail => detail.field?.includes("threshold"))) revealThresholds();
  }, [createError]);

  const selected = selectedRunId || history.data?.items[0]?.id || "";
  const availableProfiles = profiles.data?.items.filter(item => item.availability === "AVAILABLE") || [];
  const customThresholds = Boolean(passThreshold || reviewThreshold);

  function clearPending() {
    try { sessionStorage.removeItem(storageKey); setPending(undefined); }
    catch { setCreateError(new Error("OCR 요청 기록을 지우지 못했습니다. 새 요청 대신 같은 Client Run ID를 유지합니다.")); }
  }

  async function submit(event: FormEvent, retry = false) {
    event.preventDefault();
    if (creating || !storageReady || (pending && !retry)) return;
    setCreateError(undefined);
    if (!retry && !availableProfiles.some(profile => profile.profile_id === profileId)) { setCreateError(new Error("사용 가능한 OCR profile을 선택하세요.")); return; }
    const request = retry && pending ? pending : {
      protocol_version: 1 as const,
      client_run_id: crypto.randomUUID(),
      profile_id: profileId,
      ...(customThresholds ? { verification: { ...(passThreshold ? { pass_threshold: Number(passThreshold) } : {}), ...(reviewThreshold ? { review_threshold: Number(reviewThreshold) } : {}) } } : {}),
    };
    if (!request.profile_id) { setCreateError(new Error("사용 가능한 OCR profile을 선택하세요.")); return; }
    try { if (!retry) sessionStorage.setItem(storageKey, JSON.stringify(request)); }
    catch { setCreateError(new Error("요청을 브라우저에 저장하지 못했습니다. 중복 실행을 방지하기 위해 OCR 요청을 보내지 않았습니다.")); return; }
    setPending(request);
    setCreating(true);
    try {
      const result = await api.createVerificationRun(state.project, state.id, request);
      clearPending();
      history.reload();
      completed.reload();
      window.location.hash = navigationUrl({ ...state, view: "detail", run: result.run.id }).slice(1);
    } catch (issue) {
      setCreateError(issue);
      if (!(issue instanceof ApiError) || (issue.status > 0 && issue.status < 500 && issue.code !== "CONTRACT_ERROR")) clearPending();
    } finally { setCreating(false); }
  }

  return <section className="verification-panel" aria-labelledby="verification-heading">
    <h2 id="verification-heading">OCR &amp; Verification Runs</h2>
    <p className="muted">실행할 때 현재 Expected Strings를 immutable snapshot으로 캡처합니다. 실행 이력은 이전 결과를 유지합니다. 프로필 목록의 AVAILABLE은 실행 요청 가능 상태이며 실제 OCR 동작이나 정확도 검증 완료를 의미하지 않습니다. 실행 실패는 처리 오류로 확인하세요.</p>
    <form className="editor run-form" aria-label="Create OCR verification run" onSubmit={event => submit(event)}>
      <ErrorBox error={createError} />
      <fieldset disabled={creating || !storageReady || !!pending}>
        <Field label="OCR profile" name="profile_id" error={createError}>{props => <select {...props} value={profileId} onChange={event => setProfileId(event.target.value)} required>
          <option value="">선택</option>
          {profiles.data?.items.map(profile => <option key={profile.profile_id} value={profile.profile_id} disabled={profile.availability !== "AVAILABLE"}>{profile.profile_id} · {profile.availability === "AVAILABLE" ? profile.engine_name : `Unavailable (${profile.unavailable_code || "unknown"})`}</option>)}
        </select>}</Field>
        <AdvancedOptions title="임계값 고급 설정" summary={[customThresholds ? `Pass ${passThreshold || 95} / Review ${reviewThreshold || 85}` : "기본 95 / 85"]} customized={customThresholds} detailsRef={thresholdOptions}>
          <div className="threshold-grid">
            <Field label="Pass threshold (optional)" name="pass_threshold" error={createError}>{props => <input {...props} type="number" min="0" max="100" step="0.01" value={passThreshold} onChange={event => setPassThreshold(event.target.value)} onInvalid={revealThresholds} placeholder="95" />}</Field>
            <Field label="Review threshold (optional)" name="review_threshold" error={createError}>{props => <input {...props} type="number" min="0" max="100" step="0.01" value={reviewThreshold} onChange={event => setReviewThreshold(event.target.value)} onInvalid={revealThresholds} placeholder="85" />}</Field>
          </div>
        </AdvancedOptions>
        <button className="primary" type="submit" disabled={!availableProfiles.length}><ScanText size={16} aria-hidden="true" />{creating ? "요청 중…" : "새 OCR 실행"}</button>
      </fieldset>
      {pending && <div className="notice" role="alert">
        <p>결과가 확정되지 않은 요청이 저장되어 있습니다. 같은 Client Run ID로만 재시도합니다.</p>
        <code>{pending.client_run_id}</code>
        <button type="button" disabled={creating || !storageReady} onClick={event => submit(event as unknown as FormEvent, true)}>같은 요청 재시도</button>
      </div>}
    </form>
    <ErrorBox error={profiles.error} retry={profiles.reload} />
    {profiles.loading && <Loading />}
    {profiles.data && !profiles.data.items.length && <Empty>등록된 OCR profile이 없습니다.</Empty>}
    {profiles.data && !availableProfiles.length && <div className="notice" role="status">
      <strong>현재 사용할 수 있는 OCR profile이 없습니다.</strong>
      <p>이미지와 Expected Strings는 확인할 수 있습니다. OCR 실행은 프로필이 준비된 뒤 요청하세요.</p>
      {profiles.data.items.map(profile => <p key={profile.profile_id}>{profile.profile_id}: {profile.unavailable_code || "준비 상태 미확인"}</p>)}
      <button type="button" onClick={profiles.reload}>프로필 준비 상태 새로고침</button>
    </div>}
    {selected && <RunDetail key={selected} project={state.project} screenshot={state.id} runId={selected} />}
    <section>
      <h3>Latest Completed Run</h3>
      <ErrorBox error={completed.error} retry={completed.reload} />
      {completed.loading && <Loading />}
      {completed.data && (completed.data.items[0] ? <LatestCompleted state={state} run={completed.data.items[0]} /> : <Empty>완료된 실행이 없습니다.</Empty>)}
    </section>
    <section>
      <h3>Run History</h3>
      <ErrorBox error={history.error} retry={history.reload} />
      {history.loading && <Loading />}
      {history.data && <>
        {history.data.items.length ? <div className="table-wrap"><table>
          <thead><tr><th>Requested</th><th>Run</th><th>Processing</th><th>Stage</th><th>Quality</th><th>Profile</th></tr></thead>
          <tbody>{history.data.items.map((run: RunSummary) => <tr key={run.id} aria-current={run.id === selected ? "true" : undefined}>
            <td><IsoTime value={run.created_at} /></td>
            <td><a href={navigationUrl({ ...state, view: "detail", run: run.id })}>{run.id}</a></td>
            <td><StatusBadge value={run.status} kind="processing" /></td>
            <td>{known(run.stage, stages)}</td>
            <td><StatusBadge value={run.verification_status} kind="quality" /></td>
            <td>{run.profile_id}</td>
          </tr>)}</tbody>
        </table></div> : <Empty>요청된 실행이 없습니다.</Empty>}
        <PageControls page={history.data} offset={historyOffset} setOffset={setHistoryOffset} />
      </>}
    </section>
  </section>;
}
