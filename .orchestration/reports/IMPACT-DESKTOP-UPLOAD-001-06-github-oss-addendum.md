# IMPACT-DESKTOP-UPLOAD-001 / GitHub and OSS addendum / Owner 06

Date: 2026-09-29 KST  
Change request: `CR-DESKTOP-001`  
Status: additive uploader planning input; Architect02 adoption and all desktop implementation remain unapproved  
Base report: `.orchestration/reports/IMPACT-DESKTOP-UPLOAD-001-06.md`, SHA-256 `9ced35465e9fb5f7d345879b15132c1c1fdc25fd8b71ebc8dfdc5e0c90c0f60b` (unchanged)

## Scope and recommendation

Use the existing GitHub repository as the proposed release source, subject to Architect02 defining one exact eligibility rule and release authority. A pushed commit is not automatically a release. For uploader safety, every eligible desktop artifact must bind its version, exact Git commit, artifact digest/signature, target platform, queue reader/writer version and Backend API compatibility before the application opens or mutates the spool.

The delivery chain remains: selected release input -> CI qualification -> immutable version/commit/artifact mapping -> signed artifact and authenticated metadata -> bounded startup verification -> quiesced safe replacement. Any tag, version file, commit, artifact, platform or compatibility mismatch must reject the update and start the installed known-good version without spool mutation.

Owner02 owns the consolidated framework/updater comparison and the final tag-versus-version-file recommendation. This note adds only uploader-specific constraints and does not select a desktop framework, packager or updater.

## Local GitHub observations and limits

Read-only local inspection established:

- `origin` is `https://github.com/dldnjsdn98-wq/qa-visual-automation.git`.
- The current checkout is `main` at `ec71113d7c81cde596064cdaf92130dd8c0b43f8`.
- No local `.github/workflows` directory is present.
- `pyproject.toml` and `frontend/package.json` currently declare `0.1.0`.

These facts do not establish that `main` is an approved release branch, either version file is the desktop release authority, or remote GitHub Actions/Releases are absent or configured. Remote CI, hosted settings and Releases were not inspected and remain unverified. No remote change is authorized by this addendum.

## Release trigger implications for the uploader

| Candidate rule | Uploader implication |
| --- | --- |
| Qualified version tag | The tag must resolve to one exact commit, and the release manifest, signed artifact and embedded version/compatibility declaration must agree with that tag. Moving/reusing a tag or attaching a different artifact must fail eligibility. |
| Selected release branch plus authoritative version-file bump | Architect02 must name the branch and single version authority. CI must distinguish an intentional version release from ordinary pushes and reject duplicate/conflicting builds for the same version. The selected commit, file value, artifact and release metadata must agree. |

Under either rule, release qualification must publish an immutable compatibility declaration containing at least:

- desktop release version and release channel;
- exact Git commit and release input identity (tag, or selected branch plus authoritative version-file value);
- artifact digest, signature identity/status and authenticated metadata identity;
- target OS, architecture and package type;
- minimum and maximum supported queue reader/writer versions, with MVP fixed to `binding_version=1`, `manifest_version=1`, `upload_protocol_version=1`, `metadata_version=1` and `queue_state_version=1`;
- supported Backend API version/range and, for bundled topology, the qualified Backend build/schema identity;
- minimum compatible rollback version and a declaration of whether the release has written any format that makes executable rollback unsafe.

The startup/update gate must validate this identity before acquiring or opening the spool for mutation. Failure, ambiguity, downgrade or mismatch must leave `binding.json`, originals, manifests, metadata, state, ACKs, retry counters and directory placement unchanged.

## Uploader-specific OSS packager/updater criteria

A serious library or reference-design candidate is acceptable for further architecture review only if its documented integration can satisfy all of the following:

1. Persistent settings and spool data live outside replaceable install and update-staging roots and remain at the same absolute location across versions.
2. Update metadata, downloads, partial files, verification material and updater journals never enter the closed spool root.
3. One updater owns replacement, stops new producers, reaches a bounded uploader/process quiescence boundary and prevents old/new application versions from running concurrently.
4. Offline, unavailable, malformed, unsigned, tampered, wrong-platform, incompatible or partially downloaded updates fall back to the installed known-good version without persistent queue mutation.
5. Artifacts and authenticated metadata are verified before replacement, and rollback switches binaries without restoring a stale spool snapshot.
6. Rollback is blocked when the installed queue/settings reader-writer compatibility declaration does not prove the old executable can safely read data written by the new release.
7. The integration does not edit or regenerate `binding.json`, allocate replacement `client_upload_id` values, reserialize manifests or metadata, reset attempts/deadlines/ACK state, move or retarget queued items, or reinterpret upload responses.
8. The integration permits application-owned validation of exact release identity and queue/API compatibility before spool mutation and exposes a failure path that preserves forensic evidence.

Packaging/updater reuse cannot replace the application-specific lifecycle coordinator, canonical Backend-origin rule, spool validation, queue/API compatibility gate or producer/uploader drain contract.

## Provenance and license record required for comparison

Public GitHub visibility is not a license. For every selected or seriously compared candidate, Owner02's consolidated record should include:

- source repository URL and exact release version, tag and commit;
- repository license plus relevant component, bundled binary and transitive/native dependency licenses;
- dated maintenance and security evidence, including the source and observation date;
- supported OS, architecture, runtime, installer and update-mode compatibility;
- native/transitive dependency inventory and expected integration/maintenance cost;
- redistribution, copyright/notice, source-offer and copyleft obligations;
- evidence for artifact verification, metadata authentication, rollback and persistent-data behavior;
- explicit verified facts, remaining assumptions and selection or rejection reason.

Unknown or incompatible licensing means no copying or adoption pending resolution. No external upstream candidate was researched or selected in this Owner06 addendum, so it makes no candidate-specific maintenance, security, compatibility or license claim.

## Validation status and unresolved decisions

No tests, runtime probes, updater experiments, remote CI queries or GitHub Release checks were run for this addendum. `AC-DESKTOP-01` through `AC-DESKTOP-08` remain `NOT_RUN`. The existing uploader evidence continues to support process-restart/idempotency semantics only; it does not prove installer replacement, signature verification, update quiescence, rollback or OSS-library integration.

Architect02 still must decide the release branch/channel, authoritative version source and trigger, framework/packager/updater, hosting, signing and metadata-authentication design, supported platforms, topology, compatibility matrix and rollback policy. Remote GitHub Actions/Releases status remains unverified.

This work changed only this separate planning addendum. It did not modify the PM-verified base report, product code, tests, workflows, dependencies, Git state, security settings, keys, remote repository, CI or releases. Requested model was `gpt-5.6-sol` with high reasoning; the actual served model identifier is not independently exposed and remains `unverified`.
