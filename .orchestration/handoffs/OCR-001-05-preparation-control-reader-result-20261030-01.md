# OCR-001 /05 control-reader implementation + confined pure result

- Owner: 05, original chat `01a07127-0569-7a52-baa7-9829f2886e1b`. Requested gpt-6.1-sol/high; actual unverified. Branch / commit: null / null.
- Activation: `C:/Dev/qa-visual-automation/.orchestration/handoffs/PM-ocr-control-reader-implementation-20261030-01.md` (4108 bytes, SHA256 `f2ae242c5fd04261992918ba2fb4b2dd3103fc8b8a664d5114e6d22eccc7d752`). Status: IMPLEMENTED + PURE_PASS, submitted for PM/independent08 review; not ACCEPTED by owner.
- New source: `C:/Dev/qa-visual-automation/worker/ocr/preparation_control_reader.py` — 9228 bytes, SHA256 `4f73f7b92e76e91be82d9f89a3a58d6c31ca5e66f273f0e63f51be90a459c3d3`.
- New tests: `C:/Dev/qa-visual-automation/tests/ocr/test_preparation_control_reader.py` — 16635 bytes, SHA256 `b365dd9f476449d8894fac0565b1e0a60943ed7aed581d0325e48c878dfc2ca2`.
- Existing accepted entry/guard/binding/supervisor/composition and shared state were not edited. Accepted native-entry fake60 was not rerun. Earlier consumed grants/UNKNOWN records remain historical.

## Concrete delta and boundary

The missing bounded control-input acquisition seam now has a useful standalone implementation. `ControlReader(entry, codec, sha256, io, owner).collect(expected_activation_bytes)` consumes separately supplied expected activation JSON (max16384 bytes), reads the fixed packet path through explicit IO, reuses accepted `validate_read_packet`, then reads only its exact five source and two review pins. No payload/launcher/config/lock/manifest/claim/result reads or native factories are used. Invalid packet paths/records stop before any source/review open.

The new module has no imports or default OS construction. It reads through `open/inspect/read/close` ports only. Each open must return a fresh handle and the caller's identical opaque ownership token. Metadata must name the exact allowed path, provide a nonempty bounded byte identity, a bounded positive integer size, and regular/nonreparse flags. Same-handle before/after identity and size must agree; exact chunk reads, one EOF check, and observed byte hashes must match expected pins. This is consistency of injected observations, not trusted identity or authenticated activation.

Bounds: packet32768, five sources262144 each, two reviews131072 each; chunks<=65536, at most8 opens/16 inspections/33 reads/8 close attempts, max1,605,632 retained data bytes plus eight one-byte EOF requests. Short reads fail without retry. A fresh confirmed-owned handle receives exactly one close attempt, including metadata/read/hash failures. Foreign/invalid/reused handle returns are not adopted or closed. Failed/uncertain open and close evidence is retained in `last_result`, `leases`, `unresolved_leases`, and `unconfirmed_open`; caller owns reconciliation. Single-use reader, no finalizer, retry or PID/native action.

Every result and file observation carries `INJECTED_IO_UNAUTHENTICATED`; success means only `OBSERVED_CONSISTENT_UNAUTHENTICATED`. `native_status` remains `NOT_READY`; no admission/capability is exported or connected to native composition. The code assumes cooperative ports/ordinary Python values, does not defend hostile in-process Python/uncontrolled mappings, and relies on the supplied synchronous IO session for bounded latency. Expected hashes, supplied booleans and injected identity/ownership/close claims never become native authority. Future name continuity and external trusted activation remain unbound; the accepted packet's source set does not automatically pin/approve this new module for native use.

## Actual test execution

One invocation consumed in this new-purpose cycle; first PASS ends the cycle. No second run. Exact script: `C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-preparation-control-reader-20261030-01/run01.ps1`.

```text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -rs -p no:cacheprovider --noconftest --maxfail=1 tests/ocr/test_preparation_control_reader.py --junitxml=C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-preparation-control-reader-20261030-01/pytest-01.xml
```

