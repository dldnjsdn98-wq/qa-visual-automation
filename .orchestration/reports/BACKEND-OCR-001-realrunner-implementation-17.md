# Backend03 prospective lifecycle implementation17

Status: UNAPPLIED / REVIEW_IN_PROGRESS / RUNTIME_HOLD. Authority: PHASE-3-realrunner-lifecycle-design-01.md. PM selected explicit opt-in test-fixture instrumentation and a subsequent NEW image. Existing932 and implicit overlays remain held;16 artifacts are unchanged.

## Exact eventual claims

| Current own report bytes | Eventual source target, only after separate application gate |
|---|---|
| BACKEND-OCR-001-realrunner-conftest-proposed-17.py | tests/backend/conftest.py (replace exact baseline5561e5cd0d490b9385075b9d8a34b725752223ffda695c8bf51c6c610e2da79b) |
| BACKEND-OCR-001-realrunner-core-17.py | backend/tools/ocr_qualification_core.py (new pure policy) |
| BACKEND-OCR-001-realrunner-runtime-17.py | backend/tools/ocr_qualification_runtime.py (new real DB adapter, qualification helper and inner launcher) |
| BACKEND-OCR-001-realrunner-wrapper-17.py | backend/tools/ocr_qualification_wrapper.py (new host supervisor) |

No target was written. The fixture diff is exact against the current raw fixture; final application bundle additionally includes three new modules. Existing117 inventory plus those3 infrastructure modules gives prospective120 closure, replacing the conftest identity. New image ID and final applied source manifest are still unknown;932 is rejected by pure input policy.

Ordinary fixture logic is preserved. Parent static AST comparison removed only the explicit opt-in import/configure prefix, qualification branch and three no-op-when-disabled hooks and found the remaining AST equal to the original. Current source raw hash still equals the baseline. No ordinary or proposed fixture was imported to prove this.

## Concrete lifecycle

QA_OCR_QUALIFICATION_INPUT opt-in activates preflight before app/settings imports. It requires complete closed inputs, expected explicit DB/storage/environment settings, no backend/.env,120-source identity match and six approved model artifacts before fixtures can touch DB. Otherwise the original test fixture path is used unchanged. A blank/malformed opt-in is not a fallback to ordinary DB behavior; preflight fails.

The dedicated-server adapter keeps a fixed session advisory lease. Approval must attest exclusive disposable server ownership, exact system identifier/role, DB-only egress and FORCE drop authority for the one newly owned DB. It checks system identifier/current role/lease before exact-name absence lookup. It does not list databases, infer names by prefix, create accounts/grants, or fall back to a shared server. Existing privileges needed for pg_control_system, CREATE DATABASE, its own marker and guarded drop must be supplied externally; no grants are issued.

OwnedDatabase publishes identity before any adapter call, CREATE_INTENT before one CREATE, and CREATE_CONFIRMED only after exact OID/owner/server/nonce readback. CREATE and engine/migration setup are protected by the new generator lifecycle. Unknown replies, name collisions, invalid identity, expired deadlines or failed journal publication quarantine and never retry CREATE or blindly DROP.

Before teardown, the ordinary client lifecycle and engine disposal run. The adapter rechecks ownership, disables new connections only on that exact owned disposable database, checks active sessions are zero, rechecks identity under the held exclusive server lease, publishes DROP_INTENT and issues one exact DROP WITH(FORCE). It records confirmed absence separately. An active writer or drift causes quarantine, not force termination to manufacture ownership. The advisory lease is cooperative; the externally attested exclusive server is mandatory to prevent another privileged actor replacing an identity during the check/drop interval.

DB methods have bounded daemon-thread calls and SQL statement/lock timeouts. Any failed/timed-out operation poisons the connection and forbids reuse or racing cleanup. The in-flight operation may still complete, so uncertainty is retained; the external supervisor ultimately stops the entire owned container. This is not a claim that cancelling a Python thread cancels a SQL mutation.

## Supervisor and timing

