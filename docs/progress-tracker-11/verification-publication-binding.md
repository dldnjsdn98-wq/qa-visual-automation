# R08-PROGRESS11-REFRESH-001 수정·집중 검증

2026-10-30 09:28 KST. 난이도 상/requested gpt-6.1-sol/high/actual unverified. Owner 수정 제안, 독립 CLOSED 아님.

독립 report3e80cb0dc66136563e8adfdc849c0de8461f1d8d3428c5a799bc068490375a5f / matching handoff44f913f3d92af489ad8cb018beb80047b3945b65f93f639bc684a4be53cdb022를 전체 읽고 PM 단일 지적 후속 활성화를 적용했다. 첫 변경 전24파일+manifest를 history/submission-refresh-01/에 byte-exact 보존했다. 실제 index.html/state는 수정·재발행하지 않아 기존 09:04:19.632 KST 성공과 HTML1284adf3… / statef2ef9ad8…를 유지한다.

## 수정

- publicationBinding은 실제 HTML hash, 안전한 JSON 데이터 추출, 외부/내장 전체 상태와 publication 시각·revision·sourceDigest, 내용 digest를 결합한다. artifactSha256만 내장에서 제외하는 self-hash 규칙을 명시했다. 정상 형식 시각/revision만 달라도 거부하며 eval로 HTML 코드를 실행하지 않는다.
- published state/HTML을 초안으로 쓰지 않는다. tracker-input.json(내용만, publication 금지), tracker-template.html(UI 초안), input schema를 분리했다. publisher는 기존 발행 결합 검증을 통과한 뒤에만 초안을 읽는다. 불일치 baseline은 UNKNOWN/오류이며 자동 repair 발행 없음.
- 정상 baseline + 동일 초안의 NO_CHANGE는 쓰기0/clock호출0/정확 기존 성공시각·revision 보존. 진짜 초안 변경만 명시적 새 발행으로 처리한다. 앞선 성공보다 과거인 발행 시각도 거부한다.
- publisher에 주입 I/O를 추가해 **실제 publisher 제어 흐름**의 실패 경계를 디스크 손상 없이 검증했다. HTML/draft/marker의 write/readback 후에만 SUCCESS/result를 반환한다. read-only --inspect 경로도 결합 검사 후 CURRENT, 오류는 UNKNOWN/exit2다.
- script/마커 문자열의 slash escape를 추가해 JSON 내용이 구분자를 흉내내어 검사를 혼란시키지 못하게 했다. 감시 계약을 같은 조건으로 수정했다.

## 실제 시험

명령 `node docs/progress-tracker-11/verify-publication-binding.cjs`, cwd root, 기존 Node v24.19.0/built-ins, 단일 도구소유 Node·하위/서버/브라우저 없음. 각 실행 전8개 source/data pins·새 수정목적·1/max2·환경·종료를 publication-binding-test-dispatch[ -02 ].json에 기록했다. old UI2/2 및 native1CONSUMED는 재사용하지 않는다.

1. 09:25:48.433 KST terminal exit1, 2 PASS/5 FAIL. verification-publication-binding-attempt-01.json과 tracker-input-before-canonical-correction.json 보존. PowerShell ConvertFrom-Json/ConvertTo-Json 초안 생성이 ISO string을 DateTime으로 해석해 `.000Z` 형식을 바꿨고, 초안 검증 STATE_TIMES에서 멈췄다. 일부 후속 기대 경로도 도달하지 못해 실패했다. 현재 발행 상태가 잘못됐다는 뜻은 아니다.
2. published state를 Node JSON.parse/stringify하여 **문자열 그대로** 초안을 다시 만들었다. 모델/publisher/실제 HTML/state는 이 교정에서 변경하지 않았다. 두 번째 사전dispatch 후 **09:26:45.729 KST terminal exit0, 7 PASS/0 FAIL**. verification-publication-binding-results.json. 새 사이클2회로 종료, 추가 실행 없음. 옛 suite 반복 없음.

검사7개:

- 정상 NO_CHANGE 쓰기0/clock0/기존시각·revision 보존, inspector CURRENT.
- 정상 ISO시각-only/revision-only/digest 변조 거부, draft read/쓰기0.
- 외부내용/실제HTML hash/누락·중복·잘못된JSON marker 각각 거부, 자동복구쓰기0.
- 검증된 baseline의 별도 초안 변경만 발행하고 최종 marker/input/HTML 결합. 초안의 publication 주입 거부.
- HTML/draft/state/result write failure 및 각 변경파일 readback failure에서 SUCCESS/result 생성 안 됨. 실제 부분 write가 일어난 대역 사례는 상태 불일치를 유지하고 재호출도 repair하지 않는다. 디스크에 rollback했다고 주장하지 않는다.
- 불명 baseline/시계 역행 거부, self-hash 제외 규칙 확인.
- 마커·script 종료 모양 데이터도 안전하게 내장. 실제 프로젝트 HTML/state bytes는 전후 동일.

I/O는 메모리 Map 대역이다. 실제 OS 파일 실패/전원 차단을 재현한 것이 아니며, 이번에 CLI로 실제 publisher/--inspect를 추가 실행하지 않았다. 실제 디스크 쓰기는 새 시험 결과 JSON·문서·초안/source 파일 작성뿐이다. production HTML/state 손상 없음.

## 한계·인계

browser/preview/HTTP/native/file URL/제품runtime/DB/host/계정보안ACL/설치/삭제/push/배포0. 기존 중단3파일 불변. app detector/2h/즉시구독/no-catchup 보장UNVERIFIED. 현재 HTML/대장 실제 화면 새검증NOT_RUN. 새 contract와 고정 manifest를 PM에 제출해 이 단일 지적만 독립 재검토한다. 부분 파일 실패는 UNKNOWN이며 자동수리/소진권한 리셋 없음.
