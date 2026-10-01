# PM01 blocked Stage B intake, existing pin selection and copy-plan activation

2026-09-30 KST. Root C:/Dev/qa-visual-automation. This is entry-remediation planning, not a retry of compiler/copy execution or a permission workaround. No permission failure occurred in04's completed preflight.

## Verified blocked submission

PM read report/handoff and matched:
- `.orchestration/reports/PROOF-DESKTOP-EXPORT-001-04.md`: fcb16ef81fad2c8a2271b1b570573cf7e24d6acc81e904e13b07761953672cf7.
- `.orchestration/handoffs/PROOF-DESKTOP-EXPORT-001-04.md`: 8c57a0a3d8dbe5f332d9fedb94ab16d63d8212ca2bb168f2a62e213d27f5b881.
- Evidence manifest05acfa50337bd1e2ecb2f126104b438cb310704fe2edd7c0609e7cc83be8acb2; PM independently asserted all11 named entries' size/hash and in-directory resolved paths.
- Existing04 turn01a0f298-f182-7d83-9fd7-ff99d9351337 COMPLETED/no error. Filesystem preflight exit0; copy/typecheck/export NOT_RUN. Neither task DONE nor export PASS. Source27/33-file preservation is owner-scoped evidence, not a full dependency graph audit.

Installed junction/regular hardlink layout and npm-lock mismatch are distinct entry issues, not model inadequacy or proof that physical byte copying is impossible. Keep original report,marker and all evidence unchanged.

## Existing proof-only dependency pin selected

PM read the already existing `frontend/node_modules/.pnpm/lock.yaml`, SHA256 `3ead58a377d1728351dc23bde6bcc6c64c666de020cf213c69c2ec08b2701d18`, lockfileVersion9.0, importer`.`. Its six exact installed entries match04 evidence: Next16.3.6,React/DOM19.3.0,TypeScript5.9.3,jsdom30.1.1,Vitest5.0.1 (peer qualifiers remain part of identity). Existing `.modules.yaml` SHA256 `41f81f64cf5dc35d28f28f9f126a0afce116bb357e4a5756192107c3f3ee6653`, pnpm@11.25.0, virtualStoreDir exactly C:/Dev/qa-visual-automation/frontend/node_modules/.pnpm.

For THIS local exploratory proof only, this existing virtual-store lock plus exact resolved/content manifest is authoritative. Do not claim it matches `frontend/package-lock.json`, alter that file/package.json, run pnpm/npm installation/lock regeneration, or adopt this as release/product dependency policy. The repository npm-lock mismatch remains a distinct unresolved product/release reproducibility issue. A build under this snapshot must explicitly report that limitation. Matching top-level versions is not complete closure/provenance/isolation evidence; full source/file identity and Node resolution preservation remain gates.

## PLAN-DESKTOP-DEPENDENCY-COPY-001 /04

Goal: propose one concrete deterministic physical materialization and verification algorithm for the already present build/typecheck dependency closure without links,hardlinks,shared writes,version/peer-resolution substitution,network or installs. Original frontend/virtual store remain read-only.

Entry/scope:
- Existing accepted desktop design and pinned blocked preflight plus proof-only lock disposition above.
- Allowed source reads: exact UI/tool entries and reachable package/link/file metadata inside `frontend/node_modules` with resolved targets constrained to the pinned in-repository virtual store. Link inspection/realpath validation is allowed solely to account for graph edges; not generic recursive link-following into other caches,global stores,profiles,secrets or unknown roots.
- No copy or compiler in this activation. No materialization,link/hardlink creation,package resolution mutation,temporary lock/config change,download/install/runtime module imports,package scripts,build or test. A read-only filesystem graph collector may execute only its own static file/JSON inspection;do not import/evaluate dependency code.
- Own NEW `.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04.md`, paired `.orchestration/handoffs/PLAN-DESKTOP-DEPENDENCY-COPY-001-04.md`, and own evidence directory of that ID. Preserve previous blocked-proof evidence/marker. No original or PM state edits.

Required reviewable output:
1. Rooted finite node/edge inventory with exact package version/peer context,selected build/typecheck closure and reasons for roots/optional/native/type packages;source lock/metadata/content identities. Resolve every included reparse/link edge inside approved bounds or fail closed. Account for `.bin` wrappers and native SWC assets;do not assume copying six packages captures the closure.
2. One concrete destination mapping and resolution-preservation rule. Explain duplicate versions,peer contexts,transitive links/cycles and package-relative Node resolution. No implicit hoist/flatten or alternate version;cycle detection must terminate and any unsupported graph becomes explicit blocker. Do not hide an unresolved cycle behind repeated recursive copies. If a valid link-free projection cannot be established,return NO-GO with exact minimal unmet requirement;no install or link-based fallback.
3. Copy algorithm reads regular file bytes and creates new destination files,never source inode links;hardlinked source bytes may be read. Check source target/path/reparse and destinations before each operation;before/after content identity catches mutation. Source ACL/link counts unchanged;destination nlink=1,different file identity,no reparse or external reference,all generated/copy/write paths owned by unique disposable root. Prevent race/path escape and overwriting existing roots without changing host security settings.
4. Closed manifest/verifier design covering every copied file/edge,source/destination digest/size,exclusions,byte-copy identity separation,missing/dangling/cyclic/escaping edge disposition,ordinary/native resolution predictions and all executable tools/payload paths confined to destination. Nothing executes from shared source after copy. No dependency self-download or new package versions.
5. Finite resource/time/bytes/file/depth limits and partial/failure checkpoint handling;no destructive cleanup of source/userdata,no infinite scan/copy retry. Include exact proposed later copy/typecheck/export commands,environment and invariants,marked NOT_RUN. Copied npm lock remains an explicitly non-authoritative historical input;selected snapshot manifest accompanies proof.

Difficulty high,gpt-6.1-sol/high,actual unverified. Reassessed upward from config-only medium proof because peer/cycle/resolution preservation and complete filesystem isolation are uncertain;this is not an environment-error=model-failure claim. Parent owns final algorithm;use own appropriate agents for disjoint bounded graph/peer inventory vs adversarial path/identity-verifier analysis under AGENTS. No duplicate collector runs,new user-owned app chat or another role's agent takeover. Resume without model override cannot attest new model routing.

Completion: saved complete plan/exact source graph/identity evidence,concrete GO/NO-GO/UNKNOWN and remaining gates,actual static commands/results versus proposed NOT_RUN,hashes sent to PM. `REVIEW-DESKTOP-DEPENDENCY-COPY-001` existing08 remains BLOCKED until exact plan and PM activation. Independent review validates plan only;PM still must explicitly activate materialization after acceptance. PROOF-DESKTOP-EXPORT-001 remains BLOCKED;full static-export review has no entry yet. No early proof/AC acceptance.

All account/security/ACL/CI/Git/data reset/delete/restore/push/deploy and package/runtime/native/service operations remain outside this plan. All desktop/P3 AC NOT_RUN,Phase3 IN_PROGRESS,prior Phase1/2 and accepted001/002 intact. Next:04 plan ->PM pins ->08 independent copy-plan review ->PM concrete copy/build activation or record blocker without repeated attempt.
