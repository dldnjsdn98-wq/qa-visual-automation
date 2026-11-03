# PM r4 PURE verification feasibility, continuation 02

## Decision and authority

**Named-source route is feasible for meaningful bounded Python verification; full pytest entry purity remains conditional on missing ecosystem evidence and separate authority. No execution is authorized by this report.** Three source-coupled regression suites are statically registered in the frozen main target. This is pre-execution feasibility, not implementation correctness review or closure of HYI08-001..007.

Same sidecar, no worker/task/model reset. Requested high / gpt-6.1-sol / high; actual **unverified**. Parent owns exact-r4 intake/provenance/state. Historical -01 preserved. Its read limitation was a scope interpretation error, not access/model failure; ordinary metadata shell reads are allowed. No permission failure occurred.

Live `AGENTS.md` and `.orchestration/handoffs/PREP-HYPERV-READINESS-001-r3-corrections-01.md` were read; the latter matches b063ddd1f54f00d7f6eac093549cf5dbfbeace67827eccbb37d34e41f7e4d703. The handoff permits static work and requires separate meaningful verification, independent 08 closure, then PM activation. This sidecar changes none of those gates. Seven findings remain **OPEN**, full PREP **blocked**, actual query **read0 / grant UNCONSUMED**, fullQ0 NO_GO / 12AC NOT_RUN / PROOF BLOCKED. No human rerun is requested.

## Actual reads and attribution

Root: `C:/Dev/qa-visual-automation`. S = `.orchestration/reports/PREP-HYPERV-READINESS-001-03/`; C = `.orchestration/reports/PREP-HYPERV-READINESS-001-03-r4-01/`. Only five C metadata files, nine S files and two authorities were read/hash-sized. Python was inspected as bounded text, never imported/evaluated/parsed; PS/JS remained data. Map JSON decoding inspected metadata exports/aliases only. Oversized outputs were followed by bounded reads of relevant omitted portions. No broad search/history audit/filesystem inventory.

`Get-Content -LiteralPath`, explicit-file rg, Get-FileHash/Get-Item returned exit 0: **reader success, not test success**. Hash/size receipt `695cd5` observed all 16 inputs; nine source, four pinned metadata and two authority declarations agree. This is not replacement of parent's 47-input/51-file intake or execution before/after evidence. Observed C candidate: SHA256 b4dae85f12d6440c0c6c4a2f90e1c3b49395d47114aa5ee5860d6d2f03215720 /19276; invocation: 0cc559b2a9322e688e8eca22a214a9cd80b0738d7ffb5c63d555200eb3a95f6a /13822; map: f00c7d44cbc36b6c2fd5bed1cda7264134bb32a842f1637fe7a0bc21e9dcf89f /64211. Candidate has no self-hash.

Read C leaves: candidate.json, invocation-r4.json, fake-results-r4.json, test-case-map-r4.json, integration-notes.md. Read S leaves: readiness.ps1, readiness_policy.py, payload_source_fake.py, test_readiness_policy.py, agent-binding.js.txt, test_payload_stream_regression.py, test_evidence_regression.py, agent_source_fake.py, test_agent_source_regression.py.

## Entry, registration and source effects

References below are one-based lines in S files, not executable receipts.

