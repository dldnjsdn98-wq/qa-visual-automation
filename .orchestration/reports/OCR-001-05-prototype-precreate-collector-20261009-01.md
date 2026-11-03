# OCR-001 /05 — prototype-precreate-collector-20261009-01

2026-10-09 Asia/Seoul. Status **READY_FOR_REVIEW**. Root C:/Dev/qa-visual-automation; branch/commit null/null. Difficulty HIGH, requested gpt-6.1-sol/high, actual unverified. Existing guard/contract acceptance preserved; this collector requires new independent implementation review after PM intake. Independent collector acceptance PENDING_PM_INTAKE.

## Authority, dependencies and ownership

PM source-only activation `.orchestration/handoffs/PM-precreate-collector-activation-20261009-01.md` fully read:6205bytes/SHA2560034c9aa91970e913696199c96d9973ef075204e1545975ebcbe0e81c8c29f0f. Live AGENTS fully read:15721/99145b016db5b87c3f37bddd9bda2d8118d57ec0a626b433773bc4b4c38e89be. Role05 prompt2682/564238023e5c7ae3de5c4f1fe76ee107394516d4a58b36540ee3e493ebfe8e17 and relevant shared-state matches read. Current root confirmed. Exact NEW claims were absent at parent intake, matching PM1052af.

Dependency contract fully read: `docs/architecture/ocr31210-candidate-preparation-20261009-01.md`30357/3dd2f191eed9288decfee9cf5975afc69bbb9287e998a7d677053ec7f37f1d0f. Accepted `worker/ocr/preparation_guard.py` fully read:20910/18bd7a2496a9122dd04e516cdb30dbbe7c2c981262804253949a2931e781a294. Neither is edited or reopened. This revision creates only `worker/ocr/preparation_collector.py`, `tests/ocr/test_preparation_collector.py`, this own report/handoff and named evidence. The optional fixture file was not needed and remains absent. No registry/__init__/profile/API/schema/lock/architecture/backend/frontend/shared-state edits; no broader claim or substantive contract change.

## Small source-only replay design

`PreCreateCollector(transport=None)` is inert at construction. `.collect(cycle_id,snapshot_ref)` and `collect_precreate(...,transport=None)` fail closed DISABLED without an explicit exact `SyntheticTransport`. Transport accepts bounded inert builtin response-list data only. No send/read/execute method, callback or arbitrary live/duck-type/subclass transport is bound. Missing/invalid fake data has no default/live fallback. No CLI, environment switch, boolean authority, automatic retry or cleanup exists.

`precreate_requests` builds the finite contract PRE_CREATE set only: TARGET R, sorted full ancestry/file NODE union, then launcher runtime/quiescence/lock summary/wheel summary. No model-root, archives, candidate child metadata, base_prefix exploration, process inventory or wheel inventory request is issued. Paths/baseline/expectations are literal contract planning constants; they are not observations.

The new replay envelope is local source orchestration, not an expansion of the accepted guard Fact contract: each request binds collector/synthetic-scope/contract/candidate/cycle/snapshot/ordinal/operation/subject; response has exactly request+fact. All bindings must equal the fixed request, ordinal must be an exact integer, observed/missing source_ref must start synthetic:. Guard validates the full proposed Fact/input shape and semantic node/runtime/pin consistency before accepting an incoming Fact. Malformed response remains in bounded received evidence but is not inserted into facts. Semantically valid blocking facts remain preserved; they are not considered successful observations.

All unrequested facts remain explicit UNKNOWN/null/null, including the full finite node list. Missing reply is PARTIAL, explicit UNKNOWN/DENIED is STOPPED, allowed target MISSING continues, required-object MISSING blocks, and observed target is a collision. Wrong refs/subjects/extra claims/malformed values cannot become absence or a saved PASS. Failed binding or terminal guard reason stops later request consumption. Unknown reasons solely for unrequested facts do not block collection of its next fake fact; an incoming UNKNOWN itself always stops. Thus staged collection cannot manufacture quiescence or look past an already blocked earlier request. No result/termination records or post-create/post-install facts are collected.

