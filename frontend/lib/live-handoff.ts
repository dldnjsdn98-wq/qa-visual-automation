/** 시나리오 페이지 → 라이브 QA 1회성 전달: 이동 직후 같은 프로젝트 범위에서 해당 시나리오를 미리 선택합니다. */
export const LIVE_PRESELECT_SCENARIO_KEY = "qa_visual_live_preselect_scenario";
export const LIVE_PRESELECT_TTL_MS = 5 * 60 * 1000;

export interface LivePreselectPayload {
  filename: string;
  slug: string;
  savedAt: number;
}

/** Best effort: without session storage Live QA simply opens with its default selection. */
export function rememberLivePreselect(filename: string, slug = "", now = Date.now()): void {
  try {
    const payload: LivePreselectPayload = { filename, slug, savedAt: now };
    window.sessionStorage.setItem(LIVE_PRESELECT_SCENARIO_KEY, JSON.stringify(payload));
  } catch { /* storage unavailable */ }
}

/**
 * Consumes a one-shot handoff for the matching project `slug`.
 * Always removes the key once inspected (including unmatched filenames, mismatched slugs,
 * malformed payloads, or expired entries) so stale handoffs can never hijack a later reload.
 */
export function takeLivePreselect(available: readonly string[], slug = "", now = Date.now()): string | null {
  try {
    const raw = window.sessionStorage.getItem(LIVE_PRESELECT_SCENARIO_KEY);
    if (!raw) return null;
    window.sessionStorage.removeItem(LIVE_PRESELECT_SCENARIO_KEY);
    const parsed: unknown = JSON.parse(raw);
    if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) return null;
    const { filename, slug: targetSlug, savedAt } = parsed as Partial<LivePreselectPayload>;
    if (typeof filename !== "string" || !filename || typeof targetSlug !== "string" || typeof savedAt !== "number") return null;
    if (now - savedAt > LIVE_PRESELECT_TTL_MS || savedAt - now > LIVE_PRESELECT_TTL_MS) return null;
    if (targetSlug !== slug) return null;
    return available.includes(filename) ? filename : null;
  } catch {
    try { window.sessionStorage.removeItem(LIVE_PRESELECT_SCENARIO_KEY); } catch { /* ignore */ }
    return null;
  }
}
