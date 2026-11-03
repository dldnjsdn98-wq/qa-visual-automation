# ARCH-OCR-001/02 — Desktop B 경계 통합 설계 D-B-01/02

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
02 원본01a06f38-6916-7d00-998d-649ed5482d43 → PM01a06f36-8c18-7e01-8783-34f726415b9b →08 한정 설계 검토.
최상/requested gpt-6.1-sol/xhigh; actual unverified. Branch/commit null/null.
**DESIGN_SUBMITTED / NO_PRODUCT_ACTIVATION / NO_RUNTIME_PROOF.**
E7 준비는 종료된 별개 작업이며 재개하지 않는다. D1 terminal UNKNOWN/NOT_READY 및 과거 권한·결과도 보존한다.

## 1. 이번 결정과 첫 genuine 단위

추천은 **Windows Python3.12 B/A를 코드가 결합된 전용 native host에 넣고,03 전용 named pipe/peer adapter로04 M의 실제 package entry와 연결하는 closed-startup 진단 profile** 하나다. 일반 python.exe+script 인자를 B 신원으로 쓰지 않는다. 첫 profile은 실제 설치 검증→root lock/durable epoch→소유 A/M 생성→양방향 인증→private context/ACK→revoke/positive owned exit까지 수행하고 종료한다. PG/API/HTTP/UI/renderer/updater는 기동하지 않는다.

03의10경로와04의9경로 소유권은 PM 결정대로 유지한다. 하지만 **코드 결합 B host, 실제 installed verifier, 최초 control-root provisioner, 공개 trust/build inputs**의 생산자가 그19경로 밖에 필요하다. 아래6경로를 정확 추가 claim으로 제안한다. PM이 그 범위와 profile을 채택하고08이 검토하기 전 구현 batch를 활성화하지 않는다.

이 설계의 성공 경로는 real signature/target 검사, 실제 Windows lock/file/epoch/owned-process/pipe를 호출한다. verifier/root/peer를 trusted=true로 채우는 구현, mock을 production default로 넣는 구현, context를 파싱만 하는 all-deny shell은 이 batch에 부적합하다. 실제 signed installer 전체·renderer assets·native qualification이 완료돼야 source를 쓸 수 있다는 뜻은 아니다. **실제 adapter body와 build/entry 호출을 한 batch로 작성할 수 있는 범위**와 **그 결과물을 실제 기동할 자격**을 구분한다.

## 2. 고정 입력과 실시한 읽기

| 입력(.orchestration/handoffs/ 기준, 달리 명시한 경우 제외) | bytes / SHA256 |
| --- | --- |
| BACKEND-OCR-001-03-desktop-B-producer-20261031-01.md |28887 /25569435a349ce6882855c1c6ea6195301a330e75af167a9280c382120e0d01f |
| FRONTEND-OCR-001-04-desktop-B-consumer-20261031-01.md |8271 /bda2b40eeb536ef0ea8afaaf0f525dd6fa302d850d56a7ce220149eee4a5e303 |
| FRONTEND-OCR-001-04-desktop-sender-preparation-20261030-01.md |4237 /245083abcc7ef68c0d865288b338f775fe1a4e9e5ecd3452718811328561c2ff |
| docs/architecture/desktop-local-contract-r3.md |84523 /2b4ee1f81fc877d074903ccbfea05afef164ea6e2e007031ef2023a78be2e0e3 |
| pyproject.toml |1064 /55aff766409ac914d161f7c42ddfda7e8a8f8d80213791af6b23fe595423ce57 |

03/04指定2文서 및04 기존9경로 문서는 whole-read했다. r3 §§2–4/5와 지정 문자열만 읽었다. pyproject에는 Python3.12/rfc8785는 있으나 TUF verifier/PyInstaller/Electron native toolchain 설치 근거는 없다. 기존 interpreter를 배포 bootstrap으로 승격하지 않는다. desktop/ 및 backend/desktop/은 현재 absent를 한정 확인했다. live AGENTS hash c8c5e9e9ef27f19090c6e206dbcc14eaf7e0d73f111f5af30b2cb0b219c3f739.

