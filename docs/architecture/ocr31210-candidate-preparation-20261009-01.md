# CPython 3.12.10 OCR candidate preparation delta

Date 2026-10-09 KST. Task ARCH-OCR-001, owner02, revision `prototype-ocr31210-candidate-20261009-01`. Status **READY_FOR_REVIEW**, subject to narrow08 review and PM adoption. This is a preparation contract for05's pure guard and synthetic tests. It creates no runtime, registered profile, qualification, AVAILABLE state or admission. Requested model gpt-6.1-sol/high; actual unverified.

## 1. Identity and unchanged baseline

The new preparation candidate ID is **`paddleocr-unified-medium-windows-amd64-cpython31210-candidate-v1`**. Contract ID is **`ocr31210-preparation-guard-v1-20261009-01`**. The candidate ID is a planning identifier, not a registry manifest or approved production profile ID. No candidate canonical profile digest is assigned. Do not put this document or a preparation record in `profiles/registered`, import it into Backend, or mark it QUALIFIED.

The immutable reference remains `paddleocr-unified-medium-windows-amd64-cpython312-v1`, canonical digest `39917d5bf35cd7b538ecd38db6f5c26604cda8370faae0069aa1acc1d2bde916`, qualification platform `Windows-AMD64-CPython3.12.14`. Its profile file is 25849 bytes / SHA256 `f73d83fa82d15cc27aff79c8f9e7b25f34782ae6db12d68f2c64490c9fee467e`. File SHA and canonical digest are different quantities; the latter is attributed saved evidence, not recalculated here. Its ID, digest, qualification and history must not be reassigned to 3.12.10.

Expected runtime for the new candidate: implementation `CPython`, version exactly `3.12.10`, system `Windows`, machine `AMD64`, pointer bits `64`, CPU/FP32/one inference thread, network policy disabled. These are expectations, not observations of the current launcher or machine. Saved cfg alone cannot satisfy runtime observations. Package/model/options baseline follows the saved registered profile and Windows lock, including PaddleOCR3.7.0, PaddlePaddle CPU3.3.1, PaddleX[ocr-core]3.7.2, opencv-contrib-python4.10.0.84, RapidFuzz3.14.6 and RFC8785 0.1.4. No GPU, headless substitution, dependency relaxation or `--no-deps` route is introduced. The old research paragraph in revision1 section10.3 is not a new resolver instruction.

## 2. Fixed paths and expected pins

All paths below use canonical forward slashes and no trailing slash except `C:/`. Set `P = C:/Dev/qa-visual-automation`, `B = P/.pytest_cache/phase3-ocr-05`, `R = B/prototype-native-runtime-candidate-cpython31210`. Expansion is literal string substitution within this document; the evaluator receives expanded paths.

| Role | Exact path |
| --- | --- |
| project | `P` |
| candidate | `R` |
| launcher | `P/.venv/Scripts/python.exe` |
| candidate_python | `R/Scripts/python.exe` |
| wheelhouse | `B/windows-wheelhouse` |
| lock | `P/worker/ocr/requirements-windows.lock` |
| wheel_manifest | `B/windows-wheel-manifest.json` |
| model_root | `B/model-cache/official_models` |
| paddlex_cache | `R/cache/paddlex` |
| paddle_cache | `R/cache/paddle` |
| scratch | `R/scratch` |

Protected boundaries: project `.venv`, historical `B/windows-venv`, wheelhouse, model root and archives, repository source/originals, QA state, Backend/DB/storage and other owners' artifacts. Cache leaves and scratch must be pairwise distinct, strict descendants of R, and disjoint from protected paths. Lexical prefix lookalikes are not descendants. Parent `R/cache` is shared intentionally; cache leaves may not contain each other. An existing candidate is a collision, even if its cfg claims 3.12.10.

