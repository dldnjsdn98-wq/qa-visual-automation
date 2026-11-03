# 역할11 갱신·승인 자료 인계 계약

2026-10-30 09:28 KST 보완. 이 폴더는11 writer 전용이다. **발행된 기록과 다음 초안은 별개**다. 조율자는 아래 자료를 읽고 기존11 채팅에 갱신/승인 사건을 전달한다. 직접 동시 쓰기·새 타이머/서비스/권한 설정은 하지 않는다.

## 정확한 기계 가독 경로

- 상태: `C:/Dev/qa-visual-automation/docs/progress-tracker-11/tracker-state.json`
- JSON Schema: `C:/Dev/qa-visual-automation/docs/progress-tracker-11/tracker-state.schema.json`
- 다음 내용 초안: `C:/Dev/qa-visual-automation/docs/progress-tracker-11/tracker-input.json` (publication 필드 금지), schema `tracker-input.schema.json`
- 다음 UI 소스 초안: `C:/Dev/qa-visual-automation/docs/progress-tracker-11/tracker-template.html` (발행된 index.html 직접 편집 대신 사용)
- 추가 의미 검사/순수 갱신: `C:/Dev/qa-visual-automation/docs/progress-tracker-11/tracker-model.cjs`
- 명시적 파일 생성: `C:/Dev/qa-visual-automation/docs/progress-tracker-11/publish-tracker.cjs`
- 현 HTML: `C:/Dev/qa-visual-automation/docs/progress-tracker-11/index.html`

스키마는 로컬 명세다. 원격 URL에서 내려받거나 서버에 자료를 전송하지 않는다. 실행 시 model의 엄격한 필드·시각·이력 검사를 사용한다. 외부 JSON Schema 엔진의 실행 검증은 NOT_RUN.

## 갱신 성공과 freshness

감시 기준은 발행된 tracker-state.json의 `publication.lastSuccessfulContentUpdateAt`이다. 브라우저 열린 시간·localStorage 메모 수정·heartbeat 설정시각을 이 값으로 기록하지 않는다. 실제 HTML hash + 전체 내장/외부 상태(발행 시각·revision·sourceDigest 포함) + 내용 digest가 모두 맞아야 신뢰한다. HTML 내장 상태에서 artifactSha256만 제외하는 이유는 HTML 자체 hash의 자기참조를 피하기 위해서다. 형식이 정상인 시각/revision 변조도 불일치면 UNKNOWN이다. 해시 하나가 맞는 것만으로 새 성공 시각을 신뢰하지 않는다.

읽기 전용 확인은 `node docs/progress-tracker-11/publish-tracker.cjs --inspect`. 쓰기 없이 CURRENT/정확 시각·revision/hash를 반환하며 불일치/손상은 UNKNOWN과 exit2다. 이 신규 CLI를 이번 작업에서 실제 재실행하지 않았고 주입 I/O로 해당 제어 경로를 시험했다. model의 publicationBinding을 직접 사용해도 같은 조건이다.

`projectSnapshotAt`은 기존 PM 프로젝트 근거의 기준시각(08:24 KST), `approvalEvidenceCutoffAt`은 승인 대장에 실제 관측·반영한 자료의 기준시각이다. 페이지를 새로 생성해도 이 기준을 근거 없이 현재시각으로 바꾸지 않는다. `contentRevision`은 내용 변경 버전이며 소진 시험 권한 ID가 아니다.

11은 tracker-input.json과 tracker-template.html만 다음 초안으로 갱신한다. 발행된 tracker-state.json/HTML은 초안으로 직접 고치지 않는다. 프로젝트 근거를 새로 읽었다면 template의 SNAPSHOT/역할/기록과 input의 projectSnapshotAt를 함께 근거에 맞게 갱신한다. 단순 tick은 근거 기준시각을 임의로 올리는 이유가 아니다.

프로젝트 root에서 `node docs/progress-tracker-11/publish-tracker.cjs`를 명시 실행하면 **기존 발행 HTML과 상태의 결합을 먼저 검증**한다. 여기서 실패하면 초안도 읽기 전에 오류/UNKNOWN이며 복구 발행으로 정상화하지 않는다. 정상 baseline에서만 별도 초안의 새 내용/UI를 발행한다. 초안에는 성공 시각·revision을 공급할 수 없다. 두 초안이 실제 내용/UI와 같으면 NO_CHANGE/쓰기0/시각 보존이다.

JSON을 안전하게 내장하고 script 종료 구문·마커를 이루는 slash 등도 escape한다. HTML write/readback → 초안 정규화 write/readback → 마지막 published marker write/readback/전체 결합 검증 → 새 결과 기록 순서다. 어느 단계에서 오류가 나도 SUCCESS를 반환하지 않는다. 새 marker 시각은 그 성공한 작업의 시작시각이다. 이 작업은 브라우저 수신·PM 수락·native 검증을 뜻하지 않는다.

