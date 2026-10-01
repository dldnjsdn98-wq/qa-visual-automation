# REVIEW-OCR-HARNESS-POLICY-001 / Reviewer08

Date: 2026-09-27 KST. Current root: C:/Dev/qa-visual-automation.

## Disposition

**ACCEPTED — the exact temporary supervisor policy below, for subsequent design/review only.** No required-change finding is established in this policy. This is not acceptance of a Windows adapter, lifecycle17 application, runtime packet, product implementation or Phase3. All AC-P3-01..04 remain NOT_RUN. PM adoption and separate file claims/validation activation remain necessary.

Reviewed policy, verbatim from the activation handoff:

> This temporary one-run qualification supervisor supports interruption of a participating process while the approved host OS, filesystem and evidence transport remain operating. Before any new external mutation, it must obtain a complete, exact-nonce external intent record with successful file-flush/publication and consumer validation under the qualified transport. Collision, incomplete data, failed flush, missing acknowledgement or uncertain operation forbids dependent mutation and yields quarantine. Host crash, reboot, power loss and storage/transport failure are outside its demonstrated recovery guarantee: no automatic run resumption, replay or deletion; retained records alone do not authorize cleanup without fresh exact ownership. Product PostgreSQL durability and worker-lease obligations are unchanged.

The acceptance includes the activation's explicit no-prefix-deletion, no fabricated absence, no sync_directory no-op, required Linux producer/Windows consumer protocol qualification, and retained both-platform product requirements. It does not grant a stronger guarantee than those words state.

## Exact inputs

SHA256 values independently read with Get-FileHash:

| Input | SHA256 |
| --- | --- |
| handoffs/REVIEW-OCR-HARNESS-POLICY-001-01.md | 96d26881b385f6083ead0b6d1aae78a716feff336b82784d33e5170c18999bdf |
| reports/ARCH-OCR-windows-publication-feasibility-02.md | e86967f0b9e4d4c85c0d608bc34265a812ffe7f01bf206e85caeaa2d0aaabc5d |
| handoffs/ARCH-OCR-windows-publication-feasibility-02.md | 070ceb48d10f41d7bb52b2d8c010220aec52aefd765c90336b3f274339fd9b3a |
| reports/ARCH-OCR-runtime-clarification-02.md | 8eed0822dee5781b8fb23187f1a24a1d1ff1014a14f5bee59e2bc99f42795375 |
| docs/architecture/phase-3-ocr-contract.md | 478fafdcf7d3876f9437137e382d41872f100dad40206a280da7551283e8dd44 |
| reports/BACKEND-OCR-001-realrunner-manifest-17.json | e172d7a8b17d56fbef3f0fe6ca318d5e8a19c4266ce602510c9995893ccdd92a |
| reports/BACKEND-OCR-001-realrunner-final-17.md | ca03d76ccd7c852bdcb159a6b5697b098c16f77c9770015286a8ea8f19dcadc0 |
| reports/BACKEND-OCR-001-realrunner-wrapper-17.py | 069abc4bf6b91ac7f6a5a92c72fa4ba456a4f9a7825f36694ec507f98aae4bca |
| reports/BACKEND-OCR-001-realrunner-runtime-17.py | a651143082e5bdb8b8c17a01c4decf713cf28e5aa0f9d8eb4f4ef85d257f8fe6 |
| reports/BACKEND-OCR-001-realrunner-core-17.py | c9afdbc33e26dac3df6284a39b2c867511817e78a96162e1883ed0c7ce598dd6 |

Reports/handoffs paths in this table are beneath .orchestration. The manifest identity and relevant source hashes were checked; the full 25-artifact packaging audit was not repeated. Saved fake42 remains prior attributed preparation evidence, not a new execution or filesystem result.

## Reasoning and boundary cases

1. **Failure domain is honestly narrower.** Lifecycle17 wrapper record (49-61), sync_directory (64-71), read_published (84-89), and runtime durable_json/read_published (68-97) demand file plus namespace barriers. The proposed policy gives up demonstrated host-loss namespace persistence. It cannot be implemented by relabeling those barriers or returning success from a no-op. A separately named process-interruption capability must fail when the stronger capability is selected but unsupported. Losing a sole supervisor also cannot promise cleanup by deadline, even with the host alive.

2. **Intent is necessary, not sufficient deletion authority.** Core OwnedDatabase.begin (125-150) publishes PREPUBLISH/CREATE_INTENT, then requires an acknowledged exact server/name/OID/owner/nonce before OWNED. finish (152-173) verifies ownership, records writer-fencing intent, confirms stopped writers and rechecks identity before DROP_INTENT/drop. Runtime PostgresAdapter additionally holds the dedicated-server lease. The narrowed publication guarantee must preserve these checks. A retained CREATE_INTENT, matching filename, prefix or nonce alone never proves ownership or stopped writers. Container identity/attestation and explicit mutation authorization likewise remain mandatory.

3. **Lost replies cannot become absence or rollback.** Example: CREATE reaches the server, but the acknowledgement or CREATE_CONFIRMED publication is lost. The resource may exist; quarantine is correct, automatic CREATE retry or DROP-by-name is not. Likewise a successful DROP with lost response is unresolved until separately authorized exact reconciliation, not permission to reissue against a reused name. Runtime adapter poisoning and core quarantine support this conservative interpretation. Host loss can leave an orphan and lost journal; this residual cleanup burden is explicit, not product data-loss permission.

