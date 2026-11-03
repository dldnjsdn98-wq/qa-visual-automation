# ARCH-OCR-001 /02 - PRE_CREATE native-entry interface mapping

2026-10-30 Asia/Seoul. READY_FOR_REVIEW_MAPPING_ONLY.
Root C:/Dev/qa-visual-automation. HIGH/requested gpt-6.1-sol/high; actual unverified. PM Astra/medium. Branch/commit null/null.
Original02thread01a06f38-6916-7d00-998d-649ed5482d43;05thread01a07127-0569-7a52-baa7-9829f2886e1b; PM01a06f36-8c18-7e01-8783-34f726415b9b.

## One implementation slice, two reserved files

05 alone will own NEW worker/ocr/preparation_native_entry.py and tests/ocr/test_preparation_native_entry.py after matching08 review/PM source activation. Both currently absent.02 writes only this NEW report/handoff. No general specification or completed component redesign.

Starting input whole-read/hash matched: .orchestration/handoffs/OCR-001-05-db-independent-next-step-20261030-01.md8730/0ba9f02b830b7d09dcf6f33e3df03953d7c9b10e28409d375878a975e0068576.
Reuse PM-post-guard-next-step-20261009-01,05 integration-preparation and PM-precreate-composition-closure-20261013-01. Their old node/payload/package/model evidence is historical. Completed guard/collector/supervisor/composition tests are not restarted.

## Admission -> native reuse: exact gaps and mapping

| New entry function | Input -> output / permitted boundary |
| --- | --- |
| validate_read_packet | External PM packet bytes + separately pinned activation hash/review references -> immutable admission or REJECTED. Pure shape/identity/scope checks first; caller bool/env alone grants nothing. |
| claim_read_once | Valid admission -> CreateNew/flushed claim bound to packet hash/cycle/attempt/entry pins, before native dependencies or observation. Existing/uncertain claim stops; never overwrite/reset. |
| collect_finite_nodes | Admission + explicit owned metadata adapter -> exact13 node Facts + target Fact + attributed rechecks, or partial DENIED/UNKNOWN. No directory discovery. |
| observe_runtime9 | Same admission + one owned stdlib-child attempt + current cfg proof -> exact9-field Fact or UNKNOWN. Never promote old6-field probe. |
| assemble_precreate | Bound observations/proof refs -> exact existing guard input, then evaluate_preparation('PRE_CREATE',input); output provenance/effects/termination/plan separately, future install permission always false. |

Proposed future packet location is .orchestration/handoffs/PM-ocr-precreate-exact-read-20261030-01.json; it DOES NOT exist by this design and is not created/activated here. Its mandatory fixed binding is: issuer PM, OCR-001/05, PRE_CREATE_READ_ONLY, cycle+single-use nonce/attempt, independently accepted source/review refs, exact entry+test+guard+binding+supervisor hashes, exact launcher path/bytes/hash, exact payload/argv/cwd/environment binding, public input path/byte/hash set, evidence/claim/result paths, finite effect counts and owned termination/cancellation/release disposition. Packet hash must be supplied by the external PM activation, not accepted from the same untrusted packet. Store explicit scope for auxiliary cfg evidence and read-only pin files. Missing authority/review/pins or malformed/extra target/argv -> REJECTED before metadata/child/native0.

Effects for one future exact read: at most one NEW child, 5000ms observation budget,4096 output bytes, <=512 bounded owned polls; cancellation<=1 ONLY if the exact packet covers it, release<=1 after current root-exit AND owned Job active_processes0. A successful cancellation call is not termination. Native API calls have no proven hard total deadline. Unknown ownership/partial create/close failure remains pending UNKNOWN, blocks repeat/overlap and never authorizes unassigned-job close, PID adoption or force cleanup. Source/fake policy necessary1/max2 is not a second live attempt or old-grant balance.

