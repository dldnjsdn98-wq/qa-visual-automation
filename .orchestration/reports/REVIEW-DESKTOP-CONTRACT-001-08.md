# REVIEW-DESKTOP-CONTRACT-001 / Reviewer08

2026-09-29. **CHANGES_REQUESTED — exact concrete design scope only.** One P2 normative IPC resource/compatibility gap requires correction. No product/runtime acceptance is implied. Previous REVIEW-ARCH-DESKTOP-001 planning-only ACCEPTED remains unchanged. Phase1/2 acceptance retained; Phase3 IN_PROGRESS; implementation HOLD; AC-DESKTOP-01..08 and AC-P3-01..04 NOT_RUN.

Root: C:/Dev/qa-visual-automation, confirmed by Get-Location. Activation .orchestration/handoffs/REVIEW-DESKTOP-CONTRACT-001-01.md SHA256 00215267d0714d1efbf4c5dd597c6424ee2240385393fdac9aef0a3010a1e9a1. Requested highest gpt-6-astra/medium; actual model/reasoning unverified. Branch/commit null/null.

## Exact reviewed package

Seven named SHA256 identities independently matched at entry and again before final save. Parent read the complete 251-line integrated contract in numbered slices, architect handoff, relevant final owner sections and explicit04 addendum; reused support examined disjoint owner details. Truncated combined command output was followed by focused reads for the affected backend contract and finding sources. No later author bytes silently substituted.

| Repository-relative input | SHA256 |
|---|---|
| docs/architecture/desktop-local-contract.md | d5118ef730d98663db8d72e804dcee5f4e62cc9577410ea6e25536c55cbf853b |
| .orchestration/handoffs/ARCH-DESKTOP-CONTRACT-001-02.md | 0b5583cee624bdfb21f0422ad6e397d382789d351958fa0920e05ca35843c05e |
| .orchestration/reports/CONTRACT-DESKTOP-LOCAL-001-03.md | 9a81fe32cc6592eabd16618620f9ac9f0a73c5aabc6712f7f176bdedcaa91972 |
| .orchestration/reports/FEAS-DESKTOP-SHELL-001-04.md | 8489f1f5ef182bb160e735c135448397f9482a16854064a1e1f9edad4018b312 |
| .orchestration/reports/FEAS-DESKTOP-OCR-PACKAGE-001-05.md | 15efba036c120858df66ab0b402126e6ce8c835ca7a46d74bc369c9137a30d80 |
| .orchestration/reports/CONTRACT-DESKTOP-QUEUE-001-06.md | 166a5c9c4e3c152136c910da8652e07f98f628f5415a14f988616192eb927025 |
| .orchestration/reports/IMPACT-DESKTOP-UI-001-04-github-oss-addendum.md | d5a45731b9980bd89b23a794f2949e1755e514af6f0ba5d5a6539f466cdd96a7 |

AGENTS/reviewer instructions, adoption boundary and current relevant PROJECT_STATE/TASKS/ACCEPTANCE/DECISIONS entries were read. Windows-first independent-PC local scope and version-file+matching-tag interaction are now adopted inputs, not still-open remote/shared MVP choices. Electron/React remains conditional feasibility baseline; literal release, platform and security choices are not inferred.

## R08-DESKTOP-CONTRACT-001 — P2: close non-paginated JSON response budgets without losing valid expected collections

**Disposition: CHANGES_REQUESTED.** Location: desktop-local-contract.md lines 62, 94–106, specifically the response rule at line106. Related acceptance: AC-DESKTOP-01 (usable installed UI); typed IPC/resource contract underlying the other desktop work. This is a missing normative boundary in the concrete contract, not a demand to execute a future test now.

The finite registry exposes expected.get and screenshots.expected. The only explicit domain JSON response ceiling is 8MiB **per paginated response**. These two existing routes are not paginated. The one-active-stream rule covers binary content/upload streams, not these JSON results; 32 pending controls is a request-count cap, not a budget for received/decoded/IPC-copied JSON. The mapping.set 256KiB request exception correctly handles 1000 IDs but does not bound their resolved translation responses.

Parent independently checked the support finding against the actual source:

