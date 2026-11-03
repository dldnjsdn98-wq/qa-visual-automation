# Desktop CONTROL ERROR inspector — independent08 review

2026-10-30 / existing FRONTEND-OCR-001 / **ACCEPTED_PARTIAL_PURE_CONTROL_ERROR_AND_RECORDED_RESULTS / required corrections0**.
상/requested gpt-6.1-sol/high, actual unverified; branch/commit null/null.
Root/cwd C:/Dev/qa-visual-automation; source08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM01a06f36-8c18-7e01-8783-34f726415b9b.

## Intake and accepted scope

Actual cwd, liveAGENTS routine-file autonomy and08 prompt checked. Complete02 mapping6975/1f261ef60c9b6d1ee5c84a2d7bddd83ab8e5986ce742b2649fcbb1c6a5de5b79, final owner pair, new source/test and named saved evidence reviewed. Relevant r3 negative envelope, section171 error limits/uncertainty and section312 exact17 CONTROL codes compared.
Owner report6482/1bdda983f580e78ee028ee1d6f17a63f4e2874388a8b308a6f2558a27516ce81 and handoff3039/48e66450ac42f9b7ae851ae25b2b4c8089a74490f2b5772e075a9be6ed9415fc were whole-read and hash-matched to PM intake.

Accept only NEW frontend/lib/desktop-control-error.ts5714/2993e3610a834dd343cbe6b44c8011911e91981f27a0db8782ce45f9d3254b4a and frontend/tests/desktop-control-error.test.ts14249/b9726cafbc8c4ae585c5fcb1e31bd6b0df05bf13972f26f44fc6c93f6c3f4193, plus recorded144 pure/node cases and separate typecheck PASS. No required source or validation correction found. No accepted request-preflight/lease/checkpoint behavior was reopened.

## Parser, correlation and uncertainty review

- Raw size is checked at8192 bytes before constructing a decoder. Fatal UTF-8 and preserved BOM prevent replacement-decoding or silently stripping a syntax-invalid prefix. Full JSON syntax/EOF is required; no truncated-prefix acceptance.
- Private scanner checks decoded member keys at each object scope before whole-object JSON.parse loses duplicates, handles escapes inside strings, and counts containers with root1/depth maximum12. Object scopes use distinct Sets; strings are decoded/validated as tokens. Malformed punctuation, primitive suffixes and trailing content are rejected.
- Closed root is exactly v/request_id/ok/error, numeric v===1 and literal ok===false. Error is a nonarray nonnull object with exactly code/retryable/outcome/safe_message. Own-field checks prevent inherited-name shortcuts. The code registry matches the17 r3 CONTROL values; HTTP/domain/internal-only codes and coercions are rejected.
- expectedRequestId must be a nonempty scalar-valid Unicode string. Strict equality with the echoed response ID guarantees exact string correlation without trimming, casefold, normalization, UUID rule or generation of a replacement ID. Whitespace/non-UUID/NUL values remain a structural correlation question, not certification of a production ID codec.
- retryable is exact bool. outcome is exactly NOT_SENT/REJECTED/UNKNOWN and preserved as received; no inference from code or retryability. safe_message is scalar-valid Unicode and bounded by decoded UTF-8 bytes<=1024, not UTF-16 length or encoded escape-token length. Valid empty/delimiter/combining/supplementary text is preserved.
- Fresh scalar-only root/error DTO copies plus the result wrapper are frozen at every object level. No raw/parsed mutable object alias escapes. UNUSABLE is a frozen discriminator with no response/outcome/identity, so malformed or mismatched data cannot synthesize NOT_SENT, success or a new-ID retry permission.
- Source has no imports/effectful dependencies, callbacks, logger, fetch/IPC/process/storage/filesystem/environment use or retry/admission state mutation. Shape/correlation success proves neither sender authenticity nor noncommit/secrecy. Sensitive-looking text is deliberately not certified safe by its field name; trusted broker message selection/redaction is still required.

