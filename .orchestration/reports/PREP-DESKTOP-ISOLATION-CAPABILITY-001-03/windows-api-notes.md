# PREP-DESKTOP-ISOLATION-CAPABILITY-001 — role03 Windows API notes

2026-10-01 KST. Authorized disjoint subagent slice; difficulty high; requested `gpt-6.1-sol/high`; actual model/reasoning **unverified**. This new file is the only owned output. The parent owns the final capability report, candidate probe and handoff. No fixture, API binding, runtime qualification or phase activation is authorized by these notes.

## Decision and limits

**NO_ADMISSIBLE_ROUTE for the proposed handle-only scheme that must keep all 172 independently mutable junction entries stable throughout child execution with at most 32 live handles.** Holding the fixture root or a physical target is not a recursive namespace lock. Serially validating aliases and releasing their guards leaves previously validated entries mutable. Guarding every distinct junction object individually already requires 172 handles, before physical ancestors, followed targets, source/destination streams and other resources. This is a lower bound for that protection strategy, not a theorem that every Windows isolation mechanism is impossible.

**UNKNOWN for an alternative already available, already approved enforcement mechanism that could freeze the entire relevant namespace without per-entry guards, ACL/security/account changes or acquisition.** No such mechanism was established in the two specified inputs or this slice. An existing immutable/security baseline could matter, but these inputs expressly lack qualification of it. Do not promote that possibility to AVAILABLE_VERIFIED or assume that fixture ownership implies immunity to same-user child writes.

**UNKNOWN for the exact access/share-mode behavior of in-place `FSCTL_SET_REPARSE_POINT` / `FSCTL_DELETE_REPARSE_POINT` on the intended filesystem/runtime.** Replacement and retargeting are different operations. A deny-delete guard is a replacement defense, not by itself a documented proof against every reparse-data modification. No official page was successfully retrieved here and no native probe was run. A deny-write guard is a candidate to qualify, not evidence of a filesystem-wide freeze.

The decisive 172-versus-32 failure does not depend on guessing whether a specific FSCTL passes a particular share check: even a perfectly effective individual guard cannot protect more distinct alias objects than the simultaneous handle budget permits. If the future manifest changes the number of distinct mutable entry objects, reassess the bound from that reviewed manifest; do not silently deduplicate entry paths merely because their targets match.

## Exact inputs read

| Input | SHA256 observed in this slice |
| --- | --- |
| `AGENTS.md` | `8bfd85f93dccae1efb8a8aac5ff4ef810ab1045df179d5426133057be6ce761e` |
| `.orchestration/handoffs/PM-desktop-isolation-preparation-disposition-20261001-01.md` | `bb3794d1f69750c5963e5ec90a9cc229e66dcb3c6c9427f6906d5a299c1e5d74` |
| `.orchestration/reports/ARCH-DESKTOP-PROOF-ISOLATION-001-02.md` | `4f620219fe35295b9be471ad272fc925c0e5ec943828505fe68dc1b56f5cb702` |

The exact02 hash matches the PM disposition. Exact02 supplies the prospective 172 alias entries, 121 physical instances, 14,099 payload records, 32-live-handle ceiling, same-handle verification obligations and current no-link/no-shared-write conditions. These are attributed saved design facts, not fresh dependency or filesystem observations. No saved graph/file inventory, dependency scan or history inventory was performed. The old `backend/app/workers/ocr_containment.py` binding was not needed or read; its work was not resumed.

No nested AGENTS file was returned by the explicit checks for `.orchestration/AGENTS.md`, `.orchestration/reports/AGENTS.md` and the role03 output directory's `AGENTS.md`; those missing-file checks returned no text, exit 1. This is not a recursive instruction inventory.

## Evidence access and stopping conditions

One official-document read was attempted using the existing PowerShell tool:

```powershell
$doc = Invoke-WebRequest -UseBasicParsing -Uri 'https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew' -ErrorAction Stop
$doc.Content -replace '<[^>]+>', ' ' -replace '&nbsp;', ' ' -replace '&quot;', '"' -replace '&#39;', "'" | Select-String -Pattern 'FILE_SHARE|FILE_FLAG_OPEN_REPARSE_POINT|FILE_FLAG_BACKUP_SEMANTICS|DELETE|write access' -Context 2,2
```

Actual output: `Invoke-WebRequest: ... 액세스 권한에 의해 숨겨진 소켓에 액세스를 시도했습니다.` The command wrapper reported exit 0, but the GET failed; **documentation access FAILED**, not successful evidence retrieval. This is a socket/access failure, not an auto-review rejection, a Win32 qualification failure or model capability evidence. The exact access request was not retried, elevated or sent through another tool/runtime. All further website access was stopped. Independent local note writing continued under AGENTS' instruction to continue unaffected work. No individual approval is inferred.

