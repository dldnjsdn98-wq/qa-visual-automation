# REVIEW-OCR-001 /08 — binding source와 focused fake candidate

2026-10-30 Asia/Seoul. **CHANGES_REQUESTED — implementation/fake preparation P2 3건**. ACCEPTED_SOURCE_AND_FAKE_PLAN_ONLY를 부여하지 않는다. accepted02r1의 BIND-CALLBACK-01/BIND-FINISH-01 CLOSED_DESIGN은 유지하며 설계를 다시 열지 않는다. 아래는 그 계약의 구현·검증 준비 지적이다.

기존 독립 Reviewer08, 난이도 상/requested gpt-6.1-sol/high/actual unverified. PM Astra/medium 유지. Root C:/Dev/qa-visual-automation. Branch/commit null/null. PM의 이번 Backend03 최소 source/fake-candidate 검토 배정에 따른다. 11refresh 수정본 재검토는 별도 대기 범위다.

## 입력·실제 작업

03 whole-read report: .orchestration/reports/BACKEND-OCR-001-03-api-ready-binding-20261030-01.md, 12257 bytes / `441d0d75ce76bb4dcbcda80a7977930d85142eed5073cf0e16a6e9f54f140ea6`.

Matching handoff: .orchestration/handoffs/BACKEND-OCR-001-03-api-ready-binding-20261030-01.md, 7377 / `29836ee518387a0e4270b8a027487a5be02957d4dcf0729ac5b369405d72664c`.

Candidate: .orchestration/reports/BACKEND-OCR-001-03-api-ready-binding-20261030-01/candidate-pins.json, 6972 / **`8ddf8a768fcbc3b6c380c6961ce6cd42d244f4c7bb269526b46a21fb26e2d4e1`**. 26 public 입력의 bytes/hash와 파일 및 전체 ancestor nonreparse: **모두 MATCH**. 정의만 읽었고 exe를 실행하지 않았다.

|새 source under root|Bytes|SHA256|
|---|---:|---|
|backend/dev/isolated-db/api-ready-observation-20261025-r2/runtime-binding.py|27805|32e7b42863f5e42a191095d2115a05a22f6a4e4ccfb0658d46835e80cea6efb8|
|backend/dev/isolated-db/api-ready-observation-20261025-r2/caller-binding.ps1|2336|31cb205fa4b700d736c550aac11386cda4c40e0b99553ac80e6ffc250f219ef0|
|backend/dev/isolated-db/api-ready-observation-20261025-r2/validate-binding-fake.ps1|8398|0e81d2bdf96962297816208ec8bae2fa9e3f2341b5c1987a588a612ec160d9a2|
|tests/backend/test_prototype_ready_runtime_binding_delta.py|23382|478245fc0cd8a14ee6c501ebd5347eda59bacf0af0d729cc652b081ea537cb9c|

Named static reads: 위4파일, source activation, accepted original02/r1 amendment와 matching08 review, 호출되는 gate/r2/legacy 정의 및 parent policy/environment/owned-child monitor, old check49의 제한된 부분과 pinned predecessor 선택 필드. Live AGENTS/08 role/template 및 shared4의 관련 식별자를 읽었다. 일부 결합 출력 및 shared4의 긴 역사 행은 잘려 정적 판단에 필요한 source 구간을 별도로 표시했다. 전체 shared history 재검토나 과거 거부 폴더 검색·원로그 차단 재시도는 하지 않았다.

실행한 것은 파일 읽기/크기·SHA256·경로 속성 대조/목적지 존재 확인뿐이다. **31 pytest +25 parent PS assertions 전부 NOT_RUN**. Reviewer import/compile/product-parser/pytest/runner/native/DB/HTTP/credential read-stat-hash-decrypt/host 실행0. 환경 helper를 dot-source하거나 환경 값을 출력하지 않았다. 제품·03·PM shared4 변경0, own NEW report/handoff만 작성한다.

## R08-BIND-SOURCE-FINISH-001 / P2 — storage 결과 기록의 잠금 실패도 TERMINAL UNKNOWN으로 닫아야 함

대상 runtime-binding.py:564–568, 연결 _set:313–334 및 finish:477–499.

