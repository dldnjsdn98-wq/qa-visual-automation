# Handoff — ARCH-OCR-001/02 E7 서버 퇴역·분리 선택

- 날짜: 2026-10-31 Asia/Seoul. Root: C:/Dev/qa-visual-automation.
- Task / owner: 기존 ARCH-OCR-001 /02 Architecture. 원본 chat 01a06f38-6916-7d00-998d-649ed5482d43.
- 제출: PM 01a06f36-8c18-7e01-8783-34f726415b9b → 독립08 검토.
- 난이도 최상: 역사 UNKNOWN과 미래 writer 경계 변경. requested gpt-6.1-sol/xhigh, actual unverified.
- 상태: 정책 선택 설계 제출. 정책 미채택·실행 미승인. actual02 NOT_AUTHORIZED.
- Branch / commit: null/null. 변경: 이 own NEW handoff 1개만.
- 직전 D1 제출과 도구 호출은 모두 종료됐으며 중복 진행 작업 없음. runtime/process 조회로 idle을 확인한 것은 아님.

## 1. 추천하는 한 선택

**기존 5434 서버를 비파괴 종료한 뒤 재가동하지 않는 보존 자원으로 퇴역시키고, 물리 데이터 경로·endpoint·접속 capability가 다른 새 자원에만 다음 writer를 허용한다.**

단순 stop→같은 5434/credential/datadir 재시작은 추천하지 않는다. 서버 세대가 끝나도 원 client 또는 그 재시도자가 같은 접속 정보를 사용해 돌아올 수 있고, 제어되지 않은 다른 writer가 재접속할 수 있기 때문이다. 따라서 이 선택은 positive shutdown과 old-resource 재사용 금지, 새 capability의 도달 범위 제한을 하나의 전환으로 묶는다. 새 ID/nonce만 부여하는 안이 아니다.

종료가 확인되지 않은 채 새 자원을 병행 가동하는 예외도 포함하지 않는다. shutdown/소유권/capability 경계 중 하나라도 UNKNOWN이면 미래 writer는 계속 금지한다. 성공한 경우에는 서버 생존 자체를 끝내고 옛 접속 정보의 새 자원 도달도 막으므로, read-only P1 제안과 달리 미래 허용 판단이 실제로 달라진다.

역사 actual01의 connection_closed=false / DBclosure UNKNOWN / CONSUMED / readiness FAIL은 영구 보존한다. 새 종료 증거는 전환 시점 이후 old server가 작업하지 못한다는 증거이며 과거 client close·commit·rollback 결과를 복원하는 증거가 아니다.

## 2. 고정 입력과 현재 사실

아래 저장 문서만 whole-read/해시 확인했다.03이 별도로 맡은 원 client 종료·자원 소유권·기술 가능성 조사를 중복하지 않는다.

| 문서(.orchestration/handoffs/ 기준) | bytes | SHA256 |
| --- | ---: | --- |
| PM-real-integration-entry-decision-20261030-01.md | 3860 | e8f06562143c87697cf3413532c5d6ba89e007b3d1deea04c9b9958582ac395b |
| PM-db-future-readonly-policy-disposition-20261030-01.md | 3270 | 083f27e484ad0750d49a1d7d98b76429ec436995d28632a58f33a2001e51236d |
| REVIEW-DB-future-readonly-policy-risk-20261030-01.md | 3227 | 0006601e728cff632ef365449b5611812f9950294425105f4a1e4dc4c73e2352 |

추가 기준: live AGENTS SHA256 01209977bbbaa5bf2ad4e9b0f1890695b9d1e384e593be996aa46fe5794ae0a4, 기존02 역할 지침과 TEMPLATE.md 재사용. 2026-10-30 한시 자율권은 만료됐으며, 지속 개발·시험/파일 작업 승인과 소유권·독립 검토 제한은 유지한다.

