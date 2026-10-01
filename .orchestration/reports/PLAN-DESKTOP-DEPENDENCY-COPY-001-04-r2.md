# PLAN-DESKTOP-DEPENDENCY-COPY-001 / Owner04 / r2 pinned correction

Date: 2026-10-01 KST. Existing task, narrow document rework only. Owner submission: READY_FOR_REVIEW; independent reconsideration and PM exact-pin acceptance remain pending. Findings R08-DESKTOP-DEPENDENCY-COPY-001/002 are not declared closed.

Authority: `C:/Dev/qa-visual-automation/.orchestration/handoffs/PLAN-DESKTOP-DEPENDENCY-COPY-001-rework-r2-01.md`, SHA256 `508ce40b0039e5ba1d5120230194bceb3b044198415c24723a6fce8ff1038dc1`.
Difficulty medium; requested `gpt-6.1-sol/medium`; actual model/reasoning unverified. Historical high-model work attribution is preserved. Branch/commit null/null; no commit/push.

## Scope and interpretation

This is an explicit pinned correction, not a replacement evidence collection. Read the original plan together with the exact replacements below and the paired r2 ledger correction/handoff. All original sections outside these replacements retain their original meaning and execution attribution. Original report, handoff, manifest and all 16 raw entries retain their bytes. The NEW r2 files are the only authored files. Architect02 alternative design and Reviewer08 original audit are not duplicated.

The assessed candidate remains **NO-GO**: 21 originally shared-instance splits and four optimistic path-cap conflicts. General alternative feasibility remains **UNKNOWN**; PROOF-DESKTOP-EXPORT-001 remains **BLOCKED**. No revised placement, materializer or full verifier is implemented. All AC-DESKTOP-01..08 and AC-P3-01..04 remain **NOT_RUN**; Phase3 remains IN_PROGRESS. Accepted r3 design and prior design findings001/002 remain preserved. This correction grants no materialization or execution GO.

## Exact preserved inputs

All paths below are relative to the absolute root `C:/Dev/qa-visual-automation/` for pin lookup.

| Input | SHA256 verified in this rework |
| --- | --- |
| .orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04.md | `17107a2cf82402cc1bb662aa9482cf2281dd3b084f8893432e8266db1f4505af` |
| .orchestration/handoffs/PLAN-DESKTOP-DEPENDENCY-COPY-001-04.md | `c084f0abe08a5c4973f9f252080f9ad739c37e4a15b97b6db0d4474bdf6160b1` |
| .orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/evidence-manifest.json | `62af2ef98e8dc800250891fdd1662e30f5aca994a4c51bcc88c1b953c1dca976` |
| .orchestration/reports/REVIEW-DESKTOP-DEPENDENCY-COPY-001-08.md | `d21af1107c0ffc7e1ec6911e9eaf73fd93cfe50639c1b4ea516638002008db77` |
| .orchestration/handoffs/REVIEW-DESKTOP-DEPENDENCY-COPY-001-08.md | `7c7eef4e4b1c7d5397c73bb63663c71d42958846fc6f775c579cb2d4dfc26328` |
| docs/architecture/desktop-local-contract-r3.md | `2b4ee1f81fc877d074903ccbfea05afef164ea6e2e007031ef2023a78be2e0e3` |

Read evidence directory: `C:/Dev/qa-visual-automation/.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/`.

| Read raw record/text | SHA256 |
| --- | --- |
| files.json | `03bccebc8bba5a9ea6742190bb99cf514701a8c65d720fc795802af2b5c80473` |
| graph.json | `12f2941ced2d561c57bf8c8c2c770a71d76c4345b54d3b72268128ea1361d543` |
| lock-binding.json | `040205835b919da693858ca758e087bcf34bace47c45ba3de9bf8f099f82a8f4` |
| commands.md | `f4127b1d88714ea98bb07c148b0f4dcc13c8099cda4702c0b5192de7bceadea5` |

All 16 manifest entries were hash/size checked as saved artifacts. No source dependency rescan was performed. Historical source preservation checks are historical Owner04 results; this rework does not refresh original metadata, content or ACL attestation.

