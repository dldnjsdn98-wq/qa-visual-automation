"use client";
/** 스크린샷 업로드: 끌어다 놓기/클릭 선택 → 미리보기 → 명시적 업로드. 결과가 불확실하면 자동 재시도하지 않습니다. */
import { useEffect, useRef, useState, type DragEvent, type FormEvent } from "react";
import { ImageUp } from "lucide-react";
import { api, ApiError } from "../../lib/api";
import { navigationUrl, type Navigation } from "../../lib/navigation";
import { ErrorBox, Field } from "../common";

const PREVIEW_TYPES = ["image/png", "image/jpeg"];

export function UploadPreview({ file }: { file: File }) {
  const [preview, setPreview] = useState<{ file: File; url: string; failed: boolean }>();
  const supported = PREVIEW_TYPES.includes(file.type);
  useEffect(() => {
    if (!PREVIEW_TYPES.includes(file.type)) return;
    let url: string;
    try { url = URL.createObjectURL(file); }
    catch { setPreview({ file, url: "", failed: true }); return; }
    setPreview({ file, url, failed: false });
    return () => URL.revokeObjectURL(url);
  }, [file]);
  const current = preview?.file === file ? preview : undefined;
  return <section className="image-panel" aria-label="업로드 전 미리보기">
    <h3>업로드 전 미리보기</h3>
    <p className="muted">아직 업로드하지 않은 이미지입니다.</p>
    {!supported
      ? <p role="alert">미리보기에는 PNG 또는 JPEG 파일을 선택해 주세요.</p>
      : current?.failed
        ? <p role="alert">미리보기를 표시할 수 없습니다. 다른 PNG 또는 JPEG 파일을 선택해 주세요. 원본 파일은 변경되지 않았습니다.</p>
        : current?.url && <img className="screenshot" src={current.url} alt={`${file.name} 업로드 전 미리보기`} onError={() => setPreview(value => value?.file === file ? { ...value, failed: true } : value)} />}
  </section>;
}

export function Upload({ state, go, changed }: { state: Navigation; go: (state: Navigation) => void; changed: () => void }) {
  const [file, setFile] = useState<File>();
  const [error, setError] = useState<unknown>();
  const [busy, setBusy] = useState(false);
  const [ambiguous, setAmbiguous] = useState(false);
  const [dragging, setDragging] = useState(false);
  const fileInput = useRef<HTMLInputElement>(null);
  const mounted = useRef(true);
  useEffect(() => { mounted.current = true; return () => { mounted.current = false; }; }, []);

  function selectFile(next: File | undefined) {
    setFile(next);
    setError(undefined);
    setAmbiguous(false);
  }

  const carriesFiles = (event: DragEvent) => Array.from(event.dataTransfer.types).includes("Files");

  function handleDragOver(event: DragEvent) {
    if (!carriesFiles(event)) return;
    event.preventDefault();
    if (!busy) setDragging(true);
  }

  function handleDragLeave(event: DragEvent) {
    // Moving between children of the zone also fires dragleave; only leaving the zone itself clears the highlight.
    if (!event.currentTarget.contains(event.relatedTarget as Node | null)) setDragging(false);
  }

  function handleDrop(event: DragEvent) {
    if (!carriesFiles(event)) return;
    event.preventDefault();
    setDragging(false);
    if (busy) return;
    const files = Array.from(event.dataTransfer.files);
    if (!files.length) return;
    if (files.length > 1) { setError(new Error("한 번에 한 장만 올릴 수 있어요. 이미지 한 장만 끌어다 놓아 주세요.")); return; }
    // Mirror the drop into the native input so its `required` validation sees the same file.
    try {
      const transfer = new DataTransfer();
      transfer.items.add(files[0]);
      if (fileInput.current) fileInput.current.files = transfer.files;
    } catch { /* DataTransfer constructor unavailable: the selected file below is still what gets uploaded */ }
    selectFile(files[0]);
  }

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError(undefined);
    setAmbiguous(false);
    if (!file || !state.build || !state.locale || !state.category || !state.situation) { setError(new Error("Build, Locale, Category, Situation과 파일을 모두 선택하세요.")); return; }
    setBusy(true);
    try {
      const screenshot = await api.upload(state.project, file, { build_id: state.build, locale_id: state.locale, category_id: state.category, situation_id: state.situation, source: "manual", metadata_version: 1, metadata: {} });
      changed();
      if (mounted.current) go({ ...state, view: "detail", id: screenshot.id });
    } catch (issue) {
      setError(issue);
      setAmbiguous(issue instanceof ApiError && (issue.status === 0 || issue.status >= 500 || issue.code === "CONTRACT_ERROR"));
    } finally { setBusy(false); }
  }

  return <section>
    <p>상단에서 Build, Locale, Category, Situation을 선택한 후 PNG 또는 JPEG 원본 한 장을 업로드하세요.</p>
    <form onSubmit={submit} className="editor upload-form" aria-label="Screenshot Upload">
      <ErrorBox error={error} />
      {ambiguous && <div role="alert" className="notice">서버에 저장되었을 수 있습니다. 먼저 Screenshot List에서 파일명과 시간을 확인하세요. 자동 재시도하지 않습니다. <a href={navigationUrl({ ...state, view: "screenshots", id: "" })}>Screenshot List 확인</a></div>}
      <fieldset disabled={busy}>
        <div className={dragging ? "upload-dropzone is-dragging" : "upload-dropzone"} onDragEnter={handleDragOver} onDragOver={handleDragOver} onDragLeave={handleDragLeave} onDrop={handleDrop}>
          <ImageUp size={32} aria-hidden="true" />
          {/* The transparent native input covers the whole zone, so click, keyboard and label behaviour stay native. */}
          <Field label="Screenshot 파일" name="file" error={error}>{props => <input {...props} ref={fileInput} type="file" accept="image/png,image/jpeg" required onChange={event => selectFile(event.target.files?.[0])} />}</Field>
          <p>{dragging ? "여기에 놓으면 선택돼요" : "이미지를 끌어다 놓거나 눌러서 선택하세요"}</p>
          <p className="muted">PNG / JPEG · 최대 20 MiB · Source: manual</p>
        </div>
        {file && <div className="upload-selected">
          <div className="upload-selected-head">
            <p>{file.name} · {file.size.toLocaleString()} bytes</p>
            <button type="button" onClick={() => { setFile(undefined); if (fileInput.current) fileInput.current.value = ""; }}>파일 선택 해제</button>
          </div>
          <UploadPreview file={file} />
        </div>}
        <div className="upload-actions">
          <button className="primary" type="submit" disabled={ambiguous}>{busy ? "업로드 중…" : "업로드"}</button>
          {ambiguous && <button type="button" onClick={() => setAmbiguous(false)}>목록 확인 완료 — 수동 재시도 허용</button>}
        </div>
      </fieldset>
    </form>
  </section>;
}
