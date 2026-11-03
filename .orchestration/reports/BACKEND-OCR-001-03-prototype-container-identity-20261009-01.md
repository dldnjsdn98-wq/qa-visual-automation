# Backend03 — container identity packet preparation

BACKEND-OCR-001 / owner03 / revision prototype-container-identity-20261009-01.
2026-10-09 KST. READY_FOR_REVIEW, preparation only. Difficulty 중 (narrow metadata/target-context and secret boundaries); requested gpt-6.1-sol/medium; actual unverified. Branch/commit null/null. No duplicate support/new chat. Existing08 independent review follows PM intake.

## Authority, preserved work and pins

Cwd verified C:/Dev/qa-visual-automation (9dd752). Read live AGENTS, docs/prompts/03_backend.md, exact PM preparation activation and prior PM ownership-unknown handoff. Named shared4 files read, no writes; current revision present in all four (1ca6bb).

- Activation: .orchestration/handoffs/PM-prototype-container-identity-preparation-20261009-01.md, 3910 bytes / SHA256 979b23f462373ef7774a3b16b3cfd10e35741e60b464134aa67f85890504ed33.
- Live AGENTS: 15721 / 99145b016db5b87c3f37bddd9bda2d8118d57ec0a626b433773bc4b4c38e89be.
- Role03: 2618 / 2f522843b5ebfc04ae80c2dce2198382e445f397548c20b05f0d508bdd2ed079.
- Exact packet: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-prototype-container-identity-20261009-01/container-identity.ps1
- Final packet **5000 bytes / SHA256 e38950df36530258eaec0c7cac07eed160a1d2374eced12fcc4e0b2b905e447c**, ASCII without BOM / LF.

Direct human preparation choice yes is recorded by PM. This activation does NOT authorize current/live queries. Prior accepted source/synthetic/DB packet remain unchanged. User-reported DB script invocation1, STOP_NO_QUERY exit5, DBquery0, ownership UNKNOWN, additionalDB intent yes/activation false preserved. Phase1/2 ACCEPTED, Phase3 IN_PROGRESS, fullQ0 NO_GO, product12AC NOT_RUN unchanged.

## Exact future invocation — not activated

After independent08 review and PM obtaining/confirming concrete live scope, use an ordinary local Windows PowerShell terminal:

```powershell
& 'C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-prototype-container-identity-20261009-01/container-identity.ps1'
```

No password/input, admin requirement or execution-policy bypass. Script sets cwd to project root. One invocation includes **one** docker.exe named-container inspect. Operational maximum for proposed live packet is one; no automatic second call or retry. This is separate from the DB script, and does not consume/reopen its grant.

Fixed Docker argument string, passed via ProcessStartInfo.Arguments so PS5.1 native marshalling cannot strip the Go-template quotes:

```text
--host npipe:////./pipe/docker_engine container inspect --format "{{json .Name}}{{println}}{{json (index .Config.Labels \"com.docker.compose.project.working_dir\")}}{{println}}{{json (index .NetworkSettings.Ports \"5432/tcp\")}}" qa-visual-automation-postgres-1
```

Explicit local Windows named pipe bypasses configured currentContext selection without reading/displaying that context or endpoint. Non-Windows or nonempty process DOCKER_CONTEXT/HOST/TLS/TLS_VERIFY/CERT_PATH/API_VERSION overrides cause STOP_NO_QUERY/5 before CLI launch; values are never printed or changed. No context inspect/list, all-container list, version/info, .env, full inspect, credentials, host/network/provider/DB probes. docker.exe is resolved as an application only at future execution. A missing executable, unavailable pipe, denied CLI or launch failure stops; no fallback endpoint/runtime/install/start/settings changes.

Go template requests only container Name, one Compose working-dir label and NetworkSettings.Ports["5432/tcp"]. It never returns Env, all Labels, mounts, credentials or whole inspect objects. stdout is internally parsed as three JSON lines. Native stderr is drained and discarded; raw stdout/diagnostics are not relayed/saved on failure. Windows command-line quoting/Go-template behavior itself is NOT live-tested.

## Output and decision limits

Safe JSON schema: stage, status, reason, numeric exit_code; checks booleans when parseable; canonical metadata only when all expected values match. No observed arbitrary label/name values on mismatch.