저장 근거상 대상은 승인된 격리127.0.0.1:5434, container **3f93f17d465f8d4ea54f31a9e49a297e7304f3173c20504da7df54e6dab7b506**, nonce **c85d2ff4075a401a99823b6cd657459e**, network **f8feb88c00b01fa298a6a4cb0646ccd5827a94be486919107a3c676dc7ea410f**다. 현재 존재·상태·PGDATA·mount·restart policy는 이 설계에서 관측하지 않았다. 이 대상이 actual01이 접촉한 서버 전체와 일치하는지도03의 저장 증거 결합이 필요하며 임의 추정하지 않는다.

## 3. 대상·보존·서비스 영향

| 항목 | 한정 범위 |
| --- | --- |
| 퇴역 대상 | 위 full container ID/nonce/network와5434 binding에 해당하는 자원만. 이름·port만 일치하는 대체 container 금지 |
| 보존 | old container, 정확 PGDATA/mount/volume, DB/WAL/로그, 기존 secret reference, 원 receipt/guard/manifest·시험 증빙. rm/prune/volume 삭제·초기화·복원·migration·데이터 복사 없음 |
| 정상 종료 효과 | 지원되는 PostgreSQL clean shutdown은 WAL/checkpoint 등 정상 파일 쓰기를 수반할 수 있다. committed 데이터는 정상 종료 의미에 따라 보존하되 진행 중 transaction은 rollback될 수 있다. actual01의 과거 commit 여부나 미확정 데이터를 살렸다고 주장하지 않음 |
| 서비스 영향 |5434에 의존하는 API/worker/client는 전환 시간부터 사용할 수 없다. old 서비스 자동 재시작/자동 failover 없음.5433 및 기존 storage/local은 변경하지 않음 |
| old 자원의 이후 처분 | 종료 확인 후 보존 상태로 계속 정지. 새 세대와 동시에 켜거나 기존 endpoint로 재연결하지 않음. 복구 목적 재가동도 별도 검토·명시 결정 대상 |
| 새 자원 후보 |127.0.0.1:5435, container qa-api-ready-writer-g2-20261031-01, network qa-api-ready-writer-g2-net-20261031-01, data volume qa-api-ready-writer-g2-data-20261031-01. 모두 **미생성 후보명**이며 존재/가용성 주장 아님 |
| 새 자원 데이터 | old PGDATA/WAL/tablespace/외부 mutable 경로와 공유하지 않는 fresh storage. old DB를 attach/clone/import하지 않음. source별 승인 migration/최소 seed는 별도 정확 새 자원 실행 범위에서만 |
| 새 capability | 새 endpoint+network/target binding+새 자원 전용 role/DB/secret reference. old credential 재사용·공개/기본 fallback·old5434 alias 재지정 금지. secret 값은 문서·stdout에 기록하지 않음 |

후보5435/자원명이 이미 사용 중이면 다른 이름·port를 자동 선택하지 않는다. exact 계획 불일치로 진입을 닫고 범위만 정정 검토한다. 새 ID는 증빙 연결용이며 isolation의 근거는 별도 storage/endpoint/auth reachability다.

## 4. 실행 전에 필요한 최소 입력과 소유권

PM이03의 독립 저장 증거 결과와 이 설계를 결합한 후08이 검토한다. 아래 빈칸은 실행 binding에 필요한 값이다. 선택 자체의 서비스·데이터·허용 결과는 이 문서에서 확정해 제안하며 단순 “입력이 더 필요함”으로 판단을 미루지 않는다.