- frontend/lib/api.ts:83 and :86 return ExpectedStrings without page arguments; types.ts:23 exposes the complete items collection.
- backend/app/api/v1/situations.py:22 accepts only build_id/locale_id for expected-strings; backend/app/api/v1/screenshots.py:84 accepts no query fields. Adding limit/offset to these routes is not an existing option.
- backend/app/services/expected_strings.py:41–45 selects the full mapping, materializes all items and returns the collection; there is no LIMIT/OFFSET.
- backend/app/schemas/strings.py:38 permits 1000 mapped IDs; common.py:12 permits 10000 characters per translation. Unicode validation rejects NUL/surrogates, not legitimate supplementary scalars.

**Concrete static failure trace (not an executed load test):** populate 1000 valid mappings and individually valid 10000-character translations; each creation can fit the ordinary request budget. Even ASCII text alone totals 10,000,000 bytes, exceeding 8MiB. Valid supplementary Unicode scalars yield approximately 40,000,000 UTF-8 text bytes before JSON overhead. Invoke either allowed expected action repeatedly within the 32 pending-control cap. The contract supplies no explicit total buffering/decoding/copy bound for these non-paginated responses; 32 such encoded bodies alone could total about 1.28GB before parser/IPC copies. This is a permitted workload/resource-risk estimate, not a measured crash, exact peak-memory prediction or a claim that every request completes simultaneously.

There are two incompatible interpretations an implementer could select: exempt these actions and buffer large results without the stated response protection, or silently generalize 8MiB to all responses and make valid existing collections inaccessible. The latter also conflicts with line106's requirement that maximum accepted text/mapping/result sizes remain usable. Silent truncation is explicitly disallowed and is not a solution.

**Minimum closure required from02 with03/04 coordination:**

1. Specify response limits for every action/result class, including non-paginated expected collections and error bodies; enforce received/decompressed byte bounds while reading, before unbounded parse/IPC allocation, with explicit safe failure/cancellation.
2. Add an aggregate in-flight/buffer budget and concurrency/admission rule for large JSON results, including decoded/IPC-copy accounting or a conservative bound. Do not assume the binary stream cap covers JSON.
3. Define a compatible, bounded way to access maximum valid expected collections: for example, a justified higher per-action ceiling with serialized reads and bounded memory, or an explicitly specified chunked/paged adapter with required owner/API disposition. Do not invent existing pagination, reduce valid domain limits, truncate, or change Unicode silently.
4. Provide static worst-case arithmetic and future synthetic falsifiers covering both expected actions, ASCII/multibyte/JSON-escaped maximum strings, 1000 mappings, concurrent requests, cancellation, over-limit/truncated responses and budget release. Those executable checks remain NOT_RUN until separately activated.

The contract need not select one particular implementation today, but must close these observable limits and compatibility semantics before acceptance. This finding originated as support DESKTOP-IPC-01; the stable parent finding ID is R08-DESKTOP-CONTRACT-001.

## Other reviewed boundaries — no additional blocking design finding established

These are positive static assessments of requirements, not implemented behavior or acceptance PASS.

