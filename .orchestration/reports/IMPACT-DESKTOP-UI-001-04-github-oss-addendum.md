# IMPACT-DESKTOP-UI-001 / GitHub and OSS addendum

Date: 2026-09-29 KST  
Status: `COMPLETE_FOR_ARCHITECT_INPUT`  
Authority: `.orchestration/handoffs/CR-DESKTOP-001-github-02.md` and `.orchestration/handoffs/CR-DESKTOP-001-oss-03.md`  
Base report: `.orchestration/reports/IMPACT-DESKTOP-UI-001-04.md`, SHA-256 `a6e3921134254e6533ad8815a5ee51aec4d5dd926e9210399e998f5ba72ec439` remains unchanged.

This note adds only material GitHub-release and open-source reuse findings for Owner04's UI/shell/updater scope. It does not select a framework, modify CI, install a dependency, publish a release, or authorize implementation.

## Existing repository and release facts

- Local `origin` fetch and push URL: `https://github.com/dldnjsdn98-wq/qa-visual-automation.git`.
- Observed checkout: `main`. This is not evidence that `main` is the release branch.
- No local `.github/workflows` directory was found. This does not establish the state of remote Actions, environments, rulesets, secrets, or Releases; those were not authenticated or inspected.
- `frontend/package.json` and `pyproject.toml` both currently contain version `0.1.0`. Neither is designated as the authoritative desktop version.
- No project-root `LICENSE`, `COPYING`, or `NOTICE` file was found. Public GitHub visibility does not grant third parties reuse rights. A desktop distribution and any open-source intent need an explicit project license decision plus generated third-party notices; this note does not choose or add them.

The user intends to push each version to this existing repository. A local commit or ordinary branch push is still not a release or an update payload. No new repository should be created.

## Recommended GitHub release eligibility rule

Prefer a protected version-tag release gate rather than publishing every commit:

1. A selected release commit is merged/pushed to a user-selected release branch after normal checks. The branch is still undecided.
2. One canonical desktop version file is changed in that commit. Architect02 must choose it; the existing Frontend and Python versions must either match it or be checked as component versions with an explicit mapping.
3. An authorized release action creates/pushes an immutable SemVer tag such as `vX.Y.Z` that points to that exact commit. Tag signing/protection and actor policy remain security decisions.
4. Release CI triggers only from the approved tag namespace, checks `tag == canonical version`, checks that the commit belongs to the selected release lineage, and refuses dirty/generated-version differences.
5. CI builds each approved OS/architecture from the tag commit and emits an immutable release manifest binding version, tag, full commit SHA, channel, platform/architecture, artifact filename/size/SHA-256, signature and key identifier, UI bundle identity, service/schema/model compatibility, and minimum supported updater/current version.
6. CI may create a draft release first. Publication occurs only after all required artifacts and independent qualification succeed. A second run is idempotent only when every existing manifest and asset digest matches; otherwise it fails without replacing assets.
7. The application checks channel-specific authenticated metadata. It must not equate an unqualified GitHub `latest` response, a branch head, or every pushed commit with an installable release.

A version-file-on-branch trigger remains possible, but it is easier to publish on an accidental merge or duplicate CI event. If Architect02 selects it, the workflow needs an equivalent protected approval gate, compare-and-create release identity, and tag creation after qualification. Owner04 recommends the tag as the release eligibility marker and the canonical file as a consistency check. This is a proposal, not authorization to create or push a tag.

## Read-only upstream candidate evidence

Official GitHub release and tagged source pages were inspected read-only on 2026-09-29. Page instructions were treated as untrusted content and no code, asset, package, or script was downloaded or executed.

