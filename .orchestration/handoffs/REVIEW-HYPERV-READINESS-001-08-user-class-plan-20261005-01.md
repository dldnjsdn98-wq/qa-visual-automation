# Handoff — REVIEW-HYPERV-READINESS-001 / user-class-probe-plan-01

- Task / owner: existing REVIEW-HYPERV-READINESS-001; independent08 Reviewer; next PM01 (`01a06f36-8c18-7e01-8783-34f726415b9b`) for candidate-owner correction coordination. Root `C:/Dev/qa-visual-automation`.
- Status / activation evidence: **CHANGES_REQUESTED / NOT_EXECUTABLE**. One P2 required finding R08-USERCLASS-001 OPEN. Activation `.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-user-class-plan-activation-20261005-01.md`, SHA256 `3dc5cf353652397f22cb720731dd24f6a983f8183fc05d506b265771cab1aa73` /2682 bytes.
- Frozen manifest `.orchestration/reports/PM-hyperv-user-class-plan-inputs-20261005-01.json`: SHA256 `ad5f216d5ab111c44061a7c8f46b8384d1007c2c10ca783a070112f4dae78892` /2025. Nine named inputs54533, packet56558<=1MiB; reviewer all9 pins/size/root/plain-file/ancestor no-link PASS (`7dd6d4`). Sequential checks are not atomic/continuous tamper proof.
- Changed files: only NEW `.orchestration/reports/REVIEW-HYPERV-READINESS-001-08-user-class-plan-20261005-01.md` and this corresponding08 handoff. No owner/candidate/PM/YAML/DECISIONS/user/history edits.
- Report pin: SHA256 `b8a09788679e63682f4baf48d7500226bfd1e10b0ab7bdde13f79aec9ed3292d`, **15389 UTF8 bytes**. Complete readback/hash/strict UTF8 PASS (`0f7e4b`). This handoff hash/size and final pair<=24576 byte accounting are returned externally after publication, avoiding a self-hash cycle.
- Candidate pin `.orchestration/reports/PM-hyperv-user-class-probe-20261005-01/probe-user-context.ps1`: `15dffb50205ef9e3092772514ebb8076d78db9a9ea17af71c59cf3fd4a71273e` /10692. PREPARATION `74f3db9b57aeea77dc7cda1628667b6de7ddf338f65495f36ee44445d81046d5` /9642. Full packet pins in report.
- Contract changes: none adopted. Exact new identity `PM-USER-CLASS-METADATA-20261005/one` remains no-execution pending correction/review/PM activation. Historical native-result acceptance and old CONSUMED_NO_RESET_NO_RETRY preserved.
- Branch / commit: null/null. Difficulty high; requested `gpt-6.1-sol/high`; actual unverified. No support dispatch or new Task/chat.

## Required correction

**R08-USERCLASS-001 / P2:** source182 unqualified Get-CimClass,95 ConvertTo-Json,6/241 Write-Output in PREPARATION18-32 ordinary already-open console. Command aliases/functions can shadow intended built-ins; ambient PSDefaultParameterValues can inject ComputerName/CimSession and redirect the intended local class read. One textual query intent does not bind the exact local command/output contract. No actual shadowing/default configuration was queried or claimed.

Request candidate-local exact built-in command binding (e.g. module-qualified cmdlets), plus exclusion/fail-closed handling of inherited default-parameter injection without global profile/settings mutation or extra resolver/host/token/CIM query. Module qualification alone is insufficient for defaults. Document trusted ordinary built-in module assumptions and residual non-adversarial scope; re-pin corrected source/PREPARATION for narrow STATIC re-review. Do not execute/parsetest the candidate or repair permission/security to close this finding. Reviewer08 did not implement the correction.

## Actual checks / NOT_RUN

43a6ec root/instructions/full activation+manifest read exit0. 7dd6d4 all9 named pins/no-link/accounting PASS and full candidate/PREPARATION/authority/decision/state-result saved-text read. ba15ae diagnosis read/context search exit0 but output TRUNCATED;9229c6 source line anchors/context search exit0 also TRUNCATED, not full state/history validation. Candidate text had already been fully read. 98cee8 bounded exact new-context rows from each YAML show INDEPENDENT_REVIEW_IN_PROGRESS/null verdict/executable/blocked execution/newlaunch0/reservation NOT_CREATED; own NEW pair absence+ancestor no-link PASS/template read. Publication only apply_patch plus own readback/hash/strict UTF8/output no-link/byte checks.

Static assessment: reservation CreateNew/no-share before token/CIM; account mismatch/admin-role-enabled reject without CIM; IsInRole is not TokenElevation; one query intent, actual token/CIM counts null/provider UNKNOWN; selected boolean/error fields clipped and HResult not relabeled WMI code; one <=8192-byte evidence CreateNew/no overwrite. Reservation35 bytes, source+PREPARATION20334 within authored cap. Full report preserves partial-write/encoding/disposal/cancel/ancestor-race limitations. These are source assessments, not syntax/runtime qualification.

NOT_RUN: any candidate invocation including default, PS/JS source parser/import/evaluator, pytest/492 rerun, new host/token/CIM/service/VM/network/runtime/resolver probes, old native/completed-review reexecution, latch/grant creation/reset/retry, elevation/alternate runtime/permission bypass/ACL/security/settings changes, fixture/copy/build/export/delete, Commit/Push/deploy. Exact STATIC activation prohibits them; no user execution before final reviewed/adopted procedure.

## Acceptance / blockers / next action

No EXECUTABLE human-only scope issued for current candidate. Required shell boundary correction/review is the blocker. 30seconds remains manual Ctrl+C request target, not guaranteed stop/resource bound. No power-loss/transaction/atomic-ancestor/adversarial protection or provider/native-entry assurance claimed. Missing/partial receipt is UNKNOWN, consumed reservation never reset/retried.

FullQ0 NO_GO/12AC NOT_RUN/PROOF BLOCKED/Phase1-2 ACCEPTED/Phase3 IN_PROGRESS unchanged. Historical native-result ERROR/EVIDENCE_INCOMPLETE/ACCEPTED record-only and old consumed grant remain unchanged. PM01 coordinates owner correction then independent re-review; do not activate human -Run or agent/native fallback from this handoff. Delivery is not PM adoption, correction completion or execution authority.
