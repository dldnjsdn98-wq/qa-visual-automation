# 미래 DB read-only 정책 독립 위험 검토

2026-10-30 / 기존 Reviewer08 / **NOT_READY — 현재안을 실통합 진입 해결책으로 채택하지 않을 것을 권고**.
요청 gpt-6.1-sol/high, actual unverified. 난이도 상: 역사 DB 종료 UNKNOWN을 유지한 상태의 새 실제 접촉 예외와 잔여 중첩 위험 판단. Branch/commit null/null.
Root C:/Dev/qa-visual-automation; 원본08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM 01a06f36-8c18-7e01-8783-34f726415b9b.
정책 채택0, 정확 대안에 대한 사용자 승인 확인0, 실행 권한0. 사용자 회신 대기/qa pause를 새로 만들지 않는다.

## 판정과 실효성

제안은 새 정책 선택으로 식별 가능하다. actual01 receipt/소진 grant/원 check.ps1을 보존하고, 역사 UNKNOWN이 별도 미래 read-only 관측까지 영구 금지하지 않도록 향후 eligibility만 바꾸겠다고 공개한다. 새 ID로 과거 허용횟수를 복구하거나 physical0을 안전 증거로 바꾸는 안은 아니다. 이 구분은 긍정적이다. 그러나 명칭을 새 정책으로 바꾸는 것만으로 현재 E7을 대체하거나 실제 도구 차단을 우회할 권한은 생기지 않는다.

현재안을 채택해도 얻는 것은 새 연결의 그 시점 identity/SELECT1/선택 schema-version/close 관측뿐이다. 이것이 actual01 종료나 미종료 work 부재, 현재 소스/image/driver/qualified worker/admission, O17의 writer/rerun/history 요구를 입증하지는 않는다. E7과03 결과의 첫 문제는 역사 UNKNOWN을 안고 실제 통합으로 진입할 수 있는 조건이며, 제안은 writer에 그 조건을 주지 않고 뒤의 별도 정책으로 미룬다. readiness 성공 뒤에도 같은 필수 정책 문제가 그대로 남는다.

새 관측은 현재 DB identity/liveness/schema에 대한 제한된 정보 가치는 있을 수 있다. 따라서 본질적으로 무의미하거나 모든 read-only 접촉이 불가능하다고 단정하지 않는다. 다만 지금 저장 근거에는 **어떤 미결정 후속 선택이 그 결과로 달라지는지**가 없다. 필수 진입문제의 해결책으로 제시하면 probe와 준비 작업만 늘릴 위험이 있다. 현재안의 실행 준비를 다음 필수 단계로 배정하지 말고 E7을 유지한다. 안전한 대체 정책이 확정됐다는 판정도 아니다.

## 채택 전에 필요한 정책 수준 보완

**P1 — 결과의 용도와 중단 조건을 먼저 결정해야 한다.**
정확한 미결정 하나와 결과→처분 표를 제시해야 한다. 성공했을 때 어느 기존 결정을 위한 입력 하나가 충족되는지, 실패/identity mismatch/UNKNOWN이면 무엇을 보류하는지, 해당 입력이 없어도 선택 가능한 다른 개발이 왜 아닌지를 저장 근거에 연결한다. readiness PASS를 actual02/O17 활성화로 연결해서는 안 된다. 유효한 후속 선택이 없으면 이 관측 제안은 REJECT하고 기존 차단/독립 개발을 유지한다. 같은 SELECT1을 새 명칭으로 반복하는 후속 단계도 만들지 않는다. 이후 writer 정책을 언젠가 만들겠다는 약속만으로는 현재 필요성이 입증되지 않는다.

**P2 — no-overlap의 정확한 예외와 나머지 직렬화 경계를 정책에 고정해야 한다.**
제안은 역사 세션과의 overlap 가능성을 정직하게 밝힌다. 채택문은 이를 막연한 주의문이 아니라 다음 한정 예외로 표현해야 한다: actual01의 미해소 DB contact/work 가능성만을 별도 보존하면서, 그 위험이 남은 동일 자원에 새 read-only 한 번의 접촉을 허용할지 결정한다. 역사 client/process 종료의 불확실성이나 다른 진행 중 실행의 동시 사용까지 일괄 면제하지 않는다.
새 관측은 PM 단일 활성화로 직렬화하고, 알려진 다른 live DB/API/worker 실행이나 이전 미래 관측이 종료 미확인인 경우에는 추가 활성화하지 않는다. 현재 무실행/전체 서버 세션 부재를 추측하지 않는다. 기존 세션을 인수·종료하거나 새 조회로 역사 closure를 복구하지 않는다.
새 attempt의 connect/close/owned client 종료가 UNKNOWN이면 그 이후 재접촉도 멈추는 one-shot disposition을 정책에 명시한다. 일반 max2나 새 label로 횟수를 생성하지 않는다. 제안의 'safe termination cannot be confirmed, do not overlap another run'은 신규 attempt에 대한 규칙이고, 예외 수용의 유일한 역사 범위는 actual01임을 구분해야 한다.

