# ARCH-OCR-001 /02 - PRE_CREATE mapping r1

2026-10-30 Asia/Seoul. READY_FOR_MATCHING_DELTA_REVIEW, DESIGN_ONLY.
HIGH/requested gpt-6.1-sol/high; actual unverified; PM Astra/medium. Root/cwd C:/Dev/qa-visual-automation. Branch/commit null/null.
Original02thread01a06f38-6916-7d00-998d-649ed5482d43;05thread01a07127-0569-7a52-baa7-9829f2886e1b; PM01a06f36-8c18-7e01-8783-34f726415b9b.

This replaces ONLY the original mapping's inherited create_suspended/5-argument/environment statements and incomplete current pin-content/identity contract. R08-PRECREATE-MAP-001 and002 are addressed in design, not self-closed. Original mapping/review and existing source remain immutable.

Inputs whole-read/hash matched:
- REVIEW-OCR-001-08-precreate-native-entry-mapping-20261030-01 report10368/9fa1b78f53582c29a960d8c720dd61d5a34b300898ebfc6dcd795bc7587b5881; handoff3254/3d017048712b1e67aa3657873fb555a69abaf6ae07014d1ea88d585b93a21d9b.
- Original02 mapping report13659/978a8acc32a455d39e441b31bf5e27a0e84eefb088f07ca79a0943c31d3c7047; handoff4529/81898931e8b1341775f9f7d25b8ddac664967dbc61e58def13d02ad947a3fc24.
Paths are .orchestration/{reports,handoffs}/<stem>.md. Native methods were read as source only.

## 001 - override the actual Win32 launch boundary

In NEW worker/ocr/preparation_native_entry.py, _ExactPrecreateJobOps must override BOTH new_session AND create_suspended. Do not call inherited create_suspended to launch, nor patch its globals/factory. Its existing hardcoded command and lpEnvironment=None cannot implement this contract.

New request is exact SIX argv elements:
[L, '-I', '-S', '-B', '-c', CODE8], where L=P/.venv/Scripts/python.exe and P=C:/Dev/qa-visual-automation.
-B is a startup option before all imports, not an environment workaround or late payload assignment. -I/-S and Runtime8+current cfg1 semantics remain; no site import to force prefix matching. CODE8 is the one reviewed literal stdlib-only code string, hash-bound in source/packet, with no NUL/CR/LF/double quote/backslash needing command-line escaping. Reject any other payload/argv; this is not an arbitrary serializer/runner.

The override keeps existing pipe/NUL/STARTUPINFOEX and partial-ownership setup, then calls CreateProcessW with:
- lpApplicationName = exact fixed launcher Windows path, not shell/PATH lookup;
- mutable UTF-16 command buffer: quoted exact launcher + literal " -I -S -B -c " + quoted CODE8, using argv[5] (not old argv[4]);
- process/thread security attributes NULL; bInheritHandles=TRUE only with the retained STARTUPINFOEX HANDLE_LIST containing exactly the child pipe-write and NUL-stdin handles. Content/directory leases and all other parent handles are non-inheritable and absent from this list;
- dwCreationFlags = CREATE_SUSPENDED0x4 | EXTENDED_STARTUPINFO_PRESENT0x00080000 | CREATE_NO_WINDOW0x08000000 | CREATE_UNICODE_ENVIRONMENT0x400 = 0x08080404; no breakaway or kill-on-close addition;
- lpEnvironment = NON-NULL explicit environment buffer below; lpCurrentDirectory = exact P Windows path; original checked ABI/startup size and owned ProcessInfo.

The fixed minimal environment is EXACTLY one key SystemRoot. Its literal value V must be part of the external PM-sealed packet and command binding, validated canonical Windows directory syntax; no runtime os.environ/GetEnvironmentVariable fill-in and no directory traversal outside this scope. If no authoritative exact V exists, ENVIRONMENT_UNBOUND/no CreateProcess. Do not guess C:\\Windows. Do not add PATH, TEMP/TMP, HOME, APPDATA, PYTHON*, PG*, user profiles, hidden drive entries or parent environment fallback.

