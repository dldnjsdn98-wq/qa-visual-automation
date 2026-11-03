# BACKEND-OCR-001 /03 — fixed builder derivative intake

Implemented only desktop/bootstrap/build_bootstrap.py and new tests/backend/test_desktop_builder_binding.py. Requested sol/high, actual unverified. Current candidate consumption is supported; product build/readiness remains HOLD.

Builder:36267 bytes/SHA256 10b2a4d0cf0ab62a616a21c028831d152ecfbb20fc7c043ede8a2bb8435357e3.
Test:6516 bytes/SHA256 a6dd425f353f86798ba3047d63ec3dde71278324fed1e15b685eb6676dab65b4.
Original builder e89e825b... is preserved as build_bootstrap-before.py. Historical verification-lock73021aaa..., old candidateec7bc81c..., policy511f76c8..., addon/backend/04 sources and all original crypto results remain unchanged. The previously accepted67-test source was pinned unchanged and was not rerun.

Both prepare and pin_host now use load_build_lock at one fixed NEW report path:
C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-builder-binding-20261031-01/candidate-verification-lock.json
9999 bytes/SHA256 ad3554cbde910d1df56512754f976bf65d2a0786c242b7ff01e1f7ae3fa67450.

The loader checks the hardcoded immutable prior candidate digest, then derives expected bytes by updating only the current builder source pin and intake provenance. Exact canonical comparison rejects candidate tamper, unreviewed status/policy/qualification changes, stale builder bytes and noncanonical candidate bytes. There is no CLI/env lock selector or fallback to history. The builder embeds the PRIOR basis digest, not the current candidate digest; the current candidate includes the builder SHA. This acyclic source consistency rule is not a signing, qualification or execution grant. Prior observation/operation statements inherited from the basis remain historical provenance; actual new test results are recorded separately.

source-binding.json explicitly recalculates native source2/archive source10 pins and dependent candidate hash. Supply fields, null runtime/import closure/toolchain/namespace qualification and UNCONFIGURED real trust policy remain unchanged. Existing closure/native/policy gates reject these unresolved inputs before output. No policy/anchor/custodian selection or build promotion occurred.

## Actual short test

Fixed test-plan.json before execution:7278 bytes/SHA256 8cc00ea274ea38936eae17e6d2585f5124eaf96d3383ce26b775736cca69a5e4.
Exact child: C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_desktop_builder_binding.py --tb=short, cwd C:/Dev/qa-visual-automation.

Actual17 passed/0failed/0skipped in1.95s, attempt1; first sufficient PASS ended this cycle. Session88360 launch ab5c2d/terminal0018ca, wrapperPID32052/childPID48092, both exit0; no unknown session. UTC05:06:18.8356905 -> child05:06:22.6037543 -> post-check05:06:29.0667452 (KST14:06:29). No retry or old67 run.

The suite exercises actual fixed selection/current self-pin, CLI/env override rejection, basis/candidate/source/selector/qualification tamper, no historical fallback, and unresolved closure/native/toolchain/header/policy rejection. It blocks process/network/native libraries and all builder prepare/pin_host/output/collect/native-input/authenticode entrypoints. Tests call only intake/validation boundaries. Existing overlay was reused without installation; selected base RECORD and target297-file snapshot guards passed. Raw byte streams, child environment/PIDs/UTC/exit and post-run input guards are in execution-1/. Parent environment was never changed.

Raw stdout101/SHA256 14355a7dd6c8f5d5baa6e42a7ef094cdc0b5ad6f81bd3501c3d6286a3c4d7434; stderr0/e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855.
result.json:5085 bytes/SHA256 ee55461971fcda1f683c2a5c51d18fc8ac50e59f4a8054ffcf08f3481f7007d9.
Post-check INPUT_AND_TARGET_PINS_UNCHANGED; source12/artifact15 plus raw2 pins independently rechecked.

Readonly Bernoulli context reused for only new loader hash-cycle/path/tamper/UNKNOWN delta:0 major findings, no execution, completed/closed. This does not replace independent08 review.

NOT_RUN: actual prepare/build/compiler, host signing/Authenticode/native/runtime, full supply/import/toolchain/namespace qualification. Download/install/DB/ACL/delete/shared-state changes0. Remaining native support and policy/supply UNKNOWNs stay HOLD; no invented hashes or promoted fixture trust.

Next: PM routes this source+actual17-test delta once to08. After bounded result/source adoption, connect the next existing implementation without repeating this completed test or old crypto cycle.

