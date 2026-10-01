# Observer proposal10 independent static reconsideration

Disposition: PASS_STATIC_CANDIDATE for this exact UNAPPLIED packet. Review09's explicit-missing blocker is resolved in proposal10; no additional blocking defect identified in the scoped static review. This is not application, import, collection, focused-test, build or native PASS. All runtime validation remains NOT_RUN. Authority: PHASE-3-observer-static-rework-01.md. Requested reused Mill Sol/high; actual model unverified.

## Frozen identities

Paths relative to .orchestration/reports/; SHA256 values are raw unless specified.

| Artifact | SHA256 |
| --- | --- |
| BACKEND-OCR-001-observer-test-prospective-10.py | 06a18c444f3013e3f0779c7281a0479f9648a158d562dc14c30bdbb021777a09 |
| Same diagnostic proposal, LF | 0df9a14848f66024eaa2aef8aa301ba35871f8c29c230df32d172030c18c689d |
| BACKEND-OCR-001-observer-capture-proposed-10.py | 7f77286aa437b977bb1d8d6b99157b28b841b51ec4853071aa7cadf1889b073c |
| BACKEND-OCR-001-observer-focused-tests-candidate-10.py | 9af76bb156d689ce2b10361f7d689ce08bfcd50a63028e15b9a62f3b55a87068 |
| BACKEND-OCR-001-observer-focused-tests-10.md | b33206559e5fd1132734e51eec983df832605c03f18da71baea0bcd61cc57f10 |
| BACKEND-OCR-001-observer-refactor-evidence-10/parent-static-01.json | 00aa4f9ce85bf065f2f863f36c73a598db35f205fa72db8ca65e58e881d7eefe |
| BACKEND-OCR-001-observer-refactor-evidence-10/focused-patches-static-02.json | bd2053977f616423cb8649f3be79cc30c94969d56aee4f09373090fd5346d510 |

Primary raw identities and parent evidence hashes independently read. Diagnostic LF was independently recomputed. Focused raw/LF equality is recorded by parent and author; reviewer independently verified its raw hash. Parent static02 binds five normalized patches: diagnostics10 4b828f9a335dc6bbed3b60fedb65681e57d570609d680b29bee39e920cbd6788; diagnostics-delta10 6a460d8f46f4c4896697336833d23e5d1319039e2b42f4709bd939980609341e; capture-delta10 15a29472490319e8d5ee063a1e7a98af3da3a953f7eab25f84698c7c007ddfcf; focused-tests10 c001e12f9b4ca877b723a45072f4fa680b7892c843decedaa0ac4ef1e43100b8; focused-tests-delta10 371cd2e1c2a461c21683d9498072fa1802fefbed9ef9a58777d426f4fe687c2e. Parent reports AST parsing and all five text reconstructions PASS; no patch application occurred. Raw proposal bytes remain authoritative for line endings.

## Blocker resolution and preserved invariants

Independent byte-preserving Latin1 comparison found exactly one old authoritative-read block and exact full-file equality after replacing it with the10 block. Proposal10 initializes memory_current_before_gate/headroom_before_gate to None after baseline snapshot persistence, then attempts the final read/int conversion. Ordinary exceptions record only type(error).__name__ under memory_current_before_gate_error and re-raise. No earlier snapshot substitutes for the final sample. Successful scalars are still assigned before the unchanged headroom assertion. Thus read/parse failures reach existing finally with explicit missing values and type-only evidence, gate unreleased. BaseException cancellation is not falsely claimed to receive the ordinary-exception error field; existing finally still governs cleanup.

Full raw replacement equality preserves all unrelated09 bytes, including child script, constants, oracle, t0..t1, post-pressure checks and sole nested cleanup. No numeric/resource/identity/protocol change occurred. Environment/runner extraction remains the previously reviewed UNAPPLIED09 proposal, respectively raw4329d761e0885c40635abe4eba7c1f99114b7dd5ccfc6bb2a52492cad4d757eb and b2fed1ebec25069821e3ddcd3f7c7368375dbf810575c232dad005b55a4fd314; exact environment body/re-export findings from review09 carry forward without new application claims.

