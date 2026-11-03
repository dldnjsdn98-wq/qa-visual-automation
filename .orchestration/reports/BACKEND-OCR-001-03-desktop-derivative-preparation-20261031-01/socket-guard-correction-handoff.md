# 03 socket guard correction — delta only

Requested sol/high; actual unverified. Preparation for one corrected run; execution NOT activated.

Actual first run remains 66PASS/1FAIL/0skip, session84176/wrapper exit1, initial-result.json SHA256 5184e45ad54d1a20ea53c61dcfa19296588b854de46d833905a0b4c802e1668f. The failure was cold SSL defining SSLSocket against socket.socket replaced by a function, before signed-current verification. Prior result/manifest/runner/target are preserved.

Only product-tree change: C:/Dev/qa-visual-automation/tests/backend/test_desktop_bootstrap_entry.py,46030 bytes,SHA256 572f5b6ec5c36db88fe01f57bc473a437f98345a72dbc6101500feeb6216473b.
Original44875/179a13daae1d6836f54c9289ea77024d96a5781670467b6a0300b371a08b339d is preserved as socket-guard-before.py in this preparation folder.

Socket remains a class; its __new__ is patched in place so pre-existing Python aliases/SSL subclasses cannot construct sockets. Scoped CPython audit callbacks deny socket.* events, covering captured native SocketType aliases and connect/DNS/bind/sendto entry paths. Finally deactivates each callback; Python audit hooks are not removable, so completed callbacks remain inert until this single child exits. Existing subprocess/run/WinDLL denial is retained.

Inside the same signed-current test, guard assertions follow the existing real verification/tamper rejection: verify SSL class/base identity, reject Python/native/SSL constructors, reject a socket.connect audit event. TUF reaches SSL before the explicit regression import; no prewarming, skip, xfail or network unblocking. No test/decorator/parameterization declarations changed; expected count remains67. Product verifier unchanged.

Separate run-socket-guard-correction.ps1 reuses only13 exact top-level function declarations from immutable reviewed runner d53806d0...; it does not invoke old main/Initial/SecondPytest. New binding explicitly substitutes only this corrected test pin IN MEMORY and preserves original binding files. Prior confirmed failure/dependency terminals and snapshot are mandatory. Original exclusive lease is held; target297 file paths/bytes plus selected base RECORD closure and remaining source pins are checked. Fresh socket-guard-correction-evidence permits one pytest-2 only, with separate mode ChangedFixtureCorrection and new activation/review IDs. No download/install/version-probe rerun. Capture/child-only environment/failure STOP/actual exit/raw streams reuse the accepted implementation. Caller must retain the actual yielded tool session.

Prospective exact command: observed PowerShell7 -NoLogo -NoProfile -NonInteractive -File C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-desktop-derivative-preparation-20261031-01/run-socket-guard-correction.ps1 -BindingSha256 <submitted correction binding SHA256> -ActivationId <new exact PM correction ID> -ReviewEvidencePath <actual08 result+delta review handoff> -ReviewSha256 <exact08 SHA256> -CallerCorrelationTag <new caller tag>.
Child argv stays -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_desktop_bootstrap_entry.py --tb=short; cwd C:/Dev/qa-visual-automation; same overlay/environment as the actual first run.

Budget: original failed execution1 + corrected execution1 = total max2 for this issue. Old same-source SecondPytest is not used. Any guard/failure/unknown consumes/stops this corrected path; no retry, pin reset, repair or further run. Review then PM exact activation is still required.

Actual preparation checks: PS parse0 errors, unchanged test/decorator declarations, original10 manifest artifacts match, unchanged target297 hashes (chunk1378eb exit0). Additional Python/pytest/runner execution0, download/install0, product/native/build/DB/ACL/delete0. No unconfirmed owned test/session exists. Only the test file, before snapshot and correction runner/binding/this delta are new changes. Native/product readiness remains HOLD.

Next: one08 review of actual first failure + this fixture delta and corrected execution binding; PM precise corrected-run activation; actual67-test result/required review; next existing implementation.

