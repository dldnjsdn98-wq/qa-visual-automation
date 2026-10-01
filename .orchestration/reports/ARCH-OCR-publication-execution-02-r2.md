# ARCH-OCR-HARNESS-001: corrected execution design r2

2026-09-28. Architect02, C:/Dev/qa-visual-automation. Requested highest Astra/medium; actual served model unverified. Parent bounded correction: no suitable existing Architect agent ID was available, no Backend support agent duplicated, no new agent/app task. Branch/commit null/null.

**SUBMITTED_FOR_INDEPENDENT_REREVIEW; PROPOSED_NOT_ADOPTED; NOT_EXECUTABLE.** R08-HARNESS-001/002 closure is requested, not self-awarded. Existing review_result remains CHANGES_REQUESTED. This self-contained revision changes only those findings and their directly related lifecycle/budget definitions. It does not apply code or promote any gate.

## 1. Authority, deltas and review map

Activation `.orchestration/handoffs/PHASE-3-publication-execution-rework-01.md` SHA256 `2298aa1ddcf06203cc2c72095d216e9dd27dea2e81f0cd2638b1a9df0506632d`. Reviewer report `.orchestration/reports/REVIEW-ARCH-OCR-HARNESS-001-08.md` SHA256 `e8694ee24f65e6cfed725b262ccdaed882ee14cc1766f509bd7a43753d01db2a`; reviewer handoff `1bb1b5d35d9b6423ff98d82ed1fc3b9c6549724ef0b14446added7989a70595c`. These three named hashes were independently matched in this correction turn.

Immutable r1 report SHA256 `cdd69bdb05767ab95714fff70cab8c042a2cd9f3eca508dac5e8a2e6c5b80636`; paired r1 handoff `9981407b2bc2f18f1321fbab95e85ab51c53a23902a94bb0a8eb972d42d2af34` (reviewer-pinned references, no full preservation claim). r2 replaces r1's unspecified private migration bootstrap with an attached Docker-exec gateway and a directly retained relay child. It replaces generic role/body assertions with the exact grammar, dispatch table and budgets below. Other topology, publication, confinement and acceptance semantics remain stated explicitly here.

| Finding | Corrected sections | Closure trace / falsifier |
| --- | --- | --- |
| R08-HARNESS-001 P1 | 3-5, 7-9 | Registration -> admitted gateway -> private child -> result -> direct reap -> gateway exit/CLI reap -> server quiescence. Any success without this conjunction, or a blocked request preventing event processing, fails closure. |
| R08-HARNESS-002 P2 | 6-8, 10 | Preauth envelope, role/state tagged unions, digest coverage, bounded pending/partial/queue work. A ninth logical principal, fifth pending connection, trickle deadline renewal, cross-role execution or timer starvation fails closure. |
| Retained execution blockers | 2, 11 | Popen/pq-send lock residence remains unqualified; full17/18/19 preservation UNCONFIRMED. Neither is represented as resolved by this document. |

## 2. Unchanged architecture and authority boundary

One existing Windows host broker owns the Controller, live catalog, Docker invocation and the qualification administrative PostgreSQL connection/lease. Linux retains OCR pytest, ordinary application SQL and migration in the **same exact owned container, 2GiB/no-extra-swap**. Its PostgresAdapter is a typed RPC facade; no SQL string or Python callback is shipped. Administrative CREATE, COMMENT, fence and DROP each require a separately published exact intent, producer completion, independent consumer validation, local gate consumption and live ownership checks. Migration remains one admitted invocation; this is not per-statement migration permission or host migration execution.

The host-local amendment remains NOT_ADOPTED. If approved host DB connectivity, dependencies or this authority placement is unavailable, retain HOLD. Remote cached grants are not a fallback: grant -> Linux pause -> host revoke -> Linux execute remains a failing trace, regardless of TLS or an extra ACK.

Local executor prepares bytes/arguments before admission. Under its sole lock it checks controller state, host deadline, exact retained intent and ownership, consumes_once(host_now), and immediately enters the fixed Popen/pq send call. It never returns a grant or queues a callback between those steps. `revoke_requested` is an independent sticky ingress latch: the pump can set it without acquiring that lock, closes normal request admission and cancels queued work. `effectively_revoked` is set only after the executor lock is acquired and the Controller terminally revoked. An admission that wins before the latch/lock order is resolved is conservatively already in flight; it may complete late. The next admission must check the latch inside the lock. Events can record requested/effective timestamps separately. No ACK may claim effective revocation before that transition.

The100ms pump target concerns event/timer service only. It is **not** a bound on completed revocation, native calls, lock acquisition or OS scheduling. Lock-held Popen and pq send must both be qualified; a stuck call leaves requested-but-not-effectively-revoked/uncertain state. Do not move calls to an unguarded worker. Already admitted DB/server or Docker work is not rolled back by connection/CLI loss. Revocation forbids new ordinary publication and resource cleanup. Terminating an exactly retained publication helper is a narrowly separate containment capability, not permission to stop/remove a guessed container or database.

Publication remains PROCESS_INTERRUPTION with host/storage/transport operating: canonical18 record envelope <=32768 bytes, data <=16000, exact run/operation/sequence/approval/digest, physical name `r-<full envelope sha256>`, no overwrite. Windows io18 uses CreateFileW/full WriteFile/FlushFileBuffers/close/MoveFileExW WRITE_THROUGH without replace/copy; Linux uses exclusive pending/full write/fsync/close/same-directory no-overwrite link. Separate consumer verifies exact bytes/file identity and flush. Both helpers must positively exit before readiness. Late/missing/foreign completion, collision, failed flush, uncertain close or reap quarantines; file existence/readable JSON is never authority. Prepared manifests are separate immutable inputs. No directory-fsync no-op, scan-based recovery, independent Linux Controller or automatic replay/deletion.

## 3. Processes and selected migration transport

Names here describe identities, not extra services:

- H: sole host broker/executor, retained by its external launcher through process HANDLE/creation identity/private nonce pipe. W: wrapper in H, with a local port.
- R: trusted Linux runtime relay already present for runtime/pytest injection. It has the only Linux mTLS client key and keeps pumping independently of pytest. P: its directly spawned pytest child, private socketpair, no TLS key. R retains P's process identity.
- C: host Popen handle for a **Docker CLI**, not the migration process.
- G: a tiny `migration-gateway` entry created by Docker exec in the same container. It moves one private bootstrap frame to R and waits for a bounded control response. G never imports migration code or opens a DB connection.
- M: the **actual migration workload**, directly spawned and reaped by R after the one-use bootstrap is accepted. It receives one inherited socketpair and no broker/TLS/admin handle. It has no general publication/RPC authority.

The supported Docker interface selected is the ordinary attached, non-TTY CLI:

```text
docker exec -i --user <approved-existing-uid:gid> <full-owned-container-id> <pinned-python> -B -m backend.tools.ocr_publication_entry migration-gateway
```

