# CR-DESKTOP-001 — support B gate map (planning only)

2026-10-06; root C:/Dev/qa-visual-automation; live AGENTS.md. Difficulty medium (contract/acceptance risk); requested gpt-6.1-sol/medium; actual unverified. Assignment supplies verified human instruction 01a10ca7-20f9-75d3-9ad3-5df50780f9ee: AFTER Phase3 completion, first OCR program, then additions. Scope B only; no parent authority audit or support A feature/role/file mapping.

Anchors: A=.orchestration/ACCEPTANCE.yaml; T=.orchestration/TASKS.yaml; S=.orchestration/PROJECT_STATE.yaml; C=docs/architecture/desktop-local-contract-r3.md; H=.orchestration/handoffs/CR-DESKTOP-001-contract-disposition-09.md. Numbers are observed lines.

## Product priority and acceptance

OCR-first changes sequencing, not qualification/review/trust/data/compatibility. Phase4-6 features are not initial OCR dependencies: AUTO-001, RECORD-001, GRAPH-001 TODO (T:1358,1376,1393); phases NOT_STARTED (A:355,379,398). INTEGRATION-001 TODO (T:1410) retains full prior-phase rule (T:31); OCR cut is not Phase7 acceptance. No invented deadline/performance target.

All 12 required product AC remain NOT_RUN with empty evidence:

| IDs / anchor | Required result |
|---|---|
| AC-P3-01 A:309 | Actual multilingual text, boxes, confidence |
| AC-P3-02 A:314 | Exact/normalized/fuzzy multilingual fixtures |
| AC-P3-03 A:319 | Existing >=95 PASS; >=85,<95 REVIEW; <85 FAIL |
| AC-P3-04 A:324 | Repeatable Web result evidence |
| AC-DESKTOP-01 A:549 | Installed launch without external browser; approved workflow/platform |
| AC-DESKTOP-02 A:555 | CI-eligible immutable commit/version and verified signed release |
| AC-DESKTOP-03 A:561 | Bounded update check; existing version works offline/on failure |
| AC-DESKTOP-04 A:567 | Safe resumed download; invalid/tampered/downgrade rejection |
| AC-DESKTOP-05 A:573 | Safe replacement/restart and known-good rollback |
| AC-DESKTOP-06 A:579 | DB compatibility and owned backup/recovery; no reset |
| AC-DESKTOP-07 A:585 | Settings/originals/metadata/queue preserved |
| AC-DESKTOP-08 A:591 | Safe job checkpoints, recovery/idempotency, multi-instance conflicts |

Phase3 is IN_PROGRESS, review_result null (A:305-307). Gate: actual pinned runtime/model and native containment qualification on BOTH Windows/Linux, qualified shared production admission, matching affected Web rerun, all four AC PASS, independent REVIEW-OCR-001 ACCEPTED with required findings closed, THEN explicit PM phase ACCEPTED. A:348-354 retains OPEN P3-RUNTIME-001; S:129-133 names actual completion blockers. Windows-first shell is not an OCR Linux waiver (C:10,304). Owner qualification or accepted OCR contracts alone cannot meet this gate (A:339,348).

Existing Phase3 chain: OCR-001 READY_FOR_REVIEW (T:1277); BACKEND-OCR-001 BLOCKED (:1667); FRONTEND-OCR-001 READY_FOR_REVIEW (:2302); FRONTEND-OCR-VERIFY-001 BLOCKED (:2404); REVIEW-OCR-001 BLOCKED (:2366). Actual Web entry requires matching owner submissions, qualified AVAILABLE profile and PM activation, without a circular prior independent acceptance requirement (T:2415-2421). Final review requires real OCR, durable recovery and actual Web evidence (T:2386-2387). No resume is issued here.

## Desktop gate chain and exact boundaries

