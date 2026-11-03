# BACKEND-OCR-001 / 03 — transport and integer-token delta r2

2026-10-25 Asia/Seoul. Owner source/fake submission READY_FOR_REVIEW; independent08 acceptance PENDING. Requested gpt-6.1-sol/high, actual unverified; PM Astra/medium unchanged. Branch/commit null/null. Only DIAG-TRANSPORT-01 and DIAG-WIRE-01 were changed. DIAG-SNAP-01 stays CLOSED for the inert seam and DIAG-EXIT-01 stays CLOSED for the fixture-only -File scope; neither suite nor the nine exit processes was rerun.

Actual01 remains CONSUMED/readinessFAIL/DBcompletionUNKNOWN, actual02 NOT_AUTHORIZED, finalPhase3 BLOCKED. This new revision is an immutable source delta, not a new execution grant/cycle or actual application binding.

## Precise changes and correction of prior claims

New source: C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/.

| Boundary | Implemented delta |
| --- | --- |
| ready.py valid_transport / resolve_transport | Restore required exact bool/Int32-equivalent transport types, cancel_requests0, stdout/stderr character counts and exact bounded length agreement before parsing. Missing fields reject. Ints exclude bool/subclasses and must fit signed32bit, matching original PS int type. Existing start/exit/drain/error/stderr/native0-or2 agreement remains. |
| ready.py parse_reply / _canonical_integer | JSON parse_int processes actual integer tokens only. Canonical nonnegative decimal tokens are accepted; -0, negative, leading-zero, float/exponent and nonfinite forms reject. parse_float/parse_constant reject number forms the wire never permits. Quoted strings/escaped keys are not rewritten. Duplicate-key,53-key/version2/value/type/enum predicates remain delegated to the preserved implementation. |
| policy.ps1 Test-DiagTransport / Resolve-DiagTransportReply | Restore the literal original Test-IsolatedDbTransport typed/zero-cancel/character-length guards under a new pure name, then retain exit-to-child agreement. The original strict raw integer-token parser is reused unchanged. |
| Reuse | r2 loads the preserved r1 ready/policy definitions inertly. It does not copy/rework snapshot, close ownership, caller or exit fixtures. New validate.ps1 is fixed to two components and fixed focused inputs; it is not an arbitrary-command runner. |

The original guard was read at C:/Dev/qa-visual-automation/backend/dev/isolated-db/start-20261018-01/policy.ps1:50–65. Its count semantics are .NET String.Length, not UTF-8 bytes. Python uses UTF-16 code units, including non-BMP/lone-surrogate accounting, for this transport check. Both private wire parsers additionally retain their4096 UTF-8-byte bound; neither limit was relaxed.

Correction: the prior owner report's assertion that all original transport prerequisites were retained was too broad. Its new resolver and positive fake omitted cancel_requests/stdout_chars_capped/stderr_chars_capped, so the recorded PASS established only its submitted assertions. The original report/receipts remain unchanged. r2 now requires a fully populated positive transport and tests each missing/wrong-type/nonzero/mismatched/out-of-cap condition.

New data cases.json has49 wire +71 transport cases. Every case declares the complete expected public result: child (all53 fields or null), accepted, health_observation and lifecycle_complete. Both languages independently compare all four outcomes, including coherent full, partial, busy, no-response, timeout and null cases. This corrects the earlier matrix's incomplete health/lifecycle comparisons for nonnull children.

Integer boundaries include rejected_scopes:-0, close_attempts:-0, canonical0/1, SA counts1/2/32/33/64/65/2147483648 and noncanonical float/exponent/leading-zero forms. Escaped keys/stage/cycle values and internal decoder tests prove numeric-looking string contents do not invoke the integer callback. No regex modifies the JSON document. Transport cases include all five typed integer fields, required flags, zero cancellation, exact count equality,4096/4097 boundaries and a4096-UTF16-unit astral string whose codepoint count would be wrong. Fully populated partial/busy/null transport outcomes are also compared.