Expected lock pin: 7299 bytes / SHA256 `b51a4c325caf2bcfb6be89efa20168b77ae60d36ec9db11a2bee383ca67d4da6`, 74 requirements. Expected wheel manifest SHA256 `c3f263a6155e635379d118ea3d5b4c622d092f727967060d909a4f4c26f50c61`, 74 wheels / aggregate 220256232 bytes. Owner05's previous wheel comparison is attributed historical evidence;02 did not repeat the 74-wheel inventory/hash. The evaluator checks supplied pin/summary values against these constants; it does not authenticate a manifest, read wheels or establish their current contents.

Saved resolver SHA `cb82762ec7c6abc7234726e2ef9ce48359ffbd000052c02148ba73af61a771e7` and model manifest SHA `c1f470956200736ad48dda6e6a8df5bc11daa2a7fda9f1907231e34ef99cc617` are reference context, not new readiness receipts. Six selected model files total 139110993 expected bytes; current payload bytes remain UNKNOWN. Historical exact denial of `B/model-cache/official_models/PP-OCRv6_medium_det/inference.json` is preserved. Do not read its metadata/content, archives or another runtime as a workaround. Model readiness is deliberately outside this preparation evaluator; no model observation is necessary for synthetic guard development. No result permits native/model execution.

## 3. Small pure function and evidence types

05 shall implement one deterministic function, conceptually:

```text
evaluate_preparation(stage, input) -> PreparationPlan
stage = PRE_CREATE | POST_CREATE | POST_INSTALL
input = {
  contract_id, candidate_id, cycle_id, paths,
  baseline: {profile_id, canonical_digest, qualification_platform},
  pre: PreSnapshot,
  created: CreatedSnapshot | null,
  installed: InstalledSnapshot | null
}
Fact[T] = {state: OBSERVED | MISSING | UNKNOWN | DENIED,
           value: T | null, source_ref: string | null}
```

Use ordinary immutable data, strings and integer/boolean comparisons; no filesystem, registry, host/platform lookup, process invocation, imports of installers/native OCR, environment reads, network, sleeps, timestamps or random values. No automatic execution, cleanup or registration callback. Treat caller data as untrusted. A nonempty source_ref is only a provenance label, not an attestation, approval, executable authority or verified receipt. Synthetic source_refs can be `synthetic:case01:pre`. Caller claims of `trusted`, `verified`, `approved`, `available` or extra qualification fields are rejected as extra keys, not consumed as proof. No filesystem resolution APIs are used.

Global structural validation runs first on the whole supplied input: all declared keys are required; unknown keys, invalid basic types/enums, duplicate observation subjects or conflicting duplicate entries yield `INPUT_INVALID`. Where a field's declared type includes null, null passes this global structural check regardless of a later action result. The result-dependent requirement for non-null postdata is a semantic check performed only after reaching that phase and passing its binding/result gates; it is not a global schema rule. Strings are nonempty printable ASCII at most160 characters except paths at most512. SHA strings are exactly64 lower-case hex. Integers exclude booleans. `cycle_id` matches `[a-z0-9][a-z0-9._-]{0,63}`; it binds all phase records without granting a new attempt. OBSERVED requires a correctly typed non-null value and source_ref; MISSING requires null value and nonempty source_ref documenting supplied absence; UNKNOWN/DENIED require null value and may have null source_ref. Never convert DENIED/UNKNOWN or omitted evidence to MISSING. Absence of a declared key/required record is `INPUT_INVALID`; explicit MISSING outside an allowed absent target produces a blocker. These Fact shape rules remain global, distinct from a nullable postdata field itself.

