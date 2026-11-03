# Backend03 → PM/02: E7 서버 세대 종료의 실제 효력과 한계

2026-10-31 Asia/Seoul. TECHNICAL_CHOICE_PREPARED / NO_EXECUTION / NO_POLICY_ADOPTION. 기존 BACKEND-OCR-001, 상/requested gpt-6.1-sol/high, actual unverified. PM Astra/medium;02 future-writer 정책은 별도 소유다. 원본03 01a06f50-21ad-7d41-9c55-676bf7d3d4fd, PM01a06f36-8c18-7e01-8783-34f726415b9b. Branch/commit null/null. 이 NEW handoff만 변경했다.

## 결론

**정확히 소유한 PostgreSQL 서버 세대의 positive 종료는 그 세대에 남은 실제 서버 작업을 끊는 유효한 운영 경계다. 그러나 현재 저장 증거만으로는 승인5434의 정지→동일 endpoint/credential 재시작을 E7 해결책으로 수락할 수 없다.** 과거 client 종료와 다른 재접속 주체 통제, actual01 당시 endpoint→server 귀속, volume/daemon의 현재 독점 소유가 각각 다른 조건이기 때문이다. 단순 stop exit0·새 container ID·새 SELECT1은 이 차이를 메우지 않는다.

권고할 기술 선택은 조건부 두 경로다. 아래 A의 모든 조건이 향후 정확 검토에서 성립하면 기존 자원의 보존형 세대 전환을 고려할 수 있다. 한 조건이라도 실패하면 A는 **NO_WRITER / NO_RESTART**로 닫고, 유일한 대안 B인 **기존 자원 보존 + endpoint/storage/capability가 실제로 분리된 새 실행 domain**을 별도 실질 결정으로 제시한다. B의 분리도 성립하지 않으면 최종 처분은 NO_WRITER다. 현재 liveness UNKNOWN을 조사할 때까지 결론을 유예하는 제안이 아니다. 실패 분기까지 미리 고정한 판단이다.

역사 actual01 DBclosure/work UNKNOWN, 원 check49, grant 소진과 actual02 NOT_AUTHORIZED는 A/B 어느 경우에도 소급 변경하지 않는다. 이는 미래 경계의 별도 정책 선택이며 옛 attempt2를 실행시키는 우회안이 아니다. 실제 위험수용·정책은 PM→02 결합→08 독립검토→필요한 정확 인간 결정의 마지막 단계로 남긴다. 지금 정지·재기동 승인이나 사용자 승인 대기를 만들지 않는다.

## 1. 확인된 사실과 통제되지 않은 것

| 대상 | 확인된 저장 사실 | 남는 UNKNOWN / 기술적 의미 |
| --- | --- | --- |
| actual01 outer | 원 tool e6c51a/session57808 이후 같은 session 1회 poll f19155로 terminal exit1. tool capture session_terminal=true. wrapper2/소유 Python native2와 구분 | 당시 outer 완료는 확인. 현재 다른 실행/재시작 주체 전체 부재의 증거 아님 |
| 소유 Python/앱/client | child attempted1/startedtrue/parent_exit_confirmedtrue/streams_drainedtrue/10909ms/cancel0. client_closed/lifespan_stopped/server_returned/transports_closed/listener_closed/loop_idle/engine_disposed true | client_closed는 관측 HTTP client 필드다. DB closed/checkedin은 false. descendant_termination UNKNOWN이며 모든 별도 client·프로세스 트리 종료를 주장하지 않음 |
| DB 작업 | connect_attempts1/physical0/identity_queries0/sa_statements0; auth/identity/head 미확인 | physical0은 handle 정상반환 부재일 뿐 no-contact/no-server-work가 아님. 서버에서 이미 끝난/남은 작업·commit 여부 UNKNOWN |
| actual01 target 귀속 | 소스는 hostaddr127.0.0.1/5434, DB qa_visual_proto_isolated/user qa_visual로 고정 | config상 target과 실제 서버 귀속은 다름.10/18 container port 검증은10/23 actual01 당시 routing attestation이 아님. 당시 그 ID에 닿았다는 증거 없음; 해당 ID 정지만으로 역사 work 전체 종료를 선언 불가 |
| 재접속/자동 재시작 | 원 entry no_automatic_retry, 한 Python child; Uvicorn reload=false/workers1, 같은 source의 명시 retry/reloader 경로 없음. 생성시 compose restart=no/healthcheck disabled, 당시 container_owned/running guards CONFIRMED | 종료한 그 Python 자체는 재접속 못 함. 하지만 다른 API/worker/IDE/클라이언트·scheduler·Docker/Compose 조작자의 부재/통제는 저장 증거에 없음. 현재 restart policy/daemon 재시작/다른 volume writer도 UNKNOWN |
| 배타성 | nonce/labels/정확 자원 이름·port·image/mount가 생성 cycle에서 검증됨 | labels·PM 문서 lock·loopback은 접근 배제 기능이 아님. 동일 local user/기존 credential 사용 주체나 Docker 권한자를 막지 못함. 현재 소유권/다른 사용자 업무 영향을 가정하지 않음 |

