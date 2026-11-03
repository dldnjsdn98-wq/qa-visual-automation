# Native fixture F1 r1 targeted independent08 review

2026-10-30 / root C:/Dev/qa-visual-automation / existing Reviewer08.
**F1_CLOSED_FOR_ALIVE_PARENT_SOURCE_AND_RECORDED_INJECTED_CHECKS_ONLY**, required source corrections0 within this targeted scope. **Native execution remains NOT_ACTIVATED/PREPARED_NOT_AUTHORIZED.** App yield/disconnect/cancellation survival is not qualified by these checks.

Requested gpt-6.1-sol/high, actual unverified; high due ownership under failure and command lifetime. Branch/commit null/null. PM correction and owner result whole-read; helper, derivative wrapper and focused check/runner whole-read. Earlier accepted Python/ABI/negative-path review is reused, not reopened. No wrapper/default/check/native execution by reviewer.

## F1 disposition

| Original concern | r1 evidence and limit |
| --- | --- |
| Both evidence writes can unwind a returned owner | Helper Start-OwnedSupervisor stores State.Process before Pin or logging. Attempt and fallback LaunchError writes have separate catches. They mark permanent EvidenceFailed; neither replaces/releases the owner. |
| Read-Host depends on input | Helper and r1 wrapper use no input port. Same-thread bounded Wait/Pause calls retain the original Process; no detached work, PID lookup/adoption/discovery/kill/relaunch. |
| Ordinary exception escapes an unresolved owner | Invoke-OwnedSupervisor finally continues the same owner guard until EXIT_OBSERVED, then completes disposal/terminal evidence. No-owner unknown launch remains UNKNOWN and pauses; it cannot invent absence or completion. |
| Numeric pin/late exit can become false success | Pin includes ReferenceEquals(original Process), positive PID/handle. Exit requires signaled Boolean Wait plus HasExited Boolean true and exact-int ExitCode. PinUnknown/LaunchUnknown/DeadlineMissed/WaitUnknown/EvidenceFailed remain sticky. Eligibility also needs disposal confirmation and both initial/terminal write attempts. |
| Close/log retry | DisposeAttempted is set before one Dispose call and never retried, including failure. Terminal write is attempted once after confirmed exit. Late exit0 can establish termination but never erase prior timeout/evidence/wait/pin failure. |

Source anchors: owned-supervisor-r1.ps1 lines39–61,73–114,116–163; run-native-r1.ps1 lines68–85 and98–110. The wrapper requires ownerEligible as well as unchanged child fixture evidence. A successfully written fallback log does not rescue a failed initial log; failed terminal persistence also prevents eligibility. The active-parent code defect in the old F1 is fixed. This statement is conditional on the parent/executor continuing to exist, not a promise that finally runs after OS death or executor cancellation.

## Recorded new check and preservation

One actual new-purpose check run, **10 named PASS records / failures0**, all INJECTED_PROCESS_WAIT_EVIDENCE_ONLY. The ten cases independently inspected in source and persisted stdout cover normal closure; dual writes failing with closed input and same-object eventual exit; successful fallback still failing eligibility; terminal write failure; disposal failure/at-most-once; wait exception; handle-pin failure retaining Process; unknown launch/no adoption/retry; malformed exit; parser/static candidate/history binding.

Unknown-launch and malformed-exit cases use bounded virtual steps, not an unresolved real child. Exhausted fake queues mark ForcedTestExit and Record-F1 rejects them as a failure; test escape is not a production release path. No actual input/disconnect/native qualification comes from these models. The source check's parser/static assertions supplement, rather than substitute for, the failure assertions.

Original owner05 command **exec-94e53de3-beea-4e3c-9511-ac25ff196d29** invokes saved run-check-r1.ps1, plain pipes/tty=false, outer exit0/1104ms. Raw output contains concrete10/0 PASS and EXIT_OBSERVED/dispose_confirmed. Follow-up **exec-61bec82b-99c9-40f7-a5da-fd117d089fdb** displays persisted verification, pins and owner termination. Preparation commands are not extra check invocations.