P1/P2는 정책 결정 전의 보완이다. 아래 driver 수치/SQL/caller 세부 구현 전체를 정책 결정 전에 작성하라는 요구는 아니다. 이 보고서는 그 구현·probe 준비를 추가 배정하지 않는다.

## 대상·위험·소유권 평가

| 경계 | 저장 근거와 평가 | 미래 exact 검토에서 반드시 잠글 것 |
| --- | --- | --- |
| 자원 | 제안의 127.0.0.1:5434, nonce c85d2ff4075a401a99823b6cd657459e, container3f93f17d465f8d4ea54f31a9e49a297e7304f3173c20504da7df54e6dab7b506, networkf8feb88c00b01fa298a6a4cb0646ccd5827a94be486919107a3c676dc7ea410f는 저장03 start 결과와 일치. 현재 liveness/동일성은 UNKNOWN. 포트만으로 서버 정체성은 확정 불가 | 승인 resource packet의 DB명/role/암호화 credential reference, image/service/network/endpoint 및 identity 확인 방법/허용 동작을 결합. 사전 확인 수단도 별도 권한 범위에 포함. 별도 Docker inventory/probe가 자동 필요하거나 승인됐다고 보지 않음. 확인 불가/불일치시 connect0 |
| 역사 연결 | actual01 connect_attempts1/physical0/closedfalse. 반환 handle 미관측은 접촉/서버 work 부재 아님. 이후 session absence도 과거 종료 증명 아님 | 원 guard/receipt/UNKNOWN/소진을 영구 보존. 과거 PID/label/age로 소유권 추정0, 역사/타인 session cancel/terminate0 |
| 신규 소유권 | 새 client가 직접 만든 process/job과 정상 반환 연결만 관리. label은 상관관계이며 소유권 증명 아님 | 생성 시 얻은 원 process/job/handle에 대한 control과 finite stop을 입증. connect가 반환 전에 막히거나 child가 끊긴 경우도 포함. returned connection이 없으면 close 성공으로 기록하지 않음 |
| read-only SQL | 인증/session 생성, 통계/로그/CPU/메모리/I/O/connection slot과 읽기 lock 영향 가능. 기존 미종료 work와 경합·결과 변화 가능 | literal finite query allowlist와 schema 객체/예상 행·출력 상한, 적정 read-only 설정이 먼저 적용됐다는 조건. 임의 SQL/함수 호출·advisory lock·애플리케이션 startup/query expansion을 금지. SELECT prefix만으로 안전 판정0. read-only control은 zero side effect/비밀 보호 보증 아님 |
| 기간과 종료 | 일반 driver timeout만으로 DNS/connect/query/close/전체 caller 수명이 자동 제한되지 않음 | 기존 실제 driver/caller에 대한 connect/query/lock 대기 및 close/stop을 포함한 finite overall budget과 부모/owned child 종료 관측. 세부 수치는 exact packet에서 검토; 실행 전까지 미정이면 NOT_READY. 새 runtime/보안설정/비소유 kill을 대안으로 허용하지 않음 |
| 결과/비밀 | evidence 실패는 PASS 불가. 서버 로그/통계는 직접 제어되지 않을 수 있음 | DSN/password/raw exception/상속 env/반환 행 전체를 기록하지 않는 허용 출력. identity/version도 필요한 비밀 없는 projection만. 로그/증거 쓰기 상한과 실패시 즉시 stop, 경고 후 추가 질의0 |
| 후속 효과 | readiness PASS는 새 연결의 그 관측만. 성공 직후에도 liveness는 시간 제한 정보 | 실제 API/worker writer, actual02/O17, HTTP/native/production/Phase3를 자동 활성화하지 않음. 새 실패·종료 UNKNOWN이면 추가 실행0 |

DB read-only는 장애/lock/서버 부하가 없다는 약속이 아니다. 특히 외부 DDL/트랜잭션과의 경합이나 긴 read의 객체 lock은 query/transaction 상한과 함께 검토해야 한다. 전체 서버 상태 탐색이나 타 세션 종료를 해결책으로 추가하지 않는다. 미래 client 프로세스를 정지해도 서버의 해당 work가 확실히 종료됐다고 기록할 수 없고, client exit/connection close/server-work uncertainty는 별도 결과다.

