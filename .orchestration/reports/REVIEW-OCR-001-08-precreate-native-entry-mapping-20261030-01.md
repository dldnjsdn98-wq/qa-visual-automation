# PRE_CREATE native-entry mapping 최소 독립 검토

2026-10-30 Asia/Seoul. **CHANGES_REQUESTED — 구현 전 mapping 차단사항2건**. 기존 REVIEW-OCR-001/08, 상/requested gpt-6.1-sol/high/actual unverified, PM Astra/medium. Root C:/Dev/qa-visual-automation, branch/commit null/null. 기존 완료 guard/supervisor/composition 설계를 다시 열지 않고 NEW05 예약 두 파일의 구현 가능성과 추가 범위만 검토했다. 소스/live/실행 수락이 아니다.

## 구현 전 수정 요구

### R08-PRECREATE-MAP-001 / P1 — 상속 launch가 읽기 전용·환경 binding을 구현하지 못함

02 mapping30행은 새 job adapter의 new_session만 바꾸고 create_suspended 등은 그대로 상속하도록 제한한다. 45행의 고정 argv는 launcher,-I,-S,-c,code다. 실제 preparation_probe_supervisor.py558–561은 request의 옵션을 전달하지 않고 **-I -S -c를 하드코딩**하며 CreateProcessW의 lpEnvironment=None으로 부모 환경 전체를 상속한다. 따라서 admission에서 payload/env를 검증했다는 것만으로 실제 child의 정확 환경을 전달한 증거가 되지 않는다.

또한 -I/-S는 bytecode 쓰기 차단 옵션이 아니다. 필요한 stdlib pyc가 없고 경로가 writable인 경우 json/struct/platform 및 시작 시 import가 __pycache__ 생성을 시도할 수 있다. ‘PRE_CREATE_READ_ONLY/내용 읽기만’ 범위에서 이 쓰기를 허용하거나 차단하는 계약이 없다. -I는 Python 환경변수를 무시하므로 PYTHONDONTWRITEBYTECODE만 설정하는 보완도 충분하지 않다. payload 안에서 sys.dont_write_bytecode를 뒤늦게 설정하는 것 역시 interpreter 시작 시 import까지 소급 제어하지 못한다. 현재 host에서 쓰기가 발생했다는 관측은 아니며, 이 mapping을 만족해야 하는 허용 환경에서 가능한 구체 경로다.

최소 수정: 기존 source/factory는 그대로 두고 **NEW 파일의 고정 launch adapter에 필요한 create_suspended delta**를 명시한다. 시작부터 bytecode를 끄는 정확 고정 argv(예: 검토된 -B 조합; 5-element 유지 여부는 새 계약에서 결정)와 실제 전달할 최소 환경 및 그 binding 방법을 정한다. 기존 하드코딩을 무시한 채 new_session만 확장하면 안 된다. 명시 environment block을 쓰면 Win32 인코딩/flags까지 정합해야 한다. 기존 suspended→assign 확인→resume, 상속 handle allowlist와 partial ownership 보존 계약은 유지한다. 추가 범위가 미승인이면 live launch는 NOT_READY로 남긴다.

새 fake 회귀는 child API seam에서 **실제 전달 command line/환경**을 잡아 검증하고, 누락된 -B/허용 밖 환경이면 CreateProcess 이전 중단되는지 확인하면 된다. 실 interpreter·실 cache 쓰기 시험이나 기존 native suite 반복은 요구하지 않는다.

### R08-PRECREATE-MAP-002 / P1 — launcher 현재 byte pin 및 content/identity 읽기 범위가 불완전함

24행은 정확 launcher path/bytes/hash를 admission 필수 binding으로 요구하지만, 41행은 cfg/lock/manifest를 ‘only content reads’로 한정한다. launcher는13nodes의 metadata 항목뿐이다. 외부 packet의 기대 hash와 실제 launcher metadata가 일치하는 경로명은 **실행할 현재 launcher byte hash 확인**을 대신하지 않는다. 현재 mapping의 공개 pin-file 추가 범위와 ‘only content reads’도 같은 의미로 구현할 수 있게 정리돼 있지 않다.

