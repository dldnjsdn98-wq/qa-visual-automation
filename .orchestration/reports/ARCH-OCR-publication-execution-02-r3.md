# ARCH-OCR-HARNESS-001 / r3: normal retirement delta

2026-09-28, Architect02. Root C:/Dev/qa-visual-automation. Requested highest Astra/medium; actual model unverified. No suitable existing Architect support ID available; bounded parent work, no new agents/app tasks or duplicated Backend assignment. Branch/commit null/null.

**SUBMITTED_FOR_INDEPENDENT_REVIEW; topology PROPOSED_NOT_ADOPTED; NOT_EXECUTABLE.** This is the narrow remaining R08-HARNESS-002 correction. R08-HARNESS-001 remains ACCEPTED for its r2 migration specification only. No author self-acceptance or phase promotion.

## 1. Normative base and precedence

Read this delta with immutable `.orchestration/reports/ARCH-OCR-publication-execution-02-r2.md`, SHA256 `2ec99d009bbf43dba04a086aaaa960d232eaf615a8574ef81bccb906c34b0d12`. Every unmodified r2 requirement remains normative. Only the affected clauses listed in8 are replaced or narrowed. In particular this delta does not change migration enrollment, credentials, result/reap conjunction, single-invocation semantics or writer fencing.

Authority: `.orchestration/handoffs/PHASE-3-publication-retirement-rework-01.md`, SHA256 `eff3405c9cf96eaadd6d0e2864afa54ae6982fd91e16f953ccf734333aaf773e`. Independent r2 review: `.orchestration/reports/REVIEW-ARCH-OCR-HARNESS-001-08-r2.md`, SHA256 `d332c2e4224147936eeb1e2e814e961668fdd68ff1ddc27fa877840d364aed16`; paired handoff `5daf70de96f41f3796d021f3dfa39583b810e6c80fbdf2ea959ac4fddc9ba1dd`. All four named hashes matched during this turn. These checks are not full17/18/19 preservation.

Select **natural retirement only**. R is the approved foreground container PID1 with no restart policy; after the authenticated handshake it closes TLS normally and exits0. H then verifies the exact container naturally stopped and may remove it once. This revision does **not** support an explicit docker_stop path: remove r2's permission for W docker_stop in TEARDOWN, and deny it in every retirement/terminal state. Timeout is quarantine, never a reason to introduce stop/kill/forced removal. Requiring the pinned entry to run R as PID1 is a qualification/profile prerequisite, not permission to alter an image or change hosts now.

## 2. Prerequisites and frozen terminal facts

Only R on its original enrolled mTLS connection may request retirement, while H is in TEARDOWN. H must independently verify all of the following against its live catalog and retained registry before offering retirement. A hash in R's request is a reference to those facts, not evidence by itself.

1. H and its external retained guardian are live, no revoke_requested/effectively_revoked, clock/deadlines valid, all publication/executor state idle and no uncertain operation. W is the original local wrapper, not a replacement controller.
2. Database state is RELEASED through the r2 positive path: exact owned identity, completed writer fence, zero sessions/prepared transactions, acknowledged DROP, observed absence, and healthy explicit lease-connection release. No outstanding DB call, poisoned connection or unresolved lease. No terminal SQL or second connection to repair missing proof is permitted here.
3. P's expected exit0 was directly reaped by R, authenticated CHILD_EXIT and complete test/teardown outcomes were consumed by H. M's accepted r2 result/reap/server proof, G exit and C reap are already complete. Required OCR worker/receiver shutdown evidence is verified under the existing qualification profile. No child, descendant, gateway or admitted resource call is pending/alive/unknown. Empty lists alone are not process proof. P/M/G registrations are tombstoned with no new rights.
4. All required Linux result, phase, durable-result and DB cleanup records are complete, nonsecret, producer/consumer validated and catalogued at H, with their bytes already validated by a Windows consumer on the externally retained Windows store. H validates the exact expected one-node scoped result and complete phase outcomes; a claimed launcher_exit0 in result.json is provisional until actual container exit is observed. No Linux-only result can be needed later. The actual source/image/profile/nonce and required evidence set are bound by approval; a client cannot choose a smaller evidence set.
5. Every earlier Windows/Linux publication helper has positively exited/reaped. There is no partial application frame, outstanding work/child registration, unmatched result, queued publication or unacknowledged event other than the retirement exchange itself. H/R agree on the final consumed child/helper facts. R is still live and its socket/identity matches enrollment.
6. Exact Container identity from r2 (full ID, image digest, nonce), original start generation/StartedAt, restart count0 and disabled automatic removal/restart are retained and freshly matched. R's bound Peer is PID1 in that container's expected PID namespace. No generic name lookup, replacement container or process-only inference qualifies.
7. The already independently qualified publication profile explicitly permits the **Windows-local terminal mode** in4, including store survival after container deletion. It is not inferred from Windows bootstrap success or a drive letter. Missing qualification means HOLD, not a run-time certificate or fallback.

