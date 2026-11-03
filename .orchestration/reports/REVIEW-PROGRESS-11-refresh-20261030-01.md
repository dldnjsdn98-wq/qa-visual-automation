# 역할11 승인대장·갱신자료 최소 독립 검토

2026-10-30 Asia/Seoul. Reviewer08. 난이도 상, requested gpt-6.1-sol/high, actual unverified. PM 배정 exec-a1cd568c-b634-4623-a79c-9e1042a446a8, turn 01a18a24-e086-7173-8ce3-bbf2be03ca71에 따른 새 범위다.

판정: **CHANGES_REQUESTED**. 새 지적 **R08-PROGRESS11-REFRESH-001 / P2** 1건. 현재 제출의 발행 성공 기록 자체가 거짓이라는 판정은 아니다. 원 실행과 현재 산출물은 일치한다. 이후 상태 불일치를 UNKNOWN으로 처리하는 경계에 결함이 있다. 수정·새 고정 제출·필요한 집중 회귀 후 해당 지적만 최소 재검토한다.

## 고정 입력과 방법

- root: C:/Dev/qa-visual-automation. Manifest: docs/progress-tracker-11/submission-pins-refresh.json, SHA256 `52f4a3d769d5cd14c960c37116636e57d5e489faee16841cfbcab72bfea7ae2c`.
- 24개 파일의 실제 bytes/SHA256 대조: 전부 MATCH. 파일 reparse 없음. HTML 57914 bytes / `1284adf3c0790d0bd5758d42c734cb5e2afb81e175fd18238e0018e07eb7ec48`.
- state 2664 bytes / `f2ef9ad8e5a9d0006b6a47b6eef08b806b6c41687c24be820886310e74cdfa9e`. HTML 내장 상태와 외부 상태를 artifactSha256 제외 후 저장 자료로 비교: MATCH.
- model `6d614348b351f3dfc820a5fab80dcca925b9bbf5c418d0460484ee40bebd7883`; publisher `e740d5e168028e8ebfa97295e642dbe2750b4738adf8b4ebdb5978cc8fb139d0`; 최종 harness `2de5d9d48e01dd447a3065337174d8cdde737478ce2e2cd87763d02d7c29c6cf`.
- source/schema/contract/owner 기록 정적 검토, 저장 JSON/HTML 비교, 연결된 기존11/PM 도구 기록만 확인했다. history/submission-r1의 원 manifest가 지정한 17개 역사 복사본도 실제 bytes/hash MATCH다. native 중단 3파일은 현재 manifest와 MATCH이며 과거 제목 번역 이력은 변경하지 않았다.
- Reviewer의 Node/모듈/시험 실행 **0**. preview/browser/HTTP/native/DB/host 조사/설치/ACL/삭제/push/자동화 변경 **0**. 원 소스·고정24·PM 공유4 변경 **0**. 쓰기 범위는 이 NEW report와 matching handoff뿐이다.

## R08-PROGRESS11-REFRESH-001 — P2: NO_CHANGE 전에 publication 메타데이터를 HTML과 결합해 검증해야 함

대상: C:/Dev/qa-visual-automation/docs/progress-tracker-11/publish-tracker.cjs:5–6; tracker-model.cjs:33,41; COORDINATOR_CONTRACT.md의 갱신 성공·freshness 계약.

`semanticDigest()`는 publication 전체를 제거한다. `validateState()`는 publication 시각의 ISO 형식과 revision의 정수 범위만 검사한다. publisher의 NO_CHANGE 분기는 pending=null, 저장 sourceDigest=semanticDigest(current), 저장 artifactSha256=실제 HTML 해시만 확인하고 **외부 상태의 성공 시각을 그대로 반환**한다. HTML에 내장된 publication revision/시각/sourceDigest와 외부 상태의 일치는 검사하지 않는다.

정적 반례(실행하지 않았고 파일을 변경하지 않음): 현재 유효한 state를 복제해 publication.lastSuccessfulContentUpdateAt만 `2026-10-30T01:04:19.632Z`로 바꾸고 나머지와 HTML을 그대로 둔다. 형식 검사를 통과하며 publication을 제외한 digest도 같고 기존 artifactSha256도 실제 HTML과 같다. 따라서 세 조건을 모두 통과해 NO_CHANGE가 01:04:19.632Z를 반환한다. HTML은 여전히 00:04:19.632Z이고 그 새 시각에 성공한 write/readback은 없다. publication.revision만 바꿔도 같은 불일치가 감춰진다. 정상 형식으로 손상된 marker나 유지보수 실수가 있을 때 계약상 UNKNOWN이어야 할 값을 성공 기준으로 사용할 수 있고, 120분 갱신 판단도 잘못 늦출 수 있다.

