# PM01 — Frontend 초기형 오류 안내 보존 수정 준비

Root C:/Dev/qa-visual-automation. Existing FRONTEND-OCR-001 /04.
예정 correction revision prototype-first-cut-20261009-01-r1. 이 문서 작성은 착수 승인이 아니며, 08최종pair/핀을 PM이 접수하고 조율 메시지로 활성화한 뒤 실행한다. 이전 source/report/handoff와 소진U1 증빙을 보존한다.

08이 확인한 문제: screenshots.tsx의 submit가 setCreateError(undefined)를 storageReady 등의 guard보다 먼저 실행한다. sessionStorage.getItem 또는 저장JSON 해석 실패로 storageReady=false인 상태에서 제출하면 실제 요청은 차단되지만 사용자 오류 안내가 지워질 수 있다.

목표: 읽기 미준비 상태의 원인 안내와 저장된 ClientRunID 보존을 유지하며 submit을 안전하게 차단한다. guard가 오류를 지우지 않도록 필요한 최소 delta, 미준비 버튼 상태/재불러오기 안내의 일관성을 반영한다. 사용자가 정상 복구한 경우의 기존 새request·same-ID replay·cleanup-error 경로는 유지한다.

담당04 / 중 / 요청gpt-6.1-sol medium / actual unverified. 근거: 기존 승인API를 유지하는 유한UI 상태·오류 보존 수정이지만 중복요청 오인 위험이 있어 의미있는 회귀가 필요.
범위: frontend/components/screenshots.tsx 및 frontend/tests/prototype.test.tsx의 필요한 delta, own 신규 r1report/handoff. workspace/api/package/lock/backend/worker/shared4/기존owner보고서 수정없음. 실제코드와 새로운 regression case는 서로disjoint 지원(중/sol-medium)으로 분리 가능, 본인은 핵심guard/통합검사; 완료지원종료.
의존성: 원본04submission과08최종CHANGES_REQUESTED에 대한 PMexactintake + 정식활성화 메시지. Backend03/OCR05 source수락은 다시열지 않는다. 실제native 준비를 이 유한fix의 blanketblocker로 삼지 않는다.

완료: read/storageJSON실패 뒤 반복formsubmit에서도 안내 유지·API호출0·busy/pending보존을 source와 regression으로 입증, 기존 성공/retry 흐름 손상없음, 현재source/pair핀·명령/환경/결과 구분하여 제출. 08의 해당finding만 재검토하며 제품AC나 실제OCR완료선언없음.

검증: 새수정본에 대한 npm.cmd run typecheck -- --incremental false 1회 우선, 필요시cyclemax2를 정확기록. 신규 meaningful storage-read-failure 테스트는 필요한정확case만추가. 이전Vitest default-loader spawnEPERM 명령은 재시도/우회/alternate-runtime/설치/ACL변경하지 않는다. 합성동작case 실행은 그 차단이 해결·정확 승인된환경에서만, 현재NOT_RUN과 준비한testsource를 구분한다. 새로운 source수정은 실제reviewfinding 수정이며 U1소진/차단이력 reset을 허용하지 않는다.
Branch/commitnull, noCommitPush/deploy/delete/install/securityACL/account/DBVM/copybuild. 삭제불필요. liveAGENTS/currentroleprompt/PMactivation을 유지하고 own new FRONTEND-OCR-001-04-prototype-first-cut-20261009-01-r1.md matchingreport/handoff에 sourcebefore/afterhash와08findingresolution을 기록한다.