이하 함수/call site는 **구현할 source 계약**이지 이미 존재하는 함수나 관측한 Win32 보장이 아니다. native compile/ABI/OS durability·containment는 별도 자격이다. 새 SDK/라이브러리 설치·host 조사·공식 failed URL 재조사0이다.

## 3. 정확 source owner와 빠진 producer

### PM이 예약한03 10경로 — 역할을 다음 call site로 닫음

| 경로 | 실제 production 책임 |
| --- | --- |
| backend/desktop/__init__.py |effect-free, legacy backend.app/config/db 자동 import0 |
| backend/desktop/bootstrap.py |embedded native host만 준 BootstrapEvidence를 받아 main→verify installed→root/session coordinator. generic python -m에서 evidence 없음이면 launch0 |
| backend/desktop/coordinator.py |root/epoch commit→pipe 생성→A/M suspended spawn/register/resume→peer/context/ACK→revoke→owned exit→root release LAST |
| backend/desktop/launch_plan.py |InstalledCurrent와 OwnerLease만 소비해 고정 A/M image/argv/cwd/env/role 계획 생산. renderer/CLI path/hash/trusted flag를 권한 입력으로 사용하지 않음 |
| backend/desktop/windows_owner.py |파일 handle 기반 root identity/lock, epoch flush, Job+owned child handles/creation identity·positive exit·제한 상속 구현 |
| backend/desktop/startup_channel.py |A/M 각1 pipe, 실제 kernel peer 대조, closed frame·deadline·ACK·loss/revoke. 실제 Python ctypes Win32 adapter가 production default |
| backend/desktop/api_supervisor.py |동일 code-bound host의 A role entry. private context registry install/ACK/close. HTTP/app.main/PG import·기동0 |
| desktop/native/b_startup_peer_win.cc |고정 B image expectation+실제 pipe/B handle/self process identity 관측. opaque NativeBDelivery·recipient facts와 loss만 main에 제공 |
| desktop/native/binding.gyp |기존 addon target에 아래 native B host build target/action을 명시 추가.04 package/lock/build의 소유권을 넘겨받지 않음 |
| tests/backend/test_desktop_bootstrap_entry.py |production-used B/A entry/coordinator 등록 연결 시험. real verifier 성공/거절 경로도 같은 코드로 검증하되 test anchor를 제품에 배포하지 않음 |

### 정확 추가6경로 — PM 결정 요청, 지금 생성0

| 추가 경로 | 제안 owner / 최소 producer |
| --- | --- |
| desktop/bootstrap/b_host_win.cc |03. 전용 B/A executable entry, bootstrap 정책·runtime hash 검증, isolated embedded CPython/고정 코드 archive 진입, native-only BootstrapEvidence |
| desktop/bootstrap/build_bootstrap.py |03. B/A 코드 archive와 public policy/runtime manifest를 host resource로 seal하는 build action. 임의 script/CWD/import-path를 받지 않음 |
| backend/desktop/installed_verifier.py |03. cached installed-current TUF/target chain·OS publisher·길이/hash/component/최소 bootstrap/slot 고정 검증의 실제 V 구현. boolean provider 아님 |
| backend/desktop/provision_control.py |03. 서명된 설치 component 검증 뒤 명시적 최초 provision mode에서 control/trust/registration/epoch0를 생성·flush. 기존 root 수복/DB·spool 생성·이동0 |
| desktop/bootstrap/trust-policy.json |PM 단일 public release-policy writer 제안. 승인된 profile/platform/공개 TUF root anchor·publisher constraints·root-location policy. secret0. 실제 key/custodian 값 선택은 제품/배포 결정 |
| desktop/bootstrap/verification-lock.json |03. exact CPython runtime/stdlib, 검토된 TUF verifier 및 crypto dependency/vendor artifacts의 버전·digest·허용 importer 목록을 고정할 build input. 현재 설치·버전 적격성 주장0 |