- Main `:19-29` names three pytest plugins, registers assertion rewriting before import, and aliases each callable `test_` export as `test_r4_<module-without-test_>_<function-without-test_>`. Marks stay on those function objects. Static registration is concrete; the three modules declare no custom fixtures/hooks. External config/plugins/import resolution can still affect collection.
- Main `:45-53`: two non-autouse module fixtures read PS text and construct SavedPredicates. `:769,894` reads JS in bodies. Payload tests `:18-26,113` and agent tests `:22-30` read current sources and two before snapshots in bodies. Import-time Path.resolve performs filesystem metadata access. None uses dot-sourcing/engine entry; this is not zero filesystem I/O.
- Imports: main -> pytest/importlib/json/re/pathlib and local tests/adapters; policy -> json/math/re; payload adapter -> ast/json/re; agent -> dataclasses/hashlib/json/math/re. Top-level work: constants/templates/regexes/classes/decorators/LABELS. Defaults are inert; no real executor default. Agent `str | None` annotations require compatible Python (normally 3.10+), unprobed. Dataclass/pytest decorators execute dependency code, so owner-source inspection cannot certify dependency startup.
- Policy `:147,496` requires injected payload clock/writer/reader; controller dispatch defaults None. Selected tests use memory lists, supplied values, model reentry and injected failures. Scripted clocks do not read time; CapturingWriter keeps rows in memory; serialization returns bytes. Arbitrary API callbacks would need separate scrutiny.
- Payload adapter `:160-333,538-755` uses ast.parse(mode="eval") on translated condition data plus whitelist validation/handwritten evaluation. A future test invokes this bounded parser, not PS or builtin eval/exec; none was invoked here. SavedAdmission compares templates, mutates data and invokes fake clock/writer. Native query text in _DISPATCH_TAIL is opaque; attempt models dispatch intent only. Future authority must permit this data adaptation; current parser-execution prohibition holds.
- Agent adapter `:81-112,248-643` hash-checks reviewed bytes, compares four complete source productions and runs a handwritten model. Dispatch/timer/store/publish are memory traces, not tool/native/JS/scheduler calls. ASCII/integer/finite-program limits preclude general JS runtime certification.
- Named Python inspection found no direct subprocess/network/PS/JS/shell/environment/PATH/CWD mutation/filesystem write or builtin eval/exec/fallback. __import__('os'), tool and query strings in rejection/anchor cases are data. This excludes neither dependency effects nor shadowed imports.
- **PS/JS direct entry is impure and forbidden.** PS sets script state/preferences, reads UTC ticks, queries Get-Service/Get-CimClass/Get-CimInstance and exits. JS `:18,201-217,234,248-279` loads/stores evidence/admission/reservation, arms timers and dispatches actual exec_command/write_stdin. Only inert source/model routes are eligible for consideration.
- Pytest may write cache and ordinary/assertion-rewritten bytecode even at collection. Decorators allocate large strings at import (main `:619`); serializers consume CPU/memory. Collection-only/deselection do not avoid startup/import effects. This route requires permitted inert reads/data parsing and memory changes; parent must resolve cache/bytecode effects explicitly.

## Meaningfulness and frozen binding

The map declares M001..M064, P001..P023, E001..E017, A001..A033. These are **source export inventories**, not collected/parametrized/executed counts. New P/E/A aliases in the map follow the main loader's rule; main aliases retain original names. Static registration is supported; runtime discovery/success is **NOT_RUN**.

P001/P003/P007/P008 consume PS via SavedAdmission and compare scripted post-writer denial/dispatch or mutations; A007/A009 consume JS/reference bytes and compare finite-program traces/rejections; E005/E008/E011 invoke current policy selected-value/event/omission APIs. M025 compares operative admission with policy callbacks. These exercise source/adapters rather than replay fake-results; literal/order checks remain supplemental. No adapter correctness or finding closure verdict follows.

`invocation-r4.json.tests.command` and `test-case-map-r4.json.future_command` contain exactly the same frozen text and sole target; both bind candidate `PREP-HYPERV-READINESS-001/03/r4-01`, the C map and NOT_RUN provenance:

```text
.venv/Scripts/python.exe -m pytest .orchestration/reports/PREP-HYPERV-READINESS-001-03/test_readiness_policy.py -q
```

**Conditional authorship: NOT_RUN / NOT_CURRENTLY_AUTHORIZED.** After parent establishes full entry eligibility and separate external-human authority, the ordinary human PowerShell expression (cwd `C:/Dev/qa-visual-automation`) is:

