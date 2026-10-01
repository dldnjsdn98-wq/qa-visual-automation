# Independent fake-test design17

Status: FROZEN_FOR_PARENT_AND_MILL_STATIC_GATE / NOT_RUN. Requested Sol/high, actual model unverified. Exclusive ownership: this design and BACKEND-OCR-001-realrunner-fake-tests-17.py. Parent owns pure core, fixture/runtime adapters and wrapper. Concrete parent API and saved core17 were read; independent unittest module now authored without execution/import.

Read PHASE-3-realrunner-lifecycle-design-01.md, retained lifecycle16 and review/static-case16 material. The16 proposal does not provide an executable lifecycle API. New opt-in fixture/image provenance is the chosen direction; source application/runtime remain HOLD. Preserve ordinary fixture behavior separately. Fake tests cannot establish finalizer survival, native ownership, database permissions or real cleanup.

## Fake boundary

Use standard unittest with independent in-memory fakes injected into the parent pure core. Synthetic clock advances explicitly; never sleep. Journal records copies of structured synthetic values and operation order; durable publication is a fake acknowledged event, not a file write. Database/resource fake stores exact identity tuples and call histories; never SQL, sockets, subprocesses or drivers. Writer fake exposes explicit stopped/unknown/alive states. Deterministic injected exceptions carry synthetic sentinel data only. No temporary directories, Path reads/writes, environment mutation, product imports, fixture/adapters imports or monkeypatching a real connection.

Parent must provide an explicitly reviewed way for this test module to access only the pure core. Loading the runtime wrapper just to reach its pure functions is not acceptable. Static inspection must account for the core's transitive imports and module-level work before parent+Mill approve one execution. All real adapters stay unconstructed and unreachable. Tests should assert externally meaningful mutation permissions and retained uncertainty, not reproduce state-transition implementation.

## Required scenarios and independent oracles

| Scenario | Controlled fault/evidence | Required observation |
| --- | --- | --- |
| Confirmed baseline | Valid exact identity, publication acknowledgements, fixed fake clock | Intent acknowledged before create; confirmation before migration/body; writer stop and ownership verification before drop; drop confirmation distinct from request |
| Prepublication failure | Initial journal publish rejected, interrupted or uncertain | Zero resource mutation; no claimed ownership; original publication failure retained |
| CREATE reply loss | Fake records resource creation then raises acknowledgement loss | Exactly one CREATE; no migration/body, no blind CREATE retry or DROP; durable uncertainty retained even if fake resource exists |
| CREATE failure without outcome proof | Exception before caller can establish whether resource exists | No inferred absence or compensating DROP; distinguish from positively attested no-dispatch |
| Collision | Exact intended name already belongs to another identity | No CREATE, migration or DROP; do not adopt by UUID/name prefix |
| Confirmation publish failure | CREATE acknowledged but confirmed-identity publication fails | No migration/body; retain known resource facts and unresolved lifecycle; no destructive compensation without the API's explicit safe authority |
| Ownership drift | Change each supported server/lease/name/OID/owner/nonce field separately | No DROP on any mismatch; no broad lookup or prefix cleanup; no false cleaned flag |
| Writer alive/unknown | Stop request not acknowledged or interrupted | Stop-request is not stopped; no destructive cleanup until positive bounded writer-stop evidence |
| Interrupted body | Body raises or interruption reaches cleanup boundary | Original body failure preserved separately from cleanup failure; only previously confirmed ownership eligible for cleanup |
| Deadline boundaries | Before start, exact equality, just after; fake operation advances clock across boundary | No expired productive mutation; control timeout never exceeds phase/absolute remainder; no hidden budget reset |
| Recovery budget exhausted | Clock consumes the600s total or selected phase cap | No added grace/retry outside remaining allowance; residual uncertainty remains visible |
| DROP prepublication failure | Drop intent acknowledgement fails | Zero DROP; do not destroy the only evidence |
| DROP reply loss | Fake removes resource then raises, or leaves resource and raises | Both remain unconfirmed until explicitly authorized exact-state recovery; one DROP only, no blind retry |
| Terminal publication failure | Result/log/journal publication fails after terminal work | No success promotion or resource-removal permission that erases sole evidence; prior outcome retained |
| Secret-safe error evidence | Synthetic secret sentinel embedded in fake exception/output | No sentinel in retained publication values; bounded chosen sanitization policy, no fictitious complete raw retention |

