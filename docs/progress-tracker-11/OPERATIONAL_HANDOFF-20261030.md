# 역할11 — 진행 기록 페이지 운영 인계

2026-10-30 Asia/Seoul. PM의 문서 전용 후속 배정으로 작성했다. 난이도 하/requested gpt-6.1-sol/low, actual unverified. 이 문서가 **최신 운영 진입점**이며 기존 고정 HANDOFF.md·25개 제출·HTML/state/초안/코드/history는 바꾸지 않았다. 이 문서 작성에 publish/inspect/브라우저/runtime/시험 실행은 없다.

## 목적·소유권·현재 결과

사용자 요청: 한국어 단일 로컬 HTML에 프로젝트 단계·역할·상태·시간순 기록, 메모 추가/수정·검색·필터, 브라우저 저장·JSON 백업/병합, 인계 MD 다운로드·재개 프롬프트, 사용자 승인 대장과 갱신 기준/지원 한계를 제공한다. 외부 CDN·계정·DB 없이 동작하며 삭제·권한 부여·명령 실행 기능은 없다.

기존11 writer만 C:/Dev/qa-visual-automation/docs/progress-tracker-11/을 수정한다. 조율자는 읽기/사건 전달, PM은 공유 상태/승인 intake를 소유한다. 다른 역할 소스·PM 공유 상태는 변경하지 않았다. 원본11 채팅은 `01a189f4-f527-7280-b1c6-ced6e8798be1`, PM은 `01a06f36-8c18-7e01-8783-34f726415b9b`, 조율자는 `01a0d49d-f040-7e93-954c-25fcebdae0a8`이다. 이번 작업에서 새 채팅·agent·자동화 생성/설정 변경·push/배포/삭제/ACL 변경은 하지 않았다.

**구현·관련 소스/대역 보완 및 새 화면 표시·소유 preview 종료 증거는 각 범위로 독립 수락·PM 채택됐다.** 프로젝트 전체 Phase3, native 저장·실제 스케줄러 수락을 뜻하지 않는다. 소유 실행은 모두 종료 결과가 관측됐으며 미확인 프로세스를 다른 실행으로 덮지 않는다. 전역 host/tree 종료를 조사·보장한 것은 아니다.

## 사용자 사용법과 보관

- HTML: `C:/Dev/qa-visual-automation/docs/progress-tracker-11/index.html`. ‘기록 추가’와 내 기록의 ‘수정’을 사용한다. 검색/상태·역할 필터/정렬, 역할 카드로 기록을 찾는다.
- 사용자 기록은 localStorage `qa-visual-progress-11:v1`이며 PM 상태 파일과 동기화되지 않는다. 같은 origin의 이 버전 참여 페이지는 Web Locks로 저장을 직렬화한다. 미지원/거부/손상·외부 변경 감지 시 메모리 전용/미저장·JSON 백업 안내로 전환한다. 외부 도구·구버전 writer까지 막는 보장은 없다.
- JSON 백업/가져오기는 사용자 기록을 병합한다. 중복은 제외, 같은 ID의 다른 내용은 복사본이며 기존 기록 삭제 없음. 사용자 저장1MiB·500개, 파일2MiB 한도. 브라우저/프로필/파일 위치가 달라지면 기존 저장이 보이지 않을 수 있다. 평소 JSON 백업을 보관한다.
- ‘인계 MD 내보내기’는 다운로드 초안이며 프로젝트 MD를 덮어쓰지 않는다. 실제 담당자는 프로젝트 인계를 직접 갱신하고 전체를 읽어야 한다.
- HTML은 생성 당시 상태를 내장한다. 원본 PM 파일·별도 JSON을 자동으로 fetch하지 않는다. 담당자가 파일을 새로 발행한 뒤에는 페이지를 다시 열거나 새로고침해야 새 스냅샷을 볼 수 있다. 사용자 메모의 ‘완료’는 PM 수락이나 제품 승인을 바꾸지 않는다.

## 감시자가 읽을 정확 파일과 성공 조건

모든 경로의 앞부분은 `C:/Dev/qa-visual-automation/docs/progress-tracker-11/`이다.

