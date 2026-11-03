# 03 socket guard correction — 실제 첫 실패 및 보정 경로 독립 검토

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
Reviewer08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM 01a06f36-8c18-7e01-8783-34f726415b9b.
상/requested gpt-6.1-sol/high; actual unverified. Branch/commit 미확인.

**ACCEPTED_ACTUAL_FIRST_FAILURE_AND_SOCKET_GUARD_CORRECTION_PREPARATION_ONLY / 필수 finding0.**

첫 실행의 실패 기록을 수락하고, fixture 변경 및 별도 고정 보정 경로를 소스·실행 준비 범위에서 수락한다. PM은 새 정확 활성화로 남은 보정 pytest 1회를 연결할 수 있다. 이 리뷰는 시험 실행·PASS·제품 readiness의 증거가 아니다.

## 고정 입력

준비 폴더: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-desktop-derivative-preparation-20261031-01/.

| 파일 | bytes | SHA256 |
| --- | ---: | --- |
| initial-result.json | 12774 | 5184e45ad54d1a20ea53c61dcfa19296588b854de46d833905a0b4c802e1668f |
| socket-guard-correction-handoff.md | 4161 | 0ec57bc03d75a322109b6d98c669d295d84b51ee4fff2d2f850faa20c1497802 |
| socket-guard-correction-binding.json | 8050 | 003161d0ba22673ff09c651e664ce7c74fad0abbbd4b9165db2924acd7753834 |
| run-socket-guard-correction.ps1 | 8215 | 495bed482532da132845387a03f91999ace6fd6f7473380b417feb49a1ab83c4 |
| socket-guard-before.py | 44875 | 179a13daae1d6836f54c9289ea77024d96a5781670467b6a0300b371a08b339d |

수정 시험 C:/Dev/qa-visual-automation/tests/backend/test_desktop_bootstrap_entry.py:
46030 bytes / 572f5b6ec5c36db88fe01f57bc473a437f98345a72dbc6101500feeb6216473b.

위 결과·handoff·binding·보정 runner를 전체 읽고 원본과의 diff를 확인했다. 기존 Fresh/source 및 fixed crypto runner 리뷰는 재사용했다. 기존 execution-manifest.json 5634/f9b894276da1e50eef6e0c6e0dd708344dfc1b1a61aafb7051373cdb9a5b856d, run-fixed-crypto-test.ps1 22049/d53806d0fe8c6c1c53ebd1d360e991623c36e73320c2ce82b93d15c77a3f1740는 그대로다.

## 실제 첫 결과

interpreter/download/wheel-audit/offline-install/overlay-metadata는 각각 EXITED/exit0, pytest-1은 EXITED/exit1이다. 6 terminal과 12 raw stream의 기록 핀 및 terminal status/child PID/exit/manifest 연결을 독립 대조했다. Raw pytest stdout 2404/84431201fc9967803cf5a0acb54772bc2ddcf9e2ab5056cced7b4e29fcbf4a3a의 결과는 **66 passed / 1 failed / skip 보고0, exit1**이다.

실패는 기존 test506 → _verify_fixture_current → _load_tuf → urllib3 → http.client → ssl.py943의 class SSLSocket(socket)에서 발생한 TypeError: function() argument 'code' must be code, not str이다. 기존 fixture가 socket.socket을 함수로 바꾼 상태에서 cold SSL 상속이 실패했다. 서명된 current의 성공 assertions에는 도달하지 않았으므로 crypto fixture 성공으로 수락하지 않는다.

activation-first-terminal.json은 FAILED_STOP이며 SHA256 05bec9208281b594358facda5ece411a1e6c80796bf088dfbbc78660dfa223bd이다. 실제 tool session84176 종료는 PM의 직접 확인 및 pinned initial-result의 terminal chunk c9ca68/wrapper exit1 기록에 근거한다. Reviewer가 기존 tool session을 새로 실행하거나 종료 확인을 재연한 것은 아니다. UNKNOWN으로 바꾸거나 기존 실패를 지우지 않는다.

## Fixture 변경 판단

시험33–58행은 socket.socket과 그 Python alias의 클래스 identity를 유지하고 __new__만 staticmethod(forbidden)으로 막는다. 따라서 SSL이 같은 클래스를 상속할 수 있고 Python/SSL 생성 경로의 차단은 유지된다. 활성 socket.* audit callback은 native SocketType alias와 connect/DNS/bind/sendto 등 socket audit 경로를 차단한다. subprocess.Popen/run 및 ctypes.WinDLL 차단도 보존됐다. fixture finally는 자기 closure의 active를 false로 바꾸며, 제거 불가능한 audit hook은 해당 단일 child의 남은 수명 동안 비활성 callback으로 남는다.

시험518–538행은 실제 verifier 성공 assertions → tamper rejection → SSL/class identity 및 세 constructor 차단 → 합성 socket.connect audit 검사 순서다. 앞의 검증을 우회하거나 skip/xfail/prewarming을 추가하지 않았다. test/decorator 선언의 정적 비교 차이0이며 parametrization을 바꾸는 diff도 없다. 예상67은 기존 결과와 불변 선언에 근거하며, 수정본의 실제 수집/실행 수치는 아직 NOT_RUN이다.

한계: sys.audit("socket.connect", ...)는 합성 이벤트다. 실제 native connect/DNS/bind/sendto가 발생·차단됐다는 실행 증거가 아니며 cold SSL import를 강제하는 assertion도 아니다. 최초 fixed run의 cold import 실패 원인과 수정 소스의 양립성을 확인한 것이고, 수정 후 verifier/회귀 assertions의 실제 도달은 보정 실행으로 확인해야 한다. 이를 현재 PASS로 표시하지 않는다.