The generic duplicate/depth parser is private to this response path; no completed request parser extraction/refactor occurred. Whole-object parsing is acceptable only inside this8KiB helper and is not an authorization for unbounded HTTP/domain response parsing.

## Tests: nonvacuous safety checks and limits

144 collected cases include17 code rows, each asserting all3 outcomes and both booleans; closed/missing/extra/prototype-looking root/error members; v/ok/types; unknown/internal/domain codes; exact ID mismatch and opaque identity preservation; scalar-invalid strings; message1024/1025 bytes in ASCII/Korean/supplementary/combining forms; escaped message encoding; raw8192/8193 bytes and subarray preservation; malformed syntax/UTF-8/BOM/trailing data; immutable detached outputs and no-effect/uncertainty assertions. Parameterized case count is not the number of nested assertions.

The requested depth/duplicate concern is addressed:
1. Duplicate root/error/nested probes spy on JSON.parse and assert that the exact entire input text never reaches whole-object parse. Some nested probes also violate closed shape, but the pre-parse assertion proves scanner rejection occurred before that later condition. Raw/escaped equivalent keys include supplementary/prototype-looking names.
2. Depth probes place a valid nested value under an extra field. Closed shape eventually rejects all of them, but at depth12 whole input parse must be observed; at13 and deep300 it must not. This distinguishes the actual depth boundary from a vacuous extra-field rejection. Both array/object nesting are covered.
3. Oversize8193 input replaces TextDecoder with a construction trap and verifies it was not touched. Size rejection therefore cannot be credited merely to later syntax/type failure.

Frozen assertions use Object.isFrozen/failed Reflect.set at every object layer, mutate source raw/value and ensure returned UNKNOWN/ID remain unchanged, then assert separate calls produce fresh response/error objects. The unusable discriminator has no response/outcome. Effect tripwires temporarily cover fetch, console, IPC/Electron/desktop/process/storage; try/finally restores globals before final expectations. A valid UNKNOWN with sensitive-looking message remains UNKNOWN; bad correlation is unusable and does not call an effect.

These tests meaningfully verify the declared pure input boundary. They are not fuzz completeness, authentication/redaction tests, actual Electron/runtime routing or proof of an external operation's outcome. No new test was executed by reviewer.

## Actual recorded execution: exact original correlation

Original04 thread01a070d8-d6fd-7773-bb3b-64813e89e1d8, turn01a18ce2-7a38-78e1-b5ef-35a7bcb4d454. Both original command outputs read directly and compared exactly to their saved raw JSON output; MATCH/truncated=false/completed exit0/no session.

| Command, cwd C:/Dev/qa-visual-automation/frontend | UTC2026-10-30 start → end | Chunk/item | Recorded result |
| --- | --- | --- | --- |
| npm.cmd test -- tests/desktop-control-error.test.ts |13:00:57.1717874Z →13:00:58.5457995Z|2a9614 / exec-42a1e3cb-795c-402f-beb5-7fcaf9edeaeb|144PASS/1file/Vitest5.0.1/562ms/exit0|
| npm.cmd run typecheck -- --incremental false |13:01:05.2042551Z →13:01:07.8294502Z|b504a1 / exec-74da7e25-6123-46f4-b2fd-5ff26d313c52|separate typecheck PASS/exit0|

First test invocation and first typecheck passed; no rerun. Tool walls1.5034374000000001s and2.7360132s are distinct from runner duration and UTC intervals.
Original wrappers privately preserve NODE_OPTIONS, append only approved trace-r1 require, set QA_API_BASE_URL empty, restore both in finally. No inherited values printed. Sanitized spawn class/token trace alone does not identify binary/net-use exit/enforcer or resolve historical EPERM permanently. No ongoing session returned; no global host-process absence claim.

## Preserved inputs and limitations

