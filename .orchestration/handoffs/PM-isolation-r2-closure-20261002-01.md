# 격리 준비 r2 독립 승인 접수 및 후속 조건

2026-10-02 KST. PM01. 현재 루트 `C:/Dev/qa-visual-automation`.

## 결정과 증빙

기존 `REVIEW-DESKTOP-ISOLATION-PREPARATION-001`의 독립 정적 재검토 최종 판정을 접수했다. **정확히 고정된03-r2/04-r2 준비 수정과 그 영향 범위만 ACCEPTED**다. 초기 CHANGES_REQUESTED 보고서·인계, owner 원본·r2 산출물, 과거 실행·모델 기록은 보존한다.

| 증빙 | SHA256 | bytes |
| --- | --- | ---: |
| `.orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-r2.md` | `5fe5c69172f34a9ecefc72cdbef5103276304fddd7f96a96b17c751ed2020515` | 28041 |
| `.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-r2.md` | `450d7c28e0958d84f70f0eff680ea6f43d5be815d01942809358663aeabe8374` | 10105 |

PM은 문서 전체의 판정·범위·제약을 읽고 SHA256을 대조했다. 앱 관측은 기존08 「리뷰」의 turn `01a0fcb1-d227-76e1-a846-4da5d6b45e3b` completed/error null/idle이다. 메시지 전달, 검토 완료, PM 접수와 상태 반영을 각각 확인했다. 지원 에이전트 권고가 아닌08 부모의 최종 독립 판정을 채택한다.

| 기존 Task ID | 담당 | 현재 상태·완료 범위 | 당시 난이도·요청 모델 |
| --- | --- | --- | --- |
| PREP-DESKTOP-ISOLATION-CAPABILITY-001 |03 Backend|DONE;001·002 정적 보완 승인|001 상/gpt-6.1-sol high,002 문구 범위 하/gpt-6.1-sol low|
| PREP-DESKTOP-ISOLATION-MANIFEST-001 |04 Frontend|DONE;003 정적 보완 및 최종 인계 승인|r2 중/gpt-6.1-sol medium;publication 재개 gpt-6-astra high|
| REVIEW-DESKTOP-ISOLATION-PREPARATION-001 |08 리뷰|DONE;정확한 양쪽 제출물에 대한 독립 재검토 ACCEPTED|상/gpt-6-astra high;상태·동작 경계 결합 검토|
| PROOF-DESKTOP-EXPORT-001 |04 Frontend|BLOCKED;후속 실행 미배정|기존 난이도·모델 기록 유지|

모든 실제 적용 모델은 unverified다. 모델 임시 정책은2026-10-03 01:50KST 미만 새 호출에 Astra/high,그 시각부터 새 호출만 기존6.1-sol 난이도 규칙으로 복귀한다. 완료된 작업·과거 결과를 소급 변경하지 않는다.

## 지적별 종료 범위

- R08-ISOLATION-PREP-001 CLOSED: callback 전에 시도 표시,자원별 최대1회 release,primary/cleanup 별도 보존과 cleanup-only STOP의 source 연결을 승인했다. native 동작과 강제 중단 복구를 입증한 것은 아니다.
- R08-ISOLATION-PREP-002 CLOSED:65536은 반환된 descriptor의 수용·복사 한도라는 명확한 주장으로 수정했다. 선행 GetSecurityInfo native allocation 상한은 UNQUALIFIED다.
- R08-ISOLATION-PREP-003 CLOSED:exact6prefixmap/schema/path-depth/safe-integer residual/formula 검증 및 호출 연결을 승인했다. 실제 생성된 하위 경로와 filesystem 격리는 검증되지 않았다.

새 필수 finding은 없다. TASKS의 세 작업 현재 상태와 review_result를 갱신하며 초기 `final_submission_20261001.result: CHANGES_REQUESTED`는 유지한다. 과거 날짜의 OPEN/READY_FOR_REVIEW/IN_PROGRESS 기록은 당시 관측이며 현재 최종 판정으로 대체된다. Phase1/2 ACCEPTED,Phase3 IN_PROGRESS,12 desktop/P3 AC NOT_RUN은 그대로다.

## 남은 blocker와 다음 순서

현재 전체 clone-alias 경로는 확인된 제약 아래 **NO_ADMISSIBLE_ROUTE**다. 172개 lifetime guard가32한도를 넘고,root 보호는 비재귀적이며,대상 handle·Job·cwd·TEMP·posthash는 ingress alias와 child/transitive filesystem 접근을 통제하지 못한다. 이는 Windows 전체의 불가능성 주장이 아니다.

다음 실행은 다음 조건을 순서대로 충족해야 한다.

1. Architect02의 기존 책임 범위에서 현재 제약을 유지하는 구체적 admissible route와 qualification 범위를 정리해야 한다. PM이 그 범위·기존 Task 재사용·파일 소유권을 먼저 확정한다. 이번 인계로 대기 작업을 자동 활성화하지 않는다.
2. Unknown Sharp/full resolver/canonical cache/current identity-owner DACL/generated whitelist/helper-interpreter-root binding/allocation-supervision 등의 미확인 조건을 누가 어떤 증거로 닫을지 명시한다. 사용자 보안·데이터 정책을 바꾸는 선택은 별도 제품 결정이 필요하다.
3. 구체적 native/fixture 실행 범위를 독립 검토하고 PM이 명시적으로 활성화해야 한다. 조건이 충족되기 전에는 no-link,junction UNADOPTED,NOT_MATERIALIZED,executionGo=false,PROOF BLOCKED를 유지한다.
4. 그 후에만 실행 결과와 실제 Web/desktop 증빙을 기준으로 Acceptance를 판단한다. 이번 정적 승인을 Phase3 승인이나 실행 테스트 PASS로 전환하지 않는다.

## 검사 귀속과 소유권

Owner03의21fake와04의76static 사례는 이전 owner 실행 증거다.08은 저장 결과와 source의 일치를 검토했으며 사례를 재실행하지 않았다. 이번 PM도 owner 코드·native·fixture·copy·build·export 테스트를 실행하지 않는다. 미실행 사유는 승인된 정적 접수 범위와 별도 실행 게이트 유지다.

PM만 PROJECT_STATE/TASKS/ACCEPTANCE/DECISIONS와 이 인계를 수정한다. 지원 Sagan은 새 PM 상태 검사기 `.orchestration/reports/PM-isolation-r2-closure-check-20261002-01.py`만 작성한다. 복잡도 중,현재 정책에 따른 gpt-6-astra/high 요청,actual unverified.03/04/08 역할 산출물·고정 인계·사용자 변경은 수정하지 않는다. 상태 검사 실행 명령·결과와 통지 결과는 PM 접수 기록에 별도로 남긴다.

원격 push·배포·데이터 삭제·DB 초기화·ACL/보안 설정 변경·새 사용자 채팅·자동화 생성·Commit은 수행하지 않는다.
