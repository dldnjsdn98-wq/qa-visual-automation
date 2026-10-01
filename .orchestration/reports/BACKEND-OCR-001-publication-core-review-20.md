# Publication core20 independent partial checkpoint review

Date: 2026-09-29. Reviewer Mill; requested Sol/high, actual served model unverified.

Disposition: **PARTIAL PURE_SUBSET_CHECKPOINT / PASS_SCOPED_STATIC_PRIMITIVES_AND_IMPORT_BOUNDARY**. All32 authored tests are **NOT_RUN**. Full core20 implementation/acceptance, topology acceptance, desktop acceptance and execution readiness remain **HOLD**.

Authority is PHASE-3-publication-core-implementation-01.md as narrowed by CR-DESKTOP-001 steering and the saved IMPACT-DESKTOP-BACKEND-001-03.md checkpoint classification. This review does not reopen accepted Architect r2+r3, repeat historical preservation inventories, or assign missing policy implementation. Only this new review file is written.

## Exact frozen inputs

Paths are under `.orchestration/reports/` with prefix `BACKEND-OCR-001-publication-`. All hashes below were independently computed over the current raw bytes and match the supplied freeze.

| File suffix | SHA256 |
| --- | --- |
| core-wire-20.py | e4574efb5e72ecd0ea8117c5150616352f7d931f047c81ddbbcf473520223951 |
| core-tests-20.py | 248b706ea60454a85810c3be1aba815cb928d88d9809e60477f61c821a20cde7 |
| core-tests-matrix-20.md | ab3b3e3e1e8787103a0e3bdd6021985e214fc0185652b47b5692a81cec1a637e |
| core-policy-20.py — incomplete reference only | bbfd10584d6dc343769de1ce78a60a458b6f01b4db8863ce8f630be103375b63 |

## Reviewed subset and findings

No blocking correction found within the explicitly scoped generic subset. This is a static conclusion, not observed test success.

`validate_value` performs tree checks and closed locally authored descriptor validation. Exact integer checks exclude bool; literals preserve type distinctions; records reject missing/extra keys; names reject paths and dot/dot-dot; hash/digest forms are bounded lowercase patterns. Base64 is length-limited before decode and re-encoded to reject noncanonical padding bits. Arrays enforce local count caps and canonical uniqueness. Unsupported descriptors fail rather than invoking callbacks. Descriptors are trusted authored inputs, not peer-supplied programs.

`canonical`, `digest`, `seal` and the generic `_parse` path use sorted compact ASCII JSON and whole-object hashing. `_parse` rejects duplicate keys, noncanonical representations, invalid constants and over-cap raw input. Tree checks enforce depth12 and2048 nodes, ordinary string limits and the documented named byte-field exceptions. Serialization permits finite floats; only an explicit schema determines where they are legal. Canonical bytes/digests alone are neither schema validation nor authentication. No general output byte cap is implied by `canonical`; callers must apply their frame/payload cap and closed field schema.

`PartialFrame` validates an exact integer absolute deadline and a positive payload cap no larger than131072. It accepts only bytes, retains at most one four-byte header and the declared bounded body, rejects zero/oversized length before retaining body bytes, and returns the number consumed so a coalesced suffix remains caller-owned. Complete and failed readers cannot be reused. Failure clears retained buffers and remains poisoned.

Its first nonempty feed fixes `min(first_byte_ns + 2s, deadline_ns)`. Later progress and empty feeds do not renew it. Every feed/tick checks caller time for exact type, monotonic order and expiry, with equality treated as expired. EOF before completion fails, including an empty/truncated header. These are deterministic call-time checks: no autonomous timer, scheduler or physical responsiveness has been implemented.

The caller must provide the actual first-byte observation time, including coalesced frames, and enforce receive allocation and aggregate buffer quotas. Input bytes already exist before feed; completion briefly duplicates the bounded body as immutable bytes. This module does not establish a total process-memory bound or timely invocation of tick. These limitations are already stated in the matrix and do not constitute additional implementation authorization.

## Syntax and future import boundary

Static AST parsing succeeded for the frozen wire and test files. The policy reference also parses but has no `_step` definition; its declared missing transition implementation remains HOLD and was not repaired or functionally reviewed.

Wire imports only `base64`, `hashlib`, `json`, `math`, `re`. Its module-level call targets are the local inert descriptor constructors and `dict`; no I/O, native call, transport, process, clock sampling, product import or effect callback appears in the reviewed load boundary. Preserved topology schema constants are constructed on import, but construction does not validate their semantics.

Tests import standard-library `base64`, `hashlib`, `importlib.util`, `pathlib`, `unittest`, then load only the fixed sibling core-wire-20.py. No policy/helper/session/runtime/product module is loaded by that declared boundary. Candidate calls in the tests are limited to PartialFrame, `_parse`, b64/literal descriptors, canonical/digest/seal and validate_value. AST method counts are PrimitiveTests9, CanonicalTests8, PartialFrameTests15: **32 authored, zero executed by this review**.

The assertions cover exact types and closed records, base64/hash/name bounds, canonical/digest behavior, depth/node caps, frame splits and sizes, fixed trickle deadlines, clipping/clock errors, coalesced suffix, EOF and poisoned reuse. They do not assert role authorization, replay counters, lifecycle/revocation/migration/retirement behavior or native effects. Preserved schema maps and framing dispatch APIs outside the generic subset are unaccepted topology-bound drafts, despite sharing the same source file.

The matrix's future command is recorded solely as a proposal:

```text
.pytest_cache/agent-clean-win/Scripts/python.exe -I -S -B .orchestration/reports/BACKEND-OCR-001-publication-core-tests-20.py -v
```

It remains NOT_RUN and needs separate activation, interpreter verification and exact input rechecks. This report grants no invocation permission.

## Remaining disposition

Policy ordinary/migration/retirement transitions and missing `_step` remain INCOMPLETE_TOPOLOGY_HOLD. No full codec/schema, eight-principal capacity model, pump, lifecycle implementation, physical admission serialization, qualification or desktop contract is accepted here. No bridge/DB/model/Docker/native/build/source-application claim follows. Desktop impact decisions and the frozen17/18/19 scope remain preserved.

Actual reviewer actions: named-file reads, raw SHA256 checks, and an isolated stdlib AST-only inline inspection of source bytes/import declarations/module-level expressions/method counts. No candidate imports, tests, probes, source edits, generators or preservation inventory reruns occurred. Only this review artifact was created; branch/commit null/null.
