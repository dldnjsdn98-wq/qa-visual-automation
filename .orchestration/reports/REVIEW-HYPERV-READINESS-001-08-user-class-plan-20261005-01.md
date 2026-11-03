# REVIEW-HYPERV-READINESS-001 — user-class-probe-plan-01

## Decision

**CHANGES_REQUESTED / NOT_EXECUTABLE** for the exact pinned candidate. One required P2 finding: R08-USERCLASS-001, ambient PowerShell command/default-parameter binding. No user execution is activated by this report.

Owner: independent08 Senior Reviewer; root `C:/Dev/qa-visual-automation`. Difficulty high: irreversible one-shot admission, execution-context boundary and incomplete/error publication. Requested `gpt-6.1-sol/high`; actual `unverified`. Branch/commit null/null. No new task/chat or support assignment. The finite plan can be reviewed directly; no disjoint question required duplicate support.

This is a NEW STATIC execution-plan review, not repeated native execution, prior492 tests or native-result requalification. Historical ERROR/EVIDENCE_INCOMPLETE record acceptance, old `HYPERV-READINESS-001/r3/one` grant **CONSUMED_NO_RESET_NO_RETRY**, readiness NOT_ESTABLISHED and future execution NOT_AUTHORIZED_GRANT_EXHAUSTED remain history. A separately approved human-only identity is not permission for an agent-context retry.

## Activation, authority and input integrity

Activation `.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-user-class-plan-activation-20261005-01.md`: SHA256 `3dc5cf353652397f22cb720731dd24f6a983f8183fc05d506b265771cab1aa73`, 2682 bytes.

Frozen manifest `.orchestration/reports/PM-hyperv-user-class-plan-inputs-20261005-01.json`: SHA256 `ad5f216d5ab111c44061a7c8f46b8384d1007c2c10ca783a070112f4dae78892`, 2025 bytes. Nine named inputs total54533; packet56558 <=1MiB. Exact file SHA256/size/root containment/plain-file and all ancestor no-link checks **PASS**, receipt `7dd6d4`. Sequential checks are not atomic traversal or continuous tamper/race proof.

| Named input relative to root | SHA256 | Bytes |
| --- | --- | ---: |
| `AGENTS.md` | `622d7b46d2f59b53205c11ce9261657f37e9651fbab2e6e57ce28f147e01eb2e` | 9012 |
| `docs/prompts/08_reviewer.md` | `28384182d4a24d51f09bc4b62809bdfae68889e9efd21c72b520abd72caab951` | 2740 |
| `.orchestration/reports/PM-hyperv-user-class-probe-20261005-01/probe-user-context.ps1` | `15dffb50205ef9e3092772514ebb8076d78db9a9ea17af71c59cf3fd4a71273e` | 10692 |
| Same candidate directory / `PREPARATION.md` | `74f3db9b57aeea77dc7cda1628667b6de7ddf338f65495f36ee44445d81046d5` | 9642 |
| `.orchestration/reports/PM-hyperv-user-class-probe-authority-20261005-01.json` | `f083c1d44f930416c350ab39a5a758b249997dfcc6d8f912dd34c83b465878f1` | 1575 |
| `.orchestration/handoffs/PM-hyperv-user-class-probe-decision-20261005-01.md` | `3988e0e8d55f970a9be12b01900bfb4ef7980f86a8feee8355064a4d79bf2cba` | 4063 |
| `.orchestration/reports/PM-hyperv-minimal-diagnosis-20261005-01.md` | `540f1c44c9e82bb1b4da79d9a0e308f35e09fbd758cf68487ed22fe3f99451c3` | 11999 |
| `.orchestration/reports/PM-hyperv-user-class-probe-state-result-20261005-01.json` | `1bf30800ff38ba7323137402ae4d2ff767b9ad4503dffb6438d46cc5b7a2274a` | 2128 |
| Exact activation named above | `3dc5cf353652397f22cb720731dd24f6a983f8183fc05d506b265771cab1aa73` | 2682 |

Full source/PREPARATION/authority/decision/activation/state-result and diagnosis proposal were read as saved text/data, not executed. Authority packet attributes direct human `01a10baa-32a8-7413-b632-08575210e636` / turn `01a10baa-31ef-74d1-949c-f20226e335d5` / text “ㄱㄱ” to PM's direct read. This review uses that pinned PM authority, not a new independent retrieval of the human conversation. The proposal's historical NOT_AUTHORIZED label remains historical; the later authority is preparation and conditional new human execution after independent review plus exact PM activation, not immediate execution.

Current three YAML named new-scope rows read solely as status context (`98cee8`): revision user-class-probe-plan-01, INDEPENDENT_REVIEW_IN_PROGRESS, null verdict/executable, BLOCKED_PENDING_CANDIDATE_AND_INDEPENDENT_REVIEW, native_queries NOT_RUN, launches0, reservation NOT_CREATED, old grant CONSUMED_NO_RESET_NO_RETRY. DECISIONS new-plan entry records dispatch/start, not execution or approval. No full YAML consistency revalidation, historical review reopening or state edits are claimed. Current metadata does not prove runtime token, reservation or command resolution.

