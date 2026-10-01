# REVIEW-ARCH-OCR-HARNESS-001 / Reviewer08 / r2

Date: 2026-09-28. Root: C:/Dev/qa-visual-automation. Overall disposition: **CHANGES_REQUESTED, exact design scope only**.

Per-finding disposition: **R08-HARNESS-001 ACCEPTED (design correction only); R08-HARNESS-002 CHANGES_REQUESTED (remaining normal-shutdown state/authority gap)**. Original review remains historical; this report neither rewrites it nor adopts the host-admin topology. Canonical ARCH-OCR-001 remains DONE; final REVIEW-OCR-001 remains BLOCKED.

Requested highest gpt-6-astra/medium; actual served model unverified. Bounded parent reconsideration, no support-agent reuse/new agent, no duplicate Backend assignment or app task. Branch/commit null/null.

## Exact evidence

Ordinary named-file SHA256 checks, not a full preservation inventory:

| File | SHA256 |
| --- | --- |
| handoffs/REVIEW-ARCH-OCR-HARNESS-001-r2-01.md | 2ad1e8c7f7aa0cd834fe620646b0775a46465d3cb95a421d37304e14a86b27cc |
| reports/ARCH-OCR-publication-execution-02-r2.md | 2ec99d009bbf43dba04a086aaaa960d232eaf615a8574ef81bccb906c34b0d12 |
| handoffs/ARCH-OCR-publication-execution-02-r2.md | cc1c8595fabb4f5148b967c96fe0f5da0f6b6852008c492bd6d6535dc93be301 |
| reports/REVIEW-ARCH-OCR-HARNESS-001-08.md | e8694ee24f65e6cfed725b262ccdaed882ee14cc1766f509bd7a43753d01db2a |
| reports/BACKEND-OCR-001-publication-wrapper-18.py | c0694f64472c31a23f823b8f544622d8ae55ff0ee93fb176587dc9d2afa9d1ba |
| reports/BACKEND-OCR-001-publication-runtime-18.py | 5d8b055ac301284bcc61a65efdf4ede7f0b47ac4c17e749a3898e1ef0b40ef6e |

Paths in this table are beneath .orchestration/. Architect r2 report length is58108 bytes. The complete327-line report was read in four numbered slices (1-95,96-169,170-247,248-327), without truncation. Its handoff and prior closure criteria were read. A later broad keyword output was truncated; focused wrapper326-371/runtime491-509 reads supplied the affected shutdown evidence. No broad historical re-audit or candidate execution.

## R08-HARNESS-001: ACCEPTED, design only

Sections3-5/7/9 close the original missing migration path:

- C is explicitly the host Docker CLI, G the attached non-TTY stdin gateway and M the actual directly retained child of R. No false Docker ExecID is invented. The private AF_UNIX token route and M socketpair replace the nonexistent inheritance from pytest through Docker exec.
- B0 publication precedes adding its intent hash to B; token hash registration alone cannot spawn M. Exact request/run/container/image/source/DB/nonce binding, one-use consume-before-spawn and permanent tombstones prevent retry/rearm. Secret transmission is private and neither secret bytes nor credential-derived digests become public evidence.
- M receives credentials only after mandatory bootstrap/filter readiness. The no-spawn/no-thread profile is a mandatory qualification premise, not inferred from declarations. Incompatible dependencies leave HOLD; no filter relaxation or security provisioning is authorized. Existing container-environment credential exposure is honestly retained, not denied by clearing env.
- Result, direct M reap, retained G exit observation, C reap and fresh full owned-database session/prepared-transaction checks form a conjunction. CLI exit, PDEATHSIG, EOF and workload self-report cannot substitute. A server query surviving process exit cannot be accepted as quiescent. Teardown separately fences and rechecks ownership/writers; migration proof is not deletion authority.
- R sends gateway finish before H's final reply and pumps event/control traffic while P's work is outstanding. This removes the original circular wait. Internal host verification queries are fixed, not another remote mutation.
- A single fixed D=min(now+15s,phase,absolute) covers the full invocation. Same-container2GiB/no-extra-swap,300s productive/600s outer limits and uncertain cleanup are unchanged. Lost final reply gives no retry or engine handoff.

This accepts the described migration-specific correction, not the native APIs, isolation implementation, actual credential exposure, measured deadlines or full-run completion. The shutdown defect below is in the directly affected global state table; it does not reopen the specified M input/reap correction.

## R08-HARNESS-002: improvements accepted, finding remains CHANGES_REQUESTED

Sections6-8/10 now concretely define HELLO before assigned channel/client IDs, direction/lane/child sequence and request digest coverage, closed tagged bodies/roles/default denial, pending-resource caps and absolute nonrenewable timers. H-generated intents prevent caller PUBLISH from manufacturing administrative authority. R/M cannot execute DB/Docker operations. Separate pending work and acknowledged event/control handling address the prior pending-RPC concern.

Static budget arithmetic is consistent at the stated level:4*(2*65536+4096)=540672 pending application/BIO bytes. Four pending plus one established accepted socket gives five. Eight per-channel RX/TX maxima sum to2097216 bytes,64 above2MiB; the explicit aggregate reserve-before-allocation/backpressure cap therefore must take precedence, and simultaneous full per-channel maxima are not promised. This is not itself a defect. OpenSSL/kernel memory and single-native-call CPU latency remain explicitly unqualified. Priority cannot bypass bytes of an already partial TCP frame; its2s deadline plus independent clock latch correctly states that limit.

