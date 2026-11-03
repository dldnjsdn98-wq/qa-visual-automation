# OCR-001 /05 F1 r1 parent supervision correction

- Owner05, original chat `01a07127-0569-7a52-baa7-9829f2886e1b`; requested sol/high, actual unverified. Branch/commit null/null. IMPLEMENTED + NEW_INJECTED_CHECK_PASS; F1 closure pending08 targeted review. Native/default wrapper/fixture/DLL execution remains NOT_AUTHORIZED/NOT_RUN.
- Full-read PM correction `C:/Dev/qa-visual-automation/.orchestration/handoffs/PM-native-fixture-F1-correction-20261030-01.md`,2712/SHA256 `c34cd6eb4234534fca0614100f65171957f0030d3d35a5da216db05265f3ece5`;08 split handoff4174/`9df6d7040f37f68229ca902a246f3a81c6fb573781c7b138fa28034d9f5e2023`.
- Original wrapper7577/556bb66c… and manifest5893/52745fa6… remain byte-identical, as do accepted Python harness12538/4299a408…, entry/binding/provider and all earlier results. Old18/38/43/60/70 execution0. Only new r1 derivatives/helper/check/evidence/handoff were written.

All r1 artifacts below are under `C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-control-native-fixture-20261030-01/`:

| File | Bytes | SHA256 |
| --- | --- | --- |
| owned-supervisor-r1.ps1 |7462|`bf866d245f5fb775da610e4fbf37083c30b73bed61fbbbbaf4dfa023e148bb33`|
| run-native-r1.ps1 |8074|`122e5d7b78b040292699cc5a16b202476c70c05c9a01501fa8af80baf06dcfe8`|
| native-candidate-r1.json |8815|`894a6ff577fcf9d0813c932384ea29752edbd9ea45abe6aa48dd8a7c29ea1dd1`|
| check-supervisor-r1.ps1 |11713|`b84dee2c64583cdafb4096112d1850651f0ae4ac58a62730a2a6468abef3df4d`|
| run-check-r1.ps1 |5669|`3492bccade6b8e4816712e8562425896d46d10f6d5feb57121fee6d3d9fe6244`|

## Minimal F1 delta

The new shared helper stores the exact returned Process before capturing its handle/PID or calling evidence writers. Pin capture failure retains the Process and remains unqualified. Attempt evidence and fallback launch-error evidence each have their own catch; both can fail without releasing or replacing the owner. A noninteractive same-thread loop waits only on that original object. A finally guard also cannot return an ordinary unresolved owner. There is no input call, detached owner, launch retry, PID adoption, process discovery or kill.

Only WaitForExit signal plus HasExited true and integer ExitCode establish EXIT_OBSERVED. Unknown launch without a returned Process stays UNKNOWN with bounded same-thread pauses; these ports cannot invent an owner/absence/termination for it. First timeout, wait/pin uncertainty and any evidence failure are retained permanently even after eventual exit0. Process-handle Dispose is attempted once only after confirmed exit. Terminal persistence is fallible too. Supervision snapshots never assert qualification; the parent separately requires guard eligibility as well as the existing child fixture evidence. Logging errors therefore cannot produce a false native PASS.

`run-native-r1.ps1` binds the pinned helper, new r1 artifact names and guard eligibility. Child Python source/arguments,87-byte fixture, negative path,13 expected provider APIs/max14 failure-close calls and six external residuals are unchanged. New candidate pins six runtime sources/wrapper/helper; original candidate remains historical. No actual fixture was created; neither default nor native wrapper branch was invoked. Target fixture.md and missing-fixture.md remain absent.

## Exact future app command/session contract

This is a prepared, **unexecuted** candidate;08 review and PM's separate execution/host decision remain required.

```javascript
tools.exec_command({
  cmd: "& 'C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-control-native-fixture-20261030-01/run-native-r1.ps1' -ActivateNativeFixture",
  workdir: "C:/Dev/qa-visual-automation",
  tty: false,
  yield_time_ms: 10000,
  max_output_tokens: 2000
})
```

If still running, retain the **actual returned session_id** and poll that same parent using `tools.write_stdin({session_id:<actual>,chars:"",yield_time_ms:5000,max_output_tokens:2000})`. Empty chars poll output; no input is required. Never replace the command with a new execution, adopt a saved PID or invent a session_id. If the original call completes, record its final output and owned evidence without another launch. Caller must retain original command-call/session/poll lineage externally; parent snapshots record parent PID, child PID/handle and original Process ownership state, but saved numeric IDs are not ownership.

