# REVIEW-DESKTOP-CONTRACT-001 / Reviewer08 / r2

2026-09-30 KST. **CHANGES_REQUESTED — exact r2 design only.** Original R08-DESKTOP-CONTRACT-001: **ACCEPTED as a design correction**. Consequential R08-DESKTOP-CONTRACT-002 P2 remains open: the new ordinary-response table cannot accommodate the specified maximum 50-row verification-items page. No executable qualification or product acceptance is claimed.

Root C:/Dev/qa-visual-automation confirmed. Activation REVIEW-DESKTOP-CONTRACT-001-r2-01.md SHA256 04d0989f97c69bf6c8ae0f1b01e478b4dfe1638382f3e659c8fe71a53601831e. Difficulty high; requested gpt-6.1-sol/high. Actual served model/reasoning unverified. Branch/commit null/null. This is the one authorized revised-package reconsideration. Prior saved CHANGES_REQUESTED and failed usage-limit execution remain historical; neither was rewritten. No usage-limit failure recurred during these review operations.

## Exact identities and scope

Named SHA256 matching completed for all13 package/support identities; final assertion matched11 activation-table inputs plus07/05. Only the response-resource delta and its consequences were reconsidered. PowerShell text comparison independently confirmed all12 main sections present and original sections1/2/3/5/6/7/8/10 unchanged. Previously reviewed authority/auth/update/write-intent/PG-OCR-queue boundaries were not redesigned or broadly re-audited.

| Repository-relative path | SHA256 |
|---|---|
| docs/architecture/desktop-local-contract-r2.md | 81255ea38e5ec639bbe4b66299be01d5881393056fb5203d305cb6fef001e494 |
| .orchestration/handoffs/ARCH-DESKTOP-CONTRACT-001-02-r2.md | 4310f65cc313df7ace6490764563081549aaac49ee33897e914246f2d5f984b6 |
| .orchestration/reports/REVIEW-DESKTOP-CONTRACT-001-08.md | d64642a7b9009fa8d018226a9894414953b54cd9d5bc51b5ee4d2a73cf7cc78f |
| .orchestration/handoffs/REVIEW-DESKTOP-CONTRACT-001-08.md | c44776e5a96e453c207d6b3c9d5b0ab262a2ec9b5dbeeee4890a5f437ff99cf2 |
| docs/architecture/desktop-local-contract.md | d5118ef730d98663db8d72e804dcee5f4e62cc9577410ea6e25536c55cbf853b |
| .orchestration/handoffs/ARCH-DESKTOP-CONTRACT-001-02.md | 0b5583cee624bdfb21f0422ad6e397d382789d351958fa0920e05ca35843c05e |
| .orchestration/reports/CONTRACT-DESKTOP-LOCAL-001-03.md | 9a81fe32cc6592eabd16618620f9ac9f0a73c5aabc6712f7f176bdedcaa91972 |
| .orchestration/reports/FEAS-DESKTOP-SHELL-001-04.md | 8489f1f5ef182bb160e735c135448397f9482a16854064a1e1f9edad4018b312 |
| .orchestration/reports/FEAS-DESKTOP-OCR-PACKAGE-001-05.md | 15efba036c120858df66ab0b402126e6ce8c835ca7a46d74bc369c9137a30d80 |
| .orchestration/reports/CONTRACT-DESKTOP-QUEUE-001-06.md | 166a5c9c4e3c152136c910da8652e07f98f628f5415a14f988616192eb927025 |
| .orchestration/reports/IMPACT-DESKTOP-UI-001-04-github-oss-addendum.md | d5a45731b9980bd89b23a794f2949e1755e514af6f0ba5d5a6539f466cdd96a7 |
| .orchestration/handoffs/CR-DESKTOP-001-response-budget-rework-07.md | ba6392b5a0e1546b607674177f227967969a7969672f6e4e0e53e374d1742fd9 |
| .orchestration/handoffs/CR-DESKTOP-001-local-adoption-05.md | 41f4479dfadf132e7cd97d4488b36ba436623b14b315a6d1d9cd51fc9493bb76 |

Read current AGENTS, reviewer prompt, activation and architect handoff, response section4 and changed9/11/12, and relevant PROJECT_STATE/TASKS/ACCEPTANCE/DECISIONS entries. The current model policy supersedes old requests only for new/resumed work; old attributions remain intact.

## R08-DESKTOP-CONTRACT-001 — ACCEPTED design correction