| Boundary / contract lines | Adversarial path considered | Static disposition |
|---|---|---|
| B authority, roots, lock, containment/epoch: 15–56 | Second launcher/path alias; B dies with descendants; late writer registration | OS-held root ownership and positive creation-identity/exit reconciliation are mandatory; lock reacquisition/PID/lease expiry cannot substitute. Bootstrap self-update excluded. Missing ownership leads diagnostics, not mixed epochs. |
| Actual-connection TLS/private scopes: 73–83 | Port squatter, reconnect after successful readiness, stale/cross-role token | Native connection must validate pin/private trust/IP SAN before token bytes every time; no redirects/proxies/global trust bypass. Readiness does not authenticate a future connection. U limited to readiness and screenshot POST. Exact native API fit remains gated. |
| Before/after IN_FLIGHT auth loss: 81–85 |401 after durable attempt or lost response | Pre-attempt failure does not mutate queue/body; post-attempt failure globally fences U and preserves recorded counters/deadline/IN_FLIGHT, originals and same-ID reconciliation. Does not claim bytes were never sent or terminalize the queue. Manual uploads cannot fabricate replay identity. |
| Renderer and pending identity: 60–108 | Foreign frame/raw URL/token/path access; restart with ambiguous create | Closed sender/frame/navigation checks and finite action schemas deny generic privilege; main persists immutable business identity before sending. The response-budget finding above remains open; other privilege boundaries are appropriately stated. |
| Release eligibility/live authority: 112–124 | Staged release expires during drain; helper replays durable approval after B restart | Pre-drain and fresh post-stop metadata refresh both required; single-use in-memory grant bound to current epoch/slot/target/compatibility/expiry. PREPARED is evidence, not authority. Pointer unchanged after refresh failure; compatible current restarts through reconciled epoch. |
| Installer separation: 122 | Auto-download/quit install/channel setter or alternate feed bypass | Six explicit settings, private adapter and no direct quitAndInstall/general quit hooks. Exact authorized-asset staging and retained-slot ability are go/no-go proof prerequisites, not credited library capabilities. |
| Drain and state transitions: 132–153, 176–182 | Missing writer ACK; stalled native child; uncertain DB settlement; graceful EXIT | Frozen registration/generation includes main intents and descendants; positive exits and settled server operations required.360s aggregate bounds proposed subdeadlines, not additive extension. EXIT reaches STOPPED/root release only after ownership reconciliation; deferred stopped current passes STARTING/probation again. |
| Journal/crash/write intent: 139–172 | Pointer candidate but journal PREPARED; crash before gate ACK; corrupt record | Exact recorded candidate only may enter passive recovery; foreign identity blocks. WRITE_ENABLE_INTENT is durable before capabilities and means POSSIBLY_WRITTEN even without ACK. After intent no automatic rollback; forward recovery/diagnostics, no stale restore. Retry policy is bounded and must be realized durably. |
| Passive probation: 151–153, 184–190 | Normal uploader startup recovery, worker claim/heartbeat, native probe used as health | Domain/queue/job/UI cleanup writes and inference are forbidden; PG internal WAL is explicitly distinct. OCR_STATIC_PREFLIGHT performs no imports/LoadLibrary/DB connection. Normal owned recovery cannot be relabeled untouched probation. |
| Exact compatibility and pending profiles: 11, 186–194 | Same PG major but new binary; retained profile ID using different payload | Exact PG/schema/settings/UI/queue/OCR tuple frozen. Authoritative nonterminal references must resolve to identical signed graph plus proven packaged entrypoint. Unknown/different graph blocks; no first-cut dispatcher or automatic retirement. |

Recovery observations in section7 were considered with the global no-post-intent rollback rule, not by reading a permissive row in isolation. The contract's first-cut equality requirements at11/186 remain binding even if pending jobs drain;188 does not authorize changed OCR bytes under the same profile.

## Owner deltas and remaining prerequisites

The integrated document explicitly resolves consequential owner shorthand:03 WRITE_ENABLE_INTENT overrides06's post-v1-write rollback allowance;83 refines06's blanket no-body auth error after a persisted attempt;04 durable grant becomes live capability plus recovery record;05 pre-switch probation becomes OCR_STATIC_PREFLIGHT. Source-tag resolution for tuf-js is not package-registry/artifact or embedded Node qualification. This review uses owner upstream evidence as attributed input and does not rerun an upstream/advisory or redistribution audit.

The04 addendum is now explicitly in scope (unlike the old planning review). Root project-license/notice gap, exact updater defaults, source-tag versus artifact provenance and Tauri historical alternative observations are not permission to copy/install. Contract249 properly identifies shared node_modules junction mutation risk before the proposed isolated export command and corrects run_check as native computation rather than zero-computation health.

User/PM choices still needed: CPU/minimum Windows, account/install rights/policy, exact version-file/tag/ref/channel/hosting, signing/custodian/recovery and distribution/retention decisions. Do not reopen adopted independent-PC local topology as an unresolved shared-server choice.

Implementation/qualification gates, not additional design findings: selected exact Windows PG/native/model payload provenance and rights; whole-bundle SBOM/licenses/advisories; actual pin/private-channel APIs; Windows locks/flush/power-loss/path containment and nested Job support; packaged direct OCR entrypoint; static export/CSP/accessibility/embedded Node; installer inactive-slot/retained-slot mechanics; measured drain/start/probation resource behavior and bothOS OCR qualification. Current source remains NO-GO for desktop operation. Proposed test/spec paths and commands are prospective, not evidence of an existing harness. No authority to provision these prerequisites is granted.

## AC disposition and narrow next steps