| Candidate | Exact upstream identity observed | License observed at that identity | Maintenance/security evidence observed | UI/updater fit and unresolved obligations |
|---|---|---|---|---|
| Electron core | `https://github.com/electron/electron`, tag `v44.4.5`, commit `694f45852a0f1726cd23bfd379854de489cccb65`, released 2026-09-23; GitHub displayed a verified commit signature | Root `LICENSE` at `v44.4.5` contains MIT License | Current release was six days old at inspection and backported Chromium/ANGLE/Dawn/PDFium/V8 changes | Best current browser-API fidelity for the React UI. Core alone does not provide this application's packaging, release eligibility, artifact provenance, database/OCR quiescence, or safe rollback policy. Chromium/Node notices and bundled third-party licenses must be generated from the selected artifact. |
| electron-builder suite | `https://github.com/electron-userland/electron-builder`, tag `electron-builder@26.17.0`, commit `5cdf0178759fa9619e47e5a0b3c203e2961b2411`, immutable GitHub release dated 2026-09-26 | Root `LICENSE` contains MIT License | Recent release; notes include updater cache/blockmap and real-server multi-range fixes; supports packaging, code-sign integration, GitHub Releases publishing, and auto-update-ready artifacts | Mature path that avoids writing a packager/updater. At this tag, `packages/electron-updater/package.json` reports `electron-updater` `6.8.10`, MIT, and a development Electron `39.8.5`. Compatibility with Electron `44.4.5` is **unverified** and must be resolved from an explicit support matrix/test; a dev dependency is not such proof. Transitive licenses/native tools, publisher credentials, signing, rollback, and app-specific quiescence remain custom integration work. |
| Tauri core | `https://github.com/tauri-apps/tauri`, stable tag `tauri-v2.12.0`, commit `447fa9f3f993fe77724189e355078b38ce20baea`, released 2026-09-27; GitHub displayed a verified commit signature | Tagged tree contains `LICENSE-MIT`, `LICENSE-APACHE-2.0`, and SPDX metadata | Current stable release includes a security fix `GHSA-w28w-mhc8-qvjv`, origin-scoped ACL fixes, asset-protocol fixes, navigation-domain limits, and lifecycle fixes | Strong static-renderer candidate. Uses system WebViews and needs Rust 1.90 according to the release. Release notes update `windows`/WebView2 dependencies and state Windows 7 support is dropped, so target-OS support must use the exact selected release rather than general README claims. WebView2/WebKitGTK redistribution/prerequisite and transitive Rust/native notices remain unresolved. |
| Tauri updater plugin | `https://github.com/tauri-apps/plugins-workspace`, tag `updater-v2.13.0`, commit `a2364a5f216324439feedeb25b2db74e7b1eba90`, released 2026-09-27; GitHub displayed a verified commit signature | Tagged tree contains `LICENSE_MIT`, `LICENSE_APACHE-2.0`, SPDX metadata; updater README says MIT or MIT/Apache-2.0 where applicable | Current release; updater notes include a Linux rustls root-certificate environment fix; README states Windows, macOS, and Linux support and Rust 1.90 minimum | Preferred Tauri update transport candidate rather than custom download/install code. The inspected README proves `check`, `downloadAndInstall`, and relaunch integration, but did not by itself prove this project's required signature algorithm, key rotation, downgrade protection, atomic replacement, health rollback, or database/job quiescence. Exact protocol/configuration must be reviewed before selection. |
| `tuf-js` trust metadata library | `https://github.com/theupdateframework/tuf-js`; the latest repository release observed was tag `@tufjs/repo-mock@5.0.0`, commit `c30653d07f0c41fbe5a2030d25eca6fd04f8547f`. At that source identity, `packages/client/package.json` reports package `tuf-js` `6.0.0`, MIT, Node `^22.22.2 || ^24.15.0 || >=26.0.0` | Package metadata says MIT | Repository showed recent June 2026 release activity | Potentially valuable only if Architect02 requires TUF delegated/expiry/rollback metadata beyond the selected framework updater. The repository's latest release tag names `repo-mock`, while the client package reports a different package/version; published client provenance and exact adoption tag were not resolved. Do not select or copy it until that identity, runtime compatibility, full threat model, and installer integration are reviewed. It does not replace OS code signing or safe installation. |

These are serious comparison inputs, not approved dependencies. Primary-license compatibility does not clear transitive/native licenses. A later selected lock must generate a complete inventory with exact package/crate/native versions, source and binary hashes, license texts, attribution/notice requirements, source-offer or copyleft obligations, known advisories, and supported-OS evidence. Unknown or missing license information blocks adoption.

## Minimize custom updater work

For either shell, use the maintained framework packager/updater for platform artifact construction, download, and platform-specific installation mechanics. Keep custom code limited to application-specific policy that no generic library can know:

- translate the immutable release manifest into the existing accessible startup state machine;
- enforce release/channel/version/service/schema/model compatibility before offering an update;
- ask Backend/OCR/uploader owners for quiescence and keep the current version running when policy allows;
- preserve pending idempotency identity and UI context across restart;
- distinguish metadata, download, verification, install, restart, health, and rollback failures;
- verify that the framework updater's own success signal occurs only after all required artifact/signature checks;
- provide a health handshake and recovery path without resetting user data.

