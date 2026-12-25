/** 스텝 동작의 쉬운 한국어 이름. 스토리보드 카드와 스텝 편집 시트가 공유합니다. */
import type { ScenarioActionKind, ScenarioActionModel } from "./scenario-document";

export const ACTION_KIND_OPTIONS: ReadonlyArray<{ kind: ScenarioActionKind; label: string }> = [
  { kind: "tap", label: "화면 누르기" },
  { kind: "swipe", label: "밀기" },
  { kind: "keyevent", label: "키 입력" },
  { kind: "text", label: "글자 입력" },
  { kind: "noop", label: "잠시 대기" },
];

export const KEY_PRESETS: ReadonlyArray<{ keycode: string; label: string }> = [
  { keycode: "BACK", label: "뒤로가기" },
  { keycode: "HOME", label: "홈으로" },
  { keycode: "ENTER", label: "엔터" },
];

/** Chip text for a step card, e.g. `화면 누르기`, or `뒤로가기` for the BACK key. */
export function actionChipLabel(action: ScenarioActionModel): string {
  if (action.kind === "keyevent") {
    const keycode = action.keycode.toUpperCase().replace(/^KEYCODE_/, "");
    return KEY_PRESETS.find(key => key.keycode === keycode)?.label ?? "키 입력";
  }
  return ACTION_KIND_OPTIONS.find(option => option.kind === action.kind)?.label ?? "동작 확인 필요";
}