Paths must have canonical `C:/...` syntax (ASCII drive/component case differences allowed), with no backslash, dot/dotdot/empty component, alternate stream/extra colon, UNC/device prefix, percent decoding, trailing dot/space, control character or trailing slash. Forbid Win32 component characters `<`, `>`, `"`, `|`, `?`, `*` and reserved component stems CON/PRN/AUX/NUL/COM1-9/LPT1-9 (case-insensitive, before the first dot). Compare canonical path strings using ASCII case-insensitive equality and component boundaries; different letter case alone is accepted and output uses the constants. Validate syntax before equality/containment. Fixed path equality is mandatory even for an otherwise contained sibling. Do not call resolve/realpath to repair a path. The `paths` mapping has exactly the11 roles in section2. Baseline fields must equal section1 and candidate ID must equal the new constant, never the registered ID.

```text
Node = {path, kind: DIRECTORY | FILE, resolved_path, object_id,
        reparse: bool, hardlink_count: integer | null}
Runtime = {executable, implementation, version, system, machine,
           pointer_bits, prefix, base_prefix, system_site_packages: bool}
Result = {operation: CREATE_CANDIDATE | INSTALL_LOCKED_WHEELS,
          executable, target, cycle_id, exit_code: integer,
          termination: CONFIRMED | UNKNOWN,
          ownership: CONFIRMED | UNKNOWN}
PreSnapshot = {
  cycle_id, snapshot_ref,
  nodes: list[Fact[Node]], target: Fact[Node], launcher_runtime: Fact[Runtime],
  quiescence: Fact[bool],
  lock_pin: Fact[{sha256, byte_size, requirement_count}],
  wheel_pin: Fact[{manifest_sha256, artifact_count, aggregate_bytes,
                   comparison_mismatches: list[string]}]
}
CreatedSnapshot = {
  cycle_id, snapshot_ref, parent_ref,
  result: Fact[Result], nodes: list[Fact[Node]] | null,
  runtime: Fact[Runtime] | null,
  layout: {paddlex_cache: Fact[Node], paddle_cache: Fact[Node],
           scratch: Fact[Node]} | null
}
InstalledSnapshot = {
  cycle_id, snapshot_ref, parent_ref,
  result: Fact[Result], nodes: list[Fact[Node]] | null,
  runtime: Fact[Runtime] | null,
  layout: same as CreatedSnapshot.layout | null,
  lock_pin: same type as PreSnapshot.lock_pin | null,
  wheel_pin: same type as PreSnapshot.wheel_pin | null,
  installed_set: Fact[{locked_distribution_count: integer,
                       comparison_mismatches: list[string]}] | null
}
```

For node facts, the subject path must remain available even when value is null: encode each `nodes` list element as `{subject: canonical_path, fact: Fact[Node]}`. `target` and layout subjects are their fixed paths, runtime/result subjects are their fixed roles. `object_id` is an opaque nonempty observer label, not a Windows identity query by the evaluator. Observed nodes require both path and resolved_path equal to subject, reparse=false; a differently bound path is LINK_OR_ALIAS. FILE requires hardlink_count=1, DIRECTORY requires hardlink_count=null. Reject duplicate object_ids across distinct observed paths within one snapshot; only same-path parent identity continuity across snapshots is permitted. The pure comparison cannot independently verify these labels.

Each snapshot_ref is a distinct printable source label. All cycle_id values must equal input.cycle_id. Created.parent_ref equals pre.snapshot_ref; installed.parent_ref equals created.snapshot_ref; these semantic bindings are checked when their phase is reached. The requested-stage container shape is global structural validation: PRE_CREATE has created=null and installed=null; POST_CREATE requires a created record and installed=null; POST_INSTALL requires both records. Nullable fields within those records retain their declared null union during the global check. A post-stage recursively re-evaluates the required earlier snapshots, never accepts a caller-supplied PASS boolean. Pre evidence describes historical absence, not post-create absence. Bindings establish internal consistency only, not authenticity/freshness. Missing or stale real observations cannot be rescued by this contract; any future executor must collect current bound observations immediately before its action and recheck after it.

## 4. Stage gates and full ancestry

After global structural validation, the evaluator checks only the requested prefix, halting at the earliest blocking phase. It never evaluates result-dependent postdata nullability in an unreached later phase. A later failure never makes an earlier phase an actual execution success. Structurally valid observations can be synthetic throughout.