No shell, detach, privileged flag, command supplied by P, or secret in argv/`--env`/labels is allowed. `<...>` are independently approved values, not executable examples. H's Popen uses stdin/stdout/stderr pipes and explicit environment/handle inventory. `-i` carries the private bootstrap bytes. Docker exec does not inherit P's socketpair; r2 makes no such assumption. The Docker daemon's internal ExecID is **unavailable/null under this selected CLI interface**, never guessed from container PID or CLI PID and never used as termination proof. G's kernel-identified process and M's directly retained child supply the relevant independent identities. C exit alone is insufficient.

R binds one filesystem AF_UNIX SOCK_STREAM rendezvous socket at a fixed, approval-pinned path in its already prepared private tmpfs directory (0700 directory,0600 socket, no credential file). Qualification must establish parent/namespace/ownership/no competing writer; no provisioning is authorized here. It accepts only the single pending G registration, obtains SO_PEERCRED, opens a pidfd while G remains connected and checks expected UID, same container PID/mount/cgroup identity, and source/runtime registration. Kernel peer credentials alone are not authentication: G must also present the host-created256-bit one-use token over this channel. Untrusted peers cannot claim role M or P. Privileged or same-UID compromise of trusted runtime code remains outside the harness process-interruption guarantee; honest-process failures and helper confinement are in scope.

R creates M with `subprocess.Popen(..., close_fds=True, pass_fds=(child_socket,), env=<explicit nonsecret minimal env>)`, retaining Popen and pidfd before delivering credentials. A fixed native entry shim sets PDEATHSIG, verifies its expected parent after setting it, closes undeclared FDs and execs the pinned Python `migration-child` entry. Parent-death signalling is mitigation only, never a reap proof. The Python entry loads the pinned synchronous dependencies, then invokes the pinned native no-new-privileges/no-spawn filter before sending READY or receiving secrets. The filter denies fork/vfork/clone/clone3 and subsequent exec, including new threads, on every supported syscall ABI; unsupported ABI/filter/bootstrap fails before migration. This deliberately requires a synchronous single-process migration implementation. If the pinned migration requires threads/subprocesses, this design is unavailable until separately reviewed; do not relax the filter or silently permit descendants. G likewise installs its pinned no-spawn profile before reading the token, closes undeclared FDs and denies new AF_INET/AF_INET6 sockets; its only new socket is AF_UNIX to the pinned relay. Both profile identities are in the externally approved source/qualification descriptor. A G profile/bootstrap failure prevents a success proof too; neither G nor M may leave an untracked descendant.

M has DB network capability required for migration, unlike the evidence-only publication helper. R sends only the existing approved workload credential, not H's broker/TLS material. Credential locality remains unresolved: runtime18 already expects POSTGRES_PASSWORD in container environment, and Docker exec inherits container environment. Therefore G/R/P may already have that existing credential; clearing their Python environment is not evidence that original /proc/environ or same-UID access never exposed it. The actual profile must inventory this; r2 claims **no new credential/role/grant split**, and does not claim Linux lacks admin-capable credentials. H/R must never hand any of these credentials to publication helpers. G forwards a token and identity only; M's credential is delivered from R's existing approved secret source over its private socketpair after READY.

## 4. Exact migration registration, interfaces and sequence

All types/caps are defined in6. Define `MigrationBinding B` as exactly:

```text
{registration:Id, run:Id, controller:Id, container:Container,
 image:Digest, source:Hash, runtime:Id, requester:Id,
 database:Owned, nonce:Nonce32, migration_code:Hash,
 intent:Hash, deadline_ns:U63}
```

nonce is the database nonce and must equal Owned.nonce; registration is a new run-unique random ID. image/source/code/container/database are H's retained approved identities, not requester assertions. To avoid a hash cycle, first construct B0 with every B field except `intent`, publish B0 as the migration intent payload, then set B.intent to that completed record envelope's SHA256. Never publish B including its own intent hash. `token` is fresh Secret32 and never in a publication receipt. H stores B and SHA256(token); R receives B and only the token hash via mTLS control and stores a one-use pending registration. B/requester must match P's currently outstanding `db_migrate`. Expiration/revocation deletes usable token state but retains a consumed/failed tombstone for this run. No retry or new registration for the same migration request/owned database.

Exact prospective interfaces, owned by Backend03 only after activation:

```text
RemotePostgresAdapter.migrate(owned:Owned, timeout_ms:UInt[1,15000]) -> MigrationProof
HostExecutor.begin_migration(request_ref:Ref, owned:Owned) -> pending result slot
RuntimeRelay.register_migration(binding:B, token_hash:Hash) -> registered ack
entry.migration_gateway(stdin_frame, unix_channel) -> fixed gateway exit code
RuntimeRelay.accept_gateway(peer_identity, binding:B, token:Secret32) -> consume once
entry.migration_child(bootstrap_fd:int) -> process exit code
RuntimeRelay.observe_migration(registration:Id) -> event frames (never an EXECUTE)
HostExecutor.finish_migration(registration:Id) -> MigrationProof or UNCERTAIN
```

Runtime `database_scope` calls adapter.migrate after exact ownership and before creating/connecting/yielding the test engine. It no longer passes an arbitrary `migrate(engine)` callback. M invokes the exact pinned repository migration routine using its own engine with NullPool, known timeouts and explicit connection lifetime. No callback name, URL, SQL or migration path is selected by the RPC requester. Original pytest application's engine is constructed only after the successful proof. Internal migration SQL is the admitted invocation's work and not separately gated.

Sequence, with one host mutation in flight throughout:

