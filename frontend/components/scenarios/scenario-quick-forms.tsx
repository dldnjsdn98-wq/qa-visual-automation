"use client";
/** 시나리오 편집 입력: 항상 보이는 빠른 설정, 접어 둔 수동 빌더, 접어 둔 원본 코드 편집기. 내용 변경은 모두 `onApply`로 부모에 위임합니다. */
import { useState, type Ref } from "react";
import { CheckCircle2, Code2, Plus, ShieldAlert } from "lucide-react";
import type { ScenarioFormat, ScenarioUiScaleMode } from "../../lib/types";
import { AdvancedOptions } from "../live/advanced-options";
import { setExpectedOrientationInScenario, setUiScaleModeInScenario, type ScenarioOrientation } from "../live/live-helpers";
import { POPUP_DISMISS_PRESETS, hasPopupPreset, toggleIgnorePreset, togglePopupPreset } from "./scenario-document";
import {
  IGNORE_PRESET_BUTTONS,
  ORIENTATION_OPTIONS,
  UI_SCALE_MODE_OPTIONS,
  appendDismissPopup,
  appendState,
  appendStep,
  cliCommand,
  hasExpectedOrientationKey,
  hasIgnorePreset,
  hasUiScaleModeKey,
  readExpectedOrientation,
  readUiScaleMode,
  type QuickPopup,
  type QuickState,
  type QuickStep,
  type ScenarioContentSummary,
} from "./scenario-helpers";

/** Applies a content transform; the parent reports thrown errors instead of crashing. */
export type ApplyScenarioEdit = (transform: (current: string) => string) => void;

const emptyState: QuickState = { state: "", anchor: "", role: "required", kind: "template", value: "", threshold: "0.85" };
const emptyStep: QuickStep = { name: "", kind: "tap", x: "0", y: "0", x2: "0", y2: "0", keycode: "BACK", text: "", expected: "", timeout: "10", interval: "0.5", attempts: "20" };
const emptyPopup: QuickPopup = { name: "", kind: "ocr", value: "", threshold: "0.85", maxAttempts: "2", nx: "", ny: "" };

export interface ScenarioQuickOptionsProps { content: string; format: ScenarioFormat; onApply: ApplyScenarioEdit }

/** Non-default settings in one line, shown while the settings are folded. */
export function summarizeQuickOptions(content: string, format: ScenarioFormat, summary: Pick<ScenarioContentSummary, "ignoreRegionCount" | "dismissPopupCount">): string[] {
  const orientation = ORIENTATION_OPTIONS.find(o => o.value === readExpectedOrientation(content, format));
  return [
    ...(orientation ? [orientation.label] : []),
    ...(summary.ignoreRegionCount > 0 ? [`제외 영역 ${summary.ignoreRegionCount}개`] : []),
    ...(summary.dismissPopupCount > 0 ? [`팝업 자동 닫기 ${summary.dismissPopupCount}개`] : []),
  ];
}