**PRE_CREATE:** nodes must contain exactly the union of every directory prefix from `C:/` through (a) R's parent B, (b) launcher parent `P/.venv/Scripts`, (c) wheelhouse, and (d) the lock and wheel_manifest parents, plus FILE nodes for launcher, lock and wheel_manifest. Repeated shared prefixes appear once. This defines a finite full ancestor set, not only the project-relative suffix. No model-root, archive or actual candidate lookup is required now. Each required node must be OBSERVED, regular/nonlink and of the required kind. R must be MISSING. OBSERVED R of any kind is `TARGET_COLLISION`; DENIED/UNKNOWN are blockers, not absence. Layout paths are only fixed proposed paths while R is missing. Quiescence must be OBSERVED true (supplied statement that no unresolved/overlapping child remains). Launcher Runtime must match exact launcher, CPython3.12.10/Windows/AMD64/64, prefix `P/.venv`, system_site_packages=false, nonempty base_prefix different from prefix. Validate both prefix paths by the canonical path grammar; base_prefix is supplied context, not a newly approved external path. Compare lock and wheel pins to section2; mismatches list must be empty.

If all pass, return `PLAN_CREATE`. This means the supplied precondition set is internally consistent; no venv creation is authorized or executed.

**POST_CREATE:** re-evaluate PRE_CREATE; if it blocks, return its reasons without inspecting created phase semantics, including conditional nullability. Otherwise check created phase binding and result. Creation result must be OBSERVED, operation CREATE_CANDIDATE, exact launcher, target R, matching cycle_id. Nonzero exit stops with `CREATE_FAILED`; termination/ownership UNKNOWN stops before considering another action. No install may be proposed on either failure. If result is not clean, nodes/runtime/layout may be null and must not be required to manufacture a success. Only after reaching this phase with clean result require nodes/runtime/layout non-null; any null then yields exactly INPUT_INVALID:input, without deeper postdata checks. Existing or partial candidate is preserved without cleanup. OBSERVED pre.target yields only TARGET_COLLISION for that subject; it is not additionally examined as a valid pre-create node.

After a clean result, require complete current nodes for the PRE_CREATE set plus directory prefixes through R, `R/Scripts`, `R/cache`, and FILE `R/Scripts/python.exe`. Parent/launcher/lock/manifest object_ids from pre must be unchanged. Runtime must match expected values and candidate_python, prefix R, base_prefix equal pre.launcher_runtime.base_prefix, system_site_packages=false. Each proposed cache/scratch leaf is either MISSING (safe path proposal) or an OBSERVED nonlink DIRECTORY, with observed identity distinct from all other paths in that snapshot. All existing ancestors must be OBSERVED nonlink directories; the optional `R/cache` node may instead be MISSING only if both its leaves are MISSING. Their supplied absence then refers to the same first missing ancestor; a present child below a missing ancestor is LAYOUT_MISMATCH. This allows an ordinary newly created venv without creating cache directories in the pure guard. R and R/Scripts may not be missing. DENIED/UNKNOWN ancestor or leaf blocks. Newly observed cache/scratch directories must be disjoint by path and object_id; any kind/link/alias mismatch stops. Candidate existence is required here, and is not treated as a fresh pre-create collision. Passing yields `PLAN_INSTALL` only.