Exact bounded data cloning avoids caller hooks and retains independent evidence/fact/output copies: builtin dict/list/str/int/bool/null only, maximum12 depth,64 entries per list/dict,2048 visited/key units,512 printable ASCII string characters,160 per nonempty key, signed64-bit integers. Type subclasses, floats, tuples, hostile keys/objects, oversized or cyclic data fail closed. Constructor and collection both copy bounded data; repeated replays have no live attempt cursor and do not mutate the supplied transcript. Exceeding finite response count is invalid before a request; reached envelopes are validated sequentially, while primitive-data bounds are global. These are conservative replay limits, not authorization limits for future host access.

Output always has SYNTHETIC_TRANSPORT_REPLAY_ONLY evidence scope, UNBOUND live binding, live_authority/real_observations false and current_quiescence/current_child_termination UNKNOWN. A fake true quiescence may satisfy guard consistency and yield PLAN_CREATE, but current UNKNOWN remains unchanged. Every accepted guard plan still has execute/registered/qualified/available/admission false, cleanup NONE and partial_candidate KEEP_IF_PRESENT. The wrapper is not a ready live execution packet.

## Static dependency and test execution boundary

Collector imports only `.preparation_guard.evaluate_preparation`; the accepted guard has zero imports. Package worker.ocr/__init__ imports adapter/profile modules, so selected tests use a private synthetic package with direct-file guard/collector loading without executing worker package/native imports. Production __init__/exports are unchanged. This isolation was chosen before any execution or denial, not as a workaround. Module-level initialization/default construction has no environment or transport query.

Read exact pytest configuration: pyproject.toml1064/55aff766409ac914d161f7c42ddfda7e8a8f8d80213791af6b23fe595423ce57; worker/ocr/__init__.py697/4c407a0ab19db1821c7327aed0b206c3d6e36adca896d4fa3af2b844f008ce91. Root/tests/tests-ocr conftest.py absent. Testpaths include other suites, so only the new collector file was selected. Project .venv was the sole authorized pure runner; plugin autoload off, -B and no cacheprovider. No installation/runtime probes or guard-cycle reruns.

Nonoverlapping test support Popper01a120e3-380c-7913-9f70-9941f4ba2fb6, HIGH requested gpt-6.1-sol/high actual unverified: completed only the new test file with inline fake fixtures, author execution0/NOT_RUN, and is CLOSED. Parent read the whole test file and confirmed finite-subject oracle, full output/literal PLAN_CREATE, shape/bounds, terminal stopping, preservation and purity-trap ordering. Parent owns collector source, integration and sole focused test cycle. Completed earlier Epicurus remains CLOSED. Support does not replace08 independent review.

## Actual checks, evidence and live gaps

Actual focused collector synthetic cycle used **1/maximum2 invocations**: **122 passed,0 failed,0 errors,0 skipped**, exit0; pytest summary1.42s (XML suite1.378s). Owner shell PID52012; start2026-10-09T22:56:33.2476562+09:00/end22:56:35.1672703+09:00; synchronous completion confirmed. Second invocation NOT_NEEDED/NOT_RUN; there is no automatic grant/reset or broader follow-on run. No permissions block or alternate-runtime attempt occurred here.

Before execution, named evidence `cycle-plan.json` recorded the new collector purpose, maximum2/used0 and sole runner/owner. Exact-byte snapshots were made for source/guard/contract/live policy/activation/role prompt/pytest config/package init. Initial collector pin10896/SHA256b993a0c8bcbf7b2aa56e309c50450405b804ed90c5e45626ceb03b952c1c4c95 is preserved. Support static review found the initial source incorrectly required a suffix after synthetic:; the agreed rule required the prefix and ordinary nonempty printable ASCII reference. Parent removed that undocumented suffix requirement before any test execution. Two focused tests exercise prefix-only snapshot/source refs, which remain inert synthetic labels. The test file/literal expectations and accepted guard/contract were unchanged. The initial source snapshot and corrected attempt01 snapshot are separate; this is a resolved pretest source issue, not a failed invocation or contract expansion.

