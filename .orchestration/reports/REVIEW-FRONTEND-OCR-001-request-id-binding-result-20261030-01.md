# Shared request-ID actual binding — independent08 source/result delta

2026-10-30 / existing FRONTEND-OCR-001.
**ACCEPTED_COUPLED_SOURCE_AND_RECORDED_SELECTED_RESULTS / required corrections0.**
상/requested gpt-6.1-sol/high; actual unverified; branch/commit null/null.
Root/cwd C:/Dev/qa-visual-automation; original08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM01a06f36-8c18-7e01-8783-34f726415b9b.

## Accepted input and scope

Current cwd/liveAGENTS/08 prompt checked. Final owner report7157/d5bbce030dfe7e754947f3d65944a45132f0487069443b3ee010b9efc1747acc and handoff3507/cbb91e07ebc004edf2d82520dd36699091b671a599ef9326d11a0a849ea289ed whole-read/hash matched. Authority is the PM-adopted new supplement9249/8da565a5688fe1389cd5fff2b7aae55121cb96ef0de93a8aa8acda25454affd6 plus08 review3135/50632eee151a263942f671ecaf74e1b083e82bf4a8431053e652a31ce8c7b164. This is actual source/result delta review, not a contract rehearing or a claim original r3 already specified UUID grammar.

Accept the exact four existing-file changes and one new test, recorded selected83PASS and separate typecheck PASS. No required source or test correction found.

| Executed/current source | Bytes | SHA256 |
| --- | ---: | --- |
| frontend/lib/desktop-ipc-preflight.ts | 5345 | 97cecf3279a04b6a2b1a19a303b900f1b602f90d506f191f7a28883197917f31 |
| frontend/lib/desktop-control-error.ts | 5708 | 333d2f4975356088b176a89b2f205be3e9ce056117ac927cd0ca414e66be0ab4 |
| frontend/tests/desktop-ipc-preflight.test.ts | 10854 | f13425e40bdd1dda8140857205bf1d30437ee33c791799f172b425c5e91dd169 |
| frontend/tests/desktop-control-error.test.ts | 14773 | 7c3566acd132ce5ae42c33573770b04abe16d692eb8c8a97038709e4fd8c6845 |
| frontend/tests/desktop-request-id-binding.test.ts | 8986 | e1859a5e56e97b6bda312f60bf7b47f5db683c8fb8caa87373e18de8768830d0 |

## Actual shared binding and preserved semantics

Read-only before/current diffs of all four originals and full new binding test establish:
- One exported isDesktopRequestId(value:unknown) resides in the existing preflight module. It requires primitive string, length36 and lowercase ASCII hyphenated UUIDv4 with RFC variant8/9/a/b. Strict length prevents regex end-anchor final-newline acceptance; malformed embedded newline, other versions/variants, uppercase/nonhex/Unicode lookalikes and wrong types cannot pass.
- inspectDesktopControlRequest actually calls that predicate on parsed request_id, not only exporting an unused helper. The error module imports the same function and calls it on expectedRequestId; strict response.request_id===expectedRequestId remains. Since the expected string is canonical, exact echo equality also enforces the response identity without a second regex.
- Only request-id-codec was removed from PENDING. dispatchAllowed stays false, sender-origin-frame-generation/admission remain, and outside-slice retains domain-payload-schema. No business ID generation/rewrite/migration, new production helper, second codec, raw parser or public response schema was introduced.
- The error module's safe_message Unicode validator remains; it is not removed along with the no-longer-needed preflight ID Unicode routine. UNKNOWN/retryable/closed DTO/frozen/unusable semantics are retained.
- Both complete scanJson regions independently compare text-identical to their preserved originals, consistent with saved scanner-comparison. Action/code tables, raw byte/depth/message bounds and error correlation are unchanged outside the intended codec seam. Import direction remains pure and acyclic.

This is validation/correlation only, not authentication, authority, business idempotency, trusted redaction, admission or actual dispatch. Generator, success/cancel/result alias runtime implementations and external/persisted consumer compatibility stay separate. The earlier bounded consumer-search statement is not global absence proof; any concrete compatibility case still needs separate disposition.

## Fixture changes and nonvacuous assertions