1. P submits EXECUTE db_migrate. H verifies SETUP/OWNED, held dedicated lease, exact Owned, no previous migration, and remaining phase/absolute time. H constructs/publishes the complete intent and awaits producer/consumer/reaps before a gate is ready.
2. H -> R `REGISTER_MIGRATION(B, token_hash)`, control lane. R reserves its only migration slot, verifies B and replies REGISTERED. This is registration only; **it cannot start M**. R has neither token nor a generic spawn permission. Registration consumes the same deadline budget as the pending invocation.
3. H admits the fixed C Popen locally under the executor lock. That is the single db_migrate invocation boundary. After release, a bounded pipe writer sends exactly one `GatewayInput={v:1,binding:B,token:Secret32}` frame to C.stdin then closes stdin. No newline/shell interpolation, data on stderr or file persistence. If admission did not occur, no token is sent. Revocation during later delivery is an already admitted uncertain operation, not authority for another invocation.
4. G reads length+one frame and EOF, validates schema/deadline binding, connects to R's fixed AF_UNIX socket and sends the same frame. R checks pending B/token hash, SO_PEERCRED/container binding and retained G pidfd; atomically changes REGISTERED to CONSUMED **before** spawning M. Any duplicate/changed B/token, unsolicited connection or late input is denied and cannot launch a second child. A valid registration with uncertain delivery is never rearmed.
5. R spawns and retains M, sends CHILD_BIND containing B/new secret child_nonce (but no DB credential yet) over its inherited socketpair. M verifies parent/bootstrap/filter state and returns CHILD_READY. R sends exactly one CHILD_INPUT containing approved connection parameters and credential. M acknowledges INPUT_ACCEPTED and begins the pinned migration routine. Each endpoint closes its unused copies; no socket descriptor is inherited by any unrelated subprocess. Nonce/credential bytearrays are cleared after use on a best-effort basis; Python/OpenSSL cannot promise secure zeroization of all copies. No secret-bearing frame/hash is saved as public evidence.
6. M completes migration, closes every opened connection, disposes its NullPool engine, sends CHILD_RESULT and exits. CHILD_RESULT alone is a workload assertion. R concurrently drains the socket, calls nonblocking wait/poll then waitpid-backed Popen.wait on that exact direct child, and separately records zero exit plus the verified no-spawn profile. Unexpected exit, additional frame, missing result, missing reap or filter mismatch is UNCERTAIN.
7. R emits RESULT_OBSERVED and CHILD_REAPED events over its existing TLS **event lane**, correlated to the outstanding request. R then sends `GATEWAY_FINISH` on G's Unix channel **without waiting for H's final RPC reply**. G writes its bounded terminal stdout frame, closes the Unix channel and exits. R observes G pidfd becoming exited and reports GATEWAY_EXITED. G is Docker's child, so R never claims to reap G. H independently parses the expected C stdout terminal frame and positively reaps C with exit0. It never treats either as M's reap.
8. H waits for the complete evidence conjunction in5 and performs the bounded fresh server read checks. Only then does it settle the invocation and send the final MigrationProof to P. No second EXECUTE is needed from P or R to finish the pending one. If that reply is lost, P cannot yield an engine or retry migration; connection/request timeout quarantines the run.

There is no synchronous relay function that waits for P to consume its reply. R's socket/TLS reader, child-status observation and event writer stay active while P blocks on the pending call. H retains the pending result slot and releases the admission lock after Popen; it never holds that lock awaiting pipe I/O, child exit or the final reply. The active mutation slot forbids unrelated new administrative sends; internal fixed read-only verification for this operation is allowed and cannot execute DDL. No automatic COMMENT/DROP can sneak through that path.

## 5. Deadlines, positive completion and writers

Host monotonic_ns alone sets authorization deadlines. `D=min(host_now+15s, current_phase_end, run_absolute_end)` is fixed when db_migrate is requested and never refreshed. Intent, registration, C launch, bootstrap, migration, result/reap, server checks and reply must all finish before D. Registration/input/READY each has an additional3s stage maximum clipped to D; one stage succeeding does not reset D. Local Linux timers can abandon early but cannot extend H's deadline or authorize an administrative operation. During migration no transition to productive is allowed. Existing outer600s allocation (120 setup/300 productive/60 teardown/30 evidence/90 recovery) is unchanged. Slow setup/migration fails; it does not borrow a fresh productive budget. Every process R/P/G/M and its buffers is inside the same container memory/swap limit; C/H host supervision overhead is not claimed to be inside it.

Migration success is this **conjunction**, all same B and before D:

- H is live, no revoke_requested, exact server/Owned/lease still valid; producer/consumer intent and helper exits were confirmed.
- R's authenticated retained session reports M CHILD_RESULT status SUCCESS, expected migration_code digest, `connections_closed=true` and `engine_disposed=true`; no arbitrary stdout log counts as that result.
- R positively reaped its exact M Popen child with exit0, matching pidfd/child_nonce/process creation identity and the qualified no-spawn profile. Descendants are impossible only if the mandatory filter was installed before work and cannot be removed; static declarations or process-group emptiness do not substitute. Without that qualification, success remains unavailable.
- R positively observed exact G pidfd exit after sending GATEWAY_FINISH; H received the corresponding one-frame gateway terminal response and reaped exact C with exit0. This is additional transport completion, not M authority. Daemon ExecID remains null.
- H obtained a fresh, autocommit snapshot showing **zero pg_stat_activity rows for the exact owned database OID** and zero pg_prepared_xacts for that exact database after M reap, and reverified system_identifier/name/OID/owner/nonce/lease. Snapshot statistics must be refreshed (fresh transaction/pg_stat_clear_snapshot) rather than a cached stats view. A tagged application_name can aid diagnosis, but counts cover all sessions. No role visibility means UNKNOWN, not zero. Two-phase preparation is prohibited in the pinned migration and no prepared transaction may be ignored.

The server can still run a query after a client process dies; hence process reap and `engine_disposed` alone are insufficient. Zero sessions is a point observation, sufficient for migration handoff only in conjunction with no surviving migration process/descendant and trusted peers obeying the state machine (P has not connected yet). It is **not** permanent writer fencing or DROP authority.

Teardown still separately requires phase TEARDOWN, no outstanding/uncertain migration, disposed application engine and the existing17 stopped-writer/ownership predicates. Under the held dedicated-server lease: verify exact identity, publish/admit ALLOW_CONNECTIONS false, positively read datallowconn=false, count all sessions for Owned.oid as zero with refreshed statistics, reject any prepared transaction, reverify exact identity immediately before published DROP. No force-kill, backend termination or guessed cleanup is introduced; existing DROP WITH(FORCE) cannot substitute for the zero-writer predicate. If a writer remains, quarantine, no DROP. Healthy explicit release is only after observed DROP/absence and no uncertain operation. Socket/process death may cause eventual server lease release, but no lease-release completion is inferred from death, timeout or missing reply. Existing product durability/worker-lease rules are unchanged.

Any missing/late input, CLI death, relay death, filter failure, nonzero child, result without reap, result/reap without fresh server checks, lost reply or child outliving R yields UNCERTAIN and sticky quarantine. No migration retry, normal cleanup or reactivation. R may be unable to report; H still revokes on its own deadline. PDEATHSIG/EOF/CLI cancellation is never recorded as positive child termination. Sole-controller/transport loss may leave resources unresolved indefinitely; no automatic successor supervisor.

## 6. Closed wire grammar and digest coverage