Exact test command from the confirmed root:

```powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
& '.\.venv\Scripts\python.exe' -B -m pytest -q -rs -p no:cacheprovider tests/ocr/test_preparation_collector.py --junitxml=.orchestration/reports/OCR-001-05-prototype-precreate-collector-20261009-01/pytest-01.xml
```

Wrapper used `2>&1 | Tee-Object -FilePath <named evidence>/pytest-01.log`, captured `$LASTEXITCODE`, and saved exact command/environment/source+input snapshot pins/start/end/owner PID/status in attempt-01.json before/after synchronous execution. Loading exact new project sources in the test harness is distinct from executing an actual collector/host observation. No guard test file, old consumed grant or native suite was selected.

The122 cases (27 test functions including parametrized cases) cover independent18-request finite ancestry/file ordering and bindings; every incomplete prefix; inert default and exact fake-only class boundary; hostile duck/subclass/caller hooks; labels and bare synthetic:; denied/unknown/missing/collision distinctions; malformed/extra/absent envelope fields; ordinal bool vs int and exact cycle/ref/subject identity; guard Fact shape before adoption; link/alias/hardlink/path/runtime/pin/quiescence blockers; preserved unknown rest; later-envelope stopping; bounded type/depth/width/total/string/integer data; transcript input/output/transport snapshot isolation; repeated deterministic replay; static import/action analysis and scoped open/import traps during module load/default/fake collection with a preloaded accepted guard. Full literal successful plan and all actual false flags were asserted. Earlier39 guard oracles were not rerun.

### Final exact source/test/evidence pins

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
|worker/ocr/preparation_collector.py|10828|2d5827037738657c9699491b09d61e2bead910e4e3cbd793aa2cd6b9687195e2|
|tests/ocr/test_preparation_collector.py|32394|d48ee0fd8b0d0fde1c9f703d8f4f4559d00eafe979b57e583acb51f1475ad61b|
|.orchestration/reports/OCR-001-05-prototype-precreate-collector-20261009-01/evidence-manifest.json|3810|9394be3f02263da48f791b4f66d5f5b5bca30cdc92c6364e1e36734c4f2c490b|

Manifest binds16 exact evidence files: eight initial named-input snapshots, cycle plan, corrected source/test snapshots, attempt JSON/log/XML, final verification and completed-support result. At22:57:30.4180714+09:00 final verification confirmed all nine live source/test/fixed input sizes and hashes match attempt01, including unchanged accepted guard/contract and live policy. No broad inventory was performed. Optional fixture NOT_CREATED; no omitted external payload is required for these fake tests.

Future live observation methods remain UNBOUND: authenticated/current Windows full ancestry/no-link/hardlink and stable object identities; exact bound absence/collision observations and TOCTOU checks; launcher/runtime result ownership and termination; unresolved-child quiescence; bounded authenticated result return; current lock/wheel-summary provenance. These cannot be replaced by fake bools/IDs/pins or an expected .venv cfg. No executable live packet, command grant or model-read resolution is provided.

Actual/live collector transport, launcher, candidate metadata, process/provider/host/model/archive/74wheel inventory/DB/Docker/install/download/venv/modelcopy/copy/build/native OCR/delete/ACL/account/admin/ExecutionPolicy/commit/push/deploy are0/**NOT_RUN**. Only selected pure fake replay/guard integration tests ran. Historical modelread denial, old child termination UNKNOWN, current live authority0, DB ownership UNKNOWN, Phase3 IN_PROGRESS/fullQ0 NO_GO/product12AC NOT_RUN persist. No deletion or user action request is needed; no automation was changed.

Next owner PM01: intake this exact source/test/evidence and own pair READY_FOR_REVIEW, then assign existing08 independent collector implementation review. No unresolved synthetic test failure remains. Real-transport/current-identity/owned-process observation methods are still unbound; no ready live execution packet exists. No direct08 activation or self-acceptance. Transmission, review start and review completion remain separate facts.