The original missing nonpage/aggregate resource boundary is closed normatively by r2 lines113–176. Both expected.get and screenshots.expected keep their existing non-paginated Backend GETs. Their128MiB streams are incrementally validated into private session snapshots; only16KiB summary handles and bounded16-row pages cross IPC. No whole-body JSON parse, complete decoded text array, prefix success or invented Backend pagination is allowed. Arbitrary field ordering is accepted, but no handle is published until complete scope/schema/count/EOF validation.

The result table covers all finite action classes, local records/readiness/binary descriptors/page/release ACKs and every HTTP error. Identity encoding with disabled decompression, header rejection of compressed alternatives, bounded native chunks/carry and pre-allocation byte/node/depth checks close the previous transport ambiguity. Error strings are safely reconstructed under64KiB input/8KiB IPC bounds; malformed mutation responses retain UNKNOWN and existing reconciliation.

Parent and arithmetic support checked these static bounds:

| Quantity | Static calculation / limit |
|---|---|
| Fully escaped maximum expected text plus conservative envelope/items | 120,000,000 + 2,097,152 = 122,097,152 < 134,217,728 bytes |
| Maximum escaped10000-scalar text token | 120,002 < 131,072 bytes |
| Maximum16-row canonical C0 page plus stated overhead | 960,000 + 32,768 + 16,384 = 1,009,152 < 2,097,152 bytes |
| Ordinary Q ceiling | 2*8 + 2*16 + 256*65536/1048576 = 64MiB |
| Ordinary three transient arenas + raw/scratch | 3*64 + 8 + 8 = 208MiB <=256MiB |
| Page Q under stated maxima | 2*2 + 2*1 + 256*4096/1048576 = 7MiB <= reserved8MiB |
| Listed page live-copy/view/raw/scratch charges | 4*8 + 8 + 2 + 12 = 54MiB <=64MiB |
| JSON/control pools and snapshot disk credits | 256+64+16+64+64 = 464MiB;2*(128+1) = 258MiB disk |
| Qualified maximum query raw+folded UTF-16 scratch | 2*(483096+3*483096) = 3,864,768 bytes <4MiB |

These are calculations from proposed limits, not measured memory, speed, parser/ICU behavior or load tests. Per-arena node/string/copy preflight and finite hidden transport limits remain mandatory implementation proofs.

Lines138–166 reserve before send/allocation, serialize expected/ordinary/page transfers globally and include building/releasing/quarantined handles. Promise completion, ACK, timeout or GC hope cannot refund ownership. Cancel/publication races revoke the generation; positive reader/parser/file/copy teardown and scoped removal are required before credit returns. Failed cleanup remains charged, preventing reuse rather than admitting more work. Main cache parser/writer joins the existing quiescence registry; no cache writes are admitted during passive probation. These rules retain the unchanged writer/epoch boundaries.

Full-snapshot search uses the existing raw-Unicode locale predicate across all pages, bounded indexes/scratch and explicit qualified ICU expansion/contraction assumptions. Unsupported proof makes search NOT_READY. Whole mapping replacement, sparse absolute positions, totals/missing/null-empty, edit/delete/revision and current screenshot versus immutable run identities are preserved explicitly. Kierkegaard independently compared the source consumers and found no contradiction in that assigned slice. These clauses do not permit page-only search or mapping replacement, normalization, lowered text limits or partial results.

## R08-DESKTOP-CONTRACT-002 — P2: verification-items page maximum exceeds new8MiB cap

**CHANGES_REQUESTED.** Consequential delta locations: desktop-local-contract-r2.md:107 (default/cap50 on existing paginated routes), :123 (runs.verificationItems in8MiB HTTP/IPC class), :150 (maximum valid fixed50-row records must fit). Source: backend/app/schemas/verification.py:261–277; common.py:12; api/v1/verification_runs.py:118–130.

VerificationItem exposes four Text fields: expected_text, normalized_expected, observed_text and normalized_observed. Each permits10000 Unicode scalars when nonnull. U+0001 is valid under the inspected scalar/NUL/surrogate rules and requires six JSON bytes per scalar. The inspected norm-v1 whitespace set excludes U+0001, so normalization does not remove it. A schema-valid50-row page with all four fields at that maximum requires:

`50 * 4 * 10000 * 6 = 12,000,000 bytes > 8,388,608 bytes`

This excludes keys, UUIDs, numbers and envelope overhead and holds even under compact raw-UTF8 JSON because C0 must be escaped. The table caps both HTTP and IPC at8MiB. If allowed through, the stated limit is violated; if rejected, this schema-valid fixed-size page is inaccessible under the stated default. The existing endpoint already supports pagination; this is not the original nonpage-expected problem. No runtime crash or actual OCR-produced fixture was asserted or executed.

