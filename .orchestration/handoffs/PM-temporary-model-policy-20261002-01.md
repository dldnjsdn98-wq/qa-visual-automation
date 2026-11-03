# 임시 모델 정책 및 중단 작업 재개

2026-10-02 KST. PM01, current root C:/Dev/qa-visual-automation. Branch/commit null/null.

조율 스레드의 직접 사용자 요청01a0fc9e-01df-7c02-bb2a-027973e5ecb9와 확인01a0fc9e-8704-7762-b09c-fca2371aefbc를 PM read_thread로 확인했다. 사용자가 확인한 종료 시각은 2026-10-03 01:50:00 Asia/Seoul = 2026-10-02T16:50:00Z. PM 현재 시각 확인은 2026-10-02T12:38:37Z였다.

종료 시각 미만의 신규·재개 호출은 모두 gpt-6-astra/high를 요청한다. 만료부터 새 호출은 gpt-6.1-sol의 최상xhigh/상high/중medium/하low로 자동 복귀한다. 진행 중인 작업을 모델 변경이나 만료만으로 중단하지 않는다. 난이도·과거 요청값·actual 기록은 보존하고 actual은 확인 가능한 증거가 없으면 unverified다. 도구에 요청값을 전달한 사실과 실제 적용은 별개다.

AGENTS.md에 이 임시 우선 규칙을 추가했다. 기존 지침 원문4986bytes를 `.orchestration/reports/PM-temporary-model-policy-20261002-01/AGENTS-before.md`에 보존했고 SHA2568bfd85f93dccae1efb8a8aac5ff4ef810ab1045df179d5426133057be6ce761e 일치를 확인했다. Backend03 r2의 input-pins.json이 기록한 AGENTS 해시는 이 역사적 원문에 해당한다. 새 정책으로 live AGENTS가 바뀌는 것은 승인된 지침 변경이며 owner 산출물 변조가 아니다. 기존 owner 입력 manifest와 보고서를 수정하거나 과거 테스트를 재실행해 해시를 덮지 않는다. 새 PM 검사/독립 검토는 원래 입력은 보존 스냅샷으로, 현재 운영 지침은 live AGENTS로 구분한다.

Frontend04 기존 turn01a0f7ea-9e6d-7fe0-b8d3-41ee7c4ad1ec interrupted/notLoaded 확인. r2 report와 package-index는 존재하지만 paired handoff는 없다. 저장 보고서는 이전 medium/gpt-6.1-sol/medium 실행 및76static cases(69rejections+6normal+1synthetic)의 증거다. 이 결과를 새 Astra 실행 결과로 소급 변경하지 않는다. 기존 패키지/지원 결과를 확인하고 부족한 최종 인계·readback·해시 제출만 기존 scope로 완료하도록 같은04에 재개한다. 이미 통과한 generator/validator/writer를 모델 변경만으로 재실행하지 않는다. final 제출이 완성돼 있으면 파일을 다시 생성하지 말고 정확한 pins를 인계한다.

정책 통지는 기존 승인 역할02/03/04/05/06/07/08(「리뷰」)/09/10에 보낸다. 04만 별도로 이미 승인된 미완료 r2 작업을 재개하며, 다른 역할은 통지 확인 외 실작업을 활성화하지 않는다. 특히03 READY_FOR_REVIEW와08 r2 BLOCKED는 유지한다. 기존 legacy「8 Review」는 실제 담당08이 아니므로 중복 배정하지 않는다. 역할10에는 Git/commit/push 권한을 주지 않는다.

PM 단일 작성 상태와 old evidence를 보존한다. REVIEW-DESKTOP-ISOLATION-PREPARATION-001 r2는 bothfreshRFR/pins/PM검증/가용성/명시 활성화 전까지BLOCKED. current no-link, junctionUNADOPTED, PROOFBLOCKED, Phase1/2ACCEPTED, Phase3IN_PROGRESS,12ACNOT_RUN,필수3findingsOPEN 유지. native/selfsample/fixture/copy/build/ACLsecurity/Git/data 작업 미활성화.

전달 성공·실제 재개·완료는 TASKS/PROJECT_STATE의 도구 확인 기록으로 각각 남긴다. 만료는 이 명시적 호출 시각 규칙으로 적용하며 새 자동화나 채팅을 만들지 않는다.
