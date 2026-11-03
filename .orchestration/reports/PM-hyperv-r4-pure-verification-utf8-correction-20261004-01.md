# PM r4 runner: static strict UTF-8 candidate-read correction

Same reused support; difficulty high (cross-shell encoding and evidence binding consequences), requested gpt-6.1-sol/high, actual unverified. Resume/send interface cannot override the model; historical requested/actual records are preserved. This is only the remaining encoding correction, not repeated feasibility/source review or independent 08 closure.

## Evidence and exact files

Root: C:/Dev/qa-visual-automation. Read only live AGENTS.md and the entire frozen original wrapper. Parent retains receipt/pins/data intake and shared state ownership. The receipt at `.orchestration/reports/PM-hyperv-r4-pure-verification-20261004-01/run-20261004T132442584Z-3f8bd994dc2648208eb059406fd3945c/receipt.json` was neither read nor changed here. Its user-supplied status is FAILED_OR_INCOMPLETE_NO_RETRY_NO_ACCEPTANCE, execution_attempts 0, process_started false, exit null, no stdout/JUnit, with corrupted Korean in error JSON. This is a prelaunch failure, not tests failing; no causal/runtime diagnosis was independently executed.

| Wrapper | Bytes | SHA256 |
| --- | ---: | --- |
| Original `.orchestration/reports/PM-hyperv-r4-pure-verification-20261004-01/verify-r4.ps1` (preserved) | 16479 | 4b7503d97869d36fda8f6d66699f42ac07aa05210eb88d56414813d533133e14 |
| NEW `.orchestration/reports/PM-hyperv-r4-pure-verification-20261004-01/verify-r4-utf8.ps1` | 16586 | 460e605261ce5cae80e6f5c5cb3038075f086d277f9ec28b5938b7e7501bd0b7 |

Other created file: this report, `.orchestration/reports/PM-hyperv-r4-pure-verification-utf8-correction-20261004-01.md`. Report file hash/size measurement is unavailable after the metadata-process start was blocked; no values are fabricated.

## Minimal line and byte change

```diff
@@ -89,1 +89,2 @@
-    $taskCandidate = Get-Content -LiteralPath $taskCandidateFull -Raw | ConvertFrom-Json
+    $taskCandidateUtf8 = New-Object System.Text.UTF8Encoding($false,$true)
+    $taskCandidate = $taskCandidateUtf8.GetString([System.IO.File]::ReadAllBytes($taskCandidateFull)) | ConvertFrom-Json
```

Original replacement starts at zero-based byte offset 5375. Old hunk: 88 bytes, interval [5375,5463); new hunk: 195 bytes, interval [5375,5570). Delta +107 bytes / +1 line. The prefix (5375 bytes), suffix (11016 bytes) and original trailing line terminator are carried forward unchanged by construction.

Observed original is UTF-8 without BOM, 222 LF terminators, zero CRLF/bare CR. Authoring inserts one LF only and preserves all other bytes via a verified strict-decode/re-encode round trip of the original and one exact string replacement. Constructed output therefore retains LF/no-BOM style, with 223 LF terminators. A separately persisted readback/reversion check did not start, as detailed below; do not label it passed.

Frozen candidate b4dae85f12d6440c0c6c4a2f90e1c3b49395d47114aa5ee5860d6d2f03215720 and integrity ef150ae88ed4c64c24c274321ede7d5943bdc80a19112f3271ac4fd65e10a2b0 remain exact original literals. No argv, child environment, timeout/owned-stop, pin inventory, launch-count reservation, publication/no-overwrite/no-retry control or proof base changed. Proof base remains `.orchestration/reports/PM-hyperv-r4-pure-verification-20261004-01`. No other runtime design improvements were made.

## Static rationale and limits

Implicit Get-Content decoding can vary between Windows PowerShell and newer PowerShell. The replacement reads original candidate bytes and uses UTF8Encoding(false,true). GetString supplies decoded text to the unchanged ConvertFrom-Json operation; the second constructor argument requests exceptions for invalid UTF-8 rather than replacement characters. This removes reliance on the shell's default text encoding and preserves valid Korean Unicode values. New-Object constructor syntax matches the encoding-construction idiom already present in the frozen wrapper and avoids requiring PowerShell 7-specific syntax.

Invalid UTF-8 would throw inside the existing prelaunch try/catch, before the one Python-start reservation; malformed JSON still follows existing ConvertFrom-Json failure handling. This is static control-flow reasoning, not an executed invalid-input case. No BOM stripping, fallback decoder or candidate rewrite is added. Candidate contents/encoding validity, actual PowerShell/.NET compatibility, JSON conversion and later runtime behavior remain unverified by this support. This correction does not recover or reinterpret the original receipt, change candidate/manifest pins, or certify successful verification.

## Actual author checks and blocked follow-up

- Reader bce170 returned the complete original wrapper and expected hash/size; 89bb9d read live AGENTS. Metadata e6c833 located line 89 and observed original newline/BOM shape. These are file reads, not wrapper starts.
- Authoring 060c84 gated original hash/16479-byte size, required exactly one old-line match, verified original UTF-8 round-trip byte equality, created only the new wrapper with FileMode.CreateNew, rechecked original hash, then obtained the new on-disk hash/16586-byte size above. Wrapper source was inert text throughout; candidate/receipt/dependencies were not read, parsed or executed.
- A subsequent metadata-only command to read original/new wrapper bytes, reverse the hunk and compare them failed before its shell process started: `Failed to create unified exec process: runner failed during SpawnChild: CreateProcessAsUserW failed: 5 (access denied; tool text: 액세스가 거부되었습니다.)`. Target files were the two wrapper paths above; purpose was independent persisted-byte/newline verification. No test/owner wrapper was requested. This is an actual metadata process access failure, not test failure, model inadequacy or an automatic approval-review rejection. No identical retry, escalation or alternate-runtime bypass was attempted. Independent persisted reversion/newline checks are NOT_RUN. This report was created through the unaffected authorized patch tool.

## Authorization boundary

Runtime correction is **NOT_RUN / NOT_AUTHORIZED**. No wrapper/PowerShell parser/Python/pytest/import/eval/collection/test/probe/install/ACL/permission change/rerun/message/grant activation was performed. Parent must bind the exact NEW wrapper digest and any separately authorized future decision; this creation is not that decision and requests no rerun. Existing failed launcher/diagnostic authority stays consumed. Seven 08 findings OPEN, PREP blocked and native read0/grant UNCONSUMED remain unchanged. No receipt/shared state or owner source/manifest was edited.