This is a full tagged grammar for the execution transport, not an unspecified adapter contract. Unlisted fields/kinds/roles/states are rejected. `Hash`=64 lowercase hex; `Digest`=`sha256:`+Hash; `Id`=[A-Za-z0-9_-]{1,96}; `Nonce32`=32 lowercase hex; `Secret32`=canonical base64 of32 random bytes; `U63`=integer0..2^63-1 excluding bool; `Pos`=U63>=1; `Count`=integer0..1000000; `Text`=ASCII1..512 without NUL; `Name`=pathless[A-Za-z0-9_.-]{1,96}, excluding . and ..; `NameOrEmpty`=Name or empty string; `Empty`={}. Arrays have the stated fixed caps, duplicate entries forbidden. No floats in the new envelope/body except the explicitly frozen18 nested receipt fields below. All byte lengths are measured after canonical JSON serialization, sorted keys/compact separators/ASCII, duplicate keys rejected before construction. Parser max depth12,2048 total nodes,4096 bytes per ordinary string; explicitly capped base64 fields (payload, password, origin_request, envelope and helper raw) are the only longer strings, with decoded limits checked before use. No compression, pickle, executable payload or arbitrary SQL.

Shared exact records:

```text
Container = {id:Hash,image:Digest,nonce:Nonce32}
Identity = {name:Name,nonce:Nonce32,server:Text,role:Text}
Owned = {name:Name,oid:Pos,owner:Text,nonce:Nonce32,server:Text}
Ref = {lane:work|control|event,seq:Pos,digest:Hash}
Peer = {pid:Pos,start_ticks:U63,pid_namespace:Text,container_id:Hash}
Binding = {run:Id,controller:Id,approval:Hash,config:Hash,source:Hash,qualification:Hash}
Child = {id:Id,parent:Id,role:pytest|migration,nonce:Secret32,peer:Peer}
Error = BAD_FRAME|AUTH|REPLAY|ROLE|STATE|LIMIT|EXPIRED|OWNER_LOST|IO_UNCERTAIN|DB_UNCERTAIN|CHILD_UNCERTAIN|REVOKED
```

Hash coverage is SHA256(canonical JSON of the **whole frame except the digest field**), including direction, binding, sender/recipient, lane, seq, kind, body and reply_to. Sender cannot omit/reorder selected semantic fields from hashing. Ref references the original request digest; a final response cannot be rebound to another request. TLS and private retained channels authenticate origins; an unhashed/hmac-free SHA256 is not an authenticator. Secret-bearing control/bootstrap frames may be hashed transiently for correlation, but neither raw bytes nor their digest is written to public evidence (avoid credential-derived evidence). Public migration intent contains B0 as defined in4, never credential/token or a circular hash of itself.

TCP frame is four-byte unsigned big-endian length plus canonical bytes. Ordinary maximum131072 bytes, zero/oversized rejected before allocation; helper envelope/data caps remain32768/16000. Exactly one partial frame buffer per direction/channel. Post-enrollment envelope is exactly:

```text
{v:2,binding:Binding,channel:Secret32,sender:Id,recipient:Id,
 direction:to_host|from_host,lane:work|control|event,seq:Pos,
 kind:<table enum>,reply_to:null|Ref,body:<tagged schema>,digest:Hash}
```

There are separate monotonically increasing sequence counters per direction/lane/logical client, starting1 with no gaps/replays/wrap. No client chooses its role in an established frame. H looks it up in its immutable registry and verifies sender/recipient/channel against the retained physical connection. R may multiplex only its registered P/M children; it cannot mint an ID. Each P frame is validated against that child's private socket and nonce at R and then against H's registration. No reconnect resumes sequence or rights; loss of the established runtime TLS connection quarantines the run.

### Pre-enrollment envelope (no circular client/channel assignment)

Only the expected runtime certificate can establish a remote logical role. W/external guardian/helper channels are locally retained, not general TLS enrollments. TLS1.3, server CERT_REQUIRED, explicit private CA and DER fingerprint allowlist, client hostname/SAN checking, num_tickets=0/no application resumption remain mandatory. Certificate validation completes before any bootstrap frame.

```text
Server challenge = {v:2,kind:CHALLENGE,run:Id,controller:Id,
 challenge:Secret32,approval:Hash,config:Hash,digest:Hash}
Client hello = {v:2,kind:HELLO,run:Id,controller:Id,challenge:Secret32,
 role:"runtime",runtime_nonce:Secret32,container:Container,source:Hash,
 approval:Hash,config:Hash,digest:Hash}
Welcome = {v:2,kind:WELCOME,challenge:Secret32,binding:Binding,
 client:Id,channel:Secret32,role:"runtime",deadline_ns:U63,digest:Hash}
```

No client/channel/reply_to fields occur in CHALLENGE/HELLO. Each challenge is one-use on that specific TLS socket and fingerprint, and expires as in8. Expected container/image/nonce/runtime_nonce comes from H's externally approved retained launch/control inputs and live exact container observation, not HELLO's assertions. Unknown role, extra field, reused challenge, mismatched container or duplicate runtime registration closes the pending socket. Only after WELCOME enters the host registry may seq1 arrive. The welcome deadline is informational; a client cannot manufacture a host clock by echoing it.

Child enrollment is not another network HELLO. H authorizes P registration only for R through OPEN_CHILD; R then creates socketpair/P, supplies the following PYTEST_BIND over the sole inherited FD, receives matching PYTEST_READY, and sends CHILD_BOUND(peer, child nonce digest) on its control lane. These length-prefixed private frames are capped4096 bytes with the same3s stage deadline, and are distinct from M's ChildBind/ChildReady:

```text
PytestBind = {v:2,kind:"PYTEST_BIND",binding:Binding,parent:Id,child:Id,
 nonce:Secret32,container:Container,source:Hash}
PytestReady = {v:2,kind:"PYTEST_READY",child:Id,nonce:Secret32,source:Hash}
```

H binds parent R, current channel, approved executable/source, child ID/nonce hash and retained Peer once. The ready frame alone is insufficient without R's retained direct-child/socket observation and H's CHILD_BOUND acknowledgment. P's assigned nonce is also its logical envelope channel value; its Binding comes from PytestBind. R forwards P's canonical frames unchanged after private-socket validation. H accepts that child channel only on its registered parent's currently retained TLS connection, never on another socket; per-child sequence counters remain separate. R then initializes the child's registered session; only afterward may P install its proxy and import pytest. Child nonce is secret in that private channel. PID/start_ticks without this path is insufficient. M uses B and the migration-specific handshake in4/7; neither child gets its own mTLS key.

## 7. Message and operation schemas, authorization and state

Run states: HOST_PREPARE -> CONTAINER_STARTED -> ENROLLED -> SETUP -> PRODUCTIVE -> TEARDOWN -> EVIDENCE -> CLOSED. Any uncertainty -> QUARANTINED (sticky); revoke_requested immediately closes new work even before effective terminal state. DB states: NEW -> ATTESTED -> ABSENT -> CREATED_UNTAGGED -> OWNED -> MIGRATING -> MIGRATED -> FENCED -> DROPPED -> RELEASED. PRODUCTIVE requires MIGRATED and no outstanding invocation. Migration states: REGISTERED -> CONSUMED -> CHILD_READY -> RUNNING -> RESULT_OBSERVED -> CHILD_REAPED -> GATEWAY_EXITED -> VERIFIED; any ambiguous edge -> UNCERTAIN. Events for later edges may be buffered only in the one registered slot and cannot skip required prior predicates.