요청 수정: NO_CHANGE/성공 시각 신뢰 전에 기존 HTML 내장 상태와 외부 상태의 publication 메타데이터 및 내용 결합을 검증한다. self-hash 필드 제외 규칙은 명시한다. 불일치면 UNKNOWN/명시 오류로 반환하고 임의 timestamp 갱신·자동 복구 발행으로 정상화하지 않는다. 감시자 계약에도 실제 검증 조건을 맞춘다. 구현 방식은 owner가 선택한다.

필요한 집중 회귀: 정확히 일치하는 상태의 NO_CHANGE는 기존 시각 보존 및 쓰기0; 유효 ISO 시각만 변경/revision만 변경/내장 상태와 외부 내용 불일치/HTML hash mismatch/잘못된 marker 각각에서 신뢰 거부; 실제 발행 write/readback 실패 시 SUCCESS 및 새 성공시각을 보고하지 않음. 현재 9개 대역 시험의 malformed success 검사는 문자열 `bad`만 사용하고 실제 publisher NO_CHANGE와 파일 실패 경로를 실행하지 않아 이 반례를 검증하지 못한다. reviewer는 제안 회귀를 실행하지 않았다. 기존 cycle2의 횟수를 재사용하지 않는다.

## 지적 외 확인

- 현재 pending은 최신 user_approval/awaiting/출처확인 및 필수 action/target/risk/responsePath가 있는 항목만 표시한다. 불충분한 awaiting·unknown은 별도, internal_review는 별도 표시한다. 현재 입력은 user 승인0, 내부 리뷰2이며 전역 승인 부재를 보장하지 않는다는 문구와 관측 기준이 있다.
- stable id/revision 이력을 추가하며 동일 내용 중복은 notificationKey=null, 동일 id/revision 충돌과 역순 revision/시간·kind 변경은 거부한다. resolved/superseded는 최신 pending에서 빠지지만 과거 이력은 남는다. 이를 제품 권한 부여나 전달 성공으로 주장하지 않는다.
- 새 사건 렌더러는 textContent/createElement를 사용하고 내장 JSON은 script 종료·<>&·U+2028/U+2029를 escape한다. 새 임의 명령/권한 실행 경로는 없다. 이 판단은 정적 소스와 기록된 DOM 대역 범위이며 실제 브라우저 XSS 검증은 NOT_RUN이다.
- publisher는 HTML write 후 실제 파일 해시를 읽고 state marker를 쓴다. 현재 정상 발행의 원 exit0/SUCCESS·HTML/state hash는 저장 발행 기록과 일치한다. 두 파일 crash-safe 트랜잭션은 계약에서 보장하지 않는다. R001 때문에 불일치/NO_CHANGE 경계 전체는 수락하지 않는다.
- request 모델은 appRunningObserved=true만 queue, 성공 baseline 이후 120분 조건, 최대 한 pending의 병합과 완료 기록을 구현한다. 입력 true는 감지기 증명이 아니다. 기존5분 heartbeat 운영 보고와 app detector/global approval subscription/실제 noCatchup의 UNVERIFIED 구분을 UI·계약이 유지한다. 정확2시간·즉시hook·다운타임 후 동작 보장은 검증하지 않았다.
- 기존 note 저장 키와 writer lock/save 함수 구간 보존은 원 r1 복사본과의 저장 자료 대조 및 owner 기록으로 확인한다. 기존14/r1의6 suite를 다시 실행하거나 재수락하지 않는다.

## 원 실행 기록과 소진 횟수

연결 원본: 기존11 01a189f4-f527-7280-b1c6-ced6e8798be1 / turn 01a189f4-f64d-7761-92ff-7577cbddf722. 원 rollout: C:/Users/dldnj/.codex/sessions/2026/10/30/rollout-2026-10-30T08-18-14-01a189f4-f527-7280-b1c6-ced6e8798be1.jsonl. 아래 항목의 원 command completion/output만 저장 결과와 대조했다.

