# PLAN-DESKTOP-DEPENDENCY-COPY-001 / Owner04

Date:2026-09-30 KST. Submission:`READY_FOR_REVIEW`, planning only.

Difficulty:high. Requested:`gpt-6.1-sol/high`. Actual model:`unverified`.

## Decision and exact unmet requirement

The inspected declared source dependency graph is finite and bound to the adopted exploratory pnpm pin. The concrete consumer-nested physical projection assessed here is **NO-GO**. It would split21 originally shared package instances into multiple destination module identities and produces4 payload paths beyond the selected240-character safety cap. No destination was materialized.

The minimal unmet requirement is **one explicit link-free destination placement that preserves every source instance's shared resolution relationships**, all version/peer providers and optional absences, within the path budget. For example, three testing-library consumers resolve the same source `@testing-library/dom` instance `n013`; the proposed nesting creates three distinct module paths. Byte equality cannot prove module identity equality. The plan does not assume those consumers can be hoisted to close the conflict and does not authorize a changed dependency resolution.

A different projection might be possible. This result rejects the assessed candidate and leaves general link-free feasibility **UNKNOWN**. It is not an assertion that pnpm/hardlinked source can never be byte copied. Copy execution remains blocked until a valid projection, independent plan acceptance and a new PM activation exist.

## Authority and selected identity

Authority:`.orchestration/handoffs/CR-DESKTOP-001-export-pin-copy-disposition-10.md`. Current AGENTS and role04 ownership apply.

PM expressly selected, for this local exploratory proof only:

- `frontend/node_modules/.pnpm/lock.yaml`, SHA256`3ead58a377d1728351dc23bde6bcc6c64c666de020cf213c69c2ec08b2701d18`, format9.0/importer`.`;
- `frontend/node_modules/.modules.yaml`, SHA256`41f81f64cf5dc35d28f28f9f126a0afce116bb357e4a5756192107c3f3ee6653`, pnpm11.25.0, isolated layout5, private hoist pattern`*`, virtualStoreDir within `frontend/node_modules/.pnpm`;
- the exact resolved content and peer graph captured here, rather than just six top-level versions.

The repository `frontend/package-lock.json` remains untouched and mismatched with this installed snapshot. It is a historical non-authoritative input for this proof, not a newly approved release lock. Existing blocked PROOF report `fcb16ef81fad2c8a2271b1b570573cf7e24d6acc81e904e13b07761953672cf7`, handoff `8c57a0a3d8dbe5f332d9fedb94ab16d63d8212ca2bb168f2a62e213d27f5b881` and evidence manifest `05acfa50337bd1e2ecb2f126104b438cb310704fe2edd7c0609e7cc83be8acb2` are preserved. Accepted r3 design and001/002 closures remain as adopted.

## Rooted finite inventory

The conservative root set is all12 importer entries. TypeScript currently includes test/config files, so their declaration and peer dependencies are retained even though no Vitest run is proposed.

| Root | Exact installed version | Reason |
| --- | --- | --- |
| next/react/react-dom | 16.3.6/19.3.0/19.3.0 | Build and renderer runtime |
| typescript | 5.9.3 | Existing typecheck compiler and libraries |
| @types/node/@types/react/@types/react-dom | 24.13.6/19.3.0/19.3.0 | Current typecheck inputs |
| @testing-library/jest-dom/react/user-event | 7.0.1/16.3.3/14.6.7 | Existing included test declaration imports |
| jsdom/vitest | 30.1.1/5.0.1 | Included test/config types and exact installed peer closure |

`graph.json` records121 source instance nodes,243 declared dependency/optional/peer edge occurrences,172 unique observed link entries,83 absent optional edge occurrences and0 strongly connected cycle components. Every included package root resolved inside the approved virtual store; no external package store was visited. `files.json` contains14,099 source file records totaling417,985,270 bytes. All14,099 have source hardlink count2. Reading these regular source files does not traverse their other external hardlink names.

Each node identity includes exact source realpath, pnpm virtual instance (including hashed peer context), package name/version and recorded provider node IDs. `lock-binding.json` maps all121 nodes to full peer-qualified snapshot keys:160 observed snapshot dependency bindings matched,57 absent optional snapshot edges were recorded,0 unresolved contexts/conflicts. The83 graph absences additionally include optional peer declarations; neither count is the58 skipped entries in module metadata.