The parent performs one10000ms owned wait, then1000ms waits/pauses while UNKNOWN. Both evidence-write failures and closed stdin do not end this loop. Eventual confirmed exit produces a separate `native-owner-terminal-r1.json`; no attempted/UNKNOWN record is overwritten and a missed deadline still fails eligibility. No kill/termination action is proposed. Redirect remains not hard-capped; existing bounded postexit parse limits are unchanged. This is explicitly a potentially long-lived parent requirement, not an unattended infinite native run performed here.

**Host limit:** the executor must keep this exact parent/session alive and uncancelled through owned exit, including after yield and closed input. The exposed exec/session/poll API supplies a way to retain/poll a running command, not a guarantee that app disconnect, tool cancellation, executor shutdown or parent OS death preserves it. No such survival guarantee was observed or invented. A requirement to survive those events is **BLOCKED on host support outside this helper**. If PM cannot accept/maintain the alive-host precondition, exact native execution remains BLOCKED; a saved PID cannot repair it. The pure check did not qualify native/app yield-disconnect lifetime. Native candidate status remains PREPARED_NOT_AUTHORIZED.

## Actual new injected check

One first invocation only, **10 checks PASS / failures0**, first PASS ends cycle. Actual check process is the same bundled PowerShell runtime as the invoking tool (PSHOME/pwsh.exe), `-NoProfile -NonInteractive -File <area>/check-supervisor-r1.ps1`. This is a PowerShell-specific injected check, not a Python/native test or alternate-runtime workaround. No environment changes, profile/plugins/install/Pester or old suite execution.

Actual launcher command: `& 'C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-control-native-fixture-20261030-01/run-check-r1.ps1'`, tty=false. Exact executable/args/root and UNKNOWN_NOT_READ executable hash are bound in invocation01.json. ParentPID58964, returned check Process PID23892/handle2344; UTC2026-10-30T08:51:10.0706196Z–08:51:10.7076465Z, EXIT_OBSERVED/exit0, pin confirmed, dispose attempted+confirmed, no wait/launch/evidence uncertainty. Tool command outer exit0/1104ms; persisted JSON independently confirms10 records. Actual test parent used the same helper to retain its returned check Process.14 fixed inputs and snapshots have matching before/after bytes+SHA256.

The injected cases cover: normal exit/no input; live fake child + both attempt/error writes failing + closed input + eventual same-object exit; successful fallback log still failing overall eligibility; terminal write failure; disposal failure/no duplicate; wait exception followed by confirmed exit; failed handle capture preserving returned object; unknown launch with no owner/no adoption/retry; malformed exit staying UNKNOWN; parser/static r1 binding/exact manifest pins/historical preservation. Unknown-launch/malformed cases use bounded virtual steps; no unknown live process or unattended infinite check is started. Exhausted fake wait scripts force a test-only escape which is explicitly rejected as FAIL, never a production release mechanism. Three production/check source parsers report0 errors. No actual native termination or host-death guarantee follows from these models.

Evidence subdirectory `<area>/F1-pure-r1/`:

| Artifact | Bytes | SHA256 |
| --- | --- | --- |
| invocation01.json |6372|`4f09c15b9fa48b9446794503638b6016539b827e09dd4296a95e1de0f473c488`|
| attempt01.json |589|`39a6b91106f9df0c01a8023cf9efd4c64022daa9a1192b80230ba76426087090`|
| owner-terminal01.json |587|`176a080cfb2e2ea65fe130b33238f8decefe7654e0d79037306ba95fe730ba41`|
| verification01.json |12484|`ef8631ff95b0a34e2f3105b32f69a249ad3c857ab6e20215e6d1510d993eb7da`|
| stdout-01.txt |2124|`525bfa0fd08e505f707544efe1c2be42c9504bde93f54aee1bc216cd5535a378`|
| stderr-01.txt |0|`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`|

## Next owner

PM sole shared writer: route exact r1 pins/new injected evidence to08 for F1-targeted review, then separately decide the exact native invocation and alive-host precondition under current authority. Owner stops editing this fixed submission. No accepted Python/original wrapper/manifest/history/shared-state overwrite, native/default/fixture/DLL/current packet/launcher/payload/OCR/host scan/DB/HTTP/install/security/ACL/delete/push/new chat. Six external conditions and nativeNOT_READY/Phase3BLOCKED/actual02NOT_AUTHORIZED/DBclosureUNKNOWN/consumed historical runs remain.
