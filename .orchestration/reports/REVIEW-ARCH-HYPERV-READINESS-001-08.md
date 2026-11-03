# REVIEW-ARCH-HYPERV-READINESS-001 — independent Reviewer08 report

2026-10-03 KST, C:/Dev/qa-visual-automation. Verdict: **CHANGES_REQUESTED**, exact static amendment scope. One required design clarification, HYR08-001. This does not assert that the declared input-request transport is inherently impossible. Actual management invocation is not admitted: corrected amendment, concrete03 implementation review and separate PM activation are still required. Branch/commit: null/null.

Difficulty high: false control-boundary claims could admit another management read. Requested gpt-6.1-sol/high; actual model/reasoning unverified. The expired Astra policy is not reused. Existing review resumed after an unrelated historical-transmission diagnostic final; that diagnostic is not readiness evidence and no completed Q0/host-facts review is reopened.

## Authority, ownership and exact input integrity

Read live AGENTS.md and docs/prompts/08_reviewer.md, the full fixed review activation, adopted human-exception packet and original02 activation. PM verified human message01a10204-f7d6-7bd2-838d-dcdfe77f89d0 after exact questionmsg_010eb4eb99683f68016ac10261d5bc87d0b423a87f20b76f12. The historical packet's PROPOSED heading is superseded by the pinned activation, not edited. No new user approval or certificate was requested.

Current named sections in PROJECT_STATE.yaml, TASKS.yaml, ACCEPTANCE.yaml and DECISIONS.md confirm existing08 IN_PROGRESS,02 READY_FOR_REVIEW and03 BLOCKED. These mutable files are context, not frozen equality inputs. An initial broad state search was truncated; later narrow readiness sections were read. No complete shared-state audit is claimed. The resumption instruction attributes the user's Q0-document availability answer as `몰루`: availability UNKNOWN_NOT_SUPPLIED, neither absence proof nor a satisfied gate.

All six frozen02 inputs independently match the activation, including byte sizes; total42732 bytes. Complete report/handoff, amendment and all three source sidecars were read. Earlier actual reads were reused; the resumed pass completed amendment lines101-106 and sidecars and revisited exact control/schema anchors.

| Frozen input, root-relative | SHA256 | Bytes |
| --- | --- | ---: |
| docs/architecture/hyperv-readiness-amendment.md | cf3d19aa5dc4f383863d76d21edd9b19d2484126f7491660f8484d9906b7b0ef | 19030 |
| .orchestration/reports/ARCH-HYPERV-READINESS-001-02.md | eea0febd18de1322378ddb67658664764347de06ec85c3a884cee81d4358cfd2 | 9144 |
| .orchestration/handoffs/ARCH-HYPERV-READINESS-001-02.md | 65c8e6e17c0e529abc14a79f57219a614dff97f61062a3f131d9fe7302dc83f7 | 5079 |
| .orchestration/reports/ARCH-HYPERV-READINESS-001-02/transport-contract-notes.md | cac7391b52b04a507bc58a5d9b552fb9dc9ee11480a2052f01262fa25e52b3c4 | 4704 |
| .orchestration/reports/ARCH-HYPERV-READINESS-001-02/api-support-notes.md | e553b692d6de89688939cde07bebcf197acfb92e8bfeb40c51bfc9e749f6aa1d | 4459 |
| .orchestration/reports/ARCH-HYPERV-READINESS-001-02/read-signatures.txt | f4eea7f53908a219ba628acbb324b3f1439ea72bdaff43553c43c6ada74507bd | 316 |

Additional independently read/hash-checked pins:

