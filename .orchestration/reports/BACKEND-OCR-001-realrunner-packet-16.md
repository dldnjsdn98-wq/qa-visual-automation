# Backend03 exact realrunner preparation16

Status: PREPARATION_COMPLETE_PENDING_INDEPENDENT_REVIEW; NOT_EXECUTABLE. Authority: `PHASE-3-realrunner-packet-prep-01.md` and PM follow-up requiring explicit fixture ownership blocker. No product/source/recipe/profile/lock changes, no runtime operations, no new image and no admission activation.

## Decision-ready result

One existing Linux actual OCRRunner node remains the smallest meaningful runtime candidate. Source closure is now pinned to117 files: inherited115 plus alembic.ini and the integration module, all matching saved context13. Candidate image remains immutable932; profile/digest89d587, full conftest,2GiB/no extra swap, existing RO models and isolated PostgreSQL. Static equality of repository files does not attest current image internals or model access.

**This exact current-image candidate cannot meet PM's ownership requirements with the unchanged fixture.** CREATE precedes its try/finally; the random DB name is not published beforehand; DROP FORCE is not guarded by durable ownership identity. The preparation wrapper cannot repair those facts externally. The packet retains an unconditional execution blocker and a minimal unapplied fixture-change proposal. No inferred name, prefix search, runtime monkeypatch or implicit fixture replacement is used.

PM/02 decision: retain exact932 HOLD, or separately authorize reviewed fixture/journal instrumentation and updated provenance (new image preferred; an explicitly reviewed overlay changes effective source). Details and proposed ownership/recovery state transitions are in `BACKEND-OCR-001-realrunner-lifecycle-16.md`. Filling unknown inputs alone does not make16 executable; it has no execution branch.

## Packet files and proposed command

`BACKEND-OCR-001-realrunner-wrapper-16.py` is a preparation-only renderer, not a Docker supervisor. It accepts only own16 input JSON, rejects extra/duplicate keys, validates explicit formats, checks frozen source115+2, and renders command arrays/identities/deadline proposals plus blockers. It does not read model/credential locations, use subprocess, import product/tests, create resources or inspect Docker. Even valid inputs result in BLOCKED_NOT_EXECUTABLE and exit2. It was parsed statically, never executed/imported during preparation.

Proposed renderer invocation for a later separately permitted static use (NOT_RUN here):

```text
.pytest_cache/agent-clean-win/Scripts/python.exe -I -S -B .orchestration/reports/BACKEND-OCR-001-realrunner-wrapper-16.py --inputs .orchestration/reports/BACKEND-OCR-001-realrunner-inputs-16.json
```

Exact inner test argv template, currently NOT_RUN:

```text
python -B -m pytest -p no:cacheprovider -o addopts= -o junit_family=legacy --tb=no tests/backend/test_ocr_runtime_integration.py::test_real_runner_atomically_commits_ocr_and_verification_results --basetemp=/tmp/qualification/pytest --junitxml=/evidence/result.xml
```

The renderer stores exact Docker create/start/wait/log/stop/rm argv templates with immutable image, linux/amd64, --pull=never, memory2147483648 and memory-swap2147483648, nonce-labelled unique container, RO model bind, fresh owned evidence bind, approved isolated network and explicit environment. No --rm, broad node prefix, --noconftest, env-file, credential value, shared storage mount, prune or force-rm is generated. Unresolved tokens remain visibly unresolved; these arrays are not permission or a runnable recovery script. A future executor needs restricted image/terminal attestation, inner source/runtime checks, phase deadlines, secure output capture, writer termination, DB ownership guard and exact cleanup before approval.

Startup120s + productive300s + teardown60s + evidence30s + recovery90s = outer600s; each control command at most15s within remaining phase/absolute budget. These are explicit proposed policy caps with rationale in lifecycle16, not measured behavior or implemented enforcement. No unlimited wait, deadline reset or retry allowance is proposed.

Expected result is exactly1 executed case,1 PASS and0 SKIP plus independently clean terminal/ownership/teardown evidence. One JUnit PASS alone is insufficient. Assert observed digest89d587,2GiB/300s settings, actual child and receiver cleanup, atomic OCR/verification data and API results. This remains successful Japanese OCR with UNVERIFIED/NO_EXPECTATIONS and synthetic isolated-qualification/test-only admission; not300s exhaustion, Korean quality, Windows, Web, production release authority or allAC.

## Concrete known and missing inputs

| Item | Current knowledge / requirement |
|---|---|
| Image | Documented immutable sha256:932ae646c7e8873083724512859bfa89ce0e3c3c7ee1093c6260788d76d66d51; no current daemon query |
| Source |117 raw identities in inventory16,115 inherited; image-inner/dynamic package attestation still future |
| Profile | paddleocr-unified-medium-linux-x86_64-debian13-glibc2.41-cpython312-v1;89d587ee744e52a53593eae177366efe9b72079d6c0eacecad91c0ec916221ed |
| Models | Six expected artifact identities from pinned profile in inventory; approved existing host source, owner permission and current bytes/access UNKNOWN; no model path probe |
| Database | Dedicated approved server/endpoint/port/run role, exclusive lease/attestation, credential provision UNKNOWN; no DB operation or credential read |
| Network | Existing approved isolated network and attested DB-only egress policy UNKNOWN; Docker attachment/application network flag do not establish isolation |
| Credential | Future POSTGRES_PASSWORD by environment name only; explicit other DB fields required before import; no .env fallback or value in report/argv |
| Ownership | New nonce/container/evidence identities not allocated. Proposed DB name is NOT used by current fixture. Publication/confirmation/journal/guard/watchdog implementation absent |
| Evidence | Approved fresh nonsymlink sink, restricted raw log policy and publication-redaction process missing; no evidence/model path equivalence probe |
| Deadlines | Concrete policy specified; enforcement and phase instrumentation absent |
| Platform / release |02 final contract/platform disposition pending; PM activation pending. Current test-only release cannot authorize production |

Inputs16 records unknowns as null, with no invented credentials/paths/approvals. JSON schema forbids undeclared fields, including secret values. Nonsecret approval hashes are merely proposed references, not authority verified by the renderer. Current static source match cannot substitute for these inputs or override unconditional blockers.

## Static work and independent review

Existing Fermat Sol/high authored source/profile/fixture inventory; existing Boole Terra/high authored29 static case proposals, all PROPOSED_NOT_RUN; existing Mill Sol/high independently reviews frozen inputs. Actual served models unverified. Highest lifecycle slice remained with parent; no duplicate/new agent was created. Requested difficulty routing preserved.

Parent checks only AST/JSON/hash consistency; no wrapper imports/execution, pytest/collection, DB/model/Docker/native/build/Windows probes. Static cases are proposals, not29 passed tests. Inventory uses saved13 context and current permitted source; no139/279/14 rerun. Containment inverse mismatch from15 remains unresolved; no expanded equivalence claim or old evidence retirement.

Independent verdict and exact input hashes belong to `BACKEND-OCR-001-realrunner-review-16.md`; final package manifest includes report/handoff/checks and reviewer evidence. PM/02 receive final hashes only after review findings are handled. Review acceptance of preparation never activates execution, changes Windows pause or opens04/08/admission/allAC.
