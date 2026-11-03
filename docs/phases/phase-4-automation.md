# PHASE 4 — Game Visual Automation

Status: Planned / Not Implemented Yet.
Entry gate: PHASE 3 ACCEPTED.
Flow: Device → Screenshot → Anchors → State → Transition → Action → Screenshot → Validation.

## Source-available game extension requirement (2026-10-31)
User request relayed by coordination thread 01a0d49d-f040-7e93-954c-25fcebdae0a8:
“나중에 자동캡쳐 페이즈 구현할때 소스코드 있는 게임으로 확장 가능하게도 부탁행”.

At the existing AUTO-001 design entry, Architect 02 and owner 07 must separate
game-specific connection adapters from shared screenshot capture, scenario/state
processing, validation, and checkpoint delivery through the existing uploader.
Design the boundary so a source-available game can optionally supply an adapter
without duplicating that shared processing. Review adapter capabilities, failure
handling, metadata compatibility, and the unchanged default black-box path with 08.

This records a future design requirement, not a new implementation task or entry
activation. The current black-box default, API contracts, file ownership, Phase 3
entry gate, and AC-P4-01–04 remain unchanged. Source availability does not authorize
engine internals, code injection, game modifications, or any particular engine or
device. Any optional integration beyond the allowed black-box boundary needs an
explicitly scoped proposal and applicable approval before implementation.

Current source/dependency preparation requires no additional connected device.
Before actual capture/input validation, the owner must identify the exact target
PC/device, connection method, and required user setup from the selected test scope.
No current device-specific qualification or successful connection is claimed.

## Required acceptance
- AC-P4-01: ADB screenshot and allowed inputs only; no game internals
- AC-P4-02: Required / optional / forbidden anchors and uncertain states handled
- AC-P4-03: Bounded polling validates next state; fixed sleep is not core control
- AC-P4-04: Checkpoint files enter captures/pending and existing uploader handles delivery

## Exit and evidence
Owner runs relevant automated and integration checks, records commands and artifacts in handoff,
and submits READY_FOR_REVIEW. Reviewer 08 independently returns ACCEPTED or CHANGES_REQUESTED.
PM updates .orchestration/ACCEPTANCE.yaml and task state. Every required criterion must PASS.


