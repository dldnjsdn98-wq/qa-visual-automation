# Backend03 runtime qualification support15

Date: 2026-09-27. Status: READ_ONLY_PLAN; runtime HOLD. Authority: `PHASE-3-runtime-qualification-gap-01.md`. Architect02 owns contract/platform/AC disposition and next-packet recommendation; PM owns activation. This report supplies implementation and harness constraints, not acceptance.

## Static compatibility

Both retained 103-file manifests (`BACKEND-OCR-001-runtime-conformance-source-manifest.txt`, `BACKEND-OCR-001-native-diagnostic-source-manifest.txt`) match current raw bytes for 100 files. Three paths differ:

| Path | Historical raw SHA256 | Current raw SHA256 |
|---|---|---|
| backend/app/workers/ocr.py | 115cbbf2d685f4d637b2f4a352cb0ba67e064058583b460b48218bf580622a82 | b2fed1ebec25069821e3ddcd3f7c7368375dbf810575c232dad005b55a4fd314 |
| backend/app/workers/ocr_containment.py | ef7d7ffe6dbc0b8f620ae9416818614cf9aa9dc5ceb822fdee11d4feca76bec5 | 9a47c3348980b4f5d25afafce5407ed067cd974caff2b60b87d2dc5f8228dbd9 |
| tests/backend/test_ocr_containment.py | conformance: 9b1ac57bd2b02518d00524dd1e93a1f1ee9e60eaf5dcabb6f63285a997101c3e; diagnostic: 382257cfb9747b2fe9d7aa87fedd5d50d5f853745c483be5b1764c3c958ade1b | 06a18c444f3013e3f0779c7281a0479f9648a158d562dc14c30bdbb021777a09 |

New helper `ocr_child_environment.py` and its focused test are outside the old103 inventory. Current runner and helper exactly match retained reviewed prospective09 bytes. The09 evidence established exact moved function text/AST and unchanged runner AST after removing the moved definition/re-export import; application11 and focused12 are later evidence, superseding09's original unapplied status. This supports reuse of unchanged runner/service tests; it does not establish native behavior on the new base.

Containment qualification caveat: retained W1 patch changes only Windows launch comment/flag from CREATE_NO_WINDOW to DETACHED_PROCESS. An in-memory inverse replacement did NOT reproduce historical raw hash; the initial assertion failed, and a subsequent read-only diagnostic gave inverse raw/CRLF hash `6878c90a362306d44705b318ba9174f27761f97fe4b0d1538efae94f337859ce`. Line-ending conversion alone did not resolve it. Therefore this report does not claim exact reconstructed historical containment or complete Linux AST equivalence. The retained patch documents intended scope, not a complete equivalence proof. No source repair attempted.

The unchanged100 include runtime policy, jobs/admission services, source reader, runner tests, integration tests, runtime DB tests and jobs tests. Do not discard historical279 because of helper extraction or treat100 matching paths as proof of whole-runtime equivalence.

## Evidence reuse and limits

| Retained evidence | Reusable finding | Limit for current qualification |
|---|---|---|
| Conformance279 PASS /15 SKIP | Historical backend/DB behavior at its recorded snapshot |15 skips cover8 native containment/pressure,5 native runner,2 real platform cases; not current-image qualification |
| Linux boundary1 and supervision9 PASS | Boundary plus blocking source open/read/close, environment and5 controlled runner modes | Historical image; controlled runner uses3-second deadline and synthetic services |
| Diagnostic image56c descendant1 PASS | Aggregate cgroup pressure and OOM witness | Not per-process RSS nor current-image full worker |
| Diagnostic image56c mapped1 PASS | Four-thread mapped/reclaim completion | No OOM proof; prior failures remain retained |
| Diagnostic image56c real runner1 PASS,9.01s | Real model, native containment, isolated PostgreSQL, atomic durable results under2GiB/no extra swap | Asserts300s budget; does not force300s exhaustion or pressure |
| Diagnostic parentOOM PASS,73.02s | Natural PID1 OOM137, real60s DB lease expiry, generation2 takeover, stale renew/stage denied, owned cleanup | Service harness, not full model/OCRRunner parent-death proof |
| Focused12 host37 PASS | Applied helper/re-export and pure oracle checks | Host result, not native qualification |
| Capture14 JUnit1 PASS | Fixed allocation witness, child-9, surviving observer0, owned cleanup on932 | Scoped L1 only; not2GiB/300s runner/model/lease/admission |

Historical diagnostic image: `sha256:56c45fb0dac074888d84484e414107c95342ab325e148c916fe55e454f1df662`.
Current frozen image: `sha256:932ae646c7e8873083724512859bfa89ce0e3c3c7ee1093c6260788d76d66d51`.
Pins13 SHA256: `3600a69758a30cd2829c74d5e785538562ddf10d6e06ff5fe23fb923da0e5f40`.
Capture14 manifest: `5c66f009e27472588f164aa5a473794934be64749ab78562d60f56760bf6db91`; independent review: `ebd3bd94c658f919aacec837309ac7acc68b4e0ddbb969c085db2842c2eba6ed`.
Base changed from old2f17 to13f77ac9: no import-only causal comparison. Existing PM/reviewer verification of14 is reused;14 was not repeated here.

## Existing harness readiness

Smallest current-image candidate, consistent with02: exactly one existing Linux integration node, with full conftest:

```text
python -B -m pytest -p no:cacheprovider -o addopts= tests/backend/test_ocr_runtime_integration.py::test_real_runner_atomically_commits_ocr_and_verification_results --basetemp=<fresh-owned-path> --junitxml=<fresh-owned-output.xml>
```