|실행|원 도구 항목|확인 결과|
|---|---|---|
|publisher 1회|exec-2bb8e87d-4df3-445d-a789-84915dd83fd9|exit0, operationAt 00:04:19.632Z. resultPath 반환 필드 제외 저장 publication JSON과 일치|
|focused 1/2|exec-47e05f26-ad04-4f59-bccb-5fb9e20894bb|exit1, 00:06:22.426Z, 8PASS/1FAIL. 원 전체 출력과 verification-refresh-attempt-01.json 문자열 정확 일치|
|focused 2/2|exec-564e67de-e912-4317-b252-2ada0e9076d6|exit0, 00:06:52.953Z, 9PASS/0FAIL. 원 전체 출력과 verification-refresh-results.json 문자열 정확 일치|

두 predispatch의 HTML/state/schema/model/publisher hash가 같고 harness만 13299/1a8c4f…에서 13390/2de5d9…로 바뀌었다. 원 수정 도구 call_b589b3746c114e8b8c45f07870683b80은 첫 실패 보존, 250분 요청의 기대값 ALREADY_COMPLETED→NOT_DUE, 252분 요청에서 ALREADY_COMPLETED 추가 및 attempt=2 수정이다. 새 발행이 원 baseline+131분이므로 +250분은 119분 경과, +252분은 121분 경과다. source 오류를 숨긴 수정이라는 근거는 없다. **같은 cycle의 2/2 CONSUMED, 추가실행0**을 유지한다.

## native-stop UNKNOWN의 시간 정합성

state의 approvalEvidenceCutoffAt은 00:00:39.000Z다. 연결 PM read_thread에서 native 중단 독립수락 채택/owner 통지 exec-2ed41eab-6b2e-4b3d-8e3d-ce95ffc093e3는 turn 01a18a1e-ad45-76b1-8397-fe7a8836f1de(00:03:48Z–00:04:44Z)에 있다. 정확 초 단위 전달시각은 조회 결과에 없지만 이 구간 전체가 cutoff 이후다. 따라서 당시 internal_review/unknown을 최신 수락 미반영 오류로 지적하지 않는다. 이후 관측된 채택을 반영하는 maintenance는 새 owner 갱신 범위로 구분할 수 있다. 기존 native start1 CONSUMED/reload0/save0/NOT_RUN 이력을 덮어쓰지 않는다.

## 제안된 새 화면 확인 계획

새 읽기 전용 layout 목적, 최종 고정 source, preview1start, existingtab1의 origin=http://127.0.0.1:8761 및 pathname=/ 확인(fragment 별도), reload1, 승인/내부review/freshness 관측·capture, 정확 ownedstop1, UIwait30s/종료관측30s, mismatch 중단, no save/native/newtab/file 경계는 목적에 맞게 제한돼 있다. 그러나 **현재 R001 미해결이므로 최종 제출 전체의 후속 실행 적합 판정은 보류**한다. 소스 수정 후 새 exact HTML/manifest pin과 별도 PM 활성화가 필요하다. 현재 preview/browser를 실행하지 않았고 이전 native 소진 권한을 재사용하지 않는다. 이 계획이 실행돼도 detector/2h/즉시hook/noCatchup/native 저장의 PASS가 되지 않는다.

## 한계와 인계

읽기 보조 명령에서 null call-id 및 로그 출력 배열의 형태를 처음 잘못 가정한 추출 오류가 있었고, 구조를 확인한 후 item_completed의 실제 출력으로 대조했다. 포괄 파일 검색 중 관련 없는 기존 폴더의 access denied가 출력돼 재접근하지 않고 정확 경로로 제한했다. PM 원 rollout의 직접 읽기는 다른 프로세스 사용 중 오류로 종료해 반복하지 않았으며, 위 통지 시간 구간은 목적 도구 read_thread의 해당 연결 turn으로 확인했다. 비밀·인증정보는 출력하지 않았다.

actual01 CONSUMED/closure UNKNOWN/check49, actual02 NOT_AUTHORIZED, Phase3 BLOCKED는 그대로다. 다음 담당은 기존11 writer와 PM이며 새 역할/채팅 생성은 필요 없다. matching handoff: C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-PROGRESS-11-refresh-20261030-01.md. PM 전달 완료 여부는 실제 전송 도구 반환으로 별도 기록한다.