## Required finding — R08-USERCLASS-001 (P2 OPEN)

Location: candidate line182 (`Get-CimClass`), line95 (`ConvertTo-Json`), lines6/241 (`Write-Output`); PREPARATION lines18-32 (ordinary already-open console/default and -Run command).

The literal script path is fixed, but its external PowerShell command bindings and inherited default parameters are not. It uses unqualified command names in an already-open ordinary console, without a scoped exclusion of ambient `PSDefaultParameterValues` or a documented clean resolution precondition. PowerShell functions/aliases can shadow cmdlets; ordinary profile/session convenience wrappers need not be malicious. In particular, a standard default entry such as `Get-CimClass:ComputerName` or `Get-CimClass:CimSession` can supply a remote target not present in line182. Consequently one textual intent does not bind the approved **local** exact class query, and an overridden serializer/output command can perform extra work or emit more than the fixed console literal.

This is a static missing-boundary finding, **not evidence that this user's console is actually shadowed or has such defaults**. No command-resolution/runtime/token/network query was made. It does not require adversarial-session protection or changing the user's global profile/settings. The present instructions do not establish the absence of ordinary inherited command/default configuration.

Narrow correction requested from candidate owner through PM:

1. Bind the intended built-in cmdlets explicitly, e.g. `CimCmdlets\Get-CimClass` and `Microsoft.PowerShell.Utility\ConvertTo-Json` / `Microsoft.PowerShell.Utility\Write-Output`, or an equivalently precise reviewed binding. Keep exactly the same namespace/class/one-intent semantics; no discovery query or fallback.
2. Exclude inherited default-parameter injection for the candidate's calls in **candidate-local scope** (e.g. a scoped empty default-parameter map), or provide an equivalently concrete fail-closed admission boundary before token/CIM. Do not mutate the user's global session/profile/environment, create another runtime or add a host/query probe. Module qualification alone does not resolve injected defaults.
3. Update PREPARATION to state built-in-module/ordinary unmodified-context assumptions, that the local shell binding/default boundary does not validate arbitrary malicious modules/types or confer adversarial protection, and retain all review/PM/no-retry gates. Re-pin corrected source/docs and submit saved STATIC re-review before user execution.

Closure condition: source/docs bind exact built-in calls and neutralize or fail closed on ambient parameter injection without extra probes/security/settings changes; fixed local target and output contract can be traced statically. No source execution or parser test is requested for this closure. Reviewer08 does not edit the owner's candidate. Until closure and independent disposition: **NOT_EXECUTABLE**, no human -Run procedure activation.

## Static control-flow assessment of other boundaries

These are source-text assessments, not syntax/runtime qualification and not blanket approval of the unresolved shell boundary.

| Boundary | Static disposition |
| --- | --- |
| Default mode | Explicit early return before admission/token/CIM; intended PREPARATION_ONLY. External output command binding remains part of finding001. No invocation was performed, including default mode. |
| Admission | Literal directory/script checks, named ancestor attributes, plain script and absent evidence; missing parents/access errors do not create directories or fall back. Reservation must be plain after creation. |
| One-shot order | CreateNew/FileShare.None at lines144-146 before GetCurrent161/IsInRole170/query182; reserved flag set before reservation write. Only one reservation/write/flush; no remove/reset/retry code. |
| Account/admin guard | Account comparison is wonwoo\\dldnj (case-insensitive). Mismatch consumes reservation/no CIM. Matching account checks IsInRole(Administrator); true consumes/refuses CIM. This is an enabled-role guard, not a TokenElevation/integrity measurement or proof of full token privilege state. |
| Query scope | One syntactic Get-CimClass intent at182; root/virtualization/v2 and Msvm_VirtualSystemManagementService only. No instances/VM/service/ACL/group/whoami/feature/version/env/network probes written into the source. Actual local command execution not established because finding001 remains. |
| Selected observation | Null/array result or empty/non-string CimClassName yields UNKNOWN. Valid name records only equality boolean; false is a mismatch, not readiness success. No class dump or identity/SID persisted. |
| Counts | Token/admin/query intent counters set before intended calls. Actual token/CIM counts remain null and provider entry UNKNOWN even on selected-name observation. These are conservative counters, not a native/provider entry witness. |
| Error precedence | Stage-specific errors caught; ID<=160 and category<=32 UTF16 code units, truncation flags and observed Exception.HResult string. Not relabeled WMI code. Failed extraction sets selected fields null/UNKNOWN. Disposal does not overwrite an existing ERROR. Writer failure is independent fixed status, not a second writer/retry. |
| Publication | JSON depth4/compressed; strict UTF8 bytes checked <=8192 before evidence CreateNew. Repeat admission/plain-reservation checks, one Write/Flush/Dispose; no append/replace/delete/second receipt. A serializer binding correction is still required. |