첫 finish는 CLAIMED로 전이한 뒤 cleanup/listener 관측을 마치고 storage probe를 호출한다. 그 직후 `_set('storage_absent_after', absent)`는 `_enter()`가 gate lock을 얻지 못하면 BindingRejected를 던진다. 이 호출은 finish의 try/except 밖에 있다. 따라서 첫 호출이 public UNKNOWN을 반환하지 않고 예외로 탈출하며 `_state='CLAIMED'`, `_terminal_json=None`, operation FINALIZING이 남는다. 다음 finish들은 CLAIMED 분기에서 비권위 pending UNKNOWN만 반환하고 TERMINAL로 닫지 못한다. 중복 dispose는 막지만 계약이 요구한 한 번의 확정된 terminal 결과와 실패 사유를 발행하지 못한다.

정적 반례, 실행0: 정상 fake lifecycle 후 두 번째 storage probe에서 기존 fake Lock.available=False를 주입하고 유효한 absence 결과를 반환한다. probe 자체는 성공하지만 바로 뒤 `_set`이 위 경로로 실패한다. 실제 gate contention에도 같은 비차단 획득 실패 경로가 있다. 현 시험은 첫 finish gate 실패와 resolver 뒤 최종 commit lock 실패만 다루며 이 중간 관측 기록 실패는 다루지 않는다.

수정: claim 이후 이 관측/기록 경계의 실패를 control-owned terminal null UNKNOWN으로 확정한다. 이미 소비한 cleanup/dispose/listener를 재시도하거나 공유 record를 추정 복구하지 않는다. 최초 반환과 반복 반환은 같은 immutable terminal outcome이어야 하며 diagnostics도 TERMINAL이어야 한다. 해당 시점의 lock failure를 넣는 focused fake와 dispose/listener/lock 재시도0 확인을 요청한다. accepted gate를 바꿀 필요는 없다.

## R08-BIND-FAKE-IMPORT-001 / P2 — socket tripwire를 설치하기 전에 inert 표준 의존성 초기화를 끝내야 함

대상 test_prototype_ready_runtime_binding_delta.py:61–77; runtime-binding.py:20–22; legacy ready.py:2.

world fixture는 socket.socket을 함수 deny로 바꾼 뒤 load_dependencies()를 호출한다. legacy 정의를 처음 읽으면 실제 `import asyncio`가 실행되고 fake asyncio 대체는 그 뒤에야 이뤄진다. asyncio/ssl이 아직 초기화되지 않은 child에서는 Python3.12의 asyncio 의존성 초기화가 ssl의 SSLSocket을 socket.socket에서 상속해 정의하는 경로를 갖는다. 이때 base가 이미 class에서 deny 함수로 바뀌어 import 자체가 형식 오류로 끝날 수 있다. 실제 네트워크 호출과 무관한 표준 class 정의가 fixture를 중단한다. 현재 test module은 asyncio/ssl을 먼저 읽도록 명시하지 않는다.

이는 **cold-import 조건의 정적 실패 경로**다. 현재 .venv/site/pytest가 우연히 해당 모듈을 선행 로드했는지는 실행·조회하지 않았고, 고정 candidate가 실제로 실패했다고 주장하지 않는다. 하지만 no-conftest/no-autoload의 새 child가 그러한 선행 로드에 의존하면 재현 가능한 fake 준비가 아니다.

수정: 실제 효과가 없는 필요한 표준 의존성 초기화 순서를 tripwire 전에 명시하거나, 표준 class 정의를 훼손하지 않는 차단 seam을 사용한다. 실제 socket 생성/네트워크/프로세스/driver/파일변경 trap은 유지한다. 제품 run()·실제 app/driver import나 warm-up 실행으로 대체하지 않는다. 후속 정확 fake 실행에서 fixture setup이 완료된 후 등록된 실제 callbacks의 assertions에 도달했는지 확인한다.

## R08-BIND-FAKE-COVERAGE-001 / P2 — 새 connect wrapper의 두 실패 경계 사례가 빠짐

대상 test_prototype_ready_runtime_binding_delta.py:248–270,422–428,459–462 및 retained original02 plan의 최소 fake 항목58.

원 계획이 유지한 필수 사례는 connector가 handle 반환 전에 예외를 던지는 NO_HANDLE_UNKNOWN 경계와, handle 반환 뒤 인증/identity/handoff 실패의 first-failure/once-owner-close 매핑이다. 현재23개 함수/31개 parameter cases에는 이 두 경계를 유발하는 사례가 없다. connect phase 사례는 connector 안에서 uncorrelated handle_error를 호출한 뒤 정상 raw를 반환하며, target rejection 사례는 connector 진입 전 차단이다. dispose raise/open은 반환 뒤 proof/handoff 실패와 다른 경계다.

