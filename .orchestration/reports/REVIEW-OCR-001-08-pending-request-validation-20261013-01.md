# REVIEW-OCR-001 /08 — pending OCR request validation delta

2026-10-13 Asia/Seoul. Root C:/Dev/qa-visual-automation. Review revision pending-request-validation-20261013-01. Existing08, MEDIUM/requested gpt-6.1-sol/medium; actual unverified. Branch/commit null/null; Git NOT_RUN.

## Decision and authority

**CHANGES_REQUESTED**, SOURCE+SYNTHETIC review only. One blocking finding **P2 / PRV-01**. No product, live-browser, API, native OCR, installation or Phase3 acceptance.

PM01 assigned the new FRONTEND-OCR-001 /04 restore/retry delta, not reopening completed UI, adapter or composition reviews. Activation/liveAGENTS/role08 and whole Owner pair read efb4db. Four exact pending_request_ui shared projections f7ef74 agree IMPLEMENTATION_UNDER_REVIEW/SUBMISSION_RECEIVED_PINS_VERIFIED; independent reviewer08 IN_PROGRESS/ACTIVE_TURN_OBSERVED, turn01a1359f-eb25-7ec2-ad80-a3e1398f3ed5, live_authorized=false. PM alone remains shared writer. Existing Owner test support is reported completed/closed; no duplicate support, new chat, source correction or04 direct reactivation performed.

## Blocking finding PRV-01 — P2: reject duplicate keys before collapsing saved JSON

Primary location **frontend/lib/pending-ocr-request.ts:16**. Related helper18–28; screenshots.tsx:153/167/169/173; tests/pending-ocr-request.test.tsx:41–78/119–125.

The approved request contract explicitly rejects duplicate JSON keys (docs/architecture/phase-3-ocr-contract.md:24–26). Current Backend enforces that independently of the Pydantic shape: backend/app/api/middleware.py:132 selects decode_strict_json for verification creation; backend/app/validation/unicode.py:40–60 rejects duplicate decoded object keys. Frontend recovery instead calls JSON.parse(raw), which collapses duplicates with the last value winning before onlyKeys, UUID, profile, numeric or Unicode validation can inspect the lost members. Object.keys and validateUnicode cannot recover that information. A reviver alone would likewise operate after duplicate collapse.

Literal counterexample, reasoned statically and **NOT executed**:

```json
{"protocol_version":1,"client_run_id":"11111111-1111-4111-8111-111111111111","client_run_id":"22222222-2222-4222-8222-222222222222","profile_id":"synthetic-ui-profile"}
```

Current source path: JSON.parse retains only the second UUID; all remaining keys and values satisfy helper18–28, so screenshots153 marks storageReady and restores that payload. Explicit retry167 selects it,169 preserves the raw storage string, and173 invokes createVerificationRun. Unchanged api.ts:58/94–95 then JSON.stringify serializes the collapsed object without duplicates, so Backend's strict duplicate-key rejection no longer sees the invalid original representation. Raw-byte preservation alone therefore does not ensure invalid saved state remains blocked: recovery has silently chosen one of conflicting stored identities and can send an unintended request. The same defect affects duplicate profile_id, nested thresholds and escape-equivalent member names; overwritten invalid values also vanish before Unicode/shape inspection. Ordinary app-generated JSON.stringify records are not asserted to contain duplicates; the defect is the assigned malformed/corrupted saved-state boundary.

Required smallest correction: detect and reject duplicate **decoded** member names at every object level in the raw saved JSON before adopting a parsed payload, honoring JSON strings/escapes/nesting. Preserve the original string, do not select a first/last value or normalize/migrate storage. Keep storageReady=false and create/retry blocked on detection. Preserve existing valid exact replay and other storage guards. Implementation stays with04 under PM coordination; no dependency/parser policy change is granted by this finding.