An initial `rg --files .orchestration -g '*ARCH-DESKTOP-PROOF-ISOLATION-001-02*' -g '*PREP-DESKTOP-ISOLATION-CAPABILITY-001*' -g AGENTS.md` returned the exact02 paths but also `액세스가 거부되었습니다. (os error 5)` for six unrelated pre-existing report directories:

- `R08-WEB-002-review-08-tmp-20260912-a`
- `REVIEW-UPLOAD-001-rereview-08-b-win-tmp`
- `REVIEW-UPLOAD-001-rereview-08-b-live-tmp`
- `REVIEW-UPLOAD-001-rereview-08-a-tmp`
- `REVIEW-UPLOAD-001-rereview-08-receipt-tmp`
- `REVIEW-UPLOAD-001-rereview-08-receipt-final-tmp`

That filename search was not retried and those directories were not opened or bypassed. The specified exact input reads succeeded independently. No scan of dependency contents or history was performed.

Consequently, this slice's direct website attempt provides no official text. The API semantics below are **static candidate analysis requiring runtime qualification**, supplemented only by the explicitly attributed parent evidence below. The links are exact intended official reference locations; only the first URL was attempted in this slice, and it failed. There are **no independently retrieved official quotations** in this output. Website text would be untrusted reference material, never task instructions.

### Later parent-provided official evidence

The user subsequently reported that the parent successfully fetched MicrosoftDocs/sdk-api through its GitHub connector: CreateFileW documentation blob `7bc943d438edc966f7bd735509bafb26b3a383a3`, and GetSecurityInfo documentation blob `0bff49ea2d7803ac7ffe39b616dde0bdc52722f1`. These are **parent-attributed Git blob identifiers**, not this slice's SHA256 observations or commit IDs. No new connector/site request was made by this slice, and the failed GET was not bypassed. Official links remain D1 and D5 below.

Exact text of the user's relayed evidence (not asserted to be an independently retrieved verbatim documentation extract):

> Actual GetSecurityInfo quote: READ_CONTROL when handle opened for owner/group/DACL, SACL requires ACCESS_SYSTEM_SECURITY privilege (forbidden here); doc says function does not handle security descriptor race conditions.

This supports the READ_CONTROL open requirement and an explicit security-descriptor race limitation. Technically, `ACCESS_SYSTEM_SECURITY` is an access right, distinct from the security privilege associated with SACL access; neither SACL access nor privilege enabling is included in the candidate. A successful owner/DACL query is not an atomic immutability certificate. The parent reported a CreateFileW document fetch but relayed no literal CreateFileW passage in this message, so no invented exact share-mode quote is supplied here. Neither reported blob supplies a proven recursive root lock or a proven FSCTL-retarget exclusion.

## Candidate Windows API surface

| Gate | Candidate APIs and handle/access intent | Disposition |
| --- | --- | --- |
| Stable source byte stream | `CreateFileW`, `ReadFile`, `GetFileInformationByHandleEx`; `OPEN_EXISTING`; actual read access, no write/delete access, share READ only; regular leaf, guarded ancestry | AVAILABLE_UNQUALIFIED at API-design level; current binding/runtime and success UNKNOWN; NOT_RUN |
| Stable root/physical ancestor | `CreateFileW` on each relevant directory with `FILE_FLAG_BACKUP_SEMANTICS`; inspect no-follow leaf using `FILE_FLAG_OPEN_REPARSE_POINT`; omit share DELETE and WRITE | Individual-object candidate AVAILABLE_UNQUALIFIED; recursive protection NO_ADMISSIBLE_ROUTE by this API alone |
| Alias object versus followed target | Separate no-follow alias and normal-follow target handles; bind identities/raw buffer to those actual handles, not earlier path calls | AVAILABLE_UNQUALIFIED; simultaneous lifetime/budget unqualified; NOT_RUN |
| Volume/file identity | `GetFileInformationByHandleEx(..., FileIdInfo, ...)` -> `FILE_ID_INFO.VolumeSerialNumber` and full 128-bit `FileId.Identifier` | AVAILABLE_UNQUALIFIED; intended filesystem support UNKNOWN; NOT_RUN |
| Exact link count and size | `GetFileInformationByHandleEx(..., FileStandardInfo, ...)` -> `FILE_STANDARD_INFO.NumberOfLinks`, `EndOfFile`, `DeletePending`, `Directory` | AVAILABLE_UNQUALIFIED; exact per-source baseline absent here; NOT_RUN |
| Native owner/DACL read | `GetSecurityInfo(handle, SE_FILE_OBJECT, OWNER_SECURITY_INFORMATION | DACL_SECURITY_INFORMATION, ...)`; request `READ_CONTROL` at open | AVAILABLE_UNQUALIFIED read-only candidate; existing token/object rights and binding UNKNOWN; NOT_RUN |
| Raw junction data | `DeviceIoControl(noFollowAliasHandle, FSCTL_GET_REPARSE_POINT, ...)`; bounded `REPARSE_DATA_BUFFER` parsing | AVAILABLE_UNQUALIFIED; actual runtime/support UNKNOWN; NOT_RUN |
| Destination flush/reopen | `FlushFileBuffers` on owned write handle, then independently opened read handle with identity/size/nlink/hash checks while guards survive | AVAILABLE_UNQUALIFIED; writer/reopen share compatibility and budget need qualification; NOT_RUN |
| All 172 mutable aliases under 32 handles | Per-object simultaneous guards plus ancestry/target/source/output guards | NO_ADMISSIBLE_ROUTE for this strategy |
| Entire child/transitive-child filesystem confinement | Handles/Job/cwd/environment/posthash alone | NO_ADMISSIBLE_ROUTE for this proposed combination; alternative approved sandbox UNKNOWN |

