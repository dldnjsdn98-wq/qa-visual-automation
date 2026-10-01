# PM01 narrow desktop response-budget rework

2026-09-30 KST. Root C:/Dev/qa-visual-automation. Reuse ARCH-DESKTOP-CONTRACT-001 / Architect02 and its existing chat. No new app chat, implementation or later-phase activation.

## Evidence and execution distinction

Saved Reviewer08 report `.orchestration/reports/REVIEW-DESKTOP-CONTRACT-001-08.md` SHA256 `d64642a7b9009fa8d018226a9894414953b54cd9d5bc51b5ee4d2a73cf7cc78f` and handoff `.orchestration/handoffs/REVIEW-DESKTOP-CONTRACT-001-08.md` SHA256 `c44776e5a96e453c207d6b3c9d5b0ab262a2ec9b5dbeeee4890a5f437ff99cf2` matched named PM read-only checks. Both are complete saved CHANGES_REQUESTED documents. The reviewer turn01a0ed6b-74e4-7771-b64c-2c8d334b6c82 nevertheless failed with usage-limit; no completed-turn acceptance or successful report delivery is inferred. Preserve both facts. Previous planning acceptance and Phase1/2 acceptance retained. Phase3 IN_PROGRESS; all desktop/P3 AC NOT_RUN.

Open finding R08-DESKTOP-CONTRACT-001 P2: expected.get and screenshots.expected are existing non-paginated JSON collections. The current8MiB paginated ceiling and32-control count do not specify byte/decoded/copy budgets for them.1000 valid mappings times10000 valid characters can exceed8MiB; Unicode/escaping and concurrent buffers increase the bound. This is static reasoning, not a measured crash or load-test result.

## Architect assignment

- Goal: close this single normative resource/compatibility finding without redesigning reviewed authority/auth/update/rollback boundaries.
- Owner:02; coordinate existing03 schema/API and04 bridge sources. They retain their artifacts and may provide bounded read-only feedback. No new mandatory impact task or duplicate inventory.
- Own new files: `docs/architecture/desktop-local-contract-r2.md` and `.orchestration/handoffs/ARCH-DESKTOP-CONTRACT-001-02-r2.md`. Preserve original d5118ef7 contract and0b5583ce handoff for reviewed history; r2 must be a complete integrated contract with a focused delta.
- Dependency: PM disposition of saved review finding and previous exact four owner inputs plus04 addendum; no runtime gate satisfied by this assignment.
- Required closure: explicit result/error limits for every action class; received/decompressed-byte limits enforced before unbounded parsing/IPC copies; aggregate large-JSON concurrency/admission/buffer limits, decoded/copy accounting and cancellation/release; one concrete compatible bounded access path for maximum valid expected collections. Do not invent existing pagination, reduce domain/Unicode limits, truncate or silently reject maximum valid collections. Specify exact engineering ceilings/algorithm and their rationale, or clearly block an unresolved prerequisite rather than leave multiple normative interpretations.
- If chosen adapter requires future Backend/API/bridge changes, specify exact later owner claims and preserved observable behavior. Only the contract is edited now.
- Completion: complete r2 and paired handoff, pins to reviewed package and unchanged owner evidence, stable finding response, source/schema arithmetic for ASCII/supplementary Unicode/JSON escapes1000x10000 and envelope overhead, resource lifetimes and safe cancellation/partial/error cases. Include proposed synthetic falsifiers for both actions, maximum valid collections, concurrent requests, decompression/over-limit/truncation and budget release. Commands/environment/results versus NOT_RUN explicit.
- Verification now: scoped source/schema reads, static arithmetic and document integrity only. No product tests/imports/build/export/native/service/dependency execution.
- Difficulty: high, since large-response compatibility, Unicode bound and allocation/cancellation accounting interact; this is narrower than the previous highest-risk lifecycle integration. Requested gpt-6.1-sol/high; actual unverified. Parent may reuse own available agents with disjoint medium schema/arithmetic and high adversarial budget slices under the new model policy; no owner work duplication. Existing agent model settings must not be presumed updated if the resume API has no override.

## Model rule and gates

New policy: highest gpt-6.1-sol/xhigh, high/high, medium/medium, low/low (user light). Prior requested/actual records stay historical. Requested task model is not served-model attestation.08 scoped re-review is a prospective high/high assignment only after exact corrected package and PM activation. Usage-limit is an execution/service failure; do not repeatedly invoke08 now or substitute an owner/subagent verdict for independence. If one later authorized resume encounters the same limit, record and hold without repeat or bypass.

No source changes, install/download payloads, runtime, security/ACL/account changes, data deletion/reset/restore, commit/push/deploy. Old core20/harness/native holds and all existing file ownership retained. PM edits state only. Next:02 r2 saved ->PM exact package check ->existing08 scoped reconsideration ->explicit design disposition and later bounded implementation claims.