따라서 **원 실행 client/outer 종료는 재사용 가능한 사실**, **서버 세대 종료·미래 재접속 배제는 아직 발생하지 않은 별도 운영 증명**이다. 과거 process exit를 서버 증명으로 바꾸지 않는다. 02가 정할 trusted controller/동시 writer 위협 모델에 맞는 운영 통제 근거가 필요하며, 모든 OS 관리자까지 격리했다고 과장하지 않는다.

## 2. A — 정확 승인 자원에만 가능한 보존형 정지/세대 전환 초안

정확 대상은 아래 한 자원군이다. 현재 존재/생존/동일성 확인값은 없다. 다른 이름·short ID·port 점유자를 대체 대상으로 채택하지 않는다.

| 고정 항목 | 저장 identity / 보존 범위 |
| --- | --- |
| container | `3f93f17d465f8d4ea54f31a9e49a297e7304f3173c20504da7df54e6dab7b506` / qa-visual-proto-isolated-20261014-isolated-postgres-1 |
| nonce/project/service | `c85d2ff4075a401a99823b6cd657459e` / qa-visual-proto-isolated-20261014 / isolated-postgres |
| image | `sha256:18cfe3ef5e6815560c98237d6216d1e5119702fb0f3894c8785dd58b8bbe5d73` |
| network | `f8feb88c00b01fa298a6a4cb0646ccd5827a94be486919107a3c676dc7ea410f` / qa-visual-proto-isolated-20261014_isolated_db |
| persistent DB volume | qa-visual-proto-isolated-20261014_isolated_pgdata → /var/lib/postgresql/data, RW; 그대로 보존, rm/down/prune/초기화/복사/repair 금지 |
| endpoint/DB/role | 127.0.0.1:5434→5432 / qa_visual_proto_isolated / qa_visual. 이 고정은 SQL 접촉 허가가 아님 |
| 파일/기존 데이터 | storage/prototype-isolated-20261014, storage/local, 기존5433 및 모든 evidence·claim·credential 파일 보존. credential 내용·metadata/decrypt/hash를 이번에 읽지 않음 |

**향후 A 진입 조건:** 실제 자원 담당자가 해당 개발 DB의 서비스 중단 및 알려진 다른 사용자의 작업 중단 영향을 승인해야 한다. exact Docker daemon/endpoint와 controller 소유권을 고정하고, 기존 승인 workload의 active/retry/reconnect 및 Compose/start/daemon 조작을 막는 단일 운영 lease/정확 client inventory·종료 증거를 확보한다. unknown client/다른 volume mount writer가 남으면 통과하지 않는다. 이 통제는 PM의 일정표만으로 대신할 수 없다. 필요한 보안 변경은 현재 승인 밖이며 별도 정확 결정 대상이다.

그 후에만 향후 exact packet의 허용 projection으로 위 ID·image·labels·mount·network·port·restart=no를 한정 대조한다. `Config.Env`/전체 inspect/원로그는 제외한다. 실제 image entry/PID1이 해당 PostgreSQL postmaster를 소유한다는 신뢰 가능한 binding도 요구한다. engine/instance identity+container ID+StartedAt+RestartCount 및 runtime generation token을 G0로 저장한다. container ID는 restart 후에도 같으므로 그 ID만을 세대 식별자로 쓰지 않는다. PID 숫자 단독·DB system identifier 단독도 충분하지 않다. mismatched/missing/permission/다른 사용자의 점유면 mutation0/NO_WRITER다.

### 문서 초안 operation vectors — 현재 전부 NOT_RUN

고정 executable 후보는 `C:/Program Files/Docker/Docker/resources/bin/docker.exe`. 향후 packet은 그 실행파일·daemon 연결·제한 환경·owned-child 감독·권한을 별도로 pin해야 한다. 아래는 action 범위를 review 가능하게 적은 초안이며 실행 스크립트/현재 grant가 아니다.

