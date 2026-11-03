# Backend03 — five fixed readiness reads, PREPARATION ONLY

2026-10-17 Asia/Seoul. BACKEND-OCR-001 /03. READY_FOR_COMMAND_REVIEW.
High / gpt-6.1-sol high requested / actual unverified; branch/commit null/null.
PM readiness preparation/choice read a5824b/ff6fe3, user exact five reads eachmax1
approved after review/activation. No new question. Actual R1..R5 requests0;
external/surrogate processes0. Prior config claim remains consumed and untouched.

## Fixed entry point and requests

Future wrapper only, after08 review and PM activation:
`& 'C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-isolated-readiness-20261017-01/readiness.ps1'`

Root cwd C:/Dev/qa-visual-automation. Fixed existing docker.exe path
C:/Program Files/Docker/Docker/resources/bin/docker.exe / SHA256
60028870931ea6e91955bfeaee358ec6c6920f6162c17a3d828c3c82ab3c3599.
f9ba31 named metadata hash matched, no CLI launched. Exact argv:

| Request | Arguments / provider |
| --- | --- |
| R1 | info --format '{{.ServerVersion}}\|{{.OSType}}' |
| R2 | image inspect postgres:17-alpine --format '{{.Id}}' |
| R3 | volume inspect qa-visual-proto-isolated-20261014_isolated_pgdata --format '{{.Name}}' |
| R4 | network inspect qa-visual-proto-isolated-20261014_isolated_db --format '{{.Name}}' |
| R5 | Get-NetTCPConnection -LocalPort 5434 -State Listen; only LocalAddress/LocalPort/State |

R1..4 use unchanged argv via ArgumentList. To keep requests local without
reading Docker config/credentials or querying context, child environment removes
DOCKER_CONTEXT and pins DOCKER_HOST=npipe:////./pipe/docker_engine. Nonempty
inherited TLS/TLS_VERIFY/CERT_PATH overrides stop before that child launch.
Parent environment unchanged, no values logged. This local endpoint selection
is part of this new packet for review, not a changed global Docker setting.
Inherited Docker config/API version/provider behavior remain limitations; no
claim of physical daemon ownership, full environmental isolation or atomicity.

R5 uses the SAME existing current PowerShell7 executable as an owned child:
C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe
301368bytes/SHA256362a356ce7f0940ec74f73a8fc2c990a2cc24a38a11c90bbd8eca947110ad139.
Named current ProcessPath metadata only2c4859, no startup probe. Wrapper rejects
a different current executable. Child argv: -NoLogo -NoProfile -NonInteractive
-File <packet>/read-port5434.ps1. Child directly imports the exact SystemRoot
System32/WindowsPowerShell/v1.0/Modules/NetTCPIP/NetTCPIP.psd1 with
-SkipEditionCheck, no UseWindowsPowerShell/compatibility-session/fallback request.
Compatibility is NOT_RUN/UNKNOWN; unsupported import/query returns safe UNKNOWN
exit3 and stops, not another runtime or expanded port query. Module/provider
internals are not qualified or pinned by this preparation.

## Classification and failure boundaries

Pure classify.ps1 consumes only id/nativeexit/bounded stdout/stderr strings.
R1 accepts strict version|linux/windows; R2 only sha256 plus64lowerhex; R3/R4
only exact expected name. Error/extra diagnostics/empty/malformed output stop.
Absence requires exit1, empty stdout and exactly these request-specific errors:
- R2: Error response from daemon: No such image: postgres:17-alpine
- R3: Error response from daemon: get qa-visual-proto-isolated-20261014_isolated_pgdata: no such volume
- R4: Error response from daemon: network qa-visual-proto-isolated-20261014_isolated_db not found

Other CLI versions/localizations/error forms remain UNKNOWN, never inferred
ABSENT. R5 child recognizes empty successful exact-filter result, or exact
ObjectNotFound FQID CmdletizationQuery_NotFound[, _LocalPort, _State] paired with
Get-NetTCPConnection (literal full strings in source), as empty filter. Any other
provider/module/access/transport error is UNKNOWN. These provider semantics are
source-reviewed intent, not actual provider observations. Outer R5 classifier
requires exact JSON shape and0exit/no stderr; present rows1..16, valid IP string,
numeric5434 and StateListen, exactly three row fields. No owner/PID metadata.