No native default factory is called. preparation_windows_binding._require_live_packet and preparation_probe_supervisor._require_live_packet stay UNBOUND, byte-identical. No monkeypatch, fake-service relabel or boolean bypass:
- Reuse _CtypesWin32Ops ABI/inspect/close source in a NEW fixed-scope metadata adapter. Existing open/_subject and Win32MetadataReader.read reject several required full PRE_CREATE subjects; they cannot directly collect this set. Exact necessary new-file delta: _FinitePrecreateMetadataOps.open/read validates ONLY the13 subjects+target+explicit auxiliary cfg, uses the existing read-only Win32 handle pattern, preserves FileIdInfo/no-link/hardlink/close-error semantics and retained ownership. Do not broaden the existing reader/factory.
- Reuse supervisor _CtypesJobOps create_job/create_suspended/assign/resume/observe/cancel/close and its owned session receipts. Its new_session accepts only the old6-field request; exact new-file delta: _ExactPrecreateJobOps.new_session binds ONLY the new fixed eight-field payload/5-element argv below, one session and one attempt. Other native methods remain inherited/reused, including suspended creation -> confirmed assignment -> resume. create_suspended already reads argv[4]; the new code must retain its shell-free quoting constraints.
- ProbeSupervisor._dispatch is exact FakeSupervisorServices and _begin selects the old request; composition also intentionally replaces current Facts with UNKNOWN. Do NOT pass native objects through those fake orchestrators or alter their provenance. New OwnedPrecreateRead is only a fixed operation/receipt bridge for the above native methods, keeping the accepted owned begin/poll/cancel/release ordering and accounting. It accepts no arbitrary executable/request and performs no installation. This is new glue tested as such, not a claim that the old fake supervisor becomes live.
If these three narrow adapters cannot preserve the named native method contracts,05 must report the precise method conflict before widening files. No old-source edit is requested by this mapping.

## Exact finite evidence

With P=C:/Dev/qa-visual-automation and B=P/.pytest_cache/phase3-ocr-05, the13 guard nodes are:
- DIRECTORY: C:/, C:/Dev, P, P/.pytest_cache, B, P/.venv, P/.venv/Scripts, B/windows-wheelhouse, P/worker, P/worker/ocr.
- FILE: P/.venv/Scripts/python.exe, P/worker/ocr/requirements-windows.lock, B/windows-wheel-manifest.json.
Target R=B/prototype-native-runtime-candidate-cpython31210 is a separate Fact, not an extra guard node. Two required consistency passes are bounded observations, not retries: <=28 node/target metadata reads. Each present node needs owned-handle path/resolved_path/object_id/kind/reparse/hardlink evidence and confirmed close; aliases/identity change stop. Target absence requires exact file-not-found with observed stable parents; denied/path-not-found/unknown is not MISSING. Preserve partial evidence; no alternate path/runtime.

Auxiliary P/.venv/pyvenv.cfg is separately authorized and attributed; it is NOT added to the exact13 guard-node set. At most two cfg metadata/identity checks and one current bounded content read, no recursive scan. Lock and manifest each have one bounded current read under the packet's exact path/length/hash and consistency proof. These are the only content reads, with cfg<=4096 bytes and manifest bound fixed in the later packet. Historical lock/manifest pins and74-wheel counts are expectations, not current wheel-byte observation. Never manufacture a current wheel-comparison proof from the manifest alone: if the guard's full wheel_pin summary lacks current attributable evidence, leave its Fact UNKNOWN. No74-wheel inventory/model/cache/archive access belongs to this slice.

Full Runtime has EXACT keys:
executable, implementation, version, system, machine, pointer_bits, prefix, base_prefix, system_site_packages.
New pinned stdlib-only payload emits the first8 from sys/platform/struct, including direct sys.prefix/sys.base_prefix in the owned child. Exact argv remains [P/.venv/Scripts/python.exe,'-I','-S','-c',FIXED_NEW_CODE], cwd P; no project/site/package imports, no extra child. system_site_packages comes from a strict current cfg observation of the unique include-system-site-packages key, correlated to this cycle/metadata/pins. Missing/duplicate/unknown value or unstable cfg -> whole Runtime Fact UNKNOWN; never default false from -S or a saved cfg. The Fact source_ref binds BOTH current measurements and owned complete-output/exit0/termination/release proof.

Do not infer prefix/base_prefix from executable, historical config or six fields. In CPython3.12, -S may leave reported prefix at the base rather than the expected venv; keep the actual measurement. A mismatch yields RUNTIME_MISMATCH; do not rewrite sys.prefix, import site or change invocation to force PLAN_CREATE. This mapping does not promise a positive runtime result.

## Facts, UNKNOWN and authority

assemble_precreate emits the existing guard contract/candidate/paths/baseline, one cycle and snapshot_ref; pre contains exactly nodes/target/launcher_runtime/quiescence/lock_pin/wheel_pin, with created=null,installed=null. Facts carry state/value/source_ref; raw diagnostics remain attached separately. Call the pure guard directly for these new bound Facts, not the synthetic collector/composition as a live transport.

