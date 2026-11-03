# 03 startup P2 — isolated observation preparation independent review

2026-10-31 Asia/Seoul. Reviewer08 → PM 01a06f36-8c18-7e01-8783-34f726415b9b.
Root C:/Dev/qa-visual-automation. Requested gpt-6.1-sol/high; actual unverified.
Original incomplete assignment resumed; earlier source reads reused. No new worker dispatched.

**CHANGES_REQUESTED / mandatory finding 1 (P2). Current fixed caller is not ready for PM one-shot activation.** Startup isolation source changes are consistent with the intended correction, but the execution wrapper lacks a finite child-wait/drain boundary. This is a source/plan review, not an execution result or retroactive resolution of historical startup P2.

## Reviewed identity and read-only checks

Supply folder: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-native-build-supply-20261031-01/.

| File in supply folder | bytes | SHA256 |
| --- | ---: | --- |
| observe-package-isolated.py | 8694 | abf4d0c4834517b1477c78e50bbd3a4753b3e450c66435049a414140acf9c60a |
| run-static-observation-isolated.ps1 | 4686 | 1ca7da308c83a4a456eaa1382b884893440c535413e7f2fafb230cceabe3ef09 |
| isolated-observation-plan.json | 7984 | e6f898e864a26f62c588f73838e7799f4ae2055678b84f14e401556c7345e138 |
| isolated-observation-preparation.md | 3947 | 34f988f408c1eca3ca0f38792090c018704964fa12eef4265b8f958fc1343bcd |

All 18 plan pins and four submitted artifact pins were independently checked (20 unique files); lengths/SHA256 match and checked files/ancestors have no reparse points. Current AGENTS SHA256 is a628402ec1550d7526e38929342842b93f160e4fa28da77d60d5eaf5e7a17696. The 14,515,433-byte package SHA256 is 0eb85c2dfccccf1b17352de4c397f69194035b7d37149eacc16f1147d93de3b8; independently computed SHA512 matches the observer's fixed bbda4dcf688a94211b62d50968a91b38f305d0b8d1ecd90269f74a86f8a0a4fcebb7ca162a0753a47691eb3df0c964009bd3d8194c6fd19afae8d5fd01e1cc0f.

The new static-observation-isolated-execution-1 directory, static-member-observations-isolated.json receipt and unused-pycache path are absent. This is an observation at review time, not a reservation of those paths. Existing board DESKTOP-ENTRY is REVIEW / awaiting this original verdict. No shared state was changed.

## Mandatory finding and minimal correction

**P2 — no finite timeout/UNKNOWN boundary for the proposed one-shot caller.** In run-static-observation-isolated.ps1 line 40, parameterless `$qaProc.WaitForExit()` can wait indefinitely; line 41 synchronously awaits both CopyToAsync tasks without a deadline. The pinned plan supplies no timeout. Bounded ZIP sizes and maximum_invocations=1 limit input/attempt count, not wall-clock waiting. A stalled child or stream leaves the wrapper waiting before terminal/stop/post-check evidence is emitted. The existing catch's UNKNOWN_CHILD branch does not activate merely because a wait has taken too long. Disposing a Process object is not evidence of child termination.

Before activating this caller, owner03 should make one narrow wrapper/plan correction: pin a finite child-wait and drain deadline, handle expiration explicitly with non-success/UNKNOWN evidence including the owned child and wrapper identity, and preserve the consumed run/output without retry or fallback. Define the exact owned-process cleanup/escalation rule in the plan; if termination or drain cannot be established, retain UNKNOWN and prohibit overlapping execution. Do not label timeout as EXITED, io_drained=true, successful postpins or PASS. Do not introduce broad process-name kills or a replacement runtime. A general capture-framework rewrite is unnecessary. PM should fix the exact duration/handling with owner03, then return only this delta and updated dependent pins for review; this is an internal correction, not a user approval question.

This finding applies to the new prospective activation. It does not invalidate or alter the historical recorded exits and does not reopen completed runtime33/11 reviews.

## Remaining source/plan assessment

