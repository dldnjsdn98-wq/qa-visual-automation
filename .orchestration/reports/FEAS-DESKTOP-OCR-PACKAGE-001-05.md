# FEAS-DESKTOP-OCR-PACKAGE-001 / Windows local OCR package feasibility

- Date: 2026-09-29
- Owner: 05 OCR / Verification Engineer
- Activation: `.orchestration/handoffs/CR-DESKTOP-001-local-adoption-05.md`
- Status: **NOT_READY for packaged implementation/acceptance; READY_FOR_ARCHITECT_INTEGRATION as a conditional feasibility contract.** Package implementation, desktop runtime qualification, release acceptance, dependency adoption 또는 배포가 아니다.
- Adopted boundary: Windows-first installed app, PC별 독립 local PostgreSQL/API/OCR/uploader와 persistent data root. Initial MVP에는 shared server/sync가 없다. Electron + existing React는 conditional shell feasibility baseline이다. Release interaction은 user-pushed version file + matching tag이며 exact file/tag/branch/channel/signing literals는 미선택이다.
- Scope: exact local OCR runtime/model/profile/native inventory contract, redistribution gate, Windows CPU/minimum-OS inputs, PyInstaller proof candidate, immutable job/profile retention, write-free probation, process-tree 300s/2GiB/one-thread와 offline clean-machine evidence plan만 소유한다.
- Branch / commit: null / null.
- Requested model: task registry는 `gpt-5.6-sol` / `high`를 요청한다. Parent assistant의 actual served model identity는 노출·감사되지 않아 **UNVERIFIED**다. Read-only support inventory `01a0ed5d-9c56-7050-9505-f545f934e8d4`는 requested `gpt-5.6-terra/high`, adversarial contract review `01a0ed5d-9d70-71d1-aa85-3a2b27805ff1`는 requested `gpt-5.6-sol/high`이며 actual served identities도 별도 attestation이 없어 **UNVERIFIED**다.
- Execution: tracked source, lock, registered profile, existing report와 task/acceptance metadata를 read-only 조회하고 이 report만 저장했다. Model cache traversal/reacquisition, upstream 재조사, build, export, install, download, native/runtime probe, test, CI/security/config mutation, tag/release, commit/push/deploy는 **NOT_RUN**이다.

## 1. Inputs and exact identities

| Input | SHA-256 | Use in this note |
| --- | --- | --- |
| `AGENTS.md` | `81685cb05fe065037d4bd05d468f8a8785997d2ca98226c68e262c3250bc08e8` | Common scope, no push/deploy/data reset, preserve review gates |
| `docs/prompts/05_ocr_verification.md` | `564238023e5c7ae3de5c4f1fe76ee107394516d4a58b36540ee3e493ebfe8e17` | Role05 ownership and handoff/test boundaries |
| `.orchestration/handoffs/CR-DESKTOP-001-local-adoption-05.md` | `41f4479dfadf132e7cd97d4488b36ba436623b14b315a6d1d9cd51fc9493bb76` | Exact activation and adopted local minimum scope |
| `.orchestration/reports/IMPACT-DESKTOP-OCR-001-05.md` | `b6446b5e61cb1c273fb1c9428ab9f60177fd56b5b38600f5103252478feb7977` | Prior desktop impact and official upstream snapshot |
| `.orchestration/reports/OCR-001-05.md` | `00bd6bad784e49a13201b4022a57bd7661d174c81818fa0c8d21394d4ea56d27` | Owner05 historical runtime/model qualification |
| `.orchestration/reports/OCR-001-05-source-manifest.txt` | file `98ea7e81109668dd073ef4f011b4d4c14eff3eea2a96340a00062f6850050b0a`; source aggregate `058a445d90b7c50897f77f503a31e7dd425ea71f845a70a40666816e3c7a7b94` | Historical 42-file OCR source identity |
| `worker/ocr/requirements-windows.lock` | `b51a4c325caf2bcfb6be89efa20168b77ae60d36ec9db11a2bee383ca67d4da6` | Exact Windows 74-distribution resolution |
| `worker/ocr/requirements-linux.lock` | `8136db6b61b6d4c25e9d433a701ff8397d620cda89b3f18516ab08839fb1b9d3` | Preserved Linux 72-distribution resolution |
| `backend/app/workers/ocr.py` | `b2fed1ebec25069821e3ddcd3f7c7368375dbf810575c232dad005b55a4fd314` | Current parent deadline/claim/finalize and launch shape; static candidate only |
| `backend/app/workers/ocr_containment.py` | `9a47c3348980b4f5d25afafce5407ed067cd974caff2b60b87d2dc5f8228dbd9` | Current Windows Job Object/Linux cgroup containment candidate; unexecuted here |
| `backend/app/workers/ocr_child_environment.py` | `4329d761e0885c40635abe4eba7c1f99114b7dd5ccfc6bb2a52492cad4d757eb` | Child env allowlist and one-thread/network-source controls |
| `backend/app/workers/ocr_runtime.py` | `65507b56d9e4670537879823c4c541b157fb01eaa4e708883e8f10e403a195dc` | Frozen canonical inputs and release admission before source read |
| `backend/app/workers/ocr_admission.py` | `d430b63155b29f7069098ee41ce6780f8cdb83f6dbc3c3e3536db2e0dbd219d6` | Exact release/profile admission assertion candidate |
| `worker/ocr/adapter.py` | `aa052072b25d6c650dfdd732a56f70e826efba94a09852e4d45d80751caac045` | Profile qualification and canonical digest gate |
| `worker/ocr/paddle_engine.py` | `8715c57f9dc8a4b5352ecf1878a19cb3cbbff42fe18635209d23777b27228196` | Package/native/model/runtime validation and actual inference boundary |
| `worker/ocr/profiles/registry.py` | `61b802ce52ee0cca7d6cb7d18d5867f6afb9af15d69a58ad634ded5d4aad8f31` | Platform-specific AVAILABLE/UNAVAILABLE registry behavior |

