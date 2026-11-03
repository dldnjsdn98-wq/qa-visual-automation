# REVIEW-OCR-001-08 — observed-error classifier

**CHANGES_REQUESTED; blocking finding REC-01 [P2]. No runtime activation.**

2026-10-18 Asia/Seoul, root/cwd C:/Dev/qa-visual-automation. HIGH/requested gpt-6.1-sol/high; actual unverified: uncertainty-sensitive classification/privacy. Branch/commit null/null; Git NOT_RUN. New affected-source/test review only, not another five-read command/fullQ0 review. PM source handoff records verified human source+synthetic approval. Only NEW own report and matching handoff are written; Owner/product/shared4/sealed historical inputs untouched.

## Blocking finding REC-01 [P2] — plain data keys shadow schema metadata

classify-observed-error.ps1:23–24 reads $Observation.Count and $Observation.Keys through PowerShell dictionary member adaptation. An ordinary exact Hashtable containing all12 valid fields plus Count=12 and Keys=<the12 expected names> has14 real CLR entries but presents dot-Count12 and a forged dot-Keys list. Both checks pass, all required values remain valid, and the classifier returns OBSERVED_MESSAGE_ONLY/LOCAL_DAEMON_CONNECT_MESSAGE instead of INVALID_INPUT. This needs no subclass, executable member, custom comparer, I/O or runtime capture and is inside the stated untrusted plain-map boundary, not its excluded executable-object threat model.

Reviewer62a6c8/exit0 ran one narrow permitted pure counterexample cycle against the pinned source, extracting only its sole function AST. Four synthetic calls: baseline12 entries correctly recognized; Count-only13 and Keys-only13 correctly rejected; combined Count+Keys14 incorrectly recognized. Actual CLR count14 versus dot count12 and the resulting enums were emitted, not raw input. Expected INVALID_INPUT versus actual OBSERVED_MESSAGE_ONLY is one semantic failure despite tool exit0. All four retain statusUNKNOWN_STOP/root_causeUNKNOWN; no raw-data echo or readiness promotion is alleged.

Required correction: use unshadowable intrinsic/base dictionary count and key enumeration, rather than data-adapted dot members, and cover combined reserved Count/Keys data keys in the synthetic matrix (check both permitted map types). Reject every extra key before recognition. Preserve ordinal validation, fixed output/privacy and source-only scope. No Docker probe, runtime integration or larger security framework is needed. Existing94PASS and old source/result artifacts remain historical; this review does not silently grant a third invocation of Owner's consumed original2-attempt cycle.

## Remaining independent source assessment

- Schema13–40 intends exact CLR Hashtable/OrderedDictionary,12 ordinal keys, eight Booleans, Int32 native_exit/cancel_requests (cancel nonnegative), non-null strings and no implicit coercion. Exact type/ordinal/value checks support ordinary valid data, but Count/key enumeration is bypassable as REC-01 demonstrates; full strict-schema acceptance is withheld. Executable CLR/PowerShell objects and extended members remain explicitly out of scope, but are not needed for this defect.
- Transport/bounds41–58: all completion assertions required, no timeout/cleanup/cancellation; truncation/limit and >4096 UTF16 units stop; only native1 eligible. Stdout must be exactly empty, LF or CRLF via ordinal matching. Incomplete/oversize/other-exit/mixed inputs never become readiness success or resource absence. Caller flags are assertions, not authenticated proof of capture completeness.
- Recognition60–78: remove at most one terminal LF/CRLF, then whole-message matching. Two anchored case-sensitive regexes use literal local info-GET/encoded endpoint/open-pipe templates; only ASCII API version1..3digits per component varies. Literal daemon-connect template uses Ordinal equality. No substring/translation/Unicode-ignore normalization, arbitrary endpoint echo or dynamic category extraction. BOM/extra lines/prefix/suffix/controls/mixed errors remain unrecognized. Unsupported real Docker formats may conservatively remain UNKNOWN.
- Privacy/output5–11/79–81: exactly five fixed keys, schema1/statusUNKNOWN_STOP/root_causeUNKNOWN and enum-only observed_error/code. No raw input, credential, exception, path, endpoint or request value is assigned to output; no I/O/environment/provider/process/module/activation in the function. Local matching variables are not a secure-memory-erasure guarantee.

