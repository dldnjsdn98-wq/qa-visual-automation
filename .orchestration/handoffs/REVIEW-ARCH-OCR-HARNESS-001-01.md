# PM01 / independent concrete harness design review

Date 2026-09-28. Task REVIEW-ARCH-OCR-HARNESS-001, existing Reviewer08 chat titled 리뷰. Root C:/Dev/qa-visual-automation. Your UI may still show New project 2; first confirm the current repository is safely readable/writable for your own review artifacts. Read AGENTS.md and docs/prompts/08_reviewer.md. No source writes or environment probes.

## Exact submission and authority

ARCH-OCR-HARNESS-001 is READY_FOR_REVIEW. Review report .orchestration/reports/ARCH-OCR-publication-execution-02.md SHA256 cdd69bdb05767ab95714fff70cab8c042a2cd9f3eca508dac5e8a2e6c5b80636, paired handoff9981407b2bc2f18f1321fbab95e85ab51c53a23902a94bb0a8eb972d42d2af34. PM rechecked both exact saved hashes. Design18/fake19 are earlier scoped static/pure-policy evidence, never implementation qualification. Review this concrete proposal and existing compatible references only; no repeat broad historical audit.

This is independent design review ONLY. The proposed host-local qualification PostgreSQL administrative connection/lease and fixed container migration-child topology amendment is NOT adopted. No security provisioning is authorized. Canonical ARCH-OCR-001 remains DONE; final REVIEW-OCR-001 remains BLOCKED. Assess whether this bounded harness amendment is within accepted product/policy scope, what explicit PM or user decision it needs, and whether its implementation can proceed without currently forbidden account/security changes. Do not self-authorize environment changes.

## Review questions and completion

Return ACCEPTED for exact design-only scope or CHANGES_REQUESTED with concrete evidence/counterexamples. Independently evaluate:
- Remote cached-grant counterexample and whether host-local admission/revocation truly resolves it. Lock-held Popen/pq send must not silently defeat bounded controller responsiveness/deadlines. Clearly separate admitted in-flight effects from forbidden later sends.
- Administrative credential/lease relocation, application SQL still in Linux, migration-child 2GiB/300s containment and stopped-writer accounting. Confirm no hidden product-contract change or unwarranted ownership/deletion authority.
- mTLS trust/identity/bootstrap ordering, private channel/child proxy injection, bounded message/schema/role/queue/timers, lost replies/late outcomes. No strings pretending to be qualification certificates or self-attesting bootstrap.
- Concrete AppContainer/Landlock/seccomp helper feasibility and supported API basis; explicit handle/FD/key/environment exposure, confinement gaps and launch prerequisites. Distinguish unimplemented code from missing environment/security authorization and measured qualification.
- Prospective file claims, size of minimum implementation, complexity escalation and staged falsifiers. Identify any unnecessary expansion or smaller valid implementation within the same guarantees. Do not approve vague missing adapters as completed code.
- Retain uncertain cleanup, original/history preservation, bothOS, Windows3/cleanup2 pauses and all AC NOT_RUN. Host-loss recovery remains outside demonstrated guarantee.

Write only new own .orchestration/reports/REVIEW-ARCH-OCR-HARNESS-001-08.md and paired handoff, with exact reviewed identities, findings, actual commands/NOT_RUN and next owner. No edits to Architect/Backend/PM artifacts. Highest gpt-6-astra/medium requested due concurrency, security-boundary and topology impact; actual model unverified unless attested. Reuse suitable existing reviewer support only with non-overlapping scope; do not take Backend agents or create app tasks. Direct bounded parent review is acceptable when no existing support is available.

## Preservation and blocked-tool boundary

Architect attempted full17/18/19 preservation checker; PowerShell constrained-language rejected result-object serialization. Current full inventory is UNCONFIRMED. Prior PM matches remain historical timestamped evidence, not a new complete preservation proof. Do NOT rerun that checker, change language mode, escalate, switch runtimes/writers or otherwise bypass the restriction. This activation permits independent static design review and ordinary exact-file reads/hashes, not reconstruction of the blocked full inventory. State preservation limitation explicitly; if it prevents acceptance, return a concrete blocked/required-change finding. No source/implementation activation may follow without resolving required gates legitimately.

No tests/candidate imports/native filesystem/process-loss/DB/model/Docker/build/security/ACL/probes/denied retries, commit or push. No provisioned certs/AppContainer grants/firewall/DB-role changes. Branch/commit null/null. Design ACCEPTED would still require separate PM adoption/file claims and later validation gates; it never means runtime READY or Phase3 ACCEPTED.