```text
1. container inspect 3f93f17d465f8d4ea54f31a9e49a297e7304f3173c20504da7df54e6dab7b506 --format <reviewed allowlisted identity+generation fields>
2. container kill --signal=SIGINT 3f93f17d465f8d4ea54f31a9e49a297e7304f3173c20504da7df54e6dab7b506
3. container wait 3f93f17d465f8d4ea54f31a9e49a297e7304f3173c20504da7df54e6dab7b506
4. container inspect 3f93f17d465f8d4ea54f31a9e49a297e7304f3173c20504da7df54e6dab7b506 --format <reviewed allowlisted terminal+same-generation fields>
```

`kill --signal=SIGINT`는 PostgreSQL PID1 binding이 성립한 경우에만 fast shutdown을 요청하는 안이다. 이름의 kill은 SIGKILL을 뜻하지 않는다. 표준 `docker stop --timeout`은 기한 뒤 SIGKILL로 넘어가므로 이 보존형 안에서는 채택하지 않는다. 제안30s grace 내 PostgreSQL fast shutdown은 신규 접속 거부·진행 transaction 중단/rollback·checkpoint를 수반한다. volume 삭제나 DB 초기화는 없지만 무영향은 아니며 다른 사용자의 처리를 중단할 수 있다. 기존 commit/rollback의 역사적 결과는 추정하지 않는다. SIGTERM smart shutdown의 무기한 대기, SIGKILL fallback, stop/restart 자동 재송신도 채택하지 않는다.

제안 budget은 전체60s(증거 저장·owned CLI 종료 처리 포함), phase 상한 preflight10s/signal5s/wait35s/post10s이며 같은 monotonic 잔여시간에서 차감한다.30s는 signal dispatch 시점부터 wait의 terminal 응답을 받아야 하는 정지 grace 설계값이지 관측값이 아니다. wait phase35s의 나머지는 소유 CLI 종료/drain 처리용이며 productive grace 연장이 아니다. 각 native handle 종료/drain allowance도 전체 budget 안에 포함하고 추가시간으로 붙이지 않는다. signal mutation 최대1, wait1, 전후 한정 metadata 각1이다. wait timeout으로 소유 wait-client를 한정 종료해도 daemon/server action 취소나 server 정지 증명이 되지 않는다. 상한에 도달하면 UNKNOWN/NO_RESTART/NO_WRITER이며 다른 경로 kill/query/재stop으로 보완하지 않는다. 이미 정지했다면 signal을 보내지 않고 현재 terminal 세대 증거가 충분한 분기만 다루며 불명확한 정지 원인을 정상 종료로 간주하지 않는다.

**Positive G0 종료(generation_ended)**는 CLI exit0만으로 부족하다. 같은 G0에 대해 신뢰하는 engine/runtime의 container init/postmaster 및 모든 backend task 소멸을 나타내는 terminal attestation, Running=false/Restarting=false/Pid0/FinishedAt와 wait 결과의 일치, 세대 교체 없음이 필요하다. 이와 별도로 보존형 재기동에 필요한 **clean_stop_confirmed**는 강제종료/OOM 없음과 expected clean exit를 요구한다. 프로세스는 끝났지만 crash 정지인 경우를 clean stop으로 승격하지 않는다. inspect의 Pid0만으로 모든 descendant 소멸을 추정하지 않는다. 표준 engine의 종료 보장을 독립 리뷰에서 채택할 수 없다면 필요한 bounded runtime attestation 없이는 fail-closed다. 재시작 가능한 controller를 fence한 상태를 유지하고 PostgreSQL을 다른 container/host에서 같은 RW volume으로 시작할 수 없다는 조건도 포함한다.

이 positive boundary가 뜻하는 것은 “G0의 살아 있는 server work가 남지 않는다”까지다. 이전 commit이나 외부 효과를 undo하지 않으며 actual01이 G0에 도달했다는 사실도 사후 증명하지 않는다. 원 receipt는 UNKNOWN 그대로다.

### A의 restart 조건

G0 positive 종료 뒤에도 같은5434/기존 credential에 닿을 수 있는 옛 connection pool·client retry·다른 writer를 배제할 수 없으면 재start하지 않는다. 네트워크 접속 중단은 미래 재접속 권한 취소가 아니다. 기존 credential 권한 변경/rotation, network 변경, unknown process 종료를 암묵적으로 추가하지 않는다. 미래 client는 별도 review한 exact immutable source/소유 process handle·creation token/job, 자동 reconnect 없음, 종료·DB 불확실성 처분이 필요하다(02 담당 policy에 넘길 입력).

