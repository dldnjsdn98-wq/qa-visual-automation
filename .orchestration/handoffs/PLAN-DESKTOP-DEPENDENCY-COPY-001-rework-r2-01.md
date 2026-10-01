# PLAN-DESKTOP-DEPENDENCY-COPY-001 — 정확한 증빙 문서 보정 r2

- Task/owner: 기존 PLAN-DESKTOP-DEPENDENCY-COPY-001 /04 Frontend. 현재 루트 `C:\Dev\qa-visual-automation`.
- Activation: READY.08 저장된 독립 검토 CHANGES_REQUESTED의 두 P2만 보정한다. 별도 작업/제품 구현 없음.
- 의존성: 기존 proof-only pin disposition10, 독립 보고서 `REVIEW-DESKTOP-DEPENDENCY-COPY-001-08.md` SHA256 `d21af1107c0ffc7e1ec6911e9eaf73fd93cfe50639c1b4ea516638002008db77`, handoff SHA256 `7c7eef4e4b1c7d5397c73bb63663c71d42958846fc6f775c579cb2d4dfc26328`. PM 두 hash와 기존 owner plan17107a2c/handoffc084f0ab 대조 완료.
- 난이도 중: 저장된 결정적 증거의 서술·baseline·UNKNOWN 의미 보정이며 새 복사/경합 구현은 없다. 요청 `gpt-6.1-sol/medium`;실제 unverified. 원래 고난도 모델 기록은 보존한다. 예상 외 계약/데이터/반복 실패 시 중단·재평가, 환경 장애를 모델 부족으로 처리하지 않는다.
- Branch/commit null/null. Commit/push 없음.

## 파일 소유권과 수정 범위

04는 NEW `.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04-r2.md`, NEW `.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-command-ledger-correction-04-r2.md`, NEW `.orchestration/handoffs/PLAN-DESKTOP-DEPENDENCY-COPY-001-04-r2.md`만 작성한다. 기존 report/handoff,16 raw evidence 파일과 manifest,accepted r3 계약/리뷰,PM 상태,제품 source/config/lock을 변경하지 않는다. 이미 동일 r2 경로가 있으면 덮어쓰지 않고 현재 역할의 부분 산출물 여부부터 확인한다.

## 구체적 보정

1. R08-DESKTOP-DEPENDENCY-COPY-001: 모든14,099 source files의 nlink가2라는 주장 제거.12,670개 nlink2,1,429개 nlink3..62,전체 nlink>1의 정확한 분포 및 raw identity를 명시한다. transaction step2는 이미 inventoried인 regular source의 높은 hardlink count를 읽는 것이 허용되며 각 파일의 기존 nlink/identity/ACL baseline을 그대로 보존해야 함을 구체화한다. 다른 hardlink 이름은 탐색하지 않았고 목적지는 nlink1/독립 file-ID라는 조건을 유지한다.
2. R08-DESKTOP-DEPENDENCY-COPY-002: snapshot skip57건을56 observed absences +1 UNOBSERVED/UNKNOWN으로 보정. `n048 sharp -> @types/node`,value24.13.6,optional true,observedAbsent false와 missing declared graph edge를 명시. presence/absence를 추론하거나 provider를 발명하지 않는다. materialization 전 closure/negative-resolution disposition이 필요함을 남긴다. graph83 observed optional absences,positive160 bindings,metadata skips58과 혼동하지 않는다.
3. NEW ledger correction은 원본 commands.md의 잘못된 서술만 특정하여 보정한다. 기존 collector/projection/binder 실행 결과는 과거 owner 실행으로 표시하고 이번 실행처럼 쓰지 않는다. r2는 완전한 보정 계획 또는 모든 영향을 받는 절·원문·정확한 대체문구를 가진 pinned correction이어야 한다.

## 완료 조건 및 검증

- 모든 영향받은 plan/ledger/handoff 주장이 일치한다.21 sharing splits/4 optimistic path conflicts의 후보 NO-GO,일반 대안 UNKNOWN,proof BLOCKED를 유지한다.02 대안 설계/08 원본 감사는 중복하지 않는다.
- 새3파일과 보존된 기존3개 primary input의 exact SHA256,읽은 raw evidence pin과 수정 위치·원문/대체문구를 제출한다. 필요한 bounded saved-record 검산만 수행한다. reviewer 근거와 자신의 검산을 구분하며 미실행은 NOT_RUN으로 표기한다.
- collector/source rescan,16 evidence 재작성,copy/materializer/alias 생성,resolver/native/runtime/compiler/typecheck/export/install/network/ACL/security 작업 없음. permission 차단은 정확히 기록하고 동일 재시도·우회하지 않는다.
- all AC-DESKTOP-01..08,AC-P3-01..04 NOT_RUN,Phase3 IN_PROGRESS. 독립 재검토와 PM exact hash 확인 전 finding closure/plan acceptance/실행 GO를 선언하지 않는다.
- 신규 서브에이전트보다 기존 지원을 재사용하여 nlink baseline 문구와 optional-binding/ledger 문구를 중복 없는 읽기 전용 검산으로 분리할 수 있다. 지원은 정식 리뷰를 대체하지 않으며 동일 collector를 반복하지 않는다.
- 제출 후 PM 단일 작성자가 READY_FOR_REVIEW 처리 → 기존08 좁은 재검토. 기존02 대안은 병렬 진행하며 따로 독립 검토한다.

## 전달 및 실제 실행

이 문서는 concrete 배정안이다. 전달 성공·실제 착수·완료는 도구 증거 확인 후 PM 기록으로 구분한다.

`send_message_to_thread`는 기존04 threadId와 `isError:false`를 반환했다: DELIVERED. 후속 compact snapshot에서 새 turn `01a0f76e-b68a-73d3-b8d8-249e8626576d`가 IN_PROGRESS로 확인됐다. 제출·완료·독립 재승인은 아직 없다.02 대안은 기존 turn IN_PROGRESS/정확한 최종 출력 미저장으로 확인했으며 중복 배정하지 않았다.

PM 운영 검증 PASS:3 YAML unique keys/Task IDs/role와상태,Phase1/2 ACCEPTED/Phase3 IN_PROGRESS,12 desktop/P3 NOT_RUN,4 exact review/owner pins 및 scoped `git diff --check`. 제품 테스트 아님. 두 finding은 기존02에 정보로 전달했고 통합 checkpoint는 기존 coordinator에 전달했다(각 tool receipt 성공). 재개 지시/모델 변경/추가 작업 없음.