H freezes the Linux evidence set as a sorted array of `{name:Name,record_sha256:Hash}` from its live catalog, at most128 entries, and retains it and the bytes already validated. `linux_bundle` is its canonical SHA256. It need not fit a16000-byte publication payload: only its hash/count go into the retirement intent; entries remain existing catalog records. The approved required-set predicate still applies. `db_terminal`, `children_terminal`, `helpers_terminal` below are canonical digests of H's corresponding retained completed-operation facts, compared to R's references. They cannot be loaded from a filesystem receipt to restore authority. No raw secret or credential-derived hash enters these records.

Linux's last result collection/publication occurs **before** RETIRE_PREPARE in TEARDOWN; it cannot request EVIDENCE, return from inner_main or exit on publishing result.json. This tightens runtime18's final-return wiring only. It does not change r2's accepted migration path. If finishing these prerequisites exceeds TEARDOWN's existing cap, quarantine rather than borrowing a fresh evidence budget.

## 3. Closed handshake and host-local terminal plan

Use r2's v2 envelope, Binding/Container/Peer/Hash/Ref/Nonce32/U63 types, canonical digest coverage, original TLS authentication and independent sequence counters. New bodies are closed, max4096 bytes, same absolute2s partial-frame limit. Reserve one control slot and one event slot in existing r2 caps; do not increase clients, buffers or queue limits. Only one retirement attempt per run; its tombstone survives failure. There is no reconnect/retry/idempotent resend.

Exact new records:

```text
Prepare = {container:Container,linux_bundle:Hash,db_terminal:Hash,
           children_terminal:Hash,helpers_terminal:Hash}
Offer = {retirement:Nonce32,container:Container,relay:Peer,
         linux_bundle:Hash,db_terminal:Hash,children_terminal:Hash,
         helpers_terminal:Hash,barrier:Hash,retire_deadline_ns:U63,
         windows_endpoint:Id,mode:"NATURAL_ONLY"}
Accept = {retirement:Nonce32,offer:Ref,offer_hash:Hash}
Plan = {retirement:Nonce32,binding:Binding,container:Container,relay:Peer,
        offer_hash:Hash,linux_bundle:Hash,retire_deadline_ns:U63,
        evidence_deadline_ns:U63,windows_endpoint:Id,mode:"NATURAL_ONLY"}
CommitAck = {retirement:Nonce32,commit:Ref,plan_hash:Hash}
```

`offer_hash`/`plan_hash` hash the canonical Offer/Plan record, not a structure containing its own hash. Ref identifies the exact authenticated response envelope. H also retains actual owner/process/connection handles and a one-use operation ledger; these cannot be reconstructed from serialized Plan. Plan is correlation data, **not a remote grant**.

