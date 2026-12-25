"use client";
/** 스크린샷 상세: 원본 이미지와 핵심 정보 → 현재 기대 문자열 → OCR 실행·검증 결과. */
import { useEffect, useState, type ReactNode } from "react";
import { api } from "../../lib/api";
import { navigationUrl, type Navigation } from "../../lib/navigation";
import type { Screenshot } from "../../lib/types";
import type { Options } from "../catalog";
import { ErrorBox, ExpectedTable, IsoTime, Loading, useRequest } from "../common";
import { AdvancedOptions } from "../live/advanced-options";
import { formatMetadata } from "./screenshot-helpers";
import { VerificationRuns } from "./screenshot-ocr-runs";

export function ScreenshotImage({ screenshot }: { screenshot: Screenshot }) {
  const [url, setUrl] = useState("");
  const [decodeError, setDecodeError] = useState(false);
  const data = useRequest(`image/${screenshot.id}`, async signal => api.request<Blob>(api.contentUrl(screenshot.content_url), { signal, binary: true }));
  useEffect(() => {
    if (!data.data) { setUrl(""); return; }
    const objectUrl = URL.createObjectURL(data.data);
    setUrl(objectUrl);
    setDecodeError(false);
    return () => URL.revokeObjectURL(objectUrl);
  }, [data.data]);
  return <section className="image-panel">
    <ErrorBox error={data.error} retry={data.reload} />
    {data.loading && <Loading />}
    {decodeError && <ErrorBox error={new Error("이미지를 표시할 수 없습니다.")} retry={data.reload} />}
    {url && <>
      <a href={api.contentUrl(screenshot.content_url)} target="_blank" rel="noreferrer">원본 크기로 열기</a>
      <img className="screenshot" src={url} alt={screenshot.original_filename} onError={() => setDecodeError(true)} />
    </>}
  </section>;
}

function ScreenshotFacts({ screenshot, options }: { screenshot: Screenshot; options: Options }) {
  const label = (key: string, id: string) => options[key]?.find(item => item.id === id)?.label || id;
  const facts: ReadonlyArray<[string, ReactNode]> = [
    ["Project", label("project_id", screenshot.project_id)],
    ["Build", label("build_id", screenshot.build_id)],
    ["Locale", label("locale_id", screenshot.locale_id)],
    ["Category", label("category_id", screenshot.category_id)],
    ["Situation", label("situation_id", screenshot.situation_id)],
    ["Source", screenshot.source],
    ["Uploaded Time (UTC)", <IsoTime key="uploaded_at" value={screenshot.uploaded_at} />],
    ["Size", `${screenshot.width} × ${screenshot.height} · ${screenshot.size_bytes.toLocaleString()} bytes`],
    ["Screenshot ID", screenshot.id],
  ];
  return <div className="shot-facts">
    <dl className="metadata">{facts.map(([key, value]) => <div key={key}><dt>{key}</dt><dd>{value}</dd></div>)}</dl>
    <dl className="metadata upload-metadata">
      {screenshot.client_upload_id !== null && <div><dt>Client Upload ID</dt><dd>{screenshot.client_upload_id}</dd></div>}
      <div><dt>Metadata Version</dt><dd>{screenshot.metadata_version}</dd></div>
    </dl>
    <section className="metadata-json-panel" aria-label="Capture Metadata">
      <AdvancedOptions title="Capture Metadata" summary={[`JSON 필드 ${Object.keys(screenshot.metadata).length}개`]}>
        <pre className="metadata-json"><code>{formatMetadata(screenshot.metadata)}</code></pre>
      </AdvancedOptions>
    </section>
  </div>;
}

export function ScreenshotDetail({ state, options, selectedRunId = state.run }: { state: Navigation; options: Options; selectedRunId?: string }) {
  const data = useRequest(`detail/${state.project}/${state.id}`, signal => api.screenshot(state.project, state.id, signal));
  const expected = useRequest(`detail-expected/${state.project}/${state.id}`, signal => api.screenshotExpected(state.project, state.id, signal));
  return <section>
    <div className="toolbar shot-toolbar">
      <a href={navigationUrl({ ...state, view: "screenshots", id: "" })}>← Screenshot List</a>
      <button type="button" onClick={() => { data.reload(); expected.reload(); }}>새로고침</button>
    </div>
    <ErrorBox error={data.error} retry={data.reload} />
    {data.loading && <Loading />}
    {data.data && <>
      <h2>{data.data.original_filename}</h2>
      <div className="shot-detail-top">
        <ScreenshotImage key={data.data.id} screenshot={data.data} />
        <ScreenshotFacts screenshot={data.data} options={options} />
      </div>
    </>}
    <section aria-labelledby="current-expected-heading">
      <h2 id="current-expected-heading">Current Expected Strings</h2>
      <p className="muted">현재 카탈로그입니다. 아래의 실행별 immutable snapshot과 별개입니다.</p>
      <ErrorBox error={expected.error} retry={expected.reload} />
      {expected.loading && <Loading />}
      {expected.data && <ExpectedTable data={expected.data} />}
    </section>
    <VerificationRuns state={state} selectedRunId={selectedRunId} />
  </section>;
}
