# Bounded control-reader — source·recorded pure 결과 검토

2026-10-30. **ACCEPTED_SOURCE_AND_RECORDED_PURE_PORT_RESULTS_ONLY**, 수정 요구0. 기존08/상/requested gpt-6.1-sol/high/actual unverified. root/cwd C:/Dev/qa-visual-automation/live AGENTS15ddc765… 유지. 신규 reader·시험과 이번1회 기록을 수락하며 native readiness·실제 packet 읽기·authority 수락은 아니다. 기존 native-entry fake60/완료 mapping은 재실행·재검토하지 않았다.

PM-ocr-control-reader-implementation-20261030-01.md 및 owner 결과 인계를 전체 읽고 신규2파일을 전체 정적으로 검토했다. 별도 예상 activation bytes와 관측 packet/source/review bytes를 분리하는 **bounded acquisition seam**이 구현됐다. accepted StrictCodec/validate_read_packet을 그대로 재사용하고 별도 인증기·native provider를 만들지 않았다.

## 구현·assertion 판정

- imports/default OS 생성·파일 열기는 module/constructor에 없다. 유일한 효과는 caller가 명시한 open/inspect/read/close 포트다. packet 경로는 고정이고 validator를 통과한 sources5/reviews2만 후속 open한다. payload4개·claim/result·native factories는 사용하지 않는다.
- metadata는 exact path/정수 양수 size cap/regular=true/reparse=false/1..128byte identity를 요구하고 dict를 detach한다. 같은 handle에서 전후 identity/size를 비교하고 요청량 이하의 정확 bytes 및 EOF0, 관측 SHA와 expected pin을 대조한다. short/oversize/잘못된 타입·내용 교체는 재시도 없이 실패한다. 고정8파일·파일별 cap으로 open8/inspect16/read33/close8 및 data1,605,632bytes+8EOF 요청의 상한이 도출된다. synchronous port 자체의 latency 보장은 별도다.
- caller owner는 동일 opaque token이어야 하며 fresh handle만 채택한다. open 예외/invalid/foreign/reused 반환은 unconfirmed 상태와 반환 정보를 남기고 임의 close하지 않는다. 확인된 owned handle은 읽기·metadata·hash 실패에도 finally에서 close1회만 시도한다. close는 정확 True만 확인으로 취급한다. read 실패와 CLOSE_UNCONFIRMED를 함께 보존하고 last_result/leases/unresolved_leases를 caller에 남긴다. single-use 재호출은 이전 결과를 지우거나 IO를 반복하지 않는다.
- 성공도 INJECTED_IO_UNAUTHENTICATED/OBSERVED_CONSISTENT_UNAUTHENTICATED이며 native_status=NOT_READY다. admission/capability를 반환하거나 기존 native collect와 연결하지 않는다. caller의 port/sha/identity/close 주장은 인증된 OS 관측이 아니다. hostile in-process Python/uncontrolled mapping·여러 파일의 원자적 snapshot·미래 pathname continuity는 보증하지 않는다.

시험은 실제 source2개를 제한 namespace로 compile/exec하며 host-effect/import tripwire를 fixture teardown에서 확인한다. 모든 control IO는 VirtualIO dict/opaque handles다. normal/max case는 정확 경로 순서·모든 상한·파일별 관측 bytes/close·single-use·native 비승격을 검사한다. 별도 same-size substitution은 실제 hashlib SHA256 불일치를 검사하며 가짜 lock/manifest preimage는 읽거나 필요로 하지 않는다. metadata rejection/첫·나중 chunk 단절/EOF/identity변경/4종 포트 예외/strict close/복합 partial+close/foreign/reused handle assertions가 실제 결과와 연결된다. 범위 내 수정이 필요한 새 결함은 찾지 못했다.

해석 한계: 구문·bytes/type이 잘못된 activation은 IO0이지만, JSON object 형태의 구조적 오류까지 모두 packet open0을 보장하는 계약은 아니다. packet을 읽은 뒤 accepted validator에서 거부하는 경우도 있으며 그때 후속7 pin은 열지 않는다. observation.consistent는 byte/metadata 일치일 뿐이고 close 실패 시 전체 result.consistent=false와 unresolved lease를 함께 읽어야 한다. 이런 injected consistency를 인증·lifetime 완료로 승격하면 안 된다. 이 한계 때문에 새 테스트나 전체 설계 반복을 요구하지 않는다.

## 실제43 PASS·소유 종료·핀 확인

원05 thread01a07127-0569-7a52-baa7-9829f2886e1b의 **exec-42115579-cf2b-4452-8158-ee13dd83e1df**가 저장 run01.ps1를 실행했고 terminal exit0/1269ms, raw stdout43 passed in0.47s를 반환했다. runner는 exact interpreter/argv·4개 process env·root cwd/Hidden/PassThru/redirect로 시작하고 반환 Process의 handle2316/PID9040과 WaitForExit(20000) 후 child exit0/errornull을 기록했다. UTC06:58:41.4070010Z→06:58:42.2910423Z(2026-10-30), 약0.884초다. 종료 후의 무인자 WaitForExit는 redirect 완료 대기이며 별도 실행이 아니다. 소유 명령 종료 증거를 host 전체 process 부재로 확대하지 않는다.

