# PM01 successor design activation / 2026-09-27

Root: C:/Dev/qa-visual-automation. Read AGENTS.md and docs/prompts/03_backend.md. Confirm safe working directory before work if the task UI shows a different root.

Task BACKEND-OCR-001, owner03: publication_adapter_design18 preparation READY only; parent runtime task remains BLOCKED. PM explicitly adopts the exact independently accepted temporary policy for prospective design/review only:

> This temporary one-run qualification supervisor supports interruption of a participating process while the approved host OS, filesystem and evidence transport remain operating. Before any new external mutation, it must obtain a complete, exact-nonce external intent record with successful file-flush/publication and consumer validation under the qualified transport. Collision, incomplete data, failed flush, missing acknowledgement or uncertain operation forbids dependent mutation and yields quarantine. Host crash, reboot, power loss and storage/transport failure are outside its demonstrated recovery guarantee: no automatic run resumption, replay or deletion; retained records alone do not authorize cleanup without fresh exact ownership. Product PostgreSQL durability and worker-lease obligations are unchanged.

Evidence: REVIEW-OCR-HARNESS-POLICY-001-08 report SHA256 f9b0e8a9629eb527e0f546796ed707f3954c3574f47936570ac1c85f2a6649c1; paired handoff e411b9c891b5ea8e1ff3bc2d4273d5271e5236fd16221d2b8e3741430ae385d6. Policy task DONE/ACCEPTED. Lifecycle17 final manifest e172d7a8b17d56fbef3f0fe6ca318d5e8a19c4266ce602510c9995893ccdd92a remains immutable and UNAPPLIED.

## Goal, ownership and dependencies

Produce minimal UNAPPLIED version18 adapter and producer/consumer receipt proposal addressing the accepted policy. Sole03 writes own new .orchestration/reports/BACKEND-OCR-001-*-18.* and paired own handoff. Declare exact eventual adapter-module path, wrapper/runtime publication call sites and minimal core capability/schema claims before drafting; product paths are future claims, not write permission. Preserve existing opt-in conftest DB ownership/lifecycle17 semantics and resource/deadline obligations. No broad rewrite or edits to17, product source, PM state, canonical contract or other roles' evidence.

Dependencies met for design: Architect feasibility and independent policy ACCEPTED plus explicit PM adoption. Source application, build and runtime remain HOLD; no inference that adapter/transport has been qualified.

## Required design and validation proposal

- Explicit PROCESS_INTERRUPTION capability; stronger crash-durability capability fails closed. Do not replace sync_directory with a no-op or infer filesystem capabilities from drive letters.
- Supported API design for no-overwrite publication, file flush, typed uncertain outcomes and bounded controller waits. Isolate potentially blocking I/O in a helper with no DB/Docker authority; OS cancellation is not rollback or hard completion proof.
- Complete Windows/Linux producer-consumer receipt protocol on the exact intended evidence bridge, including bootstrap store preparation and barriers. Bind exact bytes/digest/run/operation/sequence/publication completion and live-controller authorization. Explain the initial trust/barrier without circular receipt proof. Unknown transport/volume/rights/backend inputs stay null.
- Timeout/quarantine revocation dominates late publication/receipt; no resurrection or fresh mutation. Quarantine write can fail, but controller revocation persists for the running controller. Sole-supervisor loss cannot guarantee deadline cleanup. No automatic resume/replay/delete on host or transport failure.
- Exact server/name/OID/owner/nonce, exclusive-server lease, stopped writers and fresh ownership checks remain mandatory. Intent/name/prefix/nonce alone grants no deletion authority. Lost replies never establish absence or rollback.
- Author pure-fake test cases for collisions preserving prior target; partial/foreign/unacknowledged data; failed flush; lost acknowledgement; timeout/late receipt; helper capability isolation; unknown transport; controller responsiveness and UNCONFIRMED cleanup. Static review only in this activation: submit exact safe fake-run command/import boundary for separate activation. Do not execute tests or repeat saved42/capture14.

## Existing subagent allocation

Reuse existing03 subagents, with non-overlapping artifacts and sequential handoffs where dependencies exist. Do not create a user-owned app task or duplicate running assignments. Confirm availability; if an old agent is unavailable, report it and handle its bounded slice in parent rather than bypassing blocked actions.

- Design/lifecycle: Galileo, highest gpt-6-astra / medium; cross-OS uncertain publication and mutation authority carry high failure impact.
- Fake-test design: Fermat or Descartes, high gpt-5.6-sol / high; adversarial ordering and recovery cases. Parallel with interface design only against explicit draft interfaces.
- Independent static review: Mill, high gpt-5.6-sol / high; review final exact adapter/call sites/receipt/fake design after author submission, do not self-approve author changes.
- Packaging/hash inventory: Boole, low gpt-5.6-terra / high; bounded deterministic evidence work after sources stabilize.

Record requested model separately from actual served model; actual remains unverified without evidence. Reassess difficulty on material contract/data risk or repeated logic failure; permission/environment denial is a separate blocker.

## Completion and retained gates

Deliver exact prospective sources, application map, policy/capability and call-site traceability, fake-case matrix with unexecuted command/environment, independent static disposition, final hash manifest, known/unknown inputs and next smallest qualification gate. Separate authored/static PASS from tests NOT_RUN and runtime NOT_RUN. PM will verify saved packet before further activation.

No actual filesystem/process-kill qualification, ACL/security change/probe/retry/escalation, new host, DB/model/Docker/build or product application. Existing Windows same-cause3 and historicalcleanup2 pause retained. Product PostgreSQL/worker lease/300s/2GiB, both-OS-before-AVAILABLE, originals and multilingual history unchanged. Frontend04 live verification and REVIEW-OCR-001 remain BLOCKED; AC-P3-01..04 NOT_RUN. No commit/push. Branch/commit null/null.