The child check uses the invoking tool's PowerShell via PSHOME/pwsh.exe, -NoProfile -NonInteractive -File check-supervisor-r1.ps1; root cwd, no environment changes or fallback runtime. Exact executable path remains in pinned invocation; binary hash UNKNOWN_NOT_READ. This is a newly scoped PowerShell check, not an old Python suite rerun.

Actual check parentPID58964, returned check Process PID23892/handle2344, UTC2026-10-30T08:51:10.0706196Z to08:51:10.7076465Z, EXIT_OBSERVED/exit0, PinConfirmed true, no timeout/wait/launch/evidence uncertainty. attempt01 is pre-disposal with both dispose flags false; owner-terminal01 has both true and otherwise matching owner/exit fields. Terminal snapshot equals verification.owned. Raw stdout JSON equals verification.checks and contains exactly10 PASS records. Stderr0. Approximately0.637s child observation and1.104s outer tool duration are separate. Actual normal Process wait/dispose was observed; timeout/error cases remain injected models. First PASS ends this purpose; no second check or old18/38/43/60/70 rerun.

All14 invocation inputs match before/after/current and snapshots byte-for-byte/hash. All six evidence artifacts are pinned; stdout/stderr pins match verification. Full examined ancestors nonreparse, strict UTF-8. Six derivative candidate input pins match. Original wrapper7577/556bb66c84cb53f4178bb4cb1c76d708e6bcfa67e816eb9e13f9406f0acdf84f, original manifest5893/52745fa6ab05e71e78a8c9e3ae93832867addc496e4da793919cdb1f17e579d6 and accepted Python harness12538/4299a408ad31b386a69b5704993a7e5806b5214ae2419682129345ddbfeb1d0c remain unchanged. The child, fixture, negative, expected/failure counts, DLL and external-limit fields match the old candidate in nine checked fields. Existing pure18/history and earlier verdicts are not rewritten. Directory inventory still has no fixture/missing/native attempt files.

## Exact accepted pins

Paths relative to C:/Dev/qa-visual-automation/. Full14 input pins are preserved in invocation/verification, not expanded into another broad review.

| Submission | Bytes | SHA256 |
| --- | ---: | --- |
| .orchestration/reports/OCR-001-05-control-native-fixture-20261030-01/owned-supervisor-r1.ps1 | 7462 | `bf866d245f5fb775da610e4fbf37083c30b73bed61fbbbbaf4dfa023e148bb33` |
| .orchestration/reports/OCR-001-05-control-native-fixture-20261030-01/run-native-r1.ps1 | 8074 | `122e5d7b78b040292699cc5a16b202476c70c05c9a01501fa8af80baf06dcfe8` |
| .orchestration/reports/OCR-001-05-control-native-fixture-20261030-01/native-candidate-r1.json | 8815 | `894a6ff577fcf9d0813c932384ea29752edbd9ea45abe6aa48dd8a7c29ea1dd1` |
| .orchestration/reports/OCR-001-05-control-native-fixture-20261030-01/check-supervisor-r1.ps1 | 11713 | `b84dee2c64583cdafb4096112d1850651f0ae4ac58a62730a2a6468abef3df4d` |
| .orchestration/reports/OCR-001-05-control-native-fixture-20261030-01/run-check-r1.ps1 | 5669 | `3492bccade6b8e4816712e8562425896d46d10f6d5feb57121fee6d3d9fe6244` |
| .orchestration/handoffs/PM-native-fixture-F1-correction-20261030-01.md | 2712 | `c34cd6eb4234534fca0614100f65171957f0030d3d35a5da216db05265f3ece5` |
| .orchestration/handoffs/OCR-001-05-native-fixture-F1-r1-result-20261030-01.md | 8983 | `ee6c911e123de7e3ffbc12dea6334146eae6f18ca31c5e6f17b87c88ff2e09a6` |