Simultaneous versions remain separate nodes: postcss8.5.23/8.5.28; aria-query5.3.0/5.3.2; dom-accessibility-api0.5.16/0.6.3; whatwg-url16.0.1/17.1.2. Name/version alone is not an identity key. Full snapshot keys and provider relationships are evidence, not pnpm directory-name guesses.

The collector's graph is the declared package/peer closure plus package contents; it is not an exhaustive proof of arbitrary computed imports, global fallback lookups or filesystem reads. Package-local `node_modules` are not recursively copied by the collector. Those are edges to be accounted before materialization, including any undeclared present entries. A full resolver closure still requires the independent verifier in the sections below.

## Native payload and wrapper disposition

All observed native files are source inventory only; none was imported or executed. `summary.json` pins six payloads: Next SWC16.3.6 (106,190,336 bytes), Sharp0.35.4 addon plus two libvips DLLs, Lightning CSS1.33.0 addon and Rolldown1.2.10 addon. Their package-relative directory structure must stay intact. Presence does not establish native load/ABI/DLL prerequisite acceptance; no fallback payload acquisition is allowed.

`graph.json` records bytes/hashes of nine existing next/tsc/tsserver shims. The Windows next.cmd and tsc.cmd inject absolute **source** virtual-store paths into `NODE_PATH`, then invoke sibling CLI files. They are therefore **excluded from destination execution and byte-copy approval**. The later command design uses the exact host Node executable plus copied `typescript/bin/tsc` and `next/dist/bin/next` directly. No regenerated shim is proposed or authored.

Host Node remains the explicitly pinned pre-existing trusted runtime from the earlier preflight; package tools and native payloads must execute only from verified destination files. This is an explicit runtime boundary, not a claim that every process executable is already copied. Child workers may use the same pinned host Node, while all dependency child scripts must resolve inside the destination.

## Concrete rejected destination mapping

Let `D` be a new UUID root beneath `.pytest_cache/desktop-export-04/`, with UI cwd`D/ui`. The placeholder is a plan variable; no new disposable root was created in this activation.

`project.mjs` assesses exactly this deterministic rule:

1. Place each of the12 declared roots at`D/ui/node_modules/<importer-slot>` as regular physical package files.
2. For a consumer occurrence, evaluate bare-name Node directory search order in the current planned tree. Reuse an already placed ancestor candidate only when its source node ID equals the edge's required source node ID.
3. Otherwise propose the exact target at`<consumer>/node_modules/<dependency-slot>`. Preserve scoped names/aliases as slots; never rename package.json or replace versions.
4. If an edge returns to an active ancestor but that exact ancestor is not the first lookup candidate, reject that cyclic edge immediately. Never recursively unfold the cycle or use a global visited shortcut. No cycle was observed in this source graph.
5. After all placements, re-evaluate every present and absent edge against the final tree. A new shadowing candidate or changed optional absence is a rejection.
6. Reject duplicate destination occurrences of one originally shared source instance, plus destination path/depth/resource violations. This preserves the necessary module-cache identity relation rather than merely matching bytes.

The hypothetical result is fully saved:160 package occurrences;15,468 proposed file destinations;425,858,880 proposed bytes. `proposed-files.json` gives every source node/path, destination-relative path, size and SHA256. It is a hypothetical mapping, not a copy manifest or executable copy instruction. No implicit hoist/flatten was performed.

Rejections:21 shared-instance splits plus4 payload path-cap violations. For `n013`, `@testing-library/dom@10.4.2`, the three conflicting destinations are:

```text
D/ui/node_modules/@testing-library/jest-dom/node_modules/@testing-library/dom
D/ui/node_modules/@testing-library/react/node_modules/@testing-library/dom
D/ui/node_modules/@testing-library/user-event/node_modules/@testing-library/dom
```

The source is one virtual-store instance. Parent React peers actually resolve to the single source `n008` and the candidate reuses the root React placement; React itself is not the observed split blocker. The rejection is grounded in n013 and20 other actual source instances, not a hypothetical React failure.

