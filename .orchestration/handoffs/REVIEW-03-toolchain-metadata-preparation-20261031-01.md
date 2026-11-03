# BACKEND-OCR-001 — fixed toolchain metadata source/plan review

2026-10-31 Asia/Seoul. Reviewer08 → PM 01a06f36-8c18-7e01-8783-34f726415b9b.
Root C:/Dev/qa-visual-automation. Requested gpt-6.1-sol/high; actual unverified. Branch/commit null/null.

**ACCEPTED_FIXED_METADATA_COLLECTOR_SOURCE_PLAN_ONLY / mandatory finding 0.** PM may separately decide one exact, bounded metadata invocation below. This review authorizes no current host lookup, source execution test, installation or native/build action. Host/toolchain existence, actual output/privacy behavior and failure/timeout paths remain NOT_RUN/UNKNOWN.

## Fixed identities and review scope

Folder: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-toolchain-metadata-20261031-01/.

| File in folder | bytes | SHA256 |
| --- | ---: | --- |
| collect-fixed-toolchain-metadata.ps1 | 19696 | c0c42921ecfdcbb8d68943abdf7046f251561354cf3333f7c4020dceec644b34 |
| collector-plan.json | 7804 | 5dcb4babfa326c69ca681f1f36c7e975e582495adabd18422b29d003a760409c |
| preparation.md | 5540 | 37363f558d088f606c01677b8ee0450be2177e8e50e45eb128ed7c23c340bc94 |
| submission-manifest.json | 3387 | a5fb139f0fd910eb452cdbc90ed4368f20c59fe1e59597323393eed24182ec1c |

All six plan pins and three submitted artifact pins were independently checked (eight unique files); lengths/SHA256 match, and checked workspace files/ancestors have no reparse points. Current AGENTS remains a628402ec1550d7526e38929342842b93f160e4fa28da77d60d5eaf5e7a17696. New execution-1 and toolchain-metadata-candidate.json are absent. Current board metadata preparation is REVIEW / execution NOT_AUTHORIZED.

Previous finite-capture and native-supply reviews are reused; the new memory pump and privacy paths were inspected substantively. No completed observer or test was reopened. Owner AST/sidecar statements are owner source evidence, not runtime PASS or substitutes for this review. No new reviewer worker was dispatched.

## Metadata and identity boundary

The only proposed child is the fixed C:/Program Files (x86)/Microsoft Visual Studio/Installer/vswhere.exe, with one Start and exact argv `-latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -format json -utf8`. Source absence/denial stops UNKNOWN; there is no alternate path, recursive discovery, installation or retry. Its initial hash is an observation, not a trusted allowlist/signature or authenticity proof. The reviewer did not check this path's actual existence or contents.

Collector lines 169–182 parse bounded strict-UTF8 JSON at depth8, require an array of exactly one object, reject casefold duplicate top-level fields, and validate the product enum/numeric version/complete/launchable fields before using installationPath. Unknown JSON fields are not emitted. Canonical-PrivateRoot/Fixed-ChildPath reject relative/UNC/device/ADS/control/environment/normalization and reserved/trailing-dot-space aliases, enforce fixed relative descendants, and check nonreparse path kinds. These are path checks, not an immutable ancestor namespace lease.

Only the fixed MSVC default TXT (4KiB) and the resulting numeric version's Hostx64/x64 cl.exe and link.exe metadata/hashes (64MiB each) are read; cl/link are not started. The vswhere image limit is16MiB. Open-FileSnapshot/Complete-FileSnapshot hold read/share-read streams, repeat digest/length/creation/write/attributes/FileVersion checks and recheck nonreparse paths. This is consistency checking, not a physical FileID or signer proof. Explicit hash reads are bounded to301998080 bytes in total; FileVersion resource and OS IO are not separately byte-metered.

SDK scope is Registry32 LocalMachine, single fixed SOFTWARE/Microsoft/Microsoft SDKs/Windows/v10.0 key, ProductVersion/InstallationFolder only, including kind checks and rereads. Strings are not environment-expanded. The numeric version and private canonical nonreparse root are checked; no alternate view/key, enumeration, SDK bin/include/lib inspection or compiler execution is added. Missing/unsupported/drifting metadata stops without candidate production or fallback.

## New bounded pump and evidence privacy