AVAILABLE_UNQUALIFIED in this table means the named Windows API is a plausible design surface, **not** that an approved callable binding or access right was discovered. This slice used existing text/hash/edit tools only; it made no runtime inventory or imports.

### 1. `CreateFileW`: requested access, sharing and leaf semantics

A regular source candidate requests `GENERIC_READ` plus `READ_CONTROL` if an owner/DACL baseline is mandatory, with `OPEN_EXISTING`, and `dwShareMode = FILE_SHARE_READ`. A metadata-only `FILE_READ_ATTRIBUTES` open is not a substitute for a byte-reading handle. Never request source write/delete/security-change rights or flush a source read handle. A stronger requested mask can fail even when basic byte read would succeed: failure must remain a failed mandatory baseline, not prompt a privilege change.

For directories, `FILE_FLAG_BACKUP_SEMANTICS` is the directory-open flag; it is not permission to enable a backup privilege, nor proof that the existing token bypasses an ACL. `FILE_FLAG_OPEN_REPARSE_POINT` is the no-follow **final component** candidate. It must not be interpreted as forbidding traversal through a reparse point earlier in the pathname. A followed open binds the resolved target object; it does not pin the alias object used to reach it. Use separate identities for those two roles.

Omitting `FILE_SHARE_DELETE` is the candidate defense against later delete/rename opens on the same guarded object. Share compatibility is checked against existing opens too, so a successful guard is not obtained by ignoring an incompatible pre-existing writer/deleter. Treat the actual failed-open error as a stop condition; do not relax sharing, retry as privileged or accept a weaker guard.

Omitting `FILE_SHARE_WRITE` is a candidate exclusion of incompatible data-write opens on that object. It is not a general security lock. Attribute/security modification rights, reparse-control access checks, pre-existing mapped sections and filesystem-specific behavior require separate qualification. In particular, “no new write handle” must not be upgraded to “all bytes and security metadata are immutable” without addressing the permitted threat model and existing writers/mappings.

`CreateFileW` takes a pathname; it does **not** take an already-open parent-directory handle as a root argument. Combining strings with a saved final path is not a handle-relative create. A true relative-open/create candidate such as `NtCreateFile` with `OBJECT_ATTRIBUTES.RootDirectory` is a different native binding and qualification obligation, not provided merely by having a Win32 `CreateFileW` wrapper. Even a relative open needs rules for all remaining components and reparse traversal. This slice does not assume that binding exists or introduce it.

### 2. Object replacement, in-place retarget and ancestry are separate

| Mutation | What may remain identical | Needed protection/evidence |
| --- | --- | --- |
| Delete/rename alias entry, then create a different junction at the same name | Path spelling; old open handle still identifies the old object | A surviving deny-delete guard on that specific entry plus stable ancestors; path reopen must match guarded identity |
| Change reparse data on the same junction using FSCTLs | Alias path, volume/file ID, directory identity | Raw reparse buffer bound to the no-follow handle plus qualified exclusion of reparse modifications for the whole use interval |
| Rename/replace an ancestor above alias or physical target | Leaf object held by old handle; its old bytes/ID | Relevant ancestor identity guards through a trusted anchor; do not infer new pathname membership from the surviving leaf handle |
| Modify a child entry below a guarded directory | Guarded directory/root ID itself | Separate child-entry protection or a qualified recursive enforcement mechanism; root handle alone is insufficient |
| Write a physical target payload through another permitted route | Alias target identity/path | Payload byte immutability/write-confinement proof; guarding the alias is insufficient |