## 보정 runner·불변성·예산

보정 runner30–61행은 새 binding 및 자신/원본 runner를 고정하고, 원본 runner의 정확13개 최상위 함수 선언만 불러온다. 독립 PowerShell ParseFile 결과 두 runner 모두 parse error0, 원본 함수13개/예상 집합 일치다. 원본 initializer/main/Initial/SecondPytest를 실행하지 않는다. 원본 source-binding 파일을 변경하지 않고 시험 pin 하나만 새 binding에 따라 메모리에서 교체한다. 나머지 제품 verifier/source pin은 유지된다.

직접 대조: correction artifacts16, 기존 manifest artifacts10, 교정 시험을 명시 적용한 source+extra21 모두 일치. 기존 target snapshot의 정확297 파일 경로/길이/SHA256과 현재 파일 집합이 모두 일치했다. snapshot SHA256은 4869b2a558a1c7f2990e679a20e86562d00144714c44046dc81498667eae0b3d, audit SHA256은 b6fd2ab622077db05bc19a4d6cedd729896db218c60897d63ed9472189cab22e이며 status AUDIT_PASS_NOT_INSTALL_AUTHORITY/packages7이다. 지정 파일 조상 non-reparse와 프로젝트 경계를 확인했다. 선택 base RECORD member closure는 실행 직전 기존 Assert-InstalledRecords가 다시 검사한다; 이번 reviewer가 전체 closure 실행 검사를 수행했다고 주장하지 않는다.

runner62–88행은 기존 exclusive lease를 잡고 첫 FAILED_STOP/기존5단계 성공/pytest exit1 및 각 raw stream을 확인한다. activation-second가 존재하면 중단한다. 새 socket-guard-correction-evidence absent 조건과 CreateNew activation/stage 기록으로 보정1회만 허용한다. 현재 correction evidence, 기존 activation-second/pytest-2, unused-pycache는 absent다. 이 검사는 batch 출력 상태이며 전체 host 프로세스 조사가 아니다.

기존 실패1 + 수정 시험1 = 이 문제의 최대2다. 별도 ChangedFixtureCorrection binding을 쓰며 기존 SecondPytest pin을 조용히 교체하거나 예산을 reset하지 않는다. 고정 pytest-2 한 번 외 download/install/interpreter/metadata stage를 재실행하는 경로가 없다. 이전 child 환경·직접 Process 소유·실제 WaitForExit/raw stream flush/terminal·UNKNOWN 보존을 그대로 사용한다. 해당 스냅샷/핀은 child 전후에도 검사된다. 오류/nonzero/UNKNOWN/실제 권한차단이면 STOP, retry/세 번째 실행/정리/복구 우회가 없다.

## PM 정확 활성화 및 다음 행동

실행 파일 C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe.
Cwd C:/Dev/qa-visual-automation.

    -NoLogo -NoProfile -NonInteractive
    -File C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-desktop-derivative-preparation-20261031-01/run-socket-guard-correction.ps1
    -BindingSha256 003161d0ba22673ff09c651e664ce7c74fad0abbbd4b9165db2924acd7753834
    -ActivationId <새 정확 PM 보정 활성화 ID>
    -ReviewEvidencePath C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-03-socket-guard-correction-20261031-01.md
    -ReviewSha256 <이 최종 리뷰의 외부 전달 SHA256>
    -CallerCorrelationTag <새 고유 caller tag>

실제 child argv는 -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_desktop_bootstrap_entry.py --tb=short이며 기존 project interpreter/crypto-target 및 child-only 환경을 재사용한다. 새 정확 활성화 기록과 실행 직전 pin/target/RECORD/history 검사를 충족해야 한다. 인수 자체는 PM·제품 권한을 인증하지 않는다.

Caller는 yield 시 실제 exec session을 보유·대기하며 중복 호출하지 않는다. wrapper exit0만으로 PASS를 선언하지 말고 실제67개 결과·failed/skipped·verifier와 regression 도달 여부·최종 terminal/raw stream을 확인한다. 결과 후 필요한 한정 검토와 다음 기존 구현을 연결한다. Native 전체 설계/qualification을 이 보정 fixture 시험의 추가 선행조건으로 요구하지 않는다.

## 수행 범위

Parent08은 실제 결과/pin/runner 연결·예산·종료·target을 검토했고, 기존 Helmholtz 01a19007-cd07-7742-8418-7b49b28d2ca0를 fixture/SSL/회귀 순서의 별도 readonly 부분에 재사용했다. worker는 필수 finding0을 반환했고 close했다. Resume의 모델 지정은 미지원이며 requested sol/high와 actual unverified를 구분한다.

이번 변경은 own NEW 리뷰 파일1개뿐이다. Static hash/diff/PowerShell parse 및 저장 결과 읽기를 수행했다. Reviewer 및 worker의 Python/import/pytest/runner/download/HTTP/install/native/build/DB/ACL/delete는 모두0/NOT_RUN이다. 시험 소스와 준비물은 변경하지 않았다.

현행 AGENTS41799/a628402ec1550d7526e38929342842b93f160e4fa28da77d60d5eaf5e7a17696 및 DESKTOP-ENTRY 보드의 최소 수정→한정 리뷰→PM 활성화 흐름을 따른다. 제품/native readiness HOLD, Phase3 BLOCKED, E7 UNKNOWN, actual02 NOT_AUTHORIZED와 역사 소진 권한은 그대로다.

