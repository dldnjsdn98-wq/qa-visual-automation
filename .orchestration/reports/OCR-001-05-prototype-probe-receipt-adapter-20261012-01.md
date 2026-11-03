# OCR-001 /05 — fake probe receipt adapter implementation

Revision `prototype-probe-receipt-adapter-20261012-01`, 2026-10-12 Asia/Seoul. **READY_FOR_REVIEW**, SOURCE+FAKE only. Difficulty HIGH: session identity, incremental freshness, termination and synthetic-evidence isolation have material failure impact. Requested **gpt-6.1-sol/high**, actual **unverified**. Branch/commit null; no Git command performed. Independent implementation acceptance is PENDING.

The separate default-disabled adapter now connects the accepted fake supervisor to the unchanged bounded runtime reader. Its public envelope always retains fake provenance, UNBOUND, current runtime/quiescence/child termination UNKNOWN and execute/admission/live/real false. The first and only new focused invocation passed **183/183**, exit0, with no failures/errors/skips. This does not establish actual Windows runtime behavior or product acceptance.

## Authority and immutable inputs

Activation: `.orchestration/handoffs/PM-probe-adapter-implementation-20261012-01.md`, 4901 bytes/SHA256 `67f2833bf609334a1120d06007ac03658bb1f8348edea77f32814cdf85636496`. Four narrowly captured shared projections showed IMPLEMENTATION_IN_PROGRESS / ACTIVE_TURN_OBSERVED / CONTRACT_ACCEPTED_SOURCE_FAKE_ONLY / live_authorized=false. PM remains sole shared writer; no shared projection was changed by05.

Accepted contract `docs/architecture/probe-receipt-adapter-20261011-01.md`: 20647/`d87b2e2c4d7cb467106d9eb95fa6b0eb645a295f7af24600dd82abea621226c2`. Independent contract review pair: report17906/`d9d717b725fe0b8f72cf2dd718aae7f22371d0d905302ef128d94402314e2abc`, handoff8180/`b025d74bd224e9066959f231314c0e0e35d8f1d2b9c41d5d101dcbfe66bda2f1`, ACCEPTED_CONTRACT_SOURCE_FAKE_ONLY. Contract review is distinct from the implementation review now requested.

Accepted dependency sources unchanged: `worker/ocr/preparation_windows_binding.py`27063/`9338f17a131131448faa6971c980d3dc6195fdc891dd4a0d9c6b05a91b7ba3be`; `worker/ocr/preparation_probe_supervisor.py`31356/`06d742e281e59697950d337411053c3d5c872bd37ad5e53e864bf71b7b44b728`. All10 fixed inputs unchanged after execution, including live AGENTS15721/`99145b016db5b87c3f37bddd9bda2d8118d57ec0a626b433773bc4b4c38e89be`. Its byte-exact owned snapshot also matches. Fixed inputs and exact runner were checked before invocation and after; ancestry nonreparse verified on named artifacts.

Supplemental PM MCP retry-exception notice was read and pinned separately. No applicable outstanding denied call exists here; retry0. No permission failure occurred in this task, no effective-setting change was inferred from the user report, and no execution scope/count was expanded.

## Changed files and contract effects

| New file | Bytes | SHA256 |
| --- | ---: | --- |
| `worker/ocr/preparation_probe_adapter.py` | 26202 | `1edf51b8c3904d345bb8de3b70cbaaed3a72e2a92f1d1f2a703682264f8fa0a2` |
| `tests/ocr/test_preparation_probe_adapter.py` | 64158 | `415d9f886c73928e0f53b0e480eba678db2405bc1e6c674cff50922842276211` |

Own report/handoff and named evidence are also new. No accepted dependency/contract/API/profile/registry/guard/collector changes were needed. No deletion or environment setup was needed.

The adapter captures only the same-call new_session opaque token/cycle/request, takes direct begin/poll returns, validates bounded detached frames and exact typed requests, and consumes bridge/adapter/witness latches before begin. It rejects binding, provenance, replay and regression before semantic closure/cancel/time/output/exit checks. Invalidity is terminal; prior validated diagnostics remain bounded. No supervisor `_session`/native handle reads, extra snapshot(), automatic cancel/release/retry/sleep or actual factory activation occurs.

Only an eligible complete fake frame feeds an exact private eight-key receipt through a one-use sealed runner to BoundedRuntimeReader once. Failure receipts remain private with tagged context. Reader shape, exact fake source_ref and actual runner consumption are checked. Existing signed/large integer pointer mismatch diagnostics are preserved. The public validator requires the exact outer schema and nested fake labels; bare receipt/Fact and label loss fail. Trusted injected Python is not an authenticated capability or hostile-code sandbox.