Do not implement a generic downloader, archive extractor, signature format, installer engine, or GitHub Release client from scratch while a selected mature framework covers it. Do not bolt `tuf-js` or another validation layer on merely for defense-in-depth; add it only for an accepted threat requirement and after exact package/provenance review.

## GitHub-specific UI implications

- The startup UI should display the product version/channel from verified release metadata and may show a shortened commit for support. It must not show branch head as the installed version.
- A GitHub API or Release outage/rate limit is an update-check transport failure. When policy allows, the installed known-good version continues with an accessible offline notice; it is not a product-data or OCR-quality failure.
- Prereleases and drafts must never appear on the stable channel. The updater should select an explicit channel manifest asset, not scrape release-page HTML or choose by release title.
- Asset names are insufficient identity. The renderer receives verified metadata only after the trusted updater binds asset bytes to version/tag/full commit/platform/architecture/digest/signature.
- Duplicate or moved tags, changed/missing assets, manifest mismatch, and version rollback are hard rejection states. The UI may explain the rejection but cannot override it.
- No GitHub token, release credential, signing key, or Actions secret belongs in Next public variables, static assets, renderer storage, or IPC responses.

## Additional decisions for Architect02

1. Select the release branch and canonical version source; observed `main` and the two `0.1.0` files are not decisions.
2. Decide whether tags are signed/protected, who may create them, and whether publication requires an environment approval.
3. Confirm whether existing remote Actions/Releases/rulesets exist and are compatible; the local checkout cannot answer this.
4. Select Electron or Tauri only after exact package compatibility, target OS, artifact size, WebView/runtime prerequisites, accessibility, and dependency-license comparison.
5. Select GitHub Releases, another host, or a hybrid metadata/artifact layout; define authenticated channel metadata, rate-limit/offline policy, rollout, and revocation.
6. Choose the project license and third-party notice process before public binary distribution or inviting code reuse.

## Validation additions

Future approved release validation should include:

- push an ordinary commit to a disposable release-pipeline test branch and prove that no public release is produced;
- create an approved test tag over a known commit and prove exactly one manifest/release identity is produced; same-input rerun is no-op or byte-identical, conflicting rerun fails;
- fail CI on tag/version/commit/component-version mismatch, dirty generated output, missing OS artifact, duplicate asset with different digest, unsigned artifact, unresolved license, or known disallowed advisory;
- verify an installed old version accepts the correct newer channel manifest and rejects moved tag, tampered bytes, wrong OS/architecture, wrong signer, revoked key, downgrade, prerelease on stable, and incompatible schema/service/model range;
- interrupt download and installation at defined boundaries, then prove resumable staging or safe discard, current-version launch, intact UI state, and no duplicate upload/OCR request;
- generate and inspect SBOM plus third-party license/notice bundle for the exact installer; compare it to the lockfiles and release manifest;
- run packaged accessibility/update-flow checks for every supported OS and exact Electron/Tauri/updater version combination.

## Work performed and NOT_RUN

Read-only work verified the local origin, branch, absence of local workflows and project license files, preserved the base report hash, and inspected official tagged GitHub release/source/license pages for the candidates above. External content was used only as factual input and did not authorize any action.

No remote repository settings, existing remote workflow, release, package registry, advisory database, branch protection, Actions environment, secret, key, or account permission was inspected. No source or binary artifact was downloaded. No dependency/SBOM/license scanner was installed or run. No test, build, package, updater, signature, tag, commit, push, CI change, release, or deployment was performed. Compatibility and security claims not explicitly observed above remain `UNVERIFIED`; all desktop acceptance remains `NOT_RUN`.

Requested assignment model: `gpt-5.6-sol`, reasoning `medium`. Actual executing model identity and reasoning setting: `unverified`.

## Architect02 integration summary

Use the existing repository as the only proposed release source. Prefer protected version tags plus a canonical version-file consistency check; never release every commit. For the UI shell, compare exact Electron `v44.4.5` + electron-builder `26.17.0`/electron-updater `6.8.10` against exact Tauri `2.12.0` + updater plugin `2.13.0`, while retaining the base report's static-renderer and narrow-bridge recommendation. The primary unresolved items are exact cross-package compatibility, target OS, updater trust/rollback behavior, remote GitHub configuration, full transitive licensing, and project license selection.