The clause requiring later serializer proof cannot make required C0 encoding smaller; this is a deterministic incompatibility in the chosen cap/default composition. Saying that the action remains NO-GO records the consequence but does not close this concrete design correction.

**Minimum closure:** choose a justified action-specific page default/cap for runs.verificationItems while retaining existing limit/offset and full row access, or increase its body/IPC caps and update raw/Q/pool reservations. Preserve the four individual text limits and Unicode semantics. For example,16 rows would use7,680,000 text bytes for fully escaped supplementary maxima, leaving space under8MiB subject to complete envelope/node accounting. This is a candidate closure, not an implementation instruction or a selected product default. Include worst-case four-field/control/supplementary/raw/escaped overhead arithmetic, pagination reachability and future limit/overflow/cancel falsifiers. All executable falsifiers remain NOT_RUN.

This single finding originated in Darwin's bounded arithmetic support. Parent read the source schema, route and normalization rules and independently adopted it. Route/source-schema coordination with03/04 is sufficient; do not redo the corrected expected snapshot or unchanged lifecycle contracts unless affected by the revised limits.

## Evidence, actual operations and attribution

- Get-Location/Get-Content numbered slices/rg/Get-FileHash/Get-Item: read-only activation, model/scope rules, changed contract sections, state and source evidence. Input assertion matched13 named hashes. Text-only PowerShell regex comparison confirmed12 sections and8 unchanged sections; arithmetic evaluated fixed integers. These are static document checks, not product tests.
- API/types and six original finding-source SHA256 values matched r2 pins. Additional parent finding-source verification.py SHA256 957b8950aa65bff2e8a767dbefc480fcb53db4e5421001ca2b638e3c6805f49c; normalization.py 79ba9cd724e257418f987f84012db8bb37c42d4838ad45766431b5f6bcc95161. No repository-wide preservation inventory or upstream package audit repeated.
- Initial guessed07 filename CR-DESKTOP-001-response-bounds-07.md was absent; author handoff supplied exact response-budget-rework-07 path, which was read and matched. Ordinary path-not-found, no permission failure or bypass. Some combined source output truncated; precise schema/route/normalization reads supplied finding evidence. Other guessed source paths were absent and supplied no evidence.
- Reused own Darwin01a0d64b-4724-7721-b323-4c767fa2474b (arithmetic/caps) and Kierkegaard01a0d64b-478c-7693-a934-b6fe39c8f2b9 (observable compatibility) for disjoint bounded read-only support. Both completed. Requested new routing gpt-6.1-sol/high; resume/send schema offers no model/reasoning override, so no new routing was applied through those calls and actual support model/reasoning remains unverified. No new agents/user-owned chats or duplicate owner assignment. Parent owns final independent disposition.
- Only own new REVIEW-DESKTOP-CONTRACT-001-08-r2 report and paired handoff authored using apply_patch, followed by saved readback/SHA256 checks. Original saved review, author/PM state and historical model/execution records preserved.
- Tests/imports/typecheck/build/export, service/native/TLS/PG/API/OCR/uploader/DB/model/Docker execution, installs/downloaded payload execution, account/security/ACL/CI/config/Git changes, deletion/reset/restore/commit/push/deploy: NOT_RUN. No usage-limit failure recurred, no repeat/bypass of the historical failed request. No historical39/42/14 or full inventory reruns.

## Remaining gates and handoff

Incremental parser/serializer/native framing/decompressor-off enforcement, hidden arenas/copies and positive disposal, cache filesystem/disk-full/failed cleanup, actual Electron/Unicode/ICU expansion and contraction, full-snapshot UI and worst-size60s usability remain unqualified.464MiB is an accounted application budget, not measured whole-app RSS or hostile-renderer allocation containment. Prior platform/rights/payload/license/TLS/Windows durability/installer/PG/OCR gates remain.03/04 author feedback is not this independent review's execution evidence.

All AC-DESKTOP-01..08 and AC-P3-01..04 remain NOT_RUN. Phase1/2 acceptance retained, Phase3 IN_PROGRESS and implementation HOLD. Relevant design disposition:001 corrected;002 blocks acceptance of this exact composition. Message delivery, completed independent verdict, PM adoption and later implementation activation are distinct.

Next owner PM01: route only002 pagination/cap/accounting correction to02 with03/04 coordination, then exact versioned package for scoped reconsideration. This handoff activates no runtime or later phase.
