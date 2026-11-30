# PHASE 1 — Web Review System

Status: **ACCEPTED (2026-09-13)** — See [PHASE-1-acceptance-01.md](../../.orchestration/handoffs/PHASE-1-acceptance-01.md) and `.orchestration/ACCEPTANCE.yaml`.
Entry gate: ARCH-001 ACCEPTED before Backend/Frontend implementation.
Flow: Project → Build → Locale → Category → Situation → String → Manual Screenshot → Detail → Expected Strings.

## Required acceptance
- **AC-WEB-01 (PASS)**: Project CRUD
- **AC-WEB-02 (PASS)**: Build CRUD
- **AC-WEB-03 (PASS)**: Locale management
- **AC-WEB-04 (PASS)**: Category management
- **AC-WEB-05 (PASS)**: Situation management
- **AC-WEB-06 (PASS)**: String ID based multilingual string management
- **AC-WEB-07 (PASS)**: Manual screenshot upload
- **AC-WEB-08 (PASS)**: Screenshot metadata
- **AC-WEB-09 (PASS)**: Expected Strings display
- **AC-WEB-10 (PASS)**: Project / Build / Locale / Situation filters
- **AC-WEB-11 (PASS)**: Fresh database migrations reproduce domain schema
- **AC-WEB-12 (PASS)**: Backend tests PASS
- **AC-WEB-13 (PASS)**: Frontend build and behavior tests PASS

## Exit and evidence
Owner runs relevant automated and integration checks, records commands and artifacts in handoff,
and submits READY_FOR_REVIEW. Reviewer 08 independently returns ACCEPTED or CHANGES_REQUESTED.
PM updates .orchestration/ACCEPTANCE.yaml and task state. Every required criterion must PASS.
OCR and game automation are explicitly excluded from Phase 1.