W=local wrapper, R=runtime relay, P=registered pytest, M=migration child, F=publication helper, G=gateway, H=internal host controller. **No universal EXECUTE/REVOKE permission derives from authentication.** Table bodies/replies are closed; an OK body is exactly the indicated record. A failed response is exactly `{status:REJECTED|UNCERTAIN,code:Error}`, no result. A successful response is exactly `{status:OK,value:<reply>}`. RESPONSE uses the request lane, matching Ref; events have reply_to equal the relevant pending request. Server commands have their own Ref and bounded acknowledgment. No evidence/publication reply may carry credentials. The specifically declared OPEN_CHILD nonce is a confidential enrollment response on the authenticated control channel, never public evidence.

| Kind / lane / allowed sender | Exact body -> OK value | Allowed state and effect |
| --- | --- | --- |
| BIND / control / W,R,P | `{config:Hash,qualification:Hash}` -> Empty | Registered but not bound, once; matches approval and externally verified config, not a cert string assertion |
| PREPARE / work / W,R | `{endpoint:windows|linux,anchor:Hash,controls:Hash}` -> `{proof:Hash}` | W HOST_PREPARE; R ENROLLED. `controls` hashes the immutable preprepared manifest, not arbitrary paths |
| OPEN_CHILD / control / R | `{role:"pytest",source:Hash}` -> `{child:Id,nonce:Secret32}` | SETUP, once, no P already pending/live; not a spawn token for M |
| CHILD_BOUND / control / R | `{child:Id,peer:Peer,nonce_hash:Hash}` -> Empty | Only just-registered P, retained parent/socket mapping; wrong binding quarantines |
| PUBLISH / work / W,R,P | `{name:Name,payload_base64:Bytes16000}` -> `{receipt:Receipt}` | Bound/live; W host bootstrap or EVIDENCE, R phase records SETUP..EVIDENCE, P SETUP..TEARDOWN; no overwriting a catalog name |
| CONSUME / work / W,R,P | `{name:Name}` -> `{payload_base64:Bytes16000,receipt:Receipt}` | Same live scopes; current catalog only |
| NAMES / work / W,R,P | `{prefix:NameOrEmpty,suffix:NameOrEmpty}` -> `{names:Name[0..128]}` | Same scopes; no directory scans |
| EXECUTE / work / W,P | `{op:<enum>,args:<operation table>}` -> operation-specific value | Only table below; input never contains a grant/callback |
| PHASE / control / R,P | `{phase:setup|productive|teardown|evidence}` -> `{deadline_ns:U63}` | R only setup/evidence; P only productive/teardown. Next allowed run edge only; H's fixed phase budget; PRODUCTIVE blocked during migration. P initialization observes existing SETUP with TICK, never resets it |
| TICK / control / W,R,P | Empty -> `{now_ns:U63,deadline_ns:U63,state:<run-state>,revoke_requested:bool,effectively_revoked:bool}` | Any enrolled state; informational, no authorization refresh |
| REVOKE / control / W,R,P | `{reason:Error}` -> `{revoke_requested:true,effectively_revoked:bool}` | Their own run only; R may report child loss; no arbitrary target or reset |
| REGISTER_MIGRATION / control / H->R | `{binding:B,token_hash:Hash}` -> `{registration:Id,state:"REGISTERED"}` | SETUP/OWNED with exact P db_migrate pending, one slot |
| MIGRATION_EVENT / event / R->H | Tagged event below -> Empty | Exact pending B, only listed transitions, accepted while migration EXECUTE outstanding |
| CHILD_EXIT / event / R->H | `{child:Id,peer:Peer,exit_code:integer[-255,255],reaped:true}` -> Empty | Registered P only; an unexpected/lost P quarantines; cannot stand in for M proof |
| RESPONSE / same lane / addressed recipient | Success/error union above | Exactly one outstanding request/command Ref; duplicate or unsolicited response fails |

`Bytes16000` is canonical base64 of <=16000 bytes of inert publication data; semantic data cannot be evaluated as a command. The host creates dispatch-intent bytes itself from the closed EXECUTE union, not a caller PUBLISH named like an intent. Publication authorization never grants DB/Docker permission. `Receipt` is exactly `{origin_request:base64, envelope:base64,record_sha256:Hash,producer:Completion,consumer:Completion,catalogued:bool}`; origin/envelope decoded each<=32768 with the canonical18 binding/record checks. `Completion` is exactly `{controller:Id,run:Id,ticket:Pos,endpoint:Id,action:PUBLISH|CONSUME,name:Name,sha256:Hash,deadline:nonnegative-finite-number,file_identity:Text,status:PUBLISHED_PROCESS_SCOPE|VALIDATED_PROCESS_SCOPE}`. This **nested frozen18 receipt** is the sole numeric-float exception to the new integer-only envelope; validate it by18's canonical finite-number rules. Receipt and envelope limits must also fit the131072-byte outer cap. Producer/consumer actions/status/order/deadline must agree. Helper reaps are held host facts, not client booleans added to that frozen schema.

Operation table: every name below is a fixed enum; any other op is ROLE/STATE denial. H uses the approved plan/server config, never a requester-selected endpoint, URL, argv, role or SQL.

| op | Allowed caller / run and DB state | Exact args -> OK value |
| --- | --- | --- |
| docker_create | W / HOST_PREPARE with Windows proof, no owned container | `{plan:Hash}` -> Container; hash equals pinned complete command plan |
| docker_start | W / HOST_PREPARE, exact created container | `{container:Container}` -> `{started:true}`; then CONTAINER_STARTED |
| docker_stop | W / TEARDOWN, no uncertain operation, exact resource | `{container:Container}` -> `{stopped:true}` only after positive inspect |
| docker_remove | W / EVIDENCE, positively stopped exact container, no pending child | `{container:Container}` -> `{absent:true}` only after exact observation |
| db_attest | P / SETUP, NEW | `{identity:Identity}` -> `{attested:true,lease_held:true}` |
| db_exists | P / SETUP ATTESTED or TEARDOWN DROPPED | `{name:Name}` -> `{exists:bool}`; name fixed to run identity; setup true quarantines |
| db_create | P / SETUP ABSENT | `{identity:Identity}` -> `{oid:Pos}`; exact server connection retained, CREATED_UNTAGGED |
| db_comment | P / SETUP CREATED_UNTAGGED | `{identity:Identity,oid:Pos}` -> Owned; fresh lookup must exactly match; OWNED |
| db_verify | P / SETUP, PRODUCTIVE or TEARDOWN with owned identity and no uncertainty | `{owned:Owned}` -> `{matches:true}`; any mismatch quarantines |
| db_migrate | P / SETUP OWNED, never attempted | `{owned:Owned}` -> MigrationProof; asynchronous pending response; MIGRATING then MIGRATED |
| db_fence | P / TEARDOWN MIGRATED, engine disposed and workload stop predicates met | `{owned:Owned}` -> `{fenced:true,sessions:0,prepared:0}`; only after fresh identity/fence/read checks |
| db_drop | P / TEARDOWN FENCED | `{owned:Owned}` -> `{dropped:true}`; separate intent and recheck all predicates |
| db_release | P / TEARDOWN DROPPED and observed absent, no poison/in-flight | Empty -> `{released:true}` only after healthy explicit connection close; not from death |

