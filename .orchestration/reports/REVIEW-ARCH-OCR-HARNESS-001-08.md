# REVIEW-ARCH-OCR-HARNESS-001 / Reviewer08

Date: 2026-09-28. Root: C:/Dev/qa-visual-automation. Disposition: **CHANGES_REQUESTED (design only)**.

This is independent review of the exact proposed temporary harness topology, not final REVIEW-OCR-001, implementation acceptance, or permission to provision/run anything. The host-admin/migration amendment remains PROPOSED_NOT_ADOPTED. Canonical ARCH-OCR-001 remains DONE. Requested model: highest gpt-6-astra/medium; actual served model unverified. Bounded parent review; no support agent reused or created, no Backend agent duplication. Branch/commit: null/null.

## Exact input identities

SHA256 values below were obtained with ordinary Get-FileHash over the named files, not a reconstructed inventory. Paths are relative to the root.

| Input | SHA256 |
| --- | --- |
| .orchestration/handoffs/REVIEW-ARCH-OCR-HARNESS-001-01.md | 995586eb9898da10bb227e6267507edfac02a2aa9b9bd4e27d7aa648010ae925 |
| .orchestration/reports/ARCH-OCR-publication-execution-02.md | cdd69bdb05767ab95714fff70cab8c042a2cd9f3eca508dac5e8a2e6c5b80636 |
| .orchestration/handoffs/ARCH-OCR-publication-execution-02.md | 9981407b2bc2f18f1321fbab95e85ab51c53a23902a94bb0a8eb972d42d2af34 |
| .orchestration/reports/BACKEND-OCR-001-publication-runtime-18.py | 5d8b055ac301284bcc61a65efdf4ede7f0b47ac4c17e749a3898e1ef0b40ef6e |
| .orchestration/reports/BACKEND-OCR-001-realrunner-core-17.py | c9afdbc33e26dac3df6284a39b2c867511817e78a96162e1883ed0c7ce598dd6 |
| .orchestration/reports/BACKEND-OCR-001-publication-callsites-18.md | 43a44cb86086c3ff537926e9978d76459186361b9ebca64abe97d5ce5b3b3562 |
| .orchestration/reports/BACKEND-OCR-001-publication-integration-18.md | 1564bcaa9cd32d89d41ef22e7032a11fc5259ec18d1c1e93bf1b157781ecb880 |
| docs/architecture/phase-3-ocr-contract.md | 478fafdcf7d3876f9437137e382d41872f100dad40206a280da7551283e8dd44 |

Activation and Architect report/handoff hashes were rechecked after interruption and still matched. The two Reviewer output paths were absent before creation. AGENTS, Reviewer08 prompt, relevant state/task/acceptance/decision entries and handoff template were read. Large initial output was truncated; focused reads supplied the exact design, relevant state entries and code cited here. No complete historical audit is claimed.

## Required findings

### R08-HARNESS-001 / P1: migration-child bootstrap and positive completion are not concretely connected

Evidence: Architect report line79 specifies host Popen of fixed `docker exec <exact-owned-id> <pinned-python> -B -m backend.tools.ocr_publication_entry migration`, private bootstrap inputs and later stopped-writer review. Line95 specifies a retained Linux-parent socketpair/pass_fds path for **pytest**, not for this independently host-created migration process. Line97 requires positively acknowledged migration completion without defining its channel/identity/exit predicate. Existing runtime18 lines367-403 instead call `migrate(engine)` synchronously in database_scope and dispose that local engine before db.finish; core17 lines152-166 require fence/identity checks before DROP.

Concrete gap: a Windows Popen handle identifies the Docker CLI, not the Python migration process inside the container. The pytest parent's socketpair is not automatically inherited by a separate Docker exec process. As written, no specified endpoint delivers migration secrets/task identity or binds its completion to a retained child. Implementers could either block forever waiting for an unspecified bootstrap channel or incorrectly treat CLI exit/result JSON as writer completion. The report correctly rejects that inference on timeout, but does not yet define a positive path which replaces the old synchronous callback guarantee. This is a missing design contract, not an observed runtime failure.

Required correction by Architect02: choose one concrete private migration input/enrollment/return path supported by the selected Docker/runtime interfaces. Specify its host and container owners, one-use registration, exact run/container/image/database/nonce binding, credential delivery and closure, bounded framing/waits, and what constitutes successful migration plus confirmed child termination. Distinguish Docker exec/CLI identity from the workload process. Specify descendants, outstanding DB connections and fencing checks before teardown; missing/late/ambiguous evidence must retain quarantine without retry, DROP or lease-release claims. Preserve the single admitted invocation semantics, rather than silently adding per-statement permits or running migration on Windows. Explain how child completion travels while the requesting RPC remains outstanding, avoiding a relay/queue deadlock.

