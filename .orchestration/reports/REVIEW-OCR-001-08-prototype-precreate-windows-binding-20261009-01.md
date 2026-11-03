# REVIEW-OCR-001 /08 — Windows PRE_CREATE binding independent review

Completed 2026-10-10 Asia/Seoul. Revision `prototype-precreate-windows-binding-20261009-01`; unchanged purpose/cycle across date rollover and review resumption.
Root `C:/Dev/qa-visual-automation`; reviewer08; next owner PM01. Branch/commit null/null.
Difficulty HIGH: Win32 signatures and handle identity, uncertainty invalidation, bounded subprocess receipts and accidental live boundaries. Requested gpt-6.1-sol/high; actual unverified. PM-only Astra rule does not apply. No new subagent; completed Copernicus/Popper/Epicurus remain closed.

## Decision and scope

**ACCEPTED_SOURCE_FAKE_WINDOWS_BINDING_ONLY**. Blocking findings `[]`.

Acceptance covers the pinned concrete Windows method source, explicit fake orchestration and independently inspected saved Owner fake-test evidence. It is not native ABI verification, current physical node/runtime observations, authenticated provenance, full guard readiness, execution authorization or product acceptance. **NOT_READY_LIVE_PACKET** remains.

PM directly activated and resumed ONLY the unfinished existing review. Live AGENTS, role08, activation and exact Owner pair were read. Current four shared records agree at `q0_management_preparation_20261005.prototype_first_cut_20261009.integration_preparation.windows_precreate_binding`: INDEPENDENT_REVIEW_IN_PROGRESS; reviewer08 IN_PROGRESS / ACTIVE_TURN_OBSERVED, resumed turn01a1213e-23b2-7043-9c96-452203c1c808; live_authorized=false (7af144, exit0). Earlier wrong-level projections returned null and were not used as evidence. PM remains sole shared writer; this review does not adopt its own result into shared state or activate later work.

Accepted guard/contract/collector reviews remain closed, unchanged dependencies. No integration into exact SyntheticTransport/full guard input was authorized or performed. Only this new own report and matching handoff are written. No product/Owner evidence/dependency/shared-state edits.

## Independently checked exact pins

Paths below are relative to the root. Read-only check ad8bce exit0 matched **5 submission pins + 10 attempt live-input pins + 18 manifest evidence pins**, 31 unique files. Every checked file was regular and its complete ancestry through the volume root nonreparse before hashing. Source/test snapshots match the actual final inputs. All 18 manifest entries were checked, not merely counted.

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
| .orchestration/reports/OCR-001-05-prototype-precreate-windows-binding-20261009-01.md | 16886 | e5f94890960525adfd48088a57584455bd8a93a436c874c3dc3fc5cf891e8351 |
| .orchestration/handoffs/OCR-001-05-prototype-precreate-windows-binding-20261009-01.md | 7882 | aac01135c2968ed53a42ff5f795e7abc57a638243748b87b140d0324f668fecb |
| worker/ocr/preparation_windows_binding.py | 27063 | 9338f17a131131448faa6971c980d3dc6195fdc891dd4a0d9c6b05a91b7ba3be |
| tests/ocr/test_preparation_windows_binding.py | 46462 | fd764fff146aa4171ab5dc19a77a56b517131707d63993209b5c722ff6b040d8 |
| .orchestration/reports/OCR-001-05-prototype-precreate-windows-binding-20261009-01/evidence-manifest.json | 4444 | e7dd76b2bf7210152ca254f07511c3bc902b1f2ffb2ef862490218bbb5789ec2 |
| worker/ocr/preparation_guard.py | 20910 | 18bd7a2496a9122dd04e516cdb30dbbe7c2c981262804253949a2931e781a294 |
| worker/ocr/preparation_collector.py | 10828 | 2d5827037738657c9699491b09d61e2bead910e4e3cbd793aa2cd6b9687195e2 |
| docs/architecture/ocr31210-candidate-preparation-20261009-01.md | 30357 | 3dd2f191eed9288decfee9cf5975afc69bbb9287e998a7d677053ec7f37f1d0f |
| AGENTS.md | 15721 | 99145b016db5b87c3f37bddd9bda2d8118d57ec0a626b433773bc4b4c38e89be |
| .orchestration/handoffs/PM-precreate-windows-binding-activation-20261009-01.md | 6368 | ce9f44560e4bddf1c9904c15ed53522b2d1f6dbd83ef5198395382e816725c3a |
| docs/prompts/05_ocr_verification.md | 2682 | 564238023e5c7ae3de5c4f1fe76ee107394516d4a58b36540ee3e493ebfe8e17 |
| pyproject.toml | 1064 | 55aff766409ac914d161f7c42ddfda7e8a8f8d80213791af6b23fe595423ce57 |
| worker/ocr/__init__.py | 697 | 4c407a0ab19db1821c7327aed0b206c3d6e36adca896d4fa3af2b844f008ce91 |

