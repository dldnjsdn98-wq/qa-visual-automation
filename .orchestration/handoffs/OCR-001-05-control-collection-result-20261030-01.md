# OCR-001 /05 composed control preparation result

- Owner05, original chat `01a07127-0569-7a52-baa7-9829f2886e1b`; requested gpt-6.1-sol/high, actual unverified. Branch/commit null/null. IMPLEMENTED + PURE_PASS, submitted through PM for independent08 integration/lifetime review; owner does not claim acceptance.
- Full activation read: `C:/Dev/qa-visual-automation/.orchestration/handoffs/PM-control-collection-implementation-20261030-01.md`,5184/SHA256 `3cea348c6ca91d70a29b613cc10f24f0cc57d7f8e3d9c67c3186cc27a7d8cbb4`. New-file absence confirmed before writes.
- NEW `C:/Dev/qa-visual-automation/worker/ocr/preparation_control_collection.py`,12110/SHA256 `359b47022559638669a6fad18deb15132ee0d450143f799d4db27c815ba5e736`.
- NEW `C:/Dev/qa-visual-automation/tests/ocr/test_preparation_control_collection.py`,19530/SHA256 `810101ed5427f480247f4948d41a2ad1dd1c51ba33cb7787f7f868eef71716d6`.

## Implemented flow and result

`ControlCollection(entry,binding,reader,provider,codec,sha256,ffi,kernel).collect(expected_activation_bytes)` now completes the preparation flow: bounded expected JSON decode → accepted helper validation of expected activation/pins → exact fixed packet/five-source/two-expected-review scope → fresh owner token and one concrete ControlOSSession → one accepted ControlReader.collect → lifetime/coherence reconciliation → detached read-only summary plus caller-retained live reader/session/result.

Expected validation uses accepted entry `_copy/_keys/_path/_sha/_cycle/_text` and rejects malformed, duplicate, foreign, misordered or oversized records before provider construction/IO. Scope cannot be supplied/overridden by the caller. Source/review caps tighten to expected pin byte lengths; packet cap32768 remains fixed. The full observed packet contract is validated solely by the accepted reader's validate_read_packet; no synthetic packet or new contents schema is invented. No accepted-file edit or payload allowlist extension was needed.

Overall `preparation_complete` requires observed consistency, eight confirmed closed provider leases, matching reader→provider lease ownership, eight consistent observations, no provider stop/errors, and matching logical/API counts/byte accounting. A true reader consistency flag with uncertain close is rejected at RECONCILIATION/LIFETIME_UNCONFIRMED; closed but inconsistent API/logical evidence is EVIDENCE_INCOHERENT. Stop stage/reason remain precise for expected input, provider/reader construction, reader collection and reconciliation. Exceptions retain already-created session and reader.last_result. No retry/reopen/auto-close/finalizer occurs; ambiguous acquisition and attempted/uncertain close evidence remain caller-owned.

`result.summary` is a detached FrozenSummary tree with immutable nested mappings/tuples for ordinary callers; `as_dict()` provides a fresh JSON-shaped PM-intake copy. It separates expected digest/scope/activation, observed reader facts, provider API/lifetime/error evidence, budgets and external conditions. Live `result.session`, `result.reader`, `result.reader_result` preserve raw/partial/lifetime details outside the summary. Subsequent caller mutations do not rewrite the summary. This is cooperative Python immutability, not hostile-Python protection.

All outcomes remain INJECTED_UNQUALIFIED_CONTROL_PREPARATION, native_status NOT_READY, execute=false, authority=false. The six `external_guarantees` summary labels name **unestablished external conditions**, not guarantees supplied by this flow. No public native collect/collect_fake/factory/process/claim/result writer or native source-pin extension is invoked. Logical maxima8open/16inspect/33read/8close/1605632data+8EOF and provider maxima113 APIs/1605640 requested bytes remain distinct. The new valid composed case observed8 files,96 APIs and16 ReadFile calls; it does not rerun the accepted provider maximum test.

## Actual new-purpose test

One invocation, first PASS closes cycle: **38 passed**, failure/error/skip0; stdout0.92s, XML0.882s. Own returned Process PID37184/retained handle2372, UTC2026-10-30T07:45:54.7189722Z–07:45:56.0470700Z, EXIT_OBSERVED/exit0/errornull. All14 exact inputs/snapshots have matching before/after sizes+SHA256. No second execution, process discovery/adoption/kill or alternate runtime. Interpreter binary SHA UNKNOWN_NOT_READ; redirected outputs record actual sizes/hashes without a hard output cap claim.

```text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -rs -p no:cacheprovider --noconftest --maxfail=1 tests/ocr/test_preparation_control_collection.py --junitxml=C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-control-collection-20261030-01/pytest-01.xml
```

Cwd `C:/Dev/qa-visual-automation`; process-only env PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, PYTHONDONTWRITEBYTECODE=1, PYTEST_ADDOPTS='', PYTEST_PLUGINS=''. New tests load five named production sources with host/default effects blocked. The accepted provider test source is pinned and AST-filtered to seven constant assignments and nine fake utility classes only; no old test function, fixture or import is compiled/collected/executed. The helper utility methods run as fake FFI/kernel implementations. All unexpected FFI/kernel access/assertion violations are audited at teardown. Native entry collect/collect_fake, old ABI open and native factories are tripwired. Old43/60/70 suites were not rerun; real ctypes/DLL/OS/current packet/payload IO0.