New focused test: C:/Dev/qa-visual-automation/tests/backend/test_prototype_ready_transport_wire_delta.py. Old source/test/pins/claims/results/08 reports,20261023 check49 and actual01 evidence were not edited. The original guard behavior still rejects the failed/null predecessor; no diagnostics or physical0 inference overrides it. All writes were limited to the new r2 source, focused test and own new evidence/pair; destinations were absent before authoring.

## Fixed execution and actual results

Pre-execution public-pins.json4803 bytes/SHA256 0aafba90dbc2e1bf72f5d3c192ae494ac900f6220dc6f531ac5f0c2a08fc7491 binds19 public inputs: new source/test/cases/harness, reused definitions/monitor, executors, environment hashes and original guard/check/receipt/review inputs. dispatch-01.json1397/e25e945d665a57e5a16dbcafbb3dcab22af112f8d0c9c883ac4ebecb76fe0626 fixes exact commands/counts/result paths before either test. Claims use new r2 paths and CreateNew before tests; no old claim/allowance was reused.

Both tool outer shells use fixed PS7 C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe, loginfalse, cwd C:/Dev/qa-visual-automation. Exact first command:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/validate.ps1' -Component Python -PinsSha256 '0aafba90dbc2e1bf72f5d3c192ae494ac900f6220dc6f531ac5f0c2a08fc7491'
exit $LASTEXITCODE
```

Its single Python child command:

```text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_prototype_ready_transport_wire_delta.py --tb=short
```

The prior clean-environment definitions are reused, not the prior A/B entries: Windows SystemRoot/WINDIR/PATH/TEMP/TMP/USERPROFILE/LOCALAPPDATA/APPDATA/PROGRAMDATA plus PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, PYTHONDONTWRITEBYTECODE=1 and empty PYTEST_ADDOPTS/PYTEST_PLUGINS. Cleared child environment hash da8b2ac50c171de3feb4228a1254e744497a260e8d256786f01e612c372c7db6. Retained-effect tripwires deny actual application/driver/OCR imports, network/process/thread starts and file mutations/credential-file open; modules are compiled inertly. No closed gate/caller tests are invoked.

The existing owned-child monitor is reused as definitions only with the new fixed fake-Python StartInfo:20s plus3s owned termination allowance,4096 retained characters, no secret loader. No extra monitor/auth/host probe process is started.

After Python exit and stream drain, exactly one second command:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/validate.ps1' -Component PS -PinsSha256 '0aafba90dbc2e1bf72f5d3c192ae494ac900f6220dc6f531ac5f0c2a08fc7491'
exit $LASTEXITCODE
```

The PS matrix is entirely in-process; additional PS child starts0. Its pinned explicit environment-input subset is SystemRoot/WINDIR/TEMP/TMP, hash5c23ad405a77687a6bf26118d75675488be61e6fd66db9e731a023256cf96e81. It evaluates fabricated data only. Typed descriptors deliberately create int/long/double/bool/string/null test values; these casts are test construction, not production parser coercion. Recursive JSON-kind/value comparison checks all four outcomes and the entire child, independent of object-property order.

| Actual invocation | Result |
| --- | --- |
| Python component, tool b9cff9 |outer0; one Python attempt/start;8 tests PASS in0.06s; nativeexit0, parentexitconfirmedtrue, streamsdrainedtrue, cancel0, no timeout/overflow/cleanup error; stderr empty |
| Python monitor/time |430ms; toolwall0.823915s; UTC14:31:26.6085518→14:31:27.3141684 |
| PS component, tool bc0f2a |outer0;49 wire +71 transport =120 complete expected outcomes PASS; original guard and null predecessor rejected; no additional child process |
| PS time |toolwall0.7354236s; UTC14:31:44.8174950→14:31:45.4116806 |