`create(name,timeout)` facade sends db_create then db_comment, each independently gated, returning Owned only after both. Failure/timeout forbids the next send. `absent` uses db_exists in DROPPED. H reserves db_migrate internally for its gateway Popen; R/M/G cannot call docker_* or db_* EXECUTE. `phase` and release cannot clear a terminal state. Read-only verification needed to finish db_migrate is an internal fixed query on H's retained administrative connection, never an extra remote operation accepted while the slot is busy.

Migration private frames (all max8192 bytes, prefixed length, one outstanding send per step, canonical JSON). Secrets exist only in the indicated private channel:

```text
GatewayInput = {v:1,binding:B,token:Secret32}
GatewayFinish = {v:1,registration:Id,status:"EXIT",result_hash:Hash}
GatewayTerminal = {v:1,registration:Id,result_hash:Hash,status:"FORWARDED"}
ChildBind = {v:1,binding:B,child_nonce:Secret32}
ChildReady = {v:1,registration:Id,child_nonce:Secret32,profile:Hash,status:"READY"}
ChildInput = {v:1,registration:Id,child_nonce:Secret32,
 db:{host:Text,port:integer[1,65535],name:Name,user:Text,password_base64:Bytes4096},
 statement_timeout_ms:integer[1,15000],lock_timeout_ms:integer[1,5000]}
InputAccepted = {v:1,registration:Id,status:"INPUT_ACCEPTED"}
ChildResult = {v:1,registration:Id,code:Hash,status:SUCCESS|FAILED,
 connections_closed:bool,engine_disposed:bool,error:null|Error}
```

SUCCESS requires null error and both booleans true, else failure. `result_hash` hashes canonical ChildResult only (no secrets). M cannot send generic wire frames, REVOKE or register children. Socket EOF/extra byte/second input is fatal, not a protocol extension. H->R B/hash arrives over mTLS; G->R token via private Unix; R->M secret via inherited socketpair. No filesystem mailbox.

MIGRATION_EVENT body is the exact tagged union:

```text
{event:"STARTED",registration:Id,gateway:Peer,child:Peer,profile:Hash}
{event:"RESULT_OBSERVED",registration:Id,result:ChildResult}
{event:"CHILD_REAPED",registration:Id,child:Peer,exit_code:integer[-255,255],profile:Hash}
{event:"GATEWAY_EXITED",registration:Id,gateway:Peer,result_hash:Hash}
{event:"FAILED",registration:Id,code:Error}
```

R may emit at most those four success events once in order, or one terminal FAILED, for a consumed B. M cannot self-assert REAPED; only R's retained wait returns it. `MigrationProof` is exactly `{registration:Id,binding_hash:Hash,result_hash:Hash,child:Peer,child_exit:0,gateway:Peer,gateway_exited:true,cli_reaped:true,cli_exit:0,exec_id:null,profile:Hash,sessions:0,prepared:0,owned:Owned}`. H constructs it from its retained facts, never copies a client-shaped proof. It does not imply cleanup of the database or future writer absence.

Publication F transport remains local retained one-shot request/reply, not TLS clients: Request18 `{controller,run,ticket,action,endpoint,name,raw,sha256,deadline,capabilities}` is encoded with raw as canonical base64; all types and exact bytes/endpoint/ticket/deadline are checked against H's retained object. F can return one Completion18 plus raw/file identity/error type on that pipe; it cannot invoke any table message. H independently observes exit/reap. R relays Linux F completion only for the host-issued ticket; remote completion cannot manufacture a new ticket.

## 8. Resource bounds, preauth deadlines and control priority

These are selected design constants, not measured performance. They assume one run/one runtime/one pytest/one migration; increasing them changes the qualified profile. Budget accounting distinguishes **logical principals** and **physical pending connections** rather than treating eight enrolled clients as a pending-socket limit.

| Resource | Hard design cap / absolute deadline | Saturation and isolation |
| --- | --- | --- |
| Live logical principals |8 total: guardian,W,R,P,M,G,Windows-F,Linux-F; pending child/helper registrations reserve their slot before spawn | H is not a client. Proxies/helpers count; R multiplexing does not evade slots. Fixed role cardinality1 each; no arbitrary extra clients |
| Established remote TLS |1 (R); no child TLS | Close enrollment listener after R enrolled. Loss quarantines, no reconnect. W/guardian/local helper pipes do not consume pending TCP slots |
| Pending TCP/TLS/HELLO |4 total,1 per source IP; plus at most1 established R socket, so<=5 accepted TCP sockets | Check cap before allocating TLS context. Kernel listen backlog4 is separate; excess accepted sockets closed immediately without a run REVOKE |
| Pending local gateway socket |1 total, backlog1, accepts<=1/turn and4/sec; RX/TX each<=8196 bytes, complete input within1s of accept clipped to D | Only open registration permits accepting; unknown token/UID dropped without revoking an unrelated run. A consumed exact registration's contradictory duplicate fails that invocation. These pending buffers reserve space within the2MiB aggregate, not extra unbounded capacity |
| Accept rate/work |Global4 accepts/sec burst4; per-IP1/sec burst1; at most1 accept per pump turn | Maintain at most16 rate-map entries; when full refuse new source addresses until absolute entry expiry10s, no unbounded peer map. Startup flood may deny enrollment availability, never grant rights |
| TLS handshake |Finish within3s of accept,<=65536 inbound encrypted handshake bytes and<=65536 outbound bytes per pending peer | Start timer at accept, never renewed by progress; oversize/expiry closes pending peer only. At most one bounded nonblocking TLS advancement per pending peer per turn |
| HELLO |Challenge+full HELLO within min(accept+5s, handshake_done+2s); bootstrap frame<=4096 bytes | No partial-length timer reset or second HELLO/challenge. Invalid pending peers cannot revoke an established unrelated authority |
| Ordinary established frame |Complete within2s from first header byte, clipped to operation/phase/run deadline; <=131072 bytes; heartbeat/control idle gap<=3s | Byte trickle never moves first-byte time. Local migration private frame<=8192 and stage<=3s clipped to D |
| Application buffers |Per enrolled channel one RX and one TX frame <=131076 bytes each; aggregate across all enrolled logical buffers <=2MiB; private child/gateway buffers included | Use length check before reserve; no allocate(length) from unchecked wire. Secret frame buffers never enter evidence. Reject/backpressure before allocation |
| Pending buffers |Per pending peer input/output BIO each<=65536 plus4096 parsed bootstrap; aggregate pending application/BIO buffers<=540672 bytes | These explicitly exclude OpenSSL internal heap/kernel socket buffers. Their actual bound, certificate parser behavior and socket buffer configuration require pinned TLS/native qualification; not claimed measured here |
| Work slots/queues |1 outstanding work request per W/R/P;1 active mutation globally;32 total work queue entries including pending slot references; metadata<=1024 bytes/entry plus bounded shared payload buffers | No second work request from a busy sender. Broker executes work incrementally; it never waits synchronously in the pump for final migration completion |
| Control/event slots |Per logical peer1 pending control frame and4 event frames; global16 control and16 event slots, each<=4096 bytes except one reserved8192 registration frame | One sticky revoke_requested bit has no queue allocation. Acknowledge each event as consumed, not only after the final work reply; R must not await P to forward it |
| Drain/parser work |At most4096 encrypted bytes/peer and32768 globally per turn; at most1 complete JSON frame/peer and4 globally per turn; round-robin cursor | Large ordinary frames span turns. Tick/deadline/liveness and pending revoke checked before and after each parse/TLS step. No unbounded recv-until-EAGAIN or output drain loop |
| Timers/heartbeats |Poll target<=100ms, R heartbeat every1s; at most10 control frames/sec/peer burst4 and8 migration events total per registration | Liveness expiry sets requested revocation. No native call time bound follows. Invalid admitted peer flood quarantines its own run; unauthenticated saturation does not |

