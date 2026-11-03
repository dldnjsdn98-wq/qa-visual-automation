# ARCH-OCR-001 /02 — OCR31210 contract correction r1

2026-10-09 KST. Root `C:/Dev/qa-visual-automation`. Existing task/revision `ARCH-OCR-001 / prototype-ocr31210-candidate-20261009-01`, correction r1. **READY_FOR_REVIEW**, narrow independent re-review pending. Difficulty medium: one known semantic priority fix and three small oracle additions. Requested gpt-6.1-sol/medium, actual unverified; earlier high-design record remains unchanged. No support/duplicate task/05 activation; Git/branch/commit query NOT_RUN.

## Finding addressed and exact delta

PM correction activation `.orchestration/handoffs/PM-ocr31210-contract-correction-20261009-01.md`:2666 bytes/SHA256 `9dccfac4693a42fc96c64065a19e25ee8a28af62026ac839555075ac74885dfa`. Fully recovered with native rg (`af5da5`, exit0); initial Get-Content output `78aea5` exit0 had Unicode rendering loss and is not relied on for Korean prose. Review report/handoff fully read using bounded native rg (`171d5f`, exit0): report6407/`5541c683e8c02328c9d0e700f1995a9ab47c6ab2f8f30d1ea53f72fae4f5a8e0`, handoff2056/`e52781a8cc48f2691bfe34ce6046a2e79ad0d2fe330e6f05f40f37fcd0bcc3ab`.08 verdict CHANGES_REQUESTED, P2 OPEN **R08-ARCH-OCR31210-001** only. This report proposes its resolution;02 does not independently close the finding or mark the review ACCEPTED.

The ambiguity was global structural validation versus conditional postdata-null validation after a clean later result. Sections3/4/5/6 now distinguish them:

1. Whole-input required keys, basic types/enums, unknown keys, Fact shape and requested-stage container shape are global structural checks. Their failures return INPUT_INVALID before semantic phases. Declared nullable postdata fields pass this check as null; this does not waive required Fact.value shape inside a supplied non-null Fact.
2. After global structure and fixed identity/path checks, evaluate the earliest required phase. A blocking pre phase prevents any created/installed semantic checks. Bindings and action-result gates precede result-dependent non-null checks in each reached phase.
3. A reached clean result with required null postdata returns exactly INPUT_INVALID:input. A failed/unconfirmed result stops with its existing result reason and skips conditional null/deeper checks. No output/field/path/profile/package/execution model was added or relaxed.

Three small POST_CREATE cases added as rows37-39, with a fully specified output template and exact substitutions. All use structurally valid F1-based input and installed=null:

| Row | Input delta | Sole BLOCKED reason |
| --- | --- | --- |
| 37 | pre.target DENIED; created result clean; nodes/runtime/layout null | EVIDENCE_DENIED:pre.target; created conditional check unreached |
| 38 | pre normal; created result clean; nodes/runtime/layout null | INPUT_INVALID:input in reached created phase |
| 39 | pre normal; created exit1 with confirmed ownership/termination; nodes/runtime/layout null | CREATE_FAILED:created.result; conditional check skipped |

All exact outputs preserve next_step NONE, execute=false, cleanup NONE, partial_candidate KEEP_IF_PRESENT and registered/qualified/available/admission=false. Rows37-39 and the original36 are **specified oracles, NOT_RUN**.08's counterexample is a static textual conflict, not an executed guard/native failure.

## Exact preservation and new contract

Before modifying the02-owned architecture document, created a new evidence directory and copied the old file byte-exact to `.orchestration/reports/ARCH-OCR-001-02-prototype-ocr31210-candidate-20261009-01-r1-evidence/contract-before.md`. Snapshot was verified before authoring (`1f0a6d`, exit0): **26305 bytes / SHA256 `74d75034d7cc86d4a7bd5c6070224916d461e694bdd54fdfa7d30f485a849f59`**. Copy-Item did not overwrite or remove any existing file; its exact bounded command used the escalation interface successfully, with no denied retry or alternate runtime. Evidence destination and ancestors were checked first.

