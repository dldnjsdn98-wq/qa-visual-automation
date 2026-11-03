# REVIEW-OCR-001 /08 — Backend binding r1 세 지적 matching 재검토

2026-10-30 Asia/Seoul. **CHANGES_REQUESTED — R08-BIND-FAKE-COVERAGE-001 / P2 잔여 시험 기대값 1건**. 현재 candidate의 ACCEPTED_SOURCE_AND_FAKE_PLAN_ONLY와 exact fake 실행 적합 판정은 보류한다. 실제 시험 실패 보고가 아니라, 준비된 시험과 보존 gate의 정적 의미 불일치다.

R08-BIND-SOURCE-FINISH-001 및 R08-BIND-FAKE-IMPORT-001은 **CLOSED_SOURCE_ONLY**. R08-BIND-FAKE-COVERAGE-001은 **OPEN_MATCHING_TEST_CORRECTION_REQUIRED**. accepted02r1 BIND-CALLBACK-01/BIND-FINISH-01 CLOSED_DESIGN은 유지한다. 새 설계 finding이나 다른 영역 검토가 아니다.

독립 Reviewer08, 난이도 상/requested gpt-6.1-sol/high/actual unverified, PM Astra/medium. Root C:/Dev/qa-visual-automation, branch/commit null/null. PM의 Backend03 r1 세 finding matching 재검토 배정이 authority다. 별도11 review/old matrix/실제환경 qualification은 재개하지 않았다.

## 입력과 보존 확인

Owner report 전체읽기: .orchestration/reports/BACKEND-OCR-001-03-api-ready-binding-20261030-01-r1.md **10551/aa4fcd4fb7437a4df63dd5e472310250e27b2ae61d2ac22276ce6e0ee75b0ed2**, matching handoff **7487/e1ea88475678b1167a996903ceac3878f4e90381f47bd67dbed935f284d88b85**. 실제 bytes/hash MATCH.

Candidate .orchestration/reports/BACKEND-OCR-001-03-api-ready-binding-20261030-01-r1/candidate-pins.json **7780/b840ff1017cc0e7a6eb9cbe3970bcdd6713ac974d9e606863e218b64c126a6eb**. 28개 public input의 bytes/hash/regular-file/full-ancestor nonreparse 모두 MATCH.

|root 아래 현재 source|Bytes|SHA256|
|---|---:|---|
|backend/dev/isolated-db/api-ready-observation-20261025-r2/runtime-binding.py|28091|fe19949231fe7c15c60cb4db77fb1b1d70445ec3113b2cc638142a8a58ceb112|
|backend/dev/isolated-db/api-ready-observation-20261025-r2/caller-binding.ps1|2336|31cb205fa4b700d736c550aac11386cda4c40e0b99553ac80e6ffc250f219ef0|
|backend/dev/isolated-db/api-ready-observation-20261025-r2/validate-binding-fake.ps1|8404|fdf206891fbc567a791a09353fa1ad009dd2b23abc7278275cda73c61d191112|
|tests/backend/test_prototype_ready_runtime_binding_delta.py|28977|43fb73a359ef907a5345158592d87022f25261f25dbe03c9a900b7a7a6aaf881|

이전26개와 비교하면 원 경로26개 유지/23개 pin 불변, 변경은 runtime/test/harness3개이고 caller는 불변이다. 추가2개는 이전08 review pair다. history-pins.json1632/9dfddf332e1196c553c69815dcd1312c9264a469a1aff286058e621b5580d3a2 및 그7개 snapshot의 bytes/hash/full-ancestor nonreparse MATCH. 원 candidate6972/8ddf8a768fcbc3b6c380c6961ce6cd42d244f4c7bb269526b46a21fb26e2d4e1, 원 owner report12257/441d0d75… 및 handoff7377/29836ee5…도 원 경로에서 MATCH한다. 기존 제출을 소급 수정하지 않았다.

수정 소스·새 test와 harness를 텍스트로 읽고 보존본과 변경 행을 비교했다. 큰 결합 출력이 일부 잘려 세 수정과 관련 gate 구간은 다시 한정 표시했다. Source diff는 storage-after try/catch, stdlib imports/세 focused test 추가, harness의 r1 evidence/activation 경로 변경이다. 수락된 gate/02 설계·parent caller 동작을 다시 구현하거나 검토 범위를 넓히지 않았다.

## FINISH-001 — CLOSED_SOURCE_ONLY