Closure evidence: a static message/process/handle sequence and exact future entry/adapter interface, with falsifiers for CLI death while migration lives, missing input, duplicated registration, child completion without reap, lost reply and migration outliving its parent. Later actual validation remains separately gated. All workload processes remain in the same 2GiB/no-extra-swap container; no deadline reset or extension of the 300s productive/600s outer budgets.

### R08-HARNESS-002 / P2: closed authorization and pre-authentication bounds are asserted, not specified

Evidence: Architect report lines57-65 bounds frames, enrolled clients, queues and lists message kinds/operations. It says operations have separately enumerated typed arguments and caller roles, but this submission does not contain those enumerations. HELLO is also described using an outer envelope containing channel_nonce/client although these are assigned during enrollment; the bootstrap variant is not defined. Line67 gives a 100ms intended tick and nonblocking TLS. Line105 proposes stalled-handshake tests but no explicit pending-handshake cap or absolute handshake/HELLO/frame deadline.

Concrete counterexample permitted by the incomplete specification: multiple peers open TLS connections and stall before enrollment. An eight-enrolled-client limit and a32-request queue do not by themselves cap pending sockets, TLS state or partially received frames. A nonblocking pump alone does not establish aggregate memory/CPU bounds. Separately, an authenticated runtime can submit syntactically valid OPEN_CHILD/REVOKE/EXECUTE messages; without a role/state/body table an implementation cannot derive the exact allowed subset or sequence from the closed outer fields. These are under-specification findings, not claims that a deployed service accepts an attack.

Required correction by Architect02: publish a compact role x message/operation x allowed-state table, exact bounded body/reply schemas and digest coverage, bootstrap-envelope rules, parent/child identity binding and default rejection. Define whether eight clients includes pending connections and proxies; bound all pending TLS/HELLO connections, partial frames and per-peer/global buffers, accepts and pump work. Give absolute handshake/HELLO/frame deadlines, including slow trickle behavior, and a saturation policy that does not let unauthenticated traffic revoke an unrelated live run. Specify control/timer priority while a mutation/request is outstanding. Unsupported/replayed/late messages cannot reopen terminal authority. Concrete constants may be selected by the owner; this review does not invent production values.

Closure evidence: a static closed schema/transition/budget table and staged falsifiers for handshake flood, slow frames, cross-role calls, spoofed child registration, queue saturation and timer starvation. No listener or certificate provisioning is needed to correct the document.

## Concurrency and authority assessment

The remote cached-grant trace at line13 is valid: grant, remote pause, host revoke, remote SQL cannot be repaired by TLS or another ACK. Host-local administrative execution removes this specific distributed authority gap if the exact owner lock covers both admission and effective revocation. Revoke-first forbids the call; admission-first admits only that operation, whose late OS/server effects may remain uncertain. Pumping an already admitted PostgreSQL operation is not permission to issue a later COMMENT/DROP. No normal cleanup follows terminal revocation. Intent/receipt/catalog entries never replace dedicated lease and exact server/name/OID/owner/nonce checks.

Important execution blocker, not a third demonstrated design defect: line71 holds the executor lock across Popen or pq send; line73 explicitly requires qualification of the pq binding. Popen responsiveness needs the same scrutiny. The100ms pump target is not evidence of bounded lock acquisition or a completed terminal revoke while such a call is stuck. Record revoke-requested versus effectively revoked, characterize lock residence and call behavior, and keep execution HOLD if the chosen native calls cannot meet the approved control requirements. Do not move dispatch to an unguarded worker or claim hard real-time behavior from a finite successful measurement. A pause before an admitted operation completes does not retroactively un-admit it; a later unrelated send is forbidden.

Administrative connection/lease relocation is a harness amendment, potentially compatible with unchanged product SQL durability and worker fencing. Application SQL and OCR remain Linux. It nevertheless adds host dependency/connectivity/credential exposure and requires explicit PM adoption after findings close. Existing workload credentials must be accurately inventoried: moving the adapter does not itself prove Linux holds no admin-capable credential. No role split, grant or privilege change is implicitly authorized. Helpers must receive neither admin nor workload credentials.

## Confinement, API basis and minimum implementation

The proposed AppContainer explicit handle list, suspended launch and retained Job/process handles are a plausible isolation direction, not verified API wiring. Fail closed on attribute/Job assignment failure before resume; record inherited handles and ambient AppContainer/ALL APPLICATION PACKAGES access. Zero network capabilities does not alone prove denial of all DB/Docker local IPC. Actual token/grants/runtime loading and memory/process limits remain unqualified.