| Message | Sender/lane and state | Exact response/action |
| --- | --- | --- |
| RETIRE_PREPARE | R -> H / control; TEARDOWN, no earlier attempt | Body Prepare. H freezes normal Linux work, checks2, finishes the last cross-endpoint barrier in4, and returns ordinary RESPONSE `{status:OK,value:Offer}`. Failure uses r2 Error union and quarantines |
| RETIRE_ACCEPT | R -> H / control; offered once, same connection | Body Accept. R confirms all prior work/helper events are settled, stays alive, and promises no more ordinary work. H rechecks invariants/deadlines under its local authority lock, consumes the offer once, enters EVIDENCE and installs a **provisional, inactive** Plan. RESPONSE `{status:OK,value:Plan}` is RETIRE_COMMIT for this protocol |
| RETIRE_COMMIT_ACK | R -> H / event; exact provisional Plan | Body CommitAck; envelope reply_to references RETIRE_ACCEPT request. This is a one-way final acknowledgment, the sole explicit exception to r2 event RESPONSE acknowledgments. Only after validating it can H arm the expected closure and restricted local terminal plan. R sends no further application frame and initiates orderly TLS shutdown |

The final ACK is not itself an exit proof or permission to remove. H sends no application reply to it, avoiding another acknowledgment cycle; it services the ordinary TLS close_notify response once that ACK has been validated. R waits for TLS shutdown completion within its remaining bound, closes its socket and exits0. If commit delivery or final acknowledgment is lost/partial, the success path is not established. A clean EOF or exit0 cannot repair it.

After accepting PREPARE, R/P lose PUBLISH/CONSUME/NAMES/EXECUTE/OPEN_CHILD/PHASE rights. Until the final ACK, R may only send the expected retirement message, bounded TICK/REVOKE, and the outstanding host-issued retirement-barrier helper completion/exit relays. No new client-chosen helper work is permitted. Before offering, H must finish those relays and all their acknowledgments; after Offer there are none. Once R sends ACCEPT it waits for the response and sends only the final ACK or failure REVOKE; it must not leave a heartbeat frame queued behind the final ACK. After validated final ACK, **all** R/P application rights are gone: any additional application frame, even a valid-looking old TICK/PHASE, is a protocol fault. No reset or retrospective acceptance.

H arms one expected closure for the **exact retained runtime TLS connection**. Its ordered stream must contain the complete valid final ACK followed by orderly TLS close_notify, normal shutdown exchange and socket EOF, with no intervening application data. Drain complete authenticated frames preceding close_notify under the normal bounded pump before classifying closure; do not misclassify ACK+close received in one read. Partial/lost ACK, ragged EOF, transport error, unrelated socket closure or timeout quarantines. Buffered daemon observations may arrive earlier, but cannot authorize any operation before this ordered channel proof is complete.

## 4. Publication endpoints before and after R

Before Offer, H performs the last **retirement barrier** while R still relays Linux helper tickets. H publishes an exact retirement intent containing Prepare, retirement ID, mode, selected endpoint and fixed retirement deadline. It uses the already qualified bridge: Windows producer, separate Linux consumer, positive exits for both; H retains the exact original record bytes and their live receipt. All earlier Linux result bytes already have the Windows consumer proof required by2. `barrier` in Offer is the canonical digest of this final record's retained completion/reap facts. Prepare's helpers_terminal identifies the frozen pre-barrier history; barrier adds these two final helper facts without circularly rehashing Prepare. This is an explicit host-issued retirement operation, not arbitrary W publication in TEARDOWN. Only afterward can H assert all helper slots idle and offer retirement. No hash cycle includes Offer/Plan in their own predecessor intent.

The bridge and all Linux contributions are thus fully validated **before** R exits. The last barrier also confirms that R's normal work remains quiescent. If any barrier helper/result/exit is missing or late, H never offers a usable plan. No runtime path starts a new Linux helper after Offer.

For the remaining host actions use the previously qualified Windows endpoint, two separate one-shot retained processes sequentially: Windows producer with exclusive write/file flush/publication/close, then Windows consumer with exact-byte/file-identity/flush validation; each positively reaped before the Controller gate/catalog settlement. Both completion endpoint fields identify the Windows endpoint. This is the existing local publication mechanism under an **explicit terminal-mode qualification**, not a weaker file-existence check. At most one Windows helper runs at a time, reusing its existing principal slot. The Windows root/control/evidence store must survive container removal independently (no container-writable-layer dependency, no Docker rm volume flag).

