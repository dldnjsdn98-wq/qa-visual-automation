# Observer13 build evidence packaging

21 artifacts: 6 inputs, 11 saved build evidence files, wrapper plus 2 reviews, and explicit immutable capture10 reference. Direct files only; parent-verification and parent-final-readback included.

Final review SHA-256: 7e48d887d35f8cb38fc3e451069b7fd3a0cb1a5de4ddb27289f09d7a93c83a4c. Disposition: PASS_SCOPED_BUILD_EVIDENCE. All 18 hash bindings in its tables matched. Original five frozen inputs unchanged. Membership and bytes rechecked before writing; no missing expected files or packaging discrepancies.

Saved review reports one build, outer/build/inspect exit0, linux/amd64, image Id sha256:932ae646c7e8873083724512859bfa89ce0e3c3c7ee1093c6260788d76d66d51 and 141 before/after source pairs unchanged. These are saved evidence observations, not operations repeated here. Reported Id corresponds to exported manifest list, not config digest. Base preinspect missing is distinct from actual FROM sha256:f77ac9e44ae96ef2c90b8053ea08c31f8be030f824196b0ae4db6d462c84e51f, which differs from05.

Package JSON SHA-256: aec9d4929702762da1a204a8eef5fad5a86cbf274aa6d20bcdfc704f28fd3c48

| Path (workspace relative) | Bytes | SHA-256 |
|---|---:|---|
| .orchestration/reports/BACKEND-OCR-001-observer-build-13.py | 7664 | d1e8a36351d17759e9bcef0b2aed5673b57eba853454ae7b416252159ec7d04b |
| .orchestration/reports/BACKEND-OCR-001-observer-build-evidence-13/base-inspect-stderr.log | 70 | 909c374f60eb4da23a22bc5c28dc22d0f5c74f58a7be0fdc0186a96d5de140f5 |
| .orchestration/reports/BACKEND-OCR-001-observer-build-evidence-13/base-inspect-stdout.log | 1 | 01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b |
| .orchestration/reports/BACKEND-OCR-001-observer-build-evidence-13/build-attempt.json | 369 | 6abf4da4b52a3f944d432ec2b0c5d12c98ad665669ed4e28afb95d5c6c0ccab8 |
| .orchestration/reports/BACKEND-OCR-001-observer-build-evidence-13/build-before.json | 33378 | 89eec91a4442cf4e4a8027541453cbe8b8180f9d2713dffb2f60e8f118f0fa43 |
| .orchestration/reports/BACKEND-OCR-001-observer-build-evidence-13/build-result.json | 66288 | 705b9632d2bd95dbcef46584cce3914cf2fe0f6c53774be4f11068aa5e62a333 |
| .orchestration/reports/BACKEND-OCR-001-observer-build-evidence-13/build.log | 46635 | d83fe445c453b10f19e194b150b1d5c6fbc16116349e46edabfe0d3a6da536c7 |
| .orchestration/reports/BACKEND-OCR-001-observer-build-evidence-13/image-inspect-stderr.log | 0 | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
| .orchestration/reports/BACKEND-OCR-001-observer-build-evidence-13/image-inspect-stdout.log | 184 | 7e4c20aa92bc02c88953e340297ac094f191a72074217922c73db05c1da9a682 |
| .orchestration/reports/BACKEND-OCR-001-observer-build-evidence-13/outer-tool-outcome.json | 1135 | f88b0bb44896bb03032a413deae4b47894faf166fd1dac08deb5175eaebaf16f |
| .orchestration/reports/BACKEND-OCR-001-observer-build-evidence-13/parent-build-assessment.json | 3177 | 68a27dbcdd2774be481fd06c5dadbeed836f3506c2882737c7d3e16192c43fb7 |
| .orchestration/reports/BACKEND-OCR-001-observer-build-evidence-13/parent-final-readback.json | 596 | 7543c6c27e0420551a4b882a3b11a0d467d07c1b57145453000a61dab8a4fae6 |
| .orchestration/reports/BACKEND-OCR-001-observer-build-inputs-13/context-manifest.json | 40271 | b564f4f43a0a176515d734bb852f33217cab304759baf2c7bfcd096b2a5ae91f |
| .orchestration/reports/BACKEND-OCR-001-observer-build-inputs-13/context.tar | 1658880 | acbf7b143efcd515be96d2f262202d1d247449af34e55e6f4f44d3e8bf0c882a |
| .orchestration/reports/BACKEND-OCR-001-observer-build-inputs-13/parent-verification.json | 870 | fef6e0cf03b183b97e30b52465edb4af21983ff0e8d91961bea1d33ca732bb06 |
| .orchestration/reports/BACKEND-OCR-001-observer-build-inputs-13/preparation.md | 2905 | 8b40a322ccf2342b57ff45a61801f1742136ce372c0b338fc4c3375ab0976664 |
| .orchestration/reports/BACKEND-OCR-001-observer-build-inputs-13/prepare.py | 13335 | ad9d998abf480cbd7e0d2f89c1d0e74ab4b3fa5adf9e7f8356b60899e48700ee |
| .orchestration/reports/BACKEND-OCR-001-observer-build-inputs-13/source-pins.json | 25731 | 3600a69758a30cd2829c74d5e785538562ddf10d6e06ff5fe23fb923da0e5f40 |
| .orchestration/reports/BACKEND-OCR-001-observer-build-prereview-13.md | 7660 | c71892ec72ad8d1ca28f528e0b7ec2cc9895498c6c60c5b1e53850b467928595 |
| .orchestration/reports/BACKEND-OCR-001-observer-build-review-13.md | 6541 | 7e48d887d35f8cb38fc3e451069b7fd3a0cb1a5de4ddb27289f09d7a93c83a4c |
| .orchestration/reports/BACKEND-OCR-001-observer-capture-proposed-10.py | 17522 | 7f77286aa437b977bb1d8d6b99157b28b841b51ec4853071aa7cadf1889b073c |

Packaging only; no product source readback or Docker/build/test/native/product import/ACL operations.

Saved final review disposition PASS_SCOPED_BUILD_EVIDENCE applies only to image creation evidence.

Image-internal source equality, runtime package inventory and native qualification remain NOT_RUN; no gate or execution approval inferred.

Actual model configuration unverified.

Parent final report, handoff, final manifest, own outputs and all unlisted paths excluded; no recursive directory scans.