이 누락은 기존 gate matrix 전체 재실행을 요구하는 것이 아니다. 새 binding.connect가 예외를 일반화하고 reservation을 retire하는 glue를 만들었으므로, 실제 등록 do_connect callback을 통해 두 예외 경계가 기존 gate의 dbapi_calls/physical_connections/db_failure/db_close/close_attempts를 왜곡하지 않는지 확인해야 한다.

수정: 필요한 최소 두 focused cases를 기존 fake seam에 추가한다. connector-raise는 실제 contact/driver 종료를 추측하지 않고 NO_HANDLE_UNKNOWN/명시 close0; returned-handle proof 또는 handoff 실패는 원 first diagnosis/정확한 owner-close 최대1/그 성공·미확인 결과 보존/중복 cleanup0을 검사한다. handle_error가 이를 SQL completion으로 오인해 busy를 해제하지 않는지도 해당 glue 경계에서 확인한다. 기존 suite와9개 exit fixture를 재실행하지 않는다. case count·candidate pins·설명은 수정본에 맞춰 새로 제출한다.

## 지적 외 source/plan 대조

- callback: 강한 context 참조·retired 이력, binding/token identity, phase 및 checkout generation, raw/connection/record/cursor가 연결돼 있다. SQL_BEGIN 정상 반환 후에만 attachment와 success를 공개한다. A pending/B rejected/그 B error가 A를 해제하지 않으며 reused context는 영구 ambiguous다. SQL_COMPLETING 예약이 중복 after/error를 배제한다. 실제 exact-bool many와 관측 문자열의 기존 SELECT/SHOW eligibility를 base에 전달한다. 완료/첫failure 의미를 새 판정자로 복제하지 않는다.
- checkout/checkin: 동일 raw/record lease와 idle/정확한 base return을 확인한다. rejected begin은 base busy가 안전하게 끝난 자기 reservation만 retire하고 예외 경로에서 _busy를 직접 false로 만들지 않는다.
- lock: control->gate 순서이며 gate 메서드/connection properties/context setattr/dispose/socket/storage/accepted snapshot·resolver는 공유 lock 밖이다. actual threaded interleaving PASS는 아니다. R001은 이러한 비차단 잠금 실패 후 finish 결과 수렴에 대한 구현 결함이다.
- finish: OPEN->CLAIMED 선점, reentry pending/null UNKNOWN, 별도 cleanup-decision/dispose-entry/result, listener attempt와 fileno 관측, candidate COMPLETE의 resolver/commit revalidation 및 terminal detached copy 구조를 구현했다. 초기 gate 실패와 일반 deferred 경로는 terminal UNKNOWN으로 닫으며 재시도·추측 cleanup을 하지 않는다. R001의 관측 기록 경계 때문에 finish 계약 전체를 닫지는 않는다.
- 실제 관측 필드: setup/storage/bind 함수 결과를 검사하고 legacy observe의 lifecycle/HTTP/server/transport/idle 필드는 locked record adapter로 들어온다. DB 필드는 gate가 소유한다. fake가 final flag를 직접 채워 정상 경로를 만드는 구조는 아니다. 실제 setup/app/ASGI/DB 정당성은 미검증이다.
- parent: caller-binding은 fabricated-only 정의이며 real launcher/credential branch가 없다. r2 strict53-or-null child 및 accepted/health/lifecycle outcome을 그대로 두고 actual outer/wrapper/native exit와 aggregate verified/accepted를 별도로 보존한다. 네 selected wire records의 전체 outcome 비교와 exit mismatch/정확 int-null-bool-string-sentinel cases를 준비했다. 계산상 parent25 checks/pytest23 functions+parameter 확장31 cases이며 collection 결과는 아니다.

## 고정 실행 게이트와 적합 범위

현재 candidate는 **source 준비 증빙, 실행 권한 아님**이다. 위 지적이 있어 현재 pins에 대한 fake 실행 적합 판정은 보류한다. 수정 source/test와 새 candidate를 최소 재검토한 뒤 PM이 exact activation을 발행해야 한다. 승인 게이트를 없애거나 routine user 재승인 질문으로 바꾸지 않는다.

