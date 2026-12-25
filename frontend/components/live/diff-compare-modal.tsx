"use client";
import { useEffect, useId, useRef, useState, type KeyboardEvent as ReactKeyboardEvent, type MouseEvent } from "react";

/**
 * UI-UX-06: self-contained baseline ↔ current comparison dialog (pure CSS, zero extra deps).
 * Narrow props only — callers resolve artifact URLs; this module owns all comparison state.
 */
export type DiffCompareMode = "swipe" | "blink" | "heatmap";
export type DiffCompareZoom = 100 | 150 | 200;
export type DiffBlinkSide = "A" | "B";

export const DIFF_BLINK_INTERVAL_MS = 600;
export const DIFF_ZOOM_LEVELS: readonly DiffCompareZoom[] = [100, 150, 200];

export interface DiffCompareModalProps {
  /** Dialog heading, e.g. `Step #3: open_shop`. */
  title: string;
  baselineSrc: string;
  currentSrc: string;
  /** Optional full-screen diff heatmap; the `히트맵 (Diff)` tab renders only when provided. */
  diffSrc?: string | null;
  onClose: () => void;
  initialMode?: DiffCompareMode;
  blinkIntervalMs?: number;
}

/** `clip-path` for the overlaid current image: reveal the left `split`% (0..100, clamped). */
export function swipeClipPath(split: number): string {
  const clamped = Math.min(100, Math.max(0, Number.isFinite(split) ? split : 50));
  return `inset(0 ${100 - clamped}% 0 0)`;
}

const MODE_LABELS: Record<DiffCompareMode, string> = {
  swipe: "슬라이더 커튼 (Swipe)",
  blink: "플리커 (Blink A↔B)",
  heatmap: "히트맵 (Diff)",
};
const SIDE_LABELS: Record<DiffBlinkSide, string> = { A: "기준선 (A)", B: "현재 (B)" };

function prefersReducedMotion(): boolean {
  return typeof window !== "undefined" && typeof window.matchMedia === "function"
    ? window.matchMedia("(prefers-reduced-motion: reduce)").matches
    : false;
}

const FOCUSABLE_SELECTOR = 'button:not([disabled]):not([tabindex="-1"]), [href]:not([tabindex="-1"]), input:not([disabled]):not([tabindex="-1"]), select:not([disabled]):not([tabindex="-1"]), textarea:not([disabled]):not([tabindex="-1"]), [tabindex]:not([tabindex="-1"])';

