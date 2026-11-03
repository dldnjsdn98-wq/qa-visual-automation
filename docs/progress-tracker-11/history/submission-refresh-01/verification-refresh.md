# 승인 대장·갱신 상태 새 범위 검증

2026-10-30 09:08 KST. 난이도 중/requested gpt-6.1-sol/medium/actual unverified. Owner 제출이며 독립 수락 아님.

## 변경·근거

PM이 `.orchestration/handoffs/PM-progress11-refresh-approval-policy-20261030-01.md`에 따른 새 UI 범위를 활성화했다. 상단 승인 대장, pending/미확인/이력 구분, 내부 리뷰 별도, 실제 파일 갱신시각·각 근거 기준·120분/5분 운영과 UNVERIFIED 한계를 추가했다. JSON state/schema/model/명시적 publisher를 제공한다. 브라우저 자동 파일 동기화·timer·app detector·approval subscription/권한 실행 기능 없음.

첫 변경 전 r1의17개 고정 파일·manifest를 history/submission-r1/에 원바이트 보존했다. r1 native smoke3개는 불변이며 start1CONSUMED/reload0/save0/종료 보고/실제native NOT_RUN이다. report 제목 교정으로 생긴 두 과거 버전은 PM catalog 판정을 따르며 더 수정·복원하지 않았다. 옛14PASS 및 r1집중6PASS는 새 결과로 승격하지 않았다.

명시적 authoring/publish 1회: `node docs/progress-tracker-11/publish-tracker.cjs`, terminal exit0. 09:04:19.632 KST HTML write/readback·state marker 성공. `tracker-publication-20261030000419632.json`. HTML57914bytes/SHA256 **1284adf3c0790d0bd5758d42c734cb5e2afb81e175fd18238e0018e07eb7ec48**, state SHA256 f2ef9ad8e5a9d0006b6a47b6eef08b806b6c41687c24be820886310e74cdfa9e. 현재 프로젝트 스냅샷은 과거08:24, 승인 대장 관측 기준09:00:39이다. 실제 write 성공과 현재 근거의 최신성은 구분한다.

## 집중 시험 실제 실행

고정 목적·명령 `node docs/progress-tracker-11/verify-refresh.cjs`, cwd root, 기존 Node v24.19.0·built-ins·순수 model/HTML script와 격리 DOM/storage 대역. 각 실행 전에 source/model/state/schema/publisher/harness pins와 환경·필요1/max2·소유 프로세스·종료를 dispatch JSON에 기록했다. 브라우저/하위 프로세스/서버/네트워크 없음.

1. 09:06:22.426 KST, terminal **exit1**, 8 PASS/1 FAIL. `verification-refresh-attempt-01.json`, `refresh-test-dispatch.json`. 실패는 시험이 발행+131분 뒤 재발행한 상태에서 원 기준+250분(새 기준+119분)을 ALREADY_COMPLETED로 기대한 시각 fixture 오류다. 실제 NOT_DUE는120분 미경과에 맞다. UI/model/state 수정 없이 이 원문 결과를 보존했다.
2. 119분은NOT_DUE,121분(+252)은ALREADY_COMPLETED를 각각 검사하도록 harness만 교정했다. `refresh-test-dispatch-02.json`에 새 harness hash 기록. **09:06:52.953 KST terminal exit0 / 9 PASS / 0 FAIL**. `verification-refresh-results.json`. 해당 사이클은2회로 종료했으며 추가 실행 없음. 실행 시 HTML/model/state는 처음과 동일하다.

9개 검사:

- 실제 state·상단 empty pending/내부2개 분리·근거/성공시각 표시.
- stable id/revision dedup·충돌 거부·해결/대체 이력 보존·중복 notification key 억제.
- UNKNOWN/미검증 출처는 actionable pending 제외, 상태 배열·잘못된 시각/타입 거부.
- 실제 HTML renderer의 상태 전이·이력 및 action/target/응답 경로를 안전한 텍스트로 표시.
-120분·앱 관측false/null·성공 기준UNKNOWN·단일 요청 병합/백로그 없음.
- 검증된 승인 사건은 즉시 요청 모델을 사용할 수 있고 내부 리뷰는 거부.
- 한 coalesced 요청을 한 완료 사건으로 보존, 입력 원본·승인 이력 보존, embedded JSON의 script 종료 구문 escape 및 artifact hash.
- machine schema 필드/enum·publisher 결과의 실제 HTML 해시·semantic digest 일치, 잘못된 성공 시각/근거 없는VERIFIED/marker 손상 거부.
- 사용자 메모1개/기존 KEY/근거14개 유지, 이전 수락된 storage critical section과 async save 함수를 byte-exact 비교해 보존. scheduler/permission 실행 API 부재.

실제 외부 JSON Schema 엔진·브라우저 layout/native storage·scheduler는 실행하지 않았다. JSON Schema는 문법 데이터로 읽고 model의 의미 검증을 사용했다. 정책 입력의 appRunningObserved=true는 관측 자료를 받는 함수 계약이며 앱 감지기가 구현됐다는 증거가 아니다.

## 미실행·후속

새 상단 레이아웃의 실제 브라우저 화면/overflow/클립보드/native Web Locks/2탭/preview/HTTP/file URL 모두 **NOT_RUN**. PM의 이번 source·대역 범위를 지켰다. 과거 desktop/mobile 캡처는 승인 대장 추가 전 화면이며 최신 UI 화면이라고 표시하지 않는다. 실제2시간 실행·앱 실행 감지·즉시 hook·no-catchup scheduler 보장 UNVERIFIED, 이 역할은 자동화 설정을 변경하지 않았다.

제품runtime/API/DB/native OCR/host/probe/소진시험·제품suite·설치/보안ACL/삭제/push/배포0. Phase3/actual02/DBclosure 변경 없음. PM에 고정 제출·기계자료 계약을 인계하고 최소 독립 검토를 조율한다. 새 실제 UI 화면 확인이 필요하면 현재 진짜 새 UI 범위에 대해 정확한 별도 결정이 필요하며 과거 native1회 retry로 취급/재사용하지 않는다.
