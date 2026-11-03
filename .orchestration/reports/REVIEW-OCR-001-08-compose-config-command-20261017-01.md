# REVIEW-OCR-001-08 — compose-config-command-20261017-01

**CHANGES_REQUESTED. Two P2 findings; exact packet NOT APPROVED_FOR_EXACT_CONFIG_ONCE yet.**

2026-10-17 Asia/Seoul, root/cwd C:/Dev/qa-visual-automation. HIGH/requested gpt-6.1-sol/high, actual unverified: async pipe/owned-process/final evidence consistency. Branch/commit null/null. New command-only review, not reopening source/ignore/pure tests. User exact config --quiet max1 approval is PM-verified and remains valid; fixes need no repeated human question. Execution still gated by corrected packet review and PM activation.

## Findings

CC-01 [P2] — Final cleanup can invalidate completion metadata without revoking success.
Source compose-config.ps196–99 assigns CONFIG_VALIDATED/EXACT_CONFIG_QUIET_EXIT0/wrapper_exit0 from monitor observations. Finally116–119 subsequently overwrites parent_exit_confirmed using WaitForExit(3000), and its handled exception branch sets that field false. There is no final success check before serialization125. Source trace: monitor sees exit0+bothEOF -> provisional success -> cleanup wait/exit-metadata operation throws -> catch119 stores false -> receipt/chat still CONFIG_VALIDATED/wrapper0 alongside parent_exit_confirmed=false and cached exit_code0. This violates the packet's stated final success condition on its own handled error path. It does not require another invocation, changed input, descendant proof or broader Q0 policy.

This is static exception-path analysis, not a claim that a particular Windows wait failure was dynamically reproduced. In particular, a normal second wait on an already exited process should succeed; the finding concerns the explicitly handled cleanup-error path, not an invented ordinary timeout after a known exit. At minimum, final cleanup error must downgrade any provisional success; preferably decide success once after final cleanup from authoritative flags, native code, completed drains and no failure/timeout/overflow. Keep prior STOPs stopped. Protect finalization/disposal errors with the same sanitized error handling so final evidence cannot silently bypass the success predicate. No new runtime framework or stronger descendant guarantee required.

CC-02 [P2] — Known partial claim creation is reported as no claim.
Open(CreateNew)48 creates the persistent file before Write51/Flush52/Dispose54; $claimed and result.claim_created are assigned only55–56. If creation succeeds but disk write/durable flush/disposal fails, the existing catch sees $claimed=false and leaves STOP_NO_START/claim_created=false; receipt branch126 is skipped. The marker may be empty/partial but persists and blocks all later attempts. This is a concrete file-I/O failure ordering (e.g. successful empty creation followed by disk-full write failure), not a concurrent-deletion attack.

At-most-one-start remains protected by persistent CreateNew and precheck; no second child launch is alleged. The defect is misleading consumption/artifact bookkeeping and lost claimed-attempt evidence. Set the known-created/consumed flag immediately after successful Open, before any fallible write/flush/dispose, then retain STOP/no-reset on failure and attempt sanitized receipt handling when possible. A later evidence-write failure may still produce the existing chat STOP4. Do not delete/reset or rerun the claim. Failures before Open returns may remain explicitly uncertain; this finding does not demand an atomic filesystem guarantee.

Owner should correct only these local control-flow/bookkeeping issues and resubmit new script/pair pins; no actual/surrogate invocation is required by this review, and no new human approval question.

## Scope checks and accepted limitations

Fixed script43–44 argv is exactly compose + explicit standalone project-directory/env-file/project-name/file + config --quiet; fixed docker.exe6 and root cwd38, UseShellExecute=false/CreateNoWindow=true/redirected streams. Input hashes checked26–35 before marker or start. CLI path/hash originally resolved by Owner, not independently probed/launched here. Preflight checks are not locks; immediate file reparse checks do not establish whole-ancestor/atomic runtime identity. These limits are already disclosed, not new blockers.

Child Environment47 replaces only QA_ISOLATED_DB_PASSWORD with synthetic-config-validation-only. Parent process variable is not explicitly inspected/modified, so no presence/value restoration is necessary. Other child environment and Docker plugin config/selection remain inherited and UNKNOWN. Explicit file/project/env-file argv bounds intended Compose selection, not a credential sandbox or plugin qualification. No requirement to inventory plugins, scrub all environment, change Docker settings or prove resource-free operation is added.

CreateNew claim48 before sole Start61 prevents an ordinary duplicate run; existing claim/receipt24–25 stop. Start attempt flag59 is set before Start, started62 only after return true. Start exceptions can therefore leave start_attempts1/startedfalse: correctly not proof no OS child was created. No safe ownership is inferred from a process name; no global scan/kill/retry demanded. Claim is never removed.

