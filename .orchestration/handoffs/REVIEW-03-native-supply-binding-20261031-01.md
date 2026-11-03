# BACKEND-OCR-001 — native supply binding delta review

2026-10-31 Asia/Seoul. Reviewer08 → PM 01a06f36-8c18-7e01-8783-34f726415b9b.
Root C:/Dev/qa-visual-automation. Requested gpt-6.1-sol/high; actual unverified. Branch/commit null/null.

**ACCEPTED_NATIVE_SUPPLY_BINDING_SOURCE_AND_RECORDED_24PASS_ONLY / mandatory finding 0.** Accepted static supply facts now bind the existing consumer's header/import-library fields without promoting qualification or execution authority. The recorded focused run supports this fixed source revision. PM may adopt this delta and connect the next existing permitted source work; no repeat test or new native execution is required by this review.

## Fixed scope and identities

Changed product files are C:/Dev/qa-visual-automation/desktop/bootstrap/build_bootstrap.py and C:/Dev/qa-visual-automation/tests/backend/test_desktop_builder_binding.py. Evidence folder: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-native-supply-binding-20261031-01/.

| Fixed artifact | bytes | SHA256 |
| --- | ---: | --- |
| desktop/bootstrap/build_bootstrap.py | 66170 | 93a48038a34955834ab461ab1610720724a8737f442383f3dfed4def8fff8fe8 |
| tests/backend/test_desktop_builder_binding.py | 44778 | 6feae5c79edae230619bd592f44c9b1028c58c9b2e38c95365ad91ae3c0c25d2 |
| evidence folder/result.json | 6035 | e67ab7b28b9d019c8646d5e4ca5d6f8992477e0546327622ca0651c75b41522c |
| evidence folder/submission-manifest.json | 7144 | 08f2d19d2f56d5d165d4a8189aecf2dfd683ba185ccc7fa28cfd565c8230dd16 |
| evidence folder/candidate-verification-lock.json | 421355 | 312a94fef93bb2be2b6fe9f34e40782fd863ce6437faad4eaf515458f59a691b |
| evidence folder/test-plan.json | 15648 | fafc56828481a1923a405f9effebb60861f168166b5c8f5360a30b548fbee978 |

Independent length/hash/path checks cover 51 test-plan pins, two submitted sources, 25 submitted artifacts and 32 old observation artifacts (95 unique files). All match, with no reparse points in checked files/ancestors. Sources match the recorded execution pins; no post-PASS source delta is present. Current AGENTS hash remains a628402ec1550d7526e38929342842b93f160e4fa28da77d60d5eaf5e7a17696. Board DESKTOP-ENTRY is REVIEW awaiting this disposition; reviewer did not edit shared state.

Previous runtime33 and isolated observation reviews are reused. The immutable runtime33 basis remains 381960 bytes / b43edd2ef130b89ed8c32925043b86b417ce583ba77b6bdab7766c6979b5f905, and accepted isolated receipt remains 185199 bytes / 929de180dd8d208d04d61751d79c6d0d66b9a6bf42fcca0bcd7f31cf88aadb0c. The before-source snapshots retain the previously reviewed 2ec95bf6... builder and 459c5af2... test identities.

## Source and candidate assessment

- Builder lines 40–46 fix the immutable basis, receipt and new candidate paths/hashes. expected_build_lock hashes the basis and receipt, recomputes the current builder self-pin, and load_build_lock compares the entire candidate against canonical(expected)+LF. There is no candidate digest embedded in its own source, CLI/env selection override or fallback. Existing read_local/no_reparse, strict JSON/relative path/integer/digest/canonical helpers are reused.
- Lines 212–248 require the exact python.3.12.10.nupkg identity (14515433 bytes / 0eb85c2dfccccf1b17352de4c397f69194035b7d37149eacc16f1147d93de3b8) for both artifact roles; exact dict/member schema; counts214/1; source prefixes tools/include/ and tools/libs/; exact member-to-build/include or build/lib mapping; positive lengths/digests; casefold member duplicates and output equal/prefix aliases; sorted member order; three required headers and exact python312.lib. Accepted receipt bytes pin the complete observations, not merely their counts. Candidate tampering is additionally rejected by the full canonical binding.
- Independently comparing candidate JSON to runtime33 finds only eight changed leaves/branches: the two native supply artifacts, builder self-pin length/hash, preparation builder-binding/basis-hash/receipt-hash, and remaining_limitations[4]. Header214/lib1 artifacts equal the accepted receipt in full. Runtime33 selection/packages/native-import observations and all other candidate fields are unchanged. This binds static bytes without silently selecting new runtime files.
- Existing native_build_inputs (lines 889–908) is unchanged and reads these exact fields on a future authorized path. prepare still loads the canonical binding, checks configured_policy and explicit_lock before collect/native_build_inputs/output. The current compiler_version/windows_sdk_version are null; native review is UNRESOLVED_NOT_QUALIFIED; closure is DERIVATIVE_CANDIDATE_UNRESOLVED_NOT_BUILDABLE; namespace qualification/publisher are null. Policy is UNCONFIGURED_NOT_FOR_DISTRIBUTION. MT/delay-load values are intended settings, not demonstrated toolchain compatibility.
- The new materializer disables build/staging/effect entrypoints, calls expected_build_lock and writes one new canonical candidate via xb. Its source does not reopen the NuGet package or call consumed observers. Existing CPython/wheel consistency routines within expected_build_lock still read/parse their previously fixed inputs; this is not a claim of zero ZIP processing. Actual native_build_inputs/collect/prepare/staging/build were not invoked in the submitted paths. The test fixture also forbids those effectful entrypoints.