Working directory `C:/Dev/qa-visual-automation`; process-only env `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, `PYTHONDONTWRITEBYTECODE=1`, `PYTEST_ADDOPTS=''`, `PYTEST_PLUGINS=''`. Project interpreter hash UNKNOWN_NOT_READ. No alternate runtime. Tests directly load only accepted entry and new reader under denied import/host-effect builtins; all control files/handles/identity/error responses are virtual. Real hashlib SHA256 is used for virtual packet/source/review bytes. Expected lock/manifest pins need no preimages and are not read. Normal/maximum fixture byte pins, expected activation SHA256 and counts are included in the XML suite properties.

Result: **43 passed**, failure0/error0/skip0. Pytest stdout0.47s; XML0.434s. Own returned Process PID9040, retained handle2316; UTC `2026-10-30T06:58:41.407001Z`–`2026-10-30T06:58:42.2910423Z`, EXIT_OBSERVED, exit0, errornull. No process discovery/adoption/kill. All eight fixed source/config/activation/runner inputs and snapshots have matching before/after bytes+SHA256. Redirected output records actual file sizes/hashes; no hard output cap is claimed.

Coverage includes valid normal/max bounds, detached expected activation, no import/construction effects, invalid activation before IO, missing owner, exact validator reuse/foreign paths, invalid metadata/oversize/nonregular/reparse, source-size mismatch, partial first/later chunks, oversize/wrong-type returns, non-EOF, same-handle identity change, same-size content substitution, all four port exceptions, strict close confirmation, combined partial+close failure, foreign/invalid lease retention, handle reuse and single-use/no native promotion.

The script's terminal-only `Select-Object` summary displayed null fields because its object was an OrderedDictionary; persisted JSON, raw stdout and XML were read independently and confirm the result above. This display issue caused no rerun or artifact/source rewrite.

## Exact evidence pins

Evidence root: `C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-preparation-control-reader-20261030-01/`. `invocation01.json` includes exact arguments/env and eight before pins plus byte-identical snapshots. `verification01.json` includes before/after and artifacts; `attempt01.json` includes returned-process lifetime evidence.

| Artifact | Bytes (where recorded) | SHA256 |
| --- | --- | --- |
| run01.ps1 | 5594 | `71cffeb730eeb314d41e0380fb9b48eabe9476c497d964c5be8e26de7a208335` |
| invocation01.json | see artifact file | `2d3f8dda570a62fb78c6215063b13740cd7da50adeb0942c1a35d5c00bf2630a` |
| attempt01.json | see artifact file | `8f2c129a8c512be10f30d7b37919a04dfabe8e80b6aa1fc4fc3cd68a3d10e54a` |
| verification01.json | see artifact file | `794d7d7794c041be744ff42c6c121827db0329ea60fb02e5b38ac6365a8878f0` |
| pytest-01.xml | 27507 | `03bf56a60ec64c49452f46a965541e95a8f0e67acfb5aa67b14f9e60a6029762` |
| stdout-01.txt | 101 | `f9379ac33f83f5ab2ba8c5a8cb375a5c8c7162752be71aac6b85b37d4b0509de` |
| stderr-01.txt | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

Reused accepted validator: 48646 bytes / `f6b842381ade66e2140560f6e7358fc69ee24ad1fe5e333d5e899f4a23ef986e`. Live AGENTS at execution: 31192 / `15ddc765757fd28b7a0436747cb31b6b47cd706a3b635d5649881161597ad057`. Pyproject:1064 / `55aff766409ac914d161f7c42ddfda7e8a8f8d80213791af6b23fe595423ce57`.

## Remaining / next owner

PM: submit this exact source/test/result to independent08 for one risk-based review, then alone update shared state. No caller action/permission is needed for this confined result submission. Native composition, trusted external activation and live packet provision, enforceable owned OS identity/read/name/lifetime session, current environment and actual native execution remain **NOT_RUN / UNBOUND**. No current packet/payload, Win32/OCR process, DB, HTTP, host probe, installation, ACL/security change, deletion or push was performed. Phase3 remains BLOCKED; actual02 NOT_AUTHORIZED; historical DBclosure UNKNOWN. Pure PASS is neither independent acceptance nor native qualification.