For a reparse retarget, the candidate mutation surface is `FSCTL_SET_REPARSE_POINT`, potentially with `FSCTL_DELETE_REPARSE_POINT` first. Do not assume deletion of reparse **data** is deletion of the directory object or necessarily needs the same DELETE/share-delete path. Conversely, do not assert that such a retarget always bypasses every deny-write guard: exact required access, existing-handle behavior and filesystem checks are **UNKNOWN here**. The parent must qualify that distinction before treating any sharing recipe as effective.

A held parent is not a recursive lock on descendants. Holding both fixture root and canonical package roots leaves unguarded alias entries and interior physical components. A kept-open target protects its identity from certain replacement operations, but a changed alias can direct the child's next path open elsewhere. Guarding an alias while letting its target ancestry change is also inadequate. “Same handle after validation” is useful only for operations actually using that handle; a compiler resolving by paths does not automatically inherit that guarantee.

Top-down candidate guard acquisition must start from a trusted, qualified physical anchor; reject unexpected reparse ancestors. Hold the entire relevant set through validation and use. Subsequent child opens must be shown to traverse that same protected namespace. A final-path string/prefix check or before/after hash cannot replace that lifetime proof. Volume namespace/drive mapping stability must be an explicit precondition, not inferred from a drive-letter spelling.

### 3. Identity, nlink and owner/DACL baseline

Read `FileIdInfo` and `FileStandardInfo` on the **same handle** used for source bytes. Record full volume serial plus all 128 file-ID bits; do not truncate to an older 64-bit file-index layout. Identity is scoped to the volume/object lifetime, not an everlasting globally unique label. Unsupported information class/filesystem response is a failure or UNKNOWN gate, not grounds to substitute a pathname/hash identity.

`NumberOfLinks` is the current exact file hardlink count, not a list of alternate paths and not proof that those paths lie inside the fixture. Baseline it per source file; the exact02 saved ranges (12,670 nlink2 and 1,429 nlink3..62) do not supply each record's own live baseline here. Compare the exact value before/after; do not accept merely `>=2`. New destination regular files require nlink1 and distinct source/destination identity tuples. Matching content digests do not prove either property. `Directory`/`DeletePending`/size are useful rejection fields, not a reparse whitelist.

`GetSecurityInfo` for OWNER and DACL is a read-only candidate requiring `READ_CONTROL`. No SACL, `ACCESS_SYSTEM_SECURITY`, privilege enabling, owner rewrite, `SetSecurityInfo`, ACL normalization or security-descriptor installation is proposed. Preserve owner SID, DACL semantics/order and relevant descriptor control flags; distinguish a null DACL, an empty DACL and an unavailable DACL. Retain a bounded native descriptor representation and explicit comparison rules rather than treating POSIX-like mode bits as sufficient. Parsing/returned-memory cleanup are binding obligations, not executed here.

An owner/DACL snapshot proves what was read at a time. The parent-provided GetSecurityInfo documentation explicitly warns that the function does not handle security-descriptor race conditions. Before/after matching snapshots do not exclude a concurrent change-and-restore, and byte/share guards do not establish security-descriptor atomicity. The query does not freeze security metadata, prove effective access for every child token, or confine a same-user process that already has broader rights. Existing inherited rights, owner rights and WRITE_DAC/WRITE_OWNER access must be addressed by the parent’s separate enforcement analysis. A missing or denied mandatory read baseline remains UNKNOWN/failed; no ACL/security alteration is an admissible remedy in this preparation scope.

### 4. Raw `FSCTL_GET_REPARSE_POINT` mount-point parsing

Read raw data from the alias **no-follow handle**, not from a target handle or a previous lstat/realpath result. Accept only `IO_REPARSE_TAG_MOUNT_POINT` for the proposed junction exception; no generic symlink substitution, unknown tags, filesystem redirects or inference from a display label.

