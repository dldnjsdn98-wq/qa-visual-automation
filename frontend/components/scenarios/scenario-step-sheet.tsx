"use client";
/** 스텝 편집 슬라이드 시트: 질문에 답하듯 한 스텝을 추가·수정합니다. 문서 변경은 `onApply`에 위임하고, 던진 오류는 시트 안에 표시합니다. */
import { useId, useRef, useState, type MouseEvent, type SyntheticEvent } from "react";
import { X } from "lucide-react";
import { useDialogFocus } from "../use-dialog-focus";
import { ACTION_KIND_OPTIONS, KEY_PRESETS } from "./scenario-action-kinds";
import type {
  ScenarioActionKind, ScenarioActionPatch, ScenarioCoordKey, ScenarioStateModel, ScenarioStepModel, ScenarioStepPatch, ScenarioWatchRegionPatch,
} from "./scenario-document";
import { ScenarioThumbnail } from "./scenario-thumbnail";

export type ScenarioStepDraft = ScenarioStepPatch & { name: string; action: ScenarioActionPatch; expectedAfterStates: string[] };

export interface ScenarioStepSheetProps {
  /** Step being edited; null adds a new step. */
  step: ScenarioStepModel | null;
  /** 1-based position shown in the title. */
  position: number;
  states: readonly ScenarioStateModel[];
  slug: string;
  onClose: () => void;
  onApply: (draft: ScenarioStepDraft) => void;
}

type CoordUnit = "ratio" | "pixel";
const COORDS: Record<CoordUnit, ReadonlyArray<{ key: ScenarioCoordKey; label: string; swipeOnly?: boolean }>> = {
  ratio: [
    { key: "nx", label: "가로 위치 (%)" }, { key: "ny", label: "세로 위치 (%)" },
    { key: "nx2", label: "도착 가로 위치 (%)", swipeOnly: true }, { key: "ny2", label: "도착 세로 위치 (%)", swipeOnly: true },
  ],
  pixel: [
    { key: "x", label: "가로 위치 (px)" }, { key: "y", label: "세로 위치 (px)" },
    { key: "x2", label: "도착 가로 위치 (px)", swipeOnly: true }, { key: "y2", label: "도착 세로 위치 (px)", swipeOnly: true },
  ],
};
const COORD_DEFAULTS: Record<ScenarioCoordKey, string> = { nx: "50", ny: "50", nx2: "50", ny2: "20", x: "", y: "", x2: "", y2: "" };
const WAIT_PRESETS = [{ seconds: "3", label: "빠르게 3초" }, { seconds: "8", label: "보통 8초" }, { seconds: "20", label: "긴 로딩 20초" }] as const;

const isRatioKey = (key: ScenarioCoordKey) => key.startsWith("n");
/** Coordinates are edited as text: ratios as percent, pixels as they are. */
function coordText(step: ScenarioStepModel | null, key: ScenarioCoordKey): string {
  const value = step?.action[key];
  if (value === undefined) return COORD_DEFAULTS[key];
  return String(isRatioKey(key) ? Number((value * 100).toFixed(4)) : value);
}
const splitNames = (text: string) => text.split(",").map(name => name.trim()).filter(Boolean);

function Switch({ checked, label, onChange }: { checked: boolean; label: string; onChange: (next: boolean) => void }) {
  return <button type="button" role="switch" aria-checked={checked} className="toss-switch" onClick={() => onChange(!checked)}><span>{label}</span></button>;
}