여러 파일의 crash-safe 트랜잭션이나 전원 차단 보장은 없다. 일부 write 후 실패하면 실제 부분 변경/종료는 미확인일 수 있으며 성공을 보고하지 않는다. 중간 실패/불일치는 UNKNOWN이고, 다음 실행도 손상 baseline을 거부한다. 자동 rollback·repair·삭제는 없다. 이전 제출은 history에 보존하며 단일 writer·안전 경계를 따른다. 복구는 검증된 자료와 별도 정확한 수정 범위로 다루며 실패를 새 성공으로 정규화하지 않는다.

## 2시간/즉시 운영과 지원 한계

- 확인된 설정 근거는 조율자가 **기존5분 heartbeat prompt만 갱신했다는 보고**다. 별도2시간 scheduler·app-running detector·전역 approval subscription은 없다.
- 따라서 기존 tick에서 마지막 실제 성공 갱신 이후120분 조건을 판단하는 운영이며 지연될 수 있다. `appRunningDetection`, `instantApprovalSubscription`, `noCatchupSupport`는 모두 UNVERIFIED다. HTML timer·브라우저 탭 열림·generic active flag로 Codex 실행이나 누락 실행 방지를 증명하지 않는다.
- 새 승인 요청/해결은 PM이 현재 턴에서 관측하고11에 전달하는 운영이다. 실제 전역 이벤트 hook·즉시성 보장은 없다. 관측·전달·파일 반영의 시간은 구분한다.
- `enqueueRefresh(state,request)`는 운영 모델일 뿐 scheduler가 아니다. request는 id/observedAt/reason/appRunningObserved/approvalKey의 정확한 구조다. 앱 실행이 실제 관측됐다고 명시된 true 입력만 queue하며 false/null이면 queue하지 않는다. 그 입력 자체가 앱 감지기의 구현 증거가 되지는 않는다.
- interval은 성공 기준이 있고120분을 경과했을 때만 queue한다. 새 승인 사건은 검증된 user_approval의 id:revision을 참조해야 즉시 queue할 수 있다. 내부 리뷰는 승인 사건으로 위장할 수 없다.
- queue는 `refresh.pending` 최대 한 개이며 새 요청을 병합한다. 빠진 시간대별 backlog를 만들지 않는다. `coalescedIds`로 합쳐진 요청을 보존하고 성공 발행 시 `refresh.completed` 한 사건으로 남긴다. 이는 로컬 데이터 함수의 검증된 정책이며 실제 scheduler의 no-catchup 지원은 계속 UNVERIFIED다.

## 승인 사건의 구조·전이

`events`는 기존 사건을 지우지 않는 이력이다. 필드는 schema에 정의된 id/revision/kind/status/observedAt/action/target/command/reason/risk/sourceThread/responsePath/sourceVerified/evidence다. 시간은 canonical UTC ISO이며 정확 원문을 모르는 값은 `UNKNOWN`이다. command는 검토된 정확 명령이 없으면 UNKNOWN으로 남기며 임의 실행 명령을 만들지 않는다.

- kind: user_approval 또는 internal_review. 내부 검토는 상단 사용자 대기에 넣지 않는다.
- status: awaiting → resolved 또는 superseded/unknown. 변경은 같은 stable id의 더 큰 revision을 **추가**한다. 과거 awaiting은 이력에 남고 최신 resolved/superseded는 pending에서 빠진다. 시간 경과·generic active flag로 상태를 바꾸지 않는다.
- stable id/revision/내용이 같으면 mergeEvent가 중복 제외하고 notificationKey=null을 반환한다. 같은 id/revision의 다른 내용은 충돌로 거부한다. 낡은 revision·역순 시간·kind 변경도 거부한다.
- 실제 pending 표시는 최신 user_approval + awaiting + 출처 확인true + action/target/risk/응답경로가 UNKNOWN이 아닌 경우만이다. 부족한 정보는 별도 미확인 표시다. 현재 입력 자료에 사용자 승인 사건은0개이므로 ‘확인된 대기 승인 없음’과 기준시각을 보여준다. 전역 요청 부재 보장이 아니다.
- `notificationKey=id:revision`은 조율자의 중복 방지용 **추천 키**다. 반환됐다고 알림 전달 성공이 아니다. 조율자는 실제 전달 결과를 구분해 기록해야 한다. HTML은 알림·승인·명령 실행 API를 호출하지 않는다.