Current Backend files are another owner's working-tree source and may still require their own review. Their hashes pin only what this static feasibility note inspected; they are not adopted release bytes or proof that the candidate implementation passed tests.

## 2. Feasibility disposition

**Conditional GO for a separately activated Windows x64 PyInstaller one-folder proof; current package state is NOT_READY and implementation/release acceptance is NO-GO.** The existing OCR algorithm, exact profiles and frozen inputs can be reused, but the current qualification venv/wheelhouse/model cache cannot become an installer payload. A release builder must create a new immutable, signed, fully inventoried runtime/model payload from exact inputs and qualify that packaged payload on selected clean Windows machines.

The first update cut shall conservatively freeze all of the following across N→N+1: PG/schema compatibility chosen by Owner03, queue wire-v1 owned by Owner06, CPython/OCR package tuple, both Windows profile IDs/digests, model bytes/options, adapter/result schemas, 300s/2GiB/one-thread policy and no-network behavior. A first-cut release fails eligibility if any OCR field changes. Later profile/runtime/model change requires a new profile identity and either exact old payload retention/routing for old nonterminal jobs or activation block until those jobs drain; no silent reinterpretation is allowed.

## 3. Exact Windows payload inventory contract

The qualified direct tuple is CPython 3.12.14, PaddleOCR 3.7.0, PaddlePaddle CPU 3.3.1, `paddlex[ocr-core]` 3.7.2, `opencv-contrib-python` 4.10.0.84, RapidFuzz 3.14.6 and RFC8785 0.1.4. `requirements-windows.lock` closes 74 distributions; the registered profiles record each distribution's exact name/version/wheel filename/byte size/SHA-256. Windows adds `colorama==0.4.6` and `tzdata==2026.4` relative to the 72-entry Linux lock. Platform-specific wheel hashes differ where native wheels differ.