Required focused regression evidence: raw literal duplicate client_run_id (including distinct valid UUIDs), profile_id and nested verification threshold keys; escaped aliases such as client_run_id and \u0063lient_run_id; identical-value duplicates must still reject. At least one duplicate-key UI recovery case must assert visible error, both submission paths unavailable, no API/UUID/storage-write/removal and exact raw bytes retained. Do not construct these cases only through JSON.stringify(object), which erases duplicate members before the test starts. Add to the existing invalid parser matrix and retain valid exact-replay regression. No reviewer reproduction, test execution or extra-cycle approval is issued here. PM determines the necessary correction/verification activation without resetting the consumed original cycle.

## Other delta assessment

- Helper1–30 fully read. For unique-key JSON, closed non-null/non-array object, protocol1, 36-character case-insensitive hyphenated UUIDv4/version+variant, profile ASCII grammar1..128 and optional closed non-null verification are consistent with the referenced schema/type. The anchored profile match is checked against the entire string, including trailing newline rejection. Number thresholds reject boolean/string/null/nonfinite/out-of-range and more-than-two-place values after ordinary JS parsing; default95/85 is used only for review<pass comparison. Return preserves the parsed object, optional omissions and original UUID spelling rather than adding defaults or generating identity. These unique-key checks do not resolve PRV-01.
- Screenshots144–190 restore/submit/render boundary read in full; whole before/current lines compared eeb10d. Exact line differences are one added helper import, replacement restore effect and retry-write guard. The disabled fieldset condition was already in the before snapshot; no new claim is made for its earlier implementation. Restore now clears stale pending, distinguishes absent key from empty raw string and only sets ready after successful parse. Catch does not delete or rewrite invalid storage. Submit164 checks readiness before clearing error/UUID/network work, and retry uses pending rather than selected current profile/thresholds. Retry169 no longer rewrites storage; successful/definitive cleanup and ambiguous ApiError behavior174–179 are unchanged. No unrelated delta was identified by this named snapshot comparison.
- Backend request schema1–68, common Closed/Unicode boundary, TypeScript request98–103 and relevant accepted contract sections/UUID/replay clauses inspected. No API/schema/backend change is required for PRV-01; this is a frontend recovery contract mismatch, not a request to relax Backend rejection. Native runtime readiness and original screenshot/expected data remain out of scope.
- New tests1–221 fully read across bounded outputs; existing prototype.test.tsx fully read eeb10d. Static matrix count63 invalid parser+10 valid parser+6 UI cases=79 new; unchanged prototype6 gives85 total. Cases meaningfully exercise malformed/wrong-shaped state, no side effects/ID generation, finite/type/range/order thresholds, literal expected valid payloads and omission. Four UI invalid shapes exercise repeated form submission despite disabled controls; available/retired-profile explicit retries compare full argument arrays, original stored whitespace/key ordering and unchanged storage after503. No duplicate-key raw case is present, so saved85PASS does not cover PRV-01.
- api methods are spied/mocked, fetch rejects unexpected traffic and is asserted unused after cleanup. Storage mocks observe calls; positive replay uses a mutable saved string, catching accidental retry rewrites. Old prototype6 covers read throws/invalid JSON, unavailable profiles, write failure, successful202 cleanup/navigation and persisted failed-run display. No real browser quota/security state, actual sessionStorage persistence across reload, Backend request handling or OCR is qualified by these mocks. Fixture IDs outside client_run_id are synthetic; no real API was invoked.

## Saved Owner verification — attribution, not reviewer rerun

Owner fixed command: `npm.cmd test -- tests/pending-ocr-request.test.tsx tests/prototype.test.tsx`, cwd C:/Dev/qa-visual-automation/frontend.

