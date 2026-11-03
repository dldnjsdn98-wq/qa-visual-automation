# BACKEND-OCR-001: APL-01 correction

PM adopts REVIEW-OCR-001 rev02 CHANGES_REQUESTED/APL-01[P1]. Current root: C:/Dev/qa-visual-automation. Existing03 owns correction; existing08 owns subsequent independent delta review. No new chat/task or duplicate assignment.

Review report SHA256: 759b766892ef053c782ea35436e060e2a0b6d2dd01d469651161808c43aa8d7e. Review handoff SHA256: 3e0df07ce2f5dcd9f26b8c115742f5878206a7925eccf9f870d300eb92b7d6e6. PM verified both against saved files. Static mismatch: verify.sql requires plpgsql for all eight functions, whereas immutable migration0004 declares phase3_round_half_even_6(numeric) LANGUAGE SQL. This is not an observed database/rollback failure.

## Assignment and completion

- Owner03, difficulty high: incorrect DDL verification blocks correct migration and affects recovery assurance. Request gpt-6.1-sol/high; actual unverified. PM request remains gpt-6-astra/medium, actual unverified.
- Read live AGENTS, role prompt and full review pair first. Confirm current working directory; use the current repository safely if thread metadata differs.
- Own only schema-apply preparation files and own evidence/report/handoff. PM alone updates shared orchestration state. Preserve rev02 source/pins as historical evidence before changing owned artifacts; do not overwrite other roles' reports.
- Bind expected function language per exact identity: sql for numeric rounding, plpgsql for the other seven. Preserve exact eight signatures, return types, function kind and namespace checks. Do not weaken/remove the language check.
- Add focused pure regression against original migration declarations, accepting the correct mapping and rejecting wrong-language cases. Original0001-0004 are immutable; no0005. Preserve prior282/290 results and snapshots as historical runs.
- Genuine corrected source revision permits necessary one, maximum two related pure checks per fixed revision/purpose. Do not rerun unchanged rev02. Record exact command/environment/source hashes/count/result and NOT_RUN boundaries. Prefer a disjoint read-only helper for counterexample coverage if useful; use gpt-6.1-sol by difficulty, no duplicate scope, no delegated formal approval.
- Update owned documentation and pins; submit corrected pair, hashes, focused test evidence, and explicit remaining limits. Then PM routes changed delta to existing08. Delivery is not execution/completion/acceptance.

## Gates and preservation

Runtime/DDL activation remains false, actual schema-apply runs zero. No database connection/query, credential read/hash/decrypt, Docker, migration, commit, rollback, cache cleanup, API/OCR or other live action is authorized by this correction. Corrected independent approval must precede a separate PM exact activation. Preserve prior consumed claims and observations; baseline_verified=false and system_integrity=UNVERIFIED remain scoped limitations.

No commit/push/deploy, existing DB reset, user-data deletion, installation, security/ACL/account changes, blocked retry/workaround or new chats. No deletion needed; if necessary later, only exact in-project approved scope to recycle bin, outside requires explicit approval. Phase1/2 accepted; Phase3 remains in progress, not fullQ0/product acceptance.
