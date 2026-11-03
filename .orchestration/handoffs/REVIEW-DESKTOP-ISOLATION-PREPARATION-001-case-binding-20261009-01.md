# 기존08 변경 소비자 검토 — 실행 권한 없음

Task REVIEW-DESKTOP-ISOLATION-PREPARATION-001, revision management-static-case-binding-20261009-01. 담당 기존 「리뷰」01a06d9e-1f60-74e0-b8f2-c5af626c0f32. 현재 루트 C:/Dev/qa-visual-automation. 실제 cwd가 New project 2이면 현재 저장소의 named inputs와 자신의 새 report/handoff에 안전하게 접근 가능한지 먼저 확인; 불가하면 차단 보고 후 중단, 우회/ACL 변경 없음.

선행조건: 기존03 turn01a11df9-6892-7023-8916-9d97e34729db completed/error=null. 소스 제출 READY_FOR_REVIEW_STATIC_ONLY. PM ac68ad/exit0는 saved-data 121paths/2599186bytes, package+pair752550, 원본16개와 accepted828inventory exact 보존, core1046180<=1MiB/authority64031<=65536를 확인했다. 이것은 동작/독립 승인 아님.

정확한 입력 index: .orchestration/reports/PM-first-execution-route-20261009-01/review-inputs.json,23579bytes,SHA256 3fb449b5972937ef3bd8b5bab6bd39d0a043d2750e625d0d86af72763252f2b2. index.inputs에 열거된 파일만 검토 입력이다. 자신의 역할 prompt/live AGENTS를 적용하되 역사 입력은 역사로 구분한다. 원본/공유 상태/다른 역할 파일 수정 금지.

목표/범위: NEW .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-case-binding-20261009-01/의 preflight.py와 wrapper.ps1에서 byte-exact 독립 승인된 828 기대 목록을 pre-import/result 소비자가 동일하게 검증하는지, compact manifest/adoption/lineage/seals의 연결이 누락·중복·대소문자 대체·source drift·재로드 불일치를 거절하는지 정적으로 검토한다. 변경 영향받는 B01-B20 설계와 기존 경계 유지 확인만 수행한다. 기대 목록과 실제 등록 결과의 구분, 기존 실행 차단 유지도 확인한다.

완료된 architecture/원본16개/privacy001002/828 목록 자체/101 선언/16wire의 독립 승인 및 지원 작업을 재개·재검토하지 않는다. 새로운 보증자료/역사 audit/서브에이전트·chat·TaskID 생성 없음. 관련 소스 읽기·saved JSON·hash·크기 비교만 허용; candidate parser/AST/import/compile/execute/runtime/fake/encoder/fit estimator/probe/실조회/수리/재시도 금지. 결과 테스트는 NOT_RUN. PM의 새 trial 정책 제안은 PENDING이며 이 인계에 대한 실행 승인 아님.

산출: 새 .orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-case-binding-20261009-01.md 와 matching handoffs 파일만 작성, 합계32768bytes이하. ACCEPTED_STATIC_CHANGED_CONSUMER_BINDING_ONLY_WITH_BEHAVIOR_NOT_RUN 또는 CHANGES_REQUESTED와 유한한 재현 근거·정확한 수정 범위. 검토 입력/자신의 finalpair 크기·SHA256, 실제 정적 명령과 결과, 미실행 항목/이유를 구분. 기존 원본 승인을 변경하지 않는다. PM은 자체 수신 후 상태 채택; 본인은 outgoing 메시지 없이 own final/local pair만 제출한다.

난이도 상: 서로 다른 언어 소비자의 신원·완전성·false-admission 위험. 요청 gpt-6.1-sol/high, actual 증거 없으면 unverified. 전송/착수/완료/채택 별도. runtime/userCommand false/fullQ0 NO_GO/Phase3 IN_PROGRESS/12AC NOT_RUN/PROOF BLOCKED/grants CONSUMED/failedPython UNKNOWN noRetry 유지.

설정/보안/권한/계정/Git/Commit/Push/배포/DB초기화/사용자 데이터 삭제 없음. 삭제 필요 없음; 꼭 필요한 승인된 내부 정확 대상은 휴지통만, 외부 삭제 명시승인, 휴지통 불가 보존. 다른 역할 변경과 모든 역사 증빙 보존.