검증 library를 임의 재구현하지 않는다.03은 기존 표준 TUF 구현을 exact version/공급 artifact에 결합해 installed_verifier의 실제 호출 body를 작성해야 한다. 현재 pyproject에 있다고 가정하지 않으며 library/API/crypto binding pin은 이 lock에 대한 source/package 검토에서 결정한다. lock에 값이 없는 상태로 fake V를 끼워 연결 완료라고 제출할 수 없다. offline-current 검증과 online update/offer 검증을 나누며, 새 timestamp fetch/updater/installer activation은 구현 범위 밖이다.

04 단독9경로는 desktop/package.json, package-lock.json, tsconfig.json, scripts/build.mjs, main/index.ts, main/control-request-boundary.ts, preload/index.ts, preload/control-request-bridge.ts, frontend/tests/desktop-sender-binding.test.ts다. 신규04 helper를 추가하지 않는다.03 gyp의 native 산출물을04 build가 고정 위치로 결합하고 main이 그 addon/entry를 실제 호출한다.

## 4. D-B-01 실제 trust→root→epoch 생산 경로

### 4.1 코드 결합 bootstrap과 installed V

빌드 순서는 순환하지 않게 다음으로 고정한다.

1. PM이 공개 trust-policy와 profile을 확정하고03이 runtime/verifier lock을 검토 고정한다. 값 없음/placeholder면 배포 build 실패다. CLI가 anchor를 교체하거나 --trust-any를 제공하지 않는다.
2. b_host_win.cc를 **B/A 코드 archive가 embedded된 전용 executable**로 만든다. 승인된 CPython DLL/stdlib closure만 로드하며 native Win32 hash/publisher 검사 전에 임의 Python 코드를 import하지 않는다. PyConfig isolated/no site/no user environment/no CWD search와 고정 모듈 경로를 적용한다. OS DLL search도 고정 검증 디렉터리/System32 범위로 닫아야 한다.
3. 서명·확정된 B host image digest를03 addon build input으로 넣는다. **B를 먼저 확정→addon에 B 기대값 고정→M package/최종 signed component catalog 생성** 순서다. B는 M 최종 digest를 자기 resource에 내장하지 않고 V가 검증한 설치 catalog에서 읽으므로 자기해시 순환이 없다.
4. signed installation에서 동일 trust-policy/target에 결합된 B/A runtime·M executable/main/addon 파일 목록과 catalog를 설치한다. installed_verifier.verify_installed_current(native_evidence)는 pinned root에서 cached chain/length/digest/publisher/component/profile 및 설치 high-water/정확 active-current를 검증해 InstalledCurrent를 생산한다. 임의 로컬 JSON의 signature_valid/installed=true/경로 해시만 읽지 않는다.

전용 B image와 embedded archive의 코드 신원은 M addon에 고정된 B artifact expectation 및 승인 publisher/정책으로 연결된다. 일반 python.exe나 Electron.exe 하나의 hash는 script/main/모듈 신원이 아니다. A는 같은 sealed host의 닫힌 A role entry만 실행하고 임의 -c/-m/script/require/inspect/debug 인자를 허용하지 않는다.

현재 버전 offline launch는 r3에서 허용한 **이미 설치·수락된 동일 current**에만 제한한다. cached chain·설치 high-water가 없거나 corrupt/불명하면 launch0. expired metadata를 새로운 target 허가로 쓰거나 TUF 대신 Authenticode만 쓰지 않는다. offline-current 시간/만료 정책은 reviewed TUF binding에 명시하고,5s online activation refresh·offer·업데이트 권한을 이 profile로 생산하지 않는다. source authoring은 가능하나 signer/검증 implementation/유효 설치 artifact가 없는 실제 성공을 주장하지 않는다.

### 4.2 최초 root provision과 다음 launch

