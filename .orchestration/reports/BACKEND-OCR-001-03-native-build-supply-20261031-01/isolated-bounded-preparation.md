# BACKEND-OCR-001 /03 — 08 finite-wait P2 delta only

**PREPARATION_ONLY / NOT_RUN.** 08 CHANGES_REQUESTED `.orchestration/handoffs/REVIEW-03-isolated-observation-preparation-20261031-01.md` 전체를 읽고 SHA02039d9ef9dacfe4cfdab8f977ebdbf6448200c1ca5dd9be95dad99c1265c38b를 확인했다. Old e6f898… caller는 계속 실행 금지다. Requested sol/high, actual unverified. 제품/공유/정책 변경0; GET/Python/observer/wrapper/raw-unit/pytest/native/build 실행0.

새 파일은 기존 별도본을 보존한 최소 고정 교정본이다. observe-package-isolated-bounded.py는 이전 isolated observer에서 **plan/output 이름만 변경**했다. 역치환으로 byte-equivalent를 확인했으며 startup flags/import 경계와 ZIP/path/실제 읽기 상한은 그대로다. Full pinned local builder import의 기존08 source 검토를 재사용한다. run-static-observation-isolated-bounded.ps1와 isolated-bounded-observation-plan.json은 다음만 추가·고정한다.

- Child: Start 직후 monotonic Stopwatch, setup을 포함한60000ms 잔여 예산으로 `WaitForExit(int)`만 사용한다. 늦은 확인도 timeout/non-success다.
- Drain/정리: stdout/stderr COPY와 두 FLUSH, 두 async DISPOSE를 **하나의10000ms monotonic deadline**에서 처리한다. stream/phase마다 시간을 새로 주지 않는다. 완료가 확인되지 않은 task에서 GetResult를 부르지 않는다. 완료 fault/정리오류도 non-success다.
- 미확인 child 정리: 이 wrapper의 Start가 만든 정확 Process와 retained SafeHandle/PID/startUTC를 보존·대조한다. Wrapper PID/startUTC/nonce도 기록한다. 아직 종료가 확인되지 않은 timeout/setup-capture 오류 시 같은 object에 한해 Kill() 요청 최대1회와 추가5000ms 공통 종료확인 예산을 제안한다. 이름/PID 재조회/다른 Process 객체/전체트리 kill은 없다. Identity가 불충분하면 요청0·UNKNOWN/escalation이다. 이 소스 준비는 종료요청 실행 권한이 아니다.
- 실패: timeout/종료·drain 미확인/정리오류는 UNKNOWN_STOP_NO_OVERLAP, wrapper/child identity·부분파일 경로·오류를 남긴다. 부분 stream을 final hash/완전 capture로 표시하지 않는다. Dispose/GC를 종료 증거로 쓰지 않는다. Pending Process/pipe/FileStream을 finally에서 동기 Dispose하지 않고 refs를 wrapper 종료까지 root한다. Copy/flush 이후에만 async FileStream dispose를 같은10초 예산에서 관찰한다. 정상 deadline·exit 확인·모든 capture/cleanup 완료 때만 EXITED/io_drained를 기록하고, child code0·입력 postpins 일치 때만 성공 post-check를 쓴다. 증거/hash/postpin 오류도 non-success/UNKNOWN이다.

위 예산은 명시된 managed Wait/Task 경로에 대한 것이다. JSON/파일 hash IO, kernel API 호출, 런타임 shutdown 등 전체 OS의 hard wall-clock 종료를 보증하지 않는다. Cleanup 보류나 불확실성을 종료 성공으로 대신하지 않고 no-overlap/escalation으로 남기는 범위다. -I/-S도 공급/ABI/서명/closure 신뢰나 전체 OS 무효과 보증이 아니다.

**고정 pins:**

| 새 own 파일 | bytes | SHA256 |
| --- | ---: | --- |
| observe-package-isolated-bounded.py | 8710 | 161ef93ae7bd7239a88681792363b610e58b0902b426831e1a339308760ea47e |
| run-static-observation-isolated-bounded.ps1 | 10190 | c3f93023a6123c196eaf736a5ae4e46659dc0178bd118212dc16d761d5cf74a2 |
| isolated-bounded-observation-plan.json | 11369 | 62c5f540bbbb42869a8f4704936701f637c22accaef29a3bdd19dad3ffb003a6 |

Root `C:/Dev/qa-visual-automation`; own prefix `.orchestration/reports/BACKEND-OCR-001-03-native-build-supply-20261031-01/`.
새 capture=`static-observation-isolated-bounded-execution-1`, 새 receipt=`static-member-observations-isolated-bounded.json`(CreateNew). Activation 전에 두 경로와 unused-pycache 부재를 재확인한다. Plan은23개 입력핀과 정확 child `.venv/Scripts/python.exe -I -S -B <own>/observe-package-isolated-bounded.py`, caller/cwd/타이머/identity/에러 정책을 고정한다.

검토 후 PM이 판단할 caller(현재 미승인):

```
C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe -NoLogo -NoProfile -NonInteractive -File C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-native-build-supply-20261031-01/run-static-observation-isolated-bounded.ps1 -PlanSha256 62c5f540bbbb42869a8f4704936701f637c22accaef29a3bdd19dad3ffb003a6
```

실제 확인은 텍스트 역치환·PowerShell AST text parse0errors·핀 대조뿐이다. Wrapper scriptblock/원시 단위시험은 실행하지 않았다. 기존32개 실행 증거와 old isolated 준비 핀은 모두 불변, 새·기존 isolated capture/receipt/cache는 아직 없다. 기존 서브에이전트가 이 wrapper wait/cleanup delta만 읽고 actionable finding 없음을 회신했다(실행/plan검증/08 verdict 아님). Source inspection 결과를 timeout 동작 PASS나 historical P2 실제 해소로 표시하지 않는다.

다음은 PM이08에 이 수정 delta와 새 pins만 검토 연결한 뒤 별도 정확 실행 여부를 결정하는 것이다. GET1 소진·기록 성공/UNKNOWN/noReset·UNCONFIGURED/operational HOLD 보존. PM01a06f36-8c18-7e01-8783-34f726415b9b /03 원본01a06f50-21ad-7d41-9c55-676bf7d3d4fd.
