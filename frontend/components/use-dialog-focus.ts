"use client";
import { useEffect, useRef, type RefObject } from "react";

const FOCUSABLE_SELECTOR = ["button", "[href]", "input", "select", "textarea", "[tabindex]"].map(s => `${s}:not([disabled]):not([tabindex="-1"])`).join(", ");

/** Modal keyboard behaviour: focus moves in on open, Tab stays inside, Escape closes, focus returns to the opener. */
export function useDialogFocus(dialogRef: RefObject<HTMLElement | null>, initialFocusRef: RefObject<HTMLElement | null>, onClose: () => void): void {
  const onCloseRef = useRef(onClose);
  useEffect(() => { onCloseRef.current = onClose; }, [onClose]);
  useEffect(() => {
    const opener = document.activeElement as HTMLElement | null;
    initialFocusRef.current?.focus();
    const onKey = (event: KeyboardEvent) => {
      if (event.isComposing) return; // Escape/Tab first belong to the Korean IME
      if (event.key === "Escape") { onCloseRef.current(); return; }
      const dialog = dialogRef.current;
      if (event.key !== "Tab" || !dialog) return;
      const items = Array.from(dialog.querySelectorAll<HTMLElement>(FOCUSABLE_SELECTOR));
      if (items.length === 0) return;
      const active = document.activeElement as HTMLElement | null;
      const edge = event.shiftKey ? items[0] : items[items.length - 1];
      if (active && active !== edge && dialog.contains(active)) return;
      event.preventDefault();
      (event.shiftKey ? items[items.length - 1] : items[0]).focus();
    };
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("keydown", onKey);
      opener?.focus?.();
    };
  }, [dialogRef, initialFocusRef]);
}