1. Reuse completed designs. ARCH-DESKTOP-001 / REVIEW-ARCH-DESKTOP-001 DONE/planning only (T:2550,2697). CONTRACT-DESKTOP-LOCAL-001, FEAS-DESKTOP-SHELL-001, FEAS-DESKTOP-OCR-PACKAGE-001, CONTRACT-DESKTOP-QUEUE-001 DONE/design inputs only (:2725,2751,2777,2803). ARCH-DESKTOP-CONTRACT-001 / REVIEW-DESKTOP-CONTRACT-001 DONE/exact r3 DESIGN ONLY (:2829,2893; H:7-17).
2. PROOF-DESKTOP-EXPORT-001 / REVIEW-DESKTOP-EXPORT-001 BLOCKED (T:2961,2992). Require isolated physical copy, installed pinned tools, no shared writable links/fetch, exact proof, independent08 and PM disposition (H:29-41). Export is not embedded security proof. PLAN/REVIEW-DESKTOP-DEPENDENCY-COPY-001 DONE/blocked plan only (:3006,3068); candidate NO-GO/no copy approval (:3011-3015). ARCH/REVIEW-DESKTOP-PROOF-ISOLATION-001 DONE/design and capability gates only (:3126,3171); junction UNADOPTED (:3135).
3. PREP-DESKTOP-ISOLATION-CAPABILITY-001 READY_FOR_REVIEW (T:3201); PREP-DESKTOP-ISOLATION-MANIFEST-001 DONE (:3285). REVIEW-DESKTOP-ISOLATION-PREPARATION-001 IN_PROGRESS, management-implementation-20261005-01 (:3375-3380); historical r2 ACCEPTED is static preparation only (:3381-3383). S:3260 q0_management_preparation_20261005: current_stage INDEPENDENT_STATIC_SOURCE_REVIEW_IN_PROGRESS; current_implementation_gate CLOSED_BEHAVIOR_NOT_RUN requires new03 source/same-code fake evidence + independent08 ACCEPTED + PM adoption. Contract-only gate execution_authorized false; external user fake gate NOT_READY/user_run_authorized false. Current08 unchanged; no real N2/N3 question.
4. Native/install/compatibility require actual ownership/containment (C:55), TLS identity (:78), payload/profile/packaged entrypoint and both-OS qualification (:296-304). Frozen entrypoint NOT_READY (:302). Staged proposals (:330-346) are not execution permission/AC PASS; concrete owner/environment/fixture gates remain (H:45).

## Required scoped delta before first-cut changes

Updater is assumed: C:29 “First-cut automatic updates”; C:222-284 lifecycle; A:555-595 acceptance. No silent removal or full-CR acceptance.

Before first-cut contract/dependency changes: exact scoped02 delta against accepted r3 and affected AC/tasks -> independent08 review -> PM exact adoption. No dispatch here. Define retained startup/exit/recovery, disabled/deferred updater actions/states, initial provisioning/provenance/compatibility, evidence reuse, initial-cut versus full-CR acceptance. Preserve AC status/history; deferred updater AC are not PASS or deleted. No invented task IDs. Later update delivery retains release/revalidation/replacement/rollback gates. Full updater and Phase4-6 features are later increments, not initial OCR dependencies.

Unwaived: root/epoch/owned children/safe EXIT (C:53-59,259); finite IPC without renderer secrets/SQL/arbitrary execution (:18-27,61-110); authenticated payload/service identity (:38-43,78,226); QA data outside releases/telemetry (:12). Preserve settings/originals/DB/spool/UI intents; no reset/rebind/stale restore (:49,80,88,294,306). Separate initial provisioning, never treat existing roots as empty (:14). Delta separates initial trust from deferred TUF; no unsigned/ambient payload or forced update. Later updates retain exact PG/schema/queue/profile compatibility and no rollback after WRITE_ENABLE_INTENT (:14,265,298-306).

Verification: text/selected-field reads only; oversized outputs truncated, relevant anchors recovered by bounded reads. Tests/import/source execution/runtime/queries/build/installer/security/Git/messages/agents NOT_RUN. Only this report written. Remaining: Phase3 actual qualification/review/PM acceptance, current08 verdict, export/native readiness, scoped02/08/PM delta. No stages/designs/shared state changed.
