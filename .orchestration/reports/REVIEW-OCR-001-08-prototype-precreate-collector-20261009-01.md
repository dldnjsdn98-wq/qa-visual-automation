# REVIEW-OCR-001 /08 — PRE_CREATE synthetic collector

2026-10-09 Asia/Seoul. Revision `prototype-precreate-collector-20261009-01`.
Root C:/Dev/qa-visual-automation. Reviewer08 -> PM01. HIGH/requested gpt-6.1-sol high/actual unverified; branch/commit null/null. No additional subagent or reopening of completed Popper/Epicurus support.

## Decision and scope

**ACCEPTED_SOURCE_SYNTHETIC_COLLECTOR_ONLY**, findings `[]`.

PM directly activated existing REVIEW-OCR-001 for this new implementation. Live AGENTS, role08 and PM source-only activation were fully read. Latest shared4 projection (5cd974) agrees: precreate_collector INDEPENDENT_REVIEW_IN_PROGRESS, owner submission received/PM intaken, independent08 IN_PROGRESS/START_OBSERVED/high/solhigh, live_authorized=false. Earlier dispatch/waiting projection was superseded by this current specific record. Saved owner pair is READY_FOR_REVIEW. PM remains sole shared writer/adoption owner.

The completed guard and contract reviews remain closed. Their hashes are preserved as dependencies, not reopened. This result accepts bounded fake replay source and attributed synthetic evidence only. No actual collector/launcher/metadata/host/process/native execution, current observation proof, live runnable packet or permission is accepted.

## Exact reviewed pins

Paths below are relative to the confirmed root. Independent read-only check b09d64 matched5 submission pins +7 additional fixed inputs +16 evidence pins. Before hashing, each checked file and its full ancestry through the volume root was checked regular/nonreparse; exact bytes/SHA256 matched.

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
| worker/ocr/preparation_collector.py | 10828 | 2d5827037738657c9699491b09d61e2bead910e4e3cbd793aa2cd6b9687195e2 |
| tests/ocr/test_preparation_collector.py | 32394 | d48ee0fd8b0d0fde1c9f703d8f4f4559d00eafe979b57e583acb51f1475ad61b |
| .orchestration/reports/OCR-001-05-prototype-precreate-collector-20261009-01.md | 12533 | 485b24ac736aeef1ac2ad73fc99db41f4dbba68a0e3efb68d6d4302da60ed7d0 |
| .orchestration/handoffs/OCR-001-05-prototype-precreate-collector-20261009-01.md | 6085 | 81be742afb0537b16252fca9c30e71e2dd3409143106f16f2ffd9a00db8b94a6 |
| .orchestration/reports/OCR-001-05-prototype-precreate-collector-20261009-01/evidence-manifest.json | 3810 | 9394be3f02263da48f791b4f66d5f5b5bca30cdc92c6364e1e36734c4f2c490b |
| worker/ocr/preparation_guard.py | 20910 | 18bd7a2496a9122dd04e516cdb30dbbe7c2c981262804253949a2931e781a294 |
| docs/architecture/ocr31210-candidate-preparation-20261009-01.md | 30357 | 3dd2f191eed9288decfee9cf5975afc69bbb9287e998a7d677053ec7f37f1d0f |
| AGENTS.md | 15721 | 99145b016db5b87c3f37bddd9bda2d8118d57ec0a626b433773bc4b4c38e89be |
| .orchestration/handoffs/PM-precreate-collector-activation-20261009-01.md | 6205 | 0034c9aa91970e913696199c96d9973ef075204e1545975ebcbe0e81c8c29f0f |
| docs/prompts/05_ocr_verification.md | 2682 | 564238023e5c7ae3de5c4f1fe76ee107394516d4a58b36540ee3e493ebfe8e17 |
| pyproject.toml | 1064 | 55aff766409ac914d161f7c42ddfda7e8a8f8d80213791af6b23fe595423ce57 |
| worker/ocr/__init__.py | 697 | 4c407a0ab19db1821c7327aed0b206c3d6e36adca896d4fa3af2b844f008ce91 |

Manifest16 binds eight initial fixed-input snapshots, cycle-plan, corrected collector and final test snapshots, attempt JSON/log/XML, verification and completed support result. Original collector10896/b993a0c8bcbf7b2aa56e309c50450405b804ed90c5e45626ceb03b952c1c4c95 is preserved. Corrected source and test snapshots match live source/test. Optional fixture is absent and not needed. No broad inventory, external payload or denied observation is required by these fake tests.