Four before-*.txt copies match the exact prior accepted source/test byte hashes. Test deltas were inspected in full:
- Canonical default IDs and raw literal IDs replace old opaque/id fixtures in non-ID parser probes, including duplicate/depth/escaped-key cases, so those assertions are not short-circuited by the new codec.
- Old opaque-positive ID cases are intentionally changed to codec denials under the adopted supplement. Earlier129/144 results remain historical partial-scope acceptance, not retroactively FAIL or current full-suite PASS.
- Fatal UTF-8 six byte rows are moved into a string inside the allowed outside-slice payload with a canonical ID. The malformed bytes must still cause fatal decoding. An explicitly encoded U+FFFD payload remains structurally accepted, making replacement-decoding distinct from legitimate Unicode.
- Multibyte byte-length/view checks move from now-invalid Unicode ID to payload.note on mapping.get/mapping.set. Their exact64KiB/over-limit and256KiB behavior, JavaScript-length distinction, subarray confinement and input preservation remain. Changing the permitted field preserves the test's byte-accounting purpose rather than weakening it.
- CONTROL message Unicode/byte-limit assertions remain intact. A formerly normalized/opaque correlation case now asserts canonical success, invalid opaque denial, valid-but-different-ID mismatch and decoded escape equality.

New tests exercise the actual request→same-ID error chain for each permitted variant, different valid canonical IDs both directions, escaped canonical spelling and no normalization.35 invalid fixtures cover undefined/null/bool/number/array/object/boxed string, opaque/case/braces/spaces/newline/CRLF/length, nil/version/variant, Unicode/surrogate/NUL/nonhex. Boxed strings are rejected by the predicate and expected-ID input; raw JSON serialization turns a boxed String into a primitive, so those transport branches are explicitly excluded instead of asserting a false decoded-type property.

Remaining pending labels, outside-slice semantics, dispatchfalse, deep frozen error DTO, unchanged UNKNOWN/retryable, safe_message Unicode, and absence of response/outcome on unusable are asserted. Effect traps include crypto/log/network/IPC/process/storage during actual calls and restore globals in finally. No random generator is invoked.

## Selection: source grouping and runtime aggregate

Actual command in C:/Dev/qa-visual-automation/frontend:
npm.cmd test -- tests/desktop-request-id-binding.test.ts tests/desktop-ipc-preflight.test.ts tests/desktop-control-error.test.ts --testNamePattern "desktop request-id binding"

The original wrapper passes the phrase as one quoted argument. Full source titles and selection-manifest agree with the selector:
| File/group | Selected | Skipped this cycle |
| --- | ---: | ---: |
| New binding suite: variant4 + invalid35 + same-ID1 + decoded1 + pending5 + message1 + no-effects1 |48|0|
| Existing preflight ID groups: invalid10 + formerly opaque6 + UTF-8 payload6 + BOM/U+FFFD1 + byte/view1 |24|105|
| Existing CONTROL error ID groups: invalid-expected5 + nonstring5 + canonical correlation1 |11|133|
| Total |83|238|

Only the new suite describe and specific affected existing it titles have the prefix. The entire old describe blocks were not renamed. There is no missing changed ID-behavior group apparent in the source/manifest comparison. Shared canonical fixture adjustments in skipped general cases were statically reviewed but not executed; skipped does not mean those files are byte-unchanged.

Runtime reports3files/83passed/238skipped/321total, matching48+129+144 collected and the source count. The default successful reporter lacks a per-test trace, so named inclusion is supported by fixed source/quoted selector/manifest plus aggregate, not claimed as individually observed per-case logs. **238 skipped cases are NOT_RUN in this cycle**, not a fresh129/144 or full-suite qualification. Reviewer did not collect or rerun them.

## Original test/type result correlation

Original04 thread01a070d8-d6fd-7773-bb3b-64813e89e1d8, turn01a18d04-e13f-70f3-9bc2-1a2c9c3d3669. Both direct command outputs exactly equal their saved raw output, completedexit0/truncated=false/no session:
- selected test itemexec-b5cb8ff5-263d-4220-8cf1-5d02770afcbd, chunk6de755; UTC2026-10-30T13:39:07.8060630Z→13:39:09.3779294Z;83PASS/238SKIP;Vitest5.0.1/744ms.
- separate npm.cmd run typecheck -- --incremental false, itemexec-d687012f-e4af-4c67-ba41-d70b572a2d11, chunke73a30; UTC2026-10-30T13:39:20.4928341Z→13:39:23.3421060Z;PASS.

