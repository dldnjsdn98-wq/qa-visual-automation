# OCR-001 /05 — native entry source + fixed-fake preparation

2026-10-30 Asia/Seoul, root/cwd C:/Dev/qa-visual-automation 확인. 상/requested gpt-6.1-sol/high, actual unverified. **SOURCE_FAKE_PREPARATION_READY_FOR_FIXED_FAKE_REVIEW**. 원05 thread01a07127-0569-7a52-baa7-9829f2886e1b → PM01a06f36-8c18-7e01-8783-34f726415b9b. Branch/commit null/null. 실행 승인이나 구현 수락 아님.

## 변경·고정 입력

두 exact target 부재 확인 후 생성. 코드 변경은 아래2파일만, 이 신규 인계 외 별도 설계문서/공유4/기존 소스 변경0, helper/새chat0, 삭제0.

|파일|Bytes|SHA256|
|---|---:|---|
|worker/ocr/preparation_native_entry.py|48646|f6b842381ade66e2140560f6e7358fc69ee24ad1fe5e333d5e899f4a23ef986e|
|tests/ocr/test_preparation_native_entry.py|44593|457ae0ff277a9ec54d2a2702f2d116abee99db304cf46368278992430783ae12|

Original02 mapping pair와r1 report/handoff 및08r1 pair 전체 읽음. PM 채택r1 report16303/2b0b9c29…·handoff4339/c76af33b…;08report6467/7e3a1203…·handoff2626/e7fd0e3a…의 fullSHA를 PM 입력과 대조했다. 이4개+기존 binding27063/9338f17a…·supervisor31356/06d742e2…·guard20910/18bd7a24…·composition13345/9c123a7c… **8pins MATCH**. 기존 factories 그대로 UNBOUND. liveAGENTS29346/4ef46366c50c315319ec19c73a54951bc04db326f416f8531631ceedeb6f1e80 및 역할05 지침 적용. 과거 AGENTS/승인/시험은 재작성하지 않음.

## 두 finding의 구현 대응

- **001**: `_ExactPrecreateJobOps.new_session/create_suspended` 둘 다 새 구현. 나머지 accepted owned methods는 기존 base에 위임하며 inherited launch/factory/가짜 supervisor는 호출하지 않는다. 고정6argv `L,-I,-S,-B,-c,CODE8`, exact app/cwd, flags0x08080404, non-NULL SystemRoot=외부V 한 항목 UTF16LE/noBOM/doubleNUL, 정확 길이 mutable uint16 buffer를 실제 API 직전에 재대조한다. HANDLE_LIST는 pipe-write/NUL만. 부분 root/thread/API시도 수, parent-endpoint 실패, assign/resume 순서와 미확인 소유권을 보존한다.
- **002**: finite13nodes+target 두pass28, aux cfg 별도. content4개 같은 owned handle의 GENERIC_READ|ATTR/shareREAD-only/noninheritance, 실제 반환 bytes/hash/size/FileId/path 두pass, metadata-content identity 대조, ancestor/file lease retention, one-use seal 및 API직전 holds 재확인. 실패한 pass/close 재시도0. child 후 모순/close 실패에도 실제 attempted-call/부분 핸들은 지우지 않고 최종 Fake Fact 승격을 막는다. 모델/74wheel 조회 없음.

`validate_read_packet`은 별도 activation과 기대값의 **순수 consistency 검증**이며 native capability를 발급하지 않는다. 중복 JSON 키/추가 subject/argv·핀 불일치 거부. claim은 NEW/exclusive write+flush+close, 실패·불확실 claim은 보존/소진한다. `operation_set`은 packet과 별도 activation에 함께 결합한 가역적 구현 선택이며, 범위 밖 predecessor를 임의 해소하지 않는다.

`OwnedPrecreateRead.collect`는 **항상 NOT_READY/현재Fact UNKNOWN/CreateProcess0**인 기본 native 경계다. 실제 provider/권한이 없는 현재 fake ports를 native로 승격하는 경로가 없다. `collect_fake`에만 명시적 test ports를 공급한다. Runtime8 직측 모형+동일 cfg 두pass의 unique site설정1, 실제 prefix mismatch 보존. manifest hash/새 Job empty만으로 wheel/quiescence를 만들지 않는다. 별도 packet-bound **가짜** operation-coverage/wheel-comparison 모형은 fake_facts/fake_plan 안에서만 사용한다. 모든 current/live/real/execute/install/registered/qualified/available/admission은 UNKNOWN 또는 false. PLAN_CREATE도 실행 허가가 아니다.

## 준비 시험과 tripwire

신규19함수, 정적 예상60 parametrized cases(**미수집/NOT_RUN**). default/forged packet0효과; 실제 CreateProcess 인자·startup-B·UTF16/flags/allowlist; claim flush선행; raw FFI buffer변조; expected-only/bytes·identity/EOF/weaklease·같은ID내용변경; launcher/ancestor 교체 거부 또는 UNKNOWN; partial create/assign/resume; 전후close 실패; Runtime6vs8+cfg1/중복·true/prefix; 5000ms·512poll·cancel BOOL≠termination; foreign session/seal소진; 별도가짜 coverage/비실행PLAN과 provenance 분리를 준비했다.