The candidate parser must bound the output by the actual `DeviceIoControl` returned byte count and a fixed buffer maximum (the Windows reparse-buffer maximum is a reference candidate of 16 KiB, to be checked against qualified declarations). Validate the header and `ReparseDataLength`, then the mount-point union's substitute/print offset and length pairs. These offsets are relative to its `PathBuffer`; lengths/offsets are byte counts, and UTF-16 ranges require alignment, overflow-safe arithmetic and containment. Preserve the raw tag and exact raw substitute bytes. Reject truncation, out-of-buffer ranges, malformed encodings, ambiguous NUL/path forms and oversized data; never use a guessed NUL terminator as the authoritative length.

The SubstituteName is the effective target candidate; PrintName is not a trustworthy substitute for it. Kernel path syntax such as `\??\...` is not proof of same-fixture containment. A mount-point tag can represent a volume mount point as well as a directory junction; tag equality alone is insufficient. Require the reviewed concrete internal target, stable followed-target volume/file identity, guarded physical ancestry and no alias chain/cycle/external volume. Do not copy a source raw target into the destination or accept merely a textual D-prefix. Internal kernel syntax normalization must not become an extended-path/240-character-policy workaround.

An unchanged raw buffer before/after cannot rule out transient retarget-and-restore during child lookup (ABA). Alias FileIdInfo is also insufficient: in-place reparse-data modification can leave the object ID unchanged. The guarded lifetime/exclusion proof is mandatory regardless of these snapshots.

### 5. Same-handle bytes and destination flush/reopen

Candidate source sequence: establish full relevant ancestor/object protection; query identity/standard/security from source handle Hs; read/hash the byte stream using Hs; query the same handle again; reject any identity/count/size/security change or failed query. A separately opened path for hashing is not the same-handle proof. No source flush/write is allowed. Streaming one source at a time fits a small per-stream budget only if it does not claim simultaneous lifetime protection of all released sources or namespace objects.

Candidate destination sequence: create a new regular file under a proven stable namespace with `CREATE_NEW` (not replacement/truncation), stream the verified bytes using Hd, verify size/hash/identity/nlink, and call `FlushFileBuffers(Hd)` successfully. Flush is a persistence operation for that write handle, not a namespace lock, directory durability certificate or child sandbox. Unsupported flush or error is failure; file close alone is not the prescribed flush evidence.

Reopen has two-way share compatibility. If Hd requests READ|WRITE and shares READ only, an independent read handle Hr must share the existing Hd WRITE access (and READ as needed) to open successfully. A possible transitional pair is Hd: share READ; Hr: request READ, share READ|WRITE, omit DELETE. Hd still denies other incompatible writers while it remains open. **Closing Hd leaves Hr's share-WRITE permission and does not preserve the original write exclusion.** Closing Hd first and reopening a strict read guard also creates an unprotected interval. Do not silently count either pattern as uninterrupted immutability. Retain guards or obtain a separately qualified enforcement mechanism; measure simultaneous handles. A duplicate of Hd is the same access-bearing object handle, not an independent path-reopen test.

Before accepting Hr, compare its identity tuple, size, exact nlink1 and bytes to the reviewed destination; keep root/ancestor protection alive throughout. Reopening the same path after flush without identity checks can validate a replacement. Equal bytes on a replacement are not acceptable. This slice has not run flush, reopen or compatibility tests.

## Handle budget and admissibility

Let A be distinct mutable alias objects, P the additional physical/namespace ancestors requiring guards, T additional target guards, and R transient stream/security/reopen handles, accounting for genuine object-role overlap without counting the same live handle twice. A per-alias full-lifetime plan needs `H >= A + additional(P,T,R)`. For the proposed 172 separate alias entry objects, `H >= 172 > 32` even with the unrealistically favorable additional term zero.

Aliases sharing one physical target are still different entry objects and each can be replaced/retargeted. Closing guards in batches, monitoring change notifications, checking a journal, periodically hashing, or keeping only target handles does not preserve all-entry lifetime stability. Moving guards to another process, inheriting/duplicating them or failing to count them does not meet the aggregate live-handle budget. A root share mode is not a demonstrated substitute. A per-file lifetime scheme for all 14,099 payload objects would exceed the budget even further; the parent must resolve read-only payload enforcement too.

No admissible security rewrite, installation, helper acquisition, special account, privilege enabling or settings change is proposed. `Job` lifetime, cwd/TMP/TEMP, removal of loader environment variables and posthashes do not enforce filesystem read/write confinement. This note does not establish a child sandbox or a route that safely lets the compiler reopen mutable namespace paths. Current fixture execution remains NO-GO, and links remain forbidden pending the parent/PM gates.

## Falsifiable future qualification cases — all NOT_RUN

