---
name: frontend-design
description: Guidance for distinctive, intentional visual design when building new UI or reshaping an existing one. Helps with aesthetic direction, typography, palette tokens, copywriting, and making choices that don't read as templated AI defaults. (Anthropic official skill, Apache-2.0)
license: Apache-2.0
metadata:
  source: https://github.com/anthropics/skills/tree/main/skills/frontend-design
---

# Frontend Design

Adapted with attribution from Anthropic's official `frontend-design` skill (Apache-2.0, see `LICENSE.txt`).

## 1. Ground Designs in the Real Subject Matter
- Identify the product, user, and primary job-to-be-done before styling (e.g., for QA Visual Automation: fast visual diff scanning, clear PASS/REVIEW/FAIL hierarchy, distraction-free live device canvas).
- Build with real domain content and labels throughout—never generic placeholder fluff.

## 2. Two-Pass Design Process
1. **Pass 1 — Compact Design Plan**:
   - **Color**: 4–6 named hex tokens with clear semantic roles (canvas, surface, text, border, primary accent, semantic status).
   - **Typography**: 1–2 intentional font families with clear hierarchy, weights, and readable line lengths (<80 chars for prose). Avoid ALL-CAPS eyebrow spam, decorative `01/02/03` numbering on non-sequential grids, and single-word accent gimmicks.
   - **Layout**: Purposeful layout structure (ASCII wireframe or prose alignment plan) prioritizing primary workflow over uniform card grids.
   - **Motion**: Reserve motion for responsive user feedback (expand, confirm, state change); respect `prefers-reduced-motion`; avoid generic fade-slide-up on every section.
2. **Pass 2 — Critique Against Clichés**:
   - Check whether any element feels like a generic SaaS/AI template (uniform rounded cards with identical drop shadows, decorative gradients, redundant labels). Cut one unnecessary element before coding.

## 3. Quality Floor & Interface Copy
- Build responsive layouts, visible keyboard focus rings, accessible color contrast, and clear CSS selector specificity without conflicting overrides.
- **UX Copy**:
  - Use plain, end-user language (what the user accomplishes, not internal implementation jargon).
  - Active voice and consistent verb pairs (`저장` -> `저장됨`, `복사` -> `복사 완료`).
  - Treat empty states and error states as concrete next steps ("무엇이 잘못되었는지 + 어떻게 해결할지"), never vague apologies.
