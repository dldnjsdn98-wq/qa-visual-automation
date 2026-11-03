# PM01 r5 HUMAN_EXTERNAL pure-verifier preparation — 2026-10-05 KST

Status: **STATIC_ONLY_NOT_RUN / NOT_AUTHORIZED_FOR_EXECUTION**. Difficulty high; requested gpt-6.1-sol/high; actual unverified. This replacement completes only the two-file authoring assignment left by unavailable Bacon 01a106e3-f5c7-7860-a36c-2e4f8b4bd91c. The assignment reports wait_agent not_found and both expected outputs missing; this author did not retry that agent or create an assignment/chat/message. Ordinary pre-write inspection returned no existing target files.

Root: C:/Dev/qa-visual-automation. Live AGENTS.md read. Parent retains candidate/pair/intake/current-state ownership; no intake, disposition, native activation or shared-state update is performed here.

## New outputs and minimal delta

Only these two files are authored:

- .orchestration/reports/PM-hyperv-r5-pure-verification-20261005-01/verify-r5-utf8.ps1
- .orchestration/reports/PM-hyperv-r5-pure-verification-preparation-20261005-01.md

New wrapper SHA256 **2f64bd221f98b2c589c479fb77c049e723a40aae7c9e873c044fb71e0aaa14f4**, **17503 bytes**, observed f95abd. Report self-hash/size are intentionally external, available from final ordinary-file readback; no self-hash cycle.

The reviewed r4 strict-UTF8 wrapper was read as text, never invoked or parsed. Its measured baseline and post-authoring hash/size both equal **460e605261ce5cae80e6f5c5cb3038075f086d277f9ec28b5938b7e7501bd0b7 / 16586**. The new file changes only:

1. Static/non-authorized header; exact r5 candidate identity/path/hash and integrity path/hash.
2. Input construction adds contract_pins and removes historical_diagnostic_pointer: 5 authority + 2 contract + 9 source/test/adapter + 4 before snapshots + 7 metadata/notes + 18 preserved history = **45 unique expected inputs**, with an explicit contract count of 2. Unchanged-source and adapter-reference subsets are already included; they are not counted twice.
3. New evidence base PM-hyperv-r5-pure-verification-20261005-01. A future authorized run would create a unique run-* directory there, never reuse r4 receipts.
4. Receipt identifies the r5 invocation/map paths and candidate/integrity hash/byte bindings, plus preparation provenance. Candidate/integrity fixed byte lengths are checked before and after the suite alongside their existing hashes.

The fixed prospective base argv is unchanged and remains data only:

`.venv/Scripts/python.exe -m pytest .orchestration/reports/PREP-HYPERV-READINESS-001-03/test_readiness_policy.py -q`

The inherited extra flags remain --tb=line, -p no:cacheprovider, per-run --junitxml, fixed --confcutdir and -c pyproject.toml; no selection changes or version startups.

## Named static basis

The five named JSON files and paired 03 r5 report/handoff were read as ordinary data. Map header, accounting, bindings and exact added refs P024/P025/P026/E018/E019 were manually inspected; broad output was truncated, so focused text reads supplied the relevant added refs. This is authoring evidence, not a second parent intake or adequacy review.

All following hashes/sizes were observed by named ordinary-file reads (bde80b):

| Input under .orchestration/ | SHA256 | Bytes |
|---|---|---:|
| reports/PREP-HYPERV-READINESS-001-03-r5-01/candidate.json | 4ceba39e880fd8b6ed0f82af1f91788ad4b35c16110fd0a20c9723e82c82930f | 19345 |
| reports/PREP-HYPERV-READINESS-001-03-r5-01/invocation-r5.json | d8777d49ac381a6e29057df316faf4d9062a47682b7248231623feb8fa7096d6 | 15166 |
| reports/PREP-HYPERV-READINESS-001-03-r5-01/fake-results-r5.json | 80c1bd020a59feb704f5cc308964822d00d67aa10509ab5e2e2eb170e3d4116e | 3496 |
| reports/PREP-HYPERV-READINESS-001-03-r5-01/test-case-map-r5.json | c0a7d5e6ca53bc5130bf0fef6eaed628bdad7ab7df867e7f974fc6407717030e | 56495 |
| reports/PREP-HYPERV-READINESS-001-03-r5-01/publication-integrity-r5.json | b39e1ccdcf2a1d8a5fde8cd7e4f4cca8cc61e32424f2174cf5538d5e5df9a2ad | 10439 |
| reports/PREP-HYPERV-READINESS-001-03-r5-01.md | cc647830849520e927681b3e8d959a1e3b19c7128667f49e5545f770c40c17c7 | 16079 |
| handoffs/PREP-HYPERV-READINESS-001-03-r5-01.md | 0cb5e8bb78824d4de24400318e6039ababe247902cdfdd8ed1c320721c594b6f | 8574 |

