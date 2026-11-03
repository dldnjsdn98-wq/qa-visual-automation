# Control OS provider source and recorded fake70 independent review

2026-10-30 / existing Reviewer08 / root `C:/Dev/qa-visual-automation`.

**ACCEPTED_SOURCE_AND_RECORDED_PURE_PORT_RESULTS_ONLY. Required corrections: 0.** This accepts the explicitly injected, unbound control-file provider source and the recorded new fake suite. It does not qualify actual Windows execution, native composition, activation authority or product readiness. PM remains the sole shared-state writer.

Review difficulty high: Win32 ABI, same-handle observations, acquisition/close uncertainty, recycled handles and two layers of finite budgets. Requested `gpt-6.1-sol/high`; actual **unverified**. Branch/commit: null/null. PM delegation and both handoffs were read in full. Cwd matched the designated root; examined inputs, snapshots and evidence passed full-ancestor nonreparse and strict UTF-8 checks. No source module was imported or executed by this reviewer.

## Fixed submission and evidence pins

All paths below are relative to the explicit root above. SHA256 values are full lowercase hashes. The 11 invocation inputs independently matched verification.before, verification.after, current bytes/hash, snapshot bytes/hash and byte-for-byte current/snapshot comparison. The owner result is an additional submission input; it is not one of the 11 launch inputs.

| Input | Bytes | SHA256 |
| --- | ---: | --- |
| worker/ocr/preparation_control_os_provider.py | 13475 | `8f017ad596acbb77080594b386ff1cc0549290ce8e03e69a9e98b6e793ba1ea8` |
| tests/ocr/test_preparation_control_os_provider.py | 28262 | `bf54a1eb809037cf90e41d7fe3a018c877dd2072235068fdb556635b31491064` |
| worker/ocr/preparation_native_entry.py | 48646 | `f6b842381ade66e2140560f6e7358fc69ee24ad1fe5e333d5e899f4a23ef986e` |
| worker/ocr/preparation_windows_binding.py | 27063 | `9338f17a131131448faa6971c980d3dc6195fdc891dd4a0d9c6b05a91b7ba3be` |
| worker/ocr/preparation_control_reader.py | 9228 | `4f73f7b92e76e91be82d9f89a3a58d6c31ca5e66f273f0e63f51be90a459c3d3` |
| .orchestration/handoffs/PM-control-os-provider-implementation-20261030-01.md | 5004 | `3b6cb90fd597dd96baa161870b334536d19e4c1259dde2ce840bdc974cbfac1c` |
| AGENTS.md | 31192 | `15ddc765757fd28b7a0436747cb31b6b47cd706a3b635d5649881161597ad057` |
| pyproject.toml | 1064 | `55aff766409ac914d161f7c42ddfda7e8a8f8d80213791af6b23fe595423ce57` |
| .orchestration/handoffs/REVIEW-OCR-001-08-preparation-control-reader-20261030-01.md | 2888 | `4c603c16546448829a1b1ffc16e772e18a2d23f80f9b413c6f1049c688ef700e` |
| docs/prompts/05_ocr_verification.md | 2682 | `564238023e5c7ae3de5c4f1fe76ee107394516d4a58b36540ee3e493ebfe8e17` |
| .orchestration/reports/OCR-001-05-control-os-provider-20261030-01/run01.ps1 | 6146 | `b040243885455426be6b28a87af4852eda22d3b8d3b53548a49ec6d5cdb0bd88` |
| .orchestration/handoffs/OCR-001-05-control-os-provider-result-20261030-01.md | 8590 | `518b328207a567d7f0016d2aaa3c8ad68b091184e37350dd04febeb2bd42e814` |

Evidence root: `C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-control-os-provider-20261030-01/`.

| Evidence | Bytes | SHA256 |
| --- | ---: | --- |
| run01.ps1 | 6146 | `b040243885455426be6b28a87af4852eda22d3b8d3b53548a49ec6d5cdb0bd88` |
| invocation01.json | 5117 | `e54568d89523b77da930d3d846ad0d59e2cc353774e25dfcd1836052c3e46a7c` |
| attempt01.json | 532 | `b2133663708c956358aa3618528575ce13ac2c3918dfbc000f3ff3f752ec41a3` |
| verification01.json | 7919 | `0f50106b3755a68fe5601e983429c0e904aa3be106d035ac967d89994b2dfce2` |
| pytest-01.xml | 15520 | `78bee70f594b9a99143c75d60a802db89d7395a7b8b0b7f1fbc8c303c315167a` |
| stdout-01.txt | 101 | `f344bd420edde7e395ad00bc606b1ccbdd7668889c17944713fcaf6ea4e3da88` |
| stderr-01.txt | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

All three verification artifact pins matched actual files. Snapshots input-00 through input-10 matched their corresponding table inputs; none was used as a reason to execute the saved runner.