provision_control.provision_new_control_root()는 같은 검증된 host의 **명시적 provision 동작**에서만 호출한다. 승인된 Known Folder 기반 suffix/로컬 NTFS policy로 root를 정하며, 임의 CLI 절대경로·환경변수·CWD를 root authority로 쓰지 않는다. 사용자 승인 없는 mkdir/자동 복구는 금지다. 기존 root/부분 설치/이전 journal이 발견되면 수복하지 않고 종료한다.

생성물은 profile용 control/trust, 영속 root UUID, 실제 canonical volume/file identity mapping, 검증된 installed-current reference/high-water, 고정 크기 epoch journal의 초기값0이다. PostgreSQL/spool/originals/model 디렉터리·data를 만들거나 기존 개발 경로를 import하지 않는다. protected owner/installer 경계의 설정은 실제 provision packet의 exact 권한 항목이며 현재 ACL을 바꾸지 않는다. checksum은 손상 검출일 뿐 서명/권한 근거가 아니다.

일반 launch는 native/V의 read-only 설치 preflight 후 windows_owner.open_existing_root()로 같은 정규화 root/volume/file identity와 설치 mapping을 handle로 고정한다. ancestor reparse/alias/network/중복 mapping/다른 root·cache overlap은 거절한다. root lock은 existing control lock 파일의 OS exclusive handle로 유지하고 삭제/타임아웃 추정/다른 root fallback을 하지 않는다. lock 획득 뒤 installed_verifier.revalidate_locked_current(owner_lease)로 active pointer·catalog/trust high-water·slot file handles를 다시 대조한 뒤 epoch를 commit한다. 첫 preflight 동안 읽은 mutable trust값을 그대로 확정하지 않으며 trust/journal mutation은 lock 전0이다.

### 4.3 durable epoch와 소유 종료

첫 profile에서는 directory rename durability를 가정한 여러 파일 원자교체 대신 **provision 시 생성된 고정 크기 epoch journal handle**을 사용하도록 제안한다. 같은 root lock 아래 두 record의 version/sequence/epoch/root/상태/무결성을 검사하고, 다음 record를 작성·FlushFileBuffers·동일 handle readback까지 성공한 뒤에만 epoch를 발행한다. 값은 Python exact int1..2^63-1; overflow/혼합·손상/flush 불명은 spawn0이다.

어떤 torn-write가 복구 가능한지 애매하면 예전 정상값으로 돌아가 자동 launch하지 않는다. 마지막 generation의 durable launch intent/owned-child 상태가 미종료이면 RECOVERY_REQUIRED다. root lock 재획득으로 old children이 없어졌다고 추정하지 않는다. native durability의 실제 전원 장애/NTFS 보장은 별도 검증이며 이 record 설계만으로 PASS가 아니다.

child는 Job assign-before-resume, direct process handle+creation FILETIME+검증된 image/코드 association을 확보하고 durable LAUNCH_INTENT/child 등록을 남긴 뒤 resume한다. admission은 항상 CLOSED다. 정상 종료는 revoke→A/M의 bounded orderly close→직접 소유 handle/필요 descendant containment의 positive exit→journal CLOSED flush→root release 순서다. B 사망·nested Job·강제 종료/cleanup 미확인은 native gate이며 UNKNOWN이면 재launch0/임의 PID kill0이다.

## 5. D-B-02 named pipe와 양방향 process/artifact binding

03 제안 dedicated local named pipe+제한 B handle을 채택할 설계로 권고한다. **두 handle/PID가 같다는 사실만으로 정식 spawn 또는 installed 신원을 증명하지 않는다.**

