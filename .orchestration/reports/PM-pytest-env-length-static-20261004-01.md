# PM-PYTEST-ENV-LENGTH-20261004-01 — scoped static support

Status: PARTIAL / SOURCE_READ_NOT_PERFORMED. Cause remains unconfirmed.

Requested model: gpt-6.1-sol / medium. Actual applied model: unverified. Difficulty: medium, due to uncertain pytest metadata and Windows length-limit interactions.

## Provenance and boundaries

- PM assignment attributes the console result to human source message `01a1066e-bd1c-7113-ad57-ede947a94f65`: `ValueError the environment variable is longer than32767characters`, `179passed14errors1.08s`, and repeated `\ud800`. Provenance is USER_REPORTED only; this support task has not read that message or observed a run.
- Full traceback, ERROR node IDs, run timestamp, and source hash are missing. The designated command itself was not supplied verbatim in this assignment. No linkage of the 14 errors to particular cases is established.
- PM reports inspecting the tests/policy/helper and finding no direct `os.environ` / `setenv` code. This is assignment-provided information, not independently verified here.
- The coordinator already requested the first traceback and ERROR names. No repeat request or message was sent.
- User-supplied AGENTS instructions in this conversation were considered. Live `C:\Dev\qa-visual-automation\AGENTS.md` was NOT read.

The allowed source set was the named policy test, `_pytest/runner.py`, `_pytest/python.py`, and `_pytest/__init__.py`, with live AGENTS as the separately requested governing read. None was read. Available local access exposes a shell execution tool but no dedicated local file-reading tool. The explicit prohibition on PS/JS/subprocess/parser/query execution prevents using that shell to obtain bounded sections. This is an access-interface/scope limitation, not an observed permission denial or an automatic approval rejection. No prohibited execution, alternate-runtime workaround, inventory, or environment dump was attempted. No source line references or installed pytest version can truthfully be supplied.

## Conditional mechanism to check against the allowed sources

The following describes a known pytest mechanism as a hypothesis for this installed checkout; it is NOT an observation of the unread local files.

1. Pytest normally builds parameterized item identifiers using parameter IDs. Without explicit IDs, a string argument can become part of a generated parameter ID.
2. Default escaping can represent an isolated surrogate such as U+D800 as the six ASCII characters `\ud800`. A large string can therefore expand substantially in the displayed parameter ID. Pytest generally does not impose a Windows-environment-sized bound on these generated IDs.
3. Pytest's runner normally updates `PYTEST_CURRENT_TEST` with the item's full node ID plus a phase suffix such as ` (setup)`, ` (call)`, or ` (teardown)`. A test need not write environment variables itself for that runner write to occur.
4. If the resulting value exceeds the applicable Windows environment-value limit, assigning it through `os.environ` could produce the reported ValueError before the test body runs. For repeated U+D800 under the assumed six-character escaping, the candidate value length is approximately `6 * repetition_count + other_node_id_characters + phase_suffix_length`. At 5,462 repetitions the escaped fragment alone is 32,772 ASCII characters. This is illustrative arithmetic, not a measurement of any case in the unread test file.
5. Setup and teardown both updating that metadata can potentially yield more than one error report for an affected item. Consequently, 14 errors must not be treated as 14 distinct inputs, seven items, or any other mapping without the phase-tagged traceback and ERROR node IDs.

The repeated `\ud800` report is consistent with escaped parameter IDs, but does not prove that the long string reached `PYTEST_CURRENT_TEST`. It could also be assertion output or some other diagnostic representation. The run summary alone cannot distinguish these paths.

## Decisive evidence and alternative explanations

For the metadata-length hypothesis, the existing traceback should show the active pytest phase entering the runner metadata updater (commonly `_update_current_test_var`), then the assignment to `os.environ["PYTEST_CURRENT_TEST"]`, then Python's environment setter (`os._Environ.__setitem__` / `putenv`) raising the exact ValueError. Function names and local line numbers must be checked against the allowed installed runner file, rather than copied from another pytest version. Setup versus teardown reporting also matters for the error count. A collection-time ID-building traceback alone would not establish a failing environment write.

