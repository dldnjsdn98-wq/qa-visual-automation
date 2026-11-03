# PRE_CREATE native entry — 구현·기록된 fixed fake 결과 검토

2026-10-30. **ACCEPTED_SOURCE_AND_RECORDED_FIXED_FAKE_ONLY**, 수정 요구0. 기존08/상/requested gpt-6.1-sol/high/actual unverified, root/cwd C:/Dev/qa-visual-automation/live AGENTS4ef46366… 유지. 신규2파일의 구현과 이번 실제 fixed fake 결과를 한 묶음으로 수락한다. 완료 mapping/사전 위험 gate는 재사용했고 반복하지 않았다. native 준비·실제 read·제품 qualification 수락은 아니다.

## 구현 정합·coverage

- 001: `_ExactPrecreateJobOps`는 base의 소유 registry/receipt를 재사용하되 new_session/실제 create_suspended를 새로 구현한다. 고정6argv와 시작-B, 명시 UTF-16LE command/env 및0x08080404 flags, pipe-write/NUL만의 HANDLE_LIST를 API 직전 재대조한다. 부분 process 반환을 finally에 보존하고 suspended→assignment/membership→resume 순서를 지킨다. 실제 fake kernel이 전달된 bytes/app/cwd/flags/handles를 포착하며, FFI buffer 변조도 CreateProcess 전 차단한다.
- 002:13nodes+target 두pass와 별도4content를 같은 owned lease로 처리한다. content 가능 access/shareREAD-only/noninheritance, size/FileId/path·실제 반환 bytes/hash 두pass·EOF를 검사한다. 실패 pass와 close를 호출 전에 소진 표시하며46file reads/16content identity/2,251,014data/8EOF 요청 상한을 별도 계수한다. proof·lease 객체/handle·packet/cycle·command/env가 seal에 묶이고 일회 consume/직전·직후 boundary 검사에서 모순을 막는다. 실제 name/content freeze를 제공하는 포트가 연결됐다는 뜻은 아니다.
- claim: 별도 activation과 packet SHA/shape/typed argv/pin/review/cycle/operation_set을 검사한다. NEW claim은 write/flush/close가 끝나야 관측으로 진행하고, 실패/불확실 claim·부분 job/process/close 실패는 소유 객체에 보존해 재진입을 막는다. attempted API 수를 호출 전에 올려 늦은 모순을 child0으로 되돌리지 않는다. release는 현재 root exit+Jobactive0 뒤이며 cancel BOOL로 종료를 대신하지 않는다.
- Runtime/provenance:8개 stdout 값에 동일 cfg proof의 unique 설정1개만 더한다. 불완전 output/exit/Job/release·구형6필드·cfg UNKNOWN이면 UNKNOWN, prefix mismatch/site true는 guard BLOCKED다. 기본 `collect`는 무조건 NOT_READY/currentUNKNOWN/actionfalse이고 fake 결과는 fake_facts/fake_plan 안에만 둔다. manifest만으로 wheel/current Job만으로 broader quiescence를 만들지 않는다. 별도 가짜 comparison/operation coverage만 비실행 PLAN 모형에 반영한다. native-looking ref와 실행 가능한 guard 반환은 거부한다.

60 XML records/19 source test 그룹은 위 주요 성공·거부·수명 경계를 실제 모형으로 구동했다. tripwire는 예외 반환만이 아니라 forbidden/kernel violation 누적을 teardown에서 검사한다. pending partial handles·lease 보존과 재호출0도 검사한다. scope 내 수락을 막는 새 구현 결함은 찾지 못했다.

한계는 유지한다: lock/manifest digest는 알려진 fixture bytes에 대한 명시 fake hash-port라 real preimage 검증이 아니다. FFI/Win32 ABI·sharing/writable mapping·실제 scheduler/host concurrency는 인메모리 모형이다. 모든 FFI/OS 실패 조합이나 전체 branch coverage를 측정한 것은 아니다. clock·poll·출력 상한의 fake 사례는 native API hard wall deadline 또는 실제 cancellation 종료 보장이 아니다. 이 한계로 완료된 시험을 다시 실행하거나 새 일반 설계를 요구하지 않는다.

## 원05 실행·증거 대조

원05 thread01a07127-0569-7a52-baa7-9829f2886e1b의 **exec-d87a7fbd-beab-4e58-912b-6f5c0ea84ea2**를 확인했다. 고정8핀/사전risk pin·evidence 부재/nonreparse 확인→새 snapshots/receipt→process env4개→Hidden/PassThru/명시 root cwd/redirect→반환 자기 Process·handle→Wait-Process20s→HasExited/ExitCode 관측→finally env복구와 receipt 보존 순서다. 실행 argv는 owner handoff의 정확 `python.exe -B -m pytest -q -rs -p no:cacheprovider --noconftest --maxfail=1 tests/ocr/test_preparation_native_entry.py --junitxml=…/pytest-01.xml`과 같다. 새 launcher/content 조회·대체 runtime·kill·재실행은 없다.

