# Backend03 — dedicated isolated-config tests

2026-10-17 Asia/Seoul. BACKEND-OCR-001 /03. READY_FOR_REVIEW_TEST_DELTA_ONLY.
Medium / gpt-6.1-sol medium requested; actual unverified. Branch/commit null/null.
PM-isolated-config-tests-resume-20261017-01.md read at4cb989. Existing zero-byte
test file observed before apply_patch implementation. No repeated creation.

## Change and coverage

Only tests/backend/test_isolated_db_config.py plus own report/handoff changed.
Test source6641 bytes / SHA25661362476793fc58785f63e1b6b683385f0847e98112e9900fbe8fdd4ddcd9dc1.
Stdlib-only unittest source loads the adjacent pure connection_settings.py with
importlib, not backend.app/Settings/driver/conftest. No runtime/provider mocks
pretending to prove real DB behavior; adapter itself executes on synthetic inputs.

Eight methods cover complete six-key host/container output and distinct storage;
missing secret argument; blank/nonstring secrets on both targets; invalid targets;
Unicode/reserved-character/whitespace secret preservation with no stdout/stderr
or Path write calls; independent mutable results; poisoned ambient variables
and strict Path.read_text allowlist to prevent root .env fallback; saved Compose
required-secret/dedicated-data and password-free example assertions.
Only synthetic secrets are used. Mocks and environment changes are scoped/restored.
Compose source assertions are not actual interpolation/schema/engine validation.

## Permitted route evidence and actual command

Stored own prototype-first-cut20261009 report records fc7ee8/exit0 project .venv
Python pytest success and exact project path. Current saved pyvenv.cfg version
3.12.10 and executable presence read at71154e, no interpreter startup probe.
Current dedicated-test activation permits minimum pure verification on this
established route. No historically blocked Python route is retried; this is not
inferred from the separate empty-create grant.

Single run2a4284/exit0; Python3.12.10 / pytest9.1.1 / pluggy1.6.0.
Cycle attempt1/max2, failed attempts0; **8 passed, 29 subtests passed in0.25s**.
No no-change rerun or expanded suite. Exact invocation:

```powershell
& 'C:/Dev/qa-visual-automation/.venv/Scripts/python.exe' -I -B -m pytest -c pyproject.toml --noconftest --import-mode=importlib -p no:cacheprovider -o addopts= -o usefixtures= -v --tb=short tests/backend/test_isolated_db_config.py
```

Process env during invocation: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1,
PYTHONDONTWRITEBYTECODE=1; PYTEST_ADDOPTS/PYTEST_PLUGINS/PYTEST_DEBUG unset.
All five prior process values saved/restored in finally without printing them.
-I removes ambient Python path/user-site effects; -B prevents bytecode;
--noconftest prevents app/DB conftest loading; importlib mode avoids test path
insertion; autoload disabled and cacheprovider disabled. Reviewed explicit
pyproject contains only testpaths for pytest; addopts/usefixtures cleared.
No pytest external auto-loaded plugins, app startup, DB fixtures or data writes.

f035b0/exit0: scoped git diff --check passed; same test hash before/after run.
Acceptedconfig5 and .gitignore hashes match71154e before/f035b0 after:
- compose.json881/540f19115b88a7c8cddf61a0482130bc291cdc2e21e4af1163cf26cc6e2e4ae7
- compose-inputs.env.example114/468829a9d28f234b97ecccd4e68a52dfa6fa0a557223a5861ec4f31685fbc87b
- connection-settings.example.json638/fd131570ab40853b303877215551cb94d71b7c4f74c281be50ce9920287473c7
- connection_settings.py719/125f2641ffb5a423f144facf95dfefb4acf28f027389b62720042ee84961a415
- README.md4333/b3a04109b9e42076f526a043bf25943c28b7d48fcdb98d0a21f73b57df53f8f7
- .gitignore330/c95c807dacfc425b9890d2f887df66afe23c813adb6f2592d8c59ae44a4fc18c

## Limits and handoff

NOT_RUN: real Compose interpolation/schema/CLI/socket, DB authentication or
connections, host/native/install/build/service/migration/security/ACL/delete/
push/deploy and full backend/product suites. Pure success cannot establish
Docker/5434/8003 availability, runtime isolation, DB ownership or termination.
No accepted config/ignore source edits or completed review reopening.
Previous denials/consumed grants and Phase3/fullQ0/live0 preserved.
No blocker found in this test delta. PM intake -> existing08 independent
test/source/evidence review -> PM adoption. Owner does not self-accept.
