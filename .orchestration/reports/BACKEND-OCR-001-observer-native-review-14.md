# Independent observer native capture14 review

Disposition: **PASS_SCOPED_L1**, with actual JUnit verdict **PASS_KILLED_ATTEMPT**. The frozen saved evidence satisfies the reviewed single shortpeak witness for this immutable image. No blocking discrepancy found. This does not establish production qualification or admission.

Authority: `.orchestration/handoffs/PHASE-3-observer-native-capture-01.md`, read fully. Review used saved-file reading, hashing, JSON/XML parsing and arithmetic only. No Docker query, capture repeat, native execution, product/candidate import, test invocation, DB/model operation or source edit was performed by this reviewer. Only this report was written. Requested Mill Sol/high configuration remains unverified.

## Invocation and source identity

Outer preflight records the approved interpreter with `-E -B`, no optimization, exact capture10, pins13 and fresh03-14 evidence directory. Parent records25 frozen build13 artifacts checked. Outer result records one approved attempt, no retry, exit0, from `2026-09-26T02:46:38.2076260Z` to `2026-09-26T02:46:45.5706364Z`; parent assessment records tool chunk `de59e0`. Both outer logs are zero-byte. They are not the basis for test success: the complete saved JUnit and Docker command results provide that evidence.

Image: `sha256:932ae646c7e8873083724512859bfa89ce0e3c3c7ee1093c6260788d76d66d51`, metadata linux/amd64. Independently verified all115 raw/LF pairs agree across frozen pins, inner-inputs, host preflight, manifest source-before/source-after and current host files. This supplies the previously NOT_RUN image-internal source equality for the115 selected paths, not every installed image file. Capture snapshot and current capture10 both hash to `7f77286aa437b977bb1d8d6b99157b28b841b51ec4853071aa7cadf1889b073c`; source-pins hash is `3600a69758a30cd2829c74d5e785538562ddf10d6e06ff5fe23fb923da0e5f40`. Manifest artifact hashes match saved bytes.

The frozen inner code verifies sources and limits before exec into pytest as the same PID1. The exact selected node is `tests/backend/test_ocr_containment.py::test_native_pressure_and_owned_tree_cleanup[shortpeak]`, with frozen `--noconftest` and no added observer plugin. JUnit contains exactly that testcase:1 test,0 failures,0 errors,0 skipped; Docker logs independently report1 passed. Raw harness status is `PASS_SCOPED_L1`, consistent with the actual testcase rather than merely a generic observer status.

## Fixed setup, diagnostics and attempted allocation

Create argv records network none, read-only root,128MiB tmpfs,512MiB memory, memory-swap equal to memory, no init and no pull. Restricted inspect confirms memory/swap536870912 and network none; in-source diagnostics establish `memory.max=536870912` and `memory.swap.max=0`. Root/tmpfs settings are command evidence, not additional inspected fields.

Observer PID1 and direct child PID7 share cgroup membership `0::/`; child identity is pid7/ppid1/pgrp7/start_ticks499. Observer start_ticks450; cgroup inode454. The unchanged passing setup asserts a fresh dedicated membership, zero initial pressure counters and stable retained child identity before release. Initial created-container evidence has never-started timestamps and OOMKilled false.

The ready message proves335544320 bytes (320MiB) touched; observed child RssAnon339841024 is at least the baseline. Final authoritative pre-gate memory.current401285120 yields headroom135585792 bytes =129.3046875MiB, within64..160MiB. Source ordering confirms this authoritative read follows baseline diagnostic persistence and precedes gate release. No pre-gate read error is recorded. Both bounded diagnostic snapshots have empty errors; observer-only child is explicitly null. Snapshot properties survive in saved JUnit; temporary snapshot files from the removed container are not claimed as separately retained artifacts.

Observer-only memory.current is60526592 and baseline-ready memory.current401285120. Their `atomic:false` marker is material: cgroup/process samples are sequential, and memory.stat/process RSS categories overlap. These numbers must not be summed into a byte attribution or treated as simultaneous accounting.

Ready and attempt messages carry the same nonce `4b846e180c984d94a9bcb34fe4a60927`, pid7 and fixed234881024-byte (224MiB) increment. `attempted=true`, `identity_valid=true`, outcome exit, child exit−9. This proves the fixed allocation was attempted; it does not prove the full increment became resident or that completed over-limit RSS occurred.

## Timing and causal witness

Both endpoints are from the surviving observer's monotonic clock. t0=5257215837 precedes gate-byte write; t1=5449025210 is the observed retained-child terminal endpoint. Independent arithmetic gives191809373ns =191.809373ms, strictly below250000000ns. This is the reviewed conservative observer interval, not JUnit duration, Docker lifecycle duration or a kernel kill timestamp.

