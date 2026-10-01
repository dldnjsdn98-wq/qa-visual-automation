# Backend03 observer refactor proposal packet09

Status: STATIC_CANDIDATE_HOLD / UNAPPLIED_PROPOSALS / PRODUCT_WRITE_HOLD / ALL_RUNTIME_VALIDATION_NOT_RUN.
2026-09-26 KST. BACKEND-OCR-001 / P3-RUNTIME-001. This packet completes proposal and static-review work only. It does not activate application, focused execution, build, native capture or admission.

## Actual source disposition and write chronology

Fermat attempted exactly one ordinary .NET File.Open(CreateNew, Write) for backend/app/workers/ocr_child_environment.py. It failed with filesystem AccessDenied, PowerShell exit1; the exact command/error is preserved in observer-environment-09.md. The subsequent runner write was NOT_REACHED. No retry, alternate writer, permission probe, escalation or rollback occurred. This was not an automatic approval-review rejection. Galileo made zero product attempts.

Descartes successfully created tests/backend/test_ocr_child_environment.py once using apply_patch before the hold reached that lane. Its actual 3907-byte draft remains raw SHA256 66ee202f0843064138f87456d54002062ad6fa752d4e9e755c1d603a00dcc85b. No later product edit or rollback occurred. Initial readback01 observed absence earlier; readback02 records the later success. Both are preserved as chronological observations. The final test proposal is a modification of this existing draft, not a new absent file.

Current helper remains ABSENT. Actual runner raw115cbbf2d685f4d637b2f4a352cb0ba67e064058583b460b48218bf580622a82 and containment-test rawe72c2fb79a9bc3b0c0e08f155b5c78f16173d8e02ecc9f8349f2ecab3674af45 remain baseline. Production containment raw9a47c3348980b4f5d25afafce5407ed067cd974caff2b60b87d2dc5f8228dbd9 is unchanged. Final read/hash check matched all116 baseline entries.

Latest PM ACL correction supersedes any implication in earlier source-attempt-ledger-01.json that project-wide inheritance was effective: PM reports root-only icacls grant exit0/current root ACE verified; recursive grant completion unknown (session52017 absent, no observed icacls process), AccessDenied log and no completion summary, with target-account ACE not observed at backend/app/workers or tests/backend. Recursive backup has30fail and is incomplete. These are PM-attributed facts, not parent security operations or permission verification. Overall write resolution is NOT established; product-write HOLD remains. No new ACL operations/probes/repeated denied writes occurred.

## Exact prospective change scope

The five claimed paths are runner ocr.py, new ocr_child_environment.py, test_ocr_containment.py, existing draft test_ocr_child_environment.py, and new immutable reports/BACKEND-OCR-001-linux-headroom-candidate-03.py. Production containment, fixtures, locks, Docker recipes, contract and profiles remain untouched.

Environment extraction moves the exact function bytes into an os-only module and imports/re-exports the same API. Proposed runner rawb2fed1ebec25069821e3ddcd3f7c7368375dbf810575c232dad005b55a4fd314 / LF3eecadf757f4ad945f67ff02c7f4347efda342e491ed85250780010d7d55d9f1; helper raw4329d761e0885c40635abe4eba7c1f99114b7dd5ccfc6bb2a52492cad4d757eb / LF06f2ca8428fca1740d77b3b9dd7515eeecbf28d9760cc87b3688f6501fd23c0d. Mixed endings are intentional: original runner320CRLF+58loneLF, proposed308CRLF+58loneLF, helper14CRLF. Exact retained raw bytes and moved function bytes were checked; no whole-file normalization is proposed. Both earlier proposed09 alias files are preserved and inventoried.

Diagnostics proposal test raw73cb1432d9e23f2381474c9059b68e0149be35d9544b62b478e830134705b5ac / LF2c7a9c03b8b282b6e38ecad95be33deb0ec3d913c979ae43d701c789c0a9c9cb adds bounded sequential observer-only and baseline-ready snapshots before timing, explicit missing/error types, capped persistence, then authoritative final current/headroom after persistence. Charge/RSS observations are non-atomic and overlapping; do not sum or infer08 component attribution. Fixed512/320/224MiB,64..160MiB,strict250ms, child/oracle/timed region and existing finally/sole cleanup owner remain unchanged.

New capture candidate03 raw8ce72f4e3202d3f01ee3438615cedfcd7b8ce7323c4c69ec9bcc457e32728ed9 derives candidate07, adds --noconftest once and prospective source identities/required helper paths. Existing host/audit/source verification/publish/main lifecycle AST is preserved. It is not an executable source manifest or new image; old image cannot represent these proposals.