모두 충족한 경우에만 후속 별도 exact 승인에 `container start <위 fullID>` 최대1을 포함할 수 있다. `restart`/Compose up은 사용하지 않고 같은 image/volume 보존과 새 G1 launch attestation을 기록한다. DB 접촉 전에 old-fence가 계속 유지돼야 한다. 새 기동의 crash recovery/의미상 DB 정합·앱 자격은 별도 요건이며 start 성공만으로 writer를 허용하지 않는다. start timeout/세대 불명은 NO_WRITER/추가start0이다. A는 현 자료에서 이 재접속 배제 조건을 충족하지 못한다.

## 3. B — A를 충족하지 못할 때의 최소 실질 격리 대안1개

**옛 자원·volume·credential을 그대로 보존하고 새 private execution domain에만 새 server/data와 접속 capability를 공급한다.** 옛 자원의 소유/다른 사용자 문제가 있으면 옛 container에 정지 조작을 하지 않는다. 단순히 ID/DB명/port만 바꾸는 안이 아니다.

B의 필수 분리는 (a)옛127.0.0.1:5434와 옛 network에 publish하지 않는 private endpoint/network namespace, (b)옛 DB volume/storage를 공유·복사하지 않는 새 persistent namespace, (c)옛 client가 보유하지 않은 접속 credential·실행 capability로 새03/05 client만 들이는 경계다. 옛 credential이나 옛 OS user용 DPAPI를 그대로 재사용하지 않는다. trusted domain 관리자의 새 domain 배타 관리와 옛 client의 도달 불가를 실제 attest할 수 있어야 하며 같은 Docker 관리 권한자를 배제할 수 있다고 주장하지 않는다. 기존 privilege 경계로 성립하지 않으면 필요한 principal/network/secret provision 권한이 정확히 허용될 때까지 NO_WRITER다.

이 조건이면 actual01의 역사적 접속 대상이 불명확해도 옛 server work는 옛 data/endpoint에 남고 새 domain writer와 같은 DB/data에서 경쟁하지 않는다. host CPU/I/O 경쟁이나 외부 관리자까지 격리하는 보장은 아니다. 필요한 공유 자원 제약은02의 위협/실행 policy에 명시한다. 옛 데이터 이동·옛 schema 복구나 옛 DB 연속성을 검증한 것으로 취급하지 않는다. 새 domain의 명시 fixture/새 schema 준비도 미래 별도 승인할 실제 작업이다. O17 새 domain 검증 증거는 옛 actual02/옛 live 연속성의 PASS가 아니다.

필요 결정은 새 domain exact 소유자·namespace/endpoint/volume/credential 배포 능력·배타 controller, 자원 생성과 미래 schema/data 투입 범위, 옛 자원 보존 영향, 원 E7에서 미래 domain으로의 명시적 eligibility 변경이다. 이를 현재 허가 완료로 표시하지 않는다. 새 grant는 새 boundary의 실질 채택과 독립 review 뒤에만 발행하며 옛 횟수/실패를 reset하지 않는다. 분리를 증명할 수 없는 B는 중단하고 옛·새 어느 쪽에도 writer를 시작하지 않는다. read-only SELECT1로 B를 대신하는 안은 P1 거절을 그대로 유지한다.

## 4. 성공/실패에 따라 실제로 바뀌는 처분

| 미래 상태/관측 | 바뀌는 사실 | 확정 처분 |
| --- | --- | --- |
| identity/소유자/중단 영향/daemon/다른 volume writer 불일치·불명 | 승인 자원을 안전하게 통제할 수 없음 | A mutation0/no stop/no restart/no writer. B 실분리가 성립할 때만 별도 채택 후보 |
| current liveness 불명/metadata 불가/실권한 거절 | positive generation binding 없음 | no signal/no connection/no writer. 거절 반복/다른 runtime 우회 없음 |
| signal 접수뿐, wait/terminal/전체 task 종료/증거 저장 timeout·UNKNOWN | server 생존/세대 종료를 확정 못 함 | quarantine/NO_RESTART/NO_WRITER, 추가stop/kill/start/query0. 옛 자원·증거 보존 |
| G0 종료 positive이나 nonzero/crash/OOM/volume recovery 불명 | G0 정지 사실은 얻어도 보존형 재기동 조건 없음 | 정지 상태 보존/no restart/no writer. repair/복구 필요 시 별도 영향 판단 |
| G0 clean 종료 positive이나 옛 client/controller 재접속 배제 불가 | G0 생work는 종료, 미래 같은 endpoint에서 경쟁 가능 | A 정지 유지/no restart/no writer, B만 실분리 조건부 후보 |
| G0 clean 종료+client/controller 배제+volume 배타+review된 G1 입력 모두 충족 | 같은 domain 세대 간 생work와 재접속 경쟁 통제 가능 | 별도 exact 승인으로 start1 검토 가능. G1/미래 caller·writer 적합 관측 전 writer0, 옛 actual01은 UNKNOWN 유지 |
| B endpoint/data/capability 배제가 실제 증명되고 별도 정책·구현·실행 review/승인 충족 | 옛 work가 미래 data 영역에 간섭 못 함 | 새 domain 제한 writer 검증을 별도 목적으로 검토 가능, old grant/guard 모두 불변 |
| B도 증명/권한/영향 조건 미충족 | 사용 가능한 배타 future domain 없음 | 최종 NO_WRITER. 추가probe/다른ID 발행을 해결로 취급하지 않음 |

