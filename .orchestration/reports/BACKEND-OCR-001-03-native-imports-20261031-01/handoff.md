# BACKEND-OCR-001 / 03 static PE import delta

Implementation and focused pure tests complete; PM adoption and independent08 delta review pending. Requested gpt-6.1-sol/high, actual unverified. Product write scope remained `desktop/bootstrap/build_bootstrap.py` and `tests/backend/test_desktop_builder_binding.py`; all other new files are in this report folder. Shared TASKS/board/handoff sync was not retried or modified.

The builder now observes bounded AMD64 PE32+ import/delay-import tables from the existing pinned CPython DLL/PYD29 and wheel native2 ZIP members in memory. Each observation binds exact artifact/member/runtime path/length/SHA and canonical static-import digest. The builder recomputes these observations and requires exact selected-native correspondence before staging. The new derivative candidate uses immutable CPython selection-correction basis d4626c6adf1aca9da335148e08d0cc927fafa519e81a441d8810a6b48b0d0d2d and current builder source pin; historical lock remains unchanged.

First guarded materialization exited1, PE_IAT_TERMINATOR: actual `_wmi.pyd` reserves an all-zero bound delay IAT with timestamp0. The failure and pre-correction bytes are preserved. A narrow correction accepts that reserved-zero case only; populated bound tables, unload tables, file backing/count, INT/IAT terminators remain checked. Four focused regression cases cover the correction. Corrected guarded materialization exited0 and observed31 native members,236 normal DLL rows and1 delayed DLL row (`_wmi.pyd`). Neither invocation loaded vendor code. Read-only subagent review found no actionable issue, including an unload-table alias to the bound RVA; this does not replace08 review.

Fixed test plan SHA256: a0d2dd971ef2f3c76f1235beba47123764f1dad91c73c451b0d34a28381c1b53. Exact child command:

```
.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_desktop_builder_binding.py -k pe_imports --tb=short
```

Attempt1 of maximum2: **48 passed,71 deselected in10.77s**, child PID22116, wrapper and child exit0, stderr0 bytes. Exec session87217 ended in chunk f9345e. `execution-1/terminal.json` contains raw stream pins; `execution-1/post-check.json` confirms fixed inputs and reused target unchanged. First sufficient PASS ends this cycle. Completed9/18/44/67 suites were not rerun. `result.json` and `submission-manifest.json` pin exact sources, candidate and evidence.

Candidate SHA256: 8ae5bdb23e5af5c3e5a6fe90cb01fe6063f46e7ce0e6ea9865de3d555aae6b5d,369630 bytes. Builder SHA256: 8d23576c8317204a674c542945a4c2480ba97ed73ea1af087894caaf11cb942d. Test SHA256: e238e4350a599d739aea6ff2296a3f50501ff6e533cf8483b586d87a0718f7bc.

Native/vendor import, LoadLibrary, collect/prepare, staging, native compilation/signing, desktop/service/DB/HTTP/platform and product acceptance are NOT_RUN. Full closure, dynamic loads, API-set mapping, OS target and forwarded exports remain UNKNOWN. Runtime_files remains null, trust policy remains UNCONFIGURED, runtime signatures/publisher/toolchain/namespace qualification remain UNKNOWN/HOLD. No install/download/extract-to-files, delete, security/ACL change, push or deployment occurred.

Next: PM dispatch08 once for this delta and recorded48PASS; preserve all prior acceptance/UNKNOWN/exhausted grants. Any later runtime work requires its own prerequisites and exact activation. Original thread:01a06f50-21ad-7d41-9c55-676bf7d3d4fd. PM:01a06f36-8c18-7e01-8783-34f726415b9b.