정확 실행은 `.venv/Scripts/python.exe -B -m pytest -q -rs -p no:cacheprovider --noconftest --maxfail=1 tests/ocr/test_preparation_control_reader.py --junitxml=<지정 evidence 절대경로>/pytest-01.xml`, cwd root, process-only PYTEST_DISABLE_PLUGIN_AUTOLOAD=1/PYTHONDONTWRITEBYTECODE=1/PYTEST_ADDOPTS=''/PYTEST_PLUGINS=''다. interpreter 현재 binary pinUNKNOWN은 승인 범위대로 유지한다.

실제 XML43 testcase/16 source 그룹, failures/errors/skips 모두0과 stdout·stderr0bytes를 독립 확인했다. XML0.434초/pytest stdout0.47초/owner 관측0.884초/상위 tool1.269초는 서로 다른 필드다. normal/max suite property는 IN_MEMORY_FIXTURE_REAL_SHA256 및8개 virtual file을 명시하고, max counts는8open/16inspect/33read/8close·data1,605,632와 정합한다.

terminal의 Select-Object summary가 null인 표시 문제는 인정한다. **상위 tool exit0이나 null summary만으로 PASS 판정하지 않았다.** 원 후속 정적 읽기 exec-1972d23c-cb55-4877-9ad0-06b574c7aae3의 persisted child 종료/43case/핀 출력과 실제 JSON·XML을 대조해 확인했다. wrapper가 child failure를 상위 exit로 전달한다고 일반화하지 않는다. 이번에는 persisted child exit0과 완결 XML이 별도로 입증됐다.

invocation.inputs8=verification.before8/after8=current bytes/hash, snapshots8은 raw bytes까지 전부 동일하고 모든 입력·snapshot 상위 nonreparse를 확인했다. XML/stdout/stderr3 artifact도 verification 핀과 일치한다. run/invocation/attempt/verification의 해시도 owner 인계와 일치한다. helper의 첫 expected-path 배열 구성 오류는 정적 검증 코드만 고쳐 대조했으며 실제 시험 재실행·권한 우회가 아니다. 이번 실제 invocation1회/첫 PASS 종료, 최대2의 잔여를 자동 권한으로 쓰지 않는다.

## 정확 핵심 핀

경로 기준 C:/Dev/qa-visual-automation, evidence/는 .orchestration/reports/OCR-001-05-preparation-control-reader-20261030-01/이다. 전체8입력·snapshot은 invocation/verification에 보존된다.

|파일|Bytes|SHA256|
|---|---:|---|
|.orchestration/handoffs/PM-ocr-control-reader-implementation-20261030-01.md|4108|f2ae242c5fd04261992918ba2fb4b2dd3103fc8b8a664d5114e6d22eccc7d752|
|.orchestration/handoffs/OCR-001-05-preparation-control-reader-result-20261030-01.md|8216|9e49b9ad66d80c84797175bfb9f299a735548495ac753ef098893504fa5459a3|
|worker/ocr/preparation_control_reader.py|9228|4f73f7b92e76e91be82d9f89a3a58d6c31ca5e66f273f0e63f51be90a459c3d3|
|tests/ocr/test_preparation_control_reader.py|16635|b365dd9f476449d8894fac0565b1e0a60943ed7aed581d0325e48c878dfc2ca2|
|evidence/run01.ps1|5594|71cffeb730eeb314d41e0380fb9b48eabe9476c497d964c5be8e26de7a208335|
|evidence/invocation01.json|4036|2d3f8dda570a62fb78c6215063b13740cd7da50adeb0942c1a35d5c00bf2630a|
|evidence/attempt01.json|545|8f2c129a8c512be10f30d7b37919a04dfabe8e80b6aa1fc4fc3cd68a3d10e54a|
|evidence/verification01.json|6221|794d7d7794c041be744ff42c6c121827db0329ea60fb02e5b38ac6365a8878f0|
|evidence/pytest-01.xml|27507|03bf56a60ec64c49452f46a965541e95a8f0e67acfb5aa67b14f9e60a6029762|

## 잔여·인계

실제 bounded control 입력을 취득하는 **명시 IO seam의 소스·pure 결과**가 수락됐고, real control reader/provider·외부 신뢰 activation·실제 packet 공급·현재 환경·enforceable OS identity/name/lifetime·native composition은 여전히 UNBOUND/NOT_RUN이다. 기존 packet source5핀은 이 새 모듈의 native 사용을 자동 승인·포함하지 않는다. 순수 PASS를 live readiness로 사용하지 않는다.

Reviewer 실제 작업은 named source/MD/저장 JSON·XML·snapshot/원05 기록의 읽기·hash·정적 비교와 own NEW report/handoff뿐이다. 추가 test/import/AST/compile/실제packet/native/probe/hostDB/EPERM 재실행/설치ACL삭제push0, source/shared/history 수정0. Phase3 BLOCKED/actual02 미승인/DBclosure UNKNOWN·기존 소진권한 보존. 새 helper/chat/중복 검토 없음.

Next PM01a06f36-8c18-7e01-8783-34f726415b9b가 위 한정 scope로 채택한다. matching handoff C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-OCR-001-08-preparation-control-reader-20261030-01.md. 이번 구현+pure 결과 검토는 완료이며 후속 live 연결은 별도 정확 범위로 판단한다.