정적 확인한 future harness 제한:

1. 고정 executor/root/source context, 외부 제공 candidate/activation SHA256를 대조한다. activation scope BINDING_FOCUSED_FAKE_ONE, execution_authorized booltrue, candidate hash, attempt=1/maximum_this_dispatch=1, 32lowerhex grant를 요구한다.
2. 26 public pins 및 full-ancestor nonreparse를 확인한다. definitions-only environment helper를 읽어 clean env hash `2de517776cb3a8527433dc0b4737884550ba5c8705b2e5cf0d6eb037c493ca99`와 비교한다. 현재 reviewer는 환경을 읽거나 helper를 실행하지 않았다. 실제 실행 직전 drift면 STOP이다.
3. CreateNew fake-01.claim을 parent assertions/bridge import/pytest 전에 기록한다. claim 실패·소진은 free retry가 아니다. 현재 지정 activation/claim/result는 모두 없음을 확인했다. owner 기록의 실제 starts0와 충돌하는 실행 증거를 수집하지 않았다.
4. 허용될 future payload는 정확 validate-binding-fake.ps1 -PinsSha256 <reviewed candidate hash> -ActivationSha256 <PM exact hash>; outer exit $LASTEXITCODE 전달이다. 고정 loginfalse PS1과 project Python1 child, 추가 PS0/old matrix0/actual runtime0이다. Python -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_prototype_ready_runtime_binding_delta.py --tb=short. 수정 후 새 pins 없이는 기존 payload를 활성화하지 않는다.
5. monitor는 보존된 Invoke-HostAuthChild 정의를 재사용한다.20s run target+3s owned-exit allowance,512char read/4096 retained per stream/10ms polling, exact owned handle kill 최대1이다. drain/timeout/cancel/exit/output-limit을 구분하고 unknown exit/drain은 STOP/no overlap/no retry다. hard OS/tree/descendant 보장은 아니다. 이후 실제 outer exit/output/receipt의 독립 대조가 필요하다.

해당 gate/monitor 구조에서 별도 우회 launcher를 발견하지 않았다. 이 정적 확인을 parser/runner/fake PASS 또는 실제환경 적합으로 해석하지 않는다. 지적 수정 후 충분한 첫 PASS에서 멈추며 소진횟수 reset·무변경 재실행은 금지다.

## 원 closure와 완료 인계

원 check.ps1 7004/`3c1dc5072556efe13002f0388eb08c04cc5983bffb28ebaade2d0e1e79c4999e` 및 pinned actual01 receipt는 MATCH다. check49는 connect_attempts>0/connection_closed!=true predecessor를 거부하는 조건을 유지한다. saved actual01 선택 필드: wrapper_exit2, parent_exit_confirmedtrue, streams_drainedtrue, connect_attempts1, physical_connections0, connection_closedfalse. 어떤 새 fake/토큰/완료 결과도 그 역사 UNKNOWN을 해소하지 않는다.

actual01 CONSUMED/readinessFAIL/DBclosureUNKNOWN, actual02 NOT_AUTHORIZED, Phase3 BLOCKED 유지. CALLER-REAL/실제 binding/실제 종료는 미자격이다. full source/fake plan 수락과 실제 qualification/제품AC는 분리한다.

Next: 기존 PM01a06f36-8c18-7e01-8783-34f726415b9b가 pair를 접수하고 기존03 writer01a06f50-21ad-7d41-9c55-676bf7d3d4fd에 위3개 좁은 수정만 배정한다. 기존 candidate/실패/역사 증거를 보존하고 새 revision pins와 case 계획을 제출한다. 그 뒤 해당 수정만 독립 재검토→PM exact fake activation→담당 실행→독립 결과 검토다. 새 설계 round/새 채팅/중복 agent/11 수정본 재검토를 이 작업으로 시작하지 않는다.

MD-first checkpoint: own NEW handoff C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-OCR-001-08-api-ready-binding-source-20261030-01.md를 함께 whole-read한다. 현재 source 검토는 완료, 수정·재검토·실행은 미완료다. 실제 process/approval wait를 넘기지 않는다. 필요할 때만 원본 안전중지·PM registry·single writer 절차로 인계한다. PM 전달 성공/실제 owner 착수/완료는 실제 증거로 별도 구분한다.