/** Settings: orientation, UI scale mode, one-click ignore masks and popup auto-dismiss presets. */
export function ScenarioQuickOptions({ content, format, onApply }: ScenarioQuickOptionsProps) {
  const currentOrientation = readExpectedOrientation(content, format);
  const currentScaleMode = readUiScaleMode(content, format);
  return (
    <div className="scenario-quick-options" role="group" aria-label="화면 방향 · 비교 제외 마스크 빠른 설정">
      <div className="field">
        <label htmlFor="scenario-orientation">화면 방향</label>
        <select
          id="scenario-orientation"
          value={currentOrientation ?? ""}
          onChange={e => { const value = e.target.value as ScenarioOrientation; if (value) onApply(current => setExpectedOrientationInScenario(current, format, value)); }}
        >
          {currentOrientation === null && (
            <option value="" disabled>
              {hasExpectedOrientationKey(content, format) ? "알 수 없는 값 (선택 시 덮어씀)" : "미지정 (프로필 기본값)"}
            </option>
          )}
          {ORIENTATION_OPTIONS.map(o => <option key={o.value} value={o.value}>{o.label}</option>)}
        </select>
      </div>
      <div className="field">
        <label htmlFor="scenario-ui-scale-mode">다른 해상도 기기 맞춤</label>
        <select
          id="scenario-ui-scale-mode"
          value={currentScaleMode ?? ""}
          onChange={e => { const value = e.target.value as ScenarioUiScaleMode; if (value) onApply(current => setUiScaleModeInScenario(current, format, value)); }}
        >
          {currentScaleMode === null && (
            <option value="" disabled>
              {hasUiScaleModeKey(content, format) ? "알 수 없는 값 (선택 시 덮어씀)" : "미지정 (stretch 기본값)"}
            </option>
          )}
          {UI_SCALE_MODE_OPTIONS.map(o => <option key={o.value} value={o.value}>{o.label}</option>)}
        </select>
      </div>
      <div className="toss-setting-row" role="group" aria-label="비교 제외 마스크 (ignore_regions) 1-클릭 추가">
        <span className="toss-setting-text"><strong>비교에서 뺄 영역</strong><small>시계·배터리처럼 매번 바뀌는 부분을 비교하지 않습니다.</small></span>
        <span className="toss-chip-row">
          {IGNORE_PRESET_BUTTONS.map(({ preset, label }) => {
            const present = hasIgnorePreset(content, format, preset);
            return (
              <span key={preset.name} className="toss-toggle-pair">
                <button
                  type="button"
                  className="toss-choice"
                  aria-pressed={present}
                  disabled={present}
                  title={present ? "이미 추가된 마스크입니다." : `ignore_regions에 ${preset.name} 마스크를 추가합니다.`}
                  onClick={() => onApply(current => toggleIgnorePreset(current, format, preset, true))}
                >
                  {present ? `✓ ${label}` : `+ ${label}`}
                </button>
                {present && <button type="button" className="toss-off-btn" aria-label={`${label} 제외 끄기`} onClick={() => onApply(current => toggleIgnorePreset(current, format, preset, false))}>끄기</button>}
              </span>
            );
          })}
        </span>
      </div>
      <div className="toss-setting-row" role="group" aria-label="팝업 자동 닫기 원터치 설정">
        <span className="toss-setting-text"><strong><ShieldAlert size={16} aria-hidden />팝업 자동 닫기</strong><small>실행 중 이 글자가 보이는 팝업이 뜨면 대신 눌러 닫습니다.</small></span>
        <span className="toss-chip-row">
          {POPUP_DISMISS_PRESETS.map(preset => {
            const on = hasPopupPreset(content, format, preset);
            return (
              <button key={preset.name} type="button" className="toss-choice" aria-pressed={on} onClick={() => onApply(current => togglePopupPreset(current, format, preset, !on))}>
                {on ? <CheckCircle2 size={15} aria-hidden /> : <Plus size={15} aria-hidden />}{preset.text}
              </button>
            );
          })}
        </span>
      </div>
      {format === "json" && <small className="muted">JSON 시나리오는 빠른 설정을 적용하면 파일 전체가 2칸 들여쓰기 JSON으로 다시 정렬됩니다.</small>}
    </div>
  );
}

export interface ScenarioManualBuilderProps { format: ScenarioFormat; summary: ScenarioContentSummary; onApply: ApplyScenarioEdit }