| Payload group | Required immutable contents | Release manifest requirement | Current status |
| --- | --- | --- | --- |
| Interpreter/stdlib | Exact CPython 3.12.14 x64 runtime, stdlib/encodings, extension modules and runtime redistributables actually loaded | Relative path, kind, bytes, SHA-256, origin, license/notice ID, PE architecture; no ambient system Python fallback | **UNBUILT / NOT_RUN** |
| Python closure | All 74 Windows locked distributions and needed `.dist-info`; exactly one `opencv-contrib-python` distribution | Lock hash plus every packaged file hash; preserve metadata needed by `importlib.metadata.version()` | Existing lock/profile evidence only; packaged closure **UNKNOWN** |
| OCR code/data | `worker/ocr`, `worker/verification`, schemas, registered profiles and contained child entrypoint | Source commit, source manifest hash, adapter/schema versions and package-data list | Source exists; packaged resource access **NOT_RUN** |
| Windows native closure | Paddle/OpenCV/Numpy/Pillow/PDFium/Crypto and transitive `.pyd`/DLL files, CPython DLL, MSVC/UCRT or selected system prerequisites | Every PE file path/hash/machine/import closure, source component, license/NOTICE; extra/unresolved DLL is failure | Closure **UNKNOWN**; no packaged PE scan |
| Models | Detector plus unified/Korean recognizers as immutable read-only files, never first-run downloads | Exact relative path, size, SHA-256, source URL, revision, model/license evidence; no mutable `latest` alias | Historical qualified bytes exist; distributable release payload **UNBUILT** |
| Admission/profile map | Release ID and exact `profile_id ↔ canonical profile digest ↔ runtime manifest digest ↔ model-set digest` mapping | Hash-covered by authenticated release metadata and revalidated at activation | Current admission source binds release ID to profiles only; full release envelope integration pending02 |
| Licenses/SBOM | CPython, PyInstaller bootloader/hooks, all 74 distributions, native binaries, model weights, fonts if shipped, build tools if redistributed | Machine-readable SBOM plus human notices/source-offer records and approval disposition | Core-six historical evidence exists; full closure and rights **UNKNOWN** |

The payload verifier must reject duplicate normalized paths, absolute/parent traversal, case-colliding Windows paths, symlinks/reparse points not explicitly allowed, missing/extra executable/native/model files, size/hash mismatch, wrong PE architecture, unlisted native dependency and a mutable or writable release root. Writable Paddle/temp/cache paths belong in per-PC data/cache space outside release slots and cannot replace the immutable model root.

### Model and profile pins

| Model archive | Historical archive bytes | Historical SHA-256 | Production use |
| --- | ---: | --- | --- |
| `PP-OCRv6_medium_det` | 62,279,680 | `144d0621e059566e5086e228829171591c144c2deb07b2dad4962214fbabfcf7` | Both profile families |
| `PP-OCRv6_medium_rec` | 76,851,200 | `4eecc1c6a4623765042e6fc15446da0da110b7d875b6b72b2d351d2b2dbd4da6` | en/ja/zh-Hans/zh-Hant |
| `korean_PP-OCRv5_mobile_rec` | 13,680,640 | `a6261f800ad335aa6ef77b6f7c4dcedfd5e11b95f4d70982d41ee31c2ace5e66` | ko |

Archive total is 152,811,520 bytes. Historical model manifest is 23 files / 152,769,632 bytes; the three production models require 9 unique extracted files / 152,767,427 bytes. These are source/qualification sizes, not installer, installed or delta-size claims.

| Windows profile | Canonical RFC8785 digest | Registered source file SHA-256 |
| --- | --- | --- |
| `paddleocr-unified-medium-windows-amd64-cpython312-v1` | `39917d5bf35cd7b538ecd38db6f5c26604cda8370faae0069aa1acc1d2bde916` | `f73d83fa82d15cc27aff79c8f9e7b25f34782ae6db12d68f2c64490c9fee467e` |
| `paddleocr-korean-medium-windows-amd64-cpython312-v1` | `00300d2aebd8097cba3879f8f35cae888c3e7a6b0abd3f426b654e5d7201c679` | `cce0193c3a7737ba05ca34c481cd9b8caa6515d75bd53fc1b87ba2189d9b32ad` |

The registered file hash and canonical profile digest are intentionally different identities. The runtime and release contract use the canonical digest; source inventory additionally records the file hash.

## 4. Redistribution and license gate

Historical profiles label the selected model artifacts Apache-2.0 and cite PaddleX release-3.7 LICENSE evidence. Historical owner evidence also covers the six direct Python packages on both OSes. Neither fact proves that a signed desktop installer may redistribute every exact model weight, native DLL, CPython component and all 74 transitive distributions. Public availability and successful download are not release authorization.

