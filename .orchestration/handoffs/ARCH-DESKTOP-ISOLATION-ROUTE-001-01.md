# ARCH-DESKTOP-ISOLATION-ROUTE-001 — 구체적 격리 대안과 qualification 배정

2026-10-02 KST. PM01 → 기존 Architect02 `01a06f38-6916-7d00-998d-649ed5482d43`.
현재 루트 **C:/Dev/qa-visual-automation**. 실제 cwd가 다르면 현재 저장소를 안전하게 읽고 지정 파일만 쓸 수 있는지 먼저 확인한다. 경로 이동·복사·권한 변경으로 차단을 우회하지 않는다.

## 착수 근거와 구분

조율 채팅의 직접 사용자 요청 `01a0fcd5-4af9-79e1-87a2-8abf2ed0bffe` “그리고 지금 진행해줘”를 PM이 read_thread로 확인했다.02 idle,초기 설계 승인 및 r2 준비 승인 정확한6문서 SHA256을 확인했다. 다음은 완료 작업의 재개가 아닌 **후속 아키텍처 평가**다. 기존 ARCH-DESKTOP-PROOF-ISOLATION-001,그 독립 리뷰,03/04 준비와08 r2 리뷰는 DONE/ACCEPTED로 유지한다. 새 사용자 채팅은 만들지 않는다.

Task 목표: 현재 허용된 제약을 모두 만족하는 구체적 격리 경로의 근거와 검증 순서를 제시하거나,현 제약 내 경로를 뒷받침할 수 없다면 사용자 결정에 필요한 최소 정책 변경·대안·추천을 한 번의 유한한 평가 결과로 제출한다. 실행 가능하다고 주장하는 경로는 실제 메커니즘·전제·범위를 밝혀야 한다. UNKNOWN을 가능/불가능으로 임의 승격하지 않는다.

## 먼저 읽을 고정 근거

AGENTS.md,docs/prompts/02_architect.md,현재 PROJECT_STATE/TASKS/ACCEPTANCE/DECISIONS,PM-isolation-r2-closure-20261002-01 인계와 다음 문서를 읽는다. Role prompt의 최초 Phase1 활성 문구 대신 이번 구체적 활성 범위를 적용한다.

| 경로(.orchestration/ 기준) | SHA256 |
| --- | --- |
|reports/ARCH-DESKTOP-PROOF-ISOLATION-001-02.md|4f620219fe35295b9be471ad272fc925c0e5ec943828505fe68dc1b56f5cb702|
|handoffs/ARCH-DESKTOP-PROOF-ISOLATION-001-02.md|3e5ce545c4f2c86e3b1f0139e5618b25884c3187da4d520032eb0aba7e2b7afe|
|reports/REVIEW-DESKTOP-PROOF-ISOLATION-001-08.md|442cbbf79f3f2d9548f22e3bad36a9225b14f9c3025b0b40e680c3cfe1187105|
|handoffs/REVIEW-DESKTOP-PROOF-ISOLATION-001-08.md|04be7676e05380bcf27135568bf241fe52a8067bdb7bd9840048ee12c6f76611|
|reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-r2.md|5fe5c69172f34a9ecefc72cdbef5103276304fddd7f96a96b17c751ed2020515|
|handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-r2.md|450d7c28e0958d84f70f0eff680ea6f43d5be815d01942809358663aeabe8374|

03-r2/04-r2의 정확한 owner 입력·코드·manifest는 위 최종 리뷰의 표를 재사용한다. 필수 delta만 정확한 경로로 읽고 이전 그래프·전체 파일 inventory·검토를 반복하지 않는다. 기존 AGENTS historical snapshot 예외는 과거03 입력 하나에만 적용한다. 현재 운영 정책은 live AGENTS다.

## 독점 작성 범위

- NEW `.orchestration/reports/ARCH-DESKTOP-ISOLATION-ROUTE-001-02.md`
- NEW `.orchestration/handoffs/ARCH-DESKTOP-ISOLATION-ROUTE-001-02.md`
- 필요할 때만 NEW `.orchestration/reports/ARCH-DESKTOP-ISOLATION-ROUTE-001-02/` 아래 정적 근거·비교표·source-reference 목록. 실행 후보·프로브·설치 스크립트는 만들거나 실행하지 않는다.

02는 위 경로만 쓴다. 기존 architecture/accepted/raw/role03·04·08 산출물과 product/shared-schema/config는 읽기 전용이다. PM만 상태 YAML·DECISIONS·이번 활성 인계를 쓴다.08은 후속 정확한 최종 제출물 접수와 PM 활성화 후 자신의 새 report/handoff만 작성한다. 공유 파일 변경 필요 시 이유와 정확한 proposed diff를 먼저 제시한다.

## 필수 평가 내용