Candidate identity is PREP-HYPERV-READINESS-001/03/r5-01. Invocation tests.command, map future_command and candidate prospective_base_command identify the same fixed target. Named metadata report **142 authored aliases/definitions**, including five added definitions; these do not establish collected, parametrized, executed or passed counts. Fake snapshot keeps suite_started false, runs empty, collected/passed/failed/exit/time/raw/executed bindings null. No 45-file current hash sweep or test-name coverage acceptance is duplicated here.

## Preserved controls — source inspection only

The wrapper retains strict UTF8 candidate decoding and UTF8 receipt writing, safe relative-root resolution and no-link/reparse checks, the 45 before/after input receipts and the five inherited before/after runtime/config pins:

| Runtime/config input | SHA256 | Bytes |
|---|---|---:|
| pyproject.toml | 55aff766409ac914d161f7c42ddfda7e8a8f8d80213791af6b23fe595423ce57 | 1064 |
| .venv/pyvenv.cfg | 105b80924da90a9db4628d1ee6a6e7cf3518243aca2c39d2301db9aa6a93d1ca | 319 |
| .venv/Scripts/python.exe | 0b471133e110cfb53a061cad528ce8e517d7b9ac41a0a396c39ad795a487fc14 | 274424 |
| .venv/Lib/site-packages/__editable__.qa_visual_automation-0.1.0.pth | d106c5f16042a3ec9246a797d1c2e7d635bc0dac0891945636a17394dd84cb56 | 111 |
| .venv/Lib/site-packages/__editable___qa_visual_automation_0_1_0_finder.py | 10f054d8d85c7c282fb0afb5323cafa3939037621b16ad74c3439d26498b79b4 | 4151 |

These runtime pins are retained literals, not newly verified runtime files. Startup .pth inventory and absent startup/fixture checks remain. Exactly one owned project-venv pure-test child is prospectively reserved before its sole Start; no Python/pytest version probes. Child ProcessStartInfo alone normalizes inherited PYTHON*/PYTEST_* and sets existing plugin-autoload/bytecode/user-site/safe-path/UTF8 controls; no shell/global environment edits.

The existing 60-second owned-child limit, one Kill request on timeout, one bounded stop confirmation and no retry/poll/fallback remain. Captured stdout/stderr use raw byte streams with 262144-byte exact-prefix caps; complete flags and source byte counts remain. JUnit, exit code, UTC timestamps, actual argv/string, executable/candidate/integrity/input/runtime/runner/evidence hashes and publication-byte receipts remain. JUnit DTD/entity controls are authored only. The main test loader was source-read for its fixed three regression modules and legacy test_r4_ aliases; it was not imported or executed.

## Actual verification, errors and limits

Actual checks: named text/data reads; manual source/control/delta review; Get-FileHash/Get-Item for the named authoring basis and two wrappers; ordinary new-wrapper text readback equals authored text after display newline normalization. The new file is ASCII source (therefore UTF8-compatible); the old file was not normalized or rewritten. No PowerShell AST/syntax parser or runtime certification was performed.

An initial discovery command `rg --files --hidden .orchestration/reports -g '*03*r5*' -g '*r5*handoff*' -g '*r5*report*' -g '*r5*' -g '*AGENTS.md'` exited 1. Raw reason: `액세스가 거부되었습니다. (os error 5)`. It encountered unrelated existing directories: BACKEND-OCR-001-native-diagnostic-evidence-03/windows-identity-03-mokoyye2; backend-review-rework-03-{regression,full-final,targeted,risk,full}-tmp; BACKEND-OCR-001-observer-validation-evidence-12/primary/basetemp; REVIEW-UPLOAD-001-rereview-08-receipt-{tmp,final-tmp}; REVIEW-UPLOAD-001-rereview-08-b-{win,live}-tmp; R08-WEB-002-review-08-tmp-20260912-a; REVIEW-UPLOAD-001-rereview-08-a-tmp. Affected traversal stopped; none of those paths was retried or accessed through another route. Independent exact named reads and new-file writes succeeded. This was a filesystem discovery denial, not an automatic approval-review rejection or owner test failure.

All wrapper/test/collection/Python/import/owner-evaluator/PS-JS-parser/runtime/native/HyperV/network/host/service/VM execution: **NOT_RUN**. No execution receipts, run-* folder or native admission were created. No old persisted-byte-reversion CreateProcessAsUserW5 action was retried, replaced, ported or investigated. No install/environment/ACL/security changes, historical receipt edits, owner-code writes, PM/shared-state writes, messaging, tasks, commit or push.

Inherited stream buffering is not a hard memory bound. Failure paths can yield incomplete receipts rather than every normal-route after-pin check; no acceptance is inferred from them. Runtime availability, syntax, actual suite counts, assertion adequacy and behavior remain unverified.

Parent source review and a **separate exact HUMAN_EXTERNAL pure-run decision** remain required. This preparation grants neither. Independent current EXECUTABLE plus separate exact PM native activation remain required for the already human-authorized necessary query; that prior permission is not an activation, and no repeated query-permission request is made here. Historical r4 results stay bound to r4; OPEN HYI08-002/005/006 and existing disposition are not changed by this preparation.