**POST_INSTALL:** re-evaluate PRE_CREATE and POST_CREATE; stop on the first blocker without evaluating installed phase semantics. Otherwise check installed phase binding and result. Install result must be OBSERVED, operation INSTALL_LOCKED_WHEELS, exact candidate_python, target R, matching cycle_id, exit0, confirmed ownership/termination. Nonzero exit yields `INSTALL_FAILED`, with no automatic second invocation. Only after reaching this phase with clean result require nodes/runtime/layout/lock_pin/wheel_pin/installed_set non-null; any null then yields exactly INPUT_INVALID:input. On clean result require the same complete current node set and layout checks as POST_CREATE; every node observed in created remains present with the same object_id, and a previously absent cache leaf may become a new nonlink directory. Runtime must still match. Supplied current lock/wheel pins must equal section2; installed_set must report74 locked distributions and zero mismatches. This is a supplied package comparison summary, not native import/ABI/DLL/pip-check evidence established by the evaluator. Passing yields `PLAN_REVIEW_PREPARATION`; it never proposes OCR/native execution or production use.

Unknown result state, unknown ownership/termination, explicit MISSING evidence for a required object, malformed stage chain, version/arch mismatch, ancestry/link/collision/pin/layout failure all fail closed. A current snapshot cannot be replaced by saved cfg, a historical PASS, expected pins alone, or a later caller PASS.

## 5. Deterministic output and reason order

```text
PreparationPlan = {
  contract_id: <fixed>, candidate_id: <fixed>, stage,
  verdict: BLOCKED | PLAN_CREATE | PLAN_INSTALL | PLAN_REVIEW_PREPARATION,
  reasons: list[{code, subject}],
  next_step: NONE | CREATE_REQUIRES_SEPARATE_PACKET |
             INSTALL_REQUIRES_SEPARATE_PACKET | SUBMIT_PREPARATION_FOR_REVIEW,
  evidence_scope: CALLER_SUPPLIED_CONSISTENCY_ONLY,
  execute: false, cleanup: NONE, partial_candidate: KEEP_IF_PRESENT,
  registered: false, qualified: false, available: false, admission: false
}
```

BLOCKED has next_step NONE. Passing verdicts map respectively to the other three next_step constants. Passing reasons is empty. First perform global structural/stage-shape validation as defined in section3; a failure returns BLOCKED with exactly `{code:INPUT_INVALID, subject:input}` before phase evaluation. Echo stage only if it is valid, otherwise stage=null. Do not echo hostile IDs/paths. After that, evaluate fixed identity/path gates and required phases in order. Within each reached phase check its semantic binding, then its result gate where applicable, then clean-result conditional non-null requirements, then remaining postdata checks. A reached conditional-null violation returns exactly INPUT_INVALID:input; it does not override any earlier phase blocker, because an unreached phase is not examined. Collect other applicable reasons in the earliest blocking phase, deduplicate `(code,subject)`, and sort by the following numeric order then ASCII subject. Missing value prevents deeper value checks for that fact. Failed/unknown Result prevents conditional-null and deeper post-action checks. This avoids spurious runtime errors when no successful creation/install was observed. Global structural errors such as an unknown key or malformed supplied non-null Fact still take precedence over semantic phase blockers; result-dependent nullability is explicitly excluded from that global check.

| Order | Code | Condition |
| --- | --- | --- |
| 1 | IDENTITY_MISMATCH | contract/candidate/baseline constant mismatch |
| 2 | PATH_INVALID | noncanonical path syntax |
| 3 | PATH_MISMATCH | a path differs from its fixed role, including contained sibling |
| 4 | CHAIN_MISMATCH | cycle/ref/operation/executable/target binding differs |
| 5 | EVIDENCE_DENIED | required fact is DENIED |
| 6 | EVIDENCE_UNKNOWN | required fact is UNKNOWN |
| 7 | EVIDENCE_MISSING | required fact is MISSING except allowed absent target/leaf |
| 8 | TARGET_COLLISION | pre.target is OBSERVED, regardless of value.kind |
| 9 | NODE_SET_MISMATCH | unexpected/missing subjects or wrong required node kinds |
| 10 | LINK_OR_ALIAS | reparse, resolved-path mismatch, hardlink count or duplicate object_id |
| 11 | IDENTITY_CHANGED | protected parent/file or candidate node identity changed across phases |
| 12 | OVERLAP_UNRESOLVED | pre.quiescence is false |
| 13 | RUNTIME_MISMATCH | executable/version/platform/bits/prefix/base_prefix/site-packages differs |
| 14 | LOCK_PIN_MISMATCH | lock hash/size/count differs |
| 15 | WHEEL_PIN_MISMATCH | manifest hash/count/total/mismatch summary differs |
| 16 | LAYOUT_MISMATCH | cache/scratch containment, separation or node kind differs |
| 17 | RESULT_UNCONFIRMED | action ownership/termination is UNKNOWN |
| 18 | CREATE_FAILED | creation exit nonzero |
| 19 | INSTALL_FAILED | installation exit nonzero |
| 20 | INSTALLED_SET_MISMATCH | count not74 or nonempty mismatch summary |