Three labels mean observed message categories ONLY: LOCAL_PIPE_ACCESS_DENIED_MESSAGE, LOCAL_PIPE_NOT_FOUND_MESSAGE, LOCAL_DAEMON_CONNECT_MESSAGE. Even an exact message is not proof of actual access rights, missing pipe, daemon state, diagnosis/remediation or execution authority. Missing old R1 stderr is not reconstructed; its root cause remains UNKNOWN. New helper is not integrated into old readiness sources or a runnable Docker wrapper.

## Tests and actual evidence

Whole current test source1–129 reads/extracts the sole function AST, then runs synthetic maps in-process; no external/surrogate child/provider query. Every case checks one output, five-key contract/expected enums/status/root, <=256 JSON characters, no endpoint/error echo/four sensitive sentinels, and serialized input unchanged. The input preservation assertion is a finite serialization check, not a general object identity/sandbox proof; source itself does not mutate supplied data.

Independent text/data matrix expansion matches all94 saved records in order and expected categories/codes:7 recognized-message-only and87 UNKNOWN outcomes. Coverage includes three valid forms/newline/version, all transport and limit gates,4095/4096/4097 and non-ASCII UTF16, mixed stdout, conflicting/localized/endpoint/path/case/control/BOM/zero-width messages, exact types, null/scalar/array/PSCustomObject, missing/extra/changed-case/hidden/duplicate-semantic keys and ordered map. Regex anchors/bounded quantifiers and constant output independently support conservative recognition/privacy; finite cases are not exhaustive format/runtime qualification. Derived CLR map types and arbitrary executable object graphs are not dynamically qualified.

Owner/PM-attributed actual chronology is preserved: initial2a35fe exit1, CLASSIFICATION_FAILED:mixed_stdout_28 after zero-error parses; initial classifier4104/94b7305e2db31e640b5884c678701323399cc9c39708d79d69fb36de7d64d30f and test8417/dcf0075165e171f6f2f7b7c04c3276e863cd3ce148425972c0e4d750f47b0f9a. Initial cultural equality allowed BOM stdout. Substantive correction uses ordinal stdout/key/literal-message matching and adds hidden-key/daemon-suffix regressions. Final38b31b exit0,94/94PASS, parser2 zero-errors, PS7.6.5/cycle2. Two invocations across two source revisions, no third run/reset. Initial source hashes are historical Owner-attributed, not reconstructed or independently remeasured here. Supporting Owner agent suggestions are not independent08 acceptance.

Reviewer directly read saved source/test/results and compared typed case metadata, not original Owner execution streams. Optional app-history retrieval did not provide parseable turn data and was not used as execution proof; no alternate history access/repeated query. PM explicitly reports direct reading of both actual attempts. REC-01 justified reviewer62a6c8 one narrow pure cycle/four function calls and one source AST parse, not rerunning the94-case suite. Three expected outcomes matched and the combined-key case failed. No unchanged-source retry or external/runtime execution was performed.

## Actual review checks

- 23bb7e exit0: cwd/liveAGENTS/08/template/PM source handoff/Owner pair whole-read.
- Initial4456b9 exit1 was reviewer helper initialization failure (expired stored definition), not a measured packet mismatch or permission denial. Read-only helper definition repaired;332ca6 exit0 full numbered classifier/test/result read and three packet pins MATCH. No project code executed by this correction.
- 4661fd exit0: six new inputs plus eleven named20261017 historical artifacts independently bytes/SHA256 MATCH, each regular/full-ancestor nonreparse, strictUTF8/two identical reads.94 unique saved PASS records, allowed enums/cycle2/actualrequests0/externalprocesses0/rootUNKNOWN; own targets absent before creation.
- 167cea exit0: four bounded shared projections agree readiness_error_classifier INDEPENDENT_REVIEW_PENDING, actual_queries0/runtime_authorizedfalse/livefalse; old readiness CLOSED_FAILED_OBSERVATION_ADOPTED. No shared mutation or prior review reopening.
- In-memory manual source expansion/data comparison PASS94 exact saved records, not by itself classifier execution. Subsequently62a6c8 independently reproduced REC-01 with the bounded pure counterexample above. Final pair readback/seal/input stability and delivery recorded by subsequent actual tools, not prospective PASS here.

