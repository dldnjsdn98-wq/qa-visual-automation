---
name: react-composition-nextjs
description: React 19 and Next.js App Router composition, component decomposition, and performance guidelines. Use when refactoring large UI modules (like live-manager.tsx), building new workspace views, or optimizing client data fetching and re-renders. Adapted from vercel-labs/agent-skills (MIT).
license: MIT
metadata:
  source: https://github.com/vercel-labs/agent-skills
  adapted_for: qa-visual-automation
---

# React Composition & Next.js Best Practices

Adapted from Vercel's `composition-patterns` and `react-best-practices` (MIT) for `frontend/` (Next.js 16 + React 19 + Vitest).

## 1. Component Architecture & Refactoring (High Priority)
- **Decompose monoliths by domain responsibility**: Keep each component focused on one concern (e.g., split `live-manager.tsx` into `live/helpers.ts`, `live/device-panel.tsx`, `live/roi-canvas.tsx`, `live/diff-report.tsx`, `live/project-profile-bar.tsx`).
- **Avoid boolean prop proliferation**: Instead of adding flags like `isProjectScoped`, `isIosMode`, `isCompact`, prefer explicit variant components or composable `children` slots.
- **Lift shared state cleanly**: Keep state ownership in one parent/context provider (`state`, `actions`, `meta`) and pass narrow callbacks/data down so sibling panels stay decoupled and easy to unit test in Vitest.
- **Never define components inside components**: Defining child components inside a render body remounts DOM/state on every render.

## 2. Eliminating Async Waterfalls & Safe Data Fetching
- **Parallelize independent requests**: Use `Promise.all()` when fetching independent endpoints (e.g., devices + scenarios + project profile) instead of awaiting sequentially.
- **Cancel stale requests cleanly**: Always pass `AbortController.signal` to `api.*` inside `useEffect` and ignore aborted/superseded responses (critical for polling and rapid project switching).
- **Release object URLs**: Any `URL.createObjectURL(...)` preview must be revoked on replacement, clear, and unmount.

## 3. Re-Render & Rendering Hygiene
- **Derive state during render, not in `useEffect`**: Compute filtered lists, badge labels, and summaries inline or with `useMemo` only when expensive — avoid syncing derived state via `useEffect` + `setState`.
- **Use primitive effect dependencies**: Depend on `projectSlug` or `serial` rather than freshly constructed objects/arrays.
- **Use refs for transient high-frequency values**: Keep drag-box mouse coordinates or live-frame timers in refs/local state isolated to the canvas component so dragging an ROI does not re-render the entire report table.
- **Functional state updates**: Use `setItems(prev => ...)` for callbacks to avoid stale closures.
- **Ternary over `&&` for numbers**: Prefer `count > 0 ? <Badge /> : null` over `count && <Badge />` to avoid rendering `0`.

## 4. Next.js Standalone & Bundle Discipline
- **Direct imports over heavy barrels**: Import concrete modules (`./live/device-panel`) to keep builds fast and standalone traces small.
- **Keep `output: "standalone"` clean**: Avoid dynamic filesystem paths that pull unintended repo directories into `.next/standalone`.
- **React 19 patterns**: Pass `ref` directly as a prop (no `forwardRef` boilerplate).
