# r5 lane A source-delivery note

Parent03 materialized the returned source/static note after own named diff review. No child-owned metadata edit or test execution was requested. Independent disposition remains OPEN pending review.

Lane A r5 correction is frozen. **HYI08-002 PS-only: CORRECTION_PROPOSED**, pending independent review. Requested `gpt-6.1-sol/high`; actual unverified. Branch/commit null/null.

| Changed file | Bytes | SHA256 |
|---|---:|---|
| [payload_source_fake.py](C:/Dev/qa-visual-automation/.orchestration/reports/PREP-HYPERV-READINESS-001-03/payload_source_fake.py) | 37595 | `d4b31f82db274b9c5f7a6549fb564fe49c478af4f6bd3ca8837d73fdc8ab27e5` |
| [test_payload_stream_regression.py](C:/Dev/qa-visual-automation/.orchestration/reports/PREP-HYPERV-READINESS-001-03/test_payload_stream_regression.py) | 20621 | `7b401f7127d579cec7834ebbc897b703bd8859c4b4a3a0709c881a4253d37082` |

`_translate` now rejects any condition containing both unquoted `-and` and `-or`, case-insensitively, **before Python lowering**. This deliberately excludes explicitly grouped mixed expressions too. Current translated predicates use only `-or`; the existing writer inversion uses only `-and`. Their nested comparisons, unary negation and API remain unchanged.

Manual reasoning: with writerOk=true and stop=false, PS evaluates the exact clause as `(true or false) and false`, yielding false; Python previously yielded true. The adapter now rejects that unsupported clause rather than silently choosing different semantics.

Three new self-contained exports:

```text
test_HYI08_002_exact_mixed_writer_clause_fails_closed_before_lowering
test_HYI08_002_mixed_logical_family_is_rejected_in_every_group
test_HYI08_002_single_logical_family_nested_writer_conditions_preserved
```

The isolated case checks both standalone translation and operative constructor rejection. Additional cases cover reverse order, explicit/nested groups, mixed case, and retained single-family nested writer behavior. Parameter IDs are short and explicit. Existing assertions, mutation/inversion/caller/output cases and historical snapshot references remain intact.

Actual author checks:

- Named `type`/`rg` reads of instructions, review and source.
- `certutil -hashfile … SHA256` and named `dir /-c`: approved baseline hashes/sizes matched; final pins above measured.
- `fc /b` against parent snapshots: both initially identical.
- `apply_patch`: only the two assigned files.
- `fc /n`: only the translator guard, test import and appended cases differ. Exit1 denotes expected differences; other commands returned exit0. No author-command errors occurred.

**All new behavior/tests are NOT_RUN** under the static-only activation. No translator, adapter, test, import, parser or runtime was executed. Mixed grammar remains unsupported; live PS qualification is unestablished. Production PS, historical receipts—including HUMAN_EXTERNAL480PASS—and independent closures were untouched. No additional snapshots, notes, messages or other files were written.
