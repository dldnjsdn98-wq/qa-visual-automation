# PRE_CREATE mapping r1 — 두 지적 matching 재검토

2026-10-30. **ACCEPTED_MAPPING_DELTA_FOR_SOURCE_FAKE_PREPARATION_ONLY**. R08-PRECREATE-MAP-001/002는 **CLOSED_MAPPING_SCOPE**, 새 구현 전 차단0. 소스·fake 구현 준비가 가능한 설계로 수락하며 실제 source/fake PASS/native 실행 수락은 아니다. 기존08/상/requested gpt-6.1-sol/high/actual unverified, PM Astra/medium. Root/cwd C:/Dev/qa-visual-automation 확인, branch/commit null/null.

02 r1 report/handoff 전체를 읽고 원 지적 두 건에만 대조했다. 이전 source 읽기 결과를 재사용했으며 완료 guard/supervisor 설계를 재검토하지 않았다. 현 AGENTS 전체 및 기능 단위 구현·짧은 시험 묶음 원칙을 확인했다. 02의 AGENTS28005/eaf4…는 작성 당시 역사 입력이고 현29346/4ef46366…와 구분한다. 이 정책 delta로 원 source 핀을 다시 열지 않는다.

|지적|Disposition와 근거|
|---|---|
|001 launch/cache/env|CLOSED_MAPPING_SCOPE. NEW new_session **및 create_suspended override**, 정확6argv L,-I,-S,-B,-c,CODE8/argv[5], 실제 command line을 고정한다. 기존 하드코딩 launch를 호출하지 않는다. non-NULL SystemRoot=외부 pinned V만의 UTF-16LE/noBOM/doubleNUL block, 정확 bytes/length/hash와 flags0x08080404를 실제 CreateProcess 경계에 결합한다. V 미확정은 ENVIRONMENT_UNBOUND/no launch이며 부모 환경 fallback이 없다. handle allowlist·partial handle 보존·suspended→confirmed assign→resume 계약도 유지한다. fake는 완성 receipt 대신 실제 Win32 인자를 포착한다.|
|002 current bytes/identity|CLOSED_MAPPING_SCOPE. launcher/cfg/lock/manifest4개 content 범위와 별도 고정 control-plane 읽기를 명시했다. READ_ATTRIBUTES-only/path reopen 대신 GENERIC_READ+READ_ATTRIBUTES의 같은 owned content handle, shareREAD-only/noninheritance, FileId/path/size와 실제 hash2pass를 결합한다. finite ancestor leases를 유지하고 seal이 packet/cycle·현재 bytes·객체·command/env에 일회성으로 귀속된다. proof 부재/lease gap/drift는 UNKNOWN/no launch, child 후 모순·close 실패는 실제 효과를 보존하고 최종 OBSERVED 승격을 막는다.|

상한 산술은4개 ceiling 합1,125,507bytes×2=2,251,014bytes, 성공 EOF0 조건의 최대8개1byte EOF 요청, ReadFile<=46과 정합하다. 두 pass는 검증 reread이며 실패 후 재시도 권한이 아니다. 13nodes+target의28 logical metadata 관측과 추가 content identity검사<=16, 실제 API call/close 횟수를 별도 계수한다. 모든 파일에 대한 원자적 snapshot이나 단순 FileId 동일성을 보증으로 제시하지 않았다.

잔여 **실제 실행 차단**은 유효하게 남는다: 외부 exact packet/현재 launcher·cfg pin literal/SystemRoot V가 없고, 정확 경로·volume에서 sharing/name-object continuity/content freeze를 보장할 현재 근거가 없다. 이를 caller bool·두 hash 일치·fake 성공으로 대체하면 안 된다. native entry는 이 경우 UNKNOWN/NOT_READY 및 CreateProcess0을 유지해야 한다. 이 보증을 확보하기 위한 host/전역 writable-mapping 조사도 이번 범위가 아니다. 보증 공급·검증 구현과 현재 실제 보증은 후속 source/actual-read 게이트에서 구분한다.