| AC | Design coverage / remaining work | Execution |
|---|---|---|
| AC-DESKTOP-01 | Embedded static shell/typed IPC specified; R08-DESKTOP-CONTRACT-001 open; export/installed workflow/accessibility proof pending | NOT_RUN |
| AC-DESKTOP-02 | File/tag/SHA/artifact/signature/qualification and no ordinary-commit release; literals/pipeline proof pending | NOT_RUN |
| AC-DESKTOP-03 | Bounded5s check; offline healthy-current access distinct from fresh install authority | NOT_RUN |
| AC-DESKTOP-04 | Identity-bound resume, TUF/publisher verification, wrong-platform/replay/freshness and actual TLS rules | NOT_RUN |
| AC-DESKTOP-05 | Stable B/retained slots/journal/passive probation/pre-intent rollback; native crash/durability proof pending | NOT_RUN |
| AC-DESKTOP-06 | Exact PG/schema freeze; no implicit migration/reset/restore; forward recovery after possible writes | NOT_RUN |
| AC-DESKTOP-07 | Stable roots/originals/queue/intent identity; no Unicode normalization/rebind/stale spool restoration | NOT_RUN |
| AC-DESKTOP-08 | All-writer registry/epoch/lock, bounded drain, live-server settlement and exact OCR reference graph | NOT_RUN |

AC-P3-01..04 also NOT_RUN. Prior core20/harness policy and existing holds unchanged; no historical test/qualification promotion. PM should route only the concrete response-budget closure to02 with03/04 source-schema coordination, then submit exact revised identities for scoped08 reconsideration. Accepted static aspects above need not be redesigned unless changed. No implementation or later stage activated.

## Review support, actual commands and changes

- Reused own agents Darwin (01a0d64b-4724-7721-b323-4c767fa2474b) for auth/IPC and Kierkegaard (01a0d64b-478c-7693-a934-b6fe39c8f2b9) for compatibility/OCR/feasibility attribution. Existing IDs recovered from this Reviewer's own session spawn records, then resumed with bounded disjoint read-only tasks. No new app chats/agents or owner work duplication. Both returned completed; actual served models/reasoning unverified, no routing override attested. Parent independently verified and adopted Darwin's single finding; Kierkegaard reported no finding in its slice. Parent alone owns lifecycle judgment and this verdict.
- Actual read-only commands: Get-Location; Get-Content with numbered bounded slices; rg headings/state/AC/source; Get-FileHash -Algorithm SHA256 for seven inputs, activation and finding sources; Get-Item for own absent outputs. Read AGENTS, reviewer, activation, template and relevant project state/decisions. No full repository preservation inventory.
- Source confirmation: frontend/lib/api.ts SHA256 d6ef85996af23b93736d4fbfd09117ef24a6e3f2011edfbe17a80d65b0d356e5 and types.ts 9b2168f035a08edaacb82dd6c47b1127eadac565249b4cbc08735b5bcc052757 match contract89.
- Additional finding-source SHA256: common.py a0cd2b474d7ec0aa057836135b8c6411eada0e1c5793595c69fbf0cbb615d404; strings.py 570f6358b8bb1fb1275ecb8096d480af951372c1952b56ec5cbc5559f370c2af; situations.py e852120b297b971aac9a4733c76a4fd315cfeba4d93061605f135859e624b950; screenshots.py 6b03cdc57794edb034c3cf3ce7986f51ecb0e99b8669b30f03df7301e92d67fc; services/expected_strings.py b7c911561004dcecc41c7141384d4f7e7ac9cdeb04139869d9212014a7de419a; validation/unicode.py d4fd33bfbda753263f6f892bb9b19b652d96e71c4202a8cc8e29be2989880e1b. These are targeted identity checks, not a source-execution or preservation PASS.
- Static checks: input/source identity matching completed; exact failure trace established by schema/route inspection and arithmetic, not an executed test. Saved report/handoff readback and hashes accompany delivery.
- Only own new report and .orchestration/handoffs/REVIEW-DESKTOP-CONTRACT-001-08.md authored via apply_patch. No author/PM state/product modifications.
- Tests, imports, build/export, app/installer/native/TLS/PG/OCR/uploader/DB/model/Docker execution, installs/downloaded payload execution, signing/CI/security/ACL/config changes, deletion/reset/restore, commit/push/deploy: NOT_RUN and not authorized. No historical39/42/14 repetitions. No blocked-action retry or permission workaround.

Next owner: PM01 for exact design disposition and02 narrow correction routing. Message delivery, author correction, independent acceptance and PM adoption are separate events.