4. **Complete bytes do not alone prove completed publication.** A final name can appear before the publisher acknowledges its final barrier. Wrong nonce/sequence, partial bytes, collision, failed flush or missing receipt must confer no dependent mutation authority. A future consumer must bind exact bytes/digest, run and operation identity, publication completion and live controller state. The Architect candidate's receipt design is an unimplemented obligation, not a proved protocol. Crash after rename but before acknowledgement must remain uncertain even if bytes are readable.

5. **Deadline revocation must dominate late completion.** Architect candidate steps5-6 cap controller waits by min(15s, remaining phase/absolute budget), isolate potentially blocking publication from supervision, and deny DB/Docker authority to the publication worker. Example: the controller times out at t=15 and a rename completes at t=16; that record cannot reopen the expired operation, dispatch CREATE/START/DROP, reset a deadline or clear quarantine. Cancellation is not proof the operation rolled back. A quarantine-record write can itself fail: the in-memory fail-closed decision must still revoke mutation authority, and absence of a quarantine file must never authorize restart. These are consequences of the accepted policy, to be demonstrated in the successor packet.

6. **Product requirements remain intact.** Contract sections3/10.2/10.3 and runtime clarification retain authoritative PostgreSQL transactions/DB-clock fencing, parent-owned DB mutation, the 300-second productive deadline, continuous 2GiB containment and both-platform qualification before AVAILABLE. Settlement of an already-issued DB transaction is distinct from permission to start a late new mutation. The temporary journal is not a replacement for product DB durability. The proposed policy neither weakens original/history preservation nor permits Linux-only admission. Windows same-cause3, historicalcleanup2, Korean follow-up and final Web/review gates remain in force.

7. **The evidence bridge is a separate mandatory gate.** Runtime17 writes /evidence while the host wrapper consumes phase/results and ownership receipts. Linux POSIX APIs alone do not prove Windows bind-mount transport semantics. Local Windows publication success alone is insufficient. Producer, consumer and acknowledgement ordering must use one qualified protocol on the exact approved transport, including collision, incomplete publication, process loss, lost acknowledgements and late completion. Unsupported transport stops before dependent DB/container mutation. Neither a host/storage move nor security/ACL change is approved here.

## API evidence limits and future gates

The Architect report cites Microsoft FlushFileBuffers, CreateFile, MoveFileExW, ReplaceFileW and cancellation documentation. This review uses those as attributed API research; it does not independently certify current API behavior or the proposed Win32 implementation. No new documentation retrieval or native example execution was needed to accept the conservative failure-domain policy: it expressly requires future feasibility and transport proof, and grants no Windows capability on the basis of API names.

Before application/runtime, require a separately claimed successor proposal binding capability, source/approval identities, bootstrap store preparation, publish/consume/receipt protocol, all wrapper/runtime call sites, helper ownership and deadline revocation. Its independent static/fake review must precede separately authorized real filesystem/process-loss evidence; the exact Linux-to-Windows bridge must then be qualified before a DB/model packet. Actual path/volume/topology/rights and backend are UNKNOWN here. The policy does not certify NTFS suitability from a C: path.

Required falsifiers include: existing target unchanged on collision; no action from partial/foreign/unacknowledged visible data; no late authorization after timeout/quarantine; no action under failed flush/unknown transport; no DB/Docker capability in the I/O helper; responsiveness of the independent controller; and separately observed cleanup or UNCONFIRMED status. Do not claim power-loss tests or guaranteed hard completion of an OS call.

No new product/user-level decision is required for this narrow policy beyond PM's explicit proposed adoption. Stronger host-crash recovery, automatic orphan deletion, infrastructure relocation or a product durability/platform waiver would be material new scope and is not approved. If PM requires those stronger guarantees, retain HOLD rather than treating this acceptance as equivalent.

## Work performed and results

- PASS static scope/activation check: read AGENTS, Reviewer prompt and activation; focused rg/Get-Content over PROJECT_STATE, TASKS, ACCEPTANCE and DECISIONS confirmed this READY task and all four AC NOT_RUN.
- PASS evidence identity: Get-FileHash over the ten named inputs above; expected Architect, lifecycle and canonical contract hashes match.
- Completed static review: Architect proposal/report/handoff, lifecycle17 final and relevant wrapper/runtime/core publication, consumer, ownership and deadline paths; runtime clarification and retained contract obligations. This is a policy disposition, not a full second lifecycle code audit.
- Target files were absent before writing. Only the two Reviewer artifacts named below were created using apply_patch, then read back and hashed.
- NOT_RUN: tests/imports, native filesystem or process-loss probes, DB, models, Docker/build/runtime, ACL/security/permission probes and product validation. No full packaging/fake rerun. No runtime PASS.

Requested highest Astra/medium; actual served model unverified. Parent performed this bounded review directly using the existing evidence; no new app task or duplicate support review was created. Branch/commit null/null. No source, tests, contract, lifecycle17, PM state or existing review artifact was edited.

Changed files: .orchestration/reports/REVIEW-OCR-HARNESS-POLICY-001-08.md and .orchestration/handoffs/REVIEW-OCR-HARNESS-POLICY-001-08.md. Next owner PM01: record this exact policy disposition, then decide adoption and separate successor design claims. Runtime and final REVIEW-OCR-001/Phase3 acceptance remain HOLD/BLOCKED as applicable.
