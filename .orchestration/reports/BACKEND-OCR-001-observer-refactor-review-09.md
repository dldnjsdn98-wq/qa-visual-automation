# Observer refactor09 independent static review

Disposition: STATIC_CANDIDATE_HOLD for the frozen packet. One unresolved explicit-missing diagnostic requirement prevents an unqualified candidate PASS. Environment extraction and preserved containment/oracle/timing structure have no additional static blocker identified. Integration, imports, focused tests, collection, image build and native execution are NOT_RUN; this report grants none of those gates. Requested reused Mill Sol/high; actual model unverified.

Authority read: PHASE-3-linux-observer-refactor-01.md and Architect ARCH-OCR-linux-headroom-reassessment-02.md, SHA256 d1bcae118b01da38d9600ffd063df2340c537551eed85308aa245da35218c735; subsequent PM proposal-only instructions govern after source denial.

## Frozen reviewed identities

Paths below are relative to .orchestration/reports/. Hashes are raw SHA256; exact proposal bytes are authoritative for mixed line endings, not normalized patch reconstruction.

| Artifact | SHA256 |
| --- | --- |
| BACKEND-OCR-001-observer-runner-proposed-09.py | b2fed1ebec25069821e3ddcd3f7c7368375dbf810575c232dad005b55a4fd314 |
| BACKEND-OCR-001-observer-environment-proposed-09.py | 4329d761e0885c40635abe4eba7c1f99114b7dd5ccfc6bb2a52492cad4d757eb |
| BACKEND-OCR-001-observer-environment-09.patch | db3e8a330827c8ca8661677d74ccfe33c1febd39f70d0600c156e74fe49f3b31 |
| BACKEND-OCR-001-observer-environment-prospective-09.json | dd14034c07e468c8f9ac37857177831de1bd0e623a95f14d36e578a1d7afd959 |
| BACKEND-OCR-001-observer-test-prospective-09.py | 73cb1432d9e23f2381474c9059b68e0149be35d9544b62b478e830134705b5ac |
| BACKEND-OCR-001-observer-diagnostics-09.patch | deb9a9b80a43ff160612835422dc320a740f75c4d1fe0e7c9db2fb9370b76b6e |
| BACKEND-OCR-001-linux-headroom-candidate-03.py | 8ce72f4e3202d3f01ee3438615cedfcd7b8ce7323c4c69ec9bcc457e32728ed9 |
| BACKEND-OCR-001-observer-prospective-freeze-09.md | da987d4acebbfdbe504d59da01d6a6d3578bd1df3742d94747327ca4aecc6ed2 |
| BACKEND-OCR-001-observer-focused-tests-candidate-09.py | 4734956ec3e96339c4dc4e0d80d346891e61b738029a99ed5af0e3ca77fc056a |
| BACKEND-OCR-001-observer-focused-tests-diff-09.patch | 2ac1ab5de8ea4ebd89645fd09103552a13938d4bb8792fc728068c9c7614a72b |
| BACKEND-OCR-001-observer-refactor-evidence-09/parent-prospective-static-01.json | cebfed0048941d014ec4cab5c087a3286c8984d603766ecb0daa9e263e8b142e |
| BACKEND-OCR-001-observer-refactor-evidence-09/final-proposal-static-02.json | 08b6accde8b90f60011d2d91e498baf52b0462af80eb480a6f60c9ed4e763809 |

## Blocking finding: final authoritative read has no explicit missing record

In observer-test-prospective-09.py lines410-415, baseline snapshot persistence completes before the authoritative memory.current read. However, if Path.read_text or int conversion at412 raises, memory_current_before_gate and headroom_before_gate have never been placed in facts; no type-only error identifies that failed final sample. The nested finally still attempts JUnit and cleanup, but JUnit only has the earlier non-authoritative snapshot and absent final keys. This fails PM's explicit-missing requirement and cannot be repaired by interpreting earlier snapshot values as the final sample.

Minimal proposed remedy, not applied: initialize both final fields to None before the final read, record a type-only final-read error on read/parse failure, and re-raise so the gate stays closed and existing sole cleanup remains in control. Successful values must still be sampled after persistence and saved before headroom assertion. Add a fake final-read failure case checking explicit missing fields/error, zero gate writes and exactly one finish/stop. The current focused candidate has no such case. Any revised proposal and dependent candidate pin require a new exact freeze/review; no product write or execution is implied.

## Environment and invariant assessment

Independently verified the extracted function's nonempty raw text matches baseline exactly, including its CRLF terminators. Only os is imported in the new helper. The complete explicit allowlist, SystemRoot/WINDIR, scratch assignments, thread settings, credential exclusion and optional abspath behavior remain intact; the runner imports/re-exports the same function name with call sites unchanged. Parent static01 additionally proves function AST equality and remaining runner AST equality. Those are static claims, not executed API compatibility.

Recomputed proposal LF hashes: runner3eecadf757f4ad945f67ff02c7f4347efda342e491ed85250780010d7d55d9f1; environment06f2ca8428fca1740d77b3b9dd7515eeecbf28d9760cc87b3688f6501fd23c0d; containment test2c7a9c03b8b282b6e38ecad95be33deb0ec3d913c979ae43d701c789c0a9c9cb. Runner is17542bytes with308CRLF/366LF terminators; helper741bytes with14CRLF; proposed test33097bytes with679CRLF. No byte normalization was performed.