1. B가 root/epoch 확정 후 A/M별 한 endpoint를 first-instance/한 instance/local-only/overlapped로 만든다. security descriptor는 exact current operator 정책에 한정해 생성하며 pipe collision은 실패로 종료한다. 이름 난수/소유 SID 일치 자체는 인증이 아니다. 실패 후 새 이름/두번째 client로 자동 수락하지 않는다.
2. B는 fixed launch plan의 image·관련 runtime/main/archive 파일을 **handle로 열고 검증한 상태로 유지**한다. write/delete sharing을 허용하지 않는 검증 파일과 ancestor의 rename/reparse 방지 조건, DLL/module 검색 제한으로 verify→spawn 사이 path 교체를 막는다. 파일 path 문자열 해시 후 handle을 버리는 구현은 부적합하다. Windows에서 이 조건을 실현·확인하지 못하면 resume/context0이다.
3. B가 CREATE_SUSPENDED+명시 handle allowlist로 child를 만들고 Job에 넣는다. recipient에는 B QUERY_LIMITED_INFORMATION|SYNCHRONIZE handle만 넘긴다. terminate/VM-read/duplicate/Job/root/credential handles는 상속0. handle 숫자/pipe locator는 비밀 아닌 운반 locator이며 값 자체를 신뢰하지 않는다.
4. B는 GetNamedPipeClientProcessId를 **원 child handle**의 PID/creation identity와 비교한다. 원 handle의 생존과 정해진 A/M image·role·fixed argv/main artifact·slot association까지 일치해야 한다. peer PID로 새 OpenProcess만 해서 창조한 expectation이나 parent PID 단독은 쓰지 않는다.
5. recipient native code는 실제 server PID와 inherited B handle의 PID/creation/liveness를 대조하고, B image를 **addon에 build-bound된 B image digest/publisher policy**에 대조한다. native 자기 process PID/creation 및 실제 로드된 M artifact 사실도 별도로 관측한다. signed B image만 실행한 다른 script/interpreter로 이 검사를 통과시키지 않는다.
6. 이 native association 후에만 B가 context를 보낸다. B는 pipe peer가 자신이 등록·소유한 바로 그 child임을 확인하므로 direct electron .가 진짜 B QUERY handle을 따로 얻어도 context를 받을 수 없다. fake B pipe는 M의 build-bound B image/handle 검사를 충족하지 못한다. 유효한 sealed B를 새로 정상 실행하는 것은 기존 root lock/고정 설치 profile 검증을 통과해야 하는 별도 invocation이며 임의 frame authority가 아니다.

신뢰 모델은 승인된 B/M/A 코드와 설치/runtime·OS kernel, 설치 관리 경계를 신뢰한다. 동일 사용자 debug/injection·광범위 handle 복제·관리자/kernel 공격까지 방어했다고 주장하지 않는다. 그런 능력을 가진 비신뢰 주체가 위협 범위에 포함돼야 한다면 이 메커니즘은 NO-GO이며 권한 경계의 별도 제품 결정 없이는 구현 수락하지 않는다. 일반 renderer/direct-M 입력은 반드시 거절하는 범위에 포함한다.

### TOCTOU와 loss의 필수 처리

검증 파일 handle/child handle을 검증부터 ACK까지 보유하고, pipe instance와 child creation identity를 한 launch registration에 결합한다. PID 재사용 방지를 숫자나 타이밍에만 맡기지 않는다. peer exit/disconnect/다른 generation/원본 artifact binding 유실/검증된 path 교체 위험이면 context0 또는 이미 배포한 binding revoke다. GetProcessTimes를 임의 JSON creation_id와 비교한 것만으로 native child association이 되지 않는다.

A 또는 M 하나만 ACK해도 전체 성공 아님. late ACK/EOF/추가 frame/취소/B exit에서 native lease 먼저 inactive→M binding/제어 publication 차단→기존 pending callback 결과 무효화→owned resources orderly close다. CancelIoEx는 취소 요청이며 실제 completion/drain까지 관측한다. GC/pipe close/M ACK는 positive child-exit 증거가 아니다. cleanup/root/journal이 UNKNOWN이면 handle/reference·필요 lock 유지, 다음 launch0이다.

## 6. PinnedMStart의 기대값은 어디서 오는가

04 proposed interface는 유지하되, expected를 JS/CLI/frame에서 구성하는 public constructor를 두지 않는다.

