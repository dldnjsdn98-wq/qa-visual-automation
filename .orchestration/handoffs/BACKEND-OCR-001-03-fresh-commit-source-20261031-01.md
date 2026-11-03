# 03 fresh seed / S1 current commit source delta

2026-10-31 Asia/Seoul. Existing BACKEND-OCR-001.03 01a06f50-21ad-7d41-9c55-676bf7d3d4fd → PM01a06f36-8c18-7e01-8783-34f726415b9b →08 independent source/result review.

**SOURCE_DELTA_SUBMITTED / OPERATIONAL_HOLD / REVIEW_PENDING.** All15 claimed source paths now exist. This is not native qualification, actual provisioning, full startup completion or product acceptance. Requested sol/xhigh for this high-consequence native/trust/create work; actual unverified. No branch/commit/push.

## Adopted inputs and preserved history

Whole-read and exact SHA256 matched:

- ARCH-OCR-001-02-provision-seed-contract-20261031-01.md: e2d04cc6fd0b4ee22ae020a40d0aeea231c26ebc712c17a6bbbba1e07d10680e.
- ARCH-OCR-001-02-provision-commit-correction-20261031-01.md: 098e9a48f1c7fc052278e3732dca05a8d2522d65dfbb381b99c3922eeda7c0f6.
- REVIEW-provision-commit-correction-20261031-01.md:9214bytes/b4203b4a7236ed0d7e5c0772f89274449c4a012563c8b034b1bc8b971cf55c8d. S1 closed/design only; delta overrides conflicting completion semantics.

Current14 checkpoint/old parse manifest remain historical and unchanged. R1 addon remains49094bytes/25e48eb42db2fb7985168a21e01febe850f13238f845fc0ee889b75493a8d5fc; PM separately adopted its independent source correction. No R1 re-edit/retest.04's accepted9 files, PM policy, gyp, verification-lock and old manifest are unchanged.14 protected pins were compared;14/14 matched. Four other unchanged core source pins also matched the old checkpoint. This is pin confirmation, not a repeated source audit.

## Eight-path delta and actual connection

1. `backend/desktop/installed_verifier.py`: dedicated NativeProvisionFacts and real standard TUF verification for the17-key seed and component from the same trusted snapshot. Fresh entry reads no old root UUID/registration/current/high-water/epoch. It enforces raw bounds, lexical integers, closed seed/custom schemas, platform/component/version/minimum-bootstrap/target/hash bindings and RFC8785 location-policy digest. Native-held original files/artifact handles and production UTC are rechecked before create and publication. Only V-issued one-shot tickets can start; the fixture result is data-only. Locked-current also checks the cached raw seed against the native-fixed target and supplies one-use verified-byte material to the owner.
2. `desktop/bootstrap/b_host_win.cc`: native SID/token/KnownFolder/installation/parent observations and stable operation/parent capsules; fixed selector/bundle; atomic relative `NtCreateFile` with FILE_CREATE and a returned new directory handle; exclusive file writes; prepared-record barrier; final registration publication; commit/cleanup; same-file current evidence and one-use consumption. Normal facts now include the fixed seed selector. Optional next-root cache absence becomes FileNotFoundError only for the specific native not-found statuses; access/reparse/I/O failures remain rejection.
3. `desktop/bootstrap/build_bootstrap.py`: seals the fixed selector/bundle and candidate namespace recipe/evidence into the host resource/build binding. The recipe is tied to exact build inputs, Windows build, ntdll hash, NTFS flags/volume and required handle rights. No production qualification record was supplied or invented.
4. `backend/desktop/windows_owner.py`: fresh native-operation adapter and locked-current CurrentCommitEvidence gate. It compares V's original bytes with retained handles/file identities and calls the7-argument native verifier. The4-argument consumer is mandatory before epoch mutation. Generation is the actual native root-lock lease token. None/bool/dict cannot substitute for native capsules. Existing readonly handles are not silently reopened with stronger access.
5. `backend/desktop/provision_control.py` NEW: actual single-use production actor. Native exclusive creation supplies UUID/identities before initial records are derived. It copies verified metadata and raw seed data, writes accepted-current/active/high-water and two4096-byte epoch0 records, prepares the set, performs the final UTC/operator/parent/lease checks before publication, then calls exclusive registration commit. Registration remains the existing v1 schema and the only commit record. No done marker or repair path. COMMITTED follows the native evidence return; afterwards only owned cleanup and reporting remain.
6. `backend/desktop/bootstrap.py`: PROVISION now invokes the real provision actor. Cancellation is handled at the entry boundary; RECOVERY_REQUIRED still enters native hold, not finalization/implicit resource release.
7. `backend/desktop/coordinator.py`: a failed current barrier or uncertain epoch write retains the acquired owner directly before any child/session cleanup path. The epoch-started flag is set only after successful epoch return and is not commit authority. Cancellation/retention boundaries preserve references and RECOVERY_REQUIRED.
8. `tests/backend/test_desktop_bootstrap_entry.py`: existing family extended for prepublication failure/publish0, unsupported support/no mutation, complete-looking COMMIT_UNKNOWN/no current launch before barrier, one-use evidence, cleanup UNKNOWN, lost reporting without receipt rewriting, cancellation at creation/current-validation/epoch/publication/cleanup, and real signed fresh-seed/schema/lexical/raw-byte fixtures. Real signed fresh bytes also feed the same current verifier body and test cached-seed tampering. These tests remain NOT_RUN.