Only allowlisted status/codes and valid daemon/version/imageID/listener fields
are emitted. Raw error/env/credential/list data never persisted/output. Unknown
stops sequential cycle; remaining request records stay attempted0/NOT_RUN.
READS_COMPLETED means all five classified, not permission to reuse resources or
READY_FOR_DB. Missing image never triggers pull; existing resources never trigger
reuse/delete/start. Names/listener metadata are not ownership or isolation proof.

## Persistent max1 and owned-process handling

New readiness.claim exclusive CreateNew before any request. Known claim flag set
immediately after successful Open, then write/flush/dispose; partial failure still
consumes cycle, no reset/delete/rerun. No prior config marker reused.
Each fixed request has attempted(max1)/started/completed, native exit,
parent-exit/drain/timeout/output-limit/cancel/cleanup flags, bounded character
counts, elapsed_ms and descendantUNKNOWN. Completion means final parent+drain
confirmed; classification may still be UNKNOWN for a completed error response.

Owned child only; two512char async read buffers with bounded strings<=4096 each,
counts capped4097. Raw text is discarded after classification. Finite30s monitor
per request,10ms polling, at most one owned-parent Kill and3s exit wait; no global
process scan/tree kill. Final classification after guarded wait/metadata/dispose/
clock cleanup. Timeout/read/output/cleanup uncertainty cannot become success.
Cycle stops on first uncertain request, so no concurrent child or next request.
No hard total wallclock/descendant/atomic-filesystem guarantee: OS calls may block,
provider internals are unknown, pending reads/descendants may outlive parent.

Sanitized readiness-result.json CreateNew records all five records and UTC
observation start; no overwriting. Receipt failure STOP4/chat, no retry. Missing
final receipt after hard termination means unknown progress, not evidence0calls;
persistent claim still forbids a second cycle. Observations are sequential and
subject to TOCTOU, not one atomic availability snapshot. Preflight hashes are
not locks; input/executable changes stop for review, no repin/install/fallback.

## Exact saved files and actual pure checks

Base C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-isolated-readiness-20261017-01/

| File | Bytes | SHA256 |
| --- | ---: | --- |
| readiness.ps1 | 8665 | 73c2b05f4aedd9737142738bbfd645ecaa1151181022b3f17c575a1482312b87 |
| classify.ps1 | 3276 | 5aee285ce81e6e7f652f124a203b83bd485ac885370e78c2220d484f9b13b6d0 |
| read-port5434.ps1 | 1388 | b59e940830d98cffcfed2bdddb946c429601936e53f39f867d28c04f26123b9a |
| test-classifier.ps1 | 4139 | 47f9c4dc6d5f15de7a96d247673876ed071d07e7ed647c21d8ca10ee0ef542e9 |
| pure-results.json | 1640 | 0d7a4bb3c66cf6c4c79027df47709bee69417f0541519b8f97bfa62d5ffca628 |

7629c4/exit0, existing PS7.6.5: ONE pure cycle1/max2,24/24PASS, no failures.
Actual command: & '<packet>/test-classifier.ps1'. Test source calls Parser.ParseFile
on classifier/wrapper/R5 (zero errors or test abort), extracts ONLY pure classifier
FunctionDefinitionAst and invokes only that function with synthetic strings.
No dot-source or invocation of wrapper/R5, Import-Module/provider/Process.Start.
24 cases cover valid daemon/image/names/IPv4/IPv6, exact absent forms, other-name
notfound, empty/unknown nonzero, denied/transport/extra diagnostics, malformed
JSON/wrongport/extraPID and contradictory absence. Secret sentinel never appears
in classified JSON. Saved result lists only names/status/PASS, not raw inputs.

f9ba31 exact pins read and claimfalse/receiptfalse. Actual five request counts0,
real/surrogate external children0. Dynamic timeout/cancel/process/provider/module/
Docker behavior NOT_RUN. No fullQ0 repetition or wider tests.

Only new own packet/report/handoff written; accepted config/test/ignore/shared4
unchanged. No other resource/port/5433DB query, imagepull/create/start/reuse/build,
installation/security/ACL/account/delete/commit/push. History/grants/Phase3/fullQ0
preserved. PM intake -> existing08 independent command review -> PMactivation;
owner does not execute or self-accept during preparation.