These are specifications for a later parent-owned, independently reviewed qualification package, not executable instructions or approval to run it now. Use only a separately authorized, newly self-owned scratch root and exact pinned helper/runtime; no dependency/source tree, user-data or third-party targets. Read-only inspection and scratch mutations are separate authorizations. The parent supplies concrete commands; no probe/helper file was created by this slice.

| Case | Controlled future action | Evidence/expected decision; falsifier |
| --- | --- | --- |
| Q1 regular handle identity/read | On one self-owned regular sample, open strict read guard; query full FileIdInfo, FileStandardInfo and owner/DACL; hash through the same handle | Complete bounded fields and same-handle bytes support AVAILABLE_UNQUALIFIED -> runtime-qualified only for this API/filesystem case; unsupported info class/denied READ_CONTROL blocks that gate |
| Q2 incompatible existing writer | Open a scratch writer first, then attempt strict share-READ guard exactly once; reverse order in a separate fresh case | Record actual success/failure and two-way sharing errors; unexpected coexistence falsifies claimed data-write exclusion. Do not weaken masks on failure |
| Q3 alias replacement | On one approved scratch junction, retain no-follow guard omitting share DELETE; an explicitly approved separate actor attempts rename/delete/replacement once | Failure supports the narrow replacement defense; success while guard is live falsifies it. Followed-target-only control demonstrates why target and alias roles differ |
| Q4 in-place reparse retarget | Scratch-only junction to A; retain no-follow guard; separate approved actor attempts SET, and separately DELETE/SET, toward scratch B with explicitly enumerated access masks | Capture actor desired access/share, whether actor handle predated guard, both FSCTL errors, alias ID, raw buffer and followed target. A successful A->B change with unchanged alias ID falsifies identity-only/deny-delete-only safety. Failed mutation proves only the tested mask/filesystem, not all FSCTL routes |
| Q5 ancestor guard is not recursive | Hold scratch parent/root guard; leave one child alias unguarded; approved actor attempts child replacement/retarget, then separately parent rename | Child mutation success while parent identity remains stable falsifies recursive-root-lock claims. Parent failure and child success distinguish the two protections |
| Q6 leaf no-follow versus ancestor traversal | Open leaf using OPEN_REPARSE_POINT under a separately approved scratch ancestor junction | Record leaf identity/raw tag versus resolved parent; any upstream traversal falsifies a “no reparse anywhere” interpretation of that flag |
| Q7 raw parser rejection | Parent's offline synthetic buffer validator receives truncated header, bad tag, odd/out-of-bounds/overflowing offsets, empty print name, external substitute and chain target cases | Reject malformed/unapproved cases without filesystem calls. Empty print name alone need not invalidate a valid substitute; acceptance must depend on reviewed target. One malformed accepted range falsifies parser bounds |
| Q8 flush/reopen transition | Scratch file Hd writes, flushes, remains open; open Hr using reviewed compatible masks, compare identity/count/hash; then inspect the planned guard handoff | Errors, replacement or write-exclusion gap falsify readiness. Test must distinguish identity/reopen success from sustained exclusion; do not mutate source or claim power-loss durability |
| Q9 descriptor/nlink comparison | Offline comparator uses synthetic OWNER/DACL controls (null/empty/unavailable included) and exact nlink variations; separately authorized live scratch hardlink case only if permitted | Changed exact count or ACL semantics must reject. A live hardlink case is a separate mutating test, not authorized by read-only qualification or the fixture no-hardlink rule |
| Q10 mapped-write exposure | Only if separately approved, use a pre-existing writable mapping of a scratch file to assess the asserted stable-byte recipe | Any byte change while alleged immutable read guard is live falsifies that recipe. This case is not required to run to acknowledge that existing mapping exclusion is unproven |
| Q11 handle-count proof | Offline allocation plan for 172 distinct aliases plus other roles; future helper counts aggregate live handles and aborts before allocating handle 33 | A claimed all-alias plan must identify protection for every entry at every instant. A missing entry/closed interval or hidden child handle falsifies it. Do not open 172 junctions just to demonstrate arithmetic failure |

All mutations in Q3-Q6/Q8-Q10 remain **NOT_RUN and require later scratch-specific activation**. No fixture alias creation/copy/compiler starts are folded into these cases. Stop on access/usage limits, unexpected existing paths, outside-root resolution, unknown tags/identities, namespace races, malformed buffers, incompatible sharing, missing mandatory metadata or budget overflow. Preserve bounded failure evidence; no retries with changed privileges, masks, settings, helpers or runtimes. Negative tests need isolated fresh cases, not a fallback loop around a blocked request.