Source bounds:10692<=16384; source+PREPARATION20334<=24576. Reservation identity literal35 UTF8 bytes, no BOM/LF. New runtime files, if later independently approved and activated, are only exact attempt-reservation.txt and evidence.json in the candidate directory; no runtime directory creation. The previous native identity/store/source is not touched by this plan.

No retry after guard rejection, token/query error, cancellation, partial writer failure or lost receipt is offered. Existing reservation blocks a cooperating attempt before token/CIM. Successful CreateNew consumes the attempt even if the identity write fails; zero/partial reservation is not permission to retry. Reserved flag is process-local evidence only; abrupt interruption may prevent final status, so saved latch existence/unknown receipt must be interpreted conservatively rather than reconstructing a completed query. Evidence-write status alone is not a successful class/readiness result.

## Explicit residual limits (not new findings)

Named GetAttributes checks can observe and reject a reparse chain, but check/open is not handle-relative atomic traversal. Ancestor rename/reparse replacement and hard-link or candidate tampering are not protected; CreateNew atomically refuses an existing leaf at that creation path, not every possible filesystem alias/race. No-share reservation handle reduces cooperating replacement while open; it is not a global durable security latch. Deleted/moved reservation must never authorize another run. These disclosed limits fit a trusted ordinary-console diagnostic, not an adversarial namespace/Q0 guarantee; they are not silently closed by static review.

Evidence write/flush/close is not transactional or guaranteed power-loss durability. Abrupt termination/cancel may interrupt finally, leave consumed reservation and no evidence or <=8192 partial bytes. Preserve such files and record UNKNOWN; no cleanup, repair or second run. UTF16 clipping can leave an unmatched surrogate; strict UTF8 conversion can then fail, producing the documented writer-failure/UNKNOWN status rather than a guaranteed receipt. No extraction/encoding success is assumed.

30 seconds is only a human Ctrl+C request target in the same ordinary console. No timer, forced process stop, job, cleanup/query or automatic provider cancellation witness exists. Identity disposal is attempted on normal/caught paths, not assured after abrupt termination. Provider/full-domain completion, cancellation acknowledgement, inflight work, handles32, memory64MiB and fullQ0 remain unqualified; no prior native waivers are imported as proof. Class-name access success alone would not establish previous sandbox cause, required admin/ACL remedy, Hyper-V/guest/isolation or readiness.

## Actual commands, results and NOT_RUN

- `43a6ec`: Get-Location root confirmed; Get-Content full liveAGENTS/08prompt/activation/manifest, exit0. Instructions and scope read, not candidate execution.
- `7dd6d4`: Get-Content/ConvertFrom-Json manifest; named Get-Item/Get-FileHash, literal root/regular-file/ancestor checks, count/byte accounting; all9 MATCH/no-link PASS, exit0. Full candidate/PREPARATION/authority/decision/state-result read, no import/evaluation.
- `ba15ae`: full diagnosis proposal read; status-context rg with broad history matches and DECISIONS tail, exit0 but output **TRUNCATED**. This is not a full state/history review or validation. No file access denial/runtime failure was inferred from output truncation.
- `9229c6`: source-text rg line anchors and context matches, exit0 but output TRUNCATED. Candidate source and PREPARATION had already been read fully via7dd6d4; no missing source text was reconstructed. No parser/command-resolution execution.
- `98cee8`: bounded extraction of the exact JSON-valued new row in each named YAML (not execution of source), selected status context output, exit0. Both exclusive NEW output paths absent and ancestor no-link PASS; handoff template read.
- Own publication uses apply_patch only, followed by full readback/Get-FileHash/strict UTF8 bytes and own pair cap/no-link verification. Final exact hashes/bytes are supplied with handoff/delivery, without self-hash cycles.

NOT_RUN: candidate default/-Run, PowerShell/JS source parser, import/evaluator, pytest/collection, new current-token/CIM/host/service/VM/network/runtime/resolver probes, earlier492/native/completed-review reruns, grant/reservation population/reset, retry/permission repair/elevation/UAC/alternate runtime/bypass/install, user global session/profile/security/account changes, fixture/copy/build/export/data deletion, Commit/Push/deploy. Reasons: exact STATIC activation and independent review gate; no runtime result claimed. The reviewer uses shell metadata/text operations solely for assigned saved files, never executes candidate methods/queries.

## Handoff and unchanged gates

One required finding OPEN (P2 R08-USERCLASS-001); disposition **CHANGES_REQUESTED / NOT_EXECUTABLE**. No human execution activation before corrected pins/review/PM admission. Next owner PM01 coordinates candidate owner correction and a narrowly scoped re-review; no native retry or permission change instruction is issued.

Only NEW own report and corresponding08 handoff are authored; combined<=24576 UTF8 bytes, no owner/PM/YAML/DECISIONS/history/user/source changes. FullQ0 NO_GO, 12AC NOT_RUN, PROOF BLOCKED, Phase1-2 ACCEPTED/Phase3 IN_PROGRESS, prior consumed grant unchanged. Delivery of this pair is not PM adoption, user execution, query success or readiness acceptance.
