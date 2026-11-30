# PHASE 6 — State Graph

Status: **COMPLETED (Modularized `graph/` & Verified — 2026-11-30)**
Entry gate: PHASE 5 ACCEPTED.
Flow: from_state / to_state / action / cost → Graph → Path Search → Transition sequence → goto_state.

## Module Structure (see `docs/architecture/automation-module-architecture.md`)
- `agent/visual_automation/graph/state_graph.py`: cost-validated directed `StateGraph` (negative/`NaN`/`inf`/`bool` rejected), Dijkstra shortest path with deterministic tie-breaking, `UnknownStateError`/`UnreachableStateError`, JSON/YAML & Phase 5 `from_candidates_json` loaders
- `agent/visual_automation/graph/navigator.py`: `StateNavigator.goto_state(...)` validating actual state after each transition via Phase 4 `StateDetector` + bounded polling, bounded recovery (`max_recovery_attempts`, `max_total_transitions`, optional fallback keyevent), atomic diagnostic PNG+JSON reports with consistent `report_path` in `debug_dir` outside `spool_root`
- CLI (`python -m agent goto-state [<graph.json|yaml> | --candidates <candidates.json>] --scenario ... --target ...`)

## 2026-11-30 Verification Summary (`AC-P6-01 ~ AC-P6-03`)
- `pytest tests/automation/` → **66 passed / 0 failed** (1.60s), including Dijkstra cost search, unreachable errors, unexpected/uncertain bounded recovery, non-null on-disk `report_path` verification, and Phase 5 `ActionRecorder` → `candidates.json` → `StateGraph` → `StateNavigator.goto_state` + CLI `--candidates` E2E
- `python -m agent goto-state --help` → exit 0
- Live Android device ADB non-destructive smoke (`OPD2413`, `1904×3040`, temporary debug output deleted afterward): `goto-state` (`success=true`, `target_reached`, `0.407s`, report written) → **PASS**

## Required acceptance
- **AC-P6-01 (PASS)**: Cost-aware path search and unreachable targets tested
- **AC-P6-02 (PASS)**: Navigation validates actual state after each transition
- **AC-P6-03 (PASS)**: Unexpected state and bounded recovery produce diagnostic artifacts

## Exit and evidence
Owner runs relevant automated and integration checks, records commands and artifacts in handoff,
and submits READY_FOR_REVIEW. Reviewer 08 independently returns ACCEPTED or CHANGES_REQUESTED.
PM updates .orchestration/ACCEPTANCE.yaml and task state. Every required criterion must PASS.