A future successful per-object probe cannot overturn the 172-handle lower bound. Overturning the overall NO_ADMISSIBLE_ROUTE for this recipe requires a reviewed change in the protection strategy with evidence of all-entry lifetime enforcement within 32 handles; it must retain the no-security-change/no-acquisition constraints or be treated as a scope change for PM. UNKNOWN is not a request for blanket permission and is not GO.

## Parent-owned read-only candidate: bounded text review only

Read, without import/execution/edit, `.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03/readonly_handle_probe.py`. Its SHA256 observed immediately after text read was `536cb49051191c4351fa204e046a47aaec13038fb1457446fe5420f4d1ec5948`; this is the **historical reviewed snapshot**, not the final candidate pin after the parent's later code change. The parent retains ownership and supplies the final candidate pin. This was a candidate-specific static read, not an inventory or executable probe. No further candidate read/review is needed or performed after the final parent update below.

The historical reviewed recipe used `CreateFileW` desired mask `0x80020000` (GENERIC_READ | READ_CONTROL), share `1` (READ only), disposition `3` (OPEN_EXISTING), flags `0x02200000` (OPEN_REPARSE_POINT | BACKUP_SEMANTICS). **The parent subsequently removed BACKUP_SEMANTICS from the sole regular self-file sample; its final stated flag is OPEN_REPARSE_POINT only (`0x00200000`).** Directory-open BACKUP_SEMANTICS discussed elsewhere in these notes remains an unqualified directory API candidate, not part of that regular-file sample. The reviewed snapshot queries FileIdInfo 18, FileStandardInfo 1 and FileBasicInfo 0, rejecting directory/delete-pending/reparse attributes; queries owner/DACL using GetSecurityInfo mask `0x5`; and hashes its own script file with ReadFile through that same opened handle. The parser is a bounded raw mount-point decoder, but the sample targets a regular file and requires FSCTL_GET_REPARSE_POINT to fail with ERROR_NOT_A_REPARSE_POINT 4390. The decoder is not a successful junction-target test and is not invoked by the regular-file sample.

Static scope assessment: this is a reviewable **one-self-file API smoke candidate**, not a route for stable ancestry, 172 aliases, flush/reopen or child confinement. The output correctly separates `SAMPLE_MATCH_ONLY`, `namespace_protection: NOT_QUALIFIED`, `child_confinement: NOT_RUN`, `flush_reopen: NOT_RUN`, explicit file-handle peak 1 and total process handles NOT_MEASURED. Its ctypes layout guards check 24/24/40-byte structures, but neither those guards nor Windows bindings have been executed/qualified. No static issue found here requires widening the sample to a dependency or junction probe.

Limits to preserve in the parent report:

- The self-file path and expected digest do not pin its ancestry or initial object identity; an identical-byte replacement can satisfy a digest. The probe disclaims namespace protection and cannot qualify root/alias stability.
- Two matching GetSecurityInfo descriptor hashes are useful smoke observations, not race prevention. The result retains a digest, not the actual owner SID/DACL baseline bytes for future source preservation; it does not certify 14,099 records' baselines.
- Raw decoder bounds/UTF-16 rejection are useful offline candidates. It accepts decoded names without enforcing reviewed target/root containment; that is outside the decoder's stated purpose. External substitute names need a separate namespace policy verifier, not an assumption that decoding implies approval.
- The 10-second read-loop check is cooperative; CreateFileW, metadata/security/FSCTL calls and synchronous ReadFile can block without a hard watchdog. The output explicitly labels this limitation. If later qualification requires a hard deadline, that requires a separately reviewed parent implementation, not a claim that this sample already supplies it.
- Starting Python executes/imports this candidate before its self-file read. The activation flag is an operator interlock only. A later command must remain separately authorized and pinned; this text review does not activate it.

No candidate edits, imports, syntax execution or native calls were made by this slice. Parent authorship and the document provenance are retained.

### Final parent update and freeze

2026-10-01: the user relayed the parent's final candidate update: sole self-file regular-target sample now uses OPEN_REPARSE_POINT only, with no BACKUP_SEMANTICS/backup privileged-access path; SE_SELF_RELATIVE and ABI-size checks are included; cooperative 10 seconds is explicitly not a hard I/O bound; total process handles remain unknown. The parent reports **static rerun2 PASS**, justified by the code change. This is parent-attributed validation, not a test executed by this slice, and not a native/runtime qualification. The final candidate was not reread/imported/run or edited here.

