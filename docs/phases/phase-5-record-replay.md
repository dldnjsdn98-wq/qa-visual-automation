# PHASE 5 — Record & Replay

Status: **COMPLETED (Modularized `recording/` & Verified — 2026-11-30)**
Entry gate: PHASE 4 ACCEPTED.
Flow: Before screenshot → User input → After screenshot → Recording → Replay.

## Module Structure (see `docs/architecture/automation-module-architecture.md`)
- `agent/visual_automation/recording/recorder.py`: atomic `Before → Input → After` capture, `spool_root` isolation, `load_recording(..., verify_hashes=True)` SHA-256 integrity verification
- `agent/visual_automation/recording/replayer.py`: state-validated replay reusing Phase 4 `StateDetector` & bounded polling, pre-action fail on missing expected state (with `--allow-unlabeled-after` observe-only opt-in), failure screenshots & report persistence
- `agent/visual_automation/recording/draft_generator.py`: reviewable template crop candidates (`candidates.json`) and Phase 4-compatible `scenario_draft.json` generation
- CLI (`python -m agent record | replay | generate-draft`)

## 2026-11-30 Verification Summary (`AC-P5-01 ~ AC-P5-03`)
- `pytest tests/automation/` → **62 passed / 0 failed** (1.36s), including SHA-256 tamper rejection, strict vs `--allow-unlabeled-after` replay, `record` CLI spool-root guard, and unlabeled recording → draft → Phase 4 `ScenarioRunner` E2E
- `python -m agent record --help` → exit 0
- Live Android device ADB non-destructive smoke (`OPD2413`, `1904×3040`, temporary recordings deleted afterward): `record --action noop` → `generate-draft` (`scenario_draft.json`, `candidates.json`, 2 templates) → `replay` (`success=true`, `step_replayed`, `0.844s`) → **ALL PASS**

## Required acceptance
- **AC-P5-01 (PASS)**: Persist tap/swipe/keyevent, timestamp, before/after and detected states
- **AC-P5-02 (PASS)**: Replay validates state and records failures
- **AC-P5-03 (PASS)**: Generate reviewable transition/template candidates and scenario drafts

## Exit and evidence
Owner runs relevant automated and integration checks, records commands and artifacts in handoff,
and submits READY_FOR_REVIEW. Reviewer 08 independently returns ACCEPTED or CHANGES_REQUESTED.
PM updates .orchestration/ACCEPTANCE.yaml and task state. Every required criterion must PASS.