Serialize the exact one-entry block as SystemRoot=V + NUL + NUL, UTF-16LE/no BOM with 2-byte Windows wchar ABI. Pin exact UTF-16 bytes/length/hash. Allocate exactly the required code units (avoid an accidental extra terminator from a convenience buffer); retain buffer ownership through the API call. Reject NUL/equals in key, NUL in value, duplicate/case-alias/extra entries or noncanonical lengths. No reliance on PYTHONDONTWRITEBYTECODE, which -I ignores. Immediately before CreateProcess recompare immutable request, serialized command and environment bytes to admission pins; NULL/inheritance/missing-B/mismatch stops before the call.

Capture any returned root/thread handles even on API failure. Keep the established order: create suspended -> confirm Job assignment/membership -> resume. Close only the established parent pipe/NUL copies once; failure preserves them and blocks resume. Unknown/partial/unassigned roots remain owned pending, no PID adoption or speculative cleanup. Existing create_job/assign/resume/observe/cancel/close methods remain reusable; bytecode/env corrections do not waive any owned receipt/clock/EOF/termination/lock rule.

## 002 - expected pins are not measurements

Packet launcher hash is EXPECTED data. A current OBSERVED pin requires bytes read from the same owned content-capable file handle whose identity is measured. Metadata-only access0x80/share0x7 plus Python open(path) is forbidden for pin content.

For observed PRE_CREATE subjects, the COMPLETE content-read list is FOUR files (not the previous three):
| Exact subject | Exact length condition at future activation | Per-pass ceiling | Maximum full passes |
| --- | --- | ---: | ---: |
| P/.venv/Scripts/python.exe | packet literal L_bytes and expectedSHA, measured now by the future reader |1,048,576|2|
| P/.venv/pyvenv.cfg | packet literal C_bytes/current expectedSHA |4,096|2|
| P/worker/ocr/requirements-windows.lock |7,299, expected b51a4c325caf2bcfb6be89efa20168b77ae60d36ec9db11a2bee383ca67d4da6 |7,299|2|
| B/windows-wheel-manifest.json, B=P/.pytest_cache/phase3-ocr-05 |packet literal M_bytes, expected c3f263a6155e635379d118ea3d5b4c622d092f727967060d909a4f4c26f50c61 |65,536|2|

L_bytes/C_bytes/M_bytes must be explicit positive integer literals <=ceilings in the later exact packet, not UNKNOWN or calculated to accept the read.02 has NOT measured these current subject files. Values/hashes must match current observations; changed expected pins require independent PM disposition, never silent substitution.

Each pass: owned-handle size/identity before, stream exactly the expected length in chunks<=65,536, hash bytes actually returned, one <=1-byte EOF check (must return0), then same-handle identity/size check. Short reads/error/extra byte/type mismatch rejects. Maximum successful-data bytes over both passes =2,251,014 at the table ceilings, plus <=8 one-byte EOF-check requests; at most46 ReadFile calls in total (launcher34, each other file4). Failed cycles stop early, never restart a pass. Compare both observed hashes and lengths to each other AND independent expected pins; equal FileId alone is insufficient. cfg is one site-setting evidence bundle with a verification reread, not two conflicting runtime fields. Parse its first bounded bytes only after both passes agree; do not read cfg a third time in the child.

Control-plane reads are separately bounded, not hidden additional PRE_CREATE pin targets: exact external packet once<=32,768 bytes; five named source pins (new entry/test, guard, windows_binding, probe_supervisor) once each<=262,144; two source-review artifacts once each<=131,072. Their literal paths/bytes/hash list must be sealed in the future activation before execution; no extensible caller-supplied read set. This does not authorize launcher/model/wheel discovery. Module-loader/stdlib runtime reads are not asserted to be measured pin-content evidence; -B forbids bytecode writes from startup. No wheel/model/cache inventory or denied-path access is added.

