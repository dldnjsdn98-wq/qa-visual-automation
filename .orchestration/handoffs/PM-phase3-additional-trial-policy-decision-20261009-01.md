# PM01 — 남은 Phase3의 추가 시험 정책 결정

2026-10-09. Root C:/Dev/qa-visual-automation.
PENDING_NEW_DIRECT_HUMAN_POLICY_CHOICE. 실행 명령·grant·intent·reservation이 아닌 결정안이다.
완료된 host-errors-bound-source-20261009-01의 03/08 DONE/ACCEPTED는 재개하지 않는다.

## 필요한 결정 한 가지

추천: **독립 검토와 PM exact 채택을 마친 별도 실행본에 대해 사용자 직접 순수 fake 시험을 추가로 최대 1회 허용**한다.
이 선택은 현재 추가 실행 금지의 한정된 변경이다. 단순히 새 ID를 붙여 같은 권한을 재사용하는 것이 아니다.
기존 PM-PURE-FAKE-TRIAL-20261009-01과 과거 조회 권한은 계속 폐쇄/noRetry/noReset이며 cause/start/reservation consumption UNKNOWN을 보존한다.
새 권한은 기존과 다른 identity로 정확히 하나만 준비하고, 실패·거절·중단·응답 부재 후 자동 다음 grant나 추가 시험을 허용하지 않는 제안이다.
사용자가 이 결정을 하지 않으면 현재 실행 차단을 유지한다. 이미 승인된 소스 준비나 최초 1회 승인을 다시 묻지 않는다.

## 막는 정확한 근거

- 직접 사용자 승인 기록 user-conditional-trial-authority.json1567/0c7cffc67f29261e07751800a57fb32a7663fee996fd3415aac8df32e2331ba1: max_new_trial_attempts=1, retry_allowed=false. 한정 정책과 조건부 1회만 승인했다.
- docs/architecture/pure-fake-trial-admission-20261009-01.md8161/78daff199a30ca83ff07961c8a85f1aa83d9ab1161c9bd4a7f6367a13f990a6b section3:
  “No start/error/timeout/denial/lost receipt resets it.”
  “No automatic next grant, repair, alternate runner, deletion or retry.”
- r2 사용자 안내5017/73d991f7ddd88a21e56c054e60436bf46d3ad4874fca3afc7cb918faf175ffa2: “성공·실패·결과 부재 모두 재실행하지 않습니다.”
- reported-result-analysis-adoption-receipt.json2953/628d297dee62537951962fa3fd1a2edb3b897d2367f452194d8c0b4ca81e843c: reported outcome1, CLOSED/noRetry/noReset; 실제 child Start와 reservation 소진 UNKNOWN. receipt 부재는 미실행 또는 권한 잔여 증거가 아니다.
- optimal-choice-authority receipt2050/548c93c826a1c25c3f93179040ff4e7ac00dc5ea89c2b464d45c240f212b2a31는 일상 소스 준비의 최적 선택 위임이며 candidate_runtime_authorized=false이다. 이 receipt만으로 기존 단일시도 제한을 폐기하지 않는다.
- 최신 소스-only adoption4730/d0fbf3c63d6761f66ae1ee924193f501626e03ab0c5c1120f71defd228434c2f와 최종 handoff7545/d8bb65cecd4c4a32036c9b05729252ffc6bd3df9bf4384db444c1b4fc82f06ec는 실행불활성 패키지 준비만 채택했다.

이 blocker는 파일 쓰기 권한이나 자동 승인 거부가 아니다. 승인 UI/ACL/보안 설정 변경이나 모델 교체로 해소하지 않는다.
남은 source 수정 지적은 없으며 동일 원본·리뷰·정적 명세를 다시 작성할 이유도 없다.
PM 접수 helper의 Windows ctime 비교 수정과 그 실행 성공도 사용자 fake 권한을 갱신하지 않는다.

## 추천 범위·조건·위험

목표: 오류 전달/host 전제 확인이 반영된 별도 NEW 실행본으로, 같은 프로젝트 .venv의 검토된 순수 fake 코드와828 정적 기대 목록의 실제 시작·등록·출력·결과를 처음으로 판정 가능한 증거에 담는다.
현 준비 패키지와 과거 wrapper는 실행하지 않는다. 실제 명령은 아직 없으며 준비·독립 검토·PM 채택 후에만 한 번 전달한다.