Before any build is eligible for external distribution, the owner-approved inventory must record, per component: exact version/tag/commit or binary digest, official source, license text hash, copyright/NOTICE, native/transitive relationship, modified/unmodified status, required source offer/relinking terms, model-weight redistribution terms and selected/rejected rationale. Unknown or conflicting rights block copying into the release payload.

Packaging tool observations are attributed to the prior owner05 official-source snapshot, not re-researched here:

| Candidate | Exact observed identity | OCR-specific disposition |
| --- | --- | --- |
| PyInstaller | `v6.22.3`, commit `ecd7993d65c43b254f4e3f718e36d5b4a70a3ed5`; GPL-2.0-or-later with Bootloader Exception, runtime-hook Apache/MIT components | **First proof candidate**. CPython 3.12/Windows support and established native collection are promising. Exception does not cover third-party/model obligations. |
| Nuitka | tag `4.2.2`, commit `2050236e00d3ae2ec6203453e5d0c79d0a8e0d9a`; AGPL-3.0 + Runtime Library Exception 1.0 | Secondary proof only if PyInstaller fails; compiler/toolchain and copyleft boundary add cost. |
| Briefcase | `v0.4.5`, commit `10d54df7d2ad64a17c07f194cecc9b037d68f5da`; BSD-3-Clause | Lower-priority whole-app packaging comparison; Paddle/OpenCV sidecar closure is unproved. |
| PyOxidizer | `0.24.0`, commit `42513bf0417cf61bf879be7360d55ae3d3bf2637`; MPL-2.0 | Excluded from current shortlist on older release/maintenance evidence and embedding uncertainty. |

## 5. Windows CPU, OS and host compatibility inputs

Historical Windows evidence is **Windows 11 x64 with CPython 3.12.14**, not an adopted minimum OS/CPU. Registered wheels/profile IDs are `win_amd64`/`Windows-AMD64`; x86, ARM64 and emulation are not qualified. Linux Debian 13 x86-64/glibc 2.41 evidence and `libgl1`/`libglib2.0-0t64`/`libgomp1` obligations remain preserved but do not define the initial Windows target.

| Input PM must select or engineering must qualify | Current evidence | Release consequence while unknown |
| --- | --- | --- |
| CPU architecture | x86-64/AMD64 only in Windows wheels/profiles | Build matrix cannot include ARM64/x86; wrong architecture rejected |
| Minimum CPU ISA/model | Package filenames do not establish Paddle/OpenCV kernel ISA floor; historical host CPU is not an approved baseline | Oldest supported CPU and representative low-end CPU actual inference required |
| Minimum Windows version/build/edition | Windows 11 x64 historical pass only | Installer/API/Job Object/native-runtime support claim prohibited |
| CPython ABI | Exact CPython 3.12.14 qualification; package metadata allows 3.12 family but evidence is exact | First proof pins 3.12.14; another patch needs explicit requalification/disposition |
| Install scope/rights | Per-user vs per-machine, admin/UAC, service/logon owner unresolved | Path/ACL and updater ownership cannot be finalized |
| Filesystem/security environment | NTFS/reparse/path-length, antivirus/EDR quarantine and in-use-file behavior untested | Atomic slot activation and native DLL load claims remain NOT_RUN |
| Disk/memory floor | Source wheel+model bytes are about 373 MB decimal before interpreter/unpacked native files; rollback needs at least two complete slots | Installer/installed/update peak disk and whole-app memory claims prohibited |

## 6. PyInstaller proof shape and current integration gaps

The smallest proof uses a **one-folder** PyInstaller sidecar with external immutable model directory. One-file is excluded from the first proof because extraction/bootstrap can create additional processes and mutable temp state; current Windows containment installs `ActiveProcessLimit=1` before resume and treats more than one active process as unavailable. A one-file result can be reconsidered only if its exact process tree and immutable extraction behavior satisfy the same contract.

The proof must preserve `.dist-info` required by `importlib.metadata.version()`, profile/schema package resources, Paddle dynamic imports and native DLLs, exactly one OpenCV distribution, explicit UTF-8 behavior and the no-network environment. Models should remain ordinary hash-addressable files inside the release slot or a same-trust-chain model pack; embedding them into an opaque executable prevents the existing path/size/hash verifier from operating unchanged.