## Finding001: exact plan replacements and baseline

Original plan line39, replace these exact sentences:

> All14,099 have source hardlink count2. Reading these regular source files does not traverse their other external hardlink names.

Replacement:

> All 14,099 saved source file records have nlink>1: 12,670 have nlink=2 and 1,429 have nlink=3..62. Preserve each record's exact nlink and identity baseline; do not normalize it to2. Reading an inventoried regular source file does not inspect or traverse its other hardlink names; those names were not enumerated.

Complete saved distribution (`nlink:record-count`):

```text
2:12670, 3:1038, 4:132, 5:32, 6:5, 7:12, 8:14,
9:32, 10:9, 12:22, 15:14, 20:19, 40:39, 62:61
```

Raw identity example, files.json first record: node `n000`, path `frontend/node_modules/.pnpm/@testing-library+jest-dom@7_72395e5c9ec57558039495a64194c413/node_modules/@testing-library/jest-dom/LICENSE`, size1079, SHA256 `bf8fd38056b7606deccfcadb4d8ca1c210082d8ef5513426d2650daedc30bed3`, dev `1923695939`, ino `3377699720895556`, nlink `3`, mode `33206`, mtimeNs `1790300630191407700`, ctimeNs `1790300637131110100`, birthtimeNs `1790300630191407700`. The pinned files.json retains every individual identity record. These recorded dev/ino values are inventory evidence, not proof that future Windows handle/file-ID requirements are implemented.

Original plan line101 (transaction step2), replace the exact final sentence:

> Source hardlink nlink2 is allowed; its alternate names are not followed.

Replacement:

> Reading already inventoried regular source files is permitted with their individual recorded nlink values, including values greater than2. Validate and preserve each file's exact link-count and identity baseline and its separately established read-only ACL/owner baseline across the transaction. Higher source counts alone do not forbid byte copying. Other hardlink names were not inspected and must not be enumerated or followed. The saved inventory is not an ACL attestation; future handle/ACL verification is still required before materialization can be accepted.

All other step2 handle/confinement requirements remain. Step3 and destination-verifier rules remain: create-new regular byte writes, destination nlink=1, destination volume/file-ID tuple distinct from source and pairwise distinct among destination files. No links or ACL changes are authorized. The original bytes/source-preservation verifier bullet at line91 remains applicable per file with the corrected baseline.

## Finding002: exact plan replacements and unresolved ledger

Original plan line41, replace the entire paragraph:

> Each node identity includes exact source realpath, pnpm virtual instance (including hashed peer context), package name/version and recorded provider node IDs. `lock-binding.json` maps all121 nodes to full peer-qualified snapshot keys:160 observed snapshot dependency bindings matched,57 absent optional snapshot edges were recorded,0 unresolved contexts/conflicts. The83 graph absences additionally include optional peer declarations; neither count is the58 skipped entries in module metadata.

Replacement:

> Each node identity includes exact source realpath, pnpm virtual instance (including hashed peer context), package name/version and recorded provider node IDs. lock-binding.json maps all121 nodes to full peer-qualified snapshot keys with160 matched positive snapshot dependency bindings and0 unbound contexts/conflicts. Its57 optional snapshot skips comprise56 observed absences and1 UNOBSERVED / UNKNOWN binding: n048 sharp@0.35.4 -> @types/node, value24.13.6, optional=true, observedAbsent=false. No matching declared graph edge exists. Positive context binding does not close that unknown. The83 observed optional graph absences and58 module-metadata skips are separate populations.

Exact unresolved saved record:

```json
{"from":"n048","name":"@types/node","value":"24.13.6","optional":true,"observedAbsent":false}
```

Own saved-record check finds zero graph.edges with from=n048/name=@types/node. Sharp has empty peers, optional peerMeta for @types/node and no dependency/optionalDependency slot for that name. Neither presence nor absence follows from that missing declared edge. No provider is inferred from a version, virtual-instance name or importer root.

Original plan line86 (Pin/closure bullet), append this exact required condition:

