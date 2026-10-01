# Independent observer13 saved build review

Disposition: **PASS_SCOPED_BUILD_EVIDENCE**. No blocking discrepancy found in the saved single-build packet. This is image-creation evidence only, not native qualification or permission to invoke capture.

Authority: `PHASE-3-observer-pins-build-01.md`. Reviewer read saved files and performed stdlib-only JSON/hash comparisons; no Docker queries, build, product/candidate import, tests, collection, native, DB, model, ACL or source modification. Only this new review was written. Requested Mill Sol/high configuration remains unverified.

## Actual outcome

Saved outer-tool-outcome records one approved require_escalated request, initial chunk `dcf732`, completion chunk `c8ce29`, session47453, outer exit0 and prechecked wrapper hash. The build result records one attempt, build exit0 and restricted image-inspect exit0. Before/attempt/result argv agree: frozen tar stdin, unchanged `backend/Dockerfile.test`, `--platform linux/amd64 --pull=false --progress=plain`, tag `qa-backend-ocr-l1:20260926-observer13-3600a69758a3`. No standalone pull, retry, container invocation or native check appears in the reviewed wrapper or saved command evidence. The outer approval record is parent-saved evidence, not a reviewer replay of approval.

Recorded start: `2026-09-26T02:35:43.202402+00:00`; build attempt start: `2026-09-26T02:35:43.339043+00:00`; end: `2026-09-26T02:37:24.880323+00:00`.

Restricted metadata reports linux/amd64 and new immutable reference:

`sha256:932ae646c7e8873083724512859bfa89ce0e3c3c7ee1093c6260788d76d66d51`

This differs from historical a133, dc9828 and56c45 images. Parsed saved inspect stdout exactly matches result Id/RepoDigests/Os/Architecture; inspect stderr is zero bytes. Build output exports the same932ae digest as a **manifest list**, with separate image manifest `8387dc4b4786493badb1baa278783e4ef52f528ed0c28a924c50d09d42596c0a` and config `ffa95d2dd8b3e22874973550c5e225c21e6a5191acf5b5fdc91a29d61f112c9c`. The daemon's reported Id must not be relabeled as the config digest or used to predict later container inspect semantics.

## Base and dependency evidence

Base preinspect exited1 with `No such image: python:3.12.14-slim-trixie`; its stdout is one newline byte, strip-empty, not zero-byte. The unchanged recipe resolver then recorded:

`python:3.12.14-slim-trixie@sha256:f77ac9e44ae96ef2c90b8053ea08c31f8be030f824196b0ae4db6d462c84e51f`

That differs from previous05 `sha256:2f17fc044b579bab302c2e8054d3a686e2cb9a83de48e70534b94cd8ebbe06a9`, as retained in parent assessment. The log marks the resolved FROM stage CACHED. Local image preinspect absence does not establish absence from the builder cache; this is not evidence of a standalone pull. The mutable tag changed resolution, so this build is not asserted base-identical to05. This was permitted by the reviewed unchanged-recipe resolver scope and is recorded, not silently repinned.

The raw build log contains successful `pip install --no-cache-dir --require-hashes -r backend/requirements.lock`, including installed SQLAlchemy2.0.52, psycopg/psycopg-binary3.3.5 and pytest9.1.1. It records project wheel creation/install with `--no-deps --no-build-isolation`, followed by `No broken requirements found.` and successful stage completion. Root-user warnings and pip update notices are retained; no correction or upgrade was performed by this reviewer.

These are actual build-stage install/check observations, not a runtime package inventory, complete filesystem attestation or native compatibility result. `pip check` confirms declared dependency consistency at that stage, not universal lock/base-package parity. Host SQLAlchemy2.0.54/psycopg3.3.6 drift remains a separate unchanged limitation of validation12.

## Independent identity checks

All141 source-before/source-after pairs in build-result equal build-before and the frozen context manifest. Independent current-host readback matches every raw and LF hash; all115 pins match those entries. Frozen tar hash, gate-file hashes, argv and build-log hash were independently compared without mismatch. Parent-final-readback was read and agrees with those results, including unchanged capture10. Source equality inside the resulting image remains **NOT_RUN**.

Frozen input bindings (SHA256):

| Artifact | Hash |
|---|---|
| source-pins.json | 3600a69758a30cd2829c74d5e785538562ddf10d6e06ff5fe23fb923da0e5f40 |
| context.tar | acbf7b143efcd515be96d2f262202d1d247449af34e55e6f4f44d3e8bf0c882a |
| context-manifest.json | b564f4f43a0a176515d734bb852f33217cab304759baf2c7bfcd096b2a5ae91f |
| parent-verification.json | fef6e0cf03b183b97e30b52465edb4af21983ff0e8d91961bea1d33ca732bb06 |
| observer-build-prereview-13.md | c71892ec72ad8d1ca28f528e0b7ec2cc9895498c6c60c5b1e53850b467928595 |
| observer-build-13.py | d1e8a36351d17759e9bcef0b2aed5673b57eba853454ae7b416252159ec7d04b |
| observer-capture-proposed-10.py | 7f77286aa437b977bb1d8d6b99157b28b841b51ec4853071aa7cadf1889b073c |

Saved evidence under `.orchestration/reports/BACKEND-OCR-001-observer-build-evidence-13/`:

| Artifact | SHA256 |
|---|---|
| build-before.json | 89eec91a4442cf4e4a8027541453cbe8b8180f9d2713dffb2f60e8f118f0fa43 |
| build-attempt.json | 6abf4da4b52a3f944d432ec2b0c5d12c98ad665669ed4e28afb95d5c6c0ccab8 |
| build-result.json | 705b9632d2bd95dbcef46584cce3914cf2fe0f6c53774be4f11068aa5e62a333 |
| build.log | d83fe445c453b10f19e194b150b1d5c6fbc16116349e46edabfe0d3a6da536c7 |
| base-inspect-stdout.log | 01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b |
| base-inspect-stderr.log | 909c374f60eb4da23a22bc5c28dc22d0f5c74f58a7be0fdc0186a96d5de140f5 |
| image-inspect-stdout.log | 7e4c20aa92bc02c88953e340297ac094f191a72074217922c73db05c1da9a682 |
| image-inspect-stderr.log | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
| outer-tool-outcome.json | f88b0bb44896bb03032a413deae4b47894faf166fd1dac08deb5175eaebaf16f |
| parent-build-assessment.json | 68a27dbcdd2774be481fd06c5dadbeed836f3506c2882737c7d3e16192c43fb7 |
| parent-final-readback.json | 7543c6c27e0420551a4b882a3b11a0d467d07c1b57145453000a61dab8a4fae6 |

## Remaining gates

No tests were rerun. Image runtime package query, image-internal115-source equality and native containment/capture remain NOT_RUN. This build establishes neither headroom, causal OOM, timing, cleanup nor production admission. PM must separately decide any native invocation. Windows3/historical cleanup2/04/08/allAC/admission gates and prior failure/recovery evidence remain unchanged.
