# REVIEW-OCR-001 / 08 — transport and wire delta r2

Verdict: **ACCEPTED — R2_TWO_FINDINGS_SOURCE_AND_RECORDED_FAKE_ONLY**.

DIAG-TRANSPORT-01 and DIAG-WIRE-01 are CLOSED for this pinned inert revision. Both requested boundary changes are present and the recorded focused tests cover the original counterexamples with complete public outcomes. No additional source blocker was found within these two deltas. This is not real API readiness, application/driver binding, DB closure or historical `-Command` caller acceptance.

Existing REVIEW-OCR-001; independent reviewer08. Requested gpt-6.1-sol/high; actual unverified. PM Astra/medium. Branch/commit null/null. Root C:/Dev/qa-visual-automation. Activation is the PM's current exact r2 dispatch, restricted to these two OPEN findings and this own NEW pair. Live AGENTS/08 role, handoff template and bounded r2 entries in shared4 were read; shared4 remain PM-owned and unchanged. No helper/new chat/duplicate work. Closed DIAG-SNAP-01(inert) and DIAG-EXIT-01(fixed fixture) are reused without reopening, retesting or scope expansion. The completed historical MCP diagnosis is unrelated and was not repeated.

## DIAG-TRANSPORT-01 — CLOSED

New source: C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/.

ready.py:47–66 requires a dict reply/record, string stdout/stderr, exact bool flags and all five exact integer fields: attempted/native_exit/cancel_requests/stdout_chars_capped/stderr_chars_capped. Python bool/int subclasses and integers outside signed32-bit are excluded. It requires one started attempt, confirmed exit/drain, no error/timeout/output/cleanup flags, cancel_requests=0, both stream lengths<=4096 and exact reported count agreement. Missing fields/errors fail closed. This fixes acceptance of absent transport fields and the static cancel_requests=1/count-mismatch counterexamples from r1.

policy.ps1:3–19 restores the retained original Test-IsolatedDbTransport guards under a new pure name, including OrderedDictionary record, exact bool/Int32 types, zero cancellation and bounded exact counts. It does not coerce production transport input. The typed casts in validate.ps1:29–36 construct fabricated cases only. ready.py:68–78 and policy.ps1:20–29 still require empty stderr, native exit0 or2, a valid child and agreement between native exit and accepted/failed child decision. A transport guard may allow a typed other exit or nonempty bounded stderr, but the final resolver rejects it; the fixtures explicitly distinguish these layers.

Python ready.py:43–45 uses UTF-16-LE with surrogatepass divided by2 to match .NET String.Length, rather than Python codepoints or UTF-8 byte length. A non-BMP scalar occupies2 units, a lone surrogate1 unit. The original4096-character transport bound remains distinct from the preserved4096-UTF8-byte wire limit. Thus the astral fixture can pass the transport guard with4096 units while correctly producing child=null when the wire exceeds its byte cap/is not a valid record. No bound is weakened.

Recorded71 transport cases include fully populated positive/partial/busy/no-response/timeout/null wires; absence and null/bool/string/double/long values for all five integer fields; zero/nonzero cancellation; count mismatches/negative/out-of-cap values; required flag types/values; exit disagreement; stdout/stderr4096/4097; UTF16-unit versus codepoint accounting; and null record. The submitted fully populated positive now establishes the required field boundary. These cases and the explicit source predicates support closure; they are a finite verification, not proof over arbitrary runtime objects or global scheduling.

## DIAG-WIRE-01 — CLOSED

ready.py:14–41 adds json.loads parse_int for actual integer tokens, a canonical ASCII nonnegative-decimal rule and rejecting parse_float/parse_constant callbacks. JSON `-0` is rejected before normalization to int0. Negative, decimal, exponent and nonfinite tokens fail closed; invalid leading-zero/+ forms also fail JSON syntax. The reused exact53-key/version2/value/enum/count/duplicate predicates still validate the decoded record. Large canonical integers cannot bypass their retained field ranges.

PowerShell retains r1's strict raw-token numeric rule unchanged. It agrees with the new Python token policy on the reviewed boundaries. _unique rejects duplicate decoded keys; escaped keys/values are processed by JSON decoding rather than text substitution. Quoted numeric-looking strings never invoke parse_int; they are preserved by the internal decoder and still rejected when a wire field requires a number. No regex rewrites JSON strings or member names.

