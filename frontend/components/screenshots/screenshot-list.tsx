"use client";
/** 필터 조건에 맞는 스크린샷 목록(최근 업로드 순). */
import { useState } from "react";
import { RefreshCw, Upload as UploadIcon } from "lucide-react";
import { api } from "../../lib/api";
import { navigationUrl, type Navigation } from "../../lib/navigation";
import type { Options } from "../catalog";
import { Empty, ErrorBox, Loading, Pager, useRequest } from "../common";

export function ScreenshotList({ state, options, revision }: { state: Navigation; options: Options; revision: number }) {
  const [offset, setOffset] = useState(0);
  const data = useRequest(`screenshots/${JSON.stringify(state)}/${offset}/${revision}`, signal => api.screenshots(state.project, { build_id: state.build, locale_id: state.locale, situation_id: state.situation, category_id: state.category, offset, limit: 50 }, signal));
  const label = (key: string, id: string) => options[key]?.find(item => item.id === id)?.label || id;
  return <section>
    <div className="toolbar shot-toolbar">
      <a className="button primary" href={navigationUrl({ ...state, view: "upload", id: "" })}><UploadIcon size={15} aria-hidden="true" />Screenshot Upload</a>
      <button type="button" onClick={data.reload}><RefreshCw size={15} aria-hidden="true" />새로고침</button>
      <span className="muted">최근 업로드 순 · 선택한 필터 모두 적용</span>
    </div>
    <ErrorBox error={data.error} retry={data.reload} />
    {data.loading ? <Loading /> : data.data && <>
      {!data.data.items.length
        ? <Empty>조건에 맞는 Screenshot이 없습니다. 필터를 바꾸거나 파일을 업로드하세요.</Empty>
        : <div className="table-wrap shot-table"><table>
          <thead><tr><th>Screenshot</th><th>Build</th><th>Locale</th><th>Category</th><th>Situation</th><th>Source</th><th>Uploaded Time</th></tr></thead>
          <tbody>{data.data.items.map(item => <tr key={item.id}>
            <td><a href={navigationUrl({ ...state, view: "detail", id: item.id })}>{item.original_filename}</a><small>{item.width} × {item.height}</small></td>
            <td>{label("build_id", item.build_id)}</td>
            <td>{label("locale_id", item.locale_id)}</td>
            <td>{label("category_id", item.category_id)}</td>
            <td>{label("situation_id", item.situation_id)}</td>
            <td>{item.source}</td>
            <td><time dateTime={item.uploaded_at}>{new Date(item.uploaded_at).toLocaleString()}</time></td>
          </tr>)}</tbody>
        </table></div>}
      <Pager page={data.data} onChange={setOffset} />
    </>}
  </section>;
}