## Owned content leases, retention and launch correlation

Required new-file helpers: open_content_lease, hash_content_pass, seal_launch_inputs and close_lease_once, inside the same05 reserved module. No old metadata-reader access/share flags are changed.

For each of the four exact files, CreateFileW requests GENERIC_READ0x80000000 | FILE_READ_ATTRIBUTES0x80, OPEN_EXISTING3, FILE_FLAG_OPEN_REPARSE_POINT0x00200000, non-inheritable security, FILE_SHARE_READ0x1 ONLY (no write/delete sharing). Reject reparse/non-file/hardlink!=1, noncanonical final path, incompatible existing writer/sharing violation or missing stable FileIdInfo. A separate full metadata handle, if used, MUST match the content handle's volume/FileId/kind/resolved path; later path open may not replace the owned content handle.

Hold stable directory leases for the exact finite ancestors, opened non-inheritable/read-attributes, BACKUP_SEMANTICS|OPEN_REPARSE_POINT, shareREAD only, and keep them with all four content handles through CreateProcess, suspended assignment/resume and current owned termination/release. This denies ordinary new write/delete opens of the held file objects and ordinary rename/reparse replacement of the held path chain under the reviewed Windows sharing model. If the required holds conflict with any current user/system access, STOP UNKNOWN; never weaken sharing to obtain a launch.

The original13nodes+target two-pass28 logical metadata observations remain. First-pass handles may be retained instead of immediately closed; their Facts are provisional until owned closure is confirmed. Content verification contributes at most16 additional same-handle before/after identity inspections (four files x two passes x two checks), recorded separately as content-proof calls, not extra guard nodes or discovery. Auxiliary cfg is not a14th guard node. Counts must distinguish logical node observations, actual Win32 calls, byte passes and close attempts.

Ordering:
1. After valid external admission/claim, acquire finite ancestor/content leases and first-pass node/target/identity/current content evidence. Keep all handles owned and non-inheritable.
2. Immediately before launch, second full node/target observation and SAME-handle content pass must match. Keep files/ancestors held; verify the exact launcher pathname is still bound to its held FileId/resolved chain. A release-and-reopen gap invalidates the seal. Any drift, same-ID byte change, unknown sharing/lease state or inability to guarantee name/object continuity -> UNKNOWN with CreateProcess calls0.
3. seal_launch_inputs returns a one-use binding to these held objects, observed content hashes, exact command/env and packet/cycle. create_suspended consumes only that seal; it cannot accept the packet's expected hash as a replacement for current evidence.
4. Retain leases until owned root-exit + Jobactive0 and safe release are established. Then close each lease once, recording results. Before-child close failure stops launch; after-child close failure invalidates final OBSERVED pin/Runtime and overall completion but preserves the actual child/effect count. Never claim a launched child did not exist or retry its read due to failed publication/close.

Sharing is not a universal filesystem or hostile-kernel snapshot guarantee. The contract requires the reviewed ordinary Win32 sharing/identity semantics to be enforceable for this exact path/volume and no uncontrolled writable mapping/other mechanism defeating the promised content freeze. If that guarantee is UNKNOWN, the entry must NOT launch. Two matching hashes or FileIds do not solve the remaining TOCTOU gap; no weak fallback is accepted. This mapping does not establish current native enforcement or grant global process/mapping discovery. Any inability to prove the required launch seal remains an explicit native NOT_READY blocker for the later exact actual-read review.

If a seal contradiction is learned only AFTER CreateProcess returned handles, preserve the actual attempted call/partial ownership and do not resume or claim the child matches the measured launcher. A late discovery cannot rewrite the attempt as calls0; subsequent cancellation/release remains subject to the original owned authority and termination rules.

The held launcher/ancestor leases plus exact lpApplicationName correlate launch to the verified ordinary Win32 pathname/object under those prerequisites; no claim that the launcher hash verifies all dependent Python/DLL/package bytes or native qualification. Changes to future create/install operations still require their own action-time checks and packet.