| Input | SHA256 | Bytes |
| --- | --- | ---: |
| .orchestration/handoffs/REVIEW-ARCH-HYPERV-READINESS-001-01.md | 4c16dba0e16cefe11b471cd85360cad3a5375a3c4f1f614a7c40a7a2d034a9d9 | 4370 |
| .orchestration/handoffs/ARCH-HYPERV-READINESS-001-01.md | 31ef3e2443beee0e04b0fcba9947769ef62e889733d1f2452588b5aaea7ecb59 | 4065 |
| .orchestration/handoffs/PM-guest-setup-next-step-20261003-01.md | 41eb4d909af78e39ece27ba905499d0a50e60e815c0cdd1fa728cf2cbf612cc1 | 9508 |
| AGENTS.md, live | 622d7b46d2f59b53205c11ce9261657f37e9651fbab2e6e57ce28f147e01eb2e | 9012 |
| docs/prompts/08_reviewer.md | 28384182d4a24d51f09bc4b62809bdfae68889e9efd21c72b520abd72caab951 | 2740 |
| .orchestration/handoffs/TEMPLATE.md | c96c6986488e95cc0ef5042fdaa6f6568cfa37fafce4bc2de75ad595876d3b8f | 261 |

Historical source pins verified without reopening their verdicts: REVIEW-INITIAL-HOST-FACTS-001-08.md `8cc05d4994e2075f5b5d5191f1e5e677d7527c5e2c044c786156420e0d5b2f74`/16914 bytes (only relevant lines55-85 revisited), and ARCH-DESKTOP-Q0-SPEC-001-02/read-api-notes.md `160d728c07989a2aa1bb411309525ffa1b10330e9a26adda3e8a98674c2d56bb`/13476 bytes (named signature/key matches only). These are attributed history, not fresh host observations or reused authorization.

## Required finding HYR08-001 — payload read admission is not bound to the controller stop

Severity high; owner02 via PM. Anchors: amendment lines44,50-58,78,84,88,104; transport notes lines17-21. Line58 says that on incomplete output or deadline stop, no further payload read is admitted. However, the timer and input request reside in the agent-side functions.exec controller, while R1-R3 execute inside a separately launched readiness.ps1. The document binds the returned session and timer, but not the controller stop state to the payload's R2/R3 admission. A pure Python policy or controller trace cannot by itself enforce the internal PowerShell read count.

Static counterexample, not an executed test: R1 remains in progress when the controller timer expires; one U+0003 request is submitted but interruption is not established. R1 subsequently returns Running. Without an independently specified payload admission gate, the running script may start R2 after the controller's stop decision. The same distinction applies when the receiver discovers truncated/oversized output while the script is still running. Ending controller calls or marking a successor NOT_RUN does not establish that the payload never started it.

This finding does **not** require stopping an already-running read/provider, a cancellation acknowledgement, guaranteed30s full-stop, hard32/64MiB, an extra probe, poll, signal, runtime or human approval. Such guarantees remain waived/UNKNOWN. It concerns only the document's affirmative claim about admission of another read and truthful recording of unknown read execution.

Required correction:

1. Separate payload-local gates (returned R1/R2 outcome, malformed/partial record or local writer failure) from controller-only events (timer expiry, receiver evidence loss, tool error). Define which event/state can actually be observed at each unstarted R1/R2/R3 boundary, using the permitted operations. Do not treat a Python fake state or an input request as an actual payload latch.
2. Make the deadline/stop admission rule enforceable in the concrete payload/adapter contract, with explicit start/time/state binding where needed. If such binding is required but unavailable, include it in pre-launch NOT_EXECUTABLE admission rather than silently relying on Ctrl-C. Any alternative must stay within the approved request-only exception and undergo PM/08 review; do not quietly add a stronger full-stop policy or unlisted query.
3. Where the controller cannot observe or prevent continued work inside an already-launched payload, retain that limitation explicitly and record read execution as UNKNOWN rather than inventing NOT_RUN. Distinguish blocking automatic external successors from proving the internal read never began. Resolve the scope/wording of line58 accordingly.
4. Extend F13 (and relevant F04/F11 traces) with a blocked R1, controller deadline or receiver evidence-loss event, ineffective/unconfirmed input, then late R1 completion. Assert the actual payload admission model and truthful per-read outcomes, not only launch/input/poll counts. These tests must remain pure fakes until the separately activated implementation phase.