1. **old 귀속**: actual01→위 exact 서버 binding, 원 owned client/child/outer 및 재시도·supervisor의 종료 근거. 다른 known active client/writer의 owner와 정상 종료 인계. 원 client의 무해함을 client PID 부재만으로 추정하지 않는다. 수명 미확인 실행을 통째로 면제하지 않는다.
2. **자원 경계**:03이 저장 증거로 제공하는 old image/STOP signal·PostgreSQL 종료방법, exact PGDATA/mount/volume 및 공유 경로 유무, Docker restart policy와 compose/service 자동 기동 주체. 이 설계가 새로 secret/host를 조사하지 않는다.
3. **통제권**: PM 단일 전환 owner,03 단일 executor, 관련 API/worker/test owner의 admission freeze 인계. 자동 restart/startup job을 정상 관리 경로에서 정지·억제할 수 있어야 한다. Docker 자체/host 정책·다른 프로젝트 서비스를 포괄 정지하지 않는다.
4. **새 reachability**: 원 client/retry가 고정 old target만 사용하며 새 endpoint/secret/일반 DB 관리자·secret-provider 권한을 얻지 않는다는 근거. 같은 host 사용자/광범위 Docker 관리자 접근을 “새 암호니까 격리”라고 단정하지 않는다. 그 능력을 가진 잔존 client는 소유 종료가 확인될 때까지 차단한다.
5. **정확 실행 packet**: 현재 로컬 qualified image의 immutable ref(no pull), 후보 새 자원 boundary 검증, 새 role/DB/secret-reference 생성·전달 범위, finite stop/관측 명령·deadline·각 owned process 종료 방식·증거 경로. 필요한 current metadata 확인은 packet 안에 한정하며 별도 read-only readiness/SELECT1를 다음 결정의 전제로 부활시키지 않는다.

기술적 전제가 성립하지 않으면 이 선택은 **실행 부적격**이다. 다른 writer의 미종료를 actual01 UNKNOWN 예외로 넘기거나 기존 자원 초기화로 대체하지 않는다.

## 5. 미래 전환 절차와 실제 경계 변경

아래는 리뷰용 행위 순서이며 실행 명령/권한 부여가 아니다.03의 정확 명령이 준비되고 별도 승인되기 전에는 Docker/DB 호출0이다.

1. **FROZEN**: PM이 기존5434 및 전환 대상 서비스에 새 admission·재시도·writer 실행을 막는 단일 전환 소유권을 취한다. 진행 중 실행을 무단 중단하지 않고 담당 owner에게 정상 종료를 인계받는다. known active/미귀속 실행이 남으면 여기서 정지한다.
2. **NO_RESTART**: 정확 old container의 자동 restart를 정상 관리 설정에서 억제하고 모든 소유 startup 주체의 old resource 재가동 금지 인계를 받는다. 필요한 container metadata 변경은 사용자 결정 범위에 포함하되 현재 적용하지 않는다. folder ACL/security 해제나 host-wide Docker 중단으로 대체하지 않는다.
3. **CLEAN_STOP_REQUESTED**: exact old PostgreSQL만 지원되는 clean shutdown으로 종료한다. 기본 stop의 timeout 뒤 force-kill로 넘어가는 동작은 허용하지 않는다. 진행 transaction rollback 가능성이 명시된 clean mode를03이 image 근거와 결합해 고정한다. logical admission freeze만으로 server 작업 종료를 주장하지 않는다.
4. **TERMINAL_CUTOFF**: 아래 positive 증거가 모두 있어야 한다: exact 대상/기존 generation 일치, 정상 PostgreSQL shutdown 완료, container/server 프로세스 세대 종료의 authoritative 결과, force/OOM/자동 재기동 없음, stop control 호출 및 소유 child/outer 실제 종료, 재시작 억제·owner 인계 지속. exit code 하나/port closed/SELECT1 실패/로그 한 줄만으로 전체를 대신하지 않는다. 시간 제한 내 하나라도 미확인이면 UNKNOWN이다.
5. **RETIRED**: 종료 시점 이후 old resource는 계속 정지·재사용 금지한다. 보존 data volume은 어느 서버에도 재장착하지 않는다. old endpoint·credential로 재연결해 상태를 보충하지 않는다. receipt에는 “현재부터 물리 서버 세대 종료”만 새로 기록한다.
6. **NEW_CAPABILITY_BOUND**: 위 증거를08이 검토하고 PM이 이행 수락한 뒤, 승인된 fresh5435 자원만 만든다. old network/mount/secret/alias/fallback이 섞이지 않고 new writer만 scoped capability를 받는 것을 검증한다. old client가 새 capability를 얻는 경로가 있으면 진입 금지다.
7. **FUTURE_ELIGIBLE**: 미래 전용 E7 조건을 충족했다는 수락만 가능하다. 실제 writer는 별도 real caller/driver/qualified image·source·schema·정확 명령/횟수·종료 계약과08 검토 및 PM 활성화를 모두 갖춘 뒤에만 실행한다. actual02/O17/과거 소진 권한을 자동 활성화하지 않는다.