The foreground launcher validates all inputs/approvals and publishes fresh container/database/server/image identities in a newly owned evidence directory before dispatch. It starts a detached, bounded supervisor and publishes its PID/nonce. That child must observe its own receipt before container mutation; if the parent dies before publication, it times out without creating a runtime container. The detached supervisor owns the single create/start, phase monitoring, terminal retention and exact cleanup. It discards CLI stderr, bounds captured CLI stdout in memory, and never logs a password or entire inspect environment.

The supervisor first proves exact container-name absence. CREATE response uncertainty permits one exact-name identity reconciliation (name+nonce+image+ID), never another create. START uncertainty is reconciled through the same ID. A lost/changed identity never permits stop/removal. On success it retains sanitized test results and terminal facts before non-force rm. On failure it uses bounded recovery to stop only a positively identified owned container and leaves container/DB evidence quarantined; it never performs external DB cleanup or discovery by prefix.

Both acknowledged and reconciled CREATE paths must attest actual2GiB memory/swap, approved network, exact three bind mounts with model/control read-only and evidence writable, linux/amd64 image, and never-started created/not-running state with zero start/finish timestamps before START. Restricted inspect omits Config.Env. CREATE and START replies are retained separately from later inspect outcomes, so a successful reconciliation cannot erase the original failure/exit.

Proposed caps from16 are implemented as one monotonic absolute600s with setup120, productive300, teardown60, evidence30, recovery90. Control operations consume at most their remaining phase cap, with15s ceiling and reserved CLI termination grace; container stop10s is inside recovery. Phase reentry cannot extend a budget and a late marker cannot reset an expired cap. Child runtime uses independent caps plus host supervision; clocks are not assumed comparable across Windows host/Linux VM.

The productive phase is explicitly the pytest call interval, including upload/profile setup and run_once; the runner still independently asserts its300s attempt constant. This external300s test-call cap can fail a very slow setup/attempt before the runner's own full300s expires. It is a bounded success-path qualification, not proof of300s exhaustion or a change to production timeout semantics. Phase detection is polled; absolute host supervision remains authoritative. Reviewer/PM must accept this measurement scope, not interpret it as precise runner-only timing.

A foreground process exit is covered by the independent supervisor. Host/daemon loss or forced death of the supervisor itself can still leave uncertain resources; durable intent and exact identity are preserved, and this proposal does not claim finalizers survive those failures. No automatic later cleanup is authorized by leftover files. Recovery requires a separate exact-identity review if normal bounded ownership handling cannot complete.

## Output, identity and inputs

One policy resolves16's alternative log strategies: discard raw process stdout/stderr; never publish raw exception text. Raw pytest XML is kept only in the owned container's temporary storage, parsed with a4MiB input cap, and never exported. Closed-schema counts, fixed digest and numeric exit status become result.json; DB journal contains only exact nonsecret identities and enum reason codes. Failure to produce safe evidence is unresolved, not successful silence. A quarantined stopped container can still contain raw XML; its retention is explicit and it must not be exported as public evidence.

Diagnostic evidence retains closed-enum error codes, phase, last control operation, numeric exit (or null for unknown), known identity and separate original/recovery cleanup uncertainty. DB adapter failures retain only a whitelisted exception category and validated five-character SQLSTATE, never its message/SQL/parameters. Fixture and inner-launcher failure records are separate from test counts. Failure to persist recovery evidence remains unconfirmed; no fallback cleanup or fabricated PASS follows it.

The opt-in makereport hook retains only setup/call/teardown outcome and bounded duration, never longrepr. Inner errors retain observed pytest exit separately from launcher exit and processing stage. On a successful call, the helper reads a bounded exact owned-DB join before disposal/drop and retains run/OCR/verification UUIDs, linkage/status observations, region count and native-package count without text/model data. Selected existing JUnit properties preserve child PID/exit/cleanup, timing and source hashes tied to the source manifest and CREATE/DROP identity. The pinned node intentionally emits database-name/digest properties twice: only exact multiplicity2 with equal values is accepted for those two; all other required properties must occur once. No last-value-wins parsing or arbitrary property export is used.

## Host publication blocker and narrow next interface