Current `OCRRunner` launches `sys._base_executable`/`sys.executable` with `-I -S`, a source `ocr_source.py` path and `sysconfig` purelib/platlib paths (`backend/app/workers/ocr.py:76-91`). That is not a packaged-sidecar launch contract and assumes a base Python/source/site-packages layout that a frozen executable need not preserve. The eventual implementation must use an absolute trusted real executable, avoid venv redirectors and shell lookup, and prove that PyInstaller's executable is directly compatible with the Job Object containment path. No source edit is authorized in this task.

## 7. Write-free probation and activation boundary

Probation runs before any OCR claim, screenshot read, model inference, DB/schema/queue write or active-slot switch. It reads only the staged release and authenticated metadata.

| Stage | Allowed evidence | Forbidden action / failure result |
| --- | --- | --- |
| `STAGED_UNTRUSTED` | Place bytes in a new inactive slot owned by updater | No execution/import/claim; never add to active search paths |
| `AUTHENTICATED` | Verify version-file/tag/commit/platform identity, signature/TUF metadata, release and artifact digests | Mismatch, downgrade/freeze, wrong channel/OS/CPU blocks stage |
| `STATIC_PAYLOAD_VERIFIED` | Bounded read of manifest and every payload byte; path/case/reparse checks; PE/ZIP metadata and import-table architecture scan; profile JCS digest; model/package file size/hash; license/SBOM completeness | No `LoadLibrary`, Python import, installer hook, OCR child, DB connection or writable cache. Any missing/extra/unknown component blocks stage |
| `NATIVE_PROBE_REQUIRED` | Separate later-authorized contained process may import `cv2`, Paddle and required extensions with network disabled and disposable cache, while claiming no job and reading no screenshot | This is code execution, not write-free probation; it is **NOT_RUN** and cannot be inferred from static PE scans |
| `OCR_QUALIFICATION_REQUIRED` | Separate later-authorized contained synthetic fixtures verify both profiles, 300s/2GiB/one-thread, fail-closed cases and clean shutdown | No production/QA screenshot or job claim. **NOT_RUN** |
| `ACTIVATABLE` | Supervisor/Owner03/06 compatibility and quiescence gates all pass; release is revalidated immediately before switch | Static or native proof alone never authorizes activation |

`backend/app/workers/ocr_admission.py` already provides a bounded hash-pinned JSON assertion for release ID, worker target and exact profile digests. It does not by itself authenticate the release, runtime/model file graph, DB/schema or queue compatibility. Architect02 must bind its digest and fields to the authenticated release envelope; the supervisor must supply immutable paths and exact release identity.

## 8. 300s / 2GiB / one-thread process-tree contract

Current source statically shows: the 300-second productive deadline starts inside claim acquisition (`backend/app/workers/ocr.py:304-313`) and is reused through metadata load, OCR/verification and pre-finalize checks; final DB settlement has a separate bounded 15-second window (`backend/app/workers/ocr.py:324-327`). The child environment pins OMP/MKL/OpenBLAS to one and the engine sets Paddle's inference-thread flag (`backend/app/workers/ocr_child_environment.py:4-12`, `worker/ocr/paddle_engine.py:315-341`). Windows containment creates the primary process suspended, assigns an unnamed non-breakaway Job, sets one active process, 2GiB job-memory plus hard working-set maximum, validates limits before resume and terminates the owned Job on cleanup (`backend/app/workers/ocr_containment.py:630-716`). These are source properties, not executed desktop evidence.

The 300-second bound is parent monotonic supervision, not a Windows kernel process-tree CPU/wall-time limit. If the parent stalls, the Job does not independently enforce 300 seconds. Windows accounts one direct process working set plus Job private commit and rejects extra active processes; Linux charges the dedicated runner parent, DB threads, child and descendants to the cgroup. These are different accounting scopes and cannot be presented as equivalent child-tree RSS evidence. Environment/engine thread values are a deterministic configuration contract, not hard enforcement or observation of actual native thread count.