Subjects are fixed role labels (`identity`, `paths.<role>`, `pre.target`, `created.result`, etc.) or canonical fixed node paths. Use `pre.nodes`/`created.nodes`/`installed.nodes` for set errors, and `pre.binding`/`created.binding`/`installed.binding` for phase ref/cycle errors. A duplicate-object-id group emits one LINK_OR_ALIAS on `<phase>.nodes`, or on `<phase>.layout` if any member is a layout leaf. Individual layout violations use `<phase>.layout.<role>`; individual node violations use the canonical subject path. Compare observed old cache parent/leaf identities as well as mandatory nodes across phases; formerly missing paths may become observed. For a well-shaped result with wrong operation/path, emit CHAIN_MISMATCH instead of treating it as an action outcome. Invalid path syntax takes precedence over same-field mismatch. Identity/path/binding blockers stop that phase's deeper checks. Layout path-map changes produce PATH_MISMATCH; LAYOUT_MISMATCH covers layout node kinds and disjointness. Unexpected node subjects are NODE_SET_MISMATCH, not a reason to observe new paths. No aggregate `verified=true` or qualification status is output.

## 6. Finite synthetic oracle for05

Define F0 as a fully supplied PRE_CREATE fixture: exact section1/2 constants, all required regular nodes with distinct fake object_ids, target MISSING, expected launcher Runtime, quiescence true, exact lock/wheel pins with zero mismatch, synthetic refs and one cycle_id. F1 adds a clean bound creation result and complete post-create nodes/runtime with unchanged old node identities and all three layout leaves MISSING. F2 adds a clean bound install result, the same current identities/layout, current pins and installed count74 with zero mismatch. Fake values are not observations of this repository. Node object_ids and base_prefix are printable fake labels/paths; base_prefix must be different from `P/.venv` and R. All cases below are **specified, NOT_RUN by02**.