기존 preparation_windows_binding.py441–444의 open은 FILE_READ_ATTRIBUTES(0x80)만 요청하고 FILE_SHARE_READ|WRITE|DELETE(0x7)를 허용한다. 이 handle pattern을 그대로 재사용해서는 content를 ReadFile할 수 없고, metadata를 닫은 뒤 Python open(path)로 읽으면 검사한 객체와 읽은 객체가 같다는 보장이 없다. 같은 FileId의 제자리 내용 변경 또는 경로 교체 후 복귀는 두 metadata pass만으로 배제되지 않는다. ‘consistency proof’라는 이름만으로 hash/cfg 값과 실제 읽은 handle·child 시작 사이의 귀속을 충족했다고 볼 수 없다.

최소 수정: NEW 두 파일 범위에서 필요한 **정확 current pin-content read 목록/각 상한/횟수**를 명시한다. launcher hash를 외부 현재 evidence로 공급한다면 그 관측 주체·허용 읽기·증거 freshness/identity와 launch까지 연결하는 계약을 명시해야 하며 packet 기대값만으로 대체하지 않는다. cfg/lock/manifest는 content 가능한 읽기 전용 owned handle에서 bytes/length/hash와 handle identity를 함께 관측하고 닫기 실패를 보존하도록 매핑한다. content/launcher 교체·변경을 배제할 구체적인 handle 유지·sharing·재확인 경계를 정하고, 증명 불가 시 UNKNOWN/launch 중단으로 둔다. 모든 파일에 대한 원자적 snapshot을 주장할 필요는 없지만, 실제 읽기와 pinned subject의 동일성은 명시해야 한다. 후속 생성·설치 시점의 별도 TOCTOU 검사는 계속 별도다.

새 fake에서는 expected launcher hash만 있는 경우, metadata와 content handle의 identity 불일치, 동일 FileId의 bytes 변경, launcher launch 전 교체, close 실패를 입력해 OBSERVED/runtime나 새 child로 잘못 승격하지 않는지만 확인한다. wheel/model/cache 탐색 또는 실제 hash 읽기를 이 검토에서 활성화하지 않는다.

## 수락 가능한 mapping 경계

외부 PM packet의 별도 pinned hash/review→CreateNew 단일 claim→유한 관측→pure guard로 분리하고 기존 두 _require_live_packet을 UNBOUND로 유지하는 방향은 구현 가능하다. FakeSupervisorServices를 native로 위장하거나 composition의 UNKNOWN 치환을 풀지 않고 NEW OwnedPrecreateRead로 책임을 분리하는 것도 적절하다. 위 두 native method/읽기 범위 충돌을 해결한 뒤 NEW worker/ocr/preparation_native_entry.py 및 tests/ocr/test_preparation_native_entry.py에 한정할 수 있다. 현재 두 파일과 제안 actual-read packet은 부재다.

13nodes+별도target/2pass28 metadata 상한과 cfg 별도 범위, 정확 file-not-found만 target MISSING, DENIED/alias/parent drift/close failure 보존은 적절하다. 후속 content 범위 보완이 이 node set을 늘리거나 모델 거부 경로에 접근하는 권한이 되지 않는다. denial 전후 실제 partial effects를 분리하고 claim/ownership 불확실 시 재진입을 막아야 한다.

Runtime은 owned child의8개 실제 값+같은 cycle의 cfg 설정1개를 출처별로 보존한다. cfg system_site_packages는 설정 관측이지 -S에서 site가 실제 실행됐다는 관측이 아니다. prefix/base_prefix를 cfg나 기대 경로로 채우지 않고 CPython3.12 -S의 실제 mismatch를 BLOCKED로 유지하는 방침이 맞다. wheel manifest만으로 현재 wheel comparison을 채우지 않고 UNKNOWN으로 두며 새 Job active0을 전체 quiescence=true로 승격하지 않는 것도 적절하다.