The four long paths are saved in `projection.json`; one is the nested Babel helper `identifier.js.map` under testing-library/jest-dom. The static checker used the short symbolic `<uuid>` prefix, so four is an optimistic lower-bound conflict count, not the count for a real36-character UUID destination. A later revised layout must substitute the exact absolute root and recheck every path; the longer real prefix can only add violations.240 characters is a conservative proof-process cap, not a claim that Windows rejected the path. The independent shared-instance rejection already prevents execution regardless of this approximation.

## Required closed verifier

A future revised candidate cannot be marked GO from this graph-level search simulation alone. Before any copied tool runs, an independent verifier must establish all these conditions:

- **Pin/closure:** recheck selected lock/module hashes, root snapshot keys, every included node/content digest, all declaration/runtime/optional/peer providers, and every omitted/skipped/absent entry's disposition. Record and reject missing/dangling/escaping links or unaccounted local dependencies. Global storeDir, `.ignored`, existing `.vite*`, synthetic image data, source build/output caches and profiles are outside this closure.
- **Node resolution:** compare exact package/subpath targets under pinned Node CJS/ESM condition sets; evaluate exports/imports, self-reference, main/type/extension behavior and alias slots. Preserve both equal-source sharing and distinct-source identity relations. Test final candidate shadowing, not insertion order. Source negative lookups must remain negative; no NODE_PATH/global/loader/preload injection.
- **TypeScript/build resolution:** separately predict current bundler moduleResolution, types/typesVersions, declaration references, React export conditions, browser fields and actual Next/Webpack resolver paths. Directory-level matches do not prove file targets. An unsupported computed lookup or package-relative traversal stays an explicit UNKNOWN/blocker; no dependency code editing or module-loader shim closes it.
- **Wrappers/payloads:** exclude the source shims; verify the selected copied bin files and all conditional native loaders/payload/DLL paths. No executable dependency reference may point to original or global package trees. Missing payload/no-egress policy failure stops before execution.
- **Destination inventory:** exact planned file/directory set, case-insensitive collision checks, Windows reserved/trailing-dot/ADS path rejection, no Unicode normalization substitution, final absolute path budget, no unexplained generated files or reparse points. Every destination regular file must have link count1 and a volume/file ID different from source and pairwise different from all other destination files.
- **Bytes/source preservation:** digest/size matches; source handle metadata, mode, link count and read-only ACL/owner identity unchanged. Access timestamps are not content-preservation evidence. Do not enumerate other hardlink names or change permissions. Revalidate the source graph/file set across the consistency boundary.
- **Generated writes:** caches, type outputs, Next output, telemetry/temp and child-process writable files only in D. Copy success is distinct from later generated-file verification; no installed-app or AC inference.

The verifier is specified here but **NOT_IMPLEMENTED / NOT_RUN**. The existing collector and projection are deliberately lower-bound static evidence; they do not establish reparse-tag completeness, source ACL immutability, Windows race protection, subpath/TS resolution or destination identity separation.

## Later byte-copy transaction algorithm — NOT_RUN

This is a closed failure policy for a future accepted projection, not authorization to materialize the rejected one:

1. Acquire a single task owner/journal in a never-used UUID root; create-new only. Canonicalize every ancestor inside the verified repository/proof parent. Reject pre-existing/reparse/case-colliding paths. Record root volume and directory identities; retain directory handles against rename/deletion during operations.
2. Open each inventoried source regular file through a Windows handle without write/delete sharing. Inspect every component/reparse tag and final handle path; validate against its approved virtual-store target and exact manifest. Any unsupported reparse, escaped target or missing file aborts. Source hardlink nlink2 is allowed; its alternate names are not followed.
3. Stream regular bytes into a CREATE_NEW destination regular file, never Copy-on-hardlink/reflink/link/symlink/junction operations. Bind hash and size to the same source/destination handles; flush/close and re-open independently for final hash and identity checks. Require destination nlink1, different volume/file-ID tuple from source, and no pairwise destination identity sharing.
4. Preserve package-relative payload layout and the accepted exact placement/edge map. Do not rewrite manifests, locks, source code, resolver flags or shim paths. Copy an explicitly non-authoritative npm-lock only as historical UI input; place proof pin/content manifest alongside the proof under its own identity.
5. Complete graph/negative-edge/destination-set/source-preservation checks before publishing an atomic `COPY_VERIFIED` journal transition. No partial root may be used for typecheck/build.
6. On mutation, race, file-ID mismatch, path/link/conflict, unsupported sharing primitive or resource/time failure: close handles, retain root/journal as INCOMPLETE with exact affected node/path/reason, and stop. Do not overwrite, automatically resume, delete evidence, clean source/user data, change ACLs, install, retry blocked execution or select another version.