|역할|파일|
|---|---|
|발행된 기계 상태|tracker-state.json|
|발행 상태 schema|tracker-state.schema.json|
|발행된 HTML|index.html|
|다음 내용 초안 — publication 금지|tracker-input.json|
|초안 schema|tracker-input.schema.json|
|다음 UI 초안|tracker-template.html|
|엄격한 의미/이력·결합 검사|tracker-model.cjs|
|명시적 발행/읽기 전용 검사|publish-tracker.cjs|
|전체 조율 계약|COORDINATOR_CONTRACT.md|

마지막 실제 페이지 파일 갱신 기준은 published state의 `publication.lastSuccessfulContentUpdateAt`이다. 현재 값은 **2026-10-30T00:04:19.632Z (09:04:19.632 KST)**다. 실제 HTML은57914bytes/SHA256 `1284adf3c0790d0bd5758d42c734cb5e2afb81e175fd18238e0018e07eb7ec48`, state2664bytes/SHA256 `f2ef9ad8e5a9d0006b6a47b6eef08b806b6c41687c24be820886310e74cdfa9e`다. 이번 소스 보완·문서·화면 관측을 새 페이지 발행 시각으로 기록하지 않았다.

신뢰에는 **전체 publicationBinding**이 필요하다: 실제 HTML hash, 안전한 JSON 추출, HTML 내장/외부 전체 내용과 publication 시각·revision·sourceDigest, 내용 digest를 함께 대조한다. 내장 artifactSha256만 self-hash 자기참조를 피하려고 제외한다. 정상 형식 시각/revision만 바뀌어도 UNKNOWN/오류다. 해시 하나가 맞는 것만으로 새 성공 시각을 신뢰하지 않는다. 이는 당시 산출물 일관성 확인이며 PM 최신 사실·전역 승인 부재·서명/인증의 증명은 아니다.

읽기 전용 계약 명령은 프로젝트 root의 `node docs/progress-tracker-11/publish-tracker.cjs --inspect`다. CURRENT이면 검증된 기존 시각/revision/hash, 실패면 UNKNOWN/exit2다. **이 문서 작성에서는 실행하지 않았다.** 실제 도구 차단이면 원문·대상·이유를 보고하고 같은 호출/다른 런타임으로 우회하지 않는다.

`projectSnapshotAt`은 프로젝트 근거 **08:24 KST**, `approvalEvidenceCutoffAt`은 승인 대장 관측 **09:00:39 KST**다. 실제새근거 없이 현재시각으로 올리지 않는다. 이후 native 중단 intake 수락은 이 cutoff 뒤 사건이므로 당시 internal UNKNOWN을 역사 오류로 고치지 않는다. 새 maintenance가 정당하게 그 근거를 읽을 때 별도 기록한다.

## 조율·갱신 절차

1. 조율자는 검증된 성공 시각·근거 기준·pending 상태를 읽고 기존11에 정확한 사건/갱신 요청을 보낸다. 직접 published state를 draft처럼 수정하거나 동시에 파일을 쓰지 않는다. 11이 작업 중이면 한 최신 요청으로 병합해 안전한 경계를 기다린다.
2. 11은 새 저장 근거를 읽고 **초안 input/template**을 갱신한다. 프로젝트 사실을 바꿀 때 template의 SNAPSHOT/역할/기록과 input의 projectSnapshotAt를 함께 실제근거에 맞춘다. approval 사건은 stable id/revision으로 merge하고 역사를 보존한다.
3. 필요하면 순수 enqueueRefresh 모델을 초안+기존 publication 후보에 적용하고 contentInput으로 publication을 제거해 초안에만 저장한다. 이것은 앱 감지나 scheduler 실행이 아니다.
4. 명시적 publish는 기존 published HTML/state 결합을 먼저 검증한다. 불일치면 초안을 읽기 전 UNKNOWN/오류, **자동 repair/rollback/새 시각으로 정상화하지 않는다**. 정상 baseline+같은 초안은 NO_CHANGE/쓰기0/기존시각 보존이다.
5. 실제 새 초안 발행은 HTML write/readback → 초안 정규화 readback → published marker write/readback/전체 결합 → 새 결과 기록 순서다. 어느 실패도 SUCCESS로 보고하지 않는다. 여러 파일의 crash-safe 트랜잭션은 아니며 부분 write 뒤 상태는 UNKNOWN일 수 있다. 복구는 검증 근거와 별도 정확한 수정 범위로 처리한다.
6. 실제 전달 성공·파일 반영 성공·브라우저 수신·독립 수락을 구분해 PM/조율자에 인계한다. 과거 소진 시험을 reset하거나 변함없는 통과 suite를 반복하지 않는다. 새 수정/새 목적은 고정 입력·정확 명령·소유/종료·필요1/max2 등 현행 지침을 따른다.