/** Folded form-based builder for states, steps and popup auto-dismiss rules. */
export function ScenarioManualBuilder({ format, summary, onApply }: ScenarioManualBuilderProps) {
  const [stateForm, setStateForm] = useState<QuickState>(emptyState);
  const [stepForm, setStepForm] = useState<QuickStep>(emptyStep);
  const [popupForm, setPopupForm] = useState<QuickPopup>(emptyPopup);
  const yamlOnly = format === "yaml";
  const counts = summary.parseError !== null
    ? ["개수 확인 불가"]
    : [`상태 ${summary.states.length}개`, `스텝 ${summary.steps.length}개`, `팝업 ${summary.dismissPopupCount}개`];
  return (
    <AdvancedOptions title="상태·스텝·팝업 수동 추가" summary={counts}>
      <section className="quick-builder" aria-label="간편 입력 폼">
        <fieldset disabled={!yamlOnly}><legend>상태 추가</legend>
          <input aria-label="상태 이름" placeholder="상태 이름 (예: lobby)" value={stateForm.state} onChange={e => setStateForm({ ...stateForm, state: e.target.value })} />
          <input aria-label="앵커 이름" placeholder="앵커 이름" value={stateForm.anchor} onChange={e => setStateForm({ ...stateForm, anchor: e.target.value })} />
          <label className="quick-field"><span className="quick-field-label">역할</span><select aria-label="앵커 역할" value={stateForm.role} onChange={e => setStateForm({ ...stateForm, role: e.target.value as QuickState["role"] })}><option value="required">required</option><option value="optional">optional</option><option value="forbidden">forbidden</option></select></label>
          <label className="quick-field"><span className="quick-field-label">종류</span><select aria-label="앵커 종류" value={stateForm.kind} onChange={e => setStateForm({ ...stateForm, kind: e.target.value as QuickState["kind"] })}><option value="template">template</option><option value="ocr">ocr</option></select></label>
          <input aria-label="템플릿 경로 또는 OCR 텍스트" placeholder={stateForm.kind === "template" ? "templates/lobby.png" : "OCR 텍스트"} value={stateForm.value} onChange={e => setStateForm({ ...stateForm, value: e.target.value })} />
          <label className="quick-field"><span className="quick-field-label">임계값</span><input aria-label="임계값" type="number" step="0.01" min="0" max="1" value={stateForm.threshold} onChange={e => setStateForm({ ...stateForm, threshold: e.target.value })} /></label>
          <button type="button" disabled={!stateForm.state.trim() || !stateForm.anchor.trim() || !stateForm.value.trim()} onClick={() => { onApply(current => appendState(current, stateForm)); setStateForm(emptyState); }}>상태 추가</button>
        </fieldset>
        <fieldset disabled={!yamlOnly}><legend>스텝 추가</legend>
          <input aria-label="스텝 이름" placeholder="스텝 이름" value={stepForm.name} onChange={e => setStepForm({ ...stepForm, name: e.target.value })} />
          <label className="quick-field"><span className="quick-field-label">액션</span><select aria-label="액션 종류" value={stepForm.kind} onChange={e => setStepForm({ ...stepForm, kind: e.target.value as QuickStep["kind"] })}>{["noop", "tap", "swipe", "keyevent", "text"].map(k => <option key={k} value={k}>{k}</option>)}</select></label>
          {(stepForm.kind === "tap" || stepForm.kind === "swipe") && <><label className="quick-field"><span className="quick-field-label">X</span><input aria-label="x" type="number" value={stepForm.x} onChange={e => setStepForm({ ...stepForm, x: e.target.value })} /></label><label className="quick-field"><span className="quick-field-label">Y</span><input aria-label="y" type="number" value={stepForm.y} onChange={e => setStepForm({ ...stepForm, y: e.target.value })} /></label></>}
          {stepForm.kind === "swipe" && <><label className="quick-field"><span className="quick-field-label">X2</span><input aria-label="x2" type="number" value={stepForm.x2} onChange={e => setStepForm({ ...stepForm, x2: e.target.value })} /></label><label className="quick-field"><span className="quick-field-label">Y2</span><input aria-label="y2" type="number" value={stepForm.y2} onChange={e => setStepForm({ ...stepForm, y2: e.target.value })} /></label></>}
          {stepForm.kind === "keyevent" && <label className="quick-field"><span className="quick-field-label">키코드</span><input aria-label="keycode" value={stepForm.keycode} onChange={e => setStepForm({ ...stepForm, keycode: e.target.value })} /></label>}
          {stepForm.kind === "text" && <label className="quick-field"><span className="quick-field-label">텍스트</span><input aria-label="입력 텍스트" value={stepForm.text} onChange={e => setStepForm({ ...stepForm, text: e.target.value })} /></label>}
          <input aria-label="기대 상태 (쉼표 구분)" placeholder="expected_after_states: lobby, shop" value={stepForm.expected} onChange={e => setStepForm({ ...stepForm, expected: e.target.value })} />
          <label className="quick-field"><span className="quick-field-label">타임아웃(초)</span><input aria-label="polling timeout (초)" type="number" step="0.5" value={stepForm.timeout} onChange={e => setStepForm({ ...stepForm, timeout: e.target.value })} /></label>
          <label className="quick-field"><span className="quick-field-label">간격(초)</span><input aria-label="polling interval (초)" type="number" step="0.1" value={stepForm.interval} onChange={e => setStepForm({ ...stepForm, interval: e.target.value })} /></label>
          <label className="quick-field"><span className="quick-field-label">최대 시도</span><input aria-label="polling 최대 시도" type="number" value={stepForm.attempts} onChange={e => setStepForm({ ...stepForm, attempts: e.target.value })} /></label>
          <button type="button" disabled={!stepForm.name.trim() || !stepForm.expected.trim()} onClick={() => { onApply(current => appendStep(current, stepForm)); setStepForm(emptyStep); }}>스텝 추가</button>
        </fieldset>
      </section>
      {!yamlOnly && <p className="muted">간편 입력 폼은 YAML 파일(.yaml/.yml)에서만 사용할 수 있습니다.</p>}
      <fieldset className="scenario-popup-builder" aria-label="팝업 자동 해제 (dismiss_popups) 빠른 추가">
        <legend>팝업 자동 해제 (dismiss_popups) 빠른 추가</legend>
        <div className="scenario-popup-grid">
          <input aria-label="팝업 규칙 이름" placeholder="규칙 이름 (예: close_notice)" value={popupForm.name} onChange={e => setPopupForm({ ...popupForm, name: e.target.value })} />
          <label className="quick-field"><span className="quick-field-label">감지 방식</span><select aria-label="팝업 감지 방식" value={popupForm.kind} onChange={e => setPopupForm({ ...popupForm, kind: e.target.value as QuickPopup["kind"] })}><option value="ocr">OCR 텍스트 (ocr)</option><option value="template">템플릿 이미지 (template)</option></select></label>
          <input aria-label="팝업 감지 값" placeholder={popupForm.kind === "ocr" ? "감지 텍스트 (예: 닫기)" : "templates/close_btn.png"} value={popupForm.value} onChange={e => setPopupForm({ ...popupForm, value: e.target.value })} />
          <label className="quick-field"><span className="quick-field-label">임계값</span><input aria-label="팝업 임계값" type="number" step="0.01" min="0.1" max="1" value={popupForm.threshold} onChange={e => setPopupForm({ ...popupForm, threshold: e.target.value })} /></label>
          <label className="quick-field"><span className="quick-field-label">최대 시도</span><input aria-label="팝업 최대 시도 (1~3)" type="number" min="1" max="3" value={popupForm.maxAttempts} onChange={e => setPopupForm({ ...popupForm, maxAttempts: e.target.value })} /></label>
          <label className="quick-field"><span className="quick-field-label">탭 nx</span><input aria-label="탭 위치 nx (선택, 0~1)" type="number" step="0.01" min="0" max="1" placeholder="비우면 중앙" value={popupForm.nx} onChange={e => setPopupForm({ ...popupForm, nx: e.target.value })} /></label>
          <label className="quick-field"><span className="quick-field-label">탭 ny</span><input aria-label="탭 위치 ny (선택, 0~1)" type="number" step="0.01" min="0" max="1" placeholder="비우면 중앙" value={popupForm.ny} onChange={e => setPopupForm({ ...popupForm, ny: e.target.value })} /></label>
          <button
            type="button"
            disabled={!popupForm.name.trim() || !popupForm.value.trim()}
            onClick={() => onApply(current => { const next = appendDismissPopup(current, format, popupForm); setPopupForm(emptyPopup); return next; })}
          >
            팝업 규칙 추가
          </button>
        </div>
        <small className="muted">예상치 못한 공지·권한 팝업이 뜨면 지정한 앵커를 감지해 탭합니다. 탭 좌표(nx, ny)를 비워 두면 감지된 앵커 중앙을 자동 탭합니다.</small>
      </fieldset>
    </AdvancedOptions>
  );
}

