# PM01 desktop planning disposition

2026-09-29. Independent report65c8cae883be436354d70ba6a42fd32dc7ec6d7a632024da1c3d70409b9a5050 and handoff4a6ddd52ce1f8ab704ca0c757bd60709f6e27e48f3265b3d3fa0b38901da5b95 matched saved bytes. ACCEPTED applies to exact proposal426d540c and seven pinned inputs in REVIEW-ARCH-DESKTOP-001-01 only. Later04 addendum excluded. No blocking planning contradiction remains; concrete future contracts/qualifications are still required.

ARCH-DESKTOP-001 and REVIEW-ARCH-DESKTOP-001 planning tasks DONE/ACCEPTED. Four impact tasks DONE for incorporated planning deliverables only, not product compatibility proof. All desktop AC01-08 and P3 AC01-04 NOT_RUN. No technology/topology/user choice adopted or source/runtime activated. Prior phases/accepted harness and core20 partial checkpoint preserved.

## Product decisions to resolve

1. Initial users and data authority: recommend one operator per PC with local PostgreSQL/API/OCR for offline use; if multiple PCs must share projects/results, authenticated remote service is a materially different plan. No SQLite replacement or hybrid writable replication default.
2. Initial supported platform/CPU and offline expectation: recommend Windows-first validation on confirmed user target, preserve Linux OCR qualification contract. Architecture/CPU are not inferred. Browser-free embedded UI recommendation Electron/static React is conditional on export and package compatibility; no dependency adoption yet.
3. Release action: user already chooses existing GitHub project and pushing each new version. Clarify whether pushing a version-file change alone should request release or explicit matching version tag is acceptable. Reviewed recommendation desktop/release.json + desktop-vX.Y.Z tag is still unselected. Observed main is not release-branch approval. CI qualification/signatures remain required under either route.
4. Distribution visibility/hosting and signing custody are later pre-release decisions; do not create keys/grants/CI settings now. Existing GitHub Releases is a candidate, remote status unverified.

Ask only material user choices with rationale/recommendation; role messages need no further permission. After selections, PM explicitly adopts a bounded scope and separately claims smallest concrete contracts/spikes. Installer slot/health rollback capability and bypass-proof TUF exact-asset flow are go/no-go conditions; no assumption electron-updater implements full lifecycle. IPC/auth/token/lock/durable journal, prolonged staging eligibility, DB backup/restore, package/model license/SBOM/advisories, clean-machine and bothOS resource qualification remain future gates.

Current checks: named final review hashes MATCH, review disposition/coverage and decisions read, PM YAML parsed. No product tests/build/install/export/runtime/DB/Docker/security/signing/CI/commit/push/deploy. No repeated39/42/14. Branch/commit null/null.