Illustrative synthetic match:
```json
{"stage":"container-identity","status":"METADATA_MATCH","reason":"EXPECTED_FIELDS_MATCH","exit_code":0,"checks":{"name":true,"project_working_dir":true,"loopback_mapping":true},"metadata":{"name":"qa-visual-automation-postgres-1","project_working_dir":"C:/Dev/qa-visual-automation","published":"127.0.0.1:5433","container_port":"5432/tcp"}}
```
The next visible line is exit_code=0; script exits with that code.

- 0 / METADATA_MATCH: exact container Name "/qa-visual-automation-postgres-1"; string path normalized only for slash direction, trailing slash and Windows case; exactly one5432/tcp binding with string HostIp127.0.0.1 and HostPort5433.
- 2 / STOP: parseable name/path/loopback mapping mismatch (including missing path string, extra binding).
- 3 / STOP CLI_FAILED: nonzero CLI exit; raw diagnostics suppressed, no retry even if denial vs absence cannot be distinguished.
- 4 / STOP: malformed/missing metadata, unexpected stdout, missing CLI/local/child failure. No raw error text.
- 5 / STOP_NO_QUERY: local Windows target requirement or Docker override present. No values disclosed.
- Missing/ambiguous outcomes always STOP; no target renaming, alternative pipe/context or expanded lookup.

Metadata is untrusted evidence only. METADATA_MATCH does not prove present running/listener ownership, container provenance, physical volume, authenticated DB identity/rights or mutation safety. No DB YES recommendation is inferred automatically. Dedicated terminal/verified local docker.exe and named-pipe service remain environmental assumptions; local pipe may itself be implemented by a forwarding service.

There is **no hard total timeout**, automatic process termination or output-stream memory cap. Both redirected streams are drained asynchronously to avoid sequential pipe blocking; stdout >4096 characters is rejected after collection. WaitForExit may wait indefinitely. An interruption/exception after launch can leave an uncertain child; Dispose is not termination. Stop and report uncertainty; do not overlap/retry or substitute a runtime. No timeout executor, counters, locks, installation or state framework.

## Actual verification

Preparation calls: 9dd752 authority/root read; 7c5eab named handoff discovery/template/pin read; 1ca6bb named policy/state/output absence read; 18b02e exclusive packet creation; b4346d final source newline handling correction + ONE static parse and ONE pure synthetic reducer cycle.

7c5eab ended exit1 solely because rg wildcard path syntax was rejected on Windows (os error123), not permission denial; preceding exact reads succeeded. No denied access retry/bypass. The needed ownership-unknown handoff was read by its discovered exact path. No files deleted.

Exact static inspection:
```powershell
$parseTokens=$null
$parseErrors=$null
$packetAst=[System.Management.Automation.Language.Parser]::ParseFile($packetPath,[ref]$parseTokens,[ref]$parseErrors)
```
Final source pure check extracts ONLY ConvertTo-ContainerIdentityResult FunctionDefinitionAst and invokes its text through ScriptBlock.Create, with synthetic strings/native exit integers. The packet's main body, Get-Command, Process.Start and Docker/provider section are never invoked. b4346d/exit0, engine PowerShell7.6.5, parser errors0.

Synthetic cases (one cycle, ten inputs, all PASS):
correct(0), name mismatch(2), working-dir mismatch(2), nonloopback(2), wrong published port(2), missing label(null)(2), missing port(null)(4), extra IPv6 binding(2), malformed single line(4), denied CLI simulated exit1 with secret sentinel(3). Sentinel not reflected in any JSON. Fixture uses three JSON lines with Windows backslash working dir and CRLF ending; the same reducer source handles real output. These are simulated inputs, not an actual denied CLI call.

PowerShell5.1 runtime, Docker native quoting/template/pipe/context behavior, live container/host/network/provider queries, DB/password/SQL, installation/services and product tests: **NOT_RUN**. PS5.1-era APIs/ASCII source checked by inspection, newer parser is not PS5.1 runtime proof. Actual target invocations0. No existing suites rerun, past PASS not reattributed.

## Handoff

Only new own packet/report/handoff changed. No product/config/AGENTS/shared4/old artifacts mutation, remote push/deploy, credentials, installation, DB/storage creation, migration or deletion. File deletion policy preserved with no deletion needed.

PM → existing REVIEW-OCR-001/08: fixed local target, native quoting, minimal field output, safe STOP and honest limits delta review. Actual review start/result pending; preparation approval is not live success. PM then presents concrete live execution scope; no automatic activation. Current server ownership remains UNKNOWN.