Recorded49 wire cases include `rejected_scopes:-0` and `close_attempts:-0` (both UNKNOWN/null), canonical0/1, invalid numeric and type forms, SA1/2/32/33/64/65/2147483648, escaped key/stage/cycle, quoted noncanonical wrong-type and duplicate count. Outcomes distinguish valid rejected records from malformed records: e.g. canonical rejected_scopes1 is a valid child with accepted=false, healthPASS/lifecycletrue; malformed -0 is child=null/UNKNOWN/lifecyclefalse. The two languages do not merely agree to accept the original malformed counterexample.

Complete-outcome assertions are fixed: Python test:62–77 compares exact four-key result and serialized full child/types; PS validate.ps1:14–27 compares JSON kinds/values and all object properties recursively, independent of property order. Its fixed result domain contains scalar fields and a flat child, so no untested array-comparison branch is needed. Both matrix loops compare child(all53 fields or null), accepted, health_observation and lifecycle_complete for every case. Valid partial, busy, no-response and timeout records are covered with distinct health/lifecycle expectations, unlike the earlier child-null-only comparisons.

Python additionally has explicit negative-zero, quoted-string callback, UTF16 astral/lone-surrogate, predecessor and outcome-distinction tests. The eight pytest tests include parameterization and the49+71 loops; they are not eight matrix cases. Neither validator/parser was executed by08.

## Preservation and corrected claims

r2 loads the pinned r1 ready/policy definitions inertly and replaces only the two relevant boundaries. No new app, driver, connection, caller or exit fixture entry is added. Existing SNAP/EXIT review results are reused. The failed predecessor (connect_attempts1/connection_closedfalse/physical0) and null predecessor remain rejected in both recorded focused components. Oldcheck49 is not modified; diagnostic fields do not override its closure conjunct or authorize another run.

Owner r2 report explicitly corrects the prior transport-preservation overstatement: r1's actual PASS covered submitted assertions while its positive transport omitted three required fields. The original owner report/receipts and our CHANGES_REQUESTED report remain preserved. The correction accurately describes the previous issue and does not rewrite history into a false PASS. Current public bindings confirm preserved r1 definitions/review pair/pins/seal, original guard/check and actual01 receipt; no whole-project history audit is claimed.

## Independently traced original executions

Only connected owner03 turn01a1736f-bba9-7182-a8b6-a9884573a1ad was retrieved for this r2 execution trace. Direct records:

| Component | Original command record / chunk | Observed terminal result |
| --- | --- | --- |
| Python | exec-115d50f4-3922-49f5-89a4-42bcb83b100f / b9cff9 | completed outer0, untruncated; one Python attempt/start, native0, exit/drain confirmed, cancel0;8 passed in0.06s |
| PS | exec-63b1ed3e-2a58-4915-9814-e872690b6a5d / bc0f2a | completed outer0, untruncated;49wire+71transport=120 complete outcomes; failed/null predecessor rejected; extra PS children0 |

Recorded commands (NOT re-executed):

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/validate.ps1' -Component Python -PinsSha256 '0aafba90dbc2e1bf72f5d3c192ae494ac900f6220dc6f531ac5f0c2a08fc7491'
exit $LASTEXITCODE
```

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/validate.ps1' -Component PS -PinsSha256 '0aafba90dbc2e1bf72f5d3c192ae494ac900f6220dc6f531ac5f0c2a08fc7491'
exit $LASTEXITCODE
```

Sole recorded child: project .venv/Scripts/python.exe `-B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_prototype_ready_transport_wire_delta.py --tb=short`. Fixed PS7 executor/cwd and both full payloads are bound in pins/dispatch. validate.ps1 verifies pins/environment, writes a CreateNew claim before tests, clears the Python child environment and passes only fixed pytest argv. It reuses owned-child monitor definitions with20s/3s bounds and4096 retained characters; no auth/secret loader is invoked. The focused pytest fixture blocks actual app/driver imports, network/process/thread starts and file mutations. The PS component evaluates fabricated data in its tool shell.

Review-time exact string comparisons independently PASS for each direct original output===result.json text+CRLF===saved stdout===original-tool-observations output. Python monitor stdout100/stderr0 agrees with the recorded strings; no timeout/overflow/cleanup error. Its descendant_termination remains UNKNOWN and is not promoted to global termination proof. Python receipt's wire/transport/complete counters0 and predecessorfalse are untouched PS-component default slots; source and original pytest output establish the actual Python assertion scope.

Python UTC14:31:26.6085518→14:31:27.3141684; PS14:31:44.8174950→14:31:45.4116806 on2026-10-25. They are sequential. Monitor430ms, direct durations823/735ms and capture wall0.823915/0.7354236s are distinct from pytest's0.06s. Validation-domain starts3=tool PS2(including in-process PS harness)+Python1; additional PS/exit-fixture starts0, baseline/probes0, retries0 in this connected validation trace. This is not a whole-host process audit.