The pinned manifest enumerates initial source/fixed inputs, cycle plan, prealignment test, support/deviation record, final source/test, attempt01, log/XML and verification. It remains authoritative for the exact reviewed evidence set; no broad inventory was needed to verify it.

## Independent source assessment — PASS_STATIC_REVIEW

Complete source and test reads from the first review segment were retained; this resumption reread the whole final source and receive/gate/FFI-test tail. No Python import, AST evaluation, fake method invocation or behavioral test was executed by reviewer.

| Area | Assessment and claim boundary |
| --- | --- |
| Default/native gate | Only module-level import is json. Default wrapper/readers have no OS fallback. Native factory calls always-raising _require_live_packet before ctypes/subprocess/threading/time/WinDLL. No CLI/env/caller boolean grants activation. Exact FakeWindowsServices and centralized reader types are required for wrapper collection. Explicit dependency seams can run caller-supplied code: this gate is neither a Python sandbox nor authentication. |
| Finite metadata scope | Exactly eight necessary subjects: drive root, Dev, project, .pytest_cache, B, .venv, .venv/Scripts, designated launcher; candidate separate. First eight+target, recheck eight+target, then runtime. Early uncertainty/link/kind/duplicate identity stops deeper requests. No recursive inventory or lock/wheel/model/archive/host expansion. |
| Metadata result/closure | Error2 MISSING,5 DENIED,3/other UNKNOWN remain distinct. Exact shape/type/path/resolved identity is checked; reparse/hardlink/kind/alias issues block. Invalid handle sentinels are rejected. Close failure invalidates otherwise valid observation, retains the handle and blocks later opens. Handle closure is not candidate deletion. Candidate presence is collision; absence requires observed finite parents and consistent recheck. |
| Recheck current facts | Uncertainty invalidates the current old fact to UNKNOWN; independently copied prior/recheck diagnostics remain. DENIED/UNKNOWN/invalid/link/kind reasons are preserved, not relabeled as identity-change proof. Successful typed state or identity differences use IDENTITY_CHANGED. ASCII-case path equality is narrow; opaque IDs and other labels remain exact. Reopens are consistency checks, not held-ancestor/action-time TOCTOU proof. |
| Win32 concrete source | CreateFileW prototypes use pointer-width handles, read-attributes, READ/WRITE/DELETE sharing, OPEN_EXISTING and backup/open-reparse flags. BY_HANDLE_FILE_INFORMATION layout52, FILE_ID_INFO24 with volume64/fileID128 and enum18, BOOL/int32 and DWORD/u32 returns were inspected. Pointer8/layout checks precede prototype binding. Final name is bounded513 WCHAR; only canonical DOS conversion, no returned-path lookup. Both invalid-handle widths handled; failed identity/finalpath/close remain uncertainty. No fallback legacy ID. This is source inspection, NOT native ABI/API invocation. |
| Runtime request/parsing | Fixed designated launcher -I -S -c PROBE_CODE, exact cwd/request_id/argv/time/output binding. Strict ASCII JSON with unique keys and six exact narrow typed fields; bytes4096/time5000 inclusive. Untrusted incomplete/malformed/result mismatch stays UNKNOWN, denial distinct. Typed version/architecture mismatch blocks even when recorded as observed fake data. No prefix/base_prefix/site assertions because CPython3.12 -S semantics differ. |
| Concrete Popen source | shell=false/close_fds/stdinDEVNULL/stdoutPIPE+mergedstderr/CREATE_NO_WINDOW; one-byte capture up to4097 sentinel, daemon reader and5000ms remaining budget. No unbounded communicate, kill/terminate/cleanup/retry. Attempt latch precedes spawn; pending process and state precede thread setup; pending reader/session survive uncertainty and direct-child exit. Real spawn duration is not globally bounded, an explicit future gap. |
| Owned result/provenance | Native runner receipts ALWAYS ownership/termination UNKNOWN, even after direct-child exit or parseable stdout; data is diagnostic, never an authorized runtime Fact. Root timeout/exit does not prove descendant/global quiescence. Wrapper always FAKE_WINDOWS_API_TEST_ONLY/UNBOUND, false live_authority/real_observations/execute/admission, current quiescence/child termination UNKNOWN, cleanup NONE/KEEP_IF_PRESENT. Fake COMPLETE is not PLAN_CREATE/readiness. Ref labels/FILE_IDs are not authority. |
| Immutable integration boundary | Exact accepted SyntheticTransport is not weakened; guard/collector/contract untouched. Full guardRuntime, remaining guard nodes/pins and quiescence are absent by design. Independently reviewed actual executor/provenance/owned-tree/current-fact binding is still required. |