17 protected+2 new source rows pre/post/current bytes/SHA256 MATCH. Source/test did not change after execution. Existing request-preflight/HTTP/API/pending/UI/package/config/setup/trace and architecture pins are preserved by this delta. Merely checking their identity did not reopen their completed review or rerun their suites.

Evidence root C:/Dev/qa-visual-automation/.orchestration/reports/FRONTEND-OCR-001-04-desktop-control-error-20261030-01:

| Evidence | Bytes | SHA256 |
| --- | ---: | --- |
| baseline-before.json | 3219 | 17cfd8c2ca0a933a473bcd9fbe4a1aad378374a15aebcfeec1f9dc8445ec3fb4 |
| source-before.json | 516 | 14100dd259104b057be05370239b1c832d2598378451fd8dc863e6242c37b43a |
| input-after.json | 3601 | 37b0bd95452848c35e0fa23ec1ecb0c01e36b405388e2ccedb8cc386ebc86119 |
| comparison.json | 3431 | 1678bc39a3f93973e416ec0bf7c676cfdcbb2744941ee79bec93062d21af1a53 |
| test-attempt-1.json | 860 | a9685d5f3c69b0bc7ab02867ca3b9366a83039c423b3f4a269f14fa3f7c9122a |
| typecheck-attempt-1.json | 440 | 9fb58f8b49bafd440ebb28f62d403c8579ede1451efcfb0c449f1eaf274c67e9 |
| discovery-denial.json | 13548 | c232cbcc70c37a60d0185bce6abf22d9d4ae81569d5b2156a9b16776763abbb1 |
| preparation-notes.json | 1004 | 45c5930f78771332101db2381f2e28419f23f4b0d890f9ca620c99d7ca9d7199 |

All eight evidence files and checked ancestors are nonreparse. baseline-before/source-before/input-after encode the full19 named input pins; comparison records identical rows and reviewer independently rechecked current bytes/hash. Config was hash-compared only, not used as proof of effective sandbox settings.

Owner's earlier broad filename discovery reached7 unrelated Backend temporary evidence directories and returned AccessDenied(os error5). This restriction is preserved in saved discovery-denial.json; reviewer did not revisit those paths or repeat that search. It was not a source/test-execution denial. Owner's oversized shared-state projection remains PARTIAL, not complete audit evidence. Hash-preparation ParserError happened before tests and was corrected once; it is not a test failure or permission refusal.

Actual current permission context is danger-full-access/never per session instructions; repository requested workspace-write/never is a different input. No sandbox_permissions argument, require_escalated inertia, config modification/hotreload claim, ACL or alternate-runtime bypass was used by reviewer. Own review files are within approved role ownership.

## NOT_RUN and PM disposition

Source shape acceptance is not trusted-broker origin/redaction, verified actual business outcome or dispatch authority. Main/preload/renderer routing, sender/origin/frame/generation, ID codec, domain/success schemas, retry/reconciliation/UI integration, pending/global ledger/admission and actual Electron/native/OS/DB/HTTP/browser/server/build/package/export remain separately unimplemented or NOT_RUN here. Malformed after-send data must retain the caller's existing mutation uncertainty; this helper creates no retry.

Reviewer performed only named docs/source/evidence reads, file metadata/hash/ancestor checks and relevant original04 command retrieval. Own NEW report/handoff only; product/test/shared4/master/06/07/package/config/ACL/install/delete/commit/push changes0. No test/typecheck/native/runtime/browser/DB/HTTP execution. Completed page/lease/checkpoint/request-preflight/DB-policy/transmission reviews not reopened.

PM may adopt this exact narrow source+recorded144/type result, then separately decide a concrete existing next scope. No new feature, chat/task or runtime/permission activation is issued. E7/DBclosureUNKNOWN/actual02 NOT_AUTHORIZED/Phase3 BLOCKED and historical UNKNOWN/failure/consumed rights remain. Delivery, adoption and actual future start stay distinct.