- **native static expectation**: addon build input의 B image digest/public trust policy와 검증된 M package의 역할/허용 main/artifact 목록. B image digest는 이미 확정된 B 산출물에서 오며 수신 startup frame/CLI를 hash한 값이 아니다.
- **native observed recipient facts**: 자기 PID/creation identity·현재 로드된 image/main/addon 및 원 pipe/B process handle association. 관측한 artifact hash는 실제값이며 그 자체를 trusted catalog로 격상하지 않는다.
- **authoritative dynamic expectation**: 실제 installed V→root owner→epoch commit→spawn registry를 수행한 **인증된 B**가 내린 root/launch/epoch/component 기대값이다. M이 이것의 독립 설치 서명 생산자인 척하지 않는다. B의 signed catalog 기대값과 native 자기 관측을 대조한다.
- **JS binding**: native factory가 생성한 opaque delivery/recipient facts만 receiveBPrivateContext에 전달하고 matching context와 immutable MStartupBinding을 만든다. TS brand/fixture가 native 소유 proof를 만들 수 없어야 한다. slot/resource·process authority를 preload/renderer로 내보내지 않는다.

즉 동일 미인증 frame을 두번 파싱/재해시한 expected/context 비교는 금지다. B 동적 문맥을 신뢰하는 근거는 그 frame의 서명 없는 주장이나 request ID가 아니라, 독립적인 build/installed anchor와 실제 양방향 spawn/peer association이다. installed root/epoch authority는 B의 concrete producer에 종속되고 M의 파서가 새로 발행하지 않는다.

## 7. 첫 closed-startup wire — 가짜 service/asset material 제거

03 원 제안의 origin/TLS pin/broker capability/renderer asset 기대값에는 첫 단위가 아직 생산하지 않는 실제 service/asset 사실이 섞여 있다. fake 값/임의 null이 같은 full-service schema를 통과하게 하지 말고 **별도 닫힌 profile**로 구분한다. 이 profile은 r3 public renderer CONTROL나 M readiness report를 바꾸지 않는다.

CONTEXT의 정확 key set 제안:
{v,type,profile,context_id,recipient,root_id,launch_id,epoch_u63,release_digest,component_digest,process_identity,registration_digest,root_set_digest,active_slot_digest,ipc_version,pending_schema,service_state,renderer_state}

- v=1, type=STARTUP_CONTEXT, profile=closed-startup/1, recipient=A 또는M.
- context_id=32lowerhex128bit random, B가 recipient별 생성하며 재사용0.
- root_id/launch_id는 canonical lowercase UUID 문자열; root는 provision의 영속 값, launch는 B의 새 값이다. CONTROL request-ID UUIDv4 규칙을 다른 ID에 자동 확장하지 않는다.
- epoch_u63는 ASCII canonical decimal string1..9223372036854775807. leading zero/부호/공백/지수/JSON number는 거절한다. A는 exact int, M은 BigInt/검증된 문자열로만 취급한다. registry_generation 별도 counter를 만들지 않는다.
- process_identity의 정확 keys={pid,creation_id}. pid=positive uint32 정수, creation_id=win32-filetime:+16lowerhex로 원 FILETIME bits를 보존한다. JS Number로 FILETIME/u63를 변환하지 않는다.
- digest는 정확64lowerhex SHA256. registration_digest는 B 내부의 installed/root/epoch/child-role/artifact association record의 secret-free canonical encoding digest다. **digest 자체가 인증은 아니다.**
- root_set_digest는 이 profile의 실제 bootstrap/slot/control/trust handle identity set에 한정한다. full PG/spool/asset root 자격으로 쓰지 않는다. release/component/active_slot digest는 이 profile로 V가 검증한 설치 component에만 결합한다.
- ipc_version=1,pending_schema=1은 호환 관측 값이다. service_state=NOT_STARTED, renderer_state=UNAVAILABLE만 허용한다.
- origin/api_trust_pin_sha256/broker_capability/recipient_material/renderer_asset_digest는 이 profile에서 **금지 key**다. 실제 API/TLS/asset producer가 준비된 나중 profile은 별도 채택 전까지 구현/발행하지 않는다.