Fresh raw target data is cached at trust/provision-seed.json; it is not a completion marker or new trust root. Metadata is preserved at trust/metadata/. No PG/spool/originals/models or extra data root is created by this profile. Actual generation was not executed.

## Concrete barrier and current limits

The native candidate operates on the same protected handles: granted-access/synchronous-mode checks; existing-file FlushFileBuffers and NtFlushBuffersFileEx(flags0); file-first then deepest-directory-first namespace flushing; same-handle bytes/hash and identity revalidation. Atomic creation uses the retained parent as NtCreateFile.RootDirectory, not a mkdir/path-open race.

Those calls alone do NOT qualify namespace durability. A reviewed pinned qualification recipe/evidence, sealed build binding, exact OS/ntdll/NTFS/volume observations, protected parents and the required actual file/directory access must all match. Current evidence is minted only after the candidate's complete positive native path. Current readonly owner handles do not possess all required flush rights, and this source does not reopen them, change ACLs, escalate privileges or flush a volume. **Current qualification and rights therefore remain HOLD; no positive namespace receipt was observed.**

Additional explicit support limits: missing suffix parents are not created by this native candidate and cause HOLD; only an already supported retained parent can receive the final exclusive root. PM policy/anchor/custodian remain UNCONFIGURED. The protected verification-lock is the earlier checkpoint, with unresolved runtime/import closure/toolchain and no fresh selector/qualification inputs. It was not silently repinned to these sources. A separately reviewed derivative build binding must select actual inputs/pins before preparation/build; this submission does not assert buildability.

This is a concrete conditional implementation, not a fake positive or a replacement of every body with an unsupported stub. Unsupported predicates are explicit remaining constraints. No new trust/keys/custodian, privilege, persisted confirmation marker or rollback floor was introduced. Prior UNKNOWN/consumed rights/E7/D1/actual02/Phase3 dispositions remain unchanged.

## Writers and independent bounded check

Existing IDs reused, disjoint writes, requested sol/xhigh actual unverified: Hubble01a18fac-f70c-70b2-b5ab-5eeb61027ad4 (verifier), Cicero01a18fac-f7ae-7830-80a8-857098e1e625 (owner), Ptolemy01a18fac-f66c-7453-802b-6a97dd3b816e (host/build). Parent wrote provision/bootstrap/coordinator/tests. All stopped and were closed before freeze; no duplicate task or cross-owner edits.

Bernoulli01a18fbc-15db-7871-b3ce-72a5e7b9b358 was reused for a bounded readonly Python actor/state/record/fixture review (sol/high, actual unverified). It found cancellation escaping recovery and a barrier fixture passing through an unrelated drain assertion; both were fixed. Follow-up found the pre-epoch cancellation boundary also needed BaseException handling; fixed with focused fixtures. Final changed-branch re-read: no remaining actionable finding. No tests/native calls were run by this reviewer. PM's independent08 review/adoption is still required.

Public source inspection confirmed pinned python-tuf6.0.0 TrustedMetadataSet.update_targets(data) API. RFC8785 additional supply metadata is in verifier source: rfc8785-0.1.4-py3-none-any.whl,9240bytes/SHA256520d690b448ecf0703691c76e1a34a24ddcd4fc5bc41d589cb7c58ec651bcd48. Metadata/source were inspected; no wheel or runtime was installed or qualified.

## Exact inspection evidence and NOT_RUN

Before-source baseline: `.orchestration/reports/BACKEND-OCR-001-03-fresh-source-baseline-20261031-01.json`, SHA256 `7a9f5200d11666a072872d310fb31c16615830d1426450ac1c01d82449efde05`. It preserves the8 before pins/provision-absent state and14 protected pins.

New derivative evidence: `.orchestration/reports/BACKEND-OCR-001-03-fresh-source-inspection-20261031-01.json`, SHA256 `03a43e10021685a7b7ed27c61647d269e910a461bbad8607ed8bf3c37b20d43d`. It preserves all8 before/after SHA256/length pairs, current15 source pins, the protected-pin results, exact command/script/environment/purpose and run budget.

Inspection cwd C:/Dev/qa-visual-automation; command is project .venv/Scripts/python.exe -B -c with the exact stored ast.parse script over the7 changed Python files; PYTHONDONTWRITEBYTECODE=1. **CHANGED_SOURCE_PARSE_OK, terminal exit0, raw1d0602, attempt1; stopped after this first sufficient PASS.** Product imports0/native product execution0/pytest runs0. C++ was not parsed/compiled by this check.

Specified pytest remains **NOT_RUN/consumed0** under the existing dependency-absence prerequisite; no skip is reported PASS and no grant is reset. Native compile/load/run, actual provisioning/B/A/M/DB/HTTP, package/runtime install, security/ACL, deletion and push/deploy: **NOT_RUN/0**. No temporary live roots or cleanup obligations were created.

Next: PM→08 reviews this changed source and its inspection result, reusing unchanged review scope. Any source acceptance remains separate from the unsupported runtime/namespace conditions and full startup/product qualification.