- The exact prospective child is C:/Dev/qa-visual-automation/.venv/Scripts/python.exe with argv `-I -S -B C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-native-build-supply-20261031-01/observe-package-isolated.py`, cwd C:/Dev/qa-visual-automation. Immediately after import sys, all five isolated/no_site/ignore_environment/dont_write_bytecode/safe_path flags are required before other observer imports and later recorded in the receipt. Their actual runtime values remain NOT_RUN.
- The observer imports the full fixed local builder through spec.loader.exec_module after source-hash verification and socket/ctypes/subprocess/os.system guards. It is not a stdlib-only observer. Builder C:/Dev/qa-visual-automation/desktop/bootstrap/build_bootstrap.py is 63277 bytes / 2ec95bf63761b907a89fac029abff512b1213322893a94a9182f2eb75d6290f6. Its complete module-level boundary was inspected: stdlib imports, Path resolution/constants/regex construction, BuildBlocked and function definitions; no decorators or effectful default expressions; main() is under the __main__ guard and the fixed import name does not trigger it. Nested WinDLL/signing/build/output bodies are not invoked by import. The observer then disables prepare/pin_host/collect/output_file/authenticode/native_build_inputs/expected_build_lock/load_build_lock and reuses the fixed read_local/no_reparse/require/checked_zip/relative/read_json/canonical functions.
- Trusted installed interpreter/stdlib startup and extension loading remain part of the runtime basis; ctypes itself is imported before the observer installs its audit hook. The guards are not a comprehensive OS sandbox. Supply archive/code/props are never put on the module search path or imported as code. -I/-S constrain Python startup; they do not qualify supplier identity, signatures, ABI, dependency closure or OS-wide effects.
- Earlier old/new source diffs are reused: observer changes are startup assertion/receipt flags and separate plan/output names; wrapper changes are plan/run/console names. ZIP checks retain exact payload identity, 10000 entries/128MiB metadata bound, orig_filename equality, no directory/symlink/special/encrypted entries, stored/deflate only, casefold duplicates and file-directory collision rejection. Exact root [Content_Types].xml is the sole name exception; selected names use the strict relative rule. Actual streamed reads enforce header 4MiB, lib 8MiB and total 128MiB bounds and declared/actual length equality. Headers are text observations; ar magic/DLL ASCII and optional prior DLL byte equality are not COFF/ABI/closure qualification.
- Fresh capture files use CreateNew; the receipt uses xb. The wrapper rejects an existing run before starting a child, pins plan/inputs before launch and after a zero child exit, uses a fixed executable/argv/cwd with shell disabled, records owned PID, drains both streams concurrently and records terminal raw hashes. Normal completion logic is coherent; the finding concerns missing finite abnormal completion. Receipt absence must be rechecked before activation because xb is reached only after observation; an existing receipt must stop the operation, not be deleted or overwritten.

## Historical evidence, activation boundary and NOT_RUN

Historical acquisition child9880/wrapper19552 and static observation child52068/wrapper56576 have stored exit0/io_drained=true terminals and post-checks. Their raw stdout/stderr hashes independently match the terminals. The old terminal/receipt/source files match the current plan's pins. These are recorded prior results, not newly run tests. The old launch used -B with inherited startup environment; site/PYTHONPATH/PYTHONHOME effects remain UNVERIFIED. Exit0 and byte identity do not resolve that uncertainty.

The reviewed caller is the pinned bundled pwsh.exe with -NoLogo -NoProfile -NonInteractive -File pointing to run-static-observation-isolated.ps1 and -PlanSha256 e6f898e864a26f62c588f73838e7799f4ae2055678b84f14e401556c7345e138. **Do not activate this old fixed command after a correction:** wrapper/plan identities must be updated and reviewed first. After the narrow finding is resolved, PM may separately decide one exact static-only invocation with refreshed pins, absent outputs, fixed timeout/owned-process handling, real exit/drain/postpin evidence and no retry on denial/drift/nonzero/UNKNOWN. This report itself grants no execution.

Reviewer operations were source/JSON/text reads, hashes, path checks and comparison with existing records only. Python/import/observer/wrapper execution, additional GET, pytest, extraction/install/native/build, DB/HTTP/ACL/delete/push and product/shared edits: **0 / NOT_RUN**. GET1 remains consumed; historical old artifacts/UNKNOWN/noReset remain unchanged. No new test PASS, P2 runtime resolution, product readiness or native qualification is claimed. Operational HOLD / Phase3 BLOCKED / E7 UNKNOWN / actual02 NOT_AUTHORIZED remain outside this narrow review and unchanged.

Only new output: C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-03-isolated-observation-preparation-20261031-01.md.