## Independent implementation inspection — PASS_STATIC_REVIEW

Full new source/test, owner pair, activation and evidence records were read. The accepted guard's behavior is a preserved dependency; its39 tests were not rerun.

| Boundary | Source reasoning and saved test coverage |
| --- | --- |
| Default inert/fake-only | PreCreateCollector.__init__ only stores transport; SyntheticTransport copies primitive data, not callbacks. collect_precreate rejects missing transport DISABLED and requires exact type SyntheticTransport before accessing its slot. No subclass/duck/callable/boolean/live/environment/CLI fallback. Tests trap constructor evaluation and hostile hooks and assert no requests on invalid transports. |
| Finite18 requests | precreate_requests validates bounded cycle/synthetic snapshot labels, creates TARGET R, sorted13-node full ancestor/file union, then runtime/quiescence/lock/wheel summary. It issues no actual request: request dictionaries only. No model/archive/candidate-child/base-prefix/process/wheel discovery. Test oracle derives the required union from literal fixed contract paths, not collector constants; exact18 envelopes/order checked. |
| Envelope binding | _bound_fact requires exact response keys request/fact and exact request keys and values for collector/scope/contract/candidate/cycle/snapshot/ordinal/operation/subject. Ordinal exact int avoids False==0. Subjects/refs bind exactly without casefolded replay. OBSERVED/MISSING references must be printable nonempty synthetic: labels; bare prefix is inert and valid. Guard then checks Fact shape before adoption. Extra claims cannot become authority. |
| Partial and semantic failure | _seed initializes the whole finite set as UNKNOWN/null/null, never as MISSING. Missing response yields PARTIAL with prior facts and an attempted next request. Target MISSING continues; target OBSERVED collides; required MISSING, DENIED, explicit UNKNOWN, semantic node/runtime/pin/quiescence blocker stops. Invalid incoming Fact/envelope is retained as bounded received evidence but not inserted into facts. No prior PASS, retry, cleanup or later request consumption. |
| Stop/global-bounds precedence | Whole transcript primitive bounds are validated before replay; oversized/hostile later primitive data therefore invalidates transport even if an earlier response would block. After that, envelopes are processed sequentially. A terminal prefix prevents later envelope validation and later guard facts, though prior prefix may be reevaluated to build final plan. Tests distinguish these two layers, including denied first reply plus invalid later envelope vs hostile later object. |
| Bounded cloning/preservation | _clone accepts only exact builtin null/bool/int/str/list/dict; signed64 integers, printable strings<=512, nonempty printable keys<=160, depth<=12, width<=64 and total2048 visited/key units. Type tests occur before caller iteration/access; recursive cycles terminate on depth/budget. Copies at construction/replay/proposed facts/responses preserve caller transcript and isolate outputs/transport. Test cases cover bounds, hostile subclasses/objects, mutation isolation and deterministic replay. |
| Fake/live and guard safety | _result always emits SYNTHETIC_TRANSPORT_REPLAY_ONLY, UNBOUND, live_authority=false, real_observations=false, current_quiescence/current_child_termination UNKNOWN. Supplied fake true cannot change these fields or authenticate labels. PRE_CREATE guard plans preserve all actual false booleans, cleanup NONE and KEEP_IF_PRESENT. Full successful literal PLAN_CREATE is independently specified in tests, not only compared with guard output. |
| Purity/import boundary | Source imports only accepted .preparation_guard.evaluate_preparation, with no observation/action API. Default/fake path has no file/platform/environment/process/network/time/random/callback. Tests load a private synthetic package and exact two sources without executing worker package exports. Existing __init__/pytest config were inspected; no exports modified. Test AST/import/open traps are Owner-executed evidence, not reviewer executions or proof of a live Windows binding. |

No essential verification gap required execution beyond this source/evidence review. Actual Windows ancestry/no-link/hardlink/stable identities, authenticated absence/collision and TOCTOU, runtime/payload provenance, owned-child quiescence/termination and bounded authenticated return methods remain **UNBOUND**. That is an explicit scoped limitation, not a claim of a ready live packet.

## Owner cycle and pretest correction — attributed evidence

