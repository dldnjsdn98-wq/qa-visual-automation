# Actual commands and execution ledger

Date: 2026-09-30 KST. Cwd: `C:\Dev\qa-visual-automation`.

This ledger records tool invocations used for bounded preflight, not a compiler transcript. No typecheck or Next process was started.

| Actual operation | Result |
| --- | --- |
| `Get-Content AGENTS.md`, disposition09, role04, PM YAML/decisions/template, frontend package/config files | Read successfully; pre-existing handoff09 clarification arrived during work |
| `Get-Location`, `Get-Command node,npm.cmd,python -ErrorAction SilentlyContinue` | Expected cwd; Node and npm paths resolved; no Python command returned |
| `node --version` | Exit 0; `v24.19.0` |
| `npm.cmd --version` | Exit 0; `11.17.0` |
| Scoped `rg` for `next/font`, remote URLs, process env and fetch in app/components/lib/config | Only client-side API origin/fetch seam; no build-time remote font or plugin found |
| `Get-FileHash` on accepted r3 and preserved Owner04 notes | Exact adopted hashes matched |
| `Get-ChildItem frontend/node_modules -Force`, filtered entry metadata | Six inspected tool/runtime entries are junctions |
| `Get-Item` on six known dependency entries, selecting FullName/LinkType/Target | All target package roots lie inside frontend/node_modules/.pnpm |
| Optional existence query for uncreated task report/handoff | Returned exit 1 because files did not yet exist; not a permission failure; no execution attempt |
| `node .orchestration/reports/PROOF-DESKTOP-EXPORT-001-04/preflight.mjs` | Exit 0; 33 bounded original file metadata records preserved; six entry links and 37 immediate dependency links; isolation NOT_ESTABLISHED |
| Read-only immediate `.pnpm` SWC directory lookup | Existing win32-x64-msvc 16.3.6 payload present |
| Node filesystem-only supplemental inspection | Exit 0; SWC size/hash/nlink and installed-vs-lock identities recorded; no SWC execution |
| PowerShell allowlisted environment identity | PowerShell 7.6.5, Windows NT 10.0.26200.0, x64; no environment secret dump |
| `node .orchestration/reports/PROOF-DESKTOP-EXPORT-001-04/verify.mjs` | PASS; 27 original Frontend/dependency metadata records still match; JSON evidence and Markdown whitespace/fences verified |
| `git -c core.autocrlf=false diff --no-index --check -- <owned empty.txt> <report/handoff>` | No whitespace diagnostics; exit 1 is the ordinary no-index difference status for a new nonempty file, not a compiler failure |

Combined read-only commands are recorded by operation because tool calls bundled independent reads. All inspections used the current shell; no privilege escalation, permissions change, substitute runtime or blocked-command retry occurred.

Preflight console output:

```json
{
  "disposableRoot": "C:\\Dev\\qa-visual-automation\\.pytest_cache\\desktop-export-04\\dfecb1c4-5b87-478e-a1c9-a73961079292",
  "sourceFiles": 33,
  "preserved": true,
  "dependencyLinks": 6,
  "nestedLinks": 37,
  "isolation": "NOT_ESTABLISHED",
  "typecheck": "NOT_RUN",
  "export": "NOT_RUN"
}
```

The preflight metadata scanner reads original files and writes evidence plus a marker in the unique disposable root. It does not copy UI/dependencies, mutate configuration or execute compiler/build tools. Access timestamps are excluded from preservation comparison because reading may change them. The comparison includes content hash, byte length, mtime, ctime, creation time, mode, file identity and link count for the 33 named files; it is not a full dependency-tree preservation attestation.

Proposed exact compiler commands after a separately approved physical and pinned dependency closure exists (both NOT_RUN):

```powershell
# Run with cwd = <unique-root>\ui, containing only physical copies.
$env:NEXT_TELEMETRY_DISABLED = '1'
& 'C:\Program Files\nodejs\node.exe' '.\node_modules\typescript\bin\tsc' --noEmit
& 'C:\Program Files\nodejs\node.exe' '.\node_modules\next\dist\bin\next' build --webpack
```

These commands are not recommended for the current unisolated tree. A future activation must also prevent automatic compiler-payload acquisition and record separate exit statuses/stdout/stderr. The single authorized config delta remains copied `output: "standalone"` to `output: "export"`. No additional product patch is proposed here.