Focused test proposal raw4734956ec3e96339c4dc4e0d80d346891e61b738029a99ed5af0e3ca77fc056a and exact draft-to-proposal diff2ac1ab5de8ea4ebd89645fd09103552a13938d4bb8792fc728068c9c7614a72b are unapplied. Authored counts only:8 environment +12 diagnostic expanded cases, separate re-export1. These are not collected or passing tests. Future fixtures target applied modules; no copied proposal execution is permitted.

## Actual validation and limitations

Completed parent checks: static exact function text/AST and retained runner equivalence; mixed-ending raw preservation; unchanged containment/test functions, child/constants/oracle, exact timed region and finally tail; prospective capture hashes/lifecycle/--noconftest; final116-file baseline hash readback; focused candidate AST parse and normalized-text reconstruction from its unified diff against actual draft66ee. The latter is an in-memory textual check, not patch application or runtime execution. Evidence is preserved in parent-prospective-static-01.json, mixed-endings-static-01.json and final-proposal-static-02.json. The final check ran the approved interpreter with -I -S and only stdlib ast/hashlib/json/re/pathlib; exit0. Earlier check scopes/outputs remain in their own records.

ALL pytest, collection, application/proposal imports, focused environment/diagnostic/re-export execution, existing12 oracle rerun and exact shortpeak collection: NOT_RUN. Actual helper is absent and integration remains on hold. Native/Docker/build/DB/model operations were not executed. Existing fixture/import boundary assessment is static only. No tests are reported passing in09.

Interpreter metadata: approved .pytest_cache/agent-clean-win/Scripts/python.exe CPython3.12.14 AMD64 optimize0; executable SHA2560b471133e110cfb53a061cad528ce8e517d7b9ac41a0a396c39ad795a487fc14; pytest9.1.1. Installed SQLAlchemy2.0.54 vs lock2.0.52 and psycopg3.3.6 vs lock3.3.5 limit runtime parity claims; metadata was read without product import. No dependency edits.

## Review and gates

Mill independent review09 disposition: STATIC_CANDIDATE_HOLD, SHA256 f0eba2df807a9084d0e60e228e361b92bb8b9f8aa7dd83fcb0e927827e7fddfa. Blocking finding: final authoritative memory.current read/int conversion can raise before memory_current_before_gate/headroom_before_gate are inserted into facts. Cleanup is protected, but final missing values/error are not explicit. Required correction: initialize both to None, record exception type only and re-raise, preserving the closed gate and sole cleanup; add synthetic final-read failure coverage. This final packet preserves the exact reviewed freeze and reports the unresolved defect; it is not candidate approval. Revised proposals and dependent immutable capture pins require a new freeze and independent reconsideration before any application decision.

Reviewer also identifies positive/mixed snapshot parsing coverage as a nonblocking follow-up; no parser coverage is claimed. It should be added before asserting successful field parsing/conversion coverage. Independent static review finds no additional environment/oracle/timing blocker; those conclusions do not constitute runtime PASS.

Boole packaging audit inventories27 frozen input artifacts, includes duplicate aliases and final-static02, with audit JSON SHA256 e49734c835e8cc414f9a3c6d5f4b40160a3cac8749cf78739fe9bc3c4933a118 and Markdown SHA256 3d2ec0ead2f7169bd963f468198dddbc8375ee147c55955759a4c55629c8125e. Parent independently verified all27 sizes/hashes against this audit. Its pending-review label is a historical packaging snapshot; this final report supplies the subsequent HOLD disposition. Final manifest adds audit outputs, independent review, this report and handoff, excluding itself.

Difficulty routing retained: highest Astra/medium Galileo; high Sol/high Fermat, Descartes and independent Mill; low Terra/high Boole packaging. Medium Sol/medium and lowest Luna/high had no separate necessary slice; no duplicate agents or user tasks were created. Actual served models are unverified.

Historical capture08 remains FAIL at headroom precondition19.609375MiB; timing/cause evidence remains unproved, cleanup confirmed. Windows same-cause3 and historical cleanup2 remain unchanged. No04/08/allAC/admission or downstream gate is activated. PM must first disposition this exact packet and explicitly authorize any product application and focused validation. Subsequent image/build/pin/native gates remain separate. No push/deploy/commit/security/database operation is part of this completion.