Owner collector cycle **1/max2**: PID52012, 2026-10-09T22:56:33.2476562+09:00–22:56:35.1672703+09:00, synchronous completion recorded. **122 PASS /0 FAIL /0 ERROR /0 SKIP, exit0**. Log1.42s, XML suite1.378s. Second invocation NOT_NEEDED/NOT_RUN. No failed invocation in this new revision; no reopening of guard's exhausted cycle.

Exact saved Owner command, not executed by08:

```powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
& '.\.venv\Scripts\python.exe' -B -m pytest -q -rs -p no:cacheprovider tests/ocr/test_preparation_collector.py --junitxml=.orchestration/reports/OCR-001-05-prototype-precreate-collector-20261009-01/pytest-01.xml
```

Attempt JSON pins nine live inputs plus exact command/environment/start/end/exit; cycle-plan predates the attempt. Final verification and log/XML agree. Independently parsed XML contains122 actual testcases, no failure/error/skip children, and27 function groups exactly matching source definitions. Relevant groups include all18 incomplete prefixes,11 request-binding edits,12 malformed-envelope variants,13 primitive-limit cases,17 invalid labels,7 incoming structural failures and10 semantic blockers. Stored results remain OWNER execution evidence; reviewer does not relabel them independent execution PASS.

Static support found two undocumented restrictions requiring characters after synthetic:. `git diff --no-index` between original/corrected pinned snapshots shows only removal of these two suffix checks in _labels/_bound_fact. Ordinary nonempty printable/prefix/cycle checks remain. Accepted guard source and contract are unchanged; nonempty synthetic: labels do not confer authority. Two focused tests cover bare snapshot/source prefixes, and their XML cases pass. This correction happened before the sole test attempt; initial source/support result retained, not rewritten as a failure or contract change. Popper COMPLETED_CLOSED/test-author execution0; no duplicate assignment. Earlier Epicurus stays closed.

## Actual reviewer checks and changes

- 7ab268 exit0: Get-Location confirmed root; Get-Content -LiteralPath/-Raw/-Encoding UTF8 read full live policy/role08/activation.
- 35455e/cd6fb6/50098f/dc3bd1 exit0: whole owner pair/source/test and named evidence records/manifest, current shared4 JSON-line projections, pyproject/__init__/handoff template. No Python source import or behavioral evaluation.
- b09d64: Get-Item regular/full-ancestor nonreparse, [IO.File]::ReadAllBytes, SHA256.HashData/ToHexString and exact byte/hash assertions passed for5+7+16 files. [xml]Get-Content, actual122-case count/zero failures and regex source-definition vs Group-Object/Compare-Object27-group checks passed. New own targets and optional fixture absent before writing.
- Exact diff command: `git diff --no-index -- .orchestration/reports/OCR-001-05-prototype-precreate-collector-20261009-01/preparation_collector.py .orchestration/reports/OCR-001-05-prototype-precreate-collector-20261009-01/preparation_collector-attempt01.py`. Combined b09d64 exit1 is the expected two-hunk difference, not a test/verification failure. No Git write.
- 5cd974 exit0: narrow latest shared4 projection confirms current review activation; `rg -n '^def |^class ' worker/ocr/preparation_collector.py` locates inspected functions. No broad environment inventory or permissions retry.
- Reviewer collector/guard behavioral or AST execution/pytest/live launcher/metadata/host/process/model/archive/wheelinventory/DB/Docker/install/download/venv/modelcopy/native/deletion invocations **0 / NOT_RUN**. A second Owner run was not automatically consumed.

Only this NEW reviewer report and matching own handoff are written. No owner/guard/contract/previous-review/shared-state edits or deletion. Branch/commit null/null; no cleanup/ACL/account/admin/ExecutionPolicy/commit/push/deploy/user action request/automation change.

## Remaining state and handoff

Findings `[]`. Exact live transport/identity/ownership/termination methods and any real packet remain unbound. Old UNKNOWN/denials/consumedlive0, DBownership UNKNOWN, Phase3 IN_PROGRESS/fullQ0 NO_GO/product12AC NOT_RUN and pause-on-user-action policy persist. This acceptance changes no actual authority or historical observation.

PM01 should whole-read and pin-check this final pair, adopt ACCEPTED_SOURCE_SYNTHETIC_COLLECTOR_ONLY in PM shared state, and separately determine any future reviewed/authorized scope. Final pair will be sealed/read back then sent once under existing human project coordination authorization. Delivery success is separate from PM intake/adoption and subsequent start/completion; no ACK is required.
