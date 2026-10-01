# Static command/result ledger

Date:2026-09-30 KST. Cwd:`C:\Dev\qa-visual-automation`.

| Actual operation | Result |
| --- | --- |
| `Get-Content AGENTS.md` and disposition10 | Read; latest authority confirmed |
| Scoped root directory metadata, lock/module header reads | Read-only; no link copying or global store traversal |
| Parent `node .../collect.mjs` | Executed once, exit0,65,899ms;121 nodes243 edges14,099 files417,985,270 bytes;172 unique accounted link entries;83 absent optional edge occurrences;0 observed source metadata changes |
| Parent `node .../project.mjs` | Executed once, exit0; static rejected candidate:160 occurrences15,468 files425,858,880 bytes;21 split instances4 payload path-cap violations; no filesystem destination created |
| Parent `node .../bind-lock.mjs` initial run | Exit0 but incomplete result:12 contexts,0 checks,109 unbound. Collector evidence unchanged. Own narrow parser incorrectly accepted deeper-indented map headings as snapshot headings |
| Corrected static lock binding | Tightened snapshot heading to exactly two spaces plus non-whitespace key. Saved initial output as lock-binding-initial.json; reran only the static parser, exit0;121 contexts160 observed edge bindings57 optional snapshot absences0 conflicts/unbound. This was an own parser repair, not a repeated blocked copy/build or permission attempt |
| Filesystem-free summary extraction | Derived summary.json from collected JSON; no dependency code imported |
| Sidecar lock/peer and adversarial slices | Completed bounded read-only messages; no duplicate collector/build |
| Parent `node .../verify.mjs` | PASS;14,114 original metadata records and3 prior blocked-proof pins/11 evidence entries preserved; static JSON/Markdown invariants checked. Regenerated only own evidence manifest after final documentation |
| `git -c core.autocrlf=false diff --no-index --check` against owned empty comparison input | Report/handoff whitespace check; exact status in git-check.txt. Exit1 with no diagnostics is the ordinary new-file difference status |

The collector imports only Node built-ins `fs`, `path`, `crypto`; no package resolver execution or dependency imports. Projection operates on saved graph/file JSON only. The lock parser reads the exact pinned scalar importer/snapshot map shape and is not a general YAML parser. Its result is declared lock-edge binding, not a full Node/TS/Webpack resolver acceptance.

Proposed materializer/verifier commands are interfaces, not existing executables, and NOT_RUN:

```powershell
# Only after a valid revised projection, independent plan review and PM activation.
& $PinnedNode $ApprovedMaterializer --source-manifest $Manifest --projection $Projection --create-new-root $UniqueRoot --no-links --no-download
& $PinnedNode $ApprovedVerifier --source-manifest $Manifest --projection $Projection --destination $UniqueRoot --require-nlink-one --require-independent-file-ids
```

Both implementation files are NOT_AUTHORED. They must provide the handle guarantees described in the plan before use. The rejected projection must not be passed to them.

Proposed exact later compiler commands, NOT_RUN:

```powershell
# cwd must be <verified unique root>\ui; all package payloads are physical copies.
$env:NEXT_TELEMETRY_DISABLED = '1'
Remove-Item Env:NODE_PATH -ErrorAction SilentlyContinue
Remove-Item Env:NODE_OPTIONS -ErrorAction SilentlyContinue
& 'C:\Program Files\nodejs\node.exe' '.\node_modules\typescript\bin\tsc' --noEmit
# Execute separately, preserving each exit status; only if the earlier gate passes.
& 'C:\Program Files\nodejs\node.exe' '.\node_modules\next\dist\bin\next' build --webpack
```

No npm/pnpm wrapper or install command is used. Host Node is the explicitly pinned pre-existing runtime, not a dependency payload; its hash must be rechecked before later activation. Copying it from an unrelated root is not authorized here. The future child process receives a sanitized task-only environment with its HOME/cache/temp/compiler-download locations in the owned root, no `.env*`, no user credentials, no NODE_PATH/loader/preload injection. Do not repurpose parent HOME/CODEX_HOME. A valid no-egress/no-self-download enforcement must exist before Next starts; telemetry disable alone does not establish it. If enforcing that boundary would require unapproved security changes, execution remains blocked.

Copy/materialization, config/lock generation, dependency import, wrapper execution, compiler/SWC/native execution, build/test, service/server/browser/Electron/API/PG/OCR/uploader, install/download/network, account/ACL/security/Git/data actions: NOT_RUN. The earlier blocked export proof and all desktop/P3 AC remain NOT_RUN.