Numbers here are design rows, not executed/collected case counts. Concrete parameter expansion and exact assertions await API; do not advertise historical29 as test results. Successful assertions must include operation count/order and durable facts, not only an exception class or state label. Especially compare identical externally observed reply-loss outcomes when the fake's internal create/drop actually succeeded versus did not succeed.

## Concrete API integration and remaining coverage

The tests load ONLY the fixed sibling BACKEND-OCR-001-realrunner-core-17.py through importlib. That core imports json/re only; no runtime adapters. Test imports additionally use pathlib/sys to construct the fixed import path and register the module. No test file discovery, reads of model/config/credentials, filesystem mutation, subprocess, database or network is performed by the tests. Parent should run with -B/PYTHONDONTWRITEBYTECODE to prevent loader bytecode writes. Fixed module load is the sole intended code-file read.

Implemented against Deadline, OwnedDatabase, parse_inputs and safe_result. Independent synthetic input dictionary has all16 schema fields; it is not synthesized from core.KEYS, and its paths are never probed. Subtests cover exact16384-byte inclusive bound, duplicate keys, missing/null/unknown fields, bool-versus-int handling, identifiers, unsafe paths, old-image rejection, identity mismatches, lost replies with both actual fake outcomes, publication failures, deadline expiry across fake calls, writer fences, cleanup uncertainty and result scope. No implementation algorithm is duplicated.

Earlier static blocker, now corrected by parent: safe_result formerly accepted cleanup=1 or1.0 through tuple equality. Latest core raw SHA256 c9afdbc33e26dac3df6284a39b2c867511817e78a96162e1883ed0c7ce598dd6 explicitly requires type(cleanup) is bool. Read-only inspection confirms that correction; it is not a test result. test_numeric_cleanup_is_not_positive_boolean_attestation remains unchanged and rejects unsafe promotion (GateError or non-PASS acceptable). Its comment describes the earlier finding. No failing test run was performed.

Core does not expose a migration/body/container/evidence-retention executor or watchdog. Thus tests verify the ownership grant and no dangerous fake operations, not actual migration inhibition, interrupted OS writer survival, container retention or a surviving observer. RuntimeError at the writer seam models lost/interrupted acknowledgement, not SIGKILL or Python BaseException handling. Error-publication test covers sanitized exception classification only, not arbitrary log redaction. Those unimplemented surfaces remain parent/Mill review obligations, not fake coverage claims.

Core uses a boolean adapter verification result; tests vary failure before/after writer fencing and vary all returned CREATE identity fields. They do not claim the adapter correctly attests real server/lease/OID ownership. release() has an independent test showing it cannot erase quarantine or mutate; no implicit release-finally guarantee is assumed.

Deadline refinement incorporated: productive tests explicitly enter setup first. New boundary tests reject missing setup and setup elapsed120/120.001, accept119.999, allow teardown/recovery after expired setup while absolute budget remains, and reject recovery at absolute600. Source has42 unittest methods (subtests additional); none executed. Frozen test raw SHA256 4f11dcd4991bf3bd704d5b9afedd91d3fcee27342ede905e488b01717bd43184; unchanged following parent bool correction.

Earlier interface checklist retained for review:

Provide exact pure core path/loading contract, callable signatures and return/error types; immutable input identity and phase/deadline representation; injected clock/journal/resource/writer seams; publication acknowledgement semantics; explicit recovery permissions; structured failure and cleanup outcome schema. Identify which scenarios are outside the implemented pure core so missing coverage is reported rather than simulated by testing our fake itself.

Use proposed phase caps120 setup +300 productive +60 teardown +30 terminal evidence +90 recovery, total600, only as supplied by parent API; tests exercise boundary semantics without adopting unrelated runtime behavior. Real start/stop, server lease continuity, forced DROP identity-race prevention, watchdog survival, image/model/network enforcement and actual DB ownership remain runtime/static-review prerequisites.

## Execution gate

No tests executed. Result-attestation correction is statically confirmed; parent and Mill must still PASS the exact static fake boundary before execution. Parent alone captures one scoped unittest execution against frozen files and records argv/source hashes/stdout/stderr/results. A failure allows diagnosis/static proposal only, no automatic rerun. Source-derived test-method counts are reported separately from subtest cases; no unittest discovery/import has been invoked by this author.