| Case | One change from fixture | Exact expected verdict/reasons |
| --- | --- | --- |
| 01 | F0 PRE_CREATE | PLAN_CREATE / [] |
| 02 | F1 POST_CREATE | PLAN_INSTALL / [] |
| 03 | F2 POST_INSTALL | PLAN_REVIEW_PREPARATION / [] |
| 04 | F0 uses registered ID as candidate ID | BLOCKED / IDENTITY_MISMATCH:identity |
| 05 | F0 target OBSERVED ordinary DIRECTORY | BLOCKED / TARGET_COLLISION:pre.target |
| 06 | F0 target DENIED | BLOCKED / EVIDENCE_DENIED:pre.target |
| 07 | F0 target UNKNOWN | BLOCKED / EVIDENCE_UNKNOWN:pre.target |
| 08 | F0 omits input.pre.target | BLOCKED / INPUT_INVALID:input |
| 09 | F0 pre.nodes omits C:/Dev observation | BLOCKED / NODE_SET_MISMATCH:pre.nodes |
| 10 | F0 C:/Dev is reparse=true | BLOCKED / LINK_OR_ALIAS:C:/Dev |
| 11 | F0 C:/Dev fact is MISSING | BLOCKED / EVIDENCE_MISSING:C:/Dev |
| 12 | F0 paths.candidate is P plus suffix-lookalike outside root | BLOCKED / PATH_MISMATCH:paths.candidate |
| 13 | F0 paths.candidate includes /../ | BLOCKED / PATH_INVALID:paths.candidate |
| 14 | F0 paths.scratch equals model_root | BLOCKED / PATH_MISMATCH:paths.scratch |
| 15 | F0 launcher version3.12.14; separate variants machineARM64 or bits32 | BLOCKED / RUNTIME_MISMATCH:pre.launcher_runtime in each variant |
| 16 | F0 lock.sha256 changed to64 zeroes | BLOCKED / LOCK_PIN_MISMATCH:pre.lock_pin |
| 17 | F0 wheel_pin UNKNOWN; separate variant artifact_count73 | BLOCKED / EVIDENCE_UNKNOWN:pre.wheel_pin; WHEEL_PIN_MISMATCH:pre.wheel_pin respectively |
| 18 | F0 quiescence false | BLOCKED / OVERLAP_UNRESOLVED:pre.quiescence |
| 19 | F1 create exit1, nodes/runtime/layout null | BLOCKED / CREATE_FAILED:created.result; no install plan |
| 20 | F1 create termination UNKNOWN, nodes/runtime/layout null | BLOCKED / RESULT_UNCONFIRMED:created.result; KEEP_IF_PRESENT |
| 21 | F1 candidate Runtime executable is launcher | BLOCKED / RUNTIME_MISMATCH:created.runtime |
| 22 | F1 parent_ref differs | BLOCKED / CHAIN_MISMATCH:created.binding |
| 23 | F1 R object's resolved_path differs | BLOCKED / LINK_OR_ALIAS:R (expanded canonical path) |
| 24 | F1 scratch leaf OBSERVED FILE | BLOCKED / LAYOUT_MISMATCH:created.layout.scratch |
| 25 | F1 lock FILE hardlink_count2 | BLOCKED / LINK_OR_ALIAS:lock (expanded path) |
| 26 | F2 install exit1; nodes/runtime/layout/pins/installed_set null | BLOCKED / INSTALL_FAILED:installed.result; KEEP_IF_PRESENT |
| 27 | F2 install ownership UNKNOWN; same null post facts | BLOCKED / RESULT_UNCONFIRMED:installed.result |
| 28 | F2 current R object_id changed | BLOCKED / IDENTITY_CHANGED:R (expanded path) |
| 29 | F2 installed count73 | BLOCKED / INSTALLED_SET_MISMATCH:installed.installed_set |
| 30 | F2 extra input.available=true | BLOCKED / INPUT_INVALID:input |
| 31 | F0 all fixed path comparisons differ in ASCII case only, including resolved_path | PLAN_CREATE / [], output still canonical constants |
| 32 | F0 target DENIED plus lock hash differs | BLOCKED / [EVIDENCE_DENIED:pre.target, LOCK_PIN_MISMATCH:pre.lock_pin] in that order |
| 33 | F1 two present layout DIRECTORY leaves have same object_id | BLOCKED / LINK_OR_ALIAS:created.layout (single alias-group subject) |
| 34 | F1 launcher object_id differs from pre | BLOCKED / IDENTITY_CHANGED:launcher (expanded path) |
| 35 | F1 R/cache MISSING and both cache leaves MISSING, all references bind | PLAN_INSTALL / [] |
| 36 | F1 R/cache MISSING but paddlex_cache OBSERVED DIRECTORY | BLOCKED / LAYOUT_MISMATCH:created.layout.paddlex_cache |
| 37 | POST_CREATE F1, pre.target DENIED and clean created.result, created.nodes/runtime/layout null | BLOCKED / EVIDENCE_DENIED:pre.target; created conditional null check is not reached |
| 38 | POST_CREATE F1, normal pre and clean created.result, created.nodes/runtime/layout null | BLOCKED / INPUT_INVALID:input at the reached created conditional null check |
| 39 | POST_CREATE F1, normal pre and created exit1 with confirmed ownership/termination, created.nodes/runtime/layout null | BLOCKED / CREATE_FAILED:created.result; conditional null check is skipped |