## 기존 결과와의 관계

03 required-live-path는 Backend source/image 결합, 실제 caller, PM exact activation이 별도 미충족임을 명시한다. 05 O17 결과는 현재 runtime/model/qualified release/admission의 실증을 확인하지 못했다. 후속 two-file provenance map은 accepted source2pin의 출처를 해소했으며 이를 다시 UNKNOWN으로 열지 않는다. source 수락은 현재 엔진/image qualification이 아니다.
Windows fixture lifetime 정책은 별도 보류이며 이 DB 관측의 필수 새 gate로 붙이지 않는다. 실제 제품 경로와 fixture preparation 경로를 혼동하지 않는다. 완료 PS25/pytest37/focused fake·기존 UI/타입/source 수락을 반복하지 않았다.

## 읽은 입력과 보존

아래는 모두 C:/Dev/qa-visual-automation 아래 지정 저장 MD이며 새 runtime 관측이 아니다. 전체를 읽었다. credential 파일은 읽기/stat/hash/decrypt하지 않았다.

| 파일 | Bytes | SHA256 |
| --- | ---: | --- |
| AGENTS.md | 31192 | 15ddc765757fd28b7a0436747cb31b6b47cd706a3b635d5649881161597ad057 |
| .orchestration/handoffs/PM-db-future-readonly-policy-proposal-20261030-01.md | 7319 | ca8c869f5f471679a1b2e402d828be90b0c553b64919cb8d73a14e9709a6d572 |
| .orchestration/handoffs/PM-real-integration-entry-decision-20261030-01.md | 3860 | e8f06562143c87697cf3413532c5d6ba89e007b3d1deea04c9b9958582ac395b |
| .orchestration/handoffs/BACKEND-OCR-001-03-required-live-path-prerequisites-20261030-01.md | 10057 | 324f8b26819aee5795fb8945c5107436a8c3e4daf6facc75498da35a3827054f |
| .orchestration/handoffs/REVIEW-OCR-001-08-api-ready-actual-01-20261024-01.md | 6347 | a87514d576a7fdce80ae3fff066f2a32f7dac365b2d62a01a4d86a7e3b0a3279 |
| .orchestration/handoffs/OCR-001-05-O17-live-path-evidence-reconciliation-20261030-01.md | 7306 | 5c1f2bdb2f2ad81fa8bfd455f71bf9ce296ececbea4af251d3c4517de9b028d4 |
| .orchestration/handoffs/OCR-001-05-two-file-provenance-map-20261030-01.md | 5114 | 345c435470c942c25c47b487c22180f9ad2bb27aa9730d445897b7f998bb87b6 |
| .orchestration/handoffs/BACKEND-OCR-001-03-isolated-db-start-execution-20261018-01.md | 3298 | ebfadb6c60f733a1c5c4b5409405800f9272c33abf0bd31dc12a0161b1617c65 |

수행한 것은 지정 MD 읽기·일반 MD 메타데이터/hash·신규 own pair 작성/최종 확인뿐이다. Test/host/DB/Docker/HTTP/credential/runtime/native/import/기존 fake/16pins 재검사0. 제품/shared4/master/source/guard/설정/ACL/설치/삭제/push/commit 변경0.
입력 탐색에서 reports의 무관한 기존 임시폴더7곳에 rg Access denied가 반환됐다. 재접근/권한변경/우회0으로 중단하고, 확인된 지정 handoff의 exact path만 읽었다. 이 탐색 오류를 DB/제품/이번 pair 작성의 차단으로 취급하지 않는다. 처음부터 exact handoff에 한정했어야 했다.

## PM 제출과 다음 판단

PM은 먼저 P1의 유효한 의사결정 분기를 제시할 수 있는지 판단하고, 불가능하면 안을 REJECT한다. 제시할 수 있을 때만 P2의 명시 예외/직렬화와 이미 기재한 부작용/신규 UNKNOWN 정지를 하나의 정책 선택으로 묶는다. 현재 사용자에게 새 승인 질문, 실제 caller 준비, probe 배정을 만들지 않는다.
본 보고서의 NOT_READY는 새 도구 권한 거부나 제품 결함이 아니다. E7 유지, actual01 CONSUMED/readinessFAIL/DBclosureUNKNOWN, actual02 NOT_AUTHORIZED, Phase3 BLOCKED. source2pin 수락은 확정, Windowsfixture 별도 보류. PM 전달 성공·채택·미래 실행은 구분한다. 새 채팅/추가 리뷰/대체 정책 확정 없음.