PM은 새 실제 승인 사건의 안정 ID/변경 revision, 정확 동작·대상·위험, 원 요청 채팅과 실제 제품 승인/응답 경로, 관측시각 및 근거를11에 전달한다. 비밀은 전달하지 않는다. 11은 **초안** events에 validate/merge를 적용한다. enqueueRefresh는 초안과 발행 publication을 합친 유효 후보에 적용하고 contentInput으로 publication을 제거해 초안에만 저장한다. 발행 marker를 queue/draft처럼 수정하지 않는다. 정당한 publish가 끝난 뒤에만 감시자에게 새 성공을 인계한다. 사용자 브라우저 메모는 독립이며 기존 KEY·저장 보호를 유지한다. 일반적인 사용자 재승인 질문을 반복하는 절차가 아니다.

## 변경·검증·금지 범위

현재 새 UI/데이터 검증은 verification-refresh.md를 참조한다. scheduler 설정 완료나 실제2시간 동작·native Web Locks·브라우저 수신 PASS로 해석하지 않는다. 기존 r1 native start1회 중단·CONSUMED·reload/save0·NOT_RUN은 별도 불변 이력이다.

향후 정당한 새 UI 검증을 따로 승인받는다면 URL 확인은 전체 문자열을 slash-only와 비교하지 말고, 관측 URL의 origin/path를 정확히 비교하고 anchor는 별도로 기록해야 한다. 이것은 과거 실패 smoke의 재실행/리셋 허가가 아니다. 현재 scope에서 browser/preview/native를 실행하지 않았다. 제품runtime/DB/hostprobe/설치/보안·ACL/삭제/push/배포는 금지다.

## 2026-10-30 세션 진행률 개선 초안 계약

이번 개선은 optional sessions 배열을 input/state에 추가한다. 역사 schemaVersion1 발행본에 sessions가 없어도 유효하며, 새 자료가 있을 때는 역할01~11 각각 한 카드·고정 scope·명시 item 목록·확정 분모 여부·workflow·착수 관측·구체 blocker·다음 담당·세 축(code/execution/acceptance)·근거 종류·확인 시각을 검증한다. 분모 확정 시 완료true 항목 수 / 전체 항목 수를 반올림한 정수%만 계산하고 미확정/빈분모는 미산정이다. 서로 다른 역할의 평균이나 프로젝트 전체%는 제공하지 않는다.

active/internal_review/environment_blocked/user_action/unconfirmed_wait/dependency_wait/complete/idle/unknown은 별개다. user_action은 현재 최신의 검증된 user_approval awaiting 사건과 정확 id:revision 연결이 있을 때만 허용한다. 내부 리뷰·대상 미확인 승인UI·선행조건·기각된 정책안을 사용자 승인 요청으로 만들지 않는다. complete는 확정범위100%와 완료 관측이 필요하지만 코드·대역시험 수락을 제품 전체 완료로 승격하지 않는다.

세션 검증·계산 공유 소스는 session-progress.cjs이며 template의 SESSION_PROGRESS_SHARED 구간에 동일 bytes를 내장해 독립 HTML로 유지한다. 각 카드 근거는 docs/ 또는 .orchestration/ 아래의 안전한 상대경로로만 연결한다. PM 배정·담당착수 snapshot은 근거종류를 표시하고 기존 named handoff인 것처럼 기록하지 않는다. 상세 source pin/read시각·메시지 귀속은 session-progress-evidence-20261030-01.json이다.

이 페이지 개선 자체의 PM/08/11 카드는 고정 snapshot 시점의 명시 범위다. 이후 test/review/publish는 이 고정 input의 완료항목에 자동 가산하지 않고 새로운 근거 snapshot에서만 바꾼다. publication 성공 시각은 별도 marker이며 카드의 완료%나 제품 수락을 바꾸지 않는다. 기존 binding 검증·단일writer·발행 gate·scheduledUNKNOWN/UNVERIFIED·native/file-origin 제한을 유지한다.

## 2026-10-31 현재60분 정책·legacy120 호환

직접 사용자 message01a1915b-29b6-7cd1-8f82-3dbdd1bd3131에 따라 current draft는60분, heartbeat 점검은5분이다. model/schema는60/120만 읽고 interval 판단은 해당 state.policy.dueAfterMinutes를 사용한다. 과거120분 state/index/history/receipt를 소급 변경하지 않는다. 앱 실행 관측UNKNOWN이면 enqueue하지 않는 기존 경계와 detector/subscription UNVERIFIED를 유지한다. 이 변경은 scheduler·앱탐지·즉시 구독 구현이나 발행 완료가 아니다. 새 검증 선택자는 --interval-policy-only이며 기존 소진 전체 suite를 실행하거나 과거 결과를 덮어쓰지 않는다.