export function ScenarioStepSheet({ step, position, states, slug, onClose, onApply }: ScenarioStepSheetProps) {
  const id = useId();
  const dialogRef = useRef<HTMLFormElement>(null);
  const nameRef = useRef<HTMLInputElement>(null);
  useDialogFocus(dialogRef, nameRef, onClose);

  const stateNames = states.map(state => state.name).filter(Boolean);
  const initialKind = ACTION_KIND_OPTIONS.find(option => option.kind === step?.action.kind)?.kind ?? "tap";
  const usesPixels = step !== null && (step.action.x !== undefined || step.action.y !== undefined);
  const initialTimeout = step === null ? "8" : step.timeoutS === null ? "" : String(step.timeoutS);
  const [name, setName] = useState(step?.name ?? "");
  const [kind, setKind] = useState<ScenarioActionKind>(initialKind);
  const [unit, setUnit] = useState<CoordUnit>(usesPixels ? "pixel" : "ratio");
  const [coords, setCoords] = useState(() => Object.fromEntries(Object.keys(COORD_DEFAULTS).map(key => [key, coordText(step, key as ScenarioCoordKey)])) as Record<ScenarioCoordKey, string>);
  const [keycode, setKeycode] = useState(step?.action.keycode || "BACK");
  const [text, setText] = useState(step?.action.text ?? "");
  const [timeout, setTimeoutText] = useState(initialTimeout);
  const [picked, setPicked] = useState<string[]>(() => (step?.expectedAfterStates ?? []).filter(state => stateNames.includes(state)));
  const [extra, setExtra] = useState(() => (step?.expectedAfterStates ?? []).filter(state => !stateNames.includes(state)).join(", "));
  const [watch, setWatch] = useState(() => (step?.watchRegions ?? []).map(region => ({ ...region })));
  const [error, setError] = useState("");

  const visibleCoords = COORDS[unit].filter(coord => kind === "swipe" || !coord.swipeOnly);
  const unknownStates = splitNames(extra).filter(state => !stateNames.includes(state));
  const nextScreen = states.find(state => picked.includes(state.name) && state.templatePath);
  const togglePicked = (state: string) => setPicked(current => (current.includes(state) ? current.filter(item => item !== state) : [...current, state]));
  const updateWatch = (index: number, patch: Partial<ScenarioStepModel["watchRegions"][number]>) => setWatch(current => current.map((region, i) => (i === index ? { ...region, ...patch } : region)));

  function readAction(): ScenarioActionPatch {
    if (kind === "keyevent") {
      const value = keycode.trim().toUpperCase();
      if (!/^[A-Z0-9_]{1,64}$/.test(value)) throw new Error("키 이름은 영문·숫자·밑줄로 입력해 주세요. (예: BACK)");
      return { kind, keycode: value === step?.action.keycode.toUpperCase() ? step.action.keycode : value };
    }
    if (kind === "text") {
      if (!text) throw new Error("입력할 글자를 적어 주세요.");
      return { kind, text };
    }
    const patch: ScenarioActionPatch = { kind };
    if (kind === "noop") return patch;
    for (const { key, label } of visibleCoords) {
      const raw = coords[key].trim();
      const value = Number(raw);
      const max = unit === "ratio" ? 100 : Number.MAX_SAFE_INTEGER;
      if (raw === "" || !Number.isFinite(value) || value < 0 || value > max) throw new Error(`${label}를 ${unit === "ratio" ? "0~100 사이" : "0 이상"} 숫자로 입력해 주세요.`);
      const original = step?.action[key];
      // Untouched fields keep the recorded precision instead of the rounded percent.
      patch[key] = original !== undefined && coordText(step, key) === raw ? original : unit === "ratio" ? Number((value / 100).toFixed(6)) : value;
    }
    return patch;
  }

  function readDraft(): ScenarioStepDraft {
    if (!name.trim()) throw new Error("스텝 이름을 입력해 주세요.");
    const action = readAction();
    const seconds = Number(timeout);
    if (timeout.trim() !== "" && (!Number.isFinite(seconds) || seconds <= 0)) throw new Error("기다릴 시간은 0보다 큰 숫자로 입력해 주세요.");
    // Keep the original order for untouched picks so opening and applying a step changes nothing.
    const chosen = new Set([...picked, ...splitNames(extra)]);
    const kept = (step?.expectedAfterStates ?? []).filter(state => chosen.has(state));
    const expectedAfterStates = [...new Set([...kept, ...chosen])];
    if (expectedAfterStates.length === 0) throw new Error("다음에 열릴 화면을 하나 이상 골라 주세요.");
    const watchRegions = watch.flatMap((region, index): ScenarioWatchRegionPatch[] => {
      const before = step?.watchRegions[index];
      if (!before) return [];
      const patch: ScenarioWatchRegionPatch = { index };
      if (region.checkVisual !== before.checkVisual) patch.checkVisual = region.checkVisual;
      if (region.checkOcr !== before.checkOcr) patch.checkOcr = region.checkOcr;
      if (region.expectedText !== before.expectedText) patch.expectedText = region.expectedText.trim();
      return Object.keys(patch).length > 1 ? [patch] : [];
    });
    return {
      name: name.trim(),
      action,
      expectedAfterStates,
      ...(timeout !== initialTimeout || step === null ? { timeoutS: timeout.trim() === "" ? null : seconds } : {}),
      ...(watchRegions.length > 0 ? { watchRegions } : {}),
    };
  }

  function submit(event: SyntheticEvent) {
    event.preventDefault();
    try { onApply(readDraft()); } catch (e) { setError(e instanceof Error ? e.message : String(e)); }
  }
  function onBackdrop(event: MouseEvent<HTMLDivElement>) {
    if (event.target === event.currentTarget) onClose();
  }

  return (
    <div className="toss-sheet-backdrop" onMouseDown={onBackdrop}>
      <form ref={dialogRef} className="toss-sheet" role="dialog" aria-modal="true" aria-labelledby={`${id}-title`} noValidate onSubmit={submit}>
        <div className="toss-sheet-head">
          <h2 id={`${id}-title`}>{step ? `${position}번 스텝 편집` : "새 스텝 추가"}</h2>
          <button type="button" className="toss-icon-btn" aria-label="편집 창 닫기" onClick={onClose}><X size={20} aria-hidden /></button>
        </div>

        <div className="toss-sheet-body">
          <div className="toss-question">
            <label htmlFor={`${id}-name`}>스텝 이름</label>
            <input ref={nameRef} id={`${id}-name`} value={name} placeholder="예: 상점 열기" onChange={e => setName(e.target.value)} />
          </div>

          <fieldset className="toss-question">
            <legend>이 스텝에서 무엇을 할까요?</legend>
            <div className="toss-segments">
              {ACTION_KIND_OPTIONS.map(option => <button key={option.kind} type="button" aria-pressed={kind === option.kind} onClick={() => setKind(option.kind)}>{option.label}</button>)}
            </div>
            {(kind === "tap" || kind === "swipe") && (
              <>
                {step?.tapTargetTemplatePath && kind === "tap" && (
                  <div className="toss-preview-row">
                    <ScenarioThumbnail path={step.tapTargetTemplatePath} slug={slug} alt="이 스텝에서 누를 버튼" large />
                    <span>이 버튼 이미지를 화면에서 찾아 누르고, 못 찾으면 아래 위치를 누릅니다.</span>
                  </div>
                )}
                <div className="toss-unit-row" role="group" aria-label="위치 단위">
                  <button type="button" className="toss-choice" aria-pressed={unit === "ratio"} onClick={() => setUnit("ratio")}>화면 비율 (%)</button>
                  <button type="button" className="toss-choice" aria-pressed={unit === "pixel"} onClick={() => setUnit("pixel")}>픽셀 (px)</button>
                </div>
                <div className="toss-coord-grid">
                  {visibleCoords.map(({ key, label }) => (
                    <label key={key} className="toss-small-field"><span>{label}</span>
                      <input type="number" min="0" max={unit === "ratio" ? 100 : undefined} step={unit === "ratio" ? "0.1" : "1"} value={coords[key]} onChange={e => setCoords({ ...coords, [key]: e.target.value })} />
                    </label>
                  ))}
                </div>
              </>
            )}
            {kind === "keyevent" && (
              <>
                <div className="toss-chip-row">
                  {KEY_PRESETS.map(key => <button key={key.keycode} type="button" className="toss-choice" aria-pressed={keycode.toUpperCase() === key.keycode} onClick={() => setKeycode(key.keycode)}>{key.label}</button>)}
                </div>
                <label className="toss-small-field"><span>키코드</span><input value={keycode} onChange={e => setKeycode(e.target.value)} /></label>
                <p className="toss-hint">iPhone·iPad는 ‘홈으로’만 지원합니다.</p>
              </>
            )}
            {kind === "text" && <label className="toss-small-field"><span>입력할 글자</span><input value={text} onChange={e => setText(e.target.value)} /></label>}
            {kind === "noop" && <p className="toss-hint">아무것도 누르지 않고 다음 화면이 나올 때까지 기다립니다.</p>}
            {step?.hasTapTarget && kind !== "tap" && <p className="toss-hint is-warning">적용하면 이 스텝의 ‘이미지 찾아 누르기’ 설정이 지워집니다.</p>}
          </fieldset>

          <fieldset className="toss-question">
            <legend>얼마나 기다릴까요?</legend>
            <div className="toss-chip-row">
              {WAIT_PRESETS.map(preset => <button key={preset.seconds} type="button" className="toss-choice" aria-pressed={Number(timeout) === Number(preset.seconds)} onClick={() => setTimeoutText(preset.seconds)}>{preset.label}</button>)}
            </div>
            <label className="toss-small-field"><span>직접 입력 (초)</span><input type="number" min="0" step="0.5" value={timeout} placeholder="비우면 기본값" onChange={e => setTimeoutText(e.target.value)} /></label>
          </fieldset>

          <fieldset className="toss-question">
            <legend>다음에 열릴 화면</legend>
            {stateNames.length > 0 && (
              <div className="toss-chip-row">
                {stateNames.map(state => <button key={state} type="button" className="toss-choice" aria-pressed={picked.includes(state)} onClick={() => togglePicked(state)}>{state}</button>)}
              </div>
            )}
            {nextScreen && <div className="toss-preview-row"><ScenarioThumbnail path={nextScreen.templatePath} slug={slug} alt={`${nextScreen.name} 화면 이미지`} large /></div>}
            <label className="toss-small-field"><span>화면 이름 직접 입력 (쉼표로 구분)</span><input value={extra} onChange={e => setExtra(e.target.value)} /></label>
            {unknownStates.length > 0 && <p className="toss-hint is-warning">{unknownStates.join(", ")}: 아직 등록되지 않은 화면입니다. ‘상태·스텝·팝업 수동 추가’에서 상태를 등록해야 저장할 수 있습니다.</p>}
          </fieldset>

          {watch.length > 0 && (
            <fieldset className="toss-question">
              <legend>감시 영역</legend>
              {watch.map((region, index) => {
                const label = region.name || `감시 영역 ${index + 1}`;
                return (
                  <div key={index} className="toss-watch-card" role="group" aria-label={label}>
                    <strong>{label}</strong>
                    <Switch label="시각 비교" checked={region.checkVisual} onChange={checkVisual => updateWatch(index, { checkVisual })} />
                    <Switch label="OCR 비교" checked={region.checkOcr} onChange={checkOcr => updateWatch(index, { checkOcr })} />
                    <label className="toss-small-field"><span>기대 텍스트</span><input value={region.expectedText} placeholder="비우면 확인하지 않음" onChange={e => updateWatch(index, { expectedText: e.target.value })} /></label>
                  </div>
                );
              })}
            </fieldset>
          )}
        </div>

        <div className="toss-sheet-foot">
          {error && <p role="alert" className="toss-sheet-error">{error}</p>}
          <button type="button" onClick={onClose}>취소</button>
          <button type="submit" className="primary">스텝 적용하기</button>
        </div>
      </form>
    </div>
  );
}