Pump order: (1) sample H clock/set expiry or owner-loss/revoke-requested latch; (2) drain bounded retained process observations and admitted control/event frames; (3) advance current invocation's nonblocking I/O/result/reap observations; (4) service fair bounded ordinary frames; (5) at most one permitted accept/handshake increment; (6) resample deadlines before any new executor admission. An admitted control frame can still be behind a partial ordinary frame on the same TCP stream: a partial frame expires in2s and the independent clock/owner-loss latch continues without parsing it. No TCP head-of-line bypass is falsely promised. Once a work request is fully parsed, its pending reply does not block parsing the next control/event frame.

Queued output is priority control/event before unsent work responses, but an already partially sent frame is completed or the connection is failed within its absolute budget; do not interleave bytes of frames. Reserve the registration/control slots needed by the one in-flight migration before admission. R queues four success events max, sends each independently, and consumes acknowledgments while work is pending. If event/secret/pipe backpressure cannot drain within its deadline, fail the run; never grow buffers or await a mutex held by the requesting pytest thread. Unauthenticated traffic cannot evict an enrolled channel, mutate its sequences or fill its reserved buffers. A startup denial of service may prevent enrollment; fail closed without calling it runtime qualification success.

Control pacing/byte quotas bound application work, not CPU time of a single certificate verification, Python parse or native call. A qualified TLS build and native responsiveness are prerequisites. The specified native/application memory separation is intentional; no hard global process-memory proof is asserted from BIO limits alone.

## 9. Finding001 static traces and falsifiers

| Trace | Required result; forbidden inference |
| --- | --- |
| Normal request | REGISTERED acknowledgment -> H admission/C -> complete G token input -> R consume -> direct M READY/input/result -> M reap -> G finish/exit -> C reap -> fresh server checks -> proof -> P connects engine. Reversing result/reap or yielding engine early fails |
| C dies while G/M lives | H detects nonzero/EOF/missing expected terminal/reap and requests revoke; R may later report child outcome but H cannot resurrect success. No inference that Docker exec ended, no retry/DROP |
| Missing/truncated input | G stage deadline/EOF fails before R consumes valid B; if delivery state is ambiguous it stays UNCERTAIN. Registration/tombstone cannot be reused even if no child was observed |
| Duplicate registration/token | Second REGISTER_MIGRATION for same B is a protocol failure; duplicate G token after CONSUMED never spawns M2. Neither duplicate is idempotent replay permission |
| CHILD_RESULT SUCCESS without waitpid | H stays pending until D, then quarantine. Child socket close/result/engine_disposed is not direct reap, gateway completion or DB quiescence |
| Child exits but server query lives | Post-reap pg_stat_activity/prepared check nonzero/unknown forbids success and teardown. No disconnect-as-rollback or auto pg_terminate_backend |
| Final result reply lost | P times out; never reconnect/repeat migration or infer result from files. H/R own observations can remain evidence but cannot grant a new P run |
| M outlives R | TLS/parent loss quarantines. PDEATHSIG may eventually terminate M but H cannot claim reap, no lease-release inference; no replacement R attaches by PID |
| G waits on H while H waits G | Explicitly prohibited: R sends GATEWAY_FINISH after M reap, before H final response. Dedicated event lane carries result/reap while P work remains outstanding |
| Descendant attempted | Mandatory no-spawn filter rejects it before any child exists. If a descendant is observed or filter unavailable, premise fails, quarantine; process-group scan is not replacement proof |

## 10. Finding002 static traces and falsifiers

| Trace | Required result |
| --- | --- |
| Many sockets stall before certificate | At most4 pending, one per IP, fixed accept budget/bounded BIOs; absolute3s closes them. No live principal eviction, run REVOKE or authority from unauthenticated bytes |
| One byte every1.9s | TLS/HELLO/ordinary frame absolute clocks do not reset. Frame expires2s from its first header byte; continued traffic cannot retain it forever |
| HELLO carries a chosen client/channel or role pytest | Unknown bootstrap fields/role rejected; only server WELCOME assigns them. Cert possession alone cannot bypass expected runtime/container/source binding |
| R claims P/M peer with a guessed PID | No OPEN_CHILD/private nonce/retained socket binding (or no consumed B/direct child) -> reject; SO_PEERCRED or self-supplied Peer alone cannot enroll |
| R or M asks EXECUTE db_drop / P asks docker_remove | Role table denies; no raw SQL fallback, no generic dispatcher. R control authority to register/report is not mutation authority |
| Client sends work while its migration pending | Reject second work; continue allowed TICK/REVOKE/MIGRATION_EVENT and process observation. The pending work slot cannot own the reader/event mutex |
| Work queue or slow output saturates | Fixed byte/entry reservation, bounded deadline/backpressure, no buffer growth; control capacity pre-reserved. Admitted peer violation quarantines its own run, pending peer dropped only |
| Continuous accepts/publications | Clock/latch processed first and after each bounded parse; fair quotas prevent a recv/accept loop from skipping tick.100ms is still only a target, never evidence of native lock completion |
| Replay event after effective revoke | May retain bounded diagnostic facts for the same admitted operation, but no settle-to-IDLE, publication, new command, phase reset or cleanup |