export function DiffCompareModal({ title, baselineSrc, currentSrc, diffSrc, onClose, initialMode = "swipe", blinkIntervalMs = DIFF_BLINK_INTERVAL_MS }: DiffCompareModalProps) {
  const modes: DiffCompareMode[] = diffSrc ? ["swipe", "blink", "heatmap"] : ["swipe", "blink"];
  const [mode, setMode] = useState<DiffCompareMode>(modes.includes(initialMode) ? initialMode : "swipe");
  const [split, setSplit] = useState(50);
  const [side, setSide] = useState<DiffBlinkSide>("A");
  const [autoBlink, setAutoBlink] = useState(() => !prefersReducedMotion());
  const [zoom, setZoom] = useState<DiffCompareZoom>(100);
  const titleId = useId();
  const panelId = useId();
  const dialogRef = useRef<HTMLDivElement>(null);
  const closeRef = useRef<HTMLButtonElement>(null);
  const tabRefs = useRef<Array<HTMLButtonElement | null>>([]);
  const onCloseRef = useRef(onClose);
  useEffect(() => { onCloseRef.current = onClose; }, [onClose]);

  // The heatmap tab disappears when the diff image goes away: fall back to swipe instead of an empty viewport.
  useEffect(() => {
    if (!diffSrc && mode === "heatmap") setMode("swipe");
  }, [diffSrc, mode]);

  // Escape closes, Tab/Shift+Tab stays trapped inside the dialog, and focus returns to opener on unmount.
  useEffect(() => {
    const opener = typeof document !== "undefined" ? (document.activeElement as HTMLElement | null) : null;
    closeRef.current?.focus();
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        onCloseRef.current();
        return;
      }
      if (event.key === "Tab" && dialogRef.current) {
        const focusables = Array.from(dialogRef.current.querySelectorAll<HTMLElement>(FOCUSABLE_SELECTOR));
        if (focusables.length === 0) return;
        const first = focusables[0];
        const last = focusables[focusables.length - 1];
        const active = document.activeElement as HTMLElement | null;
        if (event.shiftKey) {
          if (!active || active === first || !dialogRef.current.contains(active)) {
            event.preventDefault();
            last.focus();
          }
        } else if (!active || active === last || !dialogRef.current.contains(active)) {
          event.preventDefault();
          first.focus();
        }
      }
    };
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("keydown", onKey);
      opener?.focus?.();
    };
  }, []);

  const handleTabKeyDown = (event: ReactKeyboardEvent<HTMLDivElement>) => {
    if (event.key !== "ArrowLeft" && event.key !== "ArrowRight" && event.key !== "Home" && event.key !== "End") return;
    event.preventDefault();
    const currentIdx = Math.max(0, modes.indexOf(mode));
    const nextIdx = event.key === "Home"
      ? 0
      : event.key === "End"
        ? modes.length - 1
        : (currentIdx + (event.key === "ArrowRight" ? 1 : -1) + modes.length) % modes.length;
    setMode(modes[nextIdx]);
    tabRefs.current[nextIdx]?.focus();
  };

  useEffect(() => {
    if (mode !== "blink" || !autoBlink) return;
    const timer = setInterval(() => setSide(current => (current === "A" ? "B" : "A")), Math.max(100, blinkIntervalMs));
    return () => clearInterval(timer);
  }, [mode, autoBlink, blinkIntervalMs]);

  const onBackdrop = (event: MouseEvent<HTMLDivElement>) => {
    if (event.target === event.currentTarget) onClose();
  };
  const manualToggle = () => {
    setAutoBlink(false);
    setSide(current => (current === "A" ? "B" : "A"));
  };

  return (
    <div className="diff-modal-backdrop" data-testid="diff-modal-backdrop" onClick={onBackdrop}>
      <div ref={dialogRef} className="diff-modal" role="dialog" aria-modal="true" aria-labelledby={titleId}>
        <header className="diff-modal-head">
          <h2 id={titleId}>{title}</h2>
          <button ref={closeRef} type="button" className="diff-modal-close" onClick={onClose} aria-label="비교 창 닫기">
            ✕
          </button>
        </header>

        <div className="diff-modal-toolbar">
          <div role="tablist" aria-label="비교 방식" onKeyDown={handleTabKeyDown}>
            {modes.map((m, idx) => (
              <button
                key={m}
                ref={el => { tabRefs.current[idx] = el; }}
                type="button"
                role="tab"
                tabIndex={mode === m ? 0 : -1}
                aria-selected={mode === m}
                aria-controls={panelId}
                onClick={() => setMode(m)}
              >
                {MODE_LABELS[m]}
              </button>
            ))}
          </div>
          <div className="diff-modal-zoom" role="group" aria-label="확대 배율">
            {DIFF_ZOOM_LEVELS.map(level => (
              <button key={level} type="button" aria-pressed={zoom === level} onClick={() => setZoom(level)}>
                {level}%
              </button>
            ))}
          </div>
        </div>

        {mode === "swipe" && (
          <div className="diff-modal-controls">
            <label>
              커튼 위치 {split}%
              <input type="range" min={0} max={100} step={1} value={split} aria-label="슬라이더 커튼 위치" onChange={event => setSplit(Number(event.target.value))} />
            </label>
            <small>왼쪽: 현재 (B) · 오른쪽: 기준선 (A)</small>
          </div>
        )}
        {mode === "blink" && (
          <div className="diff-modal-controls">
            <button type="button" aria-pressed={autoBlink} onClick={() => setAutoBlink(value => !value)}>
              {autoBlink ? "⏸ 자동 깜빡임 정지" : "▶ 자동 깜빡임 시작"}
            </button>
            <button type="button" onClick={manualToggle}>
              A↔B 수동 전환
            </button>
            <span className={`diff-blink-badge diff-blink-${side.toLowerCase()}`} role="status" aria-live={autoBlink ? "off" : "polite"}>
              {SIDE_LABELS[side]}
            </span>
          </div>
        )}

        <div id={panelId} role="tabpanel" aria-label={MODE_LABELS[mode]} className="diff-modal-viewport">
          <div className="diff-modal-canvas" style={{ width: `${zoom}%` }} data-zoom={zoom}>
            {mode === "swipe" && (
              <div className="diff-swipe-stage">
                <img src={baselineSrc} alt="기준선 (A)" draggable={false} />
                <img className="diff-swipe-current" src={currentSrc} alt="현재 (B)" draggable={false} style={{ clipPath: swipeClipPath(split) }} />
                <span className="diff-swipe-divider" aria-hidden="true" style={{ left: `${split}%` }} />
              </div>
            )}
            {mode === "blink" && (
              <img src={side === "A" ? baselineSrc : currentSrc} alt={SIDE_LABELS[side]} data-side={side} draggable={false} />
            )}
            {mode === "heatmap" && diffSrc && <img src={diffSrc} alt="차이 히트맵" draggable={false} />}
          </div>
        </div>
      </div>
    </div>
  );
}