Before/after hashes alone leave a pathname substitution window. Required handle-backed ancestor and file semantics are a genuine implementation gate. If the available approved runtime cannot implement them, the copy is NO-GO; invoking an unreviewed native helper or changing security settings is not a fallback. No such helper was installed or executed here.

## Finite budgets and checkpoints

| Stage | Closed budget |
| --- | --- |
| Actual source collector | <=256 nodes,4096 edges,40,000 files,2GiB cumulative read bytes,depth40,600s; one collector only |
| Actual graph projection | <=512 occurrences,80,000 files,4GiB projected bytes,dependency depth24,60s graph-expansion loop,240 absolute path characters |
| Later verifier/copy proposal | <=256 source nodes4096 edges,512 destination occurrences80,000 files,4GiB total,128MiB per file,depth24,240 absolute path characters,<=32 live file/directory handles,600s end-to-end |
| Later free-space gate | projected copy bytes +8GiB reserve for isolated build/temp; checked before creation and each128MiB copied |

These are engineering proposals for this proof, not supported-OS/product budgets. The observed largest file106,190,336 bytes fits128MiB. Source collection took65,899ms. Source graph and candidate expansion remained within node/file/byte budgets; the path and identity constraints failed. The actual scripts do not claim complete end-to-end enforcement of every future limit; the projection's60s check covers expansion, while a later verifier must cover file mapping/final checks too.

Journal states: PLANNED -> COPYING -> VERIFYING -> COPY_VERIFIED; any failure -> INCOMPLETE. Generated build/test output begins only after separate PM activation and COPY_VERIFIED. The current plan has no journal/destination beyond owned evidence, and nothing moved to COPYING.

## Exact commands, evidence and remaining gates

Owned directory:`.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/`. `graph.json`, `files.json`, `lock-binding.json`, `projection.json`, `proposed-files.json`, `summary.json` and scripts are exact saved static evidence. `sidecar-inputs.md` records disjoint inputs and attribution; `commands.md` records actual commands, the preserved initial parser defect, and proposed later commands as NOT_RUN. `evidence-manifest.json` pins owned artifacts.

Actual parent static commands: one `collect.mjs` invocation; one `project.mjs` invocation; initial and corrected `bind-lock.mjs` scalar parser invocation; saved-JSON summary extraction. All used filesystem/JSON and Node built-ins only. Initial binding was incomplete due to an own parser indentation bug; its output is preserved. Corrected binding matches121 contexts. It was not a blocked execution or a compiler retry.

Final evidence verifier: PASS for static graph/binding/rejection invariants and Markdown whitespace/fences;14,114 original file metadata records matched. It also rechecked the3 earlier blocked-proof pins and all11 earlier evidence entries by digest/size. Final original-file checking used metadata and path identity, not a second full content hash or ACL/race proof. Exact document whitespace status is retained in `git-check.txt`.

Proposed later exact compiler commands use pinned host Node at copied cwd, direct copied tsc/Next CLI, telemetry disabled and sanitized child environment; see commands.md. Materializer/verifier interfaces are explicitly NOT_AUTHORED. No config, lock or payload was generated and no dependency code imported.

| Result | Classification |
| --- | --- |
| Approved pnpm pin + declared peer edge binding | MATCH, local exploratory pin only |
| Accounted declared source graph/content identity | Static evidence saved; full runtime/ACL/race closure UNKNOWN |
| Assessed physical projection | NO-GO:21 shared-instance splits and4 path violations |
| General existence of another link-free projection | UNKNOWN |
| Copy/destination nlink1 proof | NOT_RUN; no destination exists |
| Typecheck/export/installed-app workflow | NOT_RUN |

PM/02's next disposition must address the explicit sharing-preserving placement requirement before materialization can be considered. Independent08 review remains blocked until PM activates the exact saved plan. PROOF-DESKTOP-EXPORT-001 remains BLOCKED. Phase3 stays IN_PROGRESS; all desktop/P3 AC remain NOT_RUN. Prior accepted work and blocked evidence are preserved.