These are paper traces and future falsifiers, **not executed tests**. Author closure requests require independent exact-revision review.

## 11. Retained bootstrap, confinement, ownership and implementation gates

Pre-run independent approval must pin prepared stores/control blobs/anchor, actual bridge/volume/root/rights, runtime/source/native hashes and qualification certificate. External launcher retains H and proves its fresh owner nonce over a private inherited pipe. Windows file-specific PREPARE and producer/consumer/reaps gate CREATE/START before Linux exists. After exact container observation, R enrolls and Linux PREPARE plus both required cross-endpoint bridge directions complete before DB work. No run creates its own qualification certificate or obtains bootstrap authority from its files.

Publication helpers remain one-shot/no DB/Docker/network/credential authority. Windows uses preprovisioned AppContainer zero network capabilities, explicit inherited handle list, suspended creation, retained Job/process handles, assignment before resume and fail-closed failure handling. Actual ambient AppContainer/ALL APPLICATION PACKAGES rights and local IPC denial remain unqualified. Linux uses clean descriptors/environment, no_new_privs, mandatory Landlock>=3 and exact architecture-specific seccomp; read/execute only required code/control, create/write only dedicated evidence store, no deletion/truncation/metadata escape. Preopened FDs retain rights; closure is mandatory. Precise helper shim-to-Python/filter bootstrap and all native API wiring remain implementation/qualification blockers, not solved merely by names. Migration's separate no-spawn profile is an additional mandatory lifetime predicate, not an assumption that evidence-helper restrictions suit DB code.

Only prospective Backend claims, no source edits: `backend/tools/ocr_publication_wire.py`, `ocr_publication_broker.py`, `ocr_publication_executor.py`, `ocr_publication_launch.py`, `ocr_publication_entry.py`, `ocr_publication_sandbox.py`, `native/ocr_publication_sandbox_linux.c` (the latter names relative to backend/tools), and successors of `ocr_publication_policy.py`, `ocr_publication_session.py`, `ocr_publication_io.py`, `ocr_qualification_wrapper.py`, `ocr_qualification_runtime.py`; standalone `tests/publication_execution/` scripts. R2 refines entry modes runtime/pytest/migration-gateway/migration-child, executor pending result, relay process retention and tagged wire definitions within these same claims. No persistent service, second Controller or helper container. Exact native build/binding output and any conftest/Dockerfile/dependency change require explicit later claims. Source closure123/image932 cannot be reused.

Wrapper launcher binds/attests a local PublicationSession and invokes main(session); standalone fails closed. R binds its session before runtime.install_publication and preflight/inner_main. P's fixed entry uses private registered proxy and install_publication before pytest.main/full conftest. Global inheritance/sitecustomize/fixture bootstrapping does not grant authority. Existing17 OwnedDatabase public lifecycle preserved through facade methods and separately gated create/comment; migration callback is replaced as in4. No workload may run before required credentials/profile/identity/bootstrap conditions are positively met.

Unknowns requiring actual environment/security ownership: approved host DB connectivity/role/lease and credential exposure inventory; bind interface/SAN/port/private-key locations; AppContainer/runtime loading/rights; exact Linux kernel/syscall ABIs/helper and migration filter compatibility; current migration source/dependency/engine-closure inventory; secure private tmpfs/socket identity; host/CLI/daemon/interpreter/TLS/psycopg/native pins; exact bridge/volumes/anchor. No credentials/roles/ACL/certs/firewall or namespace settings are created or changed in this task. Platform mismatch is HOLD, not a probe or fallback. No unapproved host relocation.

**Native lock-held responsiveness and full17/18/19 preservation UNCONFIRMED remain blocking.** The rejected historical checker was not rerun/reconstructed or switched to another runtime. Named document reads/hashes are not full preservation. Topology is NOT_ADOPTED until exact r2 independent08 reconsideration and PM disposition. Product PostgreSQL durability/worker lease, Windows+Linux-before-AVAILABLE, Korean bridge/smoke, originals/history, Windows same-cause3/historicalcleanup2 pauses, Frontend04/final08/admission and AC-P3-01..04 NOT_RUN remain unchanged.

## 12. API basis, validation proposal and actual evidence

Docker's official `docker container exec` reference (https://docs.docker.com/reference/cli/docker/container/exec/) was read in this correction turn: it specifies commands run in a running container, `-i` keeps stdin open, `-t` allocates a TTY, exec inherits the container's original environment, and an exec command is not restarted on container restart. These support this input channel/environment warning, **not** M's parentage/reap or CLI-death semantics. The documentation lookup was read-only; no Docker command ran.

Supported runtime API basis to pin during implementation review: Python3.12 subprocess Popen(pass_fds,close_fds), poll/wait and socket.socketpair (https://docs.python.org/3.12/library/subprocess.html and https://docs.python.org/3.12/library/socket.html); Linux unix(7) SO_PEERCRED, pidfd_open(2)/poll and waitpid(2), PR_SET_PDEATHSIG/no_new_privs/seccomp interfaces. These additional references were not freshly fetched or executed this turn; exact build/kernel behavior remains unqualified. R1's read AppContainer/Landlock/ssl documentation is retained owner-attributed API research only. No claim that CLI stdin provides peer authentication, that poll alone reaps, or that process exit cancels server SQL.

Future ordered gates, all NOT_RUN and separately activated: (a) static exact schema/transition/admission/lifecycle review and legitimate preservation disposition; (b) new standalone in-memory state tests `tests/publication_execution/check_state.py` covering9/10 without product/conftest/native imports; (c) `check_loopback.py` with preprovided test certificates, handshake/HELLO/slow-frame/flood bounds and multiplexed pending-request control tests; (d) qualified disposable-root `check_helpers.py` for both helpers and explicit migration no-spawn/parent-loss/reap profile; (e) `check_bridge.py` for exact cross-OS bootstrap/store transport; (f) separately pinned source/build/image and actual DB/migration/one named OCR integration node through the qualified launcher. Future script names are claims, not existing runnable artifacts. No fake39/42/capture14 repetition or broader279 rerun. Commands/interpreter/inputs must be frozen by the later activation, never inferred from these names. No listener/test certificate provisioning is necessary to review r2.

Actual work: Get-Location confirmed root; named Get-Content/focused rg/Select-Object read AGENTS/02 role, activation, final Reviewer report/handoff, r1 design, relevant state/acceptance/decision entries and exact runtime18/core17 lifecycle sections. Ordinary Get-FileHash matched the three current activation/review pins. Both r2 output paths returned False before authoring. Only these two new Markdown paths are written; r1/17/18/19/canonical/product/PM state untouched by this task. Final own-document readback/hashes are recorded in handoff. Tests/imports/native/TLS/process-loss/DB/model/Docker/build/security/provisioning/commit/push: NOT_RUN. No author self-acceptance, no new gate opened.