유지 조건:
- Python 대상은 기존 .venv와 이미 지정된 launcher/config/base 신원만, -I -S -B 및 고정 preflight 인자만. known mismatch/missing은 NO_GO, 검색·fallback·대체 Python·수리 없음.
- 승인된 wrapper의 dormant host 요구는 PowerShell Core>=7.5다. 사용자 기억 “dows PowerShe”는 부분 단서로 실제 버전·설치·원인을 증명하지 않는다. 다음 실행 경로에서 기존 지원 host와 정확한 고정 명령의 조건을 독립 검토해야 하며, 일반 Windows PowerShell5.1 지원/설치/환경 복구를 주장하거나 동일 실패 창에서 무조건 재실행하도록 안내하지 않는다. 조건 미충족이면 명령을 활성화하지 않는다. 임의 host probe나 새 runtime 도입은 이 선택에 포함하지 않는다.
- 새 derivative에서만 실행용 경로/양 소비자/NEW 정책 승인/단일 identity/소스·기대 목록·manifest·integrity·최종 명령을 일치시킨다. 현 두 entry veto와 과거 파일은 그대로 보존한다.
- 증거 전체1MiB, stdout JSON+LF196608, stderr16384, receipt32768 및 소스 패킷·privacy·828 exact-set 경계 유지. raw exception/path/stack 출력이나 무계수 log 없음.
- 예약의 exclusive 소유자만 child start 최대1회. 사용자 시도에서 초기 거절·실패·결과 부재가 나와도 재실행 없이 종료하고 UNKNOWN/폐쇄 기록한다.
- 30초 신규 진행 중단, 정확히 소유한 child에 종료 요청 최대1회. 완전 종료·hard32handles/64MiB·전이 runtime/controller/loader 신원은 보증하지 않고 UNKNOWN/STOP_UNCONFIRMED를 유지한다.
- 실제 query/CIM/WMI/Hyper-V/native/VM/network/install/config/security/account/ACL/운영 copy-build/DB·사용자데이터 삭제/CommitPush/deploy는 포함하지 않는다.

중요 위험: 초기 로더·전이 의존성·controller가 완전히 사전 봉인되지 않아 예상 밖 초기 동작·순간 자원 증가·취소 후 잔존 활동을 배제할 수 없다. 현재 원인/Start가 UNKNOWN인 상태에서 추가 시험을 허용하는 정책 변화다. 지원 host 조건을 맞춰도 성공을 보장하지 않는다.

## 선택 후에만 가능한 실제 작업 순서

아래는 미배정·미활성 계획이다. 같은 기존 Task ID/역할만 재사용하고 이전 DONE/ACCEPTED 기록은 이력으로 유지한다.

1. PM: 새 직접 선택과 정확 범위를 기록. 허용되지 않으면 추가 준비/실행 없음.
2. 기존02 ARCH-DESKTOP-Q0-SPEC-001: 추가 1회 허용과 기존 폐쇄 권한 경계의 필요한 delta만 정리. 기존 명세 전체 재작성 없음. 상/gpt-6.1-sol/high.
3. 기존08 REVIEW-DESKTOP-Q0-SPEC-001: 새 정책 delta 독립 판정. 상/gpt-6.1-sol/high.
4. 조건 충족 시 기존03 PREP-DESKTOP-ISOLATION-CAPABILITY-001: NEW 실행본의 실제 필요한 활성 조건·양 소비자·host 요구·안전한 오류/출력/새 단일시도 binding만 구현. 원본 코어·기대 목록 의미 승인은 재사용. 상/gpt-6.1-sol/high.
5. 기존08 REVIEW-DESKTOP-ISOLATION-PREPARATION-001: 새 변경/명령/권한/caps의 독립 source review. 상/gpt-6.1-sol/high. 실행 결과를 사전 요구하는 순환 게이트 없음.
6. PM exact pins 채택 후에만 사용자에게 정확한 명령 1개 전달 → 사용자 직접 1회 → PM receipt 접수 → 기존08 실제 증거 독립 판정.

Actual 모델은 확인 증거 없으면 unverified, 과거 requested/actual·실행 결과 소급 수정 없음.
진행 중이면 중복 배정하지 않는다. 예상 밖 계약/데이터/반복 실패는 난이도 재평가하며 환경·권한 실패는 모델 역량과 구분한다.
현재 위 역할을 활성화하거나 새 grant/command/intent/reservation/evidence/finalactivation을 만들지 않았다.

## 검증·통지 상태

PM1aba3f/05e740/9f93f6 exit0: 지정 저장 승인·기존 clause·최종 소스 인계와 알림 대상 근거 전체/필요 필드 읽기. 저장된 한정 범위 판단이며 실제 동작 테스트가 아니다.
최신 조율3turn은 heartbeat였고 새 직접 사용자 실행 승인을 제공하지 않았다. heartbeat/역할 메시지를 새 사용자 정책 승인으로 취급하지 않는다.
Boole 서브에이전트의 지정 자료 중복 대조: 최초 1회 및 source-only 결정과 추가 1회는 다른 선택. 지정 자료 밖 사용자 원문/실제 게시 수신을 입증하지 않는다는 한계를 유지한다.
PM 진행 판단 상/gpt-6.1-sol/high 요청·actualunverified. 알림 중복 자료 비교 지원 중/gpt-6.1-sol/medium·actualunverified, readonly 완료·종료.
추가 알림은 조율 「지시」에 이 새 선택 하나만1회 전달한다. 미응답/unchanged heartbeat로 반복 알림·독촉하지 않는다.

Phase1/2 ACCEPTED, Phase3 IN_PROGRESS/fullQ0 NO_GO/12AC NOT_RUN/behavior0/PROOF BLOCKED.
Candidate runtime/parser/probe/fake/host query/importcompile/encoder/harness 모두 NOT_RUN.
공유 상태는 PM 단일 writer. live AGENTS·역할 제출·사용자 변경·과거 승인 보존, 삭제 불필요.
필수 내부삭제도 정확 승인 대상만 휴지통/불가 보존, 외부는 개별 명시허락.