## 사용자 승인 대장

sourceVerified인 최신 user_approval/awaiting이며 action/target/risk/responsePath가 UNKNOWN이 아닌 경우만 pending이다. 내부 review는 별도, 부족한 정보는 미확인이다. 현재 관측 자료의 user 승인0은 ‘확인된 대기 승인 없음’과 기준시각으로 표시하며 전역 요청이 없다는 보장이 아니다.

사건 필드는 id/revision/kind/status/observedAt/action/target/command/reason/risk/sourceThread/responsePath/sourceVerified/evidence다. 모르는 것은 UNKNOWN, 검토된 정확 명령이 없으면 command도 UNKNOWN이다. 명령·응답 경로는 텍스트이며 권한 부여/실행 버튼이 아니다. 비밀·credential은 기록하지 않는다.

같은 id/revision/내용은 중복 제외, 같은 id/revision의 다른 내용과 역순 revision/시각·kind 변경은 거부한다. resolved/superseded는 최신 pending에서 빠지되 과거 awaiting은 남는다. notificationKey=id:revision은 중복 방지용 추천 키일 뿐 전달 성공이 아니다. 조율자는 실제 전달 결과를 구분해 기록한다.

## 2시간·즉시 운영의 미해결 지원 한계

조율자가 보고한 설정은 **기존5분 heartbeat prompt 갱신만**이다. 별도2시간 scheduler/app-running detector/global approval subscription은 없다. tick에서 마지막 성공 후120분을 판단하는 운영이며 지연될 수 있다. PM이 현재 턴에서 승인 요청/해결을 관측해 전달한다는 절차도 전역 즉시 hook이 아니다.

appRunningDetection/instantApprovalSubscription/noCatchupSupport는 **UNVERIFIED**다. HTML timer·탭 열림·일반 active flag를 실제 앱 실행 감지/파일 자동 갱신 보장으로 사용하지 않는다. appRunningObserved=true 입력은 실제 관측 자료를 받는 계약이며 감지기 구현 증명이 아니다. 근거가 없으면 null/UNKNOWN으로 두며 함수는 queue하지 않는다.

순수 요청 모델은 최대 한 pending에 최신 요청을 병합하고 coalescedIds를 보존한다. 누락 시간대별 실행 backlog를 만들지 않으며 발행 시 한 완료 사건으로 남긴다. 이 로컬 함수의 검증을 실제 scheduler no-catchup 보장으로 확대하지 않는다. 이 지원 한계는 여전히 운영 제약이며 완료 PASS가 아니다.

## 수락·실제 검증·소진 이력

|근거|수락/실행 범위|
|---|---|
|REVIEW-PROGRESS-11-20261030-01-r1|JSON status·참여 writer 저장 직렬화 소스/기록 대역 한정 수락. focused6PASS|
|verification-refresh-results.json|승인/내부/UNKNOWN/ID이력/queue/내장자료 대역9PASS. 첫8PASS1FAIL의119/121분 fixture 교정 보존, 해당 cycle2/2 종료|
|REVIEW-PROGRESS-11-publication-binding-20261030-01|R001 CLOSED_SOURCE_AND_RECORDED_IO_DOUBLES. focused7PASS. 첫2PASS5FAIL의 canonical시각 초안 교정/원문 보존, 해당 cycle2/2 종료|
|REVIEW-PROGRESS-11-refresh-layout-result-20261030-01|**새 화면 표시·정확 소유 preview 종료 증거만 수락**, PM whole-read/hash 채택. source/IO 대역 수락과 별도|

독립 보고서는 `.orchestration/reports/`, matching handoff는 `.orchestration/handoffs/`에 같은 파일명.md다. owner 상세는 verification-r1.md / verification-refresh.md / verification-publication-binding.md / refresh-layout-report.md와 각 결과 JSON이다. 정상 발행·실패 원문·이전 제출은 history에 보존했다. 과거14/6/9/7 통과를 새 미실행 시험으로 기록하지 않는다.