원 도구는 terminal exit0/duration2560ms다. PID51192, started2026-10-30T05:20:26.1472833Z→observed05:20:28.3334479Z, owned_handle_obtained=true/completionEXIT_OBSERVED/exit0/errornull은 저장 attempt와 정합한다. PTY 출력에는 ANSI/화면 wrap이 있어 attempt JSON과 terminal byte 동일성을 주장하지 않는다. 별도 원 검증 **exec-98baa79b-6d5a-4b94-9ef2-07e5666668d5**의 output에는 저장 verification01 JSON이 정확히 포함됐으며 exit0이다.

실제 XML을 독립 파싱해60testcase/실패0/오류0/skip0·19그룹을 확인했고 그룹별 수가 verification 및19개 source test 함수와 일치했다. stdout은 `60 passed in 1.52s`, stderr0bytes다. XML suite time1.489와 pytest elapsed1.52는 별도 필드이며 owner 관측 약2.186초·원 tool2.560초와 혼동하지 않는다. 이번1/1 소진/자동2회 없음. 자기 시험 프로세스 종료 증거이며 host 전체 process tree 부재 감사가 아니다.

inputs-before8/after8/current bytes/hash MATCH, current 입력 상위 모두 nonreparse다. artifacts01의9개 증거도 bytes/hash/fullancestor nonreparse MATCH. entry/test invocation snapshots는 현재 source와 raw bytes도 동일하다. 결과 요약만 믿고 과거 다른 trial의 성공을 재사용하지 않았다.

## 핵심 핀

경로 기준 C:/Dev/qa-visual-automation. evidence/는 .orchestration/reports/OCR-001-05-precreate-native-entry-source-20261030-01/이다. 전체8입력/9artifact 핀은 해당 inputs/artifacts에 보존돼 있다.

|파일|Bytes|SHA256|
|---|---:|---|
|.orchestration/handoffs/OCR-001-05-precreate-native-entry-fixed-fake-result-20261030-01.md|4673|c47adb13bb5a2fa525126c31f8e08fb6a8afe7f5ae22b20b6c796963c822289d|
|worker/ocr/preparation_native_entry.py|48646|f6b842381ade66e2140560f6e7358fc69ee24ad1fe5e333d5e899f4a23ef986e|
|tests/ocr/test_preparation_native_entry.py|44593|457ae0ff277a9ec54d2a2702f2d116abee99db304cf46368278992430783ae12|
|evidence/attempt01.json|3275|43896c2ccb817f7eae00148780d9952f510b4151980c9171f8c7603906571237|
|evidence/pytest-01.xml|10127|77b661a1ec3aa58d20bc0ce6ed40e4a2f12b16a7f578588130fba0efdef465fb|
|evidence/stdout-01.txt|101|d7e76d0f325f55f779ca22533e7e19b992fc9076cb4e37a20a1b8e95f14736d7|
|evidence/artifacts01.json|1518|2ee10d84b57a57da5d0b3ab246dc43ddd04c921671748a240f2c5a2b58b9ea86|
|evidence/verification01.json|4057|2e6fd108680c24bfda6b56166869f34bab56104a93ea4c2a773d9274b4cc4a72|

## 남은 실제 실행 경계

시험 runner 프로세스는 실제1개, 검토된 entry 경로의 **실제 Win32 provider/probe child는0**이다. 모형 안의 fake CreateProcess1을 실제 child1로 승격하지 않는다. pytest/stdlib·4source loader 읽기 및 evidence 파일쓰기는 실제로 있었으며 ‘실제 파일효과0’도 주장하지 않는다.

native collect NOT_READY/current Runtime·quiescence·child termination UNKNOWN 유지. external 실제packet/current SystemRoot/current4content·source-review evidence/native enforcement·제어면 reader와 실제 capability는 아직 연결·수락되지 않았다. interpreter 현재 binary pinUNKNOWN은 사전 허용 범위대로 유지했고 새 hash 조사를 하지 않았다. 이번60PASS는 실제 payload bytes/Win32 enforcement/실제 read·설치·OCR qualification 증명이 아니다.

Reviewer 작업은 소스·MD·저장 결과 읽기/hash/XML·snapshot/원05 기록 대조와 own NEW MD뿐이다. 추가 pytest/import/AST/compile/native/probe/hostDB/설치ACL삭제/제품source/shared/history 쓰기0. UI EPERM gate·기존 mapping/완료 시험 재개0. actual02 미승인/Phase3/fullQ0/productAC/역사 UNKNOWN·소진권한 보존. 새 helper/chat 없음.

Next PM01a06f36-8c18-7e01-8783-34f726415b9b가 SOURCE_AND_RECORDED_FIXED_FAKE_ONLY로 채택할 수 있다.05 신규source+이번 fixed fake 검토는 완료이며 불필요한 두 번째 실행은 없다. 실제 read는 잔여 native gate를 충족하는 별도 범위로만 판단한다.