export interface ScenarioSourceEditorProps {
  filename: string;
  format: ScenarioFormat;
  content: string;
  lineCount: number;
  dirty: boolean;
  invalid: boolean;
  onChange: (next: string) => void;
  detailsRef: Ref<HTMLDetailsElement>;
  textareaRef: Ref<HTMLTextAreaElement>;
}

/** Folded raw YAML/JSON editor plus the matching CLI command. */
export function ScenarioSourceEditor({ filename, format, content, lineCount, dirty, invalid, onChange, detailsRef, textareaRef }: ScenarioSourceEditorProps) {
  const [copied, setCopied] = useState(false);
  async function copy() {
    try { await navigator.clipboard.writeText(cliCommand(filename)); setCopied(true); } catch { setCopied(false); }
  }
  const formatName = format.toUpperCase();
  const summary = [`${lineCount}줄`, ...(invalid ? ["오류 확인 필요"] : []), ...(dirty ? ["저장 안 됨"] : []), "CLI 명령"];
  return (
    <AdvancedOptions title={`원본 ${formatName} 직접 편집`} summary={summary} customized={dirty || invalid} detailsRef={detailsRef}>
      <div className="field"><label htmlFor="scenario-content">시나리오 내용 ({formatName})</label>
        <textarea ref={textareaRef} id="scenario-content" className="scenario-textarea" spellCheck={false} aria-invalid={invalid || undefined} value={content} onChange={e => onChange(e.target.value)} /></div>
      <p className="toss-hint"><Code2 size={14} aria-hidden /> 개발자용: 아래 명령으로 터미널에서 바로 실행할 수 있습니다.</p>
      <div className="cli-box"><code aria-label="CLI 명령">{cliCommand(filename)}</code><button type="button" onClick={() => void copy()}>{copied ? "복사됨" : "복사"}</button></div>
    </AdvancedOptions>
  );
}