Retirement does not switch a pending cross-OS operation to Windows. There must be none. Host terminal intent/result records use fresh exact run/retirement/operation sequences; original Linux/cross-OS receipts retain their original identities and scopes. The local terminal receipts claim PROCESS_INTERRUPTION on the qualified Windows store only, not further Linux bridge proof or product both-OS acceptance.

The only new terminal catalog names are `terminal-<retirement>`, `remove-intent-<retirement>`, `complete-<retirement>` (Nonce32 makes each fit Name). Their payloads are generated by H, not caller-supplied bytes. Any publication uncertainty revokes the plan; even a physically removed container cannot turn a failed complete publication into CLOSED/PASS.

## 5. Phases, deadlines and exact terminal operations

At PREPARE receipt set `Dret=min(now+15s, existing_teardown_end, run_absolute_end)`. Barrier and **entire handshake, TLS shutdown and normal container exit observation** must finish before Dret. Each application handshake response/frame has the tighter r2 transport bounds and a3s stage ceiling clipped to Dret. No progress/ACK refreshes Dret. After final ACK, shutdown/exit must also finish by `min(Dret, ack_received_at+3s, evidence_end)`. All these authority comparisons use H's monotonic clock. R may abandon after local3s transport waits but must not compare host timestamps with Linux's unrelated monotonic origin or infer authority from a local timer.

At valid ACCEPT only H advances TEARDOWN -> EVIDENCE, once, setting `evidence_end=min(transition_now+30s, run_absolute_end)`. Plan carries that deadline. Moving phase does not extend Dret or erase its earlier TEARDOWN clipping. H keeps both timers active until shutdown/natural-stop proof is positively matched within Dret; on HOST_TERMINAL entry it marks that completed obligation fulfilled, not refreshed or extended. Subsequent terminal operations remain bounded by evidence_end and their own control caps. The existing300s productive/600s outer and120/300/60/30/90 allocations are unchanged; recovery time cannot extend this plan. If the remaining budget is inadequate, refuse/quarantine, not stop or shorten proof. Each later host operation has `min(start+15s,evidence_end,run_absolute_end)` and the overall evidence deadline still dominates.

Retirement substates and authority:

| Run phase / substate | Transition predicate | What H/W may do |
| --- | --- | --- |
| TEARDOWN / PREPARING | Valid PREPARE and2 checks | Only finish designated barrier/control exchange; no resource cleanup |
| TEARDOWN / OFFERED | Barrier and all helper reaps complete | Await exact ACCEPT; no stop/remove |
| EVIDENCE / COMMIT_SENT | H atomically consumes ACCEPT and creates Plan | Send commit; **no terminal resource mutation**; missing ACK still quarantines |
| EVIDENCE / EXPECT_EXIT | Full valid final ACK at H | Drive expected TLS shutdown, fixed read-only exact-container observation; no stop/remove yet |
| EVIDENCE / HOST_TERMINAL | Ordered channel shutdown and exact natural stop verified within bounds | Only the one-use local sequence below, under same H owner/executor/deadlines |
| EVIDENCE / FINALIZING | Single rm acknowledged and exact absence observed | Only complete publication and local close transition |
| CLOSED | Complete record producer/consumer/reaps and catalog settle done; no pending work; guardian/H still valid and now<evidence_end | Destroy all remaining mutation/publication authority; return final scoped status. No resumption |

Natural stop proof is H's bounded authenticated-to-the-approved-Docker-endpoint read of the **same full container ID/image/nonce/original start generation**, State.Running=false, ExitCode=0, OOMKilled=false, no restart/dead state and unchanged restart count0. Every helper/CLI used to obtain the observation must finish and be retained/reaped as required. R being the pinned PID1 plus this daemon observation establishes its exit; TLS EOF does not. Permission/daemon errors, unknown identities or an absent container before admitted rm are uncertainty, not successful external cleanup. Reject a profile with auto-remove or an unverified init/entrypoint arrangement.