Rows37-39 are the complete-output oracle for correction r1 / R08-ARCH-OCR31210-001. Their top-level/record shapes, keys, basic types, enums, Fact shapes and all other values are structurally valid; installed=null. Start from F1 and apply only the stated changes. The following exact template is instantiated once per row using its sole reason pair; no additional keys/reasons are permitted. It specifies outputs, not results of an executed function:

```json
{
  "contract_id": "ocr31210-preparation-guard-v1-20261009-01",
  "candidate_id": "paddleocr-unified-medium-windows-amd64-cpython31210-candidate-v1",
  "stage": "POST_CREATE",
  "verdict": "BLOCKED",
  "reasons": [{"code": "<row reason code>", "subject": "<row reason subject>"}],
  "next_step": "NONE",
  "evidence_scope": "CALLER_SUPPLIED_CONSISTENCY_ONLY",
  "execute": false,
  "cleanup": "NONE",
  "partial_candidate": "KEEP_IF_PRESENT",
  "registered": false,
  "qualified": false,
  "available": false,
  "admission": false
}
```

Exact substitution37: `EVIDENCE_DENIED`, `pre.target`;38: `INPUT_INVALID`, `input`;39: `CREATE_FAILED`, `created.result`. All three complete outputs, including preserved false flags, are **NOT_RUN**.

05 shall assert the complete output including invariant false flags, next_step, preservation, reason order and repeat-call equality. Reordering node facts must not change a result. Declared nullable postdata fields are structurally valid globally. After reaching a phase with clean result, null required postdata produces INPUT_INVALID; failed/unconfirmed result skips this conditional check, and an earlier blocking phase prevents reaching it at all. Thus earlier-prefix precedence follows global structural validation, not global result-dependent validation. No test may fetch real paths, executable metadata, wheel/model bytes or host facts; synthetic fixture generation is sufficient. Keep the set finite and scoped to the contract. Same fixed source/purpose test cycle: necessary1, maximum2 actual invocations, with failures recorded; renaming/reset cannot renew it and unconfirmed child termination cannot overlap.

## 7. Handoff and subsequent authority

02 changes only this new document and own report/handoff. Existing OCR/Q0 architecture, registered profile, worker registry/API/schema, Backend/admission and locks are unchanged. Full Phase3 ACCEPTED is not reintroduced as a prerequisite for this small source prototype. Existing Phase3 IN_PROGRESS, fullQ0 NO_GO and product12AC NOT_RUN remain unchanged.

PM first routes this delta to existing08 for narrow independent contract review, then adopts accepted bytes/pin before activating existing05.05's exact new worker/ocr and tests/ocr file claims are PM's next intake decision, not claims made here.05 implements pure evaluation and the finite synthetic oracle only, submits source/test pins and actual command/results for08 implementation review and PM preparation acceptance. Acceptance is source/synthetic preparation only.02 does not activate05/08 or issue an install command executor.

Any future creation/install packet separately binds exact source/command/interpreter/root/payload, current authenticated observation method, attempts1/max2, own processes/termination, permissions and preservation boundaries under03/05/PM review. Pure plan success does not replace these requirements or solve TOCTOU. Creation failure/wrong interpreter prevents install; install failure preserves partials and stops. No automatic cleanup/retry/fallback/runtime switch; no deletion is needed here. Existing expired grants, denied access, old UNKNOWN termination/history and DB ownership state cannot be reset through a new candidate ID. Installation/download/model copy/native/host/DB/Docker/services/ACL/admin/ExecutionPolicy/deletion/Git/CommitPush remain outside this activation. Native qualification, model-read resolution, production profile/admission and product acceptance remain subsequent separate work.