Two512-char async readers65–83 drain both pipes; returned raw contents cleared/discarded, counts saturate4097; >4096/stream sets STOP.30s monitor/deadline91 with10ms polling; finally requests at most one Kill114 on owned live parent then one3000ms wait. No tree/global kill. On timeout/overflow/read fault, pending reads may remain and reader/process disposal is not proof of successful drain or descendant termination; those existing STOP/UNKNOWN outcomes must stay stopped. Normal EOF success has completed reads. No surrogate pipe/runtime test was performed, and no hard total wall-clock guarantee is inferred from this policy.

Result has bounded allowlisted scalar metadata, suppressed raw output/exceptions/env, descendant_termination UNKNOWN. Receipt CreateNew128 with sanitized payload, write-error chat STOP4/no reset135–138. Partial receipt/failed persistence is already an evidence-write failure, not authority to rerun. CC-01/02 concern final metadata consistency, not new fullQ0 containment or atomic evidence policy.

## Actual review evidence

b094e0 exit0 root/liveAGENTS/08/review handoff whole-read;911ea3 exit0 Owner pair/PM preparation whole-read;0fa1fc exit0 full numbered143-line script/nextdecision/template/four compact shared lanes. All lanes agree COMMAND_REVIEW_READY_EXECUTION_GATED/actualruns0/execution_authorizedfalse/reviewREADY/HIGH, with exact max1 human approval and livefalse. Owner static Parser.ParseFile3eda04 zero-errors is Owner-attributed grammar evidence, not runtime handling validation; reviewer did not parse/execute the script.

0c9955 exit0 independently matches submitted3 pins to PM and compose/env2 pins, plus six authority/policy inputs=11 exact named bindings below. Regular files/full ancestors nonreparse, strictUTF8/two identical reads. Claim and receipt absent at this audit, own outputs absent before writing. No broad enumeration or external executable/host probe. Review observations are source-based, not dynamic reproduction.

Reviewer actual/surrogate CLI/script/child/start/marker creation/reset/DBDocker/Python/host/native/process/install/security/ACL/delete/Git/build/push/deploy/tests0/NOT_RUN. Only own new report/handoff written, no source/shared edits. Other source/ignore/pure-test acceptances and history/grants/fullQ0NO_GO/Phase3IN_PROGRESS/product12ACNOT_RUN/live0 unchanged.

Next owner PM -> existing03 narrowly correct CC-01/02 -> independent focused resubmission -> PM exact activation only after approval. User authorization retained, execution gate not lifted here. No ACK/newchat/support/automatic CLI execution. Final ownpair readback/seal/input stability and delivery recorded by actual subsequent tools, not prospective PASS/self-reference.

## Exact inputs

Relative to C:/Dev/qa-visual-automation. Eleven unique files; mutable shared projections observed separately.

| Path | Bytes | SHA256 |
| --- | ---: | --- |
| .orchestration/reports/BACKEND-OCR-001-03-compose-config-20261017-01/compose-config.ps1 | 7278 | adc000bd445427c4cac4ccc291e7655b3c3f0d245504ec85b957fcee6b56511c |
| .orchestration/reports/BACKEND-OCR-001-03-compose-config-20261017-01.md | 6056 | c8a80dfb8059f159efa181bdf18ac8f4d5462e382ae1fb0cda36569b95a3f39e |
| .orchestration/handoffs/BACKEND-OCR-001-03-compose-config-20261017-01.md | 1874 | a1d485931bd500e2d40282283e0e4083a4a661a5b9a7dfc6c71618865567836d |
| backend/dev/isolated-db/compose.json | 881 | 540f19115b88a7c8cddf61a0482130bc291cdc2e21e4af1163cf26cc6e2e4ae7 |
| backend/dev/isolated-db/compose-inputs.env.example | 114 | 468829a9d28f234b97ecccd4e68a52dfa6fa0a557223a5861ec4f31685fbc87b |
| AGENTS.md | 15721 | 99145b016db5b87c3f37bddd9bda2d8118d57ec0a626b433773bc4b4c38e89be |
| docs/prompts/08_reviewer.md | 2740 | 28384182d4a24d51f09bc4b62809bdfae68889e9efd21c72b520abd72caab951 |
| .orchestration/handoffs/TEMPLATE.md | 261 | c96c6986488e95cc0ef5042fdaa6f6568cfa37fafce4bc2de75ad595876d3b8f |
| .orchestration/handoffs/PM-compose-config-command-review-20261017-01.md | 2254 | 4c2e2591407d5eb98398bf53247c74751ac83dc79601d6bcee5a87d0c54623f3 |
| .orchestration/handoffs/PM-compose-config-preparation-20261017-01.md | 2797 | a2bad7cf05ae0a4f19b75c49b4a975370e3d910e303e3627346bb0af673255d4 |
| .orchestration/handoffs/PM-isolated-compose-config-next-decision-20261017-01.md | 3673 | 7cebb4fadca485b8271884e1d62bc51e116828b91b28e779ff5093ad8da60e06 |