Pre-execution metadata exec-d2357658-192f-4ae1-98ea-9fc83bed305f completed0 with19 input pins, exact commands/result paths and environment hashes. dispatch UTC14:31:02.7612712 precedes both starts. Saved claims use their corresponding wrapper start times; source orders CreateNew before any test. Postvalidation exec-81993f19-f55b-47b9-b63c-c57f292ab120 /5cd91e completed0 with19 post-matches,28 sealed files and both output comparisons. Case-authoring helper shadowing was reported before these validations and followed by readback; no extra test dispatch appears in the connected trace. It is not treated as a validation retry or evidence of a product/runtime failure.

The pinned environment hashes are Python da8b2ac50c171de3feb4228a1254e744497a260e8d256786f01e612c372c7db6 and PS subset5c23ad405a77687a6bf26118d75675488be61e6fd66db9e731a023256cf96e81. Static harness checks and original PASS support their recorded use.08 did not inspect ambient environment values or run those checks again.

## Public input bindings and actual review checks

Reviewer command b54aef completed0: all28 sealed public files+seal+ownerpair+r1 public-pins/seal=33 current regular-file size/hash/full-ancestor nonreparse bindings match. All19 pre-pins uniquely match their seal entries. Destinations for this own pair were absent. This is a new targeted r2/public preservation check; the failed historical twelve-file bundle and denied-temp inventory were not repeated.

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
| Owner r2 report |11892|d0d494541b2c3b488e96e6b7cc0bbcc79d85f686798e00eeed432362837a5ceb|
| Owner r2 handoff |6135|81daa7aeb4362b5c31eade05c966ce5b8e986192bc9869c0fbcf6c09a15e432c|
| New public-pins.json |4803|0aafba90dbc2e1bf72f5d3c192ae494ac900f6220dc6f531ac5f0c2a08fc7491|
| source-evidence-seal.json |6371|90ee7cd54f079b98aa0e7e578649a984b93b3633ffa3268195810ac87d6ff3d0|
| python-01.result.json |794|2757db1c8e3ebf8db5e288e95402ebe702323c4a1ef3db96ff9ceae97d770fb0|
| ps-01.result.json |396|6df5d5c0b18409cfef7c448f83ee74e68e4fa65ff9a709fddd9191cc0ccf8573|
| cases.json |340397|8f4a37db759711c6d587a36611cae1b8a7a7d1503950919e31001ce9237ad898|

Owner pair paths: C:/Dev/qa-visual-automation/.orchestration/{reports,handoffs}/BACKEND-OCR-001-03-api-ready-observation-20261025-r2.md. Evidence parent: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-api-ready-observation-20261025-r2/. Source/test/per-file claim/stdout/guard/check pins are in the verified manifest/seal. Seal contents are public bindings, not signatures or universal behavioral proof.

Actual08 checks PASS: full owner pair and new source/test reads; static case text/typed-descriptor/expected-outcome inspection; connected original command/output review; exact receipt/stdout/capture comparisons;19/28 cross-binding and33 current public preservation checks; bounded shared4/template/live-role reads. Own final full read/UTF8/size/hash is included in the PM submission. Evidence JSON was decoded as data only; no supplied code was evaluated.

NOT_RUN by08: product parsers, tests/pytest, Python/native/fixture/caller/harness, real app/HTTP/DB/OCR/driver, credential read/stat/hash/decrypt, host/Docker probes, actual02 or old grants. No installation/ACL/security/settings/deletion/commit/push/deploy. Only NEW own report/handoff are written. No changes to other-role source or shared4 and no acceptance-ID promotion.

## Disposition and minimal next action

DIAG-TRANSPORT-01 CLOSED; DIAG-WIRE-01 CLOSED; no further fix or unchanged test rerun is required for these two deltas. PM may adopt this scoped source/fake acceptance. New paths and completed fake tests do not reset any grant or predecessor guard. Any later actual application/driver/ASGI binding, historical outer `-Command` propagation, DB cleanup or readiness acceptance still needs its own approved scope and evidence; this review does not activate it.

actual01 remains CONSUMED, readiness FAIL, DB completion UNKNOWN. actual02 remains NOT_AUTHORIZED; final Phase3 BLOCKED. AC-P3/product acceptance is unchanged. Existing SNAP/EXIT closure scopes remain as previously recorded. PM delivery, PM adoption and actual execution are separate events.