Closure evidence: corrected versioned owner submission with exact pins, explicit two-boundary admission contract, and revised fake requirements. Reviewer08 must judge that correction independently before amendment acceptance. No owner bytes are fixed by08 and no03 work is activated by this report.

## Other reviewed lanes and accepted limitations

- Fixed reads/source semantics (lines19-27): lexical review supports the named local service, exact class and filtered shallow service-instance candidate sequence. R1 must be Running to admit R2; R2 failures block R3; zero/multiple/malformed R3 is NOT_ESTABLISHED, not feature absence. Omitting ComputerName/CimSession/InputObject avoids the proposed WSMan route; key retrieval is not permission to publish/reuse SystemName or whole objects. No VM/association/OS/image fallback is admitted. API version minima and accessible registration/readability do not establish full installation, host eligibility, virtualization or isolation. Current runtime/token access remains unverified. Seven Microsoft reads in api-support-notes.md are Galileo02-attributed sources, not fresh browser retrievals by08.
- Request-only transport (lines44-56): declared exec_command/write_stdin and functions.exec operations can represent a relative30000ms timer plus one owned-session input request. Actual routing/code is still unverified. Relative timer scheduling, returned wall_time_seconds and fake monotonic elapsed do not certify live monotonic provenance or latency. Delayed dispatch/UNKNOWN elapsed and provider/full-domain stop UNKNOWN are acceptable under the exact exception, not independent blockers.
- Lifetime/races: the controller must await a coordinator retaining launch/timer/input; pending setTimeout alone does not keep its isolate alive. Disarming on early exit/error/no-session must settle any awaited timer gate, not merely clearTimeout an unresolved Promise. A timer fired before a launch response must latch readiness, classify that response, then send at most once only to its owned unresolved session. Late explicit exit receives no input. An unseen exit after a session response cannot be inferred with polls0. A stale-session failure is a valid STOP_UNCONFIRMED outcome, not a reason to retry. A never-settling tool Promise provides no documented hard endpoint; this is disclosed target-only uncertainty, not observed completion.
- Typed/null/precedence (lines62-78): explicit presence/null checks distinguish exit0 from no exit; integer fields cannot use false/empty/missing as completion. Input dispatch, successful response and local exit remain separate. Primary ERROR has precedence over later serialization/completion; line84's evidence-loss NOT_ESTABLISHED applies where no primary error exists, consistent with line76. STOP_UNCONFIRMED remains independent and blocks external successors. No schema execution was performed.
- Publication (lines80-84):983040+65536=1048576 UTF-8 bytes;32768 reserve leaves950272 bytes within evidence.json. All final serialized metadata, raw returned excerpts, terminal/error envelopes and03 report/handoff/integrity summary must be counted, with no uncounted sidefile/duplicate transcript. Exact boundary can fit; boundary+1 requires marked loss, not completeness PASS. The256 UTF-16 scalar cap is post-projection, not an allocation cap. Upstream truncation, unknowable source bytes and omitted errors must remain EVIDENCE_INCOMPLETE even when excerpts fit. RETURNED_RECORDS_COMPLETE never proves full upstream capture. Serializer/writer support is deferred to concrete03 review, with no blocked graph construction or Console.OutputEncoding assumed.
- Resource domains (lines31-40): named launcher/controller/runtime/loader/local-provider/kernel domains remain visible, unmeasured peaks/attribution UNKNOWN. Zero resource polling is consistent with the one-session exception. No fullQ0 guarantee is inferred.

## F01-F13 review — all execution NOT_RUN

