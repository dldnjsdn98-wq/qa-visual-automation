# OCR-001 /05 — PRE_CREATE collector source-only handoff

- Task / owner: OCR-001 /05, revision prototype-precreate-collector-20261009-01; root C:/Dev/qa-visual-automation;2026-10-09 Asia/Seoul. Difficulty HIGH/requested gpt-6.1-sol high/actual unverified.
- Status / activation: **READY_FOR_REVIEW** under PM source-only activation below; collector acceptance PENDING_PM_INTAKE. Accepted OCR31210 guard/contract unchanged and not reopened.
- Changed files: NEW worker/ocr/preparation_collector.py and NEW tests/ocr/test_preparation_collector.py; own report/handoff/named evidence only. Optional fixtures not needed/not created. All claims absent at parent intake. No shared-state/registry/__init__/profile/schema/API/lock/architecture/backend/frontend edit.
- Contract changes: NONE. Local synthetic response envelope/replay limits only; guard Fact/output contract unchanged. Static review caught an undocumented suffix restriction on synthetic: refs; parent removed it before first test. Initial source snapshot preserved; accepted source/test oracle unchanged.
- Branch / commit: null / null.

## Exact pins for intake

All paths below relative to the confirmed root.

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
|.orchestration/reports/OCR-001-05-prototype-precreate-collector-20261009-01.md|12533|485b24ac736aeef1ac2ad73fc99db41f4dbba68a0e3efb68d6d4302da60ed7d0|
|worker/ocr/preparation_collector.py|10828|2d5827037738657c9699491b09d61e2bead910e4e3cbd793aa2cd6b9687195e2|
|tests/ocr/test_preparation_collector.py|32394|d48ee0fd8b0d0fde1c9f703d8f4f4559d00eafe979b57e583acb51f1475ad61b|
|.orchestration/reports/OCR-001-05-prototype-precreate-collector-20261009-01/evidence-manifest.json|3810|9394be3f02263da48f791b4f66d5f5b5bca30cdc92c6364e1e36734c4f2c490b|
|worker/ocr/preparation_guard.py|20910|18bd7a2496a9122dd04e516cdb30dbbe7c2c981262804253949a2931e781a294|
|docs/architecture/ocr31210-candidate-preparation-20261009-01.md|30357|3dd2f191eed9288decfee9cf5975afc69bbb9287e998a7d677053ec7f37f1d0f|
|AGENTS.md|15721|99145b016db5b87c3f37bddd9bda2d8118d57ec0a626b433773bc4b4c38e89be|
|.orchestration/handoffs/PM-precreate-collector-activation-20261009-01.md|6205|0034c9aa91970e913696199c96d9973ef075204e1545975ebcbe0e81c8c29f0f|

Manifest binds16 exact evidence files including initial fixed-input snapshots, before/after collector source, test source, cycle plan, attempt JSON/log/XML, verification and support result. All nine live inputs/source/test checked against attempt01 after completion. No broad inventory or external payload dependency. Initial source10896/b993a0c8bcbf7b2aa56e309c50450405b804ed90c5e45626ceb03b952c1c4c95 retained for the pretest correction.

## Commands and actual PASS / FAIL / NOT_RUN

Parent integrated only selected new pure collector tests via:

```powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
& '.\.venv\Scripts\python.exe' -B -m pytest -q -rs -p no:cacheprovider tests/ocr/test_preparation_collector.py --junitxml=.orchestration/reports/OCR-001-05-prototype-precreate-collector-20261009-01/pytest-01.xml
```

Attempt1/max2: **122 PASS,0 FAIL,0 ERROR,0 SKIP**, exit0, pytest1.42s; PID52012/2026-10-09T22:56:33.2476562+09:00–22:56:35.1672703+09:00 synchronous completion. Second invocation NOT_NEEDED/NOT_RUN. Wrapper exact command/environment/inputs/start/end/exit/capture stored in attempt01 JSON, log and XML; no failed invocation in this revision. No guard-cycle/39-oracle rerun, permission retry, alternate runtime, whole/native suite.

Support Popper01a120e3-380c-7913-9f70-9941f4ba2fb6 HIGH/requested solhigh/actual unverified, test file only,27 functions/inline fake fixtures, author execution0 NOT_RUN; COMPLETED and CLOSED. Parent fully reviewed support and fixed source prefix discrepancy before execution. Earlier Epicurus remains closed; no duplicate assignment. Support is not independent08 acceptance.

## Acceptance IDs, blockers and review request

Synthetic evidence covers independent18 finite subjects/ordering/bindings, defaults/explicit fake-only type, partial/malformed/unexpected replies, unknown/denied/missing/collision separation, canonical node identity/link/runtime/pin blockers, terminal stopping, input/evidence isolation/determinism, primitive-copy limits, and guard integration/import/open traps. No unresolved synthetic-test failure remains; broader product/native acceptance IDs remain NOT_RUN.

Default construction is inert and missing fake transport fails closed. Exact SyntheticTransport replays bounded builtin response data only; no callback/live fallback/CLI/environment switch. Unrequested evidence remains UNKNOWN. Fake quiescence true and PLAN_CREATE never replace current_quiescence/current_child_termination UNKNOWN, UNBOUND live binding, false live authority/real observations, all guard false action/admission flags, cleanup NONE and KEEP_IF_PRESENT. Future current/authenticated Windows identity/ancestry/absence/TOCTOU/runtime/payload/owned-process/quiescence/termination/result-return methods remain unbound. This is **not a ready executable live packet**.

Actual/live collector/launcher/candidate metadata/process/provider/host/model/archives/wheel re-inventory/DB/Docker/install/download/venv/modelcopy/copy/build/native/ACL/account/admin/ExecutionPolicy/deletion/commit/push/deploy0 NOT_RUN. Historical denied model read and old UNKNOWN termination/grants preserved; current live authority0/DB ownership UNKNOWN/Phase3 IN_PROGRESS/fullQ0 NO_GO/product12AC NOT_RUN unchanged. No deletion, user action request or automation change.

- Review requested / result: PM intake then existing Reviewer08 independent collector source review; result PENDING. Focus default/fake-only boundary, bounded untrusted response bindings, terminal/partial preservation, UNKNOWN vs fake consistency and exact guard integration.05 does not activate08 or self-accept.
- Next owner / action: PM01 verifies exact pair/source/evidence, then assigns existing REVIEW-OCR-001. Send success, actual review start and completion must be recorded separately. No new chat or live execution grant is requested.