The one-use HOST_TERMINAL sequence is fixed in H's retained Plan ledger:

1. Publish `terminal-<retirement>` with `{retirement,plan_hash,container,exit_code:0,oom_killed:false,restarts:0,linux_bundle}` using4; all values match H's retained observations.
2. Publish `remove-intent-<retirement>` with `{retirement,plan_hash,container,terminal_record:Hash}` using4, and retain its gate. Recheck exact stopped identity and H/guardian/latch/deadline immediately before local admission. The only mutating external action allowed is **one** `docker rm <full-exact-id>` without force/volumes/link/globs. W can request it only through the original local port with `{container:Container,retirement:Nonce32,plan_hash:Hash}`; H matches the retained Plan, not the provided hash as a bearer grant. No network actor can request it. R2's unqualified EVIDENCE docker_remove permission is replaced by this rule.
3. Once admitted, mark rm ISSUED permanently, even on timeout. Require exact retained CLI completion/reap exit0, then a bounded read from the same approved responsive daemon proving that exact ID is absent. The selected read is fixed `docker container ls --all --no-trunc --filter id=<full-id> --format {{.ID}}` as an argv array, not shell text: exact pinned endpoint/context settings, no caller-selected filter. A positively reaped exit0 with zero output bytes and empty stderr is the absence witness; one exact full-ID line means still present, anything else is malformed/uncertain. Thus an inspect failure, unreachable daemon, access denial, nonzero CLI or parse error is never treated as absence. Read-only observation may use multiple scheduled exact-ID queries within the one operation deadline, bounded by r2 pump quotas; it is not a second rm or a name scan. If the qualified CLI version cannot establish this exact output/endpoint contract, execution stays HOLD. Any uncertain/nonzero rm or unconfirmed absence quarantines with no retry. Absence alone cannot repair a missing rm acknowledgment.
4. Publish `complete-<retirement>` with `{retirement,plan_hash,removed_container_id:Hash,remove_acknowledged:true,absence_confirmed:true,terminal_actions:"VERIFIED",linux_bundle}` using4. It records verified completed actions, not a prematurely asserted CLOSED state. Under H's same local authority lock, after its catalog settlement/helper reaps, recheck guardian/liveness/latches/deadline and no pending operation; consume the Plan's final close transition once and set CLOSED. Only then can the external launcher receive the scoped final success. An expired or lost owner between publication and local close does not report CLOSED.

This is **bounded continuing authority of the same H**, not authority acquired from channel loss or a new owner. There is no DB action, stop, restart, arbitrary EXECUTE, new phase request, reconnect, second rm, arbitrary catalog write or Linux publication in it. W may consume only the frozen bundle/three terminal names for final verification. H's existing native admission/revocation lock and local gates still apply to every allowed mutation/publication. Any revoke_requested destroys remaining rights immediately at ingress; effective revoke still needs the qualified executor-lock transition. A terminal operation already admitted can have uncertain late effects, but no next action is permitted. Native lock-held responsiveness remains unqualified;100ms is not a completed-revoke guarantee.

## 6. Lost/late outcomes and control rules

Expected closure is recognized only in EXPECT_EXIT with the exact acknowledged Plan and original channel; it is not blanket forgiveness of TLS loss. Replace R's heartbeat obligation **only after validated final ACK**, and only by the tighter expected-shutdown deadline. Prior heartbeat/partial-frame rules continue throughout PREPARING/OFFERED/COMMIT_SENT. R must keep servicing the exchange without blocking its pump. H continues independent guardian/clock/latch checks in all substates, including when no Linux client exists.

No other state may interpret EOF/exit0 as retirement. Even an orderly EOF after a lost commit/ACK quarantines. On loss before the last ACK, R may wait or close when its own deadline expires, but H never promotes the inactive plan. R does not wait for an application reply to its final ACK; successful TLS shutdown follows it. TCP delivery or TLS close_notify is not claimed to prove remote durable receipt; H's actual validation of the authenticated final ACK is the local decision point.