## Saved tests — Owner evidence, not reviewer execution

Owner attempt **1/max2**, status PASS/exit0; **196 PASS / 0 FAIL / 0 ERROR / 0 SKIP**. PID50416; synchronous completion recorded, 2026-10-10T00:02:15.3400668+09:00 through00:02:17.0567291+09:00. Log summary1.23s; XML suite1.189s. Second NOT_NEEDED_NOT_RUN. Date rollover/resumption did not reset revision/purpose/count. Old39/122 tests were not rerun; remaining allowance was not automatically consumed.

Exact saved Owner command (NOT executed by reviewer):

```powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
& '.\.venv\Scripts\python.exe' -B -m pytest -q -rs -p no:cacheprovider tests/ocr/test_preparation_windows_binding.py --junitxml=.orchestration/reports/OCR-001-05-prototype-precreate-windows-binding-20261009-01/pytest-01.xml
```

ad8bce independently parsed saved XML:196 actual testcase elements, suite tests196/failures0/errors0/skipped0 and zero failure/error/skip child elements. Compared all49 grouped XML names against49 source `def test_...` names: difference0. This verifies evidence consistency, not independent test execution.

Coverage inspected: default/import/fake-only gates, exact finite ordered calls/ref bounds, metadata errors/type/link/collision/close preservation, recheck uncertainty/current-fact invalidation/diagnostics, exact runtime echoes/strict JSON/malformed payloads/time/output bounds, copy isolation, synchronous fake Popen/thread/clock capture,4097 sentinel/EOF/latch/pending/thread failures. FFI coverage is AST/static assertions, NOT runtime fake-FFI construction or actual native ABI. Fake threads invoke callbacks synchronously; there was no real thread/child/native probe in these test bodies. No inference of current Windows support or termination is made from196 PASS.

## Nonblocking provenance note NB01

Owner report and handoff say original test43006 / db09c7db19e95fdacff6a3d456fc53920351b58d646d521e07e3ca197098ae04 was retained. The18-entry manifest instead binds `test-source-before-alignment.py` **45068 / 956baa9e7035c419fb29dcf86a2cc856c2f4ff82e4c43a0b06e88ab101c0a79e**, which matched independently. Neither the named cycle-plan nor support-result establishes the43006 artifact's location/preservation.

Therefore this review does NOT certify the43006 snapshot preservation or equate it to the45068 snapshot. It does not assert deletion or explain the difference without evidence. PM/Owner may reconcile the historical statement via a separately pinned addendum, preserving existing submissions/history. No broad search or other-owner access was undertaken. This is nonblocking for scoped acceptance: final source/test/attempt and196-case XML have direct matching pins; there is no failed invocation here whose explanation depends on the unverified snapshot. This review is not a certificate for every historical narrative claim.