> Before any materialization, explicitly resolve the closure/negative-resolution disposition of the unobserved n048 sharp -> @types/node snapshot slot. Preserve observedAbsent=false as UNKNOWN until independently supported disposition exists. A missing declared edge is not a negative lookup. The56 observed snapshot absences,83 graph absences,160 positive bindings and58 metadata skips retain their separate meanings; positive binding MATCH alone cannot satisfy this gate.

Original plan result table line134, replace the exact row:

> | Approved pnpm pin + declared peer edge binding | MATCH, local exploratory pin only |

Replacement:

> | Approved pnpm pin + declared positive edge binding | MATCH for121 contexts/160 positive bindings, local exploratory pin only;56 observed snapshot absences +1 UNOBSERVED/UNKNOWN; full closure unresolved |

Ledger line12 replacement is pinned in the paired r2 ledger correction. Original raw lock-binding.json and initial parser-defect output are preserved without editing or rerunning either parser.

## Handoff/status reconciliation

The original handoff is historical. Its line9 source pin/declared binding MATCH is now qualified exactly as the replacement result-table row above. Its line8 positive160 result remains historical and does not assert unknown-slot closure. It contains no uniform-nlink claim; apply the per-file baseline in this correction to all preservation references.

Original handoff line12:

> - Review requested/result: exact plan review through PM; existing08 not activated by Owner04. No independent review verdict yet.

Current replacement:

> - Review requested/result: Reviewer08 saved CHANGES_REQUESTED under the pinned report/handoff above. Owner04 submits only findings001/002 document corrections for PM exact-pin confirmation and narrow independent reconsideration. Neither finding is declared closed.

Original handoff line13:

> - Next owner/action: PM pins plan and activates limited08 planning review or assigns precise sharing-preserving placement disposition. Any future materialization/build still needs separate explicit PM activation.

Current replacement:

> - Next owner/action: PM confirms the three exact r2 output pins and routes narrow reconsideration to existing08. Architect02 alternative work remains separate. Any future materialization/build still requires valid placement, resolved closure, independent acceptance and separate explicit PM activation.

Original plan line141 review-wait sentence:

> Independent08 review remains blocked until PM activates the exact saved plan.

Current replacement:

> Independent08 original review is saved as CHANGES_REQUESTED; this r2 correction awaits PM exact-pin confirmation and narrow independent reconsideration. Plan acceptance and execution GO remain unset.

Historical READY_FOR_REVIEW dates, old high-model attribution, original script results and old manifest publication remain historical. They are not new r2 runs or independent acceptance claims.

## Actual r2 verification and limits

Actual operations: PowerShell Get-Content/rg reads of the activation, pinned review, original plan/handoff/ledger/manifest; Test-Path on the three new output targets (all absent); ConvertFrom-Json over saved files/graph/binding; Group-Object nlink; saved skipped-record/graph-edge filters; Get-FileHash/Get-Item for saved input sizes and digests. Parent independently confirmed the reviewer counts: 14,099=12,670+1,429, complete distribution above,57=56+1, missing declared edge count0. All16 manifest entry pins and three primary input pins matched. Reviewer findings are attributed to08; these bounded arithmetic checks are Owner04's own verification.

Only apply_patch writes the three NEW r2 documents. Final readback, replacement/count consistency, whitespace/fence checks and before/after saved pins are publication verification, not product tests. Exact output hashes are computed after saving and submitted in the paired handoff/PM receipt; no self-referential hash is embedded here.

NOT_RUN in r2: original collector/source scan; binder/projector/owner-verifier reruns; copy/link/alias/materializer creation; resolver/native/dependency/runtime/compiler/SWC execution; typecheck/build/test/export; config/lock generation; install/network/services; permission/ACL/account/security/Git/data changes. No historical blocked action was retried or bypassed. No new sidecar is required for these bounded saved-record checks, and no new task/chat was created.

Remaining: findings001/002 independent reconsideration; unknown sharp slot closure; valid sharing-preserving projection with exact real paths; full resolver/identity/Windows-handle/ACL verifier; separate PM execution activation. Static document PASS establishes none of those execution gates.
