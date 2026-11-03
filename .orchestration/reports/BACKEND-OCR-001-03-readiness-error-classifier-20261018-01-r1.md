# BACKEND-OCR-001 existing03 — REC-01 correction

2026-10-18 Asia/Seoul. SOURCE + SYNTHETIC ONLY / focused independent08 review pending. Medium difficulty: concrete dictionary metadata defect; requested gpt-6.1-sol/medium, actual unverified. No self-acceptance or runtime activation.

## Authority and minimal correction

4a8175/exit0 whole-read PM-readiness-error-classifier-REC01-20261018-01.md and the independent08 original report/handoff plus original classifier. PM adopted CHANGES_REQUESTED REC-01 [P2] and authorized a materially corrected source/regression cycle, necessary1/max2. Original Owner initial FAIL/94PASS and reviewer combined-key semantic failure remain historical; this is not a third unchanged-source run or old grant reset.

ea2ba3/exit0 verified original three packet pins, checked new correction packet/report/handoff absent and copied source/tests into NEW -r1 packet only. Classifier delta is limited to replacing data-adapted $Observation.Count and $Observation.Keys with CLR getter method calls $Observation.get_Count() and $Observation.get_Keys(). Ordinary Count/Keys entries cannot replace these accessor methods. Exact types, twelve ordinal keys, transport/bounds, whole-message recognition, fixed five-field output/privacy, UNKNOWN_STOP and root_cause UNKNOWN are preserved. Executable extended members/custom objects remain outside the plain-data contract; no general sandbox claim.

New regression delta adds eight scenarios for each permitted map type (Hashtable and OrderedDictionary): valid baseline12; Count-only13; Keys-only13; combined Count/Keys14; get_Count data-key13; get_Keys data-key13; combined Count/Keys/accessor-name keys16; PSObject/psbase names14. All extra-key cases expect INVALID_INPUT, both valid baselines expect LOCAL_DAEMON_CONNECT_MESSAGE / OBSERVED_MESSAGE_ONLY. Test setup verifies real getter counts and saved REC01 records retain only counts and enums, no raw messages. Existing94 cases and privacy/output/input-preservation checks retained, total110.

## Actual execution evidence

**8ae490/exit0: one permitted in-process test invocation on this fixed corrected source, PASS110/110**, PS7.6.5, revision REC01-r1, cycle1. Both scripts parsed with zero errors. No retry or further source/test changes after that PASS.

Actual invocation inside the tool driver, cwd C:/Dev/qa-visual-automation:

```powershell
$base='C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-readiness-error-classifier-20261018-01-r1'
$json = & "$base/test-observed-error.ps1"
```

The surrounding driver measured source pins, parsed both scripts, validated result count, then persisted successful JSON with UTF-8-no-BOM/CreateNew. Tests extract only the sole pure function AST and execute synthetic data in-process; no child or runtime wrapper. Tool output directly records110/pass110/external_processes0/actual_requests0 and all16 REC01 results. Baseline12 is recognized for both types; combined14 is UNKNOWN/INVALID_INPUT for both, correcting the reported defect. Results remain UNKNOWN_STOP/root_causeUNKNOWN across all110 cases. Finite synthetic PASS is not runtime or exhaustive security qualification.

## Stable packet and authority

a38826/exit0 measured final pins after the PASS; no candidate modifications followed.

| File in new -r1 packet | Bytes | SHA256 |
| --- | ---: | --- |
| classify-observed-error.ps1 | 4713 | 771e23474a1938704ac74e96267cadf8d76468d10b6903281d8caf00bbf0fb10 |
| test-observed-error.ps1 | 10548 | 3a8c04ea5d7453eb7acb616c469ca3e61c50eabe909ee80b7acde60e9dd5c5b5 |
| synthetic-results.json | 11826 | 7934c1fa5e675690e4dea904be46321b5e9b99849b7c0b1eff1b464b887e6047 |

PM REC01 authority handoff1655/SHA256 bb1267c78ff3a0786a8c8ecb3c2783a5f7dfabb9d6dcf0ca619649b03d001b6e. Original08 report12804/SHA256 426bacc92a465d1bb3e9b6e42224c1cab71497a013a19f13d13fb90cb6bf2f6f and handoff3442/SHA256 e804bbc3ad12d101cc7e54a680fb779c7b9c5d8fb0b24ddf7a82d06ffd51f96a.

## History preservation and remaining gates

a38826 checked eight historical pins against prior exact bytes/SHA256: original20261018 classifier/test/results/report/handoff, original08 report and consumed20261017 readiness.claim/result. All matched. Only new -r1 source/test/results and own correction pair were written. Original20261017 scripts and all other historical evidence were not edited; no claim of an additional full-history scan. Shared4/product unchanged.

After interrupted tooling, PM explicitly resumed evidence/ownpair finalization only; no direct human pause was received here. Existing actual8ae490/a38826 evidence is reused without tests or source edits. No new subagent or duplicate work was needed for this narrow correction; use existing08 for independent focused review.

Actual/surrogate child, Docker/provider/native/host/port/DB query, unused R2–R5, runtime integration, installation/start/pull/resource create/reuse, security/ACL/account modification, deletion, commit/push/deploy: NOT_RUN0. Prior R1 root cause UNKNOWN, old claim consumed, old NOT_RUN records and milestone/Phase3/fullQ0/product statuses unchanged. Caller completeness assertions remain unverified by this pure function. Source acceptance, review completion and PM adoption are separate pending gates.

Next existing PM: whole-read/pin intake, existing08 focused REC01 source/test/evidence review, then PM adoption. No automatic live execution. Final ownpair readback/seal and delivery are recorded by subsequent tools, not claimed prospectively.