Landlock ABI>=3 plus no_new_privs and an architecture-specific seccomp allowlist addresses distinct filesystem/syscall surfaces; inherited FDs still need closure. The exact shim-to-Python bootstrap and final seccomp installation mechanism must be pinned before implementation acceptance: how Python loads dependencies and tightens policy without accepting requests first is not established by naming the APIs. Required read/create/link/flush operations and denial of truncate/remove/metadata escape must match io18. No downgrade for unavailable features; store collision preservation is still an algorithm/namespace obligation, not a sandbox promise.

The three external API pages listed by Architect were not independently fetched in this review. Their consultation is owner-attributed research, not independent confirmation of exact Windows flags, seccomp filter or psycopg send behavior. No claim of native feasibility or platform qualification follows from this static review.

Minimum valid cut remains one host broker/executor, typed wire, one trusted Linux relay with explicit child entry modes, and confined one-shot publication helpers. The prospective claim table contains12 source/helper paths plus a test directory; it is substantial new security-sensitive harness code, not a small adapter patch. Group responsibilities if useful, but do not add a persistent service, distributed lock, generic SQL/callback RPC, another controller or additional helper container. A smaller static-first slice is closed protocol plus executor state model and the migration lifecycle specification, independently reviewed before launcher/sandbox/integration work. Exact wrappers/runtime replacements and any conftest/Dockerfile/dependency changes need separate claims. Old123 closure and image932 cannot cover new files/native shim/host dependencies.

## Decisions, entry conditions and preservation

1. Architect02 corrects the two design findings in a new explicit revision and returns exact identities for independent reconsideration. This disposition grants no authoring claim outside existing owner authorization.
2. PM01 alone decides topology adoption and staged file claims after independent closure, including credential locality and migration-writer semantics. Do not reopen the accepted product contract or waive both-OS requirements.
3. Environment/security owner identifies already approved host DB access, role/lease scope, host dependency pins, bind interface/SAN/port, protected keys, helper identities/grants, Linux features and exact store/bridge identities. Unavailable inputs mean HOLD. New certificates, grants, firewall/account/DB-role changes require explicit user/security authorization; they are forbidden in this task. Static proposal work can proceed under a separate PM claim without provisioning, but runtime cannot.
4. Full17/18/19 preservation remains **UNCONFIRMED** after the Architect constrained-language serialization failure. Prior PM matches are historical only. This reviewer did not rerun/reconstruct the checker or use an alternate runtime. Targeted hashes above do not establish full preservation. Resolve this gate through a separately legitimate disposition before dependent implementation activation; no workaround is recommended here.
5. After design closure, separately activate the smallest static/state, TLS-loopback, helper, exact bridge, packaging and DB/model stages. No stage is activated by this review. Treat saved fake39/42 and capture14 as their historical scoped evidence, not new qualification.

All AC-P3-01..04: NOT_RUN. Source/runtime/build/admission, Frontend04 and final REVIEW-OCR-001 remain HOLD/BLOCKED. Windows same-cause3 and historicalcleanup2 pauses remain. Korean bridge/smoke and both-OS qualification remain required. Originals/history and product PostgreSQL/worker leases are unchanged. Host/storage/transport loss stays outside PROCESS_INTERRUPTION guarantee; sole-controller loss leaves uncertainty, never automatic resume/replay/deletion.

## Actual commands and results

- `Get-Location`, named `Get-Item`, `Get-Content`, focused `Select-Object` slices and `rg -n -C` over the named design/state/source files: static evidence inspection only. Exact requested root was readable. No source imports or execution.
- `Get-FileHash -Algorithm SHA256 -LiteralPath <exact named inputs> | Format-List`: primary three identities MATCH; compatible-reference identities recorded above. The primary hashes matched again on resumption.
- `Test-Path -LiteralPath <two own output paths>`: both False before creation. Only these two files are written with apply_patch; saved readback/hash is the final artifact check, not a test of the design.
- An earlier `rg --files .orchestration/reports -g '*publication*18*' -g '*publication*19*'` returned names and AccessDenied for historical temporary evidence directories. No retry, alternate access method or permission change targeted those directories. No complete inventory result is claimed.
- Tests, candidate imports, AST execution, native/filesystem qualification, process-loss, TLS loopback, DB/model/Docker/build, ACL/security/provisioning, commit/push: **NOT_RUN**, outside authorization. Normal document reads/writes are not native qualification probes.

Next owner: PM01 for disposition and Architect02 design correction routing. This report/handoff is the deliverable; no PM task/state file was edited and no message was sent to another chat by this reviewer. A relayed request from another chat is not itself direct user authorization for outbound messaging.