### Remaining P2 requirement: define normal R retirement and host terminal authority

Exact r2 evidence:

- Line141 and table line254: loss of the established R TLS connection quarantines the run; no reconnect.
- Line171: TEARDOWN -> EVIDENCE -> CLOSED, with sticky quarantine for uncertainty.
- Line185: PHASE permits only R/P; only R can request evidence, and only the next run edge is allowed. W has no PHASE authority.
- Lines201-202: W docker_stop only in TEARDOWN; docker_remove only in EVIDENCE with positively stopped exact container and no pending child.
- Lines25-29 and301: revocation prevents subsequent normal mutations/cleanup; no late reactivation.

Counterexample, even with successful migration/test/DB cleanup:

1. R publishes all required final results and exits normally; the container naturally stops, matching runtime18 lines503-505 and wrapper18 lines340-365's normal terminal-observation then evidence/removal sequence.
2. R's TLS necessarily closes. The r2 unconditional loss rule quarantines the run. W's subsequent exact docker_remove is then forbidden. If R did not first request EVIDENCE, W also has no specified authority to advance there after R disappears.
3. Keeping R alive and using W docker_stop instead does not resolve the state table: stopping in TEARDOWN destroys R before its later PHASE evidence; moving to EVIDENCE while R lives makes docker_stop disallowed. Natural exit in EVIDENCE still hits the unconditional TLS-loss rule.

Thus the closed schema provides safe failure behavior but no specified successful retirement/removal path. An undocumented H-only phase transition or exception for a clean EOF is not permitted by a full/default-deny grammar. Existing CLOSED also has no defined terminal transition predicate. This is a directly affected authorization/state-machine defect, not a request to weaken uncertainty handling or an observed runtime failure.

Minimum correction: specify a bounded authenticated normal-retirement handshake and explicit host-local completion authority (or another equally concrete normal terminal sequence). Pin the evidence/DB/writer/helper/child predicates and exact retained container identity before retirement; define who advances EVIDENCE/CLOSED and when stop/remove are admitted. Distinguish a preauthorized expected channel closure from unexpected/lost/late EOF. Merely seeing exit0 or calling REVOKE must not create cleanup authority. Retired R/P must lose all new work rights; H must retain only the exact bounded outstanding host completion actions while its own owner/liveness/deadlines remain valid. State where publication consumers required for those actions run after Linux exits and what evidence must already be complete. This is not an independent controller, cached remote grant, restart or guessed cleanup exception.

Required static closure traces: natural successful exit; explicitly admitted stop if supported; EOF before retirement acknowledgment; lost acknowledgment; exit/nonzero or identity mismatch; retirement while a child/helper/DB operation remains; late frames after retirement; host/guardian loss; expired evidence budget; failed remove/absence observation. Unexpected uncertainty remains quarantine with no ordinary cleanup. No new run/test/provisioning is needed to define this correction.

## Retained gates and minimum next step

Only the normal-shutdown delta needs correction and exact independent reconsideration; do not repeat the accepted migration design or broad historical work unless changed. Architect02 authors a separately authorized revision; PM01 alone handles adoption/claims. Host-admin/migration topology remains PROPOSED_NOT_ADOPTED. No Backend implementation activation follows.

The sticky revoke_requested versus effectively_revoked distinction at25-27 is an improvement, not qualification. Lock-held Popen/pq send responsiveness remains blocking;100ms is not a terminal-revoke SLA. Already admitted work may have late effects; no later unrelated send is authorized. No move to an unguarded worker.

All actual helper/native/filter/TLS/DB/credential/socket/store/bridge inputs remain unqualified. API documentation references are author-attributed, not freshly fetched or certified here. No account/role/certificate/ACL/firewall provisioning or policy weakening. Full17/18/19 preservation remains UNCONFIRMED; no blocked checker rerun/reconstruction, mode/runtime switch or access workaround. Named hashes are not full preservation; prior matches remain historical.

Source/runtime/build/admission/Frontend04/final REVIEW-OCR-001 HOLD/BLOCKED; Windows same-cause3/historicalcleanup2, Korean bridge/smoke and bothOS requirements unchanged. AC-P3-01..04 NOT_RUN. Originals/history, product PostgreSQL durability/worker leases and no automatic resume/replay/deletion retained. Host/storage/transport/sole-controller loss can leave cleanup UNCONFIRMED indefinitely.

## Actual work and output

Get-Location confirmed the approved cwd. Named Get-Content reads covered latest AGENTS/08 prompt/activation, state/task/acceptance/decision entries, full r2, handoff, prior findings and exact affected source slices. Get-FileHash/Get-Item confirmed the identities/length above. Test-Path returned False for both own r2 output paths. Only this report and paired own handoff are created with apply_patch; saved readback/hash verifies documents, not the design's execution.

Tests/imports/AST execution/native/process-loss/TLS/DB/model/Docker/build/security/ACL/provisioning/blocked retries/commit/push: NOT_RUN. Historical39/42/14 not repeated. No product/contract/PM-state or owner artifact edits. Delivery to existing PM is authorized by the user's standing instruction for in-scope reporting; actual send result is reported separately after saved hashes are available.