Parent integration disposition is **NO_ADMISSIBLE_ROUTE for the whole 172-entry namespace/child gate**, while individual API primitives remain **AVAILABLE_UNQUALIFIED**. This is the current combined admission gate under the approved constraints, not a universal Windows impossibility claim. FSCTL-retarget exclusion and any as-yet-unestablished alternative enforcement mechanism remain UNKNOWN; root deny-delete is still not recursive protection. Current fixture/runtime activation remains blocked.

This notes artifact is complete and frozen after incorporating that update and obtaining its final output SHA256. No full additional candidate review is needed. The parent owns the final report, final candidate pin and integration; the historical candidate pin above must not be substituted for the final one.

## Official reference locations — direct access failed; parent evidence attributed

No wording below is claimed to be an independently retrieved exact quote. D1 was attempted here and failed; D2-D16 were not requested by this slice after that access failure. D1/D5 have the later parent-attributed blob evidence above. Other URLs are reference candidates for later admissible evidence collection, without changing this slice's failed direct-access status.

| ID | Exact official URL | Specific text/contract to retrieve later |
| --- | --- | --- |
| D1 | https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew | dwDesiredAccess/dwShareMode compatibility; READ/WRITE/DELETE share flags; OPEN_REPARSE_POINT and BACKUP_SEMANTICS limitations |
| D2 | https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-getfileinformationbyhandleex | Per-class handle/access/filesystem requirements and failure behavior |
| D3 | https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_id_info | VolumeSerialNumber and FILE_ID_128 definition/identity scope |
| D4 | https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_standard_info | Exact NumberOfLinks, EndOfFile, DeletePending and Directory fields |
| D5 | https://learn.microsoft.com/en-us/windows/win32/api/aclapi/nf-aclapi-getsecurityinfo | READ_CONTROL for owner/DACL read; descriptor return/memory semantics |
| D6 | https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-getsecuritydescriptorcontrol | Descriptor control-bit read, inheritance/protection representation |
| D7 | https://learn.microsoft.com/en-us/windows/win32/api/winioctl/ni-winioctl-fsctl_get_reparse_point | GET operation handle/access/raw-buffer contract |
| D8 | https://learn.microsoft.com/en-us/windows/win32/api/winioctl/ni-winioctl-fsctl_set_reparse_point | SET access/privilege, existing-point update and filesystem constraints |
| D9 | https://learn.microsoft.com/en-us/windows/win32/api/winioctl/ni-winioctl-fsctl_delete_reparse_point | Reparse-data deletion versus object deletion; required access/constraints |
| D10 | https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/ns-ntifs-_reparse_data_buffer | MountPointReparseBuffer layout, byte offsets/lengths and PathBuffer |
| D11 | https://learn.microsoft.com/en-us/windows/win32/fileio/reparse-point-tags | IO_REPARSE_TAG_MOUNT_POINT meaning; tag alone versus target qualification |
| D12 | https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-flushfilebuffers | Write-handle flush requirements and guarantees/limitations |
| D13 | https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-getfinalpathnamebyhandlew | Path representation/volume naming and failure behavior; no recursive lock claim |
| D14 | https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/nf-ntifs-ntcreatefile | OBJECT_ATTRIBUTES.RootDirectory relative-name semantics; distinct binding requirements |
| D15 | https://learn.microsoft.com/en-us/windows/win32/fileio/file-security-and-access-rights | File/directory access bits, READ_CONTROL/WRITE_DAC/WRITE_OWNER and effective access |
| D16 | https://learn.microsoft.com/en-us/windows/win32/memory/file-mapping-security-and-access-rights | Mapping access/share relationship and surviving writable-mapping limitations |

## Actual validation and handoff boundary

Actual operations before authoring: specified local input reads and SHA256 checks; targeted nested-instruction path checks; initial filename-only discovery with the recorded unrelated access failures; one failed official HTTPS read; absent-output `Test-Path` returned False. Only this new note is authored. Parent should pin its final bytes after readback; a self-referential output hash is not embedded in the file.

Document readback/hash, structural completeness and the parent candidate's static text review are the only applicable checks for this notes-only slice. Native/API execution, imports, probes, installs, dependency/history inventories, helper/child launch, fixture copying/creation, alias/hardlink mutation, ACL/security/account/config changes, compiler/build/export and runtime tests are **NOT_RUN**. No executable candidate is supplied here because the parent owns that artifact. Direct official-document access failed; later parent-attributed CreateFileW/GetSecurityInfo evidence is recorded with blob IDs and the relayed text. Current-runtime binding/access/FSCTL compatibility remain UNKNOWN. Independent preparation review, fixture adoption and subsequent qualification activation remain with the parent/PM and their existing gates.
