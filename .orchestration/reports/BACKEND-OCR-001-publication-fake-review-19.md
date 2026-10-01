# Publication19 independent saved-result review

Date: 2026-09-27

Reviewer: Mill, requested Sol/high; actual served model unverified.

Disposition: **PASS_SCOPED_PURE_FAKE_SAVED_RESULT**.

This disposition is limited to the single pinned pure unittest invocation recorded by the frozen evidence. It does not establish publication I/O, transport, bootstrap, helper isolation, live-controller responsiveness, executor serialization, cleanup, source application, build or runtime readiness.

## Exact reviewed identities

| Artifact | SHA256 |
| --- | --- |
| `.orchestration/handoffs/PHASE-3-publication-fake-validation-01.md` | `8f2e793f81eecf347aa05e24a33a92f2a11a4034881b39c852b860886af027ee` |
| `.orchestration/reports/BACKEND-OCR-001-publication-fake-attempt-19.json` | `9841faea5c23f281315185f5d6c2237df96f4506fe76fd6061be71336ffc8e1a` |
| `.orchestration/reports/BACKEND-OCR-001-publication-fake-execution-19.json` | `f4d11871048b36aabf2ab5a0aa2f61e346bd50e925f1dcce1183dee2e3e9041c` |
| `.orchestration/reports/BACKEND-OCR-001-publication-fake-stderr-19.txt` | `73561b157b3b5b28de2dc156c6ae2c176e503d9ae17c6a1673d848b9a7eabc04` |
| `.orchestration/reports/BACKEND-OCR-001-publication-fake-tests-18.py` | `3ab7c2270b8c441710011aff017a226223c052839bc785985d0f3cbdc149a6e7` |
| `.orchestration/reports/BACKEND-OCR-001-publication-policy-18.py` | `565fc684c03501786d0e1634e9ff8ca9ffbd7f0401c8e5b2113aceb357f26b3b` |
| `.pytest_cache/agent-clean-win/Scripts/python.exe` | `0b471133e110cfb53a061cad528ce8e517d7b9ac41a0a396c39ad795a487fc14` |

All independently computed hashes match the execution record and the activation pins. The attempt record remains the immutable pre-execution record with status `ARMED_NOT_EXECUTED`, `attempt_limit: 1` and `attempts_completed: 0`. The execution record separately reports `attempts_authorized: 1` and `attempts_completed: 1`; no second attempt artifact is present in the bounded top-level evidence inventory.

## Output and outcome verification

The exact saved stderr is 5,775 bytes and matches its recorded SHA256. Its LF-normalized UTF-8 content contains exactly 39 named unittest result lines matching `test_... ... ok`. No named result line ends in `FAIL`, `ERROR` or `skipped`. The terminal summary is:

```text
----------------------------------------------------------------------
Ran 39 tests in 0.006s

OK
```

This supports the execution JSON claims `tests_run: 39`, `failures: 0`, `errors: 0`, `skipped: 0`, verdict `PASS`, and exit code `0`. The execution record classifies stderr as the complete default `unittest.TextTestRunner` stream and records process wall time separately from unittest's reported duration.

The execution record reports complete stdout with zero bytes and SHA256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`, the standard digest of empty bytes. There is no separate stdout file because the captured stream is empty; therefore the independent byte-level artifact check applies to the saved stderr, while the zero-byte stdout completeness is a frozen execution-record claim consistent with unittest's default stderr stream.

The recorded command, cwd, interpreter identity and isolation flags match the activation:

```text
& .pytest_cache/agent-clean-win/Scripts/python.exe -I -S -B .orchestration/reports/BACKEND-OCR-001-publication-fake-tests-18.py -v
```

The execution record's preflight states that the exact pinned sources were AST-inspected without importing them, the fixed sibling loader was used, and no forbidden import was observed. This reviewer did not reproduce that preflight by importing either candidate and did not execute the command.

## Scope and limitations

PASS establishes only the behavior of the pinned pure controller under synthetic in-memory unittest inputs. The saved result does not validate the publication I/O helper, session/runtime adapter, native filesystem calls, actual collision preservation or flush behavior, Windows/Linux bridge, authenticated live port, helper confinement or exit, DB/Docker/model operations, process interruption, real deadlines, mutation admission serialization or cleanup.

All39 methods were executed once according to the saved evidence. Historical fake42 and capture14 were not rerun. Publication18 and lifecycle17 remain preserved and unapplied. No source application, build, runtime qualification, product admission or AC-P3-01..04 acceptance follows from this PASS. Concrete IPC/broker/launcher/proxy implementation and actual transport qualification remain HOLD.

Reviewer actions were read-only hashing and exact output/JSON inspection, plus writing this report. No tests, candidate imports, native probes, Docker, DB, model, network or source edits were performed.