## Minimum NEW fake acceptance for001/002

Use only the proposed05 test_preparation_native_entry.py through new glue, no completed supervisor/guard/composition suite replay:
1. Fake kernel captures the ACTUAL CreateProcessW call. Assert exact six argv reconstruction/command, -B before startup, application/cwd,0x08080404 flags, non-NULL exact double-NUL UTF-16 environment bytes, startup handle allowlist and lease exclusion. Missing-B, payload/argv mismatch, extra inherited environment, wrong Unicode bytes or NULL pointer must stop before CreateProcess.
2. Drive suspended/assign/resume and failed/partially returned handles through the overridden method; assignment failure never resumes, parent-endpoint close failure retained. This tests the new launch path, not an already populated session receipt.
3. Expected launcher hash only/no current bytes; metadata-vs-content FileId mismatch; same FileId with changed bytes/size; unexpected EOF; weak sharing/expired lease; cfg/lock/manifest corruption -> UNKNOWN/no launch. Compare call counts to the explicit budgets.
4. Fake namespace attempts launcher/ancestor replacement at the launch boundary: the enforced held-sharing model must deny replacement and resolve to the same leased object, otherwise seal fails/no launch. A fake that reports successful replacement despite the claimed holds is contradictory/UNKNOWN, not a positive launch proof. No recheck-after-uncontrolled-replacement loophole.
5. Inject content close failure both before and after a child attempt; no second close/read/process attempt, final pin/Runtime not OBSERVED on failure, actual partial effects retained. Full synthetic stable content/lease/launch success can supply Runtime8+cfg1 only with the original owned completion proof; all installation/action flags remain false.

Tests simulate FFI/file content/claims/process/loader effects; real effects remain trapped. No interpreter/native run is requested to prove pycache behavior. Proposed focused command and necessary1/max2 fixed-purpose policy remain as before, only after exact PM fake activation.

## Retained residual scope and handoff

Only05 future worker/ocr/preparation_native_entry.py and tests/ocr/test_preparation_native_entry.py are proposed; still absent/untouched by02. Original factories stay UNBOUND and fake-service/synthetic provenance unchanged. Exactly13nodes+target, Runtime8 direct child fields +one verified current cfg setting, real prefix mismatch BLOCKED, wheel evidence/quiescence UNKNOWN without proof,5000ms observation budget/4096bytes/512polls, packet-scoped cancel<=1, release<=1 after root+Job termination all remain. No inference of past closure from current owned child or FileId. PLAN_CREATE is consistency-only, no install/create/qualification/admission grant. actual02/Phase3/history/consumed rights unchanged.

Next:08 matching001/002 independent mapping review ->PM adoption ->exact05 source activation ->separate fixed fake ->08 ->PM actual read separately.05 may implement these finite adapters/fail-closed tests, not assume a current launch seal exists. Findings are not self-closed.

Architect02 actual work: cwd verified; live AGENTS/02/template, review pair/original mapping and targeted native source read; public pin/finite output checks only. Source imports/parser/tests/Python/runtime/probe/native/launcher/content-subject read/denied model/DB/host/install/delete/ACL/commit/push/deploy0. Only NEW own r1 pair. Source identities unchanged: supervisor31356/06d742e281e59697950d337411053c3d5c872bd37ad5e53e864bf71b7b44b728; windows_binding27063/9338f17a131131448faa6971c980d3dc6195fdc891dd4a0d9c6b05a91b7ba3be; AGENTS28005/eaf4e7dac8c8517a87c58433c9722176a6cde8081822d4794050599a92506f34.

MD checkpoint: requirements/pins/done(two design corrections)/pending08 and exact05 activation/NOT_RUN/unknown enforcement and consumed rights/models/original threads above. No new chat/helper/parallel writer. A later move requires updated whole-read owned MD and PM registry/watch coordination. Delivery is not implementation or actual activation.
