# Backend03 — isolated DB configuration, remaining source scope

2026-10-16 Asia/Seoul. BACKEND-OCR-001 /03, isolated-db-config resume.
READY_FOR_REVIEW_CONFIG_ONLY_TEST_FILE_BLOCK_PRESERVED.
Difficulty medium; requested gpt-6.1-sol/medium; actual unverified.
Branch/commit null/null. Next owner PM intake -> existing08 independent source review.

## Authority and changes

Read PM-isolated-db-config-resume-20261016-01.md and original activation-20261014-01,
live AGENTS, role03 and named shared4 (5de932,7aac84). No shared4 edits.
The literal READY_CONFIG_ONLY_TEST_FILE_BLOCK_PRESERVED string was not found in
the four saved shared files at read time; PM's direct resume and exact handoff
authorize this scope. PM should reconcile bookkeeping; owner did not promote it.

Existing empty isolated-db folder was preserved, no directory recreation or
permission diagnostics. Added five files with apply_patch only:
standalone Compose JSON, empty interpolation env example, password-free host/
container JSON, pure connection-settings adapter and README. Root config unchanged.

PostgreSQL17-alpine and postgresql+psycopg match existing conventions. Separate
project qa-visual-proto-isolated-20261014/service isolated-postgres, nonexternal
project-scoped isolated_pgdata volume and isolated_db bridge. No root compose
merge, external data, shared volume name, host bind/import, privileged/host mode,
API service/build or automatic migration. Fixed proposed loopback5434 ->5432,
DBqa_visual_proto_isolated; API8003 remains a proposal only.

Required QA_ISOLATED_DB_PASSWORD uses Compose ${...:?...} interpolation, with no
usable default. Explicit empty --env-file avoids ambient/root .env loading.
No .env values read and no password requested/stored. The pure example adapter
rejects missing/blank secret and returns all six Settings keys; it does not apply
them, read ambient environment or start/connect anything. Never log its mapping.
Actual interpolation and adapter behavior are NOT_RUN; source expressions alone
are not a runtime fail-closed proof. A future caller must supply every key.

Host endpoint127.0.0.1:5434 versus future same-network container endpoint
isolated-postgres:5432 are distinct. Separate proposed host/container storage
paths are documented; neither storage nor network membership is provisioned.
README contains explicit file/project/env-file selection marked NOT_EXECUTED,
not a launch command. No deletion/cleanup instructions. Image tag is mutable;
no image digest or current availability claim. Names/volumes/ports/capacity UNKNOWN.

## Exact saved artifact pins

Base C:/Dev/qa-visual-automation/backend/dev/isolated-db/

| File | Bytes | SHA256 |
| --- | ---: | --- |
| compose.json | 881 | 540f19115b88a7c8cddf61a0482130bc291cdc2e21e4af1163cf26cc6e2e4ae7 |
| compose-inputs.env.example | 114 | 468829a9d28f234b97ecccd4e68a52dfa6fa0a557223a5861ec4f31685fbc87b |
| connection-settings.example.json | 638 | fd131570ab40853b303877215551cb94d71b7c4f74c281be50ce9920287473c7 |
| connection_settings.py | 719 | 125f2641ffb5a423f144facf95dfefb4acf28f027389b62720042ee84961a415 |
| README.md | 4333 | b3a04109b9e42076f526a043bf25943c28b7d48fcdb98d0a21f73b57df53f8f7 |

## Actual verification and limits

89d4a2/exit0: one independently permitted saved-config metadata cycle1/max2,
PowerShell7.6.5, 12/12 boolean checks true. No substitute test file or runtime.
Commands used Get-Content -Raw | ConvertFrom-Json for the two JSON files,
Get-Content for the empty env example, boolean property checks and Get-FileHash.
The exact source paths and hash results are above; no Docker CLI/provider called.
For example, actual read commands were:

```powershell
$configBase='C:/Dev/qa-visual-automation/backend/dev/isolated-db'
$configDoc=Get-Content -LiteralPath ($configBase+'/compose.json') -Raw | ConvertFrom-Json
$configExample=Get-Content -LiteralPath ($configBase+'/connection-settings.example.json') -Raw | ConvertFrom-Json
```

Checked standalone project/single service, existing image version, fixed loopback,
dedicated nonexternal unnamed volume, separate bridge, required-secret expression,
fixed DB/user, no build/host privileges or env_file, host/container endpoints,
password-free examples/empty input env, distinct storage, driver/API/UNKNOWN fields.
This is saved-config inspection, not Compose schema/engine execution or unit tests.

Existing four files' hashes matched pre-write7aac84 and post-write89d4a2:
- docker-compose.yml: 6d981dad7ddce50c529efef35ca7b603f889d9608cf07c1e79abe140744122c1
- backend/app/config.py: a2cb11dbd6772352a96086860fb2bfba30d54ef6b44dfd737f44466fa992ba28
- pyproject.toml: 55aff766409ac914d161f7c42ddfda7e8a8f8d80213791af6b23fe595423ce57
- .gitignore: c068019f935cf13647b81c2ad3cdf79d784a27bd3952c22efeaaab73e74e04e9

NOT_RUN: separately denied tests/backend/test_isolated_db_config.py creation/
execution, adapter import/synthetic tests/Python syntax runtime, actual Compose
interpolation/schema/CLI/socket, DB/authentication/app startup/storage/migration,
host/native/install/build/security/push/deploy/product tests. No replacement test
file, alternative runtime/agent or denied-route retry. Metadata inspection is
expressly allowed by the resume and is not a relocated version of the blocked test.

One orchestration call initially tried unavailable in-memory drafts and stopped
before any tool/file operation (Draft unavailable). Draft was reconstructed from
visible approved context, then written once with apply_patch. This is not a test
attempt, access denial or runtime fallback. No new permission failure occurred.

Historical failed writes/consumed permissions/old reports unchanged. No source
review reopening or duplicate support. Existing5433/data and ownershipUNKNOWN,
exit5/containerSTOP/terminationUNKNOWN/live0/fullQ0NO_GO/Phase3 status preserved.
Configuration acceptance cannot establish runtime availability or data isolation.
Independent08 source/config review remains pending after PM intake.
