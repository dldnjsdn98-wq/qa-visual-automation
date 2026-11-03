# BACKEND-OCR-001 existing03 — observed-error classifier

2026-10-18 Asia/Seoul. SOURCE + SYNTHETIC ONLY / submitted for independent08 affected-source/test review; no self-acceptance or runtime activation. Task high: classification uncertainty and privacy; requested gpt-6.1-sol/high, actual unverified.

## Authority and changed scope

1dfa35/exit0 whole-read live AGENTS, PM-readiness-error-classifier-source-20261018-01.md and prior pure source/test for reference. PM handoff records direct human01a14d19-dbfe-79f0-b22a-136b2071224a approval of the source/synthetic proposal. f72d78/exit0 confirmed NEW own packet/report/handoff absent and read handoff template. All new files are below .orchestration/reports/BACKEND-OCR-001-03-readiness-error-classifier-20261018-01/ or the matching own report/handoff. No shared4 or product files edited.

Implementation is one pure function, ConvertFrom-ReadinessObservedError, plus separate synthetic tests and saved results. No Docker invocation, runnable Docker wrapper or integration into sealed readiness sources is provided. Past R1 root cause remains UNKNOWN; missing old stderr is not reconstructed.

## Explicit data contract

Input must be a plain Hashtable or OrderedDictionary with exactly twelve ordinal, case-sensitive keys. Subclasses and PSCustomObject/scalar/array inputs are rejected. This is a data API for a trusted in-process caller, not a sandbox for adversarial executable CLR/PowerShell objects or extended members. No input objects or raw strings are returned.

| Keys | Required types and meaning |
| --- | --- |
| started, completed, parent_exit_confirmed, streams_drained | Boolean; all true for recognition |
| timed_out, output_limit, truncated, cleanup_failed | Boolean; all false for recognition |
| cancel_requests | Int32, nonnegative; must equal 0 for recognition |
| native_exit | Int32; only 1 eligible for recognized error messages |
| stdout, stderr | Non-null String; each at most 4096 UTF-16 code units |

Other numeric/string coercions, missing/extra/hidden/changed-case keys are invalid. True truncation/limit or oversize inputs remain UNKNOWN. Caller completeness flags are assertions, not independently proven by this pure function. The schema deliberately requires a future caller to map approved receipt fields and trustworthy capture metadata explicitly; no existing receipt is accepted or amended automatically.

Stdout must be empty, LF only, or CRLF only. Stderr may have at most one final LF or CRLF removed. Spaces, CR alone, extra lines, BOM/zero-width/control characters, warnings, prefixed/suffixed/quoted messages are not normalized into a recognized error. Numeric API versions are bounded ASCII digits (1–3 digits per component), not a claim of supported Docker versions.

Recognition has only three allowlisted observed-message categories:

| observed_error | Narrow accepted shape |
| --- | --- |
| LOCAL_PIPE_ACCESS_DENIED_MESSAGE | Entire case-sensitive local encoded docker_engine info-GET/open-pipe template ending in the fixed English access-denied message |
| LOCAL_PIPE_NOT_FOUND_MESSAGE | Same entire template ending in the fixed English file-not-found message |
| LOCAL_DAEMON_CONNECT_MESSAGE | Entire fixed English local named-pipe daemon-connect question |

Only the bounded numeric API version varies in the first two forms. Other endpoints, methods, paths, resources, casing, translations, mixed/conflicting errors, generic nonzero/empty input and unknown formats remain UNKNOWN. Source literals define these templates; tests use synthetic strings, not captured old stderr.

Output always has exactly five keys, fixed values/enums only: schema_version=1, status=UNKNOWN_STOP, observed_error, root_cause=UNKNOWN, code. Code is INVALID_INPUT, INCOMPLETE_TRANSPORT, OUTPUT_TRUNCATED_OR_OVERSIZE, UNSUPPORTED_EXIT, MIXED_STDOUT, UNRECOGNIZED_MESSAGE or OBSERVED_MESSAGE_ONLY. Recognized messages still cannot establish permission/daemon state, resource absence, readiness, physical isolation, remediation requirements or execution authority. No raw text, endpoint, dynamic request name, exception text, credential, path or arbitrary input field is copied to the result. No logging/I/O/process/provider/module/environment access occurs in the function. No secure memory erasure or exhaustive Docker format support is claimed.

## Actual tests, failure and correction