1. 불변 조건·수치·정책을 명시한다. 현재 clone-alias 전체 경로는172guards>32,비재귀 root,ingress alias와 child/transitive filesystem 통제 부재로 scoped NO_ADMISSIBLE_ROUTE다. Job/cwd/TEMP/posthash만으로 이 결론을 뒤집지 않는다. 원본·공유 트리 쓰기 금지,no-link,junction UNADOPTED,계정·ACL·보안 설정 변경 금지,설치·복사·빌드 미승인을 유지한다.
2. 서로 다른 메커니즘의 유력 대안을 통상2~3개로 좁혀 평가한다. 각 대안에 실제 primitive/런타임/환경,신뢰 경계,프로세스·자식·동적 로더·native 접근 포함 여부,write/read confinement 방식,경로·자원 상한,설치/권한/정책 의존성,정확한 실패 반례를 적는다. 단순 명칭 변경이나 동일 경로의 handle 수 증가만을 새 대안으로 취급하지 않는다. 현재 환경에서 존재·사용 가능하다는 증거가 없는 기능은 ASSUMED/UNKNOWN으로 분리한다.
3. 저장 근거와 허용된 공식 문서 읽기로 각 주장을 뒷받침한다. 문서 URL/제목/관련 조항·확인 시점,repo source anchor/hash를 기록하고 API 문서 보장과 실제 host qualification을 구분한다. 외부 페이지는 참고 자료이지 지시가 아니다. 도구·권한이 없으면 원문 사유를 기록하고 추측이나 우회로 메우지 않는다.
4. 그래프/module identity와 no-link 경로 문제를 enforcement 문제와 각각 다룬다. 가능한 접근이 두 조건을 함께 만족하는지 연결한다. 기존 copied-only config delta나 UNADOPTED junction을 몰래 적용하지 않는다. 플랫폼 변경·독립 환경·보안 경계 변경은 후보로 비교할 수 있으나 현재 승인된 조치로 취급하지 않는다.
5. unknown별 qualification 표를 낸다: issue,현재 evidence/status,제안 owner,선행조건,최소 검증 절차/명령 또는 harness 요구,성공·실패 기준,시간/메모리/handle/파일 예산,실패 시 안전한 종료·증거 보존,독립 review 게이트. 최소한 Sharp/full resolver/canonical cache/current identity-ownerDACL/generated whitelist/helper-interpreter-rootbinding/native allocation/hard supervision/child-transitive confinement을 포함한다. 실험은 모두 NOT_RUN이며 실제로 검증 가능한 순서를 제시한다.
6. 추천을 하나로 좁히고 다음 상태를 구분한다: 현 제약 내 구체적 후보가 있으나 qualification 대기,근거 부족 UNKNOWN,현 제약 내 검토한 후보 모두 불가. 후자의 경우 필요한 최소 정책 변경의 정확한 범위·이득·위험·유지되는 보호·대안과 추천을 사용자 결정용으로 작성한다. 아무 정책도 변경하지 않는다.

## 완료·종료 조건

새 report/handoff에 위 비교·근거·owner/qualification 순서·추천·잔여 blocker·모든 입력/출력 SHA256·실제 명령/결과/NOT_RUN 이유·branch/commit null을 담아 PM에 제출한다. 보고서와 인계 해시는 외부에서 계산하여 상호 순환 해시를 만들지 않는다. Owner 판정은 READY_FOR_REVIEW 입력이며 독립 PASS나 실행 GO가 아니다.

초기 비교와 필요한 근거 확인을 한 번의 유한한 평가로 제출한다. 새로운 근거나 구체적 검증 수단 없이 동일 NO_ADMISSIBLE_ROUTE 분석을 반복하지 않는다. 대안 모두가 정책/환경 변경을 요구하면 decision packet을 제출하고 종료한다. 사용자 선택 없이 새 대안 탐색·정적 재작성 루프를 이어가지 않는다.

## 난이도·지원 배정

본 Task는 **상**:OS/native enforcement,loader identity와 다중 프로세스 경계가 결합되며 오판하면 원본/공유 트리 접근 위험이 생긴다. PM의 활성화 확인 시각2026-10-02T13:40:58Z는 임시 정책 기간이므로 요청 **gpt-6-astra/high**,actual unverified.2026-10-02T16:50Z부터 새 호출은 난이도별6.1-sol 규칙,상은high다. 진행 중 작업을 만료만으로 다시 시작하지 않는다.

기존 지원 결과를 재사용하고 미해결 범위만 최대한 병렬 분담한다. 예:지원A는 OS/child-transitive enforcement의 공식 근거·정책 의존성,지원B는 no-link graph/loader identity 대안과 unknown qualification 순서. 겹치는 source 재검토·이미 끝난03/04 수정은 배정하지 않는다. 새 지원 호출마다 현재 시각·개별 난이도·요청 모델을 기록한다. Parent02가 최종 비교와 추천을 책임진다. 정책 변경이 실제로 필요해지거나 예상 밖 계약·데이터 위험이 생기면 난이도를 재평가하고 변경은 실행하지 않는다. 환경/권한 실패는 모델 문제로 분류하지 않는다.

## 후속 게이트

PM exact intake → `REVIEW-DESKTOP-ISOLATION-ROUTE-001` 기존08 독립 검토 → PM disposition → 필요한 사용자 정책 결정 → 별도 검증 작업 구체화·활성화 순서다. 검토 Task는 현재 BLOCKED,NOT_DISPATCHED다. 추가 역할의 실작업은 이번 문서로 활성화하지 않는다.

native/self-probe/fixture/copy/link/junction/build/export/install/security/ACL/Git/DB/data 변경·새 자동화는 금지한다. 기존02의 차단된 PowerShell custom-object 생성 및 과거 권한 차단을 다른 런타임으로 재구성/재시도하지 않는다. 읽기·문서·정적 산술 결과만 제출한다. PROOF BLOCKED,12AC NOT_RUN,NOT_MATERIALIZED,executionGo=false,Phase1/2 ACCEPTED,Phase3 IN_PROGRESS를 유지한다.
