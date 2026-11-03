# Finding002 descriptor claims — r2 integration note

2026-10-01 KST. Existing PM-activated r2 task PREP-DESKTOP-ISOLATION-CAPABILITY-001; claim slice002 only. Difficulty 하; explicitly requested gpt-6.1-sol/low; actual model/reasoning unverified. Prior closed high agent is unsuitable for this low override; no reuse or retrospective model-record correction. No subagent creation capability was exposed in this session; no new user chat created. This note is the sole owned NEW write. Parent owns r2 candidate/report/matrix; Dirac owns helper/tests. No finding closure or independent PASS is asserted.

Authority read: AGENTS.md and `.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-rework-r2-01.md`, observed SHA256 `4bc92bf1507d2fa2781a2288b374130436634ce94b37b868bd56cb766d6d2d02` (matches supplied pin). Narrow preparation scope takes precedence over general backend test instructions.

## Exact old anchors and replacement claims

Old paths below are relative to `.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03/`, except the report in its parent directory. These are text observations, not executed API evidence.

| Old anchor | Integration replacement |
| --- | --- |
| `../PREP-DESKTOP-ISOLATION-CAPABILITY-001-03.md:73`: “bounded kernel-allocated owner/DACL buffer64KiB” | “Owner/DACL descriptor acceptance and copying are limited to 65536 bytes after the query returns; preceding GetSecurityInfo native allocation is UNQUALIFIED. This threshold is not a native allocation cap.” Preserve the other independently stated limits and deadline caveats. |
| `readonly_handle_probe.py:92–103`: GetSecurityInfo at92, GetSecurityDescriptorLength at100, range20..65536 at101, string_at copy/hash at103 | “GetSecurityInfo allocates the returned descriptor before GetSecurityDescriptorLength inspects its length. No caller-supplied allocation ceiling is present in this call. The 65536 threshold bounds accepted/copied descriptor bytes only; it does not bound the preceding native allocation.” Parent may integrate explanatory source wording; this slice makes no candidate edit. |
| `case-matrix.json:8`: `caps.owner_dacl_bytes:65536` | Label the value as an accepted/copied descriptor-byte threshold; explicitly record preceding native allocation cap UNQUALIFIED and hard-allocation-dependent future activation BLOCKED pending an independently qualified bounded mechanism. Do not retain an undifferentiated native-cap implication. Parent owns exact schema integration. |
| `windows-api-notes.md:112`: “Retain a bounded native descriptor representation” | “Retain an accepted/copied descriptor representation limited to 65536 bytes after length validation. GetSecurityInfo's preceding native allocation is UNQUALIFIED; this candidate provides no caller allocation ceiling.” Parsing and returned-memory cleanup remain unexecuted binding obligations. |

Hard-allocation-dependent future activation remains **BLOCKED pending an independently qualified bounded mechanism**. This is a gate statement, not a new API, design proposal, qualification, runtime probe, or permission to activate any subsequent stage.

## Preservation and evidence

Old source bytes were read only. Bounded Get-FileHash observations (SHA256):

| Old named file | Observed hash |
| --- | --- |
| `../PREP-DESKTOP-ISOLATION-CAPABILITY-001-03.md` | `02101fce1ac2ac92e32048c27e800c375d8fef8dc65a71fb58384d88d6e469dd` |
| `readonly_handle_probe.py` | `de5f7e23ccafcd81343eb409e5881b867126f718400f1ce530c1d56304362e7f` |
| `windows-api-notes.md` | `3c4dcf0dd8ac5a1d4c389100b918dad610d3844e4eb3ca570e34aca31877c61f` |
| `case-matrix.json` | `b7a82e2fe8e8166eda427f97ebc817246e1b1ddb96e39512dd39b3b2af536eb6` |

Executed document checks: Get-Content of authority/role instructions; bounded report68–78 and candidate88–108 text reads; exact-note `rg -n '65536|65,536|alloc|GetSecurityInfo|GetSecurityDescriptorLength|cap|limit'`; matrix1–12 text read; Get-FileHash of the five named inputs. Initial exact `case-matrix.md` lookup was absent; bounded `rg --files` with `-g '*matrix*'` under old03 located `case-matrix.json`. No dependency inventory was performed. Old hashes are preserved as historical observations, not rewritten package pins.

Tests **NOT_RUN**: this is a claims-only document slice; no candidate import/run, AST/runtime qualification, native/Win32/API calls, web access, dependency inventory, 04 reads, published old writer execution, helper/test execution, or new API/design investigation. Document reads/hashes do not establish behavioral PASS. Parent/Dirac results and independent review are not claimed by this note.

Current full-route result remains **NO_ADMISSIBLE_ROUTE under current constraints**, not a universal Windows impossibility claim. Existing qualification gaps and independent-review/PM activation gates remain. Finding002 remains OPEN pending parent integration and independent review; this note alone is neither READY_FOR_REVIEW for the whole package nor independent acceptance.

Completion: note frozen after document readback; external SHA256 reported in completion message (self-hash excluded from file). No old source writes, tests, commit, push, or activation.