New behavior tested: real end-to-end composition/digest bindings/scope/counters/owner relation; expected rejection before IO; observed packet/source/review/nonce/pin mismatch; inspect/read/close API failures; unconfirmed partial read bytes; reader consistency versus provider uncertainty; API/logical incoherence; exception after partial acquisition and after partial reader result; construction exceptions with retained created session; single-use/no retry/fresh ownership; detached read-only intake; expected hash-port failure. XML property `new_composed_virtual_input` preserves all virtual byte sizes/SHA256, activation SHA and complete composed summary with fake provenance.

Evidence root `C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-control-collection-20261030-01/`:

| Artifact | Bytes | SHA256 |
| --- | --- | --- |
| run01.ps1 |6622|`b2230f42a0f909619f9bd183d23a6ee5c9c84fd89ed2835618d542853a735b61`|
| invocation01.json |6230|`4304d3df9d58c70250bc09be07e04a30b5f243ea04f51c9ab7e2c17518c6d4bc`|
| attempt01.json |530|`13b1e6f9a078fd53820079ffd3a179c624133f72de7ac7e30b7fd21989f4cd05`|
| verification01.json |9646|`17366af5d4df8115bbdbfcfa3017e4445ace59758a59d25fcb76998249ae10a3`|
| pytest-01.xml |34150|`d56aa2a114e6c1167805a2fec170b21d1d4252b97f225784f03d9428a57a85f4`|
| stdout-01.txt |101|`f258a3814a82ec23371ec9476e4cd7adabccc1dab2d07d931d3474af0755000f`|
| stderr-01.txt |0|`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`|

Exact14 before/after pins and byte-identical snapshots are bound in invocation/verification. Accepted entry48646/f6b84238…, binding27063/9338f17a…, reader9228/4f73f7b9…, provider13475/8f017ad5…, helper28262/bf54a1eb…, both08 review handoffs, liveAGENTS31192/15ddc765…, pyproject, role prompt and runner are included. Existing source/tests/shared4/history remain unchanged; prior acceptance and consumed runs are not rewritten.

## External-only residuals and minimum evidence

None of the following actual checks is inside this source/fake activation. No generic host scan would prove them.

| External condition / exact target | Minimum observation or enforcement needed | Can source help? / current actual check |
| --- | --- | --- |
| Native DLL/ABI: injected kernel32 seven APIs and actual ctypes pointers64/WCHAR2/structures52+24 | Actual Windows marshalling and last-error behavior against one controlled regular fixture, verifying same-handle metadata/read/close and an explicit failing operation; record loaded dependency provenance and owned termination | Existing declarations/assertions and a separately reviewed bounded fixture harness can help; fake layout does not qualify Windows. Actual check NOT_RUN/outside. |
| Trusted issuer/current packet and reviewed source inclusion: fixed PM-ocr-precreate-exact-read-20261030-01.json; activation cycle/attempt/nonce/hash; accepted five source pins versus new reader/provider/collection | Authenticated PM delivery/issuer binding to exact current packet bytes and fixed cycle, plus independent approval of any source-set contract extension before native use; a matching expected SHA alone is insufficient | Source could implement a separately defined verifier/binding contract; this facade validates consistency only. Packet NOT_READ and native source set unchanged; actual binding outside. |
| Current content/environment: .venv/Scripts/python.exe, .venv/pyvenv.cfg, worker/ocr/requirements-windows.lock, .pytest_cache/phase3-ocr-05/windows-wheel-manifest.json | Separately authorized exact owned-handle content identities/hashes/continuity and, if needed, the existing bounded supervised stdlib runtime observation; results pinned to the same admitted purpose | Existing content/runtime source can assist later after its gates. Control composition intentionally reads none of these contents; actual observations NOT_RUN/outside. |
| Ancestor/name continuity for the eight exact control names and their canonical ancestor chain | Enforceable held ancestor/name identity chain or a reviewed equivalent spanning acquisition and intended use; final-handle path alone does not establish the chain or future name binding | A future reviewed continuity protocol can help; current ordinary final-path checks do not supply it. Actual enforcement outside. |
| Uncontrolled writable mappings of the exact eight files | Externally controlled immutable creation/staging and enforced exclusion across use, or a qualified platform mechanism; READ sharing blocks new conflicting opens but does not prove absence of existing writable maps | Source can integrate such an explicit enforced input lifecycle. Neither current metadata nor a generic mapping scan proves the negative; actual enforcement outside. |
| Synchronous-call latency: CreateFileW/metadata/ReadFile/CloseHandle | A separately owned bounded executor/cancellation protocol with actual completion/termination evidence; finite API counts are not a wall-clock bound | Source can prepare an independently reviewed executor contract later. The20s pytest wait is only test-process supervision, not native API latency qualification. Actual check outside. |

Recommended smallest next verification, **not executed**: after08 source acceptance, PM may scope a new native ABI/provider qualification using only one newly created benign review-file fixture under a new own report directory, explicit FFI/kernel32 dependencies, exact bytes/commands/counts and owned termination evidence. Exercise the seven APIs and one failure path without opening the current packet, launcher or payloads and without native collect. This would qualify only the adapter boundary; trusted activation/name/mapping/deadline conditions remain separate. It requires a new exact activation because actual OS calls are excluded here.

## Next owner / preserved gates

PM sole shared writer: dispatch exact source/test/result pins to08 for one integration/lifetime/provenance review, then record only limited acceptance if approved.05 stops writing the fixed submission. Native composition/entry wiring remains UNBOUND; this is preparation composition only. No actual OS/DLL/launcher/current-environment/packet/payload/native/OCR/DB/HTTP/host probe/install/security/ACL/delete/push/new chat. Phase3 BLOCKED, actual02 NOT_AUTHORIZED, historical DBclosure UNKNOWN and old consumed grants remain. Pure38 PASS does not imply independent acceptance, trusted activation or native qualification.