runtime-binding.py564–572는 storage probe 뒤 두 _set을 BindingRejected 경계로 감싸 control-owned _terminal('STORAGE_OBSERVATION_UNKNOWN', UNKNOWN)을 호출한다. _enter가 실패해 공유 lock이 없는 경로에서도 control만으로 TERMINAL 결과를 동결한다. gate 재획득/record 복구/이미 소비한 cleanup·dispose·listener 재호출을 추가하지 않는다. 기존 TERMINAL 반복은 gate나 foreign 함수를 호출하지 않고 JSON detached copy를 반환한다.

새 test606–628은 두 번째 valid storage 관측 직후 gate.available=False를 주입한다. 첫 UNKNOWN/TERMINAL reason, 실패 gate attempt 정확+1, 공유 record 불변, dispose/listener1·explicitclose0, gate 가용성 복구 후에도 재시도0, caller가 반환 dict를 바꿔도 후속 결과·diagnostics 불변을 assertion으로 준비했다. 원 정적 반례를 직접 겨냥하며 product flags를 성공으로 채우지 않는다. 실행 결과 수락은 아니다.

## IMPORT-001 — CLOSED_SOURCE_ONLY

test module2/9에서 inert asyncio/ssl을 fixture의 socket.socket 교체 전에 명시적으로 import하도록 바꿨다. legacy 정의의 첫 import가 socket class를 deny 함수로 교체한 뒤 일어나던 순서 의존성을 제거한다. 기존 real app/driver import, network/socket creation, process/thread, credential-open/file-mutation effect traps는 유지됐다. 새 event loop/socket/driver/warm-up 실행 경로는 없다. 실제 cold pytest child의 fixture 도달은 후속 실행에서 확인해야 하며 현재 NOT_RUN이다.

## COVERAGE-001 — 잔여 P2: 활성 요청의 snapshot을 종료 완료로 기대함

대상 tests/backend/test_prototype_ready_runtime_binding_delta.py492–507, 특히495·501–503. 보존 gate backend/dev/isolated-db/api-ready-observation-20261025-01/ready.py189–200의 snapshot 의미와 연결된다. gate source17566/757d0f35144e3bafb4f09bdb753e1086afcb8d79e443f558fab7f0e83894ed5b는 불변이다.

추가된 connector-before-handle test432–455는 등록된 do_connect에 실제 fake connector raise를 전달하고 DBAPI_RAISED/NO_HANDLE_UNKNOWN/physical0/close0·SQL completion0·추가cleanup0을 준비했다. returned-handle test458–510도 identity proof와 handoff × owner-close closed/raise 네 사례, first diagnosis/identity query/close1 및 phase error의 busy 불해제 검사를 추가했다. 누락됐던 경계의 방향은 맞지만 **closed 두 사례의 관측 순서가 잘못됐다**.

정적 trace(실행0):

1. line492에서 _RequestState.active=True가 gate.active(True)를 호출한다.
2. proof/handoff 실패 뒤 gate.connect의 owner_close는 raw를 한 번 닫을 수 있지만 request active는 바꾸지 않는다. binding.connect의 finally도 자기 operation만 retire한다.
3. line495가 아직 active=True인 gate.snapshot()을 받는다. 보존 snapshot은 _active 또는 _busy이면 db_completion='UNKNOWN'으로 표시하고, 저장 db_close가 CLOSED_OBSERVED이면 반환 복사본의 connection_closed=False/db_close='DEFERRED_BUSY'로 바꾼다. 이는 반환된 snapshot에 적용되는 정당한 보수적 규칙이다.
4. 그런데501–503은 그 first에 CLOSED_OBSERVED/OWNED_HANDLE_CLOSED/connection_closed=True를 기대한다. active=False 전이는507에 있어 늦다. ('proof','closed'), ('handoff','closed') 두 사례의 준비된 기대가 source 규칙과 충돌한다. close='raise'의 RAISED/UNKNOWN 경계와는 다르다.

따라서 현재37개 계획을 이대로 실행 적합하다고 수락할 수 없다. 실제pytest를 실행하지 않았으므로 FAIL/exit를 관측했다고 기록하지 않는다. raw owner close 자체가 실패했다는 지적도 아니다. snapshot이 역사 관측과 현재 quiescent completion을 구분하는 계약을 시험이 존중해야 한다.

필요한 좁은 수정: 활성 요청 중의 보수적 snapshot을 따로 검사하고, 관측된 request 종료를 기존 active adapter로 전달한 후 새 settled public snapshot에서 CLOSED_OBSERVED/OWNED_HANDLE_CLOSED/connection_closedtrue를 검사한다. 또는 완료 snapshot의 관측 순서를 그에 맞게 명확히 조정한다. raised-close는 settled 후에도 RAISED/UNKNOWN을 유지해야 한다. 두 단계 모두 first diagnosis/close count1/uncorrelated event의 sql_finished0/재cleanup0을 보존한다. gate snapshot을 바꾸거나 private _r를 최종 public outcome 대신 써서 기대를 우회하지 않는다. 성공 종료 검사를 전부 UNKNOWN으로 약화해서도 안 된다.