종료 요청은 packet당1회로 한정해 제안한다. 종료 deadline 초과나 control 결과 미확인은 재요청/kill/restart를 하지 않고 UNKNOWN으로 남긴다. 미확인 stop 작업이 남은 상태에서 새 서버를 start하지 않는다. tool 승인 차단도 같은 동작을 다른 도구로 바꾸지 않는다. 표준 시험 max2를 stop 반복 권한으로 해석하지 않는다.

## 6. 결과가 실제로 바꾸는 미래 처분

| 결과 | 이후 허용/차단 |
| --- | --- |
| 대상/nonce/mount/소유권 mismatch | stop0/new resource0/writer0. 대체 대상·fresh label로 우회하지 않음 |
| clean stop 실패 또는 프로세스가 계속 동작함 | old admission freeze 유지. restart/new server/writer0. 정확 실패 근거를 PM에 전달; force 종료는 별도 정책이지 자동 fallback이 아님 |
| stop/control/owner/재기동 여부 UNKNOWN | 원 UNKNOWN에 새 불확실성을 더했음을 보존. 겹치는 신규 접촉·start·writer0, 미확인 실행을 중복하지 않음 |
| positive cutoff지만 capability/storage 분리 또는 다른 owner 종료 미충족 | old는 정지 보존. 새 writer0. stop 성공만으로 E7 통과 금지 |
| positive cutoff + old 재기동 금지 + 새 분리 boundary + 소유 종료 모두 입증/수락 | 전환 이후 old server 작업 및 old capability와 겹치지 않는 새 target에 대해 **미래 E7 eligibility만 충족** 가능. 새 writer 승인 packet 단계로 진행 가능하며 actual02 실행0 |
| 새 writer 실행/종료가 다시 FAIL/UNKNOWN | 새 capability admission 닫음, 다음 contact/writer0. old5434로 fallback하지 않고 해당 future attempt의 own 종료·증거 게이트 적용 |

성공은 별도 물리 종료·접속 경계를 만들어 미래 eligibility를 열 수 있고, 실패/UNKNOWN은 열지 못한다. 모든 결과 뒤에 같은 위험 수용 질문을 다시 남기는 read-only P1과 다른 이유다.

## 7. 계약 E7 delta와 불변 증거

제안할 미래 조건은 다음 논리곱이다:

**사용자 exact 전환 정책 채택 + trusted old-resource terminal cutoff receipt + old retired 유지 + old/new storage·endpoint·capability 분리 + 다른 실행 소유 종료 +08 수락/PM 직렬화.**

이 조건을 갖춘 새 target의 미래 실행에 한해서만 actual01의 미해소 server-work 종료 기록 때문에 영구 금지되던 eligibility를 대체한다. 그 근거는 실제 cutoff 이후 old 서버가 계속 작업할 수 없고 old 접속 정보로 새 서버에도 들어갈 수 없다는 통제다. 과거 UNKNOWN을 허용 가능한 것으로 일반 수용하거나 다른 known active 실행을 면제하는 조건이 아니다.

