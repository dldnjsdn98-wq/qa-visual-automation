# 최초 실제 실행 경로와 필요한 결정 — 2026-10-09

현재 루트: C:/Dev/qa-visual-automation. PM01 단일 공유 상태 작성자. Phase 1/2 ACCEPTED, Phase 3 IN_PROGRESS. 관리 계약 완화는 이미 승인·독립 검토된 계약 범위로 유지한다. 그 결정을 다시 요청하지 않는다.

## 지금 필요한 설정

현재 증거로 필수 OS/앱 설정 변경은 없다. 프로젝트 .codex/config.toml은 workspace-write / on-request / auto_review이며 현재 도구 컨텍스트도 managed workspace-write / auto_review다. 사용자 config의 never보다 프로젝트 설정이 우선할 수 있으나 trusted 상태·관리 정책·실행별 override까지 파일 값만으로 확정하지 않는다. Full access/never로 변경해도 아래 프로젝트 실행 게이트는 해결되지 않는다. 설정 변경·재시작은 요청하지 않는다.

OpenAI Docs에서 검색 후 실제 페이지를 열어 확인했다: https://learn.chatgpt.com/docs/config-file/config-basic 와 https://learn.chatgpt.com/docs/sandboxing . 승인 모드는 승인 처리 방식, sandbox는 접근 경계이며 프로젝트의 별도 실행 승인을 대신하지 않는다.

## 차단 원인과 근거

| 항목 | 관측일·현재값·근거 | 성격 | 기존 승인으로 가능한 조치 |
| --- | --- | --- | --- |
| Python 시작 실패 | 2026-10-05 raw-run-01.json, receipt395970 exit1, Unable to create process using; 원인 UNKNOWN. .venv launcher·pyvenv.cfg·설정된 base executable는 2026-10-09 파일 존재 확인, version metadata 3.12.10. 시작 성공 증거 아님 | 기술 원인 미확인 | 저장 파일 읽기 가능. 동일 실패 명령 재시도·대체 런타임·repair 불가. 새 승인된 별도 trial 결과로 진단 가능 |
| 실행 전 런타임 전체 확정 | 새 wrapper-inputs.json runtime.status=UNVERIFIED, transitiveClosureComplete=false, files/modules/allowedSysPath=[]; sysVersion/prefix와 controller version=null | 프로젝트 admission 정책 | 정적 준비 가능. 설정·전체 폴더 쓰기권한으로 해소되지 않음. 아래 새 한정 정책 결정 필요 |
| 명령 비활성 | executionStatus=STATIC_PREPARATION_ONLY; userCommandActivated=false; external_user_fake_execution_gate.user_run_authorized=false | 프로젝트 실행 승인 | 새 wrapper 작성·정적 검토만 가능. 현재 파일을 직접 실행하거나 false를 임의 true로 바꾸지 않음 |
| 변경된 기대 목록 소비자 | 기존03 turn01a11df9-6892-7023-8916-9d97e34729db completed/error=null. 828 static 기대 ID 연결 제출, 독립 변경 소비자 검토 대기 | 필요한 소스 검토 | 기존08에게 변경 소비자만 검토 배정 가능. 완료된 architecture/원본16개/828 목록 승인을 다시 열지 않음 |
| 실제 동작·출력 적합성·중단 증거 | 현재 시도0/NOT_RUN. 기존 정적 해시·크기 PASS는 실제 출력·시간·취소 PASS 아님 | 첫 trial 후 검증 결과 | 최초 fake trial 전 성공 결과를 요구하지 않음. trial 후 독립 검토로 판정 |
| 이전 조회 승인 소진 | 2026-10-05 user class evidence CLASS_NAME_OBSERVED, context/class match=true; admin_role_enabled=false; actual_cim_call_count=null/provider UNKNOWN. reservation 이미 생성, grants CONSUMED | 별도 실제 조회의 1회 정책 | 초기 조회·Hyper-V 조회 재실행/guard reset 불가. 새 pure-fake trial과 분리 |

직접 증빙 위치:
- .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-management-20261005-01/raw-run-01.json
- .orchestration/reports/PM-q0-management-preparation-20261005-01/user-python-evidence-20261005-01.json
- .orchestration/reports/PM-hyperv-user-class-probe-20261005-02/evidence.json 및 attempt-reservation.txt
- .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-case-binding-20261009-01/wrapper-inputs.json
- .orchestration/reports/PM-q0-management-preparation-20261005-01/record.json

Python failure에서 OS 오류번호·분리된 stdout/stderr·interpreter body 실행은 관측되지 않았다. 자동 승인 검토 거절로 확정할 근거도 없다. 현재 evidence는 ACL/BIOS/Hyper-V enable/서비스 start/관리자/보안 변경을 권할 근거가 아니다.

## 한 번에 필요한 새 결정 — 아직 승인되지 않은 제안

추천: **일반 PowerShell에서 프로젝트 .venv를 사용하는 새 pure-fake trial 1회에 한해, 런타임 전체 전이 의존성을 실행 전에 확정해야 하는 조건을 완화**한다. 시작 전 launcher·pyvenv.cfg·확인 가능한 base executable·명령·검토된 소스/manifest/기대 목록/출력 경계를 고정한다. PowerShell/.NET/OS loader/stdlib·DLL의 미확정 신원과 잔존 활동은 UNKNOWN으로 기록하고 완전 검증으로 표시하지 않는다. 알려진 입력 불일치는 거절한다. 관측할 수 없는 의존성을 완전한 allowlist라고 주장하지 않는다.