Independent full-byte capture comparison shows only TEST_LF changes from09 to the computed10 LF hash. --noconftest remains once; required package/helper paths, raw+LF checks, runner/environment/production containment hardpins, PID1 exec, external plugin-autoload disablement, oracle and owned-container lifecycle remain unchanged. Built-in tmp_path/record_property and parametrized mode remain sufficient by static inspection; actual collection and import inventory have not run. New applied-source pins and image are still prerequisites for any future native invocation.

## Focused10 test design assessment

Reviewed the09-to10 focused diff and retained fake-control-flow design. Tests call eventual applied _l1_shortpeak and invoke the unchanged _finish through a counting wrapper with a fake retained handle. They do not recreate implementation try/finally as a substitute. Exercised native/proc/cgroup/pipe/persistence boundaries use finite fakes; accidental G writes fail and are counted. No report-path implementation is imported or executed by these tests in their proposed adoption design, and none was invoked during this review.

Final-read OSError and final-parse ValueError now require both authoritative keys present as None, exact type-only error, no leaked synthetic private content, zero gate writes and the exact launch/finish/stop/close sequence. Their fake final read occurs after both persistence calls. The persistence counter records call entry rather than successful replace; this remains a test-strength limitation, while actual implementation ordering is independently verified and persistence exceptions propagate.

The new finite mixed parser case uses actual snapshot parsing with fake source text. It checks current/max/swap integers, selected memory.stat/events, negative/missing fields mapped to None plus ValueError/KeyError, PID/PPID/group/start_ticks, kB-to-byte RSS conversion, finite read inventory and deterministic non-atomic timestamps. Its synthetic stat array correctly places start_ticks at index19. Unrequested/private status data is rejected from serialized output. This resolves the09 positive-parser coverage follow-up at authored-design level; execution coverage remains unproved.

JUnit serialization injection recognizes final facts by messages, saves a test-only in-memory copy, then raises TypeError before recorder delivery. Assertions require l1_evidence absent, one captured facts object, retained current/headroom, no gate write and exactly one unchanged _finish/stop/close. With the fixed fake headroom below minimum, the JUnit error masks that setup assertion while still testing the real nested cleanup path. This does not claim successful evidence publication. Other _finish callback-failure behavior is unchanged and outside this bounded correction.

Source-derived counts are24 primary (8environment +16diagnostic) plus1 separate guarded re-export case; these are authored counts, not collection/test results. Re-export must remain a separate inspected process with synthetic settings/connection guard. The original12 pure oracle cases remain unchanged. No actual parser, failure-path, import or cleanup runtime PASS is asserted.

## Actual state and remaining gates

Review09 remains immutable at f0eba2df807a9084d0e60e228e361b92bb8b9f8aa7dd83fcb0e927827e7fddfa; its historical HOLD is resolved only for these new10 proposal identities. Actual product helper remains absent on fresh readback. Existing new focused-test draft remains66ee202f0843064138f87456d54002062ad6fa752d4e9e755c1d603a00dcc85b; future adoption modifies that existing draft, not a supposedly absent file. Runner, production containment and containment test remain at09 recorded baseline identities per preserved source disposition; this turn did not repeat the full116-file audit or change product files.

Application permission remains unresolved. PM's root-only ACL correction, unknown recursive completion/AccessDenied/no child ACE and backup30fail are historical supplied facts, not permission to retry. No ACL probes, grants, alternative writers or escalations were attempted. Python3.12.14/pytest9.1.1 metadata does not establish lock parity: installed SQLAlchemy2.0.54/psycopg3.3.6 differ from unchanged lock2.0.52/3.3.5.

Only this new review10 was written. Performed read-only file/hash/diff/text inspection and raw inverse comparisons; parent AST and patch reconstruction results are attributed. No product/proposal imports, pytest/collection, copied implementation execution, Docker/build/native/DB/model calls or source writes. Separate source disposition, actual integration and focused validation, exact new pins/build and explicit native activation remain required. Capture06 failure,07 recovery,08 headroom FAIL, Windows3/historicalcleanup2 and04/08/AC/admission gates remain unchanged. Static reconsideration does not predict favorable headroom or establish qualification.