| Cases | Static adjudication / required future evidence |
| --- | --- |
| F01 | Fail closed before launch on missing admission/adapter; correction must include required payload admission binding. |
| F02 | Ordered three-read success and explicit exit0; disarm must settle the coordinator. |
| F03 | Injected29.999/30s owned-session request trace is representable; not a live timing certificate. |
| F04 | Late session versus late explicit exit distinction; add HYR08-001 payload progression trace. |
| F05-F07 | Missing session/exit, write failure and permission/tool error stop the controller with no poll/retry/cleanup/elevation. |
| F08-F09 | Local read-state/error/cardinality/schema gates must reside in the actual payload, not only a simulated controller. |
| F10 | Serialized UTF-8 aggregate edge, escaping/non-ASCII and reserve accounting are implementable pure-data tests. |
| F11 | Truncated/oversized/missing upstream evidence never complete; add live-payload admission distinction. |
| F12 | Fake monotonic elapsed and wall-clock reversal are useful policy tests, not proof of live clocks. |
| F13 | Required correction above: distinguish external tool trace from payload read trace, including ineffective-input/late-read races. |

The prescribed project .venv pytest invocation was not run or probed here. No executable03 package is supplied by02. Python fakes cannot call the Codex tools by assumption; invocation.json must bind actual agent-side reviewed code, not only name a tool. Fake success cannot admit actual management execution. Design correction must precede PM's03 preparation activation; implementation review and exact one-attempt activation remain separate.

## Actual checks, changes and limitations

Actual read-only command families in this review: Get-Location; named Get-Content reads with line-number filtering; scoped rg -n/-C text searches; Get-FileHash -Algorithm SHA256 and Get-Item Length; Test-Path for the two new own paths. A bounded PowerShell loop explicitly compared the six expected hashes and sizes, failing on mismatch; output `PASS_STATIC_SIX_INPUT_PINS`, files6/bytes42732/signature_lines3, exit0. Exact full hashes were reprinted through ConvertTo-Json after initial table rendering elided hash strings. Literal functions.exec arithmetic confirmed the cap/reserve sums. No AST/parser, payload, policy or behavioral test was invoked.

Results: PASS_STATIC_INPUT_INTEGRITY; PASS_STATIC_CAP_ARITHMETIC; FAIL_STATIC_CONTRACT_HYR08_001. This is source/contract evidence only. Output readback/hash checks establish publication integrity only, not behavioral readiness. Actual edits use apply_patch for only this NEW report and paired own NEW handoff; no optional evidence directory,02 source, PM shared state or product file is changed.

Preserved owner limitation: Parser.ParseInput failed with `Cannot create type. Only core types are supported in this language mode.` followed by `You cannot call a method on a null-valued expression.` The printed parsecount0 and compound exit0 are invalid parser PASS evidence.08 did not retry, use another parser/runtime, elevate or bypass the restriction. Named task files were readable; prior unrelated os5 discovery failures are not management approval evidence.

Herschel01a10236-7f0f-7893-9e49-547d94f6f6f2 supplied disjoint transport/lifetime advisory: high/gpt-6.1-sol/high requested, actual unverified. Read-only, no files/host/fake execution; completed and closed. It found no unconditional transport-lane design blocker and identified disarm-settlement/late-response implementation obligations. Parent accepted those conclusions; HYR08-001 is the independently adjudicated payload/controller boundary, outside that support's publication/schema/API scope. Advisory is not the08 final verdict.

NOT_RUN: R1/R2/R3, all host/service/CIM/SCM/native/provider/runtime probes, management PTY/input/cancellation rehearsal, all F01-F13/pytest/03 implementation, VM enumeration/create/enable/install/start/security/account/ACL/network/fixture/copy/link/build/export/core20/product tests, Git commit/push/deploy/DB/user-data actions. No readiness/environment/permission outcome is inferred from these non-runs.

Acceptance remains: Phase1/2 ACCEPTED; Phase3 IN_PROGRESS; AC-DESKTOP-01..08 and AC-P3-01..04 NOT_RUN; fullQ0 NO_GO/NOT_RUN; NOT_MATERIALIZED/executionGo=false; PROOF BLOCKED. Required findings: [HYR08-001]. PM alone owns shared status, corrected-owner dispatch/adoption and downstream activation. Delivery of this verdict is recorded by the external send receipt; delivery does not establish PM adoption,03 start or completion. Report hash belongs in paired handoff; both output hashes/sizes are supplied externally, avoiding circular self-pins.