이는 기존 COVERAGE-001 수정의 matching 잔여사항이다. FINISH/IMPORT 수정이나 수락 설계를 다시 열 필요가 없다. 수정 test·설명과 정확 새 candidate pins만 재제출하면 이 부분만 최소 재검토할 수 있다.

## r1 fake 실행 게이트·범위

Prepared harness의 변경은 evidence directory와 PM activation을 -r1로 바꾸는 두 행뿐이다. 원 candidate는 revised live source와 pin이 맞지 않으며 HELD 상태를 유지한다. 새 candidate도 현재 잔여 지적 때문에 **NOT_READY_FOR_EXACT_FAKE_ACTIVATION**이다.

- 외부 제공 pins/activation64hex hash, 고정 executor/root/source, activation scope BINDING_FOCUSED_FAKE_ONE/execution_authorized booltrue/pins_sha256/attempt=1/maximum_this_dispatch=1/grant32lowerhex를 대조한다.
- public28 input/ancestor와 실행 직전 clean environment hash2de517776cb3a8527433dc0b4737884550ba5c8705b2e5cf0d6eb037c493ca99 대조를 유지한다. 이 hash는 보존된 값이며 reviewer가 환경 helper를 실행해 새로 관측한 값이 아니다.
- PM-binding-fake-activation-20261030-01-r1.json과 r1 fake-01.claim/result는 현재 없다. CreateNew claim이 bridge import/parent assertions/Python child보다 앞선다. preflight/claim 실패는 free retry가 아니며 충분한 첫 PASS에서 멈춘다.
- future fixed PS1+project Python1, no additional PS/old matrix/exit-fixture/actual runtime. Python -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_prototype_ready_runtime_binding_delta.py --tb=short, loginfalse/cwd root를 유지한다.
- 보존 owned child monitor20s+3s/512char read/4096stream/10ms/owned handle kill<=1, unknown exit/drain STOP/no overlap/no retry, outer exit/output/receipt 독립 대조를 유지한다. hard OS/tree 종료 보장은 아니다.

텍스트의26 functions/5개 finite parameter groups를 세면 planned37 pytest(기존31+storage1+connector1+returned4), parent25 assertions다. collection/execution은 전부 **NOT_RUN**. 현재 준비된37 중 위 두 사례의 expectation이 잘못됐다는 정적 판정만 한다. 수정 후 새 hash·별도 PM activation이 실행 선행조건이며 이번 검토가 실행 권한이 아니다.

## 실제 작업·완료 인계

Reviewer는 named source/data text, 저장 JSON, public bytes/hash/전체 ancestor, old7bytehistory/원 제출 보존, 변경 행과 count 및 목적지 존재만 확인했다. import/compile/product-parser/pytest/환경helper/runner/DB/HTTP/credential/host 실행0, 제품·03·PMshared 수정0. own NEW report/handoff만 작성한다. 설치/ACL/삭제/push/commit0. 과거 접근거부 폴더·차단 원로그 재시도0. Owner가 보고한 metadata 작성오류는 fake 실행 실패나 권한소진으로 바꾸지 않는다.

actual01 CONSUMED/readinessFAIL/DBclosureUNKNOWN, original check49, actual02 NOT_AUTHORIZED, Phase3 BLOCKED 유지. accepted gate/설계와 old matrix/11 review는 재개하지 않았다. 현재 source-level closure2와 residual planned-test correction1을 PM이 별도로 채택한다.

Next PM01a06f36-8c18-7e01-8783-34f726415b9b → 기존03 owner01a06f50-21ad-7d41-9c55-676bf7d3d4fd의 위 test 관측 순서 수정 → exact 새 candidate 최소 matching review → PM exact fake activation → 담당 실행 → 독립 결과 검토다. 사용자 일반 재승인 질문/새 설계 round/새 chat·agent는 필요 없다.

MD-first matching handoff C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-OCR-001-08-api-ready-binding-source-20261030-01-r1.md를 함께 전체 읽는다. 현재 matching review는 완료, 잔여 수정·재검토·실행은 미완료, 넘길 실행 process/제품 approval wait 없음. 필요할 때만 원본안전중지/PMregistry/singlewriter 절차를 따른다. 전송 성공·PM채택·owner착수·완료를 구분한다.