Current owned Job termination proves ONLY that newly owned Job. pre.quiescence=true additionally requires current attributable coverage of the relevant unresolved/overlapping OCR operation set named in the packet. A packet boolean or fresh child's active0 does not discharge historical quiescence UNKNOWN. Preserve uncovered/unknown predecessor evidence, emit UNKNOWN/BLOCKED, and permit no create/install. An unrelated DB blocker must not be generalized into all OCR source work, nor may this OCR read settle DB closure.

Invalid/unbound admission yields no observation/native/child effects. A failure AFTER claim may have partial metadata/child effects: report actual calls/retained ownership, never relabel it no-effect. First denial stops that effect path; no retry/bypass/access to denied model-cache paths. Existing candidate is collision/KEEP_IF_PRESENT, not cleanup permission.

Even complete read observations and a pure PLAN_CREATE are a non-executable plan; next step remains CREATE_REQUIRES_SEPARATE_PACKET. Result must retain execute=false,install_allowed=false,registered=false,qualified=false,available=false,admission=false and cleanup=NONE. No production profile gate change, current native inference, candidate creation, install/model copy or future action grant.

## Minimum new fake tests and completion

Only tests/ocr/test_preparation_native_entry.py, driven through the new glue:
- Disabled/no packet/forged bool/wrong packet hash/review pin/cycle/argv/extra subject/reused claim -> effects0.
- Fully supplied fake admission -> exact13 nodes+target/two passes, cfg separately, unchanged factories never called. Omitted wheelhouse/worker/lock/manifest ancestry rejected; denied/missing parent/alias/recheck/close failure cannot become safe absence.
- Drive NEW metadata/job adapter methods with fake FFI/kernel and exact eight-field request: suspended/assign/resume order, partial create, foreign session, caps/timeout/cancel-vs-termination/release, repeated entry after uncertain ownership. Do not rerun old native-method suites.
- Old6-field stdout, wrong/extra runtime fields, cfg missing/duplicate/site true, actual prefix mismatch and incomplete EOF/exit/Job proof -> UNKNOWN or guard BLOCKED as appropriate; no expected-value filling.
- Full correctly measured fake9 only plus independent quiescence/pin evidence may reach guard PLAN_CREATE, while all action/installation flags stay false. Same Job empty alone cannot establish broader quiescence.

Future focused command, NOT_RUN:
P/.venv/Scripts/python.exe -B -m pytest -q -rs -p no:cacheprovider --noconftest tests/ocr/test_preparation_native_entry.py
Fixed source/payload/env/claim/result/process bounds and clean no-autoload/no-bytecode/cache controls must be sealed by05/PM. Necessary1/max2, stop after sufficientPASS; no old-suite replay or automatic retry. All FFI/process/path/content reads in these tests are fakes with real-effect tripwires.

Next:08 mapping review ->PM exact05 two-file source activation ->separately fixed new fake validation ->08 source/result review ->PM separate exact actual-read decision. External live packet, current pins/Runtime/quiescence and actual lifecycle remain NOT_READY/NOT_RUN, not inferred authority. Current historicalUNKNOWN/consumed grants/Phase3/fullQ0/product acceptance remain.

## Actual work and MD checkpoint

Named public source/saved evidence read only; initial combined display truncated, targeted method/guard/schema/contract reads supplied the needed boundaries. No imports/parsers/tests/Python/probe/native/model-cache/deniedpath/DB/host access, install/delete/ACL/push. Only ownNEW pair. 05 reserved files untouched/absent. Own destinations absent/full ancestry nonreparse before publication; whole-read/bytes/hash go to PM.

Measured source identities: windows binding27063/9338f17a131131448faa6971c980d3dc6195fdc891dd4a0d9c6b05a91b7ba3be; supervisor31356/06d742e281e59697950d337411053c3d5c872bd37ad5e53e864bf71b7b44b728; guard20910/18bd7a2496a9122dd04e516cdb30dbbe7c2c981262804253949a2931e781a294; collector10828/2d5827037738657c9699491b09d61e2bead910e4e3cbd793aa2cd6b9687195e2; composition13345/9c123a7c37bc36a48c99794508cb82f790a6590904db5e4b5e94ad9813d32dbd.

This owned MD records role/requirements/paths/pins/done/pending/NOT_RUN/unknown rights/models/original thread for later handoff. No new chat/helper needed. Preserve single writer; any later move requires updated whole-read MD and PM registry/watch coordination. Delivery is not implementation/live activation.