| Required proof | Pass condition | Fail-safe outcome |
| --- | --- | --- |
| Pre-work ownership | Exact packaged executable is created suspended, assigned to expected Job, effective limits and single-process count verified before resume | `ENGINE_UNAVAILABLE`; no claim-side inference and no fallback launch |
| Whole-attempt 300s | Claim/metadata/child OCR+verification/pre-finalize stays within one monotonic 300s budget; no recovered claim receives a new budget | Terminate owned Job; no partial result; durable retry/failure follows live fence |
| Hard 2GiB | Job memory and hard working-set settings remain ≤2GiB; denial/notification/observation uncertainty is sticky; peak/process accounting retained | `ENGINE_RESOURCE_LIMIT` or quarantine; never accept sampled-RSS-only success |
| Tree/process policy | `ActiveProcessLimit=1`; no bootstrap, helper or escaped descendant; active count returns zero after stop | Retain handle/quarantine on unproven cleanup; do not start another OCR child |
| One inference thread | Env values plus Paddle flag are one; actual packaged execution records native thread observations as well as policy and proves no concurrent inference operation | Qualification fail; configuration alone is insufficient and no broader CPU claim is made |
| Publication fence | Output is accepted only after contained process stop and final memory recheck; result profile digest equals frozen run | No stale/partial rows; unresolved DB/fence result quarantines runner |

The clean-machine proof must use the eventual Electron/local supervisor and packaged sidecar on the selected minimum Windows/CPU matrix. It must inject timeout, memory denial, child crash, launch failure, profile/model corruption, missing native DLL, wrong architecture, file lock/antivirus interference and supervisor crash/restart. Evidence must include release/profile/runtime/model identities, Job/accounting state before work and before/after stop, monotonic timestamps, process-tree membership, peak/denial counters, job/fence state and proof that no partial OCR/verification result was published. Existing Windows peak RSS and threshold assertions do **not** prove this contract.

## 9. Update, profile retention and rollback

The current durable job identity is `profile_id/profile_digest/canonical profile`; it does not include release ID, slot ID, runtime artifact digest or model-pack identity (`backend/app/models/verification.py:141-149`). Current admission checks whether the **current** release allows a profile ID/digest (`backend/app/workers/ocr_admission.py:111-163`), then the child always uses the current interpreter and `QA_OCR_MODEL_ROOT`. It cannot select retained N runtime/model bytes. Keeping an old digest in admission is therefore insufficient. Removing it makes the old job fail closed as `ENGINE_UNAVAILABLE`; it does not route the job to N.

The current generation/token/lease fence prevents a stale job attempt from publishing and verifies frozen result digests (`backend/app/services/verification_jobs.py:241-315`). It contains no release/update generation and does not prove that the worker executing a valid fence uses the intended slot. Architect02's integrated contract must add an activation epoch/slot authority outside the v1 job protocol, and the supervisor must prevent any runner from claiming across an uncommitted slot transition.

### Closed activation state machine and owner interfaces