Original source25994/a6d9e6f1355c5157cc7ce91dcffb05daf6a12c151a6d0a894d45e2effcee2c1b matched. Earlier exact snapshot diffs (8b5f70; exit1 means differences, not test failure) show invalid-handle32, recheck diagnostics/invalidation, ABI-size and byte EOF refinements;45068-to46462 test diff adjusts precise uncertainty/diagnostics and None cases. Do not attribute all attempt/pending behavior to that diff; some was already in the original source.

## Support access deviation preserved

Copernicus completed new tests only, author Python/pytest/native0; closed, not duplicated. Saved support-result.json **7084 / 70cac914da83fdf9f99e4f72b833534472ac518863a49e0424d94884a6fd0b72** preserves the exact broad `rg --files --hidden` command,13 absolute other-owner targets and raw `액세스가 거부되었습니다. (os error 5)` errors. That discovery exceeded named-input scope; exit1 filesystem discovery denial, NOT auto-review rejection, native result or test failure. No denied-target reread/retry/escalation/bypass. The recorded command was not executed by reviewer; needed named evidence suffices. No permission request or new support work is needed.

## Actual reviewer checks and changes

- First segment: full policy/activation/Owner pair/source/tests/evidence reads, corrected shared4 projection and exact original-to-final diffs retained (ad5a1e,5df6d2,d1440c,58ee52,794a41,1728ad,2b589c,8b5f70). Those are source/saved-evidence inspection, not tests/imports.
- Resumption fc037e,a29f36,20f8cb,28bcc0 exit0: Get-Content -LiteralPath/-Raw/-Encoding UTF8 of live policy/role/activation, Owner pair/manifest/attempt/template, whole source, receive/gate/FFI-test tail, named cycle/support/verification/log; rg -n on exact test file for definitions/boundaries.
- 1a8e04 exit0: rg -n on four exact shared files returned oversized/truncated matching JSON lines. Correct narrow q0 projection in7af144 exit0 established activation; no truncated output was used to claim absent state. Wrong-level projection nulls in ad8bce were superseded.
- ad8bce exit0: Get-Item regular/full-ancestor nonreparse, Get-FileHash exact byte/hash comparison5+10+18; [xml] saved-log parsing and regex/Compare-Object49 grouped names/196 cases PASS. Both own report/handoff absent before creation. These are read-only artifact checks.
- apply_patch creates ONLY own new report and matching handoff. Final sealed pair is whole-read with strict UTF8, nonreparse ancestry and two identical raw reads; live inputs/evidence are rechecked before final handoff. Exact report seal is recorded in the matching handoff; final pair seals in completion response/transport, avoiding a self-hash cycle.
- Reviewer Python import/evaluation/AST execution/fake behavioral tests/pytest/native observation/probe launcher/real metadata/process/host/model/archive/wheel/DB/Docker/install/download/venv/modelcopy/copy/build/deletion/ACL/account/settings/automation/commit/push/deploy: **0 / NOT_RUN**. Source/evidence sufficed; execution is outside current source-only review. Get-Item on exact submitted files is artifact integrity checking, not invocation of the reviewed observation transport.

No unresolved scoped behavioral finding. Remaining live gaps: actual ABI/API support and physical current nodes/runtime; held-ancestor/action-time identity; globally bounded spawn/capture, owned descendant supervisor/cancellation/return; full guard input/pins/quiescence and authenticated current provenance; separately reviewed packet/capability/command/ownership/attempts/risks and user execution decision. These remain unverified or missing, not waived by acceptance.

Old denial/child termination UNKNOWN/consumed grants remain. live0/DBownershipUNKNOWN/Phase3IN_PROGRESS/fullQ0NO_GO/product12ACNOT_RUN unchanged. Source/fake acceptance does not promote any broader phase or automatically start pending work.

Next owner PM01: directly intake the exact sealed pair, adopt only this scoped verdict, retain NB01 and deviation, and decide later work separately. Final result delivery, PM intake/adoption and subsequent actual start/completion are distinct. No ACK/new user question/automation requested. A transport failure cannot invalidate saved artifacts and must not trigger retry/bypass; historical transmission diagnostics are not a current review blocker.
