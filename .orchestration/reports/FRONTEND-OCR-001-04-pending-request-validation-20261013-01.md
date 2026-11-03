# FRONTEND-OCR-001-04-pending-request-validation-20261013-01

Task FRONTEND-OCR-001; owner04 Frontend; revision pending-request-validation-20261013-01.
Status READY_FOR_REVIEW (owner submission only). PM intake and08 independent delta review pending.
Root C:/Dev/qa-visual-automation; 2026-10-13 Asia/Seoul. Branch/commit: null/null (no commit created).
Difficulty MEDIUM: bounded restore-state validation whose failure can lose an unresolved request identity.
Owner/support requested gpt-6.1-sol/medium; actual unverified.
Activation: .orchestration/handoffs/PM-frontend-pending-request-validation-20261013-01.md.

## Problem and change

Old JSON.parse(raw) cast trusted valid JSON with invalid runtime shape. Stored null could mark storage ready while leaving no usable pending request, enabling a fresh request identity; invalid arrays/fields could become retry payloads.

Changed frontend/components/screenshots.tsx and added frontend/lib/pending-ocr-request.ts:
- Validate closed request object, protocol1, canonical UUIDv4, ASCII profile ID1..128, optional non-null closed verification object, finite JSON-number thresholds0..100 with at most2 decimal places, review<pass using95/85 only for comparison, and Unicode validity.
- Return the parsed payload without defaults, coercion, profile substitution, migration or generated identity.
- Restore distinguishes absent key from empty stored string; clears stale in-memory pending and holds storageReady=false until validation succeeds. Invalid/unreadable state displays preservation/blocking guidance and blocks create/retry.
- Only new requests write sessionStorage. Explicit retries preserve original stored bytes, original ID and payload, including profiles no longer listed. 503 ambiguous response keeps pending state and original bytes.
- Prior accepted storage guards and definitive-response cleanup remain unchanged.
- The separately approved fieldset condition creating || !storageReady || !!pending was already present in the before snapshot/current file; no duplicate write was necessary on resumption.

No API/schema/backend/worker/dependency/lock/shared4 changes. Existing frontend/tests/prototype.test.tsx preserved byte-for-byte.

## Test attribution and actual verification

Test-only support Mencius 01a13596-38bc-7473-a890-cb85aa9a19f7 exclusively authored new frontend/tests/pending-ocr-request.test.tsx. Parent reviewed it, requested exact-byte preservation assertions after the retry-write change, and executed checks. Support ran no tests/typecheck and is closed. NEW79 cases:63 invalid parser inputs,10 valid payloads,6 UI behavior cases. Existing prototype6 regressions included. API methods mocked; unexpected fetch rejected and asserted unused.

Fixed source/purpose cycle: npm.cmd test -- tests/pending-ocr-request.test.tsx tests/prototype.test.tsx; cwd C:/Dev/qa-visual-automation/frontend.
- Invocation1: exit1, config startup error [plugin externalize-deps] Error: spawn EPERM. Tests NOT_RUN; permission/environment failure, not product assertion failure. Recorded, no bypass or unapproved repeat.
- User explicitly approved this exact command through permission-approved execution once. Invocation2 require_escalated: session3062; polled existing session only; exit0, Vitest5.0.1,2 files/85 tests PASS,20.27s. No further execution.
- npm.cmd run typecheck -- --incremental false: invocation1 exit0 PASS; no incremental-cache output.
- git diff --check -- frontend/components/screenshots.tsx: exit0 PASS, informational LF/CRLF warning.
- Compared current screenshots.tsx against own before snapshot, preserving pre-existing changes.
- Full suite/build/native/backend/browser/live OCR/DB/service/installation NOT_RUN: bounded restore/retry UI change; activation explicitly excludes build and live execution. No deployment/push/deletion.
- Read-only mistaken paths backend/app/schemas/ocr.py and frontend/vitest.config.ts were absent; corrected to verification.py and vitest.config.mts. Neither was a test or permission failure.

Logs are JSON records of actual tool output in matching evidence directory:
vitest-attempt1.json; typecheck-attempt1.json; vitest-approved-attempt2-start.json; vitest-approved-attempt2-final.json.
No old UI43 PASS/acceptance or consumed cycles reused.

## Pinned inputs and outputs

| Path | Bytes | SHA256 |
| --- | ---: | --- |
| AGENTS.md |15721|99145b016db5b87c3f37bddd9bda2d8118d57ec0a626b433773bc4b4c38e89be|
| Activation handoff above |4025|11f6390dabe32eeb7147c783e1170fd35eda64b4ffdd14e1cb54688736996934|
| docs/architecture/phase-3-ocr-contract.md |56878|478fafdcf7d3876f9437137e382d41872f100dad40206a280da7551283e8dd44|
| backend/app/schemas/verification.py |9056|957b8950aa65bff2e8a767dbefc480fcb53db4e5421001ca2b638e3c6805f49c|
| frontend/lib/types.ts |9859|9b2168f035a08edaacb82dd6c47b1127eadac565249b4cbc08735b5bcc052757|
| frontend/components/screenshots.tsx |30145|26e0818ff54c87f5395a7e4ba950cf63aa83bf95d6242f9facaa55ed3c18cd29|
| frontend/lib/pending-ocr-request.ts |2170|dd1171237c4e77143ffa14abd4a418df71aac40bdf80d154a4e5cc21fe80f175|
| frontend/tests/pending-ocr-request.test.tsx |13936|376d0a87363be61f4d8d9b2c3c097ab2d850424739c6e5f3e16729db1079b375|
| frontend/tests/prototype.test.tsx (unchanged) |13884|8a77e18bf50ffaf12bade08d37f2708b1d314a3e88fac09a632217a7c65cbca9|
| evidence/screenshots.before.tsx |29969|52b6029375096475178cdd33b0a9ceb8172191d3948216df67f811c5a0f52ffb|
| evidence/vitest-attempt1.json |3649|7ff308326d0fa3e20741ec918a2bf1d6237e1f6bdf1c6e47579bfa15d753d4d1|
| evidence/typecheck-attempt1.json |209|910f4ed4e8c99b226cf23669d3a40cad87168515b7686e1657cd283e3e4ba89b|
| evidence/vitest-approved-attempt2-start.json |302|8d165ac4a518c1e1506bbae044245a4b132ebdc41cff0b1d003968a12c4e1a01|
| evidence/vitest-approved-attempt2-final.json |281|705d17a3208f3b6da24feade086d9c1752542f795b3de15f16fbf382b3360e29|

evidence/ denotes .orchestration/reports/FRONTEND-OCR-001-04-pending-request-validation-20261013-01/.

## Remaining gate

No outstanding implementation/test blocker. PM intake then08 independent new-delta review required; owner does not self-accept. Phase3 IN_PROGRESS/fullQ0 NO_GO/product12AC NOT_RUN/live0 unchanged. Real storage/browser/API/native behavior beyond mocked UI tests is not claimed.