No Docker/child/provider/module/host/native/port/DB/query/start/install/pull/create/reuse/security/ACL/delete/commit/push/deploy or source integration. Old consumed readiness claim remains unchanged; old R2–R5 NOT_RUN and R1 cause UNKNOWN. Source/synthetic acceptance does not promote readiness, product/fullQ0/Phase3 or physical isolation/ownership/credentials. Existing milestone/history statuses preserved.

Next existing PM whole-read/pin-check this pair and record CHANGES_REQUESTED, coordinate the minimal Count/Keys correction and regression evidence with existing03 under the applicable pure-test cycle rules, then focused independent resubmission. Do not adopt this exact helper as accepted yet. Any caller/runtime integration or new diagnostic capture is separate; no runtime activation, repeated user question, ACK or new task requested. Saving, delivery and adoption remain distinct.

## Exact input pins

Relative to C:/Dev/qa-visual-automation.17 files: first6 new submission/authority; remaining11 sealed historical integrity checks only (not a repeated source review). Mutable shared projections observed separately.

| Path | Bytes | SHA256 |
| --- | ---: | --- |
| .orchestration/reports/BACKEND-OCR-001-03-readiness-error-classifier-20261018-01/classify-observed-error.ps1 | 4537 | 7baecf76a05c1dae98340a2f73ebd568f047cf148b80ebf94549e1fabf058cdd |
| .orchestration/reports/BACKEND-OCR-001-03-readiness-error-classifier-20261018-01/test-observed-error.ps1 | 8605 | 4256bee29d82daf8b881005fb1b1aed2fb7077ed8a8e6fdfa6edb9e802116f9b |
| .orchestration/reports/BACKEND-OCR-001-03-readiness-error-classifier-20261018-01/synthetic-results.json | 9657 | f54e4393a68e753c00a966a98bab9cd2d35cfce322587b73b3099a6e4a4976c1 |
| .orchestration/reports/BACKEND-OCR-001-03-readiness-error-classifier-20261018-01.md | 8884 | 49a0527ad3a5cd1e5be43dc371539fd0f3a9f737689ba0c6090ce1ca336e2b43 |
| .orchestration/handoffs/BACKEND-OCR-001-03-readiness-error-classifier-20261018-01.md | 2599 | 31d2e18d09ed816d0418ba404cc40e76522bbef4549271282356394faa98f481 |
| .orchestration/handoffs/PM-readiness-error-classifier-source-20261018-01.md | 3097 | bfb84a3b4059ef6280dcd4b79a910bd26dc29d21d8bd7b11e7e9f8e160b9564f |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-readiness-20261017-01/readiness.ps1 | 8665 | 73c2b05f4aedd9737142738bbfd645ecaa1151181022b3f17c575a1482312b87 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-readiness-20261017-01/classify.ps1 | 3276 | 5aee285ce81e6e7f652f124a203b83bd485ac885370e78c2220d484f9b13b6d0 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-readiness-20261017-01/read-port5434.ps1 | 1388 | b59e940830d98cffcfed2bdddb946c429601936e53f39f867d28c04f26123b9a |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-readiness-20261017-01/test-classifier.ps1 | 4139 | 47f9c4dc6d5f15de7a96d247673876ed071d07e7ed647c21d8ca10ee0ef542e9 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-readiness-20261017-01/pure-results.json | 1640 | 0d7a4bb3c66cf6c4c79027df47709bee69417f0541519b8f97bfa62d5ffca628 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-readiness-20261017-01/readiness.claim | 28 | 7c90713da5aac64c39669be240b6ddf115b4fc4c178f537998418f26e3b0cb0b |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-readiness-20261017-01/readiness-result.json | 2173 | 9facc1de5cedb5f986614c7da6f6ba6ba92f79443f5b8ad71b8874996ced026c |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-readiness-20261017-01.md | 8329 | b8fccc3f9c990deac5464bc222700e824ffb1a70d9ae25956f79fcc98312e204 |
| .orchestration/handoffs/BACKEND-OCR-001-03-isolated-readiness-20261017-01.md | 1810 | 66ffc02b078176774c4fd3fdb8ec1638a214231770fbf2eb5c99524d39f02a0a |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-readiness-execution-20261017-01.md | 4530 | ed6dad3ac2cf00842366ef291daf95cfa61070df1dcdc216ee3dbfd6582f650f |
| .orchestration/handoffs/BACKEND-OCR-001-03-isolated-readiness-execution-20261017-01.md | 2051 | f878d0173bb56805a52044d57a964809e14820960b547231727282735496ca37 |