Updated live contract `docs/architecture/ocr31210-candidate-preparation-20261009-01.md`: **30357 bytes / SHA256 `3dd2f191eed9288decfee9cf5975afc69bbb9287e998a7d677053ec7f37f1d0f`**. Original header/sections1-2 and section7 compare unchanged to the snapshot; only sections3-6 differ (`271f46`, exit0). Candidate ID/root, immutable3.12.14 reference, runtime expectations, pins, public types/output flags and authority boundaries remain unchanged. No full OCR/Q0 specification or implementation expansion.

Only edits/new files in this correction: the existing02 architecture document; the NEW before snapshot; this NEW suffix-r1 report; NEW matching suffix-r1 handoff. Existing owner pair and08 pair remain untouched and their exact SHA values rechecked after editing (`271f46`, exit0):

| Preserved source | Bytes | SHA256 |
| --- | ---: | --- |
| ARCH-OCR-001-02-prototype-ocr31210-candidate-20261009-01 report | 10510 | 3d8f8dfac3e43727cbe9c45f076ed6eef5e0bf9d738fd69638ee70375f69f964 |
| matching02 old handoff | 4977 | 9350f39340a81e88b6c4f30ef38c54661f4bcbc30d4f513ca4c50da2e8ec49a7 |
| REVIEW-ARCH-OCR-001-08-prototype-ocr31210-candidate-20261009-01 report | 6407 | 5541c683e8c02328c9d0e700f1995a9ab47c6ab2f8f30d1ea53f72fae4f5a8e0 |
| matching08 old handoff | 2056 | e52781a8cc48f2691bfe34ce6046a2e79ad0d2fe330e6f05f40f37fcd0bcc3ab |

## Actually performed checks and limits

- `af5da5`/`fabb85`/`171d5f` exit0: correction/08 evidence and named disputed contract clauses read. Nonrecursive File/Filter listing only found the exact ocr31210 report/handoff basenames; no broad recursive inventory or denied folder traversal.
- `e95cfc` exit0:7 exact inputs regular/full-ancestor nonreparse with size/SHA capture, three planned r1 destinations absent. Live AGENTS15721/SHA `99145b016db5b87c3f37bddd9bda2d8118d57ec0a626b433773bc4b4c38e89be` matches prior instruction pin. Not an all-repository/host investigation.
- `1f0a6d` exit0: finite new evidence directory and byte-exact copy, saved26305-byte/hash comparison PASS before architecture modification. No deletion, overwrite, install or operational copy/build.
- Architecture edits used apply_patch. `271f46` exit0: snapshot-vs-live section-scope comparison PASS; snapshot and four old pair SHAs unchanged; new contract hash captured; trailing whitespace0; corrected clauses and three oracle rows read back. This is static consistency/saved-file evidence only, not executing a parser or evaluator.
- Final r1 saved-file readback/regular/nonreparse/stable SHA/pair pins are delivered externally after publication; no self-hash is embedded. Ordinary UTF8 readback is not described as strict decoder authentication.

**Behavioral/pure/parser/pytest/native/model/host/DB tests NOT_RUN.** No implementation, filesystem/host/runtime collector, installer or command executor. No current runtime/candidate absence query,74wheel inventory/hash rerun, denied model/metadata/archive read, download/venv/modelcopy, Docker/DB/services/start, ACL/admin/ExecutionPolicy, deletion, Git/CommitPush. Current version/arch/native/model bytes/admission remain unestablished; previous source/synthetic acceptance and old UNKNOWN/remaininglive0/DBownershipUNKNOWN are preserved. Model denial is historical and not reaccessed or resolved. No new environment/setup need or permission rejection was observed in this correction.

## Next boundary

Submit exact new contract/snapshot/r1 pair pins to PM for existing08 finding-only re-review. PM adopts accepted bytes before confirming05 file claims or implementation activation.02 does not reopen/resume another role or give execution instructions. PM shared4 remains PM-only;05 WAITING_CONTRACT_ACCEPTANCE. Phase3 IN_PROGRESS/fullQ0 NO_GO/product12AC NOT_RUN and user-action pause policy remain. PM requested Astra/medium; actual unverified. Delivery is not intake, re-review acceptance, adoption or05 start. No deletion needed; required in-root deletion would use recycle bin and outside deletion needs exact permission; unavailable recycle bin preserves files.