| State | Entry / permitted action | Required owner interface | Exit or failure disposition |
| --- | --- | --- | --- |
| `N_ACTIVE` | N is authenticated active slot; claims allowed only for N-admitted profile map | 02 supplies active slot/release epoch;03 supplies claim gate;04 supplies exact packaged executable/path;05 supplies payload graph;06 reports queue compatibility | Update request moves only to isolated staging; persistent data remains external |
| `N_PLUS_1_STAGED` | Downloaded bytes remain inactive and non-executable; static write-free probation from section 7 | 02 verifies release/version/tag/commit/TUF identity;05 verifies runtime/profile/model/SBOM graph | Any mismatch deletes/quarantines staging per updater policy without changing N; deletion itself is outside this task |
| `CLAIMS_CLOSED` | Stop new OCR claims before active-slot mutation |03 atomically closes global OCR claim gate and returns gate generation; existing per-job lease/token remains unchanged | Gate uncertainty keeps N active and blocks activation |
| `DRAINING` | Wait boundedly for active OCR child and unsettled parent DB operations; forced stop uses owned containment |03 reports active fence/DB-operation settlement;05 reports child stopped or quarantined;06 coordinates all-producer/update quiescence | Unproven child/DB cleanup blocks activation; no partial publication |
| `REFERENCE_CHECK` | Query all nonterminal `PENDING/RUNNING/RETRY_WAIT` jobs by profile digest and map each to an exact payload |03 returns authoritative profile-reference set;05/02 resolver proves slot/runtime/model graph availability | First cut requires identical OCR set. Later mismatch retains exact N route or blocks activation; admission-only match is failure |
| `PROBATION_STATIC` | Revalidate authenticated metadata and all staged bytes without claim, inference, DB/queue write or active-pointer change |02 owns trust/slot state;04 exposes updater boundary;05 runs bounded static verifier | Failure returns to `N_ACTIVE` with claims reopened only after03 confirms no transition occurred |
| `PROBATION_NATIVE` | Separate later-authorized no-claim contained import probe, followed by synthetic OCR qualification when required |04 launches exact sidecar through supervisor;05 owns native/resource evidence;03 provides no DB credentials/claim path | This state is **NOT_RUN**. Failure keeps N active and staged N+1 non-activatable |
| `ACTIVATING` | Revalidate after any prolonged staging; atomically switch active pointer and activation epoch while claims remain closed |02 owns one atomic slot authority and journal;04/updater performs switch;03/06 verify persistent paths untouched | Partial/uncertain switch enters operational hold; never allow both epochs to claim |
| `N_PLUS_1_WRITE_PROBATION` | First startup performs only integrated owner-approved compatibility checks; application writes remain blocked until03/06 authorize them |03 owns schema/job write permission;06 owns spool mutation permission;05 allows OCR claims only after exact payload route resolves | Failure before committed writes switches back to verified N. After incompatible write, automatic rollback is prohibited |
| `N_PLUS_1_COMMITTED` |03/06 commit write compatibility and reopen claims for the new activation epoch |03 provides claim gate generation and schema state;02 records known-good/rollback eligibility | N remains retained while rollback or profile references require it |
| `ROLLBACK_N` | N trust metadata/payload remain valid and03/06 declare DB/job/queue readability |02 atomic pointer authority;03/06 data compatibility;05 N payload resolver | No DB reset, profile conversion or stale-spool rollback; incompatibility enters hold |
| `RETIRE_N` | Authoritative nonterminal profile references are zero, rollback window ended and retained provenance policy permits retirement |03 reference proof;02 retention/journal;05 runtime/model/SBOM identity;06 queue compatibility | Any reference or uncertain proof forbids retirement |

| Transition | Required disposition |
| --- | --- |
| First N→N+1 cut | Exact OCR runtime/profile/model/schema set must equal N. Any delta blocks first-cut eligibility. Release wrapper changes still require packaged regression and rollback proof. |
| Idle activation | Stop new OCR claims, establish no active child/parent DB operation, revalidate staged payload immediately before atomic slot switch, retain N known-good slot. |
| Running OCR | Prefer bounded drain. If forced stop occurs, terminate owned tree, publish no partial output and settle/retry only through existing fence semantics before switch. |
| Nonterminal old-profile jobs | Minimum implementation blocks activation until drained. A future multi-version implementation may activate only with exact `profile_digest → retained runtime/model slot` routing evidence and no mutable aliases. |
| New package/model/options/schema | New profile identity/digest and full qualification. Never overwrite bytes behind an existing profile ID. |
| Rollback | Allowed only when old slot remains verified, Owner03 confirms DB/job/schema readability, Owner06 confirms queue/spool compatibility, and every referenced profile resolves to exact retained payload. |
| Cleanup | Delete no old OCR slot/model pack until Owner03 proves zero nonterminal references and the adopted rollback/retention window ended. Retained result provenance may extend policy further. |

`VerificationRun` stores canonical profile bytes and digest, and result finalization checks the frozen digest. That preserves identity but not executable/model availability. Release metadata and supervisor routing must add the durable `profile digest → payload slot/runtime manifest/model-set` mapping. For MVP, activation block is smaller and safer than introducing a multi-version OCR dispatcher. This report does not modify the v1 DB/job schema or queue protocol; 02/03/04/06 provide the interfaces listed above.

## 10. Separately authorized executable proof plan — all NOT_RUN