Each first invocation passed; no retries/overlap/session returned. Tool walls1.7094344000000001s/2.9787705s are distinct from runner duration and UTC intervals. Both wrappers privately preserve inherited NODE_OPTIONS, append only the approved trace-r1 require and set QA_API_BASE_URL empty, then restore in finally. No inherited values were disclosed. Sanitized trace class/token is not a historical EPERM cause/enforcer/binary identity resolution.

## Preservation and evidence

16 protected inputs and5 executed source pins match before/after/current. Original4 preserved copies match the prior source/test pins; these are deliberately different from the new executed versions. No claim that changed source files equal their old bytes.

Evidence root C:/Dev/qa-visual-automation/.orchestration/reports/FRONTEND-OCR-001-04-desktop-request-id-binding-20261030-01:
| File | Bytes | SHA256 |
| --- | ---: | --- |
| before-desktop-ipc-preflight.ts.txt | 5506 | 57193d96c53ddfa4eb2ba8b889604f0242f2c8f8e57593dbdf248e99d9e4e4ec |
| before-desktop-control-error.ts.txt | 5714 | 2993e3610a834dd343cbe6b44c8011911e91981f27a0db8782ce45f9d3254b4a |
| before-desktop-ipc-preflight.test.ts.txt | 10212 | a9e42043e11e3aa74ecc8f5f23d3956d406752d4bf1eae07f5f2625967cc2b5a |
| before-desktop-control-error.test.ts.txt | 14249 | b9726cafbc8c4ae585c5fcb1e31bd6b0df05bf13972f26f44fc6c93f6c3f4193 |
| baseline-before.json | 4016 | cb3755e7ad28e04471ecd05d275accda38ab61f33929fbb9189f0ba9517e8756 |
| source-before.json | 1098 | 1197913d3e354211adaed2e193c796ab47714def50a2c05895a022eaf6fd16c6 |
| input-after.json | 4032 | a3f9a0fecfe717e9ef1716f078cec32cb8f226fdffc65eca28ddedc657fff5c0 |
| before-copies.json | 887 | 478cd271f675482599b647c5474e96fa0ed49db744087e81158cc0726cf8fd99 |
| comparison.json | 1950 | 3c4f381ce78ce37faf55a137b289b0b2797f124be9451bec71d3a6f69fd5720a |
| scanner-comparison.json | 334 | c3a96379f35fe6a70ffc8fcffd6843ef2f875034a4aa9197841379a628bd7a74 |
| selection-manifest.json | 2932 | 5a42589daf8a0b83a86ceacc1068c71e54fc60c2c70e156ea4380584829eff04 |
| authority-read.json | 22839 | e53cd8097a27d50cb065d4e2a84cda02f42a222019c6d77ce4f11ff8ee4f5cfe |
| test-attempt-1.json | 1121 | 896062608435632f3ce81fbb5b238d0264c59d716ece7b98258ec49b44a452b2 |
| typecheck-attempt-1.json | 440 | c46224a67b5ee2d094f4c4d55452164eaecfa251cf7efdb2a6ee1d1602ca4af6 |

Evidence files/checked ancestors are nonreparse. The review's first metadata conversion tried to parse the entire baseline output, which also contains trailing bounded consumer-search text. That conversion failed and made that intermediate match computation invalid; it was not a source-pin mismatch or test failure. Restricting to the leading JSON array produced the valid21-row MATCH above. No product/test execution occurred in this correction.

## Limits and PM next step

This acceptance covers the coupled pure source and recorded selected results. It does not settle actual sender/origin/frame/generation, main/preload/renderer runtime, generator/entropy, domain/success/lifetime schemas, ledger/replay/global resources, admission, trusted broker messages or native/Desktop/Phase3 qualification. Source typecheck is not runtime authority.

Own NEW review report/handoff only. No source/test/config/shared4/master/other-role changes, no selected/full/type test rerun, no imports/runtime/browser/native/DB/HTTP/build/install/ACL/delete/commit/push. Named paths only; denied Backend directories, old permission audits and completed parser/lease/checkpoint/page/DB-policy reviews not revisited. Actual never context: sandbox_permissions omitted, no escalation/alternate runtime/config hotreload claim.

PM may adopt this exact source+83selected/type result and separately connect the next concrete existing requirement. New feature/runtime/permission execution not activated here; historical UNKNOWN/failure/consumed rights/E7/DBclosureUNKNOWN/actual02 NOT_AUTHORIZED/Phase3 BLOCKED remain. Delivery/adoption/actual next start are distinct.

