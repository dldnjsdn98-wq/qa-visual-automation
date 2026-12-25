"use client";
/** 스크린샷·OCR 화면이 공유하는 값 해석과 작은 표시 조각. 서버가 새 상태를 보내면 허용 집합에 추가합니다. */
import { useState, type ReactNode } from "react";
import type { Json, Page, Screenshot } from "../../lib/types";
import { Empty, ErrorBox, Loading, useRequest } from "../common";

function compareKeys(a: string, b: string): number { return a < b ? -1 : a > b ? 1 : 0; }

/** Key-sorted copy, so the same metadata always renders as the same text. */
export function sortJson(value: Json): Json {
  if (Array.isArray(value)) return value.map(sortJson);
  if (value && typeof value === "object") return Object.fromEntries(Object.keys(value).sort(compareKeys).map(key => [key, sortJson(value[key])]));
  return value;
}

export function formatMetadata(metadata: Screenshot["metadata"]): string { return JSON.stringify(sortJson(metadata as Json), null, 2); }

export const processingStates = new Set(["PENDING", "RUNNING", "RETRY_WAIT", "SUCCEEDED", "FAILED"]);
export const stages = new Set(["QUEUED", "OCR", "VERIFY", "COMPLETE"]);
export const qualityStates = new Set(["PASS", "REVIEW", "FAIL", "UNVERIFIED"]);
export const matchMethods = new Set(["EXACT", "NORMALIZED", "FUZZY", "NONE"]);
export const itemReasons = new Set(["MATCHED", "NO_MATCH", "MISSING_TRANSLATION", "EMPTY_EXPECTED", "NORMALIZED_EMPTY_EXPECTED"]);
export const terminalStates = new Set(["SUCCEEDED", "FAILED"]);

/** Never hides a value this client does not know: it is shown as `Unknown: …`. */
export function known(value: string | null, values: Set<string>): string {
  if (value === null) return "—";
  return values.has(value) ? value : `Unknown: ${value}`;
}

export function StatusBadge({ value, kind }: { value: string | null; kind: "processing" | "quality" }) {
  const allowed = kind === "processing" ? processingStates : qualityStates;
  const token = allowed.has(value || "") ? value!.toLowerCase() : "unknown";
  return <span className={`status-badge ${kind}-${token}`}>{known(value, allowed)}</span>;
}

export function RawText({ value }: { value: string | null }) {
  if (value === null) return <span className="muted">null</span>;
  if (value === "") return <span className="muted">빈 문자열</span>;
  return <span className="raw-text" dir="auto">{value}</span>;
}

export function PageControls({ page, offset, setOffset }: { page: Page<unknown>; offset: number; setOffset: (value: number) => void }) {
  return <div className="pager">
    <button type="button" disabled={offset === 0} onClick={() => setOffset(Math.max(0, offset - page.limit))}>이전</button>
    <span>{page.total === 0 ? "0개" : `${offset + 1}–${Math.min(offset + page.items.length, page.total)} / ${page.total}`}</span>
    <button type="button" disabled={offset + page.items.length >= page.total} onClick={() => setOffset(offset + page.limit)}>다음</button>
  </div>;
}

export function PagedResult<T>({ title, load, render }: { title: string; load: (offset: number, signal: AbortSignal) => Promise<Page<T>>; render: (items: T[]) => ReactNode }) {
  const [offset, setOffset] = useState(0);
  const data = useRequest(`${title}/${offset}`, signal => load(offset, signal));
  return <section className="run-result-section">
    <h3>{title}</h3>
    <ErrorBox error={data.error} retry={data.reload} />
    {data.loading && <Loading />}
    {data.data && <>
      {data.data.items.length ? render(data.data.items) : <Empty>{title} 항목이 없습니다.</Empty>}
      <PageControls page={data.data} offset={offset} setOffset={setOffset} />
    </>}
  </section>;
}