| Proof | Proposed controlled environment / command shape | Required result |
| --- | --- | --- |
| Reproducible build | Clean Windows x64 CI runner; network denied after exact signed inputs are staged; CPython 3.12.14; reviewed spec; `python -m PyInstaller --clean --noconfirm --distpath <empty-staging> --workpath <empty-work> <reviewed-one-folder-spec>` | Two independent builds either byte-identical or differ only in explicitly normalized/signed fields with reproducible content manifest; exact provenance captured |
| Static payload audit | New bounded verifier over `<staging>/release-manifest.json` and payload root, before any execution | All paths/sizes/hashes/PE architecture/import closure/profile/model/license records exact; missing/extra/collision/reparse rejected |
| Native no-claim probe | Selected clean Windows VM, network disabled, disposable writable cache, packaged executable under actual Job containment; no DB credentials and no screenshot | `cv2`, Paddle, PaddleOCR/native imports and `paddle.utils.run_check()` pass; zero job claims/inference; one process and clean stop |
| Offline synthetic OCR | Same VM, local models only, five synthetic locales and both profile families, no browser/system Python/model network | Exact text/verification, profile digests, 300s/2GiB/one-thread, no HighGUI/network fallback, complete clean stop |
| Fault/resource matrix | Inject deadline, >2GiB allocation attempt, extra process attempt, corrupt/missing model/DLL/profile, wrong arch, in-use file and supervisor interruption | Explicit safe code, no partial publication, owned tree stopped or quarantine, last-known-good slot untouched |
| Update/rollback | Installed N with persistent per-PC data outside slots; stage N+1 same-profile cut, then profile-change negative case | Same-profile cut activates after revalidation/drain; profile delta blocks without retention evidence; N rollback preserves DB/screenshots/results/queue/settings |

These command shapes require new reviewed build spec, payload verifier and probe interface; none exists as an accepted desktop tool yet. Their absence is a blocker, not a reason to run ad hoc commands or repurpose qualification caches.

## 11. Commands actually performed and status

Read-only PowerShell commands used `Get-Content`, `rg`, `Get-FileHash`, `Test-Path` and `ConvertFrom-Json` against the explicit files above. The support inventory independently read the same named tracked files/reports and reported lock counts, exact tuple/profile identities and historical boundaries; PM separately recorded it as interim owner-support provenance. No cache directory enumeration was used for this report. Static observations PASS only as document/source extraction; they do not validate executable behavior.

| Check | Result |
| --- | --- |
| Activation/task/role/source identity read | **PASS — read-only** |
| Windows/Linux lock counts and hashes from tracked files | **PASS — read-only** (`74` / `72`) |
| Registered Windows profile identity/file hash/canonical digest extraction | **PASS — read-only** |
| Current containment/admission/frozen-profile source inspection | **PASS — static only** |
| PyInstaller build/PE audit/native load/offline OCR | **NOT_RUN — not activated; no dependency installed** |
| Windows min-OS/CPU/process-tree qualification | **NOT_RUN — target inputs unselected** |
| Update/rollback/old-profile retention | **NOT_RUN — no desktop runtime** |
| License/advisory/SBOM/model redistribution approval | **NOT_RUN / UNKNOWN** |

## 12. Blockers and handoff

1. User/PM must select CPU architecture and minimum Windows version/build; current evidence supports only historical Windows 11 x64, not the minimum.
2. Architect02 must bind release/tag/version/commit and authenticated metadata to one exact OCR runtime/profile/model/admission graph and retain activation-time revalidation.
3. Owner03 must provide the durable set of nonterminal profile references, claim-stop/drain state and DB/schema rollback compatibility. Owner06 must provide queue-v1 quiescence/compatibility. Role05 does not redesign either protocol.
4. A reviewed PyInstaller v6.22.3 one-folder spec, packaged entrypoint, bounded static verifier and no-claim probe interface need separate implementation activation.
5. Full 74-distribution/native/CPython/PyInstaller/model license and security inventory, including exact model-weight redistribution permission, remains unresolved. Unknown rights block release.
6. Independent Reviewer08 gate and PM promotion remain required after Architect02 integrates all four owner notes. AC-DESKTOP-01..08 and AC-P3-01..04 remain **NOT_RUN**.

Review requested: Architect02 integrates this exact contract into `ARCH-DESKTOP-CONTRACT-001`; Reviewer08 reviews only after the complete pinned package and explicit PM activation. This report does not activate source work or desktop acceptance.