The ERROR node ID should identify a parameterized item with a very large escaped ID; the corresponding decorator and ID-generation branches in the allowed policy test and `_pytest/python.py` should establish whether implicit string IDs, an explicit long ID, or an ID callable produced it. An explicitly bounded ID would weaken this particular explanation. The unread `_pytest/__init__.py` cannot establish an exact version here; even if it delegates version loading, no additional version file is authorized by this scope.

Alternative hypotheses remain open:

- A plugin, fixture, or another hook may assign an oversized environment value. A traceback naming a different setter/key would redirect ownership. No plugin/configuration inspection was performed or proposed in this bounded task.
- An ID callback or explicit `id=` may generate an oversized identifier; default string escaping need not be the source.
- Surrogate encoding or NUL handling could fail on another path. An encoding-specific exception or embedded-NUL error would need to be distinguished from the exact reported length ValueError.
- A subprocess-launch/environment-block problem would show a different failing path from pytest's direct metadata update. No subprocess execution is authorized here.
- The installed sources may differ from those used in the reported run. The missing run source hash prevents asserting identity.

No evidence supports dependency installation, virtual-environment repair, security changes, or ACL repair. None is recommended.

## Minimal conditional owner03 correction

Proposal only; owner03 source changes and review remain subject to existing ownership and gates. No patch was applied to the test.

If bounded source inspection confirms that a particular `@pytest.mark.parametrize` supplies large strings without bounded IDs, add an explicit, short, ASCII, stable, unique ID for EVERY case in that affected parameter list. Prefer literal per-case labels through `pytest.param(..., id="surrogate-d800-repeat-large")`, retaining the existing argument expression and every existing mark. For a list that already consists of plain values, an explicit `ids=[...]` list of fixed case labels in the existing case order is the smaller edit. For tuple cases, retain all tuple values and arity when wrapping them in `pytest.param`. If an existing ID callable or explicit ID is the source, replace only that ID metadata for the affected cases.

Use distinct labels describing the current cases, for example `surrogate-d800-repeat-large`, `ascii-over-limit`, or `unicode-at-limit` ONLY where those descriptions match the actual inputs. Preserve every full input (including repetition count, lone surrogate, and boundary length), test count, expected value, assertion, fixture, and mark. Do not truncate or sanitize the inputs, suppress errors, remove cases, alter pytest internals, or mutate `PYTEST_CURRENT_TEST`. Do not introduce labels inferred from this report as though the unread source contained those cases.

Explicit IDs of, for example, at most 64 ASCII characters per affected case avoid payload-proportional growth at that parameter level. Check the complete composed item ID, because stacked parameterization or another parameter may still introduce an oversized component. Unique literal semantic labels avoid relying on automatic duplicate suffixes, input representations, or process-dependent hashes. This proposal changes diagnostic identifiers only; it is not yet a verified remedy for the reported errors.

An exact decorator-specific diff and source line references remain unavailable pending an allowed bounded source read. They must not be fabricated. Any later owner03 implementation requires the existing independent review and separately authorized validation. It does not activate a pending stage.

## Work and validation record

- Changed only this new report: `.orchestration/reports/PM-pytest-env-length-static-20261004-01.md`.
- Source inspection: NOT_RUN (no permitted dedicated local reader exposed under the execution restriction).
- Pytest collection, imports, tests, Python/PS/JS programs, subprocess/parser/query execution: NOT_RUN.
- Environment reads/dumps, directory inventory, messaging, installs, shared/owner-file edits, remote push, deployment, data deletion, DB/security/ACL changes: not performed.
- User-reported `179passed14errors1.08s` is not a test result obtained by this support task.
- Remaining: source-specific proof and line references, exact owner03 diff, first traceback/ERROR-name interpretation, run provenance, and independent validation. Cause and 14-error mapping remain unconfirmed.