- Invocation1 saved chunk487f0a: exit1, config startup `[plugin externalize-deps] Error: spawn EPERM`; tests **NOT_RUN**, not failed product assertions. No claim about its underlying permission/environment cause beyond the recorded error.
- PM delegation explicitly attests it directly read human approval01a1359b-9d3a-7603-875e-bd2ed42c1f9c for this exact command once. Invocation2 approved startc2320e/session3062, final013cfa exit0: Vitest5.0.1,2 files/85PASS, duration20.27s. Independently read/pinned saved outputs, not a replay of the invocation or independent inspection of the approval UI. Exact-command approval is not blanket rights or an unconsumed future retry grant.
- Typecheck `npm.cmd run typecheck -- --incremental false`, saved3d908b exit0, output `tsc --noEmit --incremental false`. PASS is Owner-attributed; no reviewer typecheck or cache creation.
- Owner report additionally attributes git diff --check exit0 with LF/CRLF informational warning; no standalone saved log for that command was among the14 pinned entries, so no separate reviewer execution/independent command-result verification is claimed.

All four named tool-output JSON records were read. Start/final command/session association follows the saved start plus Owner report; the final record has aggregate85PASS, not a per-case XML inventory. Test counts also agree with static matrices, but there is no claim of independently authenticated host telemetry, complete child environment capture or full dependency/startup qualification. Vitest config/package scripts/setup inspected read-only: jsdom and targeted explicit files; successful run selected two files, not the integration lane. Full suite/build/native packaging/live browser/API/DB/service/install NOT_RUN by activation.

## Exact input/evidence pins

9d62bb independently verified Owner pair plus all14 Owner-table entries, in-root resolved regular files/full-ancestor nonreparse, exact bytes/SHA256. These are current named files and Owner before snapshot, not reconstructed Git/history. All paths relative to root; E means .orchestration/reports/FRONTEND-OCR-001-04-pending-request-validation-20261013-01/.

| Path | Bytes | SHA256 |
| --- | ---: | --- |
| .orchestration/reports/FRONTEND-OCR-001-04-pending-request-validation-20261013-01.md | 6263 | 74e8121315e8793c9f1b2cefb0ded92435207d63d6cc3ff51434dfdc3627f3a2 |
| .orchestration/handoffs/FRONTEND-OCR-001-04-pending-request-validation-20261013-01.md | 2280 | ca50a6bec3400c4b554e7e5b93451915ef7d2510a8894f69062db4100f17118d |
| AGENTS.md | 15721 | 99145b016db5b87c3f37bddd9bda2d8118d57ec0a626b433773bc4b4c38e89be |
| .orchestration/handoffs/PM-frontend-pending-request-validation-20261013-01.md | 4025 | 11f6390dabe32eeb7147c783e1170fd35eda64b4ffdd14e1cb54688736996934 |
| docs/architecture/phase-3-ocr-contract.md | 56878 | 478fafdcf7d3876f9437137e382d41872f100dad40206a280da7551283e8dd44 |
| backend/app/schemas/verification.py | 9056 | 957b8950aa65bff2e8a767dbefc480fcb53db4e5421001ca2b638e3c6805f49c |
| frontend/lib/types.ts | 9859 | 9b2168f035a08edaacb82dd6c47b1127eadac565249b4cbc08735b5bcc052757 |
| frontend/components/screenshots.tsx | 30145 | 26e0818ff54c87f5395a7e4ba950cf63aa83bf95d6242f9facaa55ed3c18cd29 |
| frontend/lib/pending-ocr-request.ts | 2170 | dd1171237c4e77143ffa14abd4a418df71aac40bdf80d154a4e5cc21fe80f175 |
| frontend/tests/pending-ocr-request.test.tsx | 13936 | 376d0a87363be61f4d8d9b2c3c097ab2d850424739c6e5f3e16729db1079b375 |
| frontend/tests/prototype.test.tsx | 13884 | 8a77e18bf50ffaf12bade08d37f2708b1d314a3e88fac09a632217a7c65cbca9 |
| E/screenshots.before.tsx | 29969 | 52b6029375096475178cdd33b0a9ceb8172191d3948216df67f811c5a0f52ffb |
| E/vitest-attempt1.json | 3649 | 7ff308326d0fa3e20741ec918a2bf1d6237e1f6bdf1c6e47579bfa15d753d4d1 |
| E/typecheck-attempt1.json | 209 | 910f4ed4e8c99b226cf23669d3a40cad87168515b7686e1657cd283e3e4ba89b |
| E/vitest-approved-attempt2-start.json | 302 | 8d165ac4a518c1e1506bbae044245a4b132ebdc41cff0b1d003968a12c4e1a01 |
| E/vitest-approved-attempt2-final.json | 281 | 705d17a3208f3b6da24feade086d9c1752542f795b3de15f16fbf382b3360e29 |
| frontend/lib/api.ts | 11838 | d6ef85996af23b93736d4fbfd09117ef24a6e3f2011edfbe17a80d65b0d356e5 |
| backend/app/schemas/common.py | 1856 | a0cd2b474d7ec0aa057836135b8c6411eada0e1c5793595c69fbf0cbb615d404 |
| backend/app/validation/unicode.py | 2559 | d4fd33bfbda753263f6f892bb9b19b652d96e71c4202a8cc8e29be2989880e1b |
| backend/app/api/middleware.py | 8199 | f18cb5f41047126067a6ec174b3190215eae471df15201deb55b526e3cfa7fa5 |