Two in-process synthetic invocations total, one per actual source revision; no unchanged-source repeat. Both ran in existing tool PS7.6.5 with cwd C:/Dev/qa-visual-automation. The tool driver parsed the two files, invoked the test script in-process, and on success wrote UTF-8-no-BOM synthetic-results.json using CreateNew. Test source extracts the sole function AST and runs it with synthetic data, separately from runtime code. Parser checks are static, not external queries.

Actual test command within each driver:

```powershell
$base='C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-readiness-error-classifier-20261018-01'
$json = & "$base/test-observed-error.ps1"
```

- Initial fixed source (pin tool **67c8f8**, exit0): classifier4104/SHA256 94b7305e2db31e640b5884c678701323399cc9c39708d79d69fb36de7d64d30f; tests8417/SHA256 dcf0075165e171f6f2f7b7c04c3276e863cd3ce148425972c0e4d750f47b0f9a. **2a35fe/exit1: FAIL**, both parser checks zero-errors, then CLASSIFICATION_FAILED:mixed_stdout_28. No successful result receipt created by that failed run. Initial -cne string equality treated BOM as ignorable; no all-pass claim for this revision.
- Corrected actual implementation changed stdout equality, schema-key matching and fixed daemon-message equality to ordinal comparisons; added regression cases for hidden keys and daemon-message suffixes. This is a substantive correction, not a renamed attempt. **38b31b/exit0: PASS 94/94**, both scripts parser zero-errors, saved receipt cycle2. Final source revision has one test invocation. No further rerun needed.

Coverage includes exact three categories, bounded version, permitted newline forms, unsupported exits, each completion/timeout/cleanup/cancel/truncation gate, 4095/4096/4097 bounds including non-ASCII UTF-16, mixed stdout, mixed errors, endpoint/path/version/case/localization changes, quoted/prefixed/suffixed/control/BOM/zero-width messages, type coercions, map shape/case/duplicate-semantic/hidden keys and null/scalar/array/PSCustomObject inputs. Each case checks one output only, exact five-key contract/expected enums, unchanged input, status UNKNOWN_STOP, root_cause UNKNOWN, JSON <=256 characters, absence of endpoint/raw-error echoes and four synthetic sensitive sentinels. Tests support this finite matrix, not exhaustive privacy or runtime qualification.

Support agent 01a14d1b-9378-7b60-8ebc-206d0b0f3cb3 (Anscombe), requested gpt-6.1-sol/medium, actual unverified, provided bounded adversarial case suggestions only; no write/execution task assigned. Returned and closed. Relevant hidden-character/UTF-16/schema suggestions incorporated. This support is not independent08 review and does not repeat the previous five-read command review.

## Stable new packet

72088b/exit0 verified final source pins and result metadata. Relative packet paths:

| File | Bytes | SHA256 |
| --- | ---: | --- |
| classify-observed-error.ps1 | 4537 | 7baecf76a05c1dae98340a2f73ebd568f047cf148b80ebf94549e1fabf058cdd |
| test-observed-error.ps1 | 8605 | 4256bee29d82daf8b881005fb1b1aed2fb7077ed8a8e6fdfa6edb9e802116f9b |
| synthetic-results.json | 9657 | f54e4393a68e753c00a966a98bab9cd2d35cfce322587b73b3099a6e4a4976c1 |

PM authority handoff3097/SHA256 bfb84a3b4059ef6280dcd4b79a910bd26dc29d21d8bd7b11e7e9f8e160b9564f (67c8f8). Live AGENTS governs; historical snapshots are not operating instructions.

## Preserved history and remaining limits

72088b also compared eleven sealed20261017 artifacts with historical exact bytes/SHA256: readiness/classifier/port-helper/test/pure-results, readiness.claim/result, prep report/handoff and execution report/handoff. All eleven matched. Existing consumed claim/result unchanged; prior R1 cause remains UNKNOWN and R2–R5 remain NOT_RUN in that receipt.

Actual/surrogate child execution, Docker/CLI/module/provider/native/host/port/DB query, runtime integration, installed dependency/config changes, DB start/pull/build/resource create/reuse, security/ACL/account changes, deletion, commit/push/deploy: NOT_RUN (0) for this task. No permission denial or alternate-runtime attempt occurred. Existing Phase1/2 acceptance, Phase3/fullQ0/product statuses are not changed by synthetic PASS.

Next: existing PM whole-read/pin intake, existing08 independent review of this affected source/tests and test evidence, then PM adoption. No next runtime authorization is inferred. Final own-pair readback/seal and delivery/start/adoption are distinguished by subsequent actual tools.
