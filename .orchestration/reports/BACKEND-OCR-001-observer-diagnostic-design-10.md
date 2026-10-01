# Observer diagnostic10 — frozen UNAPPLIED static correction

Authority: PHASE-3-observer-static-rework-01.md, read completely. Requested Galileo Astra/medium; actual model unverified. Only new observer-test-prospective-10.py and this report written. No source application authorized or attempted.

## Exact prospective bytes

Input observer-test-prospective-09.py raw SHA256 73cb1432d9e23f2381474c9059b68e0149be35d9544b62b478e830134705b5ac verified before preparation. Output BACKEND-OCR-001-observer-test-prospective-10.py: 33330 bytes, 684 CRLF, no bare LF, no BOM.

- Raw SHA256: 06a18c444f3013e3f0779c7281a0479f9648a158d562dc14c30bdbb021777a09
- LF SHA256: 0df9a14848f66024eaa2aef8aa301ba35871f8c29c230df32d172030c18c689d

Only the unique final current read statement is replaced by this block:

```python
        facts.update(memory_current_before_gate=None, headroom_before_gate=None)
        try:
            current = int(Path("/sys/fs/cgroup/memory.current").read_text())
        except Exception as error:
            facts["memory_current_before_gate_error"] = type(error).__name__
            raise
```

Everything else is copied exactly from09, including its original line endings. The unchanged next statements compute headroom and assign both authoritative values into facts before the fixed headroom assertion. The read remains after baseline snapshot persistence and inside existing try/finally. No earlier snapshot substitutes for a failed final read.

## Final schema for parent / Descartes

At final sampling entry, memory_current_before_gate and headroom_before_gate are explicitly None. Any ordinary Exception from Path construction, read_text or int conversion records memory_current_before_gate_error as type(error).__name__ then bare re-raises. Thus OSError/FileNotFoundError/ValueError/TypeError carry no exception message into facts; no gate is written and the original outer finally is reached. Successful read leaves error key absent and retains original success behavior. BaseException subclasses are not intercepted; nulls still precede their propagation. Earlier snapshot/persistence failures remain earlier failures and do not imply the final read was attempted.

Fake read/parse tests should assert both nulls, exact exception type name, absence of raw error detail, no G write and one existing finish/stop. This correction does not alter serializer/recorder failure behavior: the outer nested finally still invokes _finish. Unchanged _finish itself has a pre-stop record_property call; this proposal does not claim immunity to arbitrary failures inside _finish or change that function. A targeted l1_evidence serialization-failure test must allow cleanup's own recorder/serialization operations to proceed rather than fail every serialization indiscriminately.

All other snapshot/persistence interfaces and schemas remain those of09. Type-only refers to structured facts; an externally rendered exception traceback is not sanitized by this proposal.

## Static checks actually performed

Verified unique replacement and exact inverse replacement reproduces full input text, so no unrelated text was changed. Five nonempty exact-match checks preserved _finish, _L1_CHILD, _l1_oracle, timed region from t0 through after-event-read boundary, and existing finally cleanup nesting. Verified no bare LF and calculated raw/LF hashes. No AST interpreter was invoked, no imports/tests/collection/prospective code execution. These are static text checks, not test passes.

One preparation command had a PowerShell parse error before execution, hence zero writes from that command. Corrected syntax then made one successful CreateNew of prospective10. This report uses one separate CreateNew. Zero product write attempts, denied writes, retries of denied actions, escalation or ACL operations. Existing09, candidate03 and product files untouched by this lane; other owners' prior changes are not reset.

Direct parent-task messaging returned native-ancestor routing restriction; schema was reported in commentary for parent relay. No application/build/capture manifest activation. Parent owns dependent capture pins and patches; Descartes owns synthetic proposal cases; Mill independent static review remains pending. Application permission blocker and all native/pytest/build/DB/model holds remain. Windows3/historicalcleanup2 and earlier08 failure/admission gates unchanged.