Additional current ancillary pins9d62bb: vitest.config.mts265/bf3d742a3447fdb1cb11d3864801a52bb0bb1bb95f2257e020ec414d10f8e6b9; tests/setup.ts241/1cf89837ad34176d1b92154f69be7cdcbdc2b9cb12e5b1480f4fbf9c18fc5513; frontend/package.json793/d0fc3711f372c21581a66757133f2171f34c05d5f6331f1b39db0a17956198bd; docs/prompts/08_reviewer.md2740/28384182d4a24d51f09bc4b62809bdfae68889e9efd21c72b520abd72caab951; handoffs/TEMPLATE.md261/c96c6986488e95cc0ef5042fdaa6f6568cfa37fafce4bc2de75ad595876d3b8f (last path under .orchestration).

## Actual reviewer checks, limits and next owner

Actual read-only PowerShell Get-Content/rg/Compare-Object/Get-FileHash inspections: efb4db activation/policy/role/whole Owner pair; fd8d04 helper/new tests/schema plus overly large shared-file search output; b0721a/c86acd bounded test/schema/restore/API/type/contract/common/log reads; eeb10d before/current line comparison, whole old prototype tests/config/package and exact request/replay API clauses; b474da/c92b50/f7ef74 strict duplicate decoder/current Backend wiring/setup/four bounded shared projections;9d62bb input/evidence pin audit and own-target absence. All returned shell exit0. Large outputs were truncated; required code/test/log portions were subsequently read in bounded slices, and conclusions use those slices, not omitted data. Whole shared YAML is not JSON: caught projection parse failures were corrected by extracting only its exact embedded pending_request_ui object. Two guessed Backend paths middleware.py and routers were absent during rg; no denied-path access, retry/bypass or test failure was inferred. No support was needed or created.

Only NEW own reports/handoffs/REVIEW-OCR-001-08-pending-request-validation-20261013-01.md may be written. Own pair sealing/full readback and final input stability are recorded by actual subsequent tool results and sealed-result message, not a prospective PASS/self-referential hash. Reviewer behavior/tests/typecheck/import/compile/AST/Python/Node/browser/native/API/DB/build/install/process/host/model/security/settings/automation/Git/deletion **NOT_RUN/0**; static shell file reads are not behavioral tests. No Owner files/shared4 modifications, broad denied-folder discovery, old consumed-cycle reset, new chat or later-role activation.

Next owner PM01 thread01a06f36-8c18-7e01-8783-34f726415b9b: intake this exact review pair and coordinate04's minimal duplicate-key correction and narrowly related regression under existing gates. Do not mark this revision accepted based on85PASS. No frontend correction/retest is performed or directly activated by08. Prior completed reviews/acceptances and historical Owner evidence remain unchanged; Phase3IN_PROGRESS/fullQ0NO_GO/product12ACNOT_RUN/live0 persist. Saving, delivery, PM adoption/correction activation and later actual completion remain separate.