ACK의 정확 key set:
{v,type,profile,context_id,recipient,root_id,launch_id,epoch_u63}
v=1,type=STARTUP_ACK,profile=closed-startup/1. 모든 binding값 일치 후 private 등록만 나타낸다. API_READY/PG_READY/renderer_READY/WRITE_ENABLE을 생산하지 않는다.

framing은 uint32 little-endian body length+strict UTF8 JSON, CONTEXT prefix포함65536/body65532/depth12, ACK prefix포함1024/body1020/depth4를 채택 제안한다. duplicate/unknown/missing keys, BOM, invalid UTF8, trailing bytes/추가 frame, truncated length/body, 두번째 context/ACK는 거절한다. 각 recipient context1/ACK1; parser는 byte bound 후 strict duplicate 검사하며 object stringify로 원 bytes를 재구성하지 않는다.

private handshake deadline은 첫 child resume부터 A/M 양쪽 peer 확인·context·ACK까지 공유 monotonic5s/재시도0의 전용 계약이다. cleanup은 첫 revoke/close 요청부터 전체 owned completion까지10s의 별도 ceiling으로 제안하며 handshake 기한의 연장으로 쓰지 않는다.10s 안에 positive 종료를 얻지 못하면 UNKNOWN/lock 유지/재launch0이며 SIGKILL이나 성공 종료로 승격하지 않는다. 실제 qualifying packet은 이 ceiling 안의 overlapped I/O/child/drain 감독을 결합해야 한다. epoch overflow/deadline/peer mismatch/한쪽 ACK/loss는 admission CLOSED 유지·revoke·owned-exit 절차로 간다. 로그에는 원 body/locator·handle·개인경로·자격 material 대신 bounded safe ID/size/subreason만 남긴다.

## 8. 실제 entry 연결과 성공/실패

목표 call graph(현재 미생성 source의 구현 계약):

sealed b_host entry
→ native self/runtime validation + isolated embedded Python
→ bootstrap.main(BootstrapEvidence)
→ installed_verifier.verify_installed_current() read-only preflight
→ windows_owner.open_existing_root/acquire()
→ installed_verifier.revalidate_locked_current(owner_lease)
→ windows_owner.reconcile/commit_epoch()
→ launch_plan.fixed_A_M()
→ coordinator pipe/create-suspended/Job/등록/resume
→ A: sealed host A role→api_supervisor.main→native peer검사→context registry install→ACK_A
→ M: dist/main/index.cjs→main/index.ts fixed-addon-load→native peer/recipient facts→receiveBPrivateContext→ACK_M
→ 두 ACK의 CLOSED private 등록
→ coordinator orderly revoke/close→실제 owned exit→journal CLOSED flush→root lock release.

04 main은 이 경로를 app/window admission·renderer-handler 설치보다 먼저 호출한다. profile상 scheme/window/preload/renderer bridge/제어 dispatch를 만들지 않고 private 진단 종료만 한다. preload B receiver0. backend.app.main/config/db import0. 단일 main.ts나 matcher 함수만 추가한 것은 위 연결 완료가 아니다.

| 실패 | 처분 |
| --- | --- |
| installed/catalog/publisher/runtime/root/epoch 미확인·불일치 | child/context0. 다른 interpreter/root/manifest fallback0 |
| suspended child/Job/파일 binding/상속 allowlist 미충족 | resume/context0, 직접 소유 launch 정리의 positive 증거 필요 |
| wrong pipe peer/direct M/fake B/정밀도·frame 오류 | context 공개0 또는 기존 lease revoke. READY/다른 endpoint retry0 |
| A만/M만 ACK, timeout/EOF/B exit/late callback | 전체 성공0, bindings inactive-first, owned close/exit 관측 |
| exit/durability/증거저장 UNKNOWN | recovery/HOLD/재launch0. root 재획득으로 과거 종료 해소0 |
| valid signed install+실제 adapters+양쪽 ACK+positive orderly exit | **CLOSED_STARTUP_REGISTERED_AND_EXITED**라는 private 시험 결과만 수락 후보. PG/API/UI/D1/fullV업데이트·설치 자격 PASS 아님 |