원 actual01 receipt, 원 check.ps1 49행 NO_SAFE_REMAINING_ATTEMPT, 기존 guard 및 소진 grant는 수정/재실행/재발급하지 않는다. 원 guard가 supplemental receipt를 받는다고 주장하지 않는다. 미래 contract는 별도 명시된 전환 receipt와 새 capability에만 결합하며, 기존 guard를 끄고 같은 원 target에 재진입하는 구현은 이 선택에 부적합하다. 새 실행 ID만으로 그 조건을 충족할 수 없다.

Phase3 BLOCKED, actual01 CONSUMED/readiness FAIL/DBclosure UNKNOWN 및 actual02 NOT_AUTHORIZED는 현재 그대로다. 새 eligibility가 성립해도 제품 수락이나 실제 통합 성공과 동일하지 않다.

## 8. 사람이 결정할 정확한 최소 선택과 준비 범위

PM/08 검토 후 사용자에게 제시할 **단일 추천 결정문**:

> 역사 actual01 DBclosure UNKNOWN과 기존 실행 제한을 보존하면서, 지정된5434 container의 정상 clean shutdown 및 자동 재기동 억제·영구 보존 퇴역을 승인하고5434 의존 서비스 중단을 수용한다. commit 미확정 transaction의 rollback 가능성과 old data를 새 DB로 가져오지 않는 fresh5435 환경을 수용한다. positive 종료·소유권·분리 증거가08 검토와 PM 수락을 통과한 경우에만 제안된 별도 network/data/credential의 새 자원 준비 및 이후 정확 writer 승인 절차로 진행한다. force kill/DB 초기화·삭제/기존5433 변경/old 재가동/actual02 자동 실행은 승인하지 않는다.

이것은 격리 개발DB의 lifecycle·데이터 baseline·미래 E7 정책을 바꾸는 결정이므로 통상 개발 승인으로 대신하지 않는다. 아직03 결과·08 검토를 결합하지 않았으므로 이 문서 전달을 사용자 승인 대기로 등록하거나 지금 사용자에게 추상 질문을 보내지 않는다. 선택의 행위·영향·결과는 위와 같이 완성했으며, PM이03의 기술 가능성/소유 근거와 정확 실행 packet을 결합해 최종 검토 가능한 형태로 제시한다.

통상 승인 범위에서 할 수 있는 다음 준비는 이 제안의 독립 검토와 정확 packet/source 범위 정리다. 실제 Docker stop/update/start/create, 새 DBrole/secret 발급, caller 실행·writer는 아직 별도 미승인이고 이 설계의 source 착수 권한도 아니다.03은 저장 증거 feasibility만 별도 담당하며 이 문서가03에게 runtime을 배정하지 않는다.

## 9. Commands / 결과 / 다음 owner

실행한 것은 named handoff 파일명 검색, 위3문서 전체 읽기·bytes/SHA256, AGENTS 관련 조항 읽기, own NEW handoff 작성 및 전체 readback/hash뿐이다. 첫 AGENTS tail의 escaped 출력이 길어 일부 표시가 잘렸으며 이미 제공된/읽은 지침을 재사용했고 이를 새로운 whole-read로 주장하지 않는다. 독립03 결과를 읽었다고 주장하지 않는다.

제품 코드/runtime/DB/Docker query·stop·쓰기/secret 읽기/HTTP/native/host/process 조사/설치/ACL/삭제/테스트/typecheck/build/commit/push: **NOT_RUN /0건**. 기존 fake·source·시험 완료를 반복하지 않았고 기존 명세/공유4를 수정하지 않았다.

Acceptance: E7 미래 정책 delta 검토 요청이며 PASS 주장0. Review requested: PM이03 증거와 통합해08 독립 검토. Next owner: PM. 실제 위험 완화는 설계의 물리 통제를 이행하고 positive 증거가 수락된 뒤에만 관측 사실로 보고한다. 이번은 완성된 한 선택의 설계 제출이며 정책 채택/실행·종료/새 writer 진입 완료와 구분한다.