Support Dewey `01a13059-5e1f-7db0-b543-234b3ac95d5c`, HIGH requested sol/high, actual unverified, owned only the new test file and performed static work with execution0. Parent inspected final tests, pinned and saved exact support-final bytes, closed the completed agent and alone executed the focused run. Support completion does not constitute independent08 implementation review.

## Actual command and evidence

Owner invoked only the prepared new wrapper:

```powershell
& '.orchestration/reports/OCR-001-05-prototype-probe-receipt-adapter-20261012-01/run-fake-cycle.ps1'
```

Exact interpreter `C:/Dev/qa-visual-automation/.venv/Scripts/python.exe`: 274424/`0b471133e110cfb53a061cad528ce8e517d7b9ac41a0a396c39ad795a487fc14`. Arguments:

```text
-B -m pytest -q -rs -p no:cacheprovider --noconftest tests/ocr/test_preparation_probe_adapter.py --junitxml=.orchestration/reports/OCR-001-05-prototype-probe-receipt-adapter-20261012-01/pytest-01.xml
```

Environment: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, PYTHONDONTWRITEBYTECODE=1, PYTEST_ADDOPTS='', PYTEST_PLUGINS=''. Wrapper uses Start-Process Hidden/PassThru, retains the returned owned process handle and waits only on it; no process discovery/adoption/kill. Previous approved wrapper mechanism was read/reused, not executed or edited.

Attempt01 started `2026-10-12T14:09:09.4789357Z`, ended `2026-10-12T14:09:12.5358999Z`, owned pytest PID14748/handle obtained, EXIT_OBSERVED, exit0, errornull. Pytest reports **183 passed in 2.35s**; XML confirms183 cases, failures0/errors0/skips0; stderr empty. **1 invocation of maximum2**, first PASS sufficient, no second invocation. Historical consumed cycles remain unchanged.

All22 contract rows executed as46 parametrized cases; the additional137 cases cover bounded types/sizes, exact fake services, opaque-token primitive rejection, semantic priority, invalidation latches, bridge exceptions, detached data, outer-envelope loss, one-use request/runner, unchanged reader integer semantics and poll/cycle cap boundaries. Total43 test functions. C1: row09 uses b'{' then J[1:]; CLOSE_FAILED is an issue; row13 is clean ACTIVE/RUNNING/UNKNOWN partial. Normal TERMINATED/CONFIRMED without EOF continues to a permitted poll; last-poll success is admitted. Retained stdout4097 is INPUT_INVALID; retained4096 plus observed4097 sentinel is OUTPUT_LIMIT.

Harness directly evaluates only the three named sources, with accepted dependency pins and imports/callbacks trapped; only required stdlib json is allowed. Source native factories/classes, dangerous builtins and supervisor snapshot/cancel/release paths are forbidden callbacks, checked during teardown. Inert API/clock/lock supply all observations. Real probe processes0 and real Job API calls0.

Owner then ran `verify-evidence.ps1` for artifact checks only, without any additional Python/source execution: all22 row prefixes present; XML/log/count agreement; attempt start/final binding; source/test before-after-live-invocation snapshots match; support-final snapshot matches; all10 fixed inputs and runner unchanged; AGENTS snapshot matches; named ancestry nonreparse. Results in `verification.json`. The41-entry named manifest is `evidence-manifest.json`, **10692 bytes**, SHA256 **`14ce90ea650522880c8350ce4d6909bfe1db2686b16d2908345cfe2f191ed8da`**. It includes actual saved snapshots/logs/XML, not inferred historical artifacts. Report/handoff seals and delivery are recorded separately to avoid circular pins.

## Acceptance, remaining work and handoff

PASS evidence applies only to OCR-001 adapter contract01..22 and the enumerated SOURCE+FAKE boundaries. Actual Windows/API/Job/probe/native/host/query/start-stop/model/archive/install/venv creation/DB/Docker/security/settings/automation/Git/push/deploy/deletion: **NOT_RUN/0**. No fullQ0/native qualification or product12AC verification was executed. Current/runtime/termination/quiescence and DB ownership remain UNKNOWN; live authority0. Preserve Phase1/2 acceptance, Phase3 IN_PROGRESS/fullQ0 NO_GO/product12AC NOT_RUN, historical supervisor149/148 counts and historical NB01 snapshot-certification limitation.

Known implementation blocker: none identified by owner, static support or focused run. Remaining mandatory gate is **PM intake → existing08 independent implementation review** on this exact pinned source/test/report/handoff/manifest. No self-acceptance or direct08 activation. Delivery, actual review start, review completion and acceptance must be recorded separately. PM alone changes shared status. A future real adapter needs separate authority and actual evidence; this source/fake submission does not grant it.
