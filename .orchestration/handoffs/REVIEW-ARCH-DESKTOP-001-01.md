# PM01 / independent desktop transition design review

2026-09-29. Existing Reviewer08 chat 리뷰, REVIEW-ARCH-DESKTOP-001 READY. Root C:/Dev/qa-visual-automation; confirm safe current access if UI points elsewhere. Read AGENTS/08 role and CR-DESKTOP-001-01, github-02, oss-03. Highest Astra/medium requested, actual unverified. No new app task.

PM matched these seven exact saved inputs (current package, not implicit future versions):

- docs/architecture/desktop-transition-proposal.md SHA256 426d540c0c4cb460fe45acad7a1df38ed94f4a36e06540cb056e9412f91cdbc6
- .orchestration/handoffs/ARCH-DESKTOP-001-02.md SHA256 d8e515adcdb1d5edddd82207b33073b10e211513d97f572c3e25c725a7613511
- .orchestration/reports/IMPACT-DESKTOP-BACKEND-001-03.md SHA256 64bed9e0ad8c0fc7f2c5bcae844f92219e97ca2939c81bfbe244649f6928b105
- .orchestration/reports/IMPACT-DESKTOP-UI-001-04.md SHA256 a6e3921134254e6533ad8815a5ee51aec4d5dd926e9210399e998f5ba72ec439
- .orchestration/reports/IMPACT-DESKTOP-OCR-001-05.md SHA256 b6446b5e61cb1c273fb1c9428ab9f60177fd56b5b38600f5103252478feb7977
- .orchestration/reports/IMPACT-DESKTOP-UPLOAD-001-06.md SHA256 9ced35465e9fb5f7d345879b15132c1c1fdc25fd8b71ebc8dfdc5e0c90c0f60b
- .orchestration/reports/IMPACT-DESKTOP-UPLOAD-001-06-github-oss-addendum.md SHA256 e2f932fc95fc67bc62faa476a073fab61d33dd33a3d677f55ce7594ac702ba5c

## Review authority and outcome

Review entire proposal in untruncated bounded slices plus relevant impact notes. Return ACCEPTED for exact planning scope or CHANGES_REQUESTED with concrete requirement gaps and closure criteria. This is not technology/topology/user-choice adoption, source/runtime authorization or desktop AC PASS. Electron/static React + local single-operator PostgreSQL/API/OCR/upload, Windows-first, desktop/release.json and desktop-vX.Y.Z tags are proposals only. Preserve existing bothOS OCR requirements and prior phase evidence without automatically upgrading it to desktop acceptance.

Check browser-free installable experience, realistic UI static-export/IPC assumptions and renderer isolation; local/remote/hybrid tradeoffs, PostgreSQL semantics/auth/credentials/stable origin; single DB/update owner and lifecycle resource/job/queue/data preservation. Check original screenshots, multilingual metadata, settings, upload v1/IDs/ACK/retry state and pending OCR profile assets across update/rollback. No SQLite drop-in, guessed origin rebinding, stale spool restoration, automatic DB reset, incompatible binary rollback or incomplete quiescence permitted.

Check existing GitHub source with user version pushes: exact eligible tag/version-file/selected-ref consistency, duplicate idempotency, version-commit-artifact provenance, tested immutable signed artifacts and authenticated metadata-last publication. Main is observed local branch, not release policy. No every-commit deployment or git pull arbitrary execution. Review startup bounded/offline fallback, resumable staged downloads, verify-before-activate, tamper/wrong-platform/downgrade/freeze/trust-key failure, updater bootstrap/key rotation, crash/restart/health/rollback and DB schema/backup compatibility. Match all AC-DESKTOP-01..08 to falsifiable future validation and stage-specific gates.

Independently examine recommended OSS integration responsibilities: mature packager/updater reuse vs unavoidable app lifecycle code, exact pinned sources/LICENSE facts vs owner attribution, security/maintenance and transitive/model redistribution gaps. Do not require full runtime qualification during planning, but identify unsupported design assumptions, unclear future blockers or capability contradictions. Explicitly separate design defects, user product decisions and later package/license/security/runtime qualification gates. No selecting keys/auth/hosting/OS on user's behalf.

Core20 partial generic wire/static checkpoint remains preserved,32 tests NOT_RUN; missing _step/topology transitions HOLD. Do not demand repeating old39/42/14 or native trials to review design. Named preservation17/18/19 PM pass remains a prior checkpoint, not desktop qualification.

## Ownership and later input handling

Write only new .orchestration/reports/REVIEW-ARCH-DESKTOP-001-08.md and paired handoff. Do not edit proposal/impact/PM state. Own review must cite exact input pins and per-criterion coverage, commands, NOT_RUN and next action. If04 later upstream addendum arrives, it is outside this pinned package until PM explicitly integrates; report material newly observed mismatch rather than silently reviewing different bytes. If an input hash drifts, stop dependent acceptance and notify PM, continue unaffected static work.

Reuse suitable existing reviewer support for disjoint static trust/lifecycle/OSS checks if available, high Sol/high; no duplicate owner agents/new app threads. Parent retains independent final judgment. Actual model unverified absent evidence. No tests/build/export/candidate imports/install/downloaded payload execution/native/TLS/DB/model/Docker/CI changes/signing/provisioning/ACL/security/commit/push/deploy. Missing user selections do not authorize defaults. Implementation remains HOLD until independent review and explicit PM adoption/claims. Branch/commit null/null.