P1과 달리 positive 세대 종료는 현재 server work 종료, B의 실격리는 미래 data/capability 비중첩이라는 실질적 선택을 바꾼다. 모든 결과를 단순 추가 readiness로 되돌리지 않는다. 현시점에 A의 성립이나 B의 권한을 선언하는 것은 아니다.

## 저장 근거/실시 범위와 다음 담당

- [actual01 receipt](C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-api-ready-20261023-01/actual-01-result.json) SHA256 e3e918d14505b35d1ed4ec57d11e2c8c912121d3dcc8165211ae9e99dd158d4a, [원 tool capture](C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-api-ready-20261023-01/actual-01-tool-observations.json) 3a5738d740274d3b9815e72a03a01d5b0814f6ea7a69da796566d63497bbc240. 독립 [actual01 해석](C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-OCR-001-08-api-ready-actual-01-20261024-01.md)을 재사용.
- [start 저장결과](C:/Dev/qa-visual-automation/.orchestration/handoffs/BACKEND-OCR-001-03-isolated-db-start-execution-20261018-01.md), 지정 step-container_owned/running-result를 읽음. running receipt SHA291c238827bb61d8e1bbd80d962f4fd73e62afaafbd038ab5e065ce0630c7cac. [compose](C:/Dev/qa-visual-automation/backend/dev/isolated-db/start-20261018-01/compose.json) SHAba2ed6adfdf71a07b1793d280fc3eaac238da3208e69d346c2cbc23dbfc7e4dd/[policy](C:/Dev/qa-visual-automation/backend/dev/isolated-db/start-20261018-01/policy.ps1) SHA62adaa717f43ab431658421b2dc2728f54179a24855d619e560ee35c07c77175의 저장 당시 설정·판정을 정적으로 대조. 현재 Docker 상태 조회 없음.
- [E7](C:/Dev/qa-visual-automation/.orchestration/handoffs/PM-real-integration-entry-decision-20261030-01.md) SHAe8f06562143c87697cf3413532c5d6ba89e007b3d1deea04c9b9958582ac395b, [P1 거절](C:/Dev/qa-visual-automation/.orchestration/handoffs/PM-db-future-readonly-policy-disposition-20261030-01.md) SHA083f27e484ad0750d49a1d7d98b76429ec436995d28632a58f33a2001e51236d, [기존 위험review](C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-DB-future-readonly-policy-risk-20261030-01.md)를 전체 읽고 readonly 재probe 제안을 재개하지 않음.

Actual: 지정 저장 text/비secret metadata hash와 source 정적 읽기, handoff 최상위 한정 filename 확인, 이 NEW MD 작성뿐. live AGENTS SHA c8c5e9e9ef27f19090c6e206dbcc14eaf7e0d73f111f5af30b2cb0b219c3f739 읽음(첫 긴 표시에서 잘린 부분은 tail로 보완). 만료된10/30 일일 확대를10/31 실행 권한으로 이어받지 않고 무기한 통상 파일 생성·범위 내 조율 규칙 준수. 새 runtime/DB/Docker/query/stop/start/DBwrite/secret 읽기/시험/설치/ACL/삭제/push0. 제품/sharedmaster/02policy/기존 증거 수정0, PS25/pytest37은 기존 성공 재사용, 새PASS0.

Next PM→02: 이 operational 조건을02 future-writer 정책에 결합→08 독립review→정확한 영향·권한이 보이는 최종 인간 결정. 실행 packet·controller/attestation 구현·새 domain 생성은 모두 별도 미활성화. actual01 CONSUMED/readinessFAIL/DBclosureUNKNOWN, 원guard, actual02 NOT_AUTHORIZED, Phase3 BLOCKED 유지. 새agent/chat/중복배정0. 원본writer는 MD-first 안전 경계, running process/approvalwait 이전 없음. 후속은 본MD/근거 전체를 읽고 single-writer/모델actualunverified/소진 역사를 보존하며 전달 성공과 정책 채택·실제 착수를 구분한다.