Read the complete proposed diffs. Independent text comparisons and parent static01 agree that child script, constants, oracle, _finish, _launch and timed region are unchanged. Parent explicitly checks nine unchanged functions, finally tail and candidate host/audit/verify/publish/main AST equality. Fixed512/320/224MiB,64..160MiB and strict250ms remain. Protocol/nonce, PID1, retained-child identity, member/cap/swap/event checks and gate remain. No instrumentation is added between t0 and t1, no alternate containment implementation or new cleanup owner appears.

Diagnostics use fixed selected scalar fields, sequential snapshots marked atomic=false, read at most65537bytes per diagnostic file with65536accepted, and reject serialized output above32768bytes before file access. They never serialize env/maps/settings or raw exception messages. Missing ordinary snapshot reads/fields become None with type-only errors. Accounting fields overlap and must not be summed; byte bounds are not I/O latency bounds. Observer-only persistence precedes launch. Baseline snapshot/serialization/write/flush/fsync/replace operations are inside existing try/finally. Successful final current/headroom are sampled after persistence and retained before assertion. JUnit serialization is nested so its failure still invokes _finish; no success is inferred when evidence serialization fails. Existing _finish callback-failure limitations are unchanged and not claimed solved.

Ancillary snapshot files live in pytest tmp_path inside disposable /tmp; external retained diagnostics depend on their inclusion in completed JUnit. No durable outside-container snapshot or observer-death telemetry guarantee is claimed. Snapshot allocations/persistence may perturb headroom; no demonstrated memory savings, ballast or favorable-headroom promise follows.

Capture candidate changes are limited to proposal annotation, three prospective LF pins, required environment/package initializer paths and one --noconftest. Production containment pin remains6129ff42c0789df51c105068cbda48d0b299885f53c491e7d3a777315661467c. Host and inner raw+LF checks remain mandatory. Selected node uses built-in tmp_path/record_property plus parametrized mode; no local DB fixture/hook is required by inspected source. Direct environment import and --noconftest remove the two identified heavy import edges; normal production containment import stays. Actual collection/import inventory is NOT_RUN. A future applied-source manifest/new image is still required; old imagea133 does not represent these proposals.

## Focused-test proposal: meaningful control-flow tests, limited coverage

The frozen focused candidate proposes20 primary cases (8environment,12diagnostic) and1separate re-export case; counts are authored, not collected. Authority cases use synthetic os.environ rather than copying operator values. Re-export is isolated, uses synthetic settings and blocks psycopg.connect; it must remain separate from the qualifying observer and needs the parent import-boundary gate before execution.

Diagnostic failure tests call eventual adopted _l1_shortpeak and wrap the actual unchanged _finish, using a fake retained handle. They do not copy the implementation's try/finally into a test. Fixed proc/cgroup reads, launch, select, os I/O and time are replaced on the exercised failure paths; attempted gate writes fail. Observer persistence failure expects no launch/cleanup; postlaunch failures require launch/finish/stop/close exactly once. They target eventual applied source, not report-path execution. No real native access occurs on the statically inspected tested branches; this is not runtime validation.

Missing positive snapshot parsing coverage is a FOLLOW-UP, not a second blocker for static candidate review. Current snapshot tests make every read fail, so they cannot establish successful memory.stat/status parsing, kB-to-byte conversion, PID/start identity indexing, or selective missing-key behavior. Add a finite mixed-valid/missing path table in a later authorized test revision before claiming parser coverage. This gap does not itself show a production bug. The fake persistence counter records entry rather than successful replace, so strengthening its ordering witness would also improve tests. Final-read failure (the blocking requirement above), JUnit serialization failure and explicit open/write failure are not currently covered; no blanket failure-path test PASS is claimed.

## Actual state, validation and remaining authority

Independent fresh readback: product runner115cbbf2d685f4d637b2f4a352cb0ba67e064058583b460b48218bf580622a82; production containment9a47c3348980b4f5d25afafce5407ed067cd974caff2b60b87d2dc5f8228dbd9; containment test e72c2fb79a9bc3b0c0e08f155b5c78f16173d8e02ecc9f8349f2ecab3674af45 unchanged. Shared product helper is absent. Actual new tests/backend/test_ocr_child_environment.py draft66ee202f0843064138f87456d54002062ad6fa752d4e9e755c1d603a00dcc85b exists from Descartes's successful pre-HOLD creation and is preserved. Thus not all product files are unchanged; future focused proposal integration modifies that existing draft.

Parent final-static02 records116baseline refs unchanged and normalized diff reconstruction/AST parse PASS; reviewer read that evidence, not repeated its full116audit. No actual refactor integration or test PASS follows. Python3.12.14/pytest9.1.1 metadata is saved by parent; installed SQLAlchemy2.0.54/psycopg3.3.6 differ from unchanged lock2.0.52/3.3.5. Exact lock parity is not claimed.

PM reports root-only ACL correction verified, recursive completion unknown with AccessDenied, no child ACE observed and backup30fail. This remains unresolved product-write HOLD. Reviewer made no ACL query, probe, retry, alternate write, rollback or escalation. No inference of renewed write permission is made.

Only this new review09 was written. Read-only source/evidence inspection, hashes, LF/raw comparisons and diff review were performed. Parent AST evidence is explicitly attributed; reviewer did not import/execute product or proposal modules, run pytest/collection, Docker/native/DB/model operations, or modify authors' files. Original06 failure,07 recovery,08 headroom FAIL, Windows3/historicalcleanup2 and04/08/AC/admission gates remain unchanged. Resolve the specific static finding and freeze revised proposals before requesting independent reconsideration; runtime and source authority remain separate.
