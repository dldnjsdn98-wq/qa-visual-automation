# core20 reusable wire subset checkpoint

Status: **PURE_SUBSET_CHECKPOINT / PROPOSED_NOT_RUN / UNAPPLIED**. Requested Fermat Sol/high; actual served model unverified. CR-DESKTOP-001 steering and saved IMPACT-DESKTOP-BACKEND-001-03.md narrow the old core20 assignment. This is not core20 completion or desktop protocol acceptance.

Saved original wire checkpoint SHA256: `17d45fe6b311b9cfa7993b7fe1ee6b1a9299b80aa0305078be1878ed181a0bf9`. Its message/operation/private/migration/retirement schema maps remain preserved topology-bound draft code. No new role/state/sequence, principal accounting or pump topology implementation was added after steering. Generic `_check` safety checks, `validate_value` and `PartialFrame` are the only functional follow-through. The module docstring now separates these scopes.

## Reusable public subset

- `WireError.code`; `validate_value(spec, value)` with exact closed, locally authored descriptors and no callable descriptors.
- `canonical`, `digest`, `seal`: sorted compact ASCII JSON, bounded tree, whole-object SHA256 and whole-record seal excluding the newly added digest. Generic serialization permits finite floats; explicit schemas restrict where floats are legal. Serialization/hash alone is neither schema validation nor authentication.
- `PartialFrame(deadline_ns=..., max_payload=131072)`: raw four-byte big-endian framing only; no schema or JSON dispatch. Explicit monotonic nanoseconds, fixed `min(first_byte_ns+2s, deadline_ns)`, no progress renewal, exact integer types, bounded header/payload storage and terminal completion/failure.
- `feed(bytes, now_ns) -> (payload_or_None, consumed_count)`, `tick(now_ns)`, `eof(now_ns)`, `buffered_bytes`. One frame per instance. Coalesced suffix remains caller-owned; no internal queue. Input is already allocated by the caller; this code does not qualify upstream receive allocation or aggregate buffer accounting. Completion briefly copies the bounded body to returned immutable bytes. Deadlines are checked at each explicit invocation; this is not autonomous timing or a scheduling guarantee. Caller must pass actual first-byte observation time, including for coalesced frames, rather than resetting time at later parser admission.

## Authored coverage (not executed)

| Test class | Methods authored | Assertions |
| --- | ---: | --- |
| PrimitiveTests | 9 | Exact integers excluding bool; finite exception; bool/literal distinctions; unknown/malformed descriptors and types; closed nested records; names/text/hash; canonical base64 padding bits and decoded caps; unique capped arrays |
| CanonicalTests | 8 | Exact serialization; duplicate keys/noncanonical bytes; parser cap; ordinary/base64 string limits; depth12/node2048 boundaries; invalid JSON types/nonfinite values; digest includes every field |
| PartialFrameTests | 15 | Every header/body split; fixed trickle deadline; partial header timeout; just-before completion; absolute clipping; empty input; pre-byte deadline; zero/overmax/huge lengths; size1/max; smaller caps; coalesced suffix; truncated EOF; clock rollback/types; poisoned retry; constructor/input types |

Expected discovery: **32 unittest methods**, with additional subtests. This is a source-authored count, not an observed run count. No tests claim role/replay/revocation/state/migration/retirement or native behavior.

## Fixed import boundary and proposed command

The standalone test file imports stdlib `base64`, `hashlib`, `importlib.util`, `pathlib.Path`, `unittest`. Its sole explicit candidate loader resolves the exact sibling `BACKEND-OCR-001-publication-core-wire-20.py` under a fixed module name. Wire imports only `base64`, `hashlib`, `json`, `math`, `re`. The loader necessarily executes module definitions during a future authorized run, including preserved schema constants; it does not import unfinished policy, helpers, runtime adapters or product packages. Test bodies use only in-memory values and synthetic times; no subprocess/network/file writes, environment edits or callbacks. No fake I/O qualification is asserted.

Proposed future PowerShell command, root `C:\Dev\qa-visual-automation`:

```powershell
& .pytest_cache/agent-clean-win/Scripts/python.exe -I -S -B .orchestration/reports/BACKEND-OCR-001-publication-core-tests-20.py -v
```

**NOT_RUN**. Interpreter and final source identities must be verified by the later authorized executor. Independent static review and separate execution activation remain required. No tests/imports/AST execution/native/DB/Docker/model/build/generators/inventory were run by this slice; ordinary named-file reads, patch writes and hashes only. No17/18/19/product edits. An intermediate patch context mismatch made no change and was corrected as an ordinary text edit; no permission denial, escalation or bypass occurred.

## Remaining gaps

All preserved established/preauth/private/receipt/message schemas are untested drafts, not validated by these tests and not a desktop contract. Policy20 remains partial and is not loaded. No role/sequence validator, eight-principal accounting, pump, lifecycle/migration/retirement transitions, transport or integration work was completed. No physical responsiveness, first-byte timestamp capture, native memory bound, cleanup or qualification is proven. No further slice/follow-up is activated by this checkpoint. Branch/commit null/null.
