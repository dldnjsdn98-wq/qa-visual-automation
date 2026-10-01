# Observer13 independent exact prebuild review

Disposition: **PASS_EXACT_BUILD_INPUTS**.

Authority: `.orchestration/handoffs/PHASE-3-observer-pins-build-01.md`, read fully. This disposition applies only to the exact frozen inputs and wrapper below and the authorized single conditional diagnostic image build through ordinary approval boundaries. No build has been performed by this reviewer. No product/candidate imports, tests, collection, Docker, native, DB, model, ACL or source operations were performed. Review used file reads, hashes and a stdlib-only in-memory archive/AST inspection; no packet script was invoked. Requested Mill Sol/high configuration is not independently attested.

## Frozen identities

All paths are under `.orchestration/reports/`; input basenames below are in `BACKEND-OCR-001-observer-build-inputs-13/`.

| Artifact | SHA256 |
|---|---|
| source-pins.json | 3600a69758a30cd2829c74d5e785538562ddf10d6e06ff5fe23fb923da0e5f40 |
| context.tar | acbf7b143efcd515be96d2f262202d1d247449af34e55e6f4f44d3e8bf0c882a |
| context-manifest.json | b564f4f43a0a176515d734bb852f33217cab304759baf2c7bfcd096b2a5ae91f |
| preparation.md | 8b40a322ccf2342b57ff45a61801f1742136ce372c0b338fc4c3375ab0976664 |
| parent-verification.json | fef6e0cf03b183b97e30b52465edb4af21983ff0e8d91961bea1d33ca732bb06 |
| BACKEND-OCR-001-observer-build-13.py | d1e8a36351d17759e9bcef0b2aed5673b57eba853454ae7b416252159ec7d04b |
| BACKEND-OCR-001-observer-capture-proposed-10.py | 7f77286aa437b977bb1d8d6b99157b28b841b51ec4853071aa7cadf1889b073c |

The parent JSON was read and its hash verified; its status is `PASS_PARENT_EXACT_INPUTS`. Capture10 and its predicates are unchanged. Its historical unapplied annotation does not negate the separately recorded applied11 and host-validation12 evidence, and does not authorize capture execution.

## Closure, compatibility and exclusions

Independent archive inspection without extraction found exactly141 unique regular members in manifest order. Every member's bytes equal the current host file, with matching size, raw SHA256 and CRLF-to-LF SHA256. All115 schema1 source pins equal their manifest entries and satisfy the unchanged capture path/hash restrictions and the128 cap. No source normalization was performed.

Pins cover77 backend files,28 worker files,3 selected backend test/fixture files,6 runtime fixture files and pyproject.toml. This includes the four applied files, production containment, package initializers, worker schemas/profiles/locks, conftest and the runtime fixture manifest/images. All capture-required paths and all four hardcoded LF identities match. The selected containment test imports containment and the lightweight environment helper; their relevant local source closure is included. The frozen single-node capture retains `--noconftest`; unrelated backend tests need not be source pins. This is a complete relevant closure within the cap, not a claim of mathematically minimal membership.

The141-member context equals the prior139-member COPY context plus the environment helper and focused test. Recipe COPY scopes are backend, worker, tests/backend and tests/ocr/fixtures/runtime, with root pyproject.toml and alembic.ini; the recipe and .dockerignore are included. All26 context-only members are .dockerignore, alembic.ini and unrelated backend test/vector files. They remain fully hashed context inputs without relaxing capture predicates. Although setuptools permits agent packages, the unchanged recipe does not copy agent and the selected node does not depend on it; this review does not expand recipe scope.

Every manifest name and all23 explicit exclusions were inspected:20 `__pycache__` directories and3 `.gitkeep` placeholders. Those excluded contents were not read or traversed by this reviewer. Parent verification records an independent walk of all four COPY scopes plus the three root inputs; Boole's frozen preparation records the same membership and exclusions with fail-closed unknown-input/link handling. No environment/credential/private-key/model-weight/cache/orchestration paths are present in the allowlisted archive. Backend ORM models and worker JSON profiles/schemas are legitimate source resources. This is scoped path/provenance review, not a universal content-secret scanner claim.

Independent comparisons establish Dockerfile.test, requirements.lock and pyproject unchanged against05. Parent verification additionally confirms alembic.ini and .dockerignore unchanged. The immutable recipe uses hash-checked dependency installation and its existing package installation/pip-check commands. No host dependency repair or recipe change is proposed.

## Wrapper and build boundary

The wrapper checks supplied pins/context/review/parent hashes, the independent disposition and parent status, and capture10 identity before Docker dispatch. It validates current context and pins, archive hash, exact ordered membership and member bytes. Exclusive creation of the evidence directory prevents reuse of a completed attempt directory. The exact reviewed wrapper hash must remain part of the parent invocation gate; the wrapper records its identity but does not self-enforce this hash.

The only dispatches are restricted base image metadata inspection, one build, and restricted resulting image metadata inspection. The build uses frozen tar stdin, unchanged `backend/Dockerfile.test`, a pins-derived unique tag, `--platform linux/amd64 --pull=false --progress=plain`. There is no standalone pull, container invocation or retry. Each inspect formats only Id, RepoDigests, Os and Architecture; Config.Env is not dumped. Resulting identity must be a full sha256, linux/amd64 and distinct from the three historical images, including a133.

The base-inspect missing-image allowance uses a `No such image` stderr substring. It is not strict proof of local base absence, but it is not used as cleanup or identity proof and only permits the independently authorized unchanged recipe resolver. This is not a blocker for this gate. Saved raw base status/output and actual FROM lines must be assessed separately afterward. `--pull=false` does not guarantee offline resolution when the base is unavailable, nor does the mutable base tag guarantee reproducibility.

The wrapper records interpreter/Docker binary identities, command argv, attempt start, combined raw build log/hash, available actual FROM lines, restricted image metadata and host before/after identities. Nonzero build/inspect or source drift yields failure without retry. Parent must preserve the outer invocation status/logs as required by the activation. Subprocesses have no timeout and evidence JSON is exclusive-write but not fsynced; an interruption must remain unresolved evidence, never be interpreted as success or authorize a second build. No general crash-recovery guarantee is claimed.

## Remaining result gates

This is static readiness only. Build result, immutable image ID, actual FROM resolution, install/check output, outer status and final source stability remain to be reviewed from the one saved attempt. A failure, denial or drift stops that lane. Existing host dependency drift is not silently corrected. Build logs and metadata may support only limited dependency-parity conclusions; image execution to investigate is not authorized here.

Image-internal source equality remains NOT_RUN until a separately authorized capture. No native headroom, causal OOM, timing or production-admission success is established. Windows3/historical cleanup2/04/08/allAC/admission gates and historical failure/recovery evidence remain unchanged. No blocking exact-input discrepancy was found.