UTC samples are on2026-10-25, corresponding to23:31KST that date. Tool/monitor/test time intervals differ. Both calls completed directly; no yielded live session or retry. Python's8 tests include the same49/71 full-outcome loops; the wrapper's wire/transport/predecessor summary slots are PS-component counters and stay0/false for the Python component, not claims that those pytest assertions were skipped.

Validation-domain process count: tool outer PS2 (the second is its parser harness) +Python1 =3; additional PS children0, nine-exit-fixture replays0, baseline/probes0. Each component was called once; sufficient first PASS closes further testing. Metadata/source authoring shells are separate from this validation-domain accounting, not hidden test starts or a whole-host audit.

## Evidence, preservation and limitations

Evidence parent: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-api-ready-observation-20261025-r2/.

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
| python-01.result.json |794|2757db1c8e3ebf8db5e288e95402ebe702323c4a1ef3db96ff9ceae97d770fb0|
| ps-01.result.json |396|6df5d5c0b18409cfef7c448f83ee74e68e4fa65ff9a709fddd9191cc0ccf8573|
| original-tool-observations.json |1991|defdaa27bf6a86a0fc4c15cc678602564c5237cc2431135f2c75a83ab74965dc|
| python-01-stdout.txt |796|9a9fc25eca5ed982ad7d265cebe6854c1338319411b83eb7e78127afd9ffa7fc|
| ps-01-stdout.txt |398|11147ba9168a69400c9a07c523adc30e4827233a90b3ff6a5e086c746d687d06|
| source-evidence-seal.json |6371|90ee7cd54f079b98aa0e7e578649a984b93b3633ffa3268195810ac87d6ff3d0|

Post-validation5cd91e verified all19 pins unchanged; the seal binds28 selected public source/evidence files. Both complete original tool outputs exactly equal their final receipt text+CRLF and actual outer exits are0. This is direct tool/receipt comparison, not PASS inferred from a saved file. Original check/receipt and referenced closed r1 sources remain pin-identical; no whole-project historical audit is claimed.

Key new source pins: ready.py3437/e3dd336d8901e46cb455511de18478e5ee88cb85263275862f039d23901aae25; policy.ps11823/eebb4bd48b89f38666b3856db3d496cc6e75a6be49fe0ff7b14c09ea878e4661; test5632/ff6bc1b501332294844c2a0cf6100fe1e9330e671faa3a03b3304ecd4b839f00; cases340397/8f4a37db759711c6d587a36611cae1b8a7a7d1503950919e31001ce9237ad898. Remaining source/claim/payload/input pins are in the manifest/seal.

Review report16960/8778873061057769e02f6aee26f2d27b65b313e28909997c6fd0e1d179e8ad75 and handoff5803/2d483f22cc8c168a157ef08d2a4d2eb4fb23f9a8e80c6dc9cc01127652501c46 were whole-read/hash-matched. Prior source/results and completed support were reused; the two small local corrections did not benefit from another agent. No Aristotle/Peirce restart or new user chat. A case-authoring JS call shadowed its output helper after successful file creation; readback ff2019 verified49/71 cases before pinning. It invoked no tests or native child and did not overwrite/retry an existing case file. Failed historical Read-DiagPin bundle was not repeated or diagnosed.

Remaining limits: source/data-only fake agreement does not establish real app/driver/ASGI binding, DB cleanup, server/global termination, actual -Command caller behavior or new readiness acceptance. Closed snapshot/fixture exit scopes were not expanded. Real API/DB/HTTP/nativeOCR/credential read-stat-hash-decrypt/host/Docker probes, install/settings/ACL/security/delete/commit/push/deploy/actual02: NOT_RUN. No guard relaxation or old grant reset, no shared4/other-role edit and no acceptance-ID promotion.

Next: PM routes this matching minimal source/result submission to existing08 for independent review of the two OPEN findings. Actual01's UNKNOWN DB completion still blocks actual02/overlap. Delivery is not review start/acceptance or runtime authority.