## Source findings

1. **Finite expected scope and effect boundary.** Constructor validates exactly eight detached records: the fixed packet, ordered five accepted sources and two distinct canonical project orchestration MD paths. Caps are positive exact ints bounded by 32768 / five 262144 / two 131072. Accepted path validation excludes UNC, devices, traversal, ADS and reserved names; case aliases and arbitrary/payload paths are rejected. Owner must be supplied. New module has no imports, default DLL creation, environment lookup, native factory or collect wiring. Scope is caller-supplied expected data, not authenticated permission.

2. **ABI and mapping.** Explicit FFI scalar sizes require pointers64, DWORD/BOOL32, signed/unsigned64, byte1 and WCHAR2. Accepted `_CtypesWin32Ops` validates metadata structures52/24, declares the five reused APIs and supplies same-handle inspect/close. New source declares signed64 GetFileSizeEx and bounded synchronous ReadFile with uint32 received count and NULL overlapped. CreateFileW uses READ+ATTRIBUTES `0x80000080`, READ sharing1, NULL security/noninheritance, OPEN_EXISTING3, OPEN_REPARSE_POINT `0x00200000`, NULL template. No SetFilePointerEx or other API was added. Old metadata open, including its unrelated allowlist/share flags, is never invoked or broadened; tests replace it with a tripwire.

3. **Same owned handle.** FileInformation, FileIdInfo18 (64-bit volume + 128-bit identifier), final DOS path, size and bytes all use the numeric handle held by one owned lease. Final path count/length and canonical exact path must match; directory/reparse/multiple-link objects and duplicate observed identities are rejected. GetFileSizeEx must return positive bounded exact-int size. Repeated inspection compares identity/path/size metadata. Exact case-sensitive path matching is conservative and can reject otherwise equivalent Windows names; it does not resolve aliases or claim ancestor continuity.

4. **Ownership and uncertainty.** Each path is opened once and receives a fresh opaque lease. Membership by object identity, session identity, acquisition state, close flags and numeric subject map all gate operations. Foreign owner/session/numeric/forged/stale leases are rejected before API use. Recycled numeric handles acquire new leases; an old closed lease cannot close the new resource. A live numeric alias remains UNCERTAIN without replacing the original mapping or closing the ambiguous acquisition. Invalid returns and exceptions after possible hidden acquisition remain in history/unresolved_leases; no handle is guessed or adopted.

5. **Failure and close.** Failed API responses/exceptions stop subsequent acquisition/observation and capture injected get_last_error immediately through the wrapper. That diagnostic accessor is separately counted. Known owned leases may still receive one explicit close attempt. close_attempted is set before CloseHandle; false/exception retains mapping and unresolved lifetime, with no retry/destructor/reset. Confirmed close removes the numeric map but keeps lease history. Invalid-handle sentinel cases are conservatively retained as uncertainty rather than asserted to be a leak or a confirmed acquisition.

6. **Read evidence.** After inspection, schedule requires the exact remaining chunk up to65536 followed by one one-byte EOF request. Requested/received/buffer lengths and exact value types are checked; counts cannot enlarge returned data. Failed ReadFile can retain partial raw bytes as unconfirmed. Short data or nonempty EOF returns preserve observations while permanently stopping subsequent observations; valid owned close remains available. A confirmed per-call read is not whole-session consistency, and successful metadata is not successful lifetime closure.

7. **Bounded API count.** Eight CreateFileW +16 each of information, FileIdInfo, final-path and size +33 ReadFile +8 CloseHandle = **113 attempted APIs**. Attempts include exceptions; each API has an enforced finite counter. Requested bytes <=1,605,640 include8 EOF requests; retained data <=1,605,632. These differ from reader ports:8 open/16 inspect/33 read/8 close, since each inspect maps to four OS APIs. Diagnostic accessor calls are outside113 and explicitly separate. There is no hard wall deadline or asynchronous cancellation guarantee.

8. **No readiness escalation.** Provider provenance stays `INJECTED_UNQUALIFIED_CONTROL_OS`, native_status `NOT_READY`. One minimal reader composition remains `INJECTED_IO_UNAUTHENTICATED`/NOT_READY. No capability, native source-pin extension, authentication or actual Windows factory is issued. New reader/provider sources are not automatically authorized by the old packet's five-source pin set.

## Focused test assertion review

The entire new test source was read. FakeFFI calculates C-style alignment independently; kernel fakes check flags, pointers, structure sizes, FileIdInfo18, buffer/count/overlapped arguments and ownership. Assertions inspect exact API sequences/handle values and signature declarations. Negative cases cover scope, scalar/structure layout, metadata path/count/kind/reparse/links/size, before/after volume/ID/size, immediate diagnostics, schedule rejection, partial/oversize/invalid buffer/failed reads/nonempty EOF, acquisition uncertainty, numeric reuse/live alias, foreign leases and close false/exception/no retry. Partial failure evidence and counts/history are asserted, not just exception occurrence.