따라서 위 미확정 값 때문에 **소스+fake 준비 자체를 보류할 필요는 없다**.05는 두 예약 파일에서 기본 unbound/fail-closed 경로와 고정 adapter·효과 tripwire를 구현할 수 있다. fake positive는 조건이 성립하는 모델에서의 제어 흐름 검사일 뿐 실제 Win32 enforcement 증거가 아니다. unknown/약한 lease/expected-only/바뀐bytes/실제 launch 인자 오류/전후 close 실패의 false promotion을 새 focused fake에 묶는 범위가 적정하다. 구현 없는 현시점에 해당 검사가 통과했다고 주장하지 않는다.

기존 factories UNBOUND, Runtime8직측+cfg설정1/실측 prefix mismatch 보존, wheel/quiescence UNKNOWN, root exit+owned Jobactive0/cancel<=1/release<=1/partialretain/5000ms 관측·4096bytes·512polls는 유지한다. PLAN_CREATE도 생성·설치 권한이 아니다. actual02 미승인/Phase3/역사 UNKNOWN·소진 grant 유지.

아래7개 bytes/hash/fullancestor nonreparse MATCH. 경로 기준 C:/Dev/qa-visual-automation.

|파일|Bytes|SHA256|
|---|---:|---|
|AGENTS.md|29346|4ef46366c50c315319ec19c73a54951bc04db326f416f8531631ceedeb6f1e80|
|.orchestration/reports/ARCH-OCR-001-02-precreate-native-entry-mapping-r1-20261030-01.md|16303|2b0b9c2914c5636bd8f98835b83f2c38b0dbb6527f811644201e75c4914b2169|
|.orchestration/handoffs/ARCH-OCR-001-02-precreate-native-entry-mapping-r1-20261030-01.md|4339|c76af33bc1af2c7f10ebaf2e3455b924789d5be8396f40b67d7ae708b69d2197|
|.orchestration/reports/REVIEW-OCR-001-08-precreate-native-entry-mapping-20261030-01.md|10368|9fa1b78f53582c29a960d8c720dd61d5a34b300898ebfc6dcd795bc7587b5881|
|.orchestration/handoffs/REVIEW-OCR-001-08-precreate-native-entry-mapping-20261030-01.md|3254|3d017048712b1e67aa3657873fb555a69abaf6ae07014d1ea88d585b93a21d9b|
|worker/ocr/preparation_probe_supervisor.py|31356|06d742e281e59697950d337411053c3d5c872bd37ad5e53e864bf71b7b44b728|
|worker/ocr/preparation_windows_binding.py|27063|9338f17a131131448faa6971c980d3dc6195fdc891dd4a0d9c6b05a91b7ba3be|

실제 확인은 정적 MD/read/hash/부재 확인 및 own NEW pair뿐이다. 예약 worker/ocr/preparation_native_entry.py·tests/ocr/test_preparation_native_entry.py와 제안 external packet은 부재였다. runtime/import/parser/test/native/probe/현재 launcher content/denied model/DB/host/설치/삭제/ACL/push0/NOT_RUN, source/shared/history 쓰기0. 원artifact를 보존했다. 첫 합친 표시에서 잘린 r1 본문은 따로 전체 읽었다.

Next PM01a06f36-8c18-7e01-8783-34f726415b9b가 mapping-only로 채택 후 **05 예약2파일 source 범위만 별도 활성화**할 수 있다. 관련 짧은 fake 검증은 정확 고정 조건/횟수로 묶고 위험별 독립 결과 검토를 받는다. 새 명세 반복이나 전체 기존 suite 재개는 필요 없다. actual read는 별도 packet/실제 보증 검토 전 NOT_READY다. matching handoff C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-OCR-001-08-precreate-native-entry-mapping-r1-20261030-01.md. 원08thread01a06d9e-1f60-74e0-b8f2-c5af626c0f32/새helperchat0/필요시MD-first안전인계·singlewriter유지.