root exit+owned Job active0의 현재 관측 후 release<=1, packet 허용 cancel<=1, 취소 BOOL≠종료, partial/unassigned handle retain을 보존한다. 5000ms는 관측 budget이며 native API의 hard deadline이 아님을 명시했고 4096bytes/512polls 상한도 적정하다. 새 bridge가 기존 _bound/clock/EOF/오류시 현재 종료증거 무효화/lock 직렬화 의미를 구현하는지는 후속 소스 검토 사항이다. 이 문서로 source 수락하지 않는다.

PLAN_CREATE는 pure caller consistency일 뿐 execute/install_allowed/등록/qualification/admission 권한을 만들지 않는다. fake는 실제 FFI/process/content/claim 효과를 tripwire로 막아야 하며 fake PASS가 actual packet을 발급하지 않는다. Phase3/actual02 미승인/역사 UNKNOWN·소진권한 유지.02의 과거 waitingOnApproval 종료 보고를 존중하되 원인을 소급 단정하지 않았다.

## 확인 근거와 실제 작업

아래9개 bytes/hash 및 full ancestor nonreparse를 확인했다. 경로 기준 C:/Dev/qa-visual-automation.

|파일|Bytes|SHA256|
|---|---:|---|
|AGENTS.md|28005|eaf4e7dac8c8517a87c58433c9722176a6cde8081822d4794050599a92506f34|
|.orchestration/reports/ARCH-OCR-001-02-precreate-native-entry-mapping-20261030-01.md|13659|978a8acc32a455d39e441b31bf5e27a0e84eefb088f07ca79a0943c31d3c7047|
|.orchestration/handoffs/ARCH-OCR-001-02-precreate-native-entry-mapping-20261030-01.md|4529|81898931e8b1341775f9f7d25b8ddac664967dbc61e58def13d02ad947a3fc24|
|.orchestration/handoffs/OCR-001-05-db-independent-next-step-20261030-01.md|8730|0ba9f02b830b7d09dcf6f33e3df03953d7c9b10e28409d375878a975e0068576|
|worker/ocr/preparation_windows_binding.py|27063|9338f17a131131448faa6971c980d3dc6195fdc891dd4a0d9c6b05a91b7ba3be|
|worker/ocr/preparation_probe_supervisor.py|31356|06d742e281e59697950d337411053c3d5c872bd37ad5e53e864bf71b7b44b728|
|worker/ocr/preparation_guard.py|20910|18bd7a2496a9122dd04e516cdb30dbbe7c2c981262804253949a2931e781a294|
|worker/ocr/preparation_collector.py|10828|2d5827037738657c9699491b09d61e2bead910e4e3cbd793aa2cd6b9687195e2|
|worker/ocr/preparation_composition.py|13345|9c123a7c37bc36a48c99794508cb82f790a6590904db5e4b5e94ad9813d32dbd|

02 pair/05 handoff/명시 PM postguard·composition closure는 전체 읽고 기존 source의 해당 method/guard schema만 정적으로 읽었다. 일부 합친 도구 표시는 잘려 필요한 부분을 좁혀 읽었다. 이번 검토의 실제 작업은 named source/MD read·hash·예약 파일 부재 확인과 own NEW pair 작성뿐이다. import/parser/pytest/probe/native/launcher/모델 거부 path/DB/host/설치/ACL/삭제/push0. 기존05 소스·PM shared/history 변경0, 기존 시험 재실행0, 새 helper/chat0. 실행으로 검증한 findings가 아니다.

Next PM01a06f36-8c18-7e01-8783-34f726415b9b→기존02에 두 정확 범위 충돌만 보완 요청→최소 delta 재검토→PM의 정확05 source 활성화 순서다. 일반 명세나 완료 suite를 반복하지 않는다. matching handoff C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-OCR-001-08-precreate-native-entry-mapping-20261030-01.md. 원08thread01a06d9e-1f60-74e0-b8f2-c5af626c0f32, 필요시 live AGENTS MD-first 안전 인계/PMregistry·singlewriter 유지. 전달·채택·구현·live 활성화는 구분한다.