Evidence paths relative to C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-control-native-fixture-20261030-01/.

| Recorded artifact | Bytes | SHA256 |
| --- | ---: | --- |
| F1-pure-r1/invocation01.json | 6372 | `4f09c15b9fa48b9446794503638b6016539b827e09dd4296a95e1de0f473c488` |
| F1-pure-r1/attempt01.json | 589 | `39a6b91106f9df0c01a8023cf9efd4c64022daa9a1192b80230ba76426087090` |
| F1-pure-r1/owner-terminal01.json | 587 | `176a080cfb2e2ea65fe130b33238f8decefe7654e0d79037306ba95fe730ba41` |
| F1-pure-r1/verification01.json | 12484 | `ef8631ff95b0a34e2f3105b32f69a249ad3c857ab6e20215e6d1510d993eb7da` |
| F1-pure-r1/stdout-01.txt | 2124 | `525bfa0fd08e505f707544efe1c2be42c9504bde93f54aee1bc216cd5535a378` |
| F1-pure-r1/stderr-01.txt | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

## Native execution decision information

The manifest supplies a concrete future command contract, not an activation:

- One tools.exec_command call for **& '<area>/run-native-r1.ps1' -ActivateNativeFixture**, project workdir, tty=false, yield_time_ms10000, max_output_tokens2000.
- If it yields running, retain its **actual returned session_id**, original call and output lineage. Poll only that same parent with write_stdin(actual session_id, chars empty, yield_time_ms5000, max_output_tokens2000). A completed first call requires no relaunch. A copied PID or an invented/replacement session is not retained ownership.
- Parent uses10000ms first owned wait then1000ms waits/pauses while UNKNOWN. It may remain running indefinitely on stuck/unknown launch. PM/executor must keep that same parent/session alive, uncancelled and actively retained through observed exit; no overlap/retry/interrupt/terminate command is authorized by this source acceptance.
- The session API offers a way to yield/poll a running command. **No actual native yielded-session continuity, app disconnect, tool cancellation, executor shutdown or parent OS-death survival was demonstrated or promised.** Those failures can invalidate the live-owner precondition; a saved PID cannot restore it. If execution requires survival under them, it is BLOCKED on host support. Existing autonomy authority is not evidence for that support and cannot silently weaken the requirement.
- Before a separate PM activation, PM must explicitly bind/maintain the alive-host precondition and exact invocation/pins, preserve potential UNKNOWN/long-lived-owner handling and the one immutable attempt. If that precondition cannot be maintained, native execution stays BLOCKED. This review does not infer that the app currently meets it.
- Child JSON16384 / postexit parse stdout32768 and stderr8192 limits remain; disk redirect is not hard-capped. Parent wait is not a native synchronous-call hard wall bound. Known87-byte fixture, never-created negative,13 normal/max14 failure-close API calls and six external residuals are unchanged.

This closes the F1 **source and recorded injected evidence** correction while keeping host readiness/actual native execution separate. It is not a new generic specification gate, a disconnect-survival workaround, permission to run unattended indefinitely, or a request to repeat completed suites.

## Scope and next owner

Reviewer performed reads/hashes/raw snapshot/JSON checks and targeted control-flow review only. No source parser/check/runner/native/default wrapper was invoked, no fixture/DLL/current packet/payload/environment/DB/HTTP/host/EPERM execution, no install/security/ACL/delete/push/new chat/helper. Only this new08 report and matching handoff are written; source/shared4/history unmodified. Prior capacity failure/one completed recovery remains history; no new capacity event/model switch/retry in this review.

Next PM01a06f36-8c18-7e01-8783-34f726415b9b, sole shared writer: record conditional F1 source closure and10-check acceptance, then make a distinct exact native/host decision. nativeNOT_READY, Phase3BLOCKED, actual02NOT_AUTHORIZED, DBclosureUNKNOWN, six external conditions and consumed grants remain.