이 결정은 준비부터 **독립 소스·정확한 명령 검토 및 PM pins 채택이 충족된 새 derivative에 대한 조건부 사용자 직접 실행 1회**까지를 포함하는 제안이다. 현재 wrapper를 실행 가능하게 승격하는 승인이 아니다. 실제 명령은 새 derivative가 확정되고 검토된 뒤 사용자에게 한 번 전달한다. 승인 전에는 candidate 수정·runtime discovery·명령 실행을 시작하지 않는다. 준비된 작업 전달 범위는 아래와 같으며 승인 후 같은 내용을 반복 확인하지 않는다.

- 대상/목적: 현재 저장소, 기존 .venv/Scripts/python.exe -I -S -B 및 새 독립 검토된 preflight.py의 고정 sealed manifest/integrity 인자만 사용. 검토된 unchanged run_fake와 828 기대 목록을 실제 실행해 시작 실패, 출력 적합성, 실제 등록·fake 동작을 관측한다. 일반 PowerShell user context. 새 trial identity/reservation으로 최대 한 번만 시작하며 기존 실패395970이나 소진된 조회를 재생하지 않는다.
- 제한: real transport/CIM/WMI/Hyper-V/native query/VM/network/install/수리/대체 런타임/보안·계정·ACL/config 변경/복사·build/데이터 삭제 없음. 순수 fake fixture만 사용. 준비 중 source 검토에서 실제 외부 효과 경로가 확인되면 활성화하지 않고 보고한다.
- 증거/종료: 기존 총1MiB, stdout JSON+LF196608 bytes, stderr16384, receipt32768와 privacy/완전성/828 exact-set 검증을 유지한다. 30초 deadline에 신규 진행 중단, 정확히 소유한 테스트 자식에 종료 요청 최대1회; 완전 종료와 전체 프로세스 자원 hard cap은 보증하지 않고 관측 불가를 UNKNOWN/STOP_UNCONFIRMED로 남긴다. 출력 초과·불일치·시작 실패·timeout·권한 차단이면 결과를 보존하고 재실행/우회하지 않는다. 내용이 실패해도 재시도 허용으로 해석하지 않는다.
- 위험: 초기 로더/전이 라이브러리/controller가 완전히 사전 봉인되지 않아 실행 신원을 완전히 보증하지 못하고 예상하지 못한 초기 동작·순간 자원 사용·종료 요청 뒤 활동 잔존을 배제할 수 없다. OS sandbox 밖의 일반 PowerShell 사용자 실행이다. 순수 fake 범위와 저장소 증거 한도를 유지하더라도 이 보장 완화는 별도 정책 결정이다.
- 단계 승인: trial exit0만으로 성공/Phase3 승인하지 않는다. PM 수신 후 기존08이 실제 증거를 독립 판정한다. full Q0 NO_GO/12AC NOT_RUN/PROOF BLOCKED 및 actual_q0_authorized=false 유지. 별도 실제 조회·VM·후속 operational 단계 활성화 없음.

## 최소 순서와 담당

1. PM이 기존03 제출의 정확한 pins/원본 보존/크기를 수신한다. 기존08은 새 preflight/wrapper 기대 목록 연결 및 영향받는 oracle만 독립 검토한다. 완료된 inventory/architecture 리뷰는 반복하지 않는다.
2. 위 한정 정책에 대한 직접 사용자 선택. 새 실행 전에 모든 동작 성공을 입증하라는 순환 조건을 첫 trial과 이후 승인 단계로 분리한다.
3. 승인 시 기존03은 NEW derivative와 정확한 1회 실행 명령을 준비하고 기존08은 해당 변경/명령만 독립 검토한다. PM은 조건 충족과 pins를 확인해 사용자에게 명령1개를 전달한다. 추가 포괄 설정이나 보증자료 탐색을 늘리지 않는다.
4. 사용자 일반 PowerShell 직접1회 실행 → receipt 수신 → 실제 실패/성공 원인 판정 및 독립 증거 검토. 실패 시 반복 없이 필요한 다음 조치만 보고한다.

작업 단위 모델: 변경 소비자 검토 상 gpt-6.1-sol/high; 새 admission 계약 경계 최상 gpt-6.1-sol/xhigh; 한정 derivative 구현/명령 검토 상 gpt-6.1-sol/high; PM 상태 편집 하 gpt-6.1-sol/low 상당. 실제 적용 모델은 확인 가능한 증거가 없으면 unverified. 새로운 chat/TaskID/support agent를 만들지 않고 기존03/08을 재사용한다. 사용자 선택 전 대기 작업을 활성화하지 않는다.

삭제 필요 없음. 다른 역할·사용자 변경, 역사 pins·실행 결과 보존. 삭제가 필요한 후속 작업은 현재 루트 내 정확한 승인 대상만 휴지통; 외부 삭제는 별도 직접 승인, 휴지통 불가 시 보존. Commit/Push/배포 없음.