## Recorded focused validation

Exact child, cwd C:/Dev/qa-visual-automation:

```
.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_desktop_builder_binding.py -k "native_supply_binding_slice or unknown_inputs_still_block_before_supply_or_output or unconfigured_real_policy_is_not_promoted_by_binding" --tb=short
```

Stored stdout: **24 passed, 137 deselected in 34.92s**, attempt1. The 20 new cases comprise one positive exact correspondence/history/self-pin/no-NuGet-or-vendor-read case, 17 candidate mutation rejections through DERIVATIVE_LOCK_BINDING, and two changed-receipt byte-pin rejections. Four retained cases check closure/toolchain/missing-header and unconfigured policy. The missing-header case now explicitly removes that artifact in its in-memory negative fixture; it does not change actual qualification fields. Candidate-rejection tests do not independently exercise every internal receipt schema/collision branch; those are source-inspected behind the exact accepted receipt hash.

Other adjusted historical-reference/runtime33 assertions lie among deselected tests. Their source references are consistent with the preserved historical basis and current runtime33 identity, but this report does not count them or the full final file as newly tested PASS.

Execution evidence agrees on wrapper46636/child54420, exact plan fafc5682..., EXITED/child exit0, child_exit_confirmed=true, copies/async_dispose/io_drained=true, timed_out=false, termination_requests0 and null errors. Raw stdout118 bytes hashes to 5bce62a42b626409a0d7229bd05d09e530624e57d9b4a08236761f0e0221854b; stderr0 hashes to e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855. These match terminal/submission pins. Post-check records unchanged inputs and all51 current pins were independently rehashed. FLUSH completion is indirect through unchanged sequential FLUSH-before-DISPOSE source and normal completion, not independently timed phase evidence.

Reviewer read only owner03's exact execution turn01a19187-d1be-74c2-8f90-8b87b82a19c1 for real caller completion: command exec-18c278af-eb49-4812-a4b7-ad751093cd0e is completed/exitCode0 with child54420 output (recorded session83469/completion19f786 in submission). Wrapper exit is supported by this caller/tool/result layer, separately from the child terminal. Materialization command exec-89a1a059-389c-4fbb-b553-47300be797ae also completed/exitCode0 with child48520; its wrapper53072 terminal/capture/postpins and emitted candidate digest agree. No new process query or execution was performed by reviewer.

The test wrapper reuses the fixed guard-library functions/base RECORD/target snapshot, child environment and finite capture. Its normal result is consistent with the reviewed source. This -B pytest invocation is not -I/-S startup-isolation evidence. Timeout, cleanup-fault and termination/Kill paths remain NOT_RUN; negative binding tests above are actual exercised rejection cases, not capture-failure tests. First sufficient PASS closes this cycle; no automatic second attempt is implied by max2.

## Residual scope and next owner

PM may adopt the exact source/candidate and recorded selected24PASS, then connect the next existing permitted source consumer. Static header/import-library bindings do not establish COFF/symbol ABI, compiler/SDK/CRT compatibility, complete include/import closure, signer/publisher trust, namespace/OS behavior, native acceptance or distribution readiness. Those UNKNOWN/UNCONFIGURED/operational HOLD boundaries remain. Actual NuGet reobservation, native_build_inputs, collect/staging/prepare/build/install/native execution and product acceptance remain separate and NOT_RUN. GET/observer grants and historical startup UNKNOWN are preserved; no retry/reset/overlap or repeated completed suite is requested.

Only reviewer change: this NEW review file. Reviewer ran no pytest/Python/import/observer/native/build/GET/install/DB/application HTTP/ACL/delete/push/deploy and made no product/shared write. Independent actions were source diff/text/JSON reads, existing execution-record read, candidate/receipt comparison and pin/path checks. No new worker dispatched.