Current Windows host cannot execute this proposal: after complete document/input validation, `verify_bundle()` requires POSIX O_DIRECTORY support and otherwise raises DIRECTORY_DURABILITY_UNSUPPORTED before evidence-root creation, watchdog dispatch, Docker or DB activity. With the supplied null template, it stops even earlier at MISSING_INPUT. No directory-open probe or privilege/ACL fallback was attempted. This is an explicit unresolved infrastructure boundary, not a claim of Windows-host execution readiness.

The implemented POSIX writer flushes file data and the containing directory after exclusive creation; new root/control/evidence directory entries and control-file publication are also flushed. This does not prove the whole protocol survives every crash or that an arbitrary filesystem/daemon honors durability. It is a static implementation requiring later scoped validation on the approved storage.

Cross-process records are published as complete immutable files: exclusively create same-directory temporary bytes, fsync/close them, atomically hard-link to the absent final name, fsync the directory, unlink only the owned temporary link and fsync again. Existing final names fail rather than overwrite. Consumers independently sync the parent directory after reading a complete published file before acting; merely observing receipt/phase existence is insufficient. Unsupported hard-link/directory durability fails closed. CREATE's returned ID must also match64 lowercase hex before it can become an inspect argument.

A later reviewed host-specific publication adapter must provide `publish_new(path, bounded_closed_schema_bytes)` and `sync_directory(path)` semantics: exclusive creation, no overwrite; all-or-error data+name durability before returning; clear failure without mutation authorization; preserved exact nonce/path ownership; no secret/raw-message persistence; bounded failure reporting and no retry/escalation on denied writes. Its verification must cover failure before/after file creation and flush, interruption/parent loss, existing-path collision, unsupported filesystem and publication failure before CREATE/DROP. Until such a Windows implementation/semantics is separately approved, the current host remains blocked. No alternate host, new platform or security setting is selected or implemented in17.

Additional environment inputs remain exact model source/bytes/access, dedicated DB endpoint/server/role/lease/privileges, approved DB-only network, owned evidence storage and durability semantics, credential availability, new image/source identity and real authorization documents. These infrastructure inputs are separate from contract10.3's Windows+Linux product qualification gate. Current Windows-native pause and both-platform-before-AVAILABLE remain unchanged; no target-specific admission waiver follows from solving host publication.

Inputs are bounded16KiB, reject duplicate/unknown keys, enforce exact scalar types, reject missing/null inputs and unsafe path/identifier forms, and require a new immutable image. Approval binds every nonsecret input through a canonical hash excluding the approval's own hash, avoiding circularity; it also carries explicit dedicated-server/egress/destructive-cleanup scope. Architect document authorizes only isolated evidence. These documents must be supplied through separate real PM/Architect gates; syntactically correct self-authored values are not authority.

POSTGRES_PASSWORD is passed only through its environment-variable name, absent from JSON/argv/evidence. All other DB fields are explicit before imports; parent environment is not copied wholesale. Unknown external paths, image, server identity, role, network, model manifest and actual approvals remain null in inputs17. No such values were probed or invented. New source/image binding must include all four prospective source targets and existing closure.

## Validation boundaries

Only the pure core may be imported by the independently authored fake suite. The runtime module, wrapper and prospective/product fixtures are excluded. Parent and Mill must inspect the frozen fake boundary before ONE focused invocation. Fake DB operations/journals/clocks are in-memory and cannot reach actual adapters. Meaningful cases cover prepublication, collision, uncertain CREATE/DROP replies, identity drift, deadline expiry, active writers, publication failure and strict inputs. Proposed cases16 are not converted into passed tests.

Actual results, exact command and frozen hashes will be recorded in final validation/review/package artifacts. Current AST parsing of four proposals succeeded. An initial static read of Japanese fixture text used the host default encoding and failed; re-reading explicitly as UTF-8 resolved that decoding check, without importing/executing the fixture. No runtime/product/native/model/DB/network/subprocess adapter operation or source application has occurred.

Historical14 references are separate layers: package5c66f009 and executionec8262ae, as recorded with exact paths by packaging17. No mismatch is inferred and16 is not rewritten. Historical279/14/139 are not repeated. This work changes test-infrastructure proposals only; contract/platform disposition, Windows3/historicalcleanup2/04/08/production admission/allAC remain held.