Events before setup and before gate are all zero. Authoritative events_after minus events_before_gate equals max288, oom2, oom_kill1, with low/high/oom_group_kill0. Together with the retained direct-child−9 result, nonce-validated attempt, stable identity, fresh participant constraints and surviving observer, this satisfies the fixed causal oracle `PASS_KILLED_ATTEMPT`. It does not claim a general per-process kernel OOM attribution API. Helper metadata explicitly retains `child_attribution:false`; its `events_current=0` is earlier helper metadata, not the authoritative after-event read, and does not negate the direct L1 delta.

Daemon OOMKilled is true, while docker wait reports0, natural terminal inspection says exited/exit0, and complete JUnit exists. Thus OOM activity occurred in the container and **observer death was not observed**. OOMKilled alone must not be interpreted as PID1 OOM death. This is not a DB claim-owner/lease recovery demonstration.

## Ownership, terminal evidence and cleanup

Exact owned container ID: `7cbe41314e49be38931280b09e6c05c4c9495486bd28f7d313c7325bde684769`.

Name: `qa-l1-4f9f97b1aff343c5be9bc3fed4589b60`; owner label `BACKEND-OCR-001-L1-capture-03`; matching nonce `4f9f97b1aff343c5be9bc3fed4589b60`. Created, natural-terminal and pre-removal inspections consistently match that ID/name/owner/nonce/image/resources tuple.

All10 recorded Docker commands exited0 in order: image inspect, exact-name discovery, create, ownership inspect, start, wait, natural-terminal inspect, logs, pre-cleanup inspect, plain exact-ID rm. Counts: create1/start1/wait1/stop0/rm1. No force, volume removal, kill, retry or post-lifecycle query is recorded. Source publishes terminal facts before removal; saved terminal.json agrees with natural_terminal and terminal_before_remove. The final rm returned the exact owned ID successfully. This positively acknowledged removal supports cleanup; no post-removal absence lookup was performed or inferred.

JUnit records owned_tree_stop_confirmed=True, owned_pid7 and cleanup0.001510799s; helper reports direct child reaped/no residual runnable cgroup work. External cleanup_confirmed=true, launch_uncertain=false, stop_requested=false. Outer/observer exits0, child−9 and ten CLI exits0 remain distinct. Windows-host directory fsync is not claimed, as recorded by the capture.

## Frozen evidence identities

Under `.orchestration/reports/BACKEND-OCR-001-native-apply-linux-evidence-03-14/`:

| File | SHA256 |
|---|---|
| manifest.json | ec8262ae18246c5e2cca3cc7b058bfe528355aab6f974a87815853d641426191 |
| inner-inputs.json | 0170c72c9c509e1d2b2f47fba0093f04315e7f1a969cad1f0fc6652eeb20b1c6 |
| result.xml | bab54baa310a8ddfc5aa780f22ae33b9e10d06bd47ab38ffb410b2d94403a26b |
| terminal.json | 2960de797dd4ea08a3c51ee02664267601ee7d1c736a58eea9c3f194b837595b |
| container.log | 39a4f245c52d9585700fab9738ba6208a9305ab611e30bc812c05a82f49deb1f |

Under `.orchestration/reports/BACKEND-OCR-001-observer-native-outer-14/`:

| File | SHA256 |
|---|---|
| preflight.json | b560d97acb907386f1ea54db91e9decd81e8278a1982a8a8f49a7e11b26f29be |
| result.json | 17af808ce8682ec40bac2a71bca2579bbb42bcb4e18c6b3d55ef1721327fc362 |
| facts-extracted.json | fa73dfd6154194bf5a5dd7bb691b32ab38c1e470b67c38364431a93ae4b2a091 |
| parent-assessment.json | 0dae5a5ab527b701507002f331174f65d22e4dbbcc33ffe0a4f7fcbf0fd2697a |
| stdout.log and stderr.log (each) | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |

## Scope retained

Build13 basef77ac9e44ae96ef2c90b8053ea08c31f8be030f824196b0ae4db6d462c84e51f differs from historical05/08 base2f17fc044b579bab302c2e8054d3a686e2cb9a83de48e70534b94cd8ebbe06a9. This is not a matched-environment comparison; no improvement or byte savings may be attributed solely to observer import changes. Host dependency drift and limits of build-stage package evidence remain; no extra runtime inventory query was made.

This scoped512MiB short-attempt PASS does not establish2GiB/300s production behavior, model operation, lease recovery, broader Windows behavior or admission. Historical06/07/08 evidence is preserved. Windows3/historical cleanup2/04/08/allAC gates remain held; no Phase3 ACCEPTED decision is made. Further work requires PM decision, not an automatic repeat.