source batch 시험은 기존 Python test 한 파일과04 기존연결 test를 써서 실제 production entry/등록 callsite를 구동한다. verifier 성공은 같은 실제 V body로 cryptographically valid test artifact를 검증하고, production에서 test anchor override가 불가능한지도 확인한다. fake OS/channel 시험은 source wiring만 입증한다. 실제 frozen loader/Win32 peer/Job/durability/Electron ABI/package 서명·반입은 별도 native qualification이다. 기존83/61/publication/API-ready 완료 시험은 반복하지 않는다. 이번 시험 전부 NOT_RUN이다.

## 9. 유한한 제품/소유권 선택과 batch 판단

첫 단위를 source로 닫으려면 PM이 **추가6경로 owner와 closed-startup profile**을 먼저08 검토에 결합해야 한다. 실기동 전 필요한 최소 제품 선택은 다음 하나의 설치 profile이다:

> Windows11 x64·로컬 NTFS·승인된 per-operator control 진단 설치로 한정하고, 명시한 공개 TUF root/publisher 및 그 custodian이 발행한 sealed B/A+M component만 실행한다. 최초 root provision은 별도 정확 승인 범위에서만 하고 기존 PG/spool/data를 가져오지 않는다. 첫 결과는 실제 private startup/owned exit까지이며 UI/API/업데이트·release qualification으로 확대하지 않는다.

현재 실제 signer/root anchor/custodian·qualified installation/동결 toolchain을 보유했다고 주장하지 않는다. 정책 파일에 해당 공개 값과 책임이 없으면 배포 build/실기동은 불가다. 개발용 test key를 실제 installed V로 수용하는 우회는 추천하지 않는다. 이 영향은 “일반 repo Python으로 지금 바로 앱 실행”이 아니며, installer 전체 완성을 source authoring의 선행조건으로 요구하지도 않는다.

검토 후의 유한 처분:
- PM이 profile/추가 claim을 채택하고08이 신뢰·wire/call graph를 수락하면03/04 **연결된 source 작성+짧은 관련 시험** batch를 명시 활성화할 수 있다. 실제 verifier/runtime dependency binding도 그 배정의 필수 구현 범위다. native 빌드·설치·기동 허가는 별도로 남는다.
- 이 최소 설치 trust/profile을 선택하지 않거나 추가 producer를 맡길 수 없으면 첫 genuine 경로를 현재19경로만으로 만들 수 없다고 닫는다. fake verifier/all-deny helper를 대신 활성화하거나 prerequisite 문서 조사를 무기한 늘리지 않는다.

현재 실행 가능 subset을 이미 확보했다는 주장은0이다. 이번 설계는 생산자를 실제 코드/추가 owner에 매핑하고, public trust/profile 선택과 source authoring/native실행 자격을 분리해03/04 batch 여부를08이 판단할 수 있게 하는 산출물이다.

## 10. 실시 범위와 다음 단계

변경은 이 own NEW handoff 하나다. 제품/03·04 source/shared/config/ACL/secret/Git 수정0. 실제 수행은 지정03/04 전체 MD와 named r3/pyproject 읽기·hash/지정 경로 존재 확인, 이 MD 작성·whole-read/hash뿐이다. API/DB/runtime/native compile/ABI/host/process/설치/ACL/삭제/테스트/failed URL 조사0, 전부 NOT_RUN.

추가6경로 및 profile/wire는 **제안**이며 PM/08 채택 전 자동 소유권/구현 활성화가 아니다. E7 준비 종료를 유지하고 D1 terminal·actual02 NOT_AUTHORIZED·Phase3 BLOCKED·과거 UNKNOWN/소진도 보존한다. Next PM→08 D-B-01/02 한정 설계 리뷰→채택된 exact03/04 source batch. 전달 성공/설계 수락/source 착수/native qualification/실제 앱 성공은 각각 구분한다.