This is proposed INNER argv, not an executable authorized outer packet. Required settings: Linux, QA_OCR_REAL_RUNTIME_TEST=1, QA_OCR_MODEL_ROOT=/models/ocr, existing model bind read-only, isolated storage, approved PostgreSQL connection. Preserve recorded single-thread OMP/MKL/OPENBLAS settings and disabled model source check in reviewed environment. No model acquisition is implied.

Profile: `paddleocr-unified-medium-linux-x86_64-debian13-glibc2.41-cpython312-v1`.
Digest: `89d587ee744e52a53593eae177366efe9b72079d6c0eacecad91c0ec916221ed`.
Test snapshot target/release: `isolated-qualification` / `test-only`. The Linux case supplies expected_digest=None; its test snapshot provider pins the digest. Bind observed profile/digest to the packet's expected inventory explicitly. This test-only admission is not deployment admission or production release authority.

The node exercises actual OCRRunner/native child, checked-in ja.png, model outputs, durable OCR/verification results and API reads, nonempty regions, UNVERIFIED/NO_EXPECTATIONS, child/receiver cleanup. Constants assert2GiB/300s; successful completion is not exhaustion validation.

`tests/backend/conftest.py` must remain enabled. It creates/migrates unique qa_backend_test_<uuid> and tears down that database with DROP WITH FORCE. Such future DB mutation/cleanup needs separately approved exact ownership; current plan does not authorize it. Model location/access and DB access are UNKNOWN and were not probed.

Outer packet readiness still requires: immutable932 ID and current115 source/runtime inventory;2GiB memory and total memory+swap2GiB; exact model manifest/digest and RO source; explicit DB owner/network/credential provision without publishing secrets; unique container/storage/database/evidence identities; bounded host timeout that accommodates300s attempt plus finite setup/cleanup allowances; retained terminal status/log/JUnit/native facts before removal; ownership-attested cleanup for normal, timeout and interrupted paths. Numeric outer timeout and cleanup grace remain for the separately reviewed wrapper; no universal250ms limit is invented.

Expected test count:1 executed and passed,0 skips. Fail/skip, identity mismatch, missing model/DB authorization, uncertain mutation or missing terminal/cleanup evidence stops the packet. No automatic retry or widened suite. Capture frozen argv/environment allowlist, image/source/profile/model facts, stdout/stderr, JUnit, durable result identities and owned cleanup attestations; do not collect credential values. Runtime remains HOLD until separate review and PM activation.

`backend/tools/run_postgres_tests.py` is unsuitable unchanged: always prepends tests/backend, so adding a node does not narrow collection; Linux uses mutable tag, lacks memory/swap and Docker timeout, forwards DB variables only, removes container and overwrites fixed log, and marks ownership only after successful operations. Architect02 also identifies historical generic capture's timeout/lifecycle/current-helper-pin gaps and L1 capture's fixed512MiB/node. None is a drop-in exact packet. No replacement wrapper authored in15.

Optional controlled supervision node, only if02 identifies a distinct remaining gap:

```text
python -B -m pytest --noconftest -p no:cacheprovider -o addopts= tests/backend/test_ocr_runner.py::test_native_real_runner_deadline_and_transport_cleanup --basetemp=<fresh-owned-path> --junitxml=<fresh-owned-output.xml>
```

Source-derived5 modes: open/read/partial/truncated/remaining; QA_OCR_NATIVE_CONTAINMENT_TEST=1 and QA_OCR_NATIVE_LIMIT_BYTES in128MiB..2GiB. Test wrapper substitutes its selected limit despite runner requesting2GiB;3s synthetic stage/renew services, no durable finalize. It proves neither live heartbeat continuity nor300s exhaustion. It is not required merely to repeat historical supervision.

DB harness inventory from completed Sol/high static review: runtime DB30 cases (25 realDB,5 forbidden-session stub), jobs8 realDB cases. Covers late commit/lost acknowledgement, unresolved acknowledgement, expiry/deadline fencing, claim policy changes, admission loss, launch settlement, concurrent claim ownership and atomic rollback. Jobs expiry/backoff is synthetic, not natural parent death. Matching files support reuse of historical proofs without broad rerun.

ParentOOM script `BACKEND-OCR-001-native-diagnostic-parent-oom-03.py` hard-pins old image and8 source hashes; its host args --image/--image-id/--postgres-container/--env-file/--evidence-dir do not remove internal old-image constraints. Do not substitute932 silently. Historical script SHA256: `767c47ddfd641e5f5b0ea67a1a6c04eff50244a9209910128b49fc0de921ba04`. No new parentOOM execution is recommended by03 for this smallest packet.

## Completion and gates

Reused Fermat's completed Sol/high harness review; actual served model unverified. On resume its agent ID returned not_found, so no duplicate agent or review was started. Difficulty routing remains highest Astra/medium, high Sol/high, medium Sol/medium, low Terra/high, lowest Luna/high; this supporting lane reused the high-difficulty review.

Performed only text reads and standard-library in-memory hash comparisons using isolated -I -S -B Python; no application imports, test collection, tests, native/Docker/build/DB/model/Windows operations. A broad filename inventory encountered access-denied on unrelated review temporary directories; those paths were not retried or bypassed. Only this report and corresponding handoff are written. Previous interrupted inverse assertion is not a passed check.

Remaining: complete containment equivalence is unproved; current-image real runner is unexecuted; model/DB access, reviewed outer lifecycle and production target/release are unresolved. Contract10.3 Windows/Linux qualification and Linux-only availability require02/PM disposition;03 does not drop platform scope. Windows retries,04/08 activation and production admission remain held. Historical279 and14 remain scoped evidence, not invalidated or promoted.