테스트는 **네 named source**(new entry, guard, binding, supervisor)만 namespace에서 로드한다. 기존 package/__init__/완료suite/원 payload 실행 없음. FFI/kernel/claim OS/clock/파일내용/프로세스는 전부 인메모리 모형. source builtin open/eval/exec/compile/input 및 미허용 import, old factories/orchestrators는 tripwire; fake kernel의 잘못된 API/범위 호출도 별도 violation을 남겨 예외가 잡혀도 teardown 실패 대상이다. 실제 모델/런처 content/host 접근0.

**한계**: lock/manifest hash는 unavailable 실제 payload의 preimage를 읽는 대신 명시적 fake digest fixture를 사용한다. 이는 bytes-flow/대조·실패경계 시험이지 실제 SHA preimage·current payload/Win32 ABI/enforcement 증명은 아니다. packet/command/env 및 나머지 fixture는 stdlib SHA256. Python seam 자체는 hostile-code sandbox/인증 경계가 아니다.

## 정확 fixed-fake 제안 — 아직 실행하지 않음

작업폴더 P. 아래 해시의 source/test와 accepted3source, 네 source-loader 범위·pytest 설정을 PM이 확인한 뒤만 활성화. proposed evidence directory `.orchestration/reports/OCR-001-05-precreate-native-entry-source-20261030-01/`는 제출 시 부재이며 아직 생성하지 않았다.

```powershell
# PROPOSED_ONLY / NOT_RUN; PM fixed-condition confirmation precedes execution.
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTEST_ADDOPTS=''
$env:PYTEST_PLUGINS=''
& 'C:/Dev/qa-visual-automation/.venv/Scripts/python.exe' -B -m pytest -q -rs -p no:cacheprovider --noconftest --maxfail=1 tests/ocr/test_preparation_native_entry.py --junitxml=.orchestration/reports/OCR-001-05-precreate-native-entry-source-20261030-01/pytest-01.xml
```

프로젝트 test interpreter의 **현재** launcher content pin은 이번 금지범위라 읽지 않았다. 과거 pin을 현재검증으로 쓰지 말고 PM의 다음 exact scope에 interpreter/고정 args/env/hash/출력경로를 명시한다. 새목적 필요한1/최대2, 현재사용0. 기존 승인 hidden Start-Process/returned owned handle/Wait-Process20s 기법 재사용을 제안하며 정확 stdout/stderr/start/end/PID/exit·입력 snapshot을 보존한다. 종료 불확실·권한실패는 중단/no overlap/no 대체runtime/no 자동kill·재시도. 관측된 종료+실질 수정이 있는 경우만 잔여두번째를 판단하고 충분한 첫PASS면 종료한다.

모형 내부상한:13nodes+target2pass=28 logical reads, content identity<=16, file ReadFile<=46, successful returned data<=2,251,014 bytes+EOF1byte requests<=8(예기치 않은 EOF 반환 byte는 별도계수). owned stdout pipe 읽기는 **별도**4096+sentinel 경계이며 content46에 숨기지 않는다. child model<=1/observation5000ms/512poll/cancel<=1/release<=1; native API에 hard total deadline을 보증하지 않는다. claim·file close는 해당 소유자만1회, 삭제/cleanup 없음.

## 실제 결과·잔여

실제로 수행한 것은 named MD/source 정적읽기·생성·텍스트대조·19 def 집계·size/SHA 확인뿐이다. **import/AST/compile/pytest/수집/실행 모두 NOT_RUN/0**, PM의 SOURCE+FAKE_PREPARATION 제한 때문이며 permission/tool 실패 때문이 아니다. PASS 주장0, 실제 native/probe/launchercontent/deniedmodel/host/DB/설치/ACL/삭제/push0. 완료된 과거failed/소진trial 반복0. 이 배정의 새 접근거부 사건0.

남은 gate: PM의 최소위험 fixed-fake 확인→새 짧은 fake 실제결과→08 구현/결과 독립검토. 실제 read는 별도 external PM packet/current SystemRoot·4content/source-review pins/ordinary sharing·namespace·uncontrolled-mapping 배제 보증과 실제 capability/loader 검토 전 NOT_READY다. 이 소스는 그러한 **현재 native 보증 공급자나 live 제어면 reader를 연결하지 않는다**. 일반허가나 가짜 성공으로 실제 연결하지 않는다. 과거 UNKNOWN/소진권한/actual02 미승인/Phase3/fullQ0/productAC 보존. 후속이관 필요시 이 MD를 먼저 갱신·전체확인하고 PM registry/watch를 조율하며 동시 writer/중복실행 금지. 전달 성공·후속활성화·실제착수·완료·수락은 별도 기록한다.