- Lines 125–127 create one8192-byte buffer and one outstanding ReadAsync per stream, plus a memory buffer. Pump lines 85–95 access results only after IsCompleted, reject fault/cancellation, append only completed bytes and request at most min8192/remaining. The first request is8192. No request can carry aggregate completed reads beyond65536 under the Stream read contract. At exactly65536 it marks capped and stops without a65537th-byte/EOF probe, conservatively treating an exactly-full stream as UNKNOWN.
- Child wait and pump alternate in at-most25ms finite slices under the one60s clock. The one10s drain clock covers both streams and is not reset per stream. EOF is established only by a completed zero-byte read. A still-pending buffer may contain bytes that are deliberately excluded from the persisted completed-chunk prefix. A complete_body hash requires observed EOF without cap/fault; partial hashes are not labeled whole-body hashes.
- The retained Process/SafeHandle/PID/startUTC check and maximum-one exact-object termination request/5s confirmation reuse the reviewed identity policy. No PID reacquisition, name lookup or tree kill occurs. Missing identity, late/unconfirmed exit, stream cap/fault or timeout stays non-success/UNKNOWN/no-overlap. Pending pipe/tasks remain rooted; synchronous Process/pipe Dispose is not used as exit evidence. Memory capture has no raw-file flush/dispose success claim.
- Raw stdout/stderr and full JSON stay in memory. New-SafeJson is capped at32768 encoded bytes and uses CreateNew. Emitted values are fixed source tokens/relative names, validated enum/numeric metadata, lengths/hashes, process identity and fixed statuses/codes. Private installation roots remain in local variables/snapshots and are replaced in output by ${VS_ROOT}/${SDK_ROOT}; the future receipt cannot reconstruct absolute locations. Fixed relative tool names interpolate only the validated numeric MSVC version.
- All exception catches discard the error record/message; failure_code/stage derive from fixed source strings. No original exception, untrusted body, private root, environment/account/license/key/certificate/connection data flows into the candidate, intent/process/terminal or console writes in the inspected paths. Disk does not receive raw .bin files. Preflight/evidence-write failure uses fixed CLI text and exit1, with no retry/reset authority. This is source inspection, not an exercised privacy test.

## Prospective activation and evidence limits

Exact caller, cwd C:/Dev/qa-visual-automation:

```
C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe -NoLogo -NoProfile -NonInteractive -File C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-toolchain-metadata-20261031-01/collect-fixed-toolchain-metadata.ps1 -PlanSha256 5dcb4babfa326c69ca681f1f36c7e975e582495adabd18422b29d003a760409c
```

PM may separately activate only that single metadata scope, including the reviewed same-object maximum-one termination policy. Recheck frozen pins, fresh outputs and no unresolved overlapping owned execution before starting. A fixed-path absence is not proof of uninstallation. Any missing/denied/unsupported/drifting/capped/nonzero/unconfirmed result stops UNKNOWN with stage/code and no alternate path/runtime/key, repeat, reset or installation.

Candidate production requires normal confirmed child exit0, complete stdout/stderr capture, empty stderr, valid selected metadata and matching post-input hashes. Then the sanitized candidate and terminal/caller result must be reviewed together; a candidate file by itself is not success evidence, especially if final terminal creation fails. Plan/terminal/raw digest records cannot support independent reparsing of omitted JSON, reconstruct private roots or establish what an unrecorded field contained. Keep this evidence limit explicit in any later result acceptance.

The60s/10s/5s limits bound explicit managed waits; filesystem/hash/resource/registry/kernel calls, evidence writes, scheduling, process Start/Kill and runtime shutdown are not a global hard deadline or an OS-wide effect guarantee. The observed executable's future initial hash is not authenticity. No broader capture framework is required for this source/plan scope.

No product compiler/SDK candidate is automatically populated: the accepted native-supply candidate still has compiler/SDK null and UNRESOLVED_NOT_QUALIFIED. The collector emits candidate_auto_update=false and compatibility/signature/ABI/SDK-files UNKNOWN with operational HOLD. Obtaining metadata later would not qualify toolchain compatibility, full closure, publisher trust, namespace or product readiness. Existing grants and historical UNKNOWN/noReset remain intact.

Only reviewer output is this NEW review file. Reviewer performed source/JSON reads and workspace pin/path checks only; actual host existence/attributes/files, Registry/vswhere, collector/source tests, Python/import/pytest/GET/install/native/build/DB/HTTP/ACL/delete/push and product/shared writes: **0 / NOT_RUN**. Review completion is not an activation or a claim that runtime privacy/byte limits/JSON/Registry/timeout behavior passed.
