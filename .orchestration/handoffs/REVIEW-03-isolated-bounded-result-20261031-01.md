# 03 bounded isolated observation — normal result review

2026-10-31 Asia/Seoul. Reviewer08 → PM 01a06f36-8c18-7e01-8783-34f726415b9b.
Root C:/Dev/qa-visual-automation. Requested gpt-6.1-sol/high; actual unverified.

**ACCEPTED_NEW_ISOLATED_NORMAL_OBSERVATIONS_ONLY / mandatory finding 0.** The newly recorded normal invocation establishes the five startup flags and the bounded static observation/exit/capture/postpin result for this run. PM may adopt that scope and connect the next existing source consumer. No further timeout experiment is required for this normal-result acceptance. Historical startup uncertainty and separate supply/native/product gates remain unchanged.

## Fixed evidence

Folder: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-native-build-supply-20261031-01/.

| Artifact in folder | bytes | SHA256 |
| --- | ---: | --- |
| isolated-bounded-run-submission.json | 4480 | dc93847b367aedf3e8f382da8d012a217ea8ab9a5e02659ca3a085669cfb8962 |
| isolated-bounded-run-result.json | 5474 | 1dc4a1d39398271d1cfb7fc4004e60ce4e82223eb2c3ded80ded883a48fabb5b |
| isolated-bounded-run-handoff.md | 3620 | b809c5017a14e21231db6d01e497f72580e8515d3982d04476608c0d3d98d721 |
| static-member-observations-isolated-bounded.json | 185199 | 929de180dd8d208d04d61751d79c6d0d66b9a6bf42fcca0bcd7f31cf88aadb0c |
| static-observation-isolated-bounded-execution-1/terminal.json | 959 | 4ffe6e5841914f35587cffb973f9aa472e052e0655c3ddcd3e211886c2ac3e38 |

Plan remains 11369 bytes / 62c5f540bbbb42869a8f4704936701f637c22accaef29a3bdd19dad3ffb003a6. Source preparation review C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-03-isolated-bounded-preparation-20261031-01.md remains 8061 bytes / 7bb420399e63d168979e50fee066c311f10a9a898472c632fb095e8652678784 and is reused without repeating its full builder/ZIP/wait-path review. Current AGENTS hash is a628402ec1550d7526e38929342842b93f160e4fa28da77d60d5eaf5e7a17696.

Independent checks cover the plan's 23 pins, submission's nine result artifacts and old submission's 32 historical artifacts (55 unique files): lengths/SHA256 all match; checked files/ancestors have no reparse points. This includes unchanged observer/wrapper/product/trust-policy inputs. No new source revision is being accepted. Old isolated capture/receipt and unused-pycache remain absent; no stop.json is present in the new run directory.

## Execution and normal capture result

Intent/process/terminal identities agree on wrapper45172 (start10:30:22.9619834Z, same invocation nonce) and child59396 (start10:30:23.3978878Z, retained handle8c8). Intent matches the fixed .venv/Scripts/python.exe and -I -S -B bounded observer, exact plan SHA, attempt1/maximum1 and the reviewed 60s/10s/5s managed budgets.

The terminal records EXITED/child exit0, child_exit_confirmed=true, both copy completions=true, async_dispose_completed=true and io_drained=true. timed_out=false, termination_requests=0 and all three error fields are null. Post-check records ALL_FIXED_INPUT_PINS_UNCHANGED for the same plan, and the reviewer independently rehashed all 23 current inputs.

Raw stdout is 361 bytes / SHA256 75ad6b58467d29bb02b9a365c77fd723b753ab0405b250890553673891fde144; stderr is zero bytes / e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855. Both match terminal/submission pins. Stdout reports bounded static observations and qualification UNKNOWN, consistent with the receipt.

Wrapper/caller completion is a separate evidence layer: owner03's tool/result record references chunk9a7ddf and wrapper exit0. The reviewer also read that single owning execution turn (01a19182-5720-7470-bd52-c5f13897bba2 in thread01a06f50-21ad-7d41-9c55-676bf7d3d4fd): command exec-a094e471-6ffb-4cf2-aff7-c7250bcb3965 invokes the exact bundled pwsh -NoLogo -NoProfile -NonInteractive -File bounded wrapper with plan62c5f540..., is completed/exitCode0, and reports BOUNDED_ISOLATED_CHILD_STARTED pid=59396. The terminal alone is not used as proof of the wrapper's own exit. No new process lookup or execution was performed.

FLUSH has no independent phase timestamp. Its completion is supported indirectly by the unchanged reviewed source's required sequential FLUSH-before-DISPOSE path plus the normal error-free dispose/drain evidence. No independently measured per-phase timing is claimed. The terminal reports no deadline expiration; it does not turn the unused termination-confirmation budget into an exercised branch.

## Receipt comparison and acceptance boundary

The strict-UTF8 JSON receipt records isolated=1, no_site=1, ignore_environment=1, dont_write_bytecode=1 and safe_path=true. Removing only startup_flags and comparing complete JSON observations with the old static-member-observations.json yields equality. This comparison reads receipts in memory and does not rerun the observer.

Confirmed observations: package14515433 bytes / 0eb85c2dfccccf1b17352de4c397f69194035b7d37149eacc16f1147d93de3b8; 1329 ZIP members; 214 headers; one import-library member; expanded metadata39200793 and actual selected read8613030 bytes. Header defines show3.12.10. Import library ar magic and python312.dll ASCII are true; its 380202-byte member digest is f55daa479f2d82a073efbe6315c2164eb6c955cb1cc722ce03705afa8c93544f. Optional python312.dll equals the prior pinned embed bytes (6945272 / 9a0e3435aaa680d868150f87ab3e388ad2eebc22f87e036155c7b4eda8cd2120), with runtime_selection_changed=false.

The next existing consumer may use these exact package/member observations and pins as static supply facts while retaining explicit unqualified status. They do not establish COFF machine/symbol ABI, compiler/SDK/CRT compatibility, signer/publisher authenticity, dependency/include closure, native qualification, OS/namespace behavior or production readiness. Policy remains UNCONFIGURED and operational HOLD. A consumer connection is not an install/extraction/build/native/collect/staging execution grant; applicable ownership/review/PM execution boundaries continue to apply.

Timeout, task-fault, identity-rejection, Kill and failure paths remain NOT_RUN by this normal invocation. Managed waits do not establish an OS hard shutdown guarantee. Old -B startup UNVERIFIED is preserved rather than retroactively repaired by the new flags. GET1 and the new exact-caller1 grant are consumed; no retry, renamed reset, overlap or additional download is authorized by this acceptance. No completed observation/test needs to be repeated for this result review.

Reviewer changes: this NEW review only. Reviewer operations: evidence/source-identity reads, existing owner tool-record read, hashes/path checks and receipt comparison. Observer/Python/import/wrapper/pytest/GET/native/build/install/DB/HTTP/ACL/delete/push execution and product/shared writes: **0 / NOT_RUN**. No new runtime trial or broader product PASS is claimed.