최신 실제 CUA 화면은 refresh-layout-capture.jpg. 기존tab'1'/originhttp://127.0.0.1:8761/path'/'/빈query·credentials/#main별도 확인 후 reload1/details1/capture1,1730ms였다. 승인0/내부2/성공09:04·프로젝트08:24·승인09:00, 전체15·내기록1, viewport527/scrollWidth512, 페이지 error/warn0을 확인했다. Node session98769에 Ctrl+C1회 뒤 terminalexit1로 소유 종료를 관측했다. exit1을0으로 바꾸지 않으며 전역/tree 종료 보장은 아니다. save/download/nativeLockTest/file/newtab/publish0였다.

이전 native-save smoke는 전체URL의 #main을 잘못 비교한 owner guard 오류로 **start1 CONSUMED/reload0/save0/저장 NOT_RUN**이다. session30201의 소유 종료가 수락됐고 재시도/리셋0이다. 새 readonly layout은 다른 실제목적이며 그 native 권한을 재사용하지 않았다. r1-native-smoke-*3파일/과거 제목 번역 두 버전은 불변, 정정은 새 delta로 남긴다.

**남은 NOT_RUN:** 수정 후 실제 native 저장/Web Locks 다중탭·file origin·장기보존·다중브라우저·최신desktop 반응형·실제OS 장애 재현. 내장 브라우저 file: 정책 차단도 보존하며 재접근/다른 브라우저 우회하지 않는다. 제품runtime/API/DB/native OCR/host/probe/소진시험은 실행하지 않았다. actual01 FAIL/DBclosureUNKNOWN/actual02 NOT_AUTHORIZED/Phase3 BLOCKED를 이 페이지 수락으로 바꾸지 않는다.

## 다음 작업·긴 대화 이관

현재 새 구현·시험을 반복할 일은 없다. 실제 새 PM 근거/승인 사건/정당한 갱신 요청이 오면 위 계약과 범위로 maintenance한다. 미검증 scheduler/native 문제를 완료로 숨기거나 무변경 재실행하지 않는다.

HTML 복사 프롬프트는 고정 HANDOFF.md를 참조한다. 실제 다음 채팅 인계에는 **이 최신 문서 절대경로도 반드시 추가**한다. 현재 operational 문서만 새로 썼으며 고정 HTML의 프롬프트나 HANDOFF를 소급 수정하지 않았다.

맥락 유지가 어렵거나 실제 컨텍스트 경고가 생기면 안전한 경계에서 필요한 최신 MD delta를 실제 작성·전체 읽기 확인한다. 목적/사용자 요구/경로·pins/완료·진행·잔여/실제검증·NOT_RUN/차단·소진/모델요청·actual/originalID/재개 첫 단계를 포함한다. 필요한 때만 같은 프로젝트에 ‘11.진행상황 기록 페이지 · 이어서 N’을 만들고 최신 MD 경로와 정확 잔여 범위를 넘긴다. 원본은 수정을 멈추며 동시 writer/중복 실행/자동 삭제·아카이브 없음. PM이 실제 전달·착수·완료와 registry/감시 ID를 따로 갱신한다. 이 작업에서 새 채팅은 만들지 않았다.

현재 운영 재개 프롬프트:

    역할11 진행 기록 페이지 maintenance를 이어 주세요. 먼저 C:/Dev/qa-visual-automation/docs/progress-tracker-11/OPERATIONAL_HANDOFF-20261030.md와 live AGENTS.md를 읽으세요. 기존 HANDOFF.md는 고정 source checkpoint입니다. 실제 새 근거/요청과 현행 PM 소유권·진입조건을 확인하고 남은 범위만 수행하세요. 소스/IO 대역 수락, readonly 화면 수락, native NOT_RUN과 소진 권한을 구분하세요. published state와 draft를 혼동하거나 불일치를 자동 repair하지 마세요. PM 공유·다른 역할 변경/권한차단 우회/삭제·ACL·push·배포/DB·host 실행은 하지 마세요. 새 승인·모델 변경만으로 작업을 중복 생성하지 마세요.

필요한 삭제가 현재 scope에 없으므로 정리하지 않는다. 향후에도 정확 프로젝트 경계/대상 확인·휴지통 정책과 외부 삭제 별도 허락을 지키며 영구 삭제하지 않는다. 실제 권한 차단은 정확 대상·원문·위험을 보고하고 우회/동일 요청 반복을 하지 않는다.