The confined loader reads four named modules only, supplies the binding's json import explicitly, blocks other source imports/default builtins and trips old open/native factories. The fixture audits denied operations and FakeFFI/FakeKernel violation lists at teardown; fake kernel assertion failures remain visible even if product exception handling catches them. Positive mapping, maximum and minimal-composition assertions prevent a provider that simply refuses all IO from passing. Fake tests validate the declared ABI contract and cooperative port behavior; they do not exercise real ctypes marshalling or a Windows DLL. No mutation testing or fresh behavior execution was requested or performed.

XML contains **70 testcase records in19 source groups**, with0 failures/errors/skips. The maximum fixture property records `FAKE_FFI_KERNEL_ONLY`,113 calls,1,605,632 returned and1,605,640 requested bytes. Reviewer independently regenerated all eight maximum repeated-ASCII buffers and verified their real SHA256 values against the property using .NET byte hashing, without loading product code. The separate minimal composition property records eight virtual file size/hash rows and96 APIs (ReadFile16 instead of33); successful reader consistency still requires all closes and NOT_READY remains asserted. These properties describe synthetic inputs, not current project packet contents.

## Recorded execution provenance

Original owner05 thread `01a07127-0569-7a52-baa7-9829f2886e1b` was read only for this submission. Actual command item **exec-8ceee1bd-780f-4279-865c-4257ac537fe0** invokes this evidence directory's saved run01.ps1, completes with outer exit0 in2969ms and returns raw `70 passed in 1.10s`. Follow-up **exec-014eac13-7255-4e9f-83f9-8d38d0a6d155** independently displays persisted child termination, pins and XML values. The displayed terminal summary has concrete values for this run; earlier suite results were not substituted.

The runner records exact command below, cwd=root, process-only PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, PYTHONDONTWRITEBYTECODE=1, PYTEST_ADDOPTS empty and PYTEST_PLUGINS empty; cache/conftest disabled. It copies11 inputs before launch, keeps the returned Process/handle, waits for owned termination, redirects outputs and records after pins/artifacts. No process discovery/adoption/kill is part of it. Redirected file sizes are observed; a hard output cap is not claimed.

```text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -rs -p no:cacheprovider --noconftest --maxfail=1 tests/ocr/test_preparation_control_os_provider.py --junitxml=C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-control-os-provider-20261030-01/pytest-01.xml
```

attempt01 and verification.termination match semantically: returned_process true, PID58468, retained handle2336, UTC2026-10-30T07:23:33.7218584Z to07:23:36.2586934Z, EXIT_OBSERVED, exit0, error null. Child observation interval approximately2.537s, XML1.068s, stdout1.10s and outer tool2.969s are distinct measurements. XML's individual outcomes and artifact pins were checked independently of verification.pass. Interpreter binary hash stays UNKNOWN_NOT_READ; no interpreter/host investigation was added.

This is one recorded invocation, first PASS ending the new purpose's cycle. No second attempt, no43/60 rerun and no reviewer70 rerun. Historical consumed grants and UNKNOWN results remain unchanged.

## Reviewer operations and disposition

Performed read-only source/contract review, exact-file SHA256/raw snapshot comparisons, strict UTF-8/nonreparse checks, JSON/XML parsing, individual outcome counts, static arithmetic and synthetic byte hash comparison, plus targeted original owner execution retrieval. Reviewer runtime tests/imports/AST/compile/collection/native probes: **NOT_RUN**, intentionally not activated. Real DLL/Win32 calls through this provider, actual packet/payload/native/OCR/DB/HTTP/host/EPERM execution, installation/security/ACL/delete/push:0. Ordinary file reads for this review are distinct from exercising the reviewed provider.

One read-only destination-check helper had a PowerShell parse error (foreach piped without expression grouping); it was corrected before creating outputs. It ran no product/test code and changed no evidence. Only this new08 report and matching new08 handoff are written. Source/tests/accepted files/shared4/history remain unmodified by reviewer.

Remaining boundaries: native composition and collect wiring, authenticated external activation/current packet, ancestor/name continuity, writable-map exclusion, bounded wall latency, hostile in-process Python protection and actual Windows qualification remain **UNBOUND/NOT_RUN**. They are material scope limits, not concealed PASS results or reasons to rerun completed fake suites. Phase3 BLOCKED, actual02 NOT_AUTHORIZED and historical DBclosure UNKNOWN are preserved. Next owner PM `01a06f36-8c18-7e01-8783-34f726415b9b` may record this limited source/result acceptance; delivery, adoption and future native activation are separate events.