If a fully authenticated unexpected/late frame is seen before CLOSED, invalidate the Plan and quarantine; it never restores R/P rights. During EXPECT_EXIT there can be no outstanding ordinary frame ahead of closure under2/3. An unrecognized reconnect is dropped without enrollment and cannot be associated by certificate/PID alone. After CLOSED, transports/registration authority are gone; later unrelated connection attempts cannot reopen a finished run or authorize cleanup.

Guardian channel loss, H process loss, deadline expiry, store/native/transport uncertainty or identity mismatch before CLOSED leaves unresolved resources and no ordinary cleanup. A clean expected R departure does not exempt those independent failures. No fallback Windows-only action is allowed for **unexpected** Linux loss;4 applies solely to the fully established normal path.

## 7. Required static traces and closure falsifiers

| Trace | Required result |
| --- | --- |
| Natural success | Complete DB/result/child/helper facts -> PREPARE/barrier -> Offer -> Accept -> H EVIDENCE/provisional Commit -> final ACK -> orderly TLS shutdown -> exact natural container exit0 -> Windows terminal record -> one published/admitted rm -> positive absence -> Windows complete -> H CLOSED |
| Explicit stop requested | Unsupported in this revision: default deny, no stop/kill syscall. If normal exit does not arrive by its bound, quarantine. Do not use the removed r2 TEARDOWN stop permission |
| EOF before acknowledgment | PREPARING/OFFERED/COMMIT_SENT EOF, even clean and exit0, quarantines; provisional Plan never becomes active |
| Lost Offer/Accept/Commit/final ACK | No retransmit/reconnect/new retirement ID; deadline or EOF quarantines. In particular H cannot infer final ACK receipt from daemon exit |
| ACK and close in one read | Process authenticated stream frames in order with bounded pump; complete matching ACK can precede expected close. Partial/malformed ACK plus EOF cannot |
| Nonzero/OOM/restart/identity mismatch | Fail natural-stop proof, revoke remaining Plan, no rm. A container absent before rm is not success |
| Pending child/helper/DB call at PREPARE | Reject/quarantine before Offer; do not retire then kill or repair it. Final barrier's own helpers must also exit before Offer |
| Late application frame/PHASE after ACK | Quarantine before further host mutation; no rights revival. No remote cached grant or old sequence accepted |
| Guardian/H loss | Normal R retirement does not protect against owner loss. No successor/replay or normal removal under a serialized plan read from disk |
| Evidence or earlier retirement budget expires | Quarantine; no90s recovery borrowing, no fresh phase cap, no cleanup exception |
| rm timeout/nonzero/lost reply | Issued slot spent; no second rm, even if later absence is observed. Unknown cleanup retained |
| rm exit0 but absence check inaccessible | Quarantine, no complete/CLOSED; exit0 alone does not establish absence |
| Complete file present but flush/consumer/reap or local close failed | No CLOSED/PASS from file existence; no restart to finish |
| Linux record needed after retirement | Prerequisite violation; refuse retirement. Do not read a stopped container or substitute historical receipts |

These are authored paper traces, not executed tests. Closure requested for R08-HARNESS-002 is limited to this state/authority correction; independent08 must decide it against exact r2+r3 bytes.

## 8. Affected-clause consistency map