```powershell
& '.\.venv\Scripts\python.exe' -m pytest '.orchestration/reports/PREP-HYPERV-READINESS-001-03/test_readiness_policy.py' -q
```

Frozen interpreter/target/argv selection is preserved. No extra flags/environment changes are authorized. Authorship is not human approval, launcher retry or execution evidence.

## Specific absent evidence for a bounded parent read

Do not expand this sidecar's read scope. Parent can separately resolve:

1. Two required data inputs actually opened by tests: C `before/readiness.ps1.txt` (candidate pin 3dea0d9e74810df766f4e089773471d4b15225ba2a8c6f7dcb0bab0f84ff5ca4 /12034) and C `before/agent-binding.js.txt.txt` (4be8eb83f481f127538d429cd9c5873c775b5314719f1258c6067f62207c08de /20347). Candidate names both; this sidecar did not read them. Parent's intake can supply attributable bytes/hashes without re-running anything.
2. Project-root `pytest.ini`, `.pytest.ini`, `pyproject.toml`, `tox.ini`, `setup.cfg`; root, `.orchestration/`, `.orchestration/reports/`, S `conftest.py`; package `__init__.py` on that chain. Record presence/absence/content. Establish rootdir/confcutdir statically; only if needed add corresponding exact C:/Dev or C:/ ancestor config/conftest paths.
3. `.venv/pyvenv.cfg`, interpreter identity/compatibility, pytest/pluggy dependency evidence, plugin entry points and `.pth`/sitecustomize/usercustomize startup. Installed filenames are unknown; parent should derive bounded exact paths from trusted metadata, with no runtime probe. Verify bare imports resolve pinned modules, including shadowing/import-mode effects.
4. Existing external-shell PYTHONHOME/PYTHONPATH, PYTEST_ADDOPTS/PYTEST_PLUGINS/PYTEST_DISABLE_PLUGIN_AUTOLOAD, bytecode/cache/user-site/startup and explicit selectors/config/plugins. Distinguish unknown/absent/empty. `.venv` alone is insufficient; changing flags/environment/autoload needs separately bound authority.

These are missing purity/provenance inputs, not new implementation findings or permission failures. Until resolved, the complete entry route is **conditionally feasible, not statically certified or executable**.

## Required corrected verification provenance

Parent must retain exact candidate ID/path/hash, all nine sources and required data/config/dependency inputs with raw SHA256/size **before and after**; live authority/handoff hashes; exact map/invocation hashes before/after, alias-to-suite binding and any drift. This sidecar's observed hashes are not execution before/after hashes.

Separate command authorship, human authorization, launch, collection and completion. Receipt fields: external-human PowerShell channel/version, cwd, `.venv` identity, dependency/plugin/startup/import evidence, environment states without secrets, exact command/argv/flags, candidate/map/invocation binding, UTC/zoned start/end, unabridged stdout/stderr path/bytes/SHA256, process exit, actual suite/alias/node outcomes and counts/skips/deselections/failures/errors from raw evidence. Per-suite exit only if exposed, not inferred from aggregate exit. Record allowed/unexpected filesystem/environment effects and hash drift.

App failed launcher and single consumed Python-start diagnostic remain historical: no retry/fallback/alternate runtime/install. Predecessor USER_REPORTED186/0.53s remains executionhash/exit/time/raw UNKNOWN. New fake-results has suite_started false and counts/exit/receipt/time null; no PASS or zero collected count is inferred. Successful future verification would still need independent 08 closure and separate PM activation; native remains read0/unconsumed until those gates.

## Delivery

Only NEW `.orchestration/reports/PM-hyperv-r4-pure-verification-feasibility-20261004-02.md` created; -01/source/state preserved. Actual checks: authorized inert reads/hash/size comparisons. Owner runtime/import/evaluation/parser/pytest/collection/PS/JS/native/network/probe/child execution **NOT_RUN**. No messages/git/install/restart/human rerun request. Remaining gates: parent ecosystem/input evidence and separately authorized verification.
