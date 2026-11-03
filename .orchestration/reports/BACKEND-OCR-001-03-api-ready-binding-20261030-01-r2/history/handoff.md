# BACKEND-OCR-001 /03 — binding revision r1 handoff

2026-10-30 Asia/Seoul. Three narrow review fixes implemented; revised source/fake preparation submitted for independent re-review. Imports/compile/collection/pytest/product-parser/harness NOT_RUN; actual validation starts0. Requested gpt-6.1-sol/high, difficulty high, actual unverified; PM gpt-6-astra/medium unchanged. Branch/commit null/null. Original owner01a06f50-21ad-7d41-9c55-676bf7d3d4fd; existing PM01a06f36-8c18-7e01-8783-34f726415b9b.

Whole-read report C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-api-ready-binding-20261030-01-r1.md — 10551 bytes/SHA256 aa4fcd4fb7437a4df63dd5e472310250e27b2ae61d2ac22276ce6e0ee75b0ed2. Read it with this handoff before continuing. Authority is PM's existing-thread three-fix activation after REVIEW-OCR-001-08-api-ready-binding-source-20261030-01 CHANGES_REQUESTED; reviewer report3732a14b2d23f7de7ec40a7b1326ca9e55855654554217246dbf19468d114bfb and handoffc23d756585e7bb8eedae5a8a46e82e48068f95a077b95de762bb6bddccc0c7d6 whole-read/hash MATCH. Accepted design CLOSED_DESIGN stays closed; source/fake acceptance is pending.

## Completed correction and preservation

- FINISH-001: catch BindingRejected at the post-storage record writes and publish immutable control-owned TERMINAL null UNKNOWN/STORAGE_OBSERVATION_UNKNOWN, with no gate retry or repeated cleanup/dispose/listener. New regression checks the second storage probe/record-lock boundary, terminal diagnostics, detached repeated results and exact no-retry/once-cleanup counts.
- IMPORT-001: explicit inert asyncio/ssl imports precede socket.socket tripwire installation; effects traps are retained. Cold-child initialization/callback reachability are not yet executed.
- COVERAGE-001: actual registered do_connect connector-before-handle raise and returned-handle identity/handoff failure. Returned-handle coverage has four cases across proof/handoff and closed/raise owner-close. Assertions preserve original counters, first diagnosis, close0 or close1, success/UNKNOWN closure and no sql_finished/busy release from uncorrelated error callbacks. No retained gate/matrix change.

Three live owned files changed; caller-binding.ps1 unchanged:

| Absolute source path | Bytes | SHA256 |
| --- | ---: | --- |
| C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/runtime-binding.py | 28091 | fe19949231fe7c15c60cb4db77fb1b1d70445ec3113b2cc638142a8a58ceb112 |
| C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/caller-binding.ps1 | 2336 | 31cb205fa4b700d736c550aac11386cda4c40e0b99553ac80e6ffc250f219ef0 |
| C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/validate-binding-fake.ps1 | 8404 | fdf206891fbc567a791a09353fa1ad009dd2b23abc7278275cda73c61d191112 |
| C:/Dev/qa-visual-automation/tests/backend/test_prototype_ready_runtime_binding_delta.py | 28977 | 43fb73a359ef907a5345158592d87022f25261f25dbe03c9a900b7a7a6aaf881 |

Before edits, exact original four files/candidate/report/handoff were copied with CreateNew to C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-api-ready-binding-20261030-01-r1/history/ and each original/snapshot hash matched. history-pins.json in its parent1632/SHA256 9dfddf332e1196c553c69815dcd1312c9264a469a1aff286058e621b5580d3a2 records seven snapshots. Old candidate8ddf8a768fcbc3b6c380c6961ce6cd42d244f4c7bb269526b46a21fb26e2d4e1 and original report/handoff remain unchanged at their original paths. Old candidate activation is HELD, not authorized for revised live source.

## Revised fixed candidate — NOT_RUN

C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-api-ready-binding-20261030-01-r1/candidate-pins.json — 7780 bytes/SHA256 b840ff1017cc0e7a6eb9cbe3970bcdd6713ac974d9e606863e218b64c126a6eb. Original26 input paths retained with only three new source hashes, unchanged23 MATCH; two reviewer documents added, total28 public regular/nonreparse inputs. Planned26 functions/five finite parameter groups/37 pytest cases and25 parent assertions; none collected or run.

Future exact payload, still NOT_RUN:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/validate-binding-fake.ps1' -PinsSha256 'b840ff1017cc0e7a6eb9cbe3970bcdd6713ac974d9e606863e218b64c126a6eb' -ActivationSha256 '<PM_EXACT_R1_FAKE_ACTIVATION_SHA256>'
exit $LASTEXITCODE
```

Fixed executor C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe, loginfalse, cwd C:/Dev/qa-visual-automation. Outer PS1+fixed Python child1; additional PS0/old matrix0/nine exit fixtures0/actual runtime0. Child argv C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_prototype_ready_runtime_binding_delta.py --tb=short.

Retained environment hash2de517776cb3a8527433dc0b4737884550ba5c8705b2e5cf0d6eb037c493ca99 is not a new environment observation. Clear child env then allow only pinned Windows9 plus disable-autoload/no-bytecode/empty pytest options/plugins; execution drift STOP. Monitor remains20s+3s/512-char reads/4096 retained per stream/10ms/owned-handle kill<=1. Unknown exit/drain STOP/no overlap/no retry; no hard OS/tree guarantee. Compare actual outer exit/output/receipt after execution.

Harness now binds PM-owned C:/Dev/qa-visual-automation/.orchestration/handoffs/PM-binding-fake-activation-20261030-01-r1.json and the new r1 evidence directory. Required activation hash, scope BINDING_FOCUSED_FAKE_ONE, execution_authorized booltrue, exact pins_sha256, maximum_this_dispatch=1, attempt=1,32 lowerhex grant_id. Future fake-01.claim/result live in the r1 evidence directory; CreateNew claim precedes tests. None authored by03. No claim consumption/reset or automatic retry; sufficient first PASS stops. No user reapproval question is needed.

## Actual checks, blockers and next owner

Actual work: text reads, matching hashes and byte snapshots, bounded source edits/inspection, rg function/parameter listing, public metadata/nonreparse comparisons and new metadata publication. Initial metadata script9b5c9d failed before candidate write due array construction; corrected explicit-path script9cf3b0 exited0. Product/test execution0; this metadata correction consumed no fake allowance. All37 pytest and25 parent assertions remain NOT_RUN.

No accepted sources/history/shared4/other-role edits, old blocked searches, DB/HTTP/credential/host/nativeOCR, install/ACL/security/delete/commit/push/deploy. Deletion was unnecessary; exact internal/recycle and external explicit-permission policy remains. actual01 CONSUMED/readiness FAIL/DBclosure UNKNOWN, original check49 unchanged, actual02 NOT_AUTHORIZED, Phase3 BLOCKED. This revision does not qualify real caller/app/driver/termination.

Next PM: minimum independent re-review of these three deltas/new pins, then exact fake activation, designated bounded execution and independent result review. No design reopening/new agents/chats/duplicate assignment; completed support reused. MD-first safe checkpoint at submission: current writer stops, no process/product approval wait transferred. Any necessary successor must whole-read this pair/pins, preserve history/consumed rights/NOT_RUN and coordinate PM registry/single writer. No successor created. Delivery success, actual reviewer start and completion remain distinct.