| Pinned r2 location | r3 replacement/clarification; all other text retained |
| --- | --- |
| Sections2/5/9: relay loss/quarantine and migration completion | Unexpected relay loss still quarantines. Expected retirement requires every migration proof already complete and no M/G/C alive; cannot relax accepted001 or allow M outliving R |
| Section6 established-TLS loss sentence; section8 Established remote TLS row | Add only the exact3/5/6 expected-closure transition. No reconnect or automatic enrollment; logical slots become tombstones, not reusable registrations |
| Section7 run-state chain | TEARDOWN -> EVIDENCE still occurs once, now by H upon valid ACCEPT. Add substates5 and explicit guarded CLOSED; QUARANTINED never transitions back |
| Section7 PHASE role table | R may request setup only; P productive/teardown only. Remove R's evidence request. Neither W nor a late remote frame can issue PHASE evidence; only the H retirement transition does |
| Section7 docker_stop row | Remove permission in all states for this selected normal path; no stop fallback after loss/expiry |
| Section7 docker_remove row / args | Replace with exact original-local-W HOST_TERMINAL one-use Plan match and args in5. EVIDENCE alone is insufficient |
| Section7 PUBLISH/CONSUME/NAMES, EXECUTE, OPEN_CHILD, TICK/REVOKE roles | Freeze R/P work at PREPARE; final ACK removes all their application rights. H/W terminal scope restricted to5. During pre-ACK exchange only explicitly enumerated control/barrier traffic remains |
| Section7 RESPONSE/event rules | Add three closed retirement kinds/ordinary responses; final COMMIT_ACK is one-way with no application-response wait. Unmodified migration event acknowledgments unchanged |
| Section7 CHILD_EXIT and section5 teardown proof | P must already have expected direct reap/complete outcomes and DB RELEASED before PREPARE. No use of EOF or retired channels to replace child/writer proof |
| Section8 buffers/clients/priority/heartbeat | Existing global caps and aggregate precedence retained. One retirement slot in existing caps; original heartbeat until final ACK then bounded expected closure; host guardian/timers never suspended |
| Sections2/11 publication/bootstrap qualification | Finish all required cross-OS evidence/barrier before Offer; require separately qualified Windows-local terminal mode for the three host records. No Linux helper needed afterward, no no-op/strengthened durability claim |
| Section11 wrapper/runtime injection and r2 application claims | Runtime final return becomes retirement exchange; wrapper's terminal phase/removal uses retained H plan instead of unconditional deadline.enter(evidence). Narrow changes remain within prospective entry/broker/session/wire/executor/wrapper/runtime claims; no implementation or new service now |
| Section12 test proposal | Add7's cases to future separately activated state/transport lifecycle checks. No r2 migration duplication, no39/42/14 repeats, no tests activated here |

Application-point references read: runtime18's result publication followed by `return safe['launcher_exit']` must prospectively wait for retirement; wrapper18's natural-stop observation then unconditional evidence entry/removal must prospectively use5. These are design-map deltas only; frozen18 sources and r2 are not edited. Final Linux result's declared launcher exit remains a prediction until host natural-stop proof. Existing resource/time limits and product contract stay unchanged.

## 9. Evidence, remaining gates and delivery

Actual actions: Get-Location confirmed root; named AGENTS/02/activation/review reads, focused current state/task/acceptance/decision and r2/source-clause reads; ordinary Get-FileHash matched activation, final reviewer r2 pair and r2 base. Both own r3 paths were absent before writing. Some combined keyword output was truncated; focused affected-clause/source slices and the saved full review supplied the required evidence. Only new r3 report/handoff authored; saved readback/hashes supplied with handoff. No API/runtime qualification is claimed; this is an application-protocol/state delta using r2's already proposed TLS, pipe, helper and Docker interfaces. No new documentation fetch was needed for this correction.

Tests/imports/native/process-loss/TLS/DB/model/Docker/build/security/ACL/provisioning/blocked-check retries: NOT_RUN. Full17/18/19 preservation stays UNCONFIRMED; no checker reconstruction, alternate runtime/mode or bypass. Lock-held Popen/pq responsiveness, helper/TLS/native isolation, actual terminal-mode store/endpoint qualification, credential locality and all environment inputs stay unqualified. Windows terminal mode/PID1/no-autoremove profile are explicit additional qualification predicates, not silently discovered capabilities.

Topology PROPOSED_NOT_ADOPTED, existing overall CHANGES_REQUESTED pending exact independent08 review. Source/runtime/admission/Frontend04/final08 HOLD/BLOCKED; AC-P3-01..04 NOT_RUN. Windows same-cause3/historicalcleanup2, Korean bridge/smoke, bothOS-before-AVAILABLE, originals/history, product PostgreSQL durability/worker lease,300s/2GiB preserved. No commit/push. PM verifies exact new identities and separately activates Reviewer08; no Backend implementation or provisioning follows from this submission.
