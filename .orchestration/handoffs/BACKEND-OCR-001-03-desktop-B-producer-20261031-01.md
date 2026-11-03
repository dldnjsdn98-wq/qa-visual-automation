# Backend03 → PM/02/04: Desktop B startup producer 연결 batch

2026-10-31 Asia/Seoul. PREPARATION_COMPLETE / EXACT_SOURCE_ACTIVATION_PENDING. 기존 BACKEND-OCR-001 하위 준비, 상/requested gpt-6.1-sol/high, actual unverified. PM Astra/medium. 원본03 01a06f50-21ad-7d41-9c55-676bf7d3d4fd;04 01a070d8-d6fd-7773-bb3b-64813e89e1d8;PM01a06f36-8c18-7e01-8783-34f726415b9b. Branch/commit null/null. 현재 허용 writer는 이 NEW MD 한 파일뿐이다.

## 1. 선택: Windows Python B/A +04 Electron M, private-control startup 한 batch

추천 플랫폼은 **Windows의 기존 Python3.12/표준 Win32 API를 사용하는 별도 B/A 프로세스 +03 소유 Node-API C++ M peer 어댑터**다. 새 .NET/Rust/Node B runtime·라이브러리 설치를 가정하지 않는다. C++ 어댑터는 Electron에 로드될 native module 후보이지 별도 service/runtime가 아니다. 저장된 프로젝트 Python3.12는 소스 시험 기반일 뿐 배포된 bootstrap 실행파일 자격이 아니다. 최종 제품 B는 검증된 bootstrap root에, A/M은 검증된 immutable slot에 둔다. B와04 M을 같은 권한/프로세스로 합치지 않는다. 현재 frontend Node나 Electron45.1.0 후보를 설치/제품 채택한 것으로 쓰지 않는다.

첫 batch의 관측 가능한 성공은 **실제 B entry → root/epoch/slot 검증과 소유권 확보 → 실제 A control entry 및04 M entry 생성/등록 → 별도 private startup 문맥 수신·정확 ACK → channel-loss revoke와 소유 child 종료**다. 이는 private control-plane 연결이며 DB/API 업무·PG 기동·renderer dispatch·updater activation은 포함하지 않는다. A의 control receiver가 문맥을 검증했다는 사실을 API_READY/PG_READY로 표현하지 않는다. 이 범위에서 A의 실제 API/PG lifecycle은 여전히 UNAVAILABLE/NOT_STARTED일 수 있다.

이것을 준비하는 이유는 matcher나 all-deny shell을 늘리기 위해서가 아니다. production entry가 concrete 소유권·channel 구현을 실제 호출하며, 올바른 입력에서 A/M의 진짜 startup 수신/등록까지 도달하는 경로를 먼저 구현 대상으로 고정하려는 것이다. **현재 그대로 구현 가능한 genuinely connected subset은 아직 없다.** 아래 D-B-01/02가 정해지지 않은 상태에서 fake provider·opaque bool만 넣은 shell/helper를 source 진전으로 제출하지 않는다. PM이 두 결정을 소유권과 함께 고정하고02/08이 이 batch를 좁게 검토하면 정확 구현 배정으로 넘길 수 있다. D1/native/asset 자격 전체를 다시 조사할 필요는 없다.

## 2. 읽은 현행 근거와 재사용 경계

- liveAGENTS와 EXECUTION_BOARD의 DESKTOP-ENTRY 범위/담당/다음 행동을 읽었다. E7와 독립적인03 B/A producer 준비·04 consumer 병렬 배정이며 product readiness와 preparation DONE을 구분한다. PM만 shared board를 수정한다.
- [r3](C:/Dev/qa-visual-automation/docs/architecture/desktop-local-contract-r3.md) §2/3/4/11: B는 root OS lock·durable epoch/journal·slot·private start/stop 권한,03 A는 PG/API identity와 업무 의미 소유다.04 main/preload는 B 권한을 생산하지 않는다. root lock 재획득은 과거 descendants 종료 증명이 아니다.
- [04 후보](C:/Dev/qa-visual-automation/.orchestration/handoffs/FRONTEND-OCR-001-04-desktop-sender-preparation-20261030-01.md)의 아홉 경로는 미생성 후보이며 `electron .`은 M entry다. 현재 root에 desktop/가 없음을 한정 확인했다. 기존 Next standalone/HTTP frontend는 app://bundle가 아니다.
- own [Desktop contract](C:/Dev/qa-visual-automation/.orchestration/reports/CONTRACT-DESKTOP-LOCAL-001-03.md), [publication18](C:/Dev/qa-visual-automation/.orchestration/handoffs/BACKEND-OCR-001-publication-03-18.md)/[fake19](C:/Dev/qa-visual-automation/.orchestration/handoffs/BACKEND-OCR-001-publication-fake-03-19.md)/[core20](C:/Dev/qa-visual-automation/.orchestration/handoffs/BACKEND-OCR-001-publication-core-20-03.md) composition 증거를 재사용했다. prospective compose18 text utility는 B launcher가 아니다. publication39 PASS는 저장 pure 결과, core20은 topology HOLD/미완성이며 실제 IPC/root/bootstrap를 제공하지 않는다. evidence-owned source를 product에서 import하지 않는다.
- 수락된 frontend/lib/desktop-control-error.ts·desktop-ipc-preflight.ts는04가 자신의 main 경계에서 그대로 재사용한다. request-ID83PASS/typePASS 및 raw preflight dispatchAllowed=false/pending을 보존한다.06 ProducerLeaseState61PASS는 외부 epoch의 local bookkeeping만 수락됐으며 B authority/root OS lock이나 global drain을 대신하지 않는다. 이 batch는 그 helper/producer.py를 수정·재시험하지 않는다.
- backend/app/main.py는 import 시 db.py/config.py와 기존 router를 결합한다. config는 repo .env/default5433/storage/local을 쓰며 db.py는 global engine을 만든다. 따라서 A startup receiver에서 이 모듈을 먼저 import한 뒤 설정을 고치는 안은 금지한다. 이 batch에서는 해당 세 파일을 수정하거나 import하지 않는다.

## 3. 정확한 신규 경로·단일 writer·실제 call site

모든 경로 기준은 C:/Dev/qa-visual-automation. 아래는 **후속 source activation 후보**, 현재 생성한 제품 경로가 아니다.03만 backend/desktop 및 아래 test를 쓰고04 후보 아홉 파일/package/lock/build는04 단일 writer로 유지한다.

| 신규 절대경로 | 단일 owner / 실제 책임 |
| --- | --- |
| C:/Dev/qa-visual-automation/backend/desktop/__init__.py |03, effect-free package. legacy app/config/provider 자동 import 없음 |
| C:/Dev/qa-visual-automation/backend/desktop/bootstrap.py |03 B의 실제 `main()`/`if __name__` entry. production에서는 아래 concrete Windows/plan adapter만 생성하고 coordinator를 호출. CLI로 임의 adapter/command/authority flag를 받지 않음 |
| C:/Dev/qa-visual-automation/backend/desktop/coordinator.py |03, root ownership→journal/epoch→slot revalidation→spawn A/M→private registration/ACK→revoke/owned-exit 순서를 단일 actor로 수행 |
| C:/Dev/qa-visual-automation/backend/desktop/launch_plan.py |03, 검증된 설치/root/V 결과의 실제 provenance reader와 엄격한 A/M launch plan. JSON의 trusted=true/해시문자열만으로 권한 발행하지 않음 |
| C:/Dev/qa-visual-automation/backend/desktop/windows_owner.py |03, OS root lock handle·canonical file/volume identity·qualified epoch publication·restricted inheritance/Job/child creation identity·positive exit의 실제 adapter. OCR 단일-process Job helper를 B 다중 child supervisor로 그대로 재사용하지 않음 |
| C:/Dev/qa-visual-automation/backend/desktop/startup_channel.py |03, A/M별 private framing·peer/recipient binding·one-shot context·ACK·loss/revoke. 테스트 전용 transport가 production default가 되지 않음 |
| C:/Dev/qa-visual-automation/backend/desktop/api_supervisor.py |03 A의 실제 control entry. B-auth context 수신/registry 설치/ACK/revoke. backend.app.main을 import하거나 PG/API를 자동 기동하지 않음. 이후03 실제 API/PG composition이 쓰게 될 동일 registry 설치 call site이며 현재 HTTP/admin endpoint를 만들지 않음 |
| C:/Dev/qa-visual-automation/desktop/native/b_startup_peer_win.cc |03 추천 단일 native owner. Node-API C++/Win32로 M의 B peer·자기 recipient creation identity와 named-pipe framing/loss를 실제 관측.04 main/preload 코드 소유권과 별도 |
| C:/Dev/qa-visual-automation/desktop/native/binding.gyp |03, 위 source 하나를 qa_b_startup_peer.node로 묶을 명시 build target.04 package/lock/build script는 수정하지 않음. compiler/Node-API/Electron headers 자격은 후속 gate |
| C:/Dev/qa-visual-automation/tests/backend/test_desktop_bootstrap_entry.py |03 신규 connected batch 시험. 실제 bootstrap.main 및 A entry/main factory 등록 호출을 fake OS/channel에서 끝까지 구동하고04의 고정된 startup protocol transcript와 대조 |

04 최종 [consumer](C:/Dev/qa-visual-automation/.orchestration/handoffs/FRONTEND-OCR-001-04-desktop-B-consumer-20261031-01.md)8271/SHA256 bda2b40eeb536ef0ea8afaaf0f525dd6fa302d850d56a7ce220149eee4a5e303을 전체 읽고 결합했다.04 신규 production helper를 추가하지 않는다. 기존 후보 `desktop/main/index.ts`에서 app/window admission·renderer handler 등록 전에 `receiveBPrivateContext(delivery: NativeBDelivery, expected: PinnedMStart, cancel: AbortSignal): Promise<MStartupBinding>`를 실제 호출한다.03 native adapter를 fixed verified artifact로 로드해 delivery를 생산하는 call site도 이04 entry 안에 둔다. `desktop/main/control-request-boundary.ts`만 그 binding의 수명/revoke를 소비한다. preload에는 B 수신점/handle/token/slot 절대경로를 넘기지 않는다.04의 기존 아홉 파일 소유권은 유지하며 native 두 경로는 별도03 후보 claim이다. B 문맥이 sender/D1/admission/domain을 자동 통과시키지 않는다.

후속 production call graph:

```text
verified bootstrap execution
  -> backend.desktop.bootstrap.main
  -> launch_plan (trusted installed/root/slot evidence)
  -> windows_owner.acquire_and_hold_root / reconcile_and_commit_epoch
  -> coordinator.start_closed_session
       -> create_owned_child(api_supervisor entry) -> private A receiver -> ACK_A
       -> create_owned_child(04 built main entry) -> private M receiver -> ACK_M
       -> BOTH_CONTEXTS_BOUND (private observation only)
       -> loss/exit -> revoke admission -> owned child exit -> release root LAST
```

`BOTH_CONTEXTS_BOUND`는 구현 내부 관측 이름 후보이며 r3 public phase/READY/COMMITTED/OPEN 또는 update grant를 새로 추가하지 않는다. 첫 batch는 startup private-context wiring만 검증한다. 직접 A/M 실행으로 B를 우회하거나 source-only 테스트의 fake context를 제품 startup에 주입하는 경로는 두지 않는다.

## 4. 한 private channel 추천과 생산/소비 계약

**최종 추천은 B가 A/M별로 만드는 전용 local Windows named pipe + 제한된 B process-handle 상속**이다. 처음 검토한 anonymous HANDLE pair 대신 양쪽 실제 peer PID를 Win32로 관측할 수 있는 안을 명시 선택했다. 이는04가 경고한 단순 named-pipe 대체가 아니라 아래 양방향 검증을 포함하는 후보이며02/08 채택은 아직 없다. public TCP/argv/env/stdin/stdout·공개 context 파일·renderer IPC로 secret을 넘기지 않는다. pipe locator와 제한 process-handle 번호는 secret 아닌 transport locator로만 고정 launch descriptor에 포함할 수 있고, 값 자체는 권한이 아니다.

구체 native 메커니즘:

1.03 windows_owner가 `CreateNamedPipeW`의 first-instance/한 instance/local-only(PIPE_REJECT_REMOTE_CLIENTS)/overlapped 모드로 A/M별 endpoint를 소유한다. 새 endpoint의 current-operator 한정 security descriptor는 exact 구현/권한 검토 대상이며 기존 파일 ACL·계정·machine trust를 변경하는 안이 아니다. 생성 충돌이면 다른 이름으로 재시도하지 않는다. endpoint 이름의 난수성은 인증이 아니다.
2. B는 `CreateProcessW` suspended creation 및 explicit handle allowlist로 실제 A/M을 생성한다. child에는 B의 QUERY_LIMITED_INFORMATION+SYNCHRONIZE 전용 process handle만 상속하고 terminate/VM-read/duplicate 권한을 주지 않는다. B는 원 child process handle과 GetProcessTimes creation identity·고정 executable/slot association을 유지한다. Job assign-before-resume 실패면 resume/context0이다.
3. A는 Python ctypes, M은 위03 C++ Node-API module에서 pipe client를 연다. M native adapter는 `GetNamedPipeServerProcessId`와 상속 B process handle의 `GetProcessId`/`GetProcessTimes`를 대조하고 B의 verified bootstrap image/file identity를 trusted 설치 기대값과 연결한다. 같은 PID 숫자만 비교하지 않는다. **여기서 일반 python.exe의 해시는 B 코드 신원이 아니다.** 제품 B는 코드가 결합된 immutable bootstrap artifact와 검증된 launch로 식별돼야 한다. 임의 script를 실행할 수 있는 프로젝트 interpreter만 일치하면 통과시키지 않는다. 이 배포 artifact/loader 자격은 D-B-01에서 정확히 결합할 미완료 입력이다. B도 `GetNamedPipeClientProcessId`를 원 child handle의 PID/creation identity·실행파일 기대값에 대조한다. peer process가 이미 끝났거나 자기 M creation identity가 pinned spawn association과 다르면 context를 보내지 않는다.
4. 이 양방향 kernel observation과 trusted installed/spawn provenance가 성립한 뒤에만 B가 context/role capability를 보낸다. M의 `.node`는 private native-owned handle/proof를 보유하는 `NativeBDelivery`만 만들고 JS의 brand/fixture/서명 없는 JSON이 이를 대신하지 못하게 한다. 상속 handle까지 공격자가 임의 공급한 direct M 실행은 bootstrap image/부모·spawn association을 충족하지 못하면 거부한다. 과도한 동일 사용자 debug/elevated 관리자 공격을 차단한다고 주장하지 않는다.

Node/Electron 경계는04 `desktop/main/index.ts` → manifest에 고정된 `dist/native/qa_b_startup_peer.node` → Node-API async `openBStartupDelivery` → `receiveBPrivateContext`다. consumer는 native endpoint의 원본 bounded byte frame과 loss/cancel notification을 받고 MStartupBinding을 유지한다. addon은 generic fs/process/shell/임의 named-pipe opener를 export하지 않으며 private 시작 경로의 고정 namespace/recipient만 허용한다.04 script가 검증된 빌드 산출물 하나를 복사/고정하도록 scope를 결합하고, generic package search/`bindings` 의존성/대체 DLL 탐색을 도입하지 않는다. preload/renderer에서는 require·native delivery·B endpoint를 사용할 수 없다.

Win32 API와 Node-API C++는 **구현할 최소 메커니즘 후보**이지 현재 모듈·성공 관측이 아니다. 현재 installed Electron headers/node-gyp/MSVC·Windows SDK/ABI 자격은 확인하거나 설치하지 않았다. 기존 설치로 가능한 준비는 위 source/build target의 명시 설계와 승인 후 소스 작성, 기존 Python/TS 환경에서의 새 entry-wiring fake/type 검사까지다. native compile/load/pipe-peer/Job 자격은 exact pinned toolchain이 실제 제공·검토된 뒤의 별도 gate다. 이를 native adapter가 이미 존재한다는 주장이나 다른 runtime 우회로 쓰지 않는다.

제안 private protocol은 공개 renderer envelope와 별도다.02/04/08이 이 필드를 정확 채택해야 하며 현재 계약 변경 완료가 아니다.

| 생산/소비 | 고정 제안 |
| --- | --- |
| framing | uint32 little-endian body-length prefix + strict UTF-8 closed JSON. context는 prefix4bytes 포함 총65536bytes/body최대65532/depth12, 한 recipient CONTEXT1와 ACK1. ACK는 prefix포함1024/body1020/depth4. duplicate/unknown keys, BOM/잘못된 UTF-8/추가 frame/trailing bytes 거부. 이는 startup 전용 제안 상한이며 CONTROL/readiness 한도를 규범적으로 빌려온 것이 아님. 기존 renderer 원 Uint8Array도04 경계에서 별도로 보존 |
| authenticated launch | OS-bound peer가 먼저 증명된 channel에서만 B→A/M context 전달. 수신자가 주장한 pid/root/launch/challenge 자체는 peer 증명 아님. fake peer=true나 public request_id는 권한이 아님 |
| 공통 private context | 정확 closed keys: v=1,type=STARTUP_CONTEXT,context_id(32lowerhex random128),recipient=A또는M,root_id/launch_id(canonical UUID),epoch_u63,release_digest,component_digest,process_identity={pid,creation_id},registration_digest,root_set_digest,active_slot_digest,renderer_asset_digest,ipc_version=1,pending_schema=1,origin,admission=CLOSED,recipient_material. 각 digest lowerhexSHA256; pid는 exact positive uint32, creation_id는 GetProcessTimes 원 FILETIME의 `win32-filetime:`+16lowerhex 제안. OS peer/recipient proof는 JSON 바깥 native 소유로 보유. root/launch UUID에 CONTROL request-ID UUIDv4 규칙을 확장하지 않음. recipient/context/launch 재사용 금지 |
| epoch 표현 | private wire의 epoch_u63은 canonical decimal string(0..2^63-1) 후보. Python exact int/Node BigInt로 검증하여 JS number 정밀도 손실 방지. r3 public readiness shape를 임의 변경하지 않으며02가 wire encoding을 승인해야 함 |
| M 전용 | recipient_material 정확 keys: api_trust_pin_sha256,broker_capability(32randombytes의 canonical base64url43문자),asset_manifest_digest. API origin은 공통 origin과 동일. DB/admin/private server key/update signing material 없음. token은preload/renderer/env/log에 비공개. asset digest 일치만으로 실제 asset qualification을 주장하지 않음 |
| A 전용 | recipient_material 정확 keys: broker_capability,registry_generation. registry_generation은 같은 canonical u63 string/이 startup에서는 epoch_u63과 동일하며 writer-admission grant가 아님. M과같은 broker capability는 M↔A에만 배포, U credential/실제PG role secret/TLS key는 이번에 생성·공급하지 않음. 첫 batch는DB접속/HTTPlisten 없음 |
| ACK | closed {v:1,type:STARTUP_ACK,context_id,recipient,root_id,launch_id,epoch_u63} 한 frame. OS peer binding과값 일치 후 등록 완료만 나타내며 PG/API_READY·writer-open·global drain 증명이 아님. r3 M→B readiness report로 대체하거나 자동 READY발행하지 않음 |
| deadline | private startup 전용 제안5s monotonic(서비스 readiness timeout을 차용한 규범 아님), 소유 child resume부터 peer 확인·context·ACK 전체 한 deadline/inline retry0. cancellation은 overlapped IO CancelIoEx 후 실제completion/owned close까지 관측하며 cancel요청만으로 drain을 선언하지 않음 |
| loss/replay | peer/epoch mismatch·channel EOF/revocation·ACK timeout/late ACK·frame 오류에서 capability/admission 먼저 revoke. 새 window/context/epoch로 기존 UNKNOWN을 지우지 않음. GC/채널 close를 child exit나 native memory-zero 증명으로 쓰지 않음 |

raw startup frame에 secret이 포함될 수 있으므로 stderr/stdout/transcript evidence는 secret-free identifier/size·safe subreason만 보존한다. synthetic test transcript만 고정하고 실제 bearer/certificate key/body를 로그나 파일로 남기지 않는다. registration/root-set/asset digest 기대값은 qualified launch plan에서 오며 동일한 미인증 frame을 다시 hash해 `PinnedMStart`로 삼지 않는다. M native peer/자기 process 관측과 M의 검증된 artifact 기대값이 별도 입력이다. M이 context를 성공적으로 받았어도 D1/asset/renderer-adapter 미충족이면 renderer exposure는 계속 HOLD다.

## 5. trusted 입력의 실제 생산자와 owned lifecycle

| 입력 | genuine producer / binding | 금지되는 대체 |
| --- | --- | --- |
| installed bootstrap/slot/release | reviewed installer/V verification chain의 실제 결과를 launch_plan이 같은 authenticated installation에 결합; exact artifact digest와 immutable slot revalidation | CLI release/path/hash만, source checkout·CWD·임의 unsigned manifest, true flag |
| root | concrete Windows OS lock handle + canonical filesystem identity와 기존 root UUID/설치 mapping. missing/partial/http root는 hold; 새root/initdb/mkdir로 자동 수복하지 않음 | PID file/lock 파일 존재/port vacancy/다른data root 선택 |
| epoch/journal | 같은 root lock 아래 prior journal reconciliation과 실제 flush/commit 완료. publication 실패/uncertain이면 process launch0 | caller-supplied integer/메모리 counter/ProducerLeaseState epoch/새object reset |
| child/peer | dedicated named-pipe의 실제 server/client PID +restricted inherited B process handle과 직접 소유 M process handle/creation identity·pinned executable. Windows Job assign-before-resume/positive exit 확인은 실제 adapter 입력 | PID 숫자/locator/문자열 peer ID/앱 URL/requestId/renderer가 준nonce |
| API origin/TLS | reviewed root binding의 stable HTTPS origin과 A private service identity/pin. 첫 startup registry는 이 값의 일치만 검사 | localhost/HTTP5433 또는5434 개발DB 자동연결/port fallback/시스템 trust 설치 |
| assets |04가 제공할 qualified immutable bundle/manifest/resolver/MIME/CSP를 B가 검증한 slot에 결합 | Next standalone output을 app://bundle로 표기/unsigned fixture를 realasset으로 간주 |

현재 trusted installer/V/private Windows root/epoch provider가 제품에 존재한다는 증거는 없다. 기존 publication18/19의 null live port와 core20 HOLD는 이 공백을 메우지 않는다. Windows directory/epoch durability·root aliases·Job/nested containment와 M handle API는 prototype fake로 증명할 수 없다. 기존 OCR containment는 최대1 process 및 미자격 native 경계이므로 B의 A+M2child 요구에 그대로 쓰면 안 된다.

정상 종료는 B가 admission을 먼저 닫고 A/M에 bounded graceful close를 보내며 직접 소유 handle의 positive exit를 확인한 뒤 마지막에 root lock을 놓는 순서다. peer loss로 권한부터 폐기하되 기존 native 작업/child 종료가 불명확하면 reference/lock을 유지하고 OWNED_PROCESS_UNCONFIRMED/RECOVERY_REQUIRED로 기록한다. 미래 safe 보고 경로 후보는 승인 root의 `control/desktop-launch/<launch_id>/owned-children.json`으로 고정하며 component/creation identity/digest·channel state·직접 handle exit 관측과 UNKNOWN만 기록한다. M의 exit-request ACK는 그 파일의 positive exit 값을 생산하지 못한다. root 절대경로/보고 파일은 renderer에 공개하지 않는다. 과거 PID를 임의로 kill하거나 B 재획득으로 old children이 없어졌다고 추정하지 않는다. B 사망 containment는 Job의 실제 자격 문제이며 이번 source/fake 통과로 승격하지 않는다. PG/W/U/P 기동·drain·spool custody·WRITE_ENABLE은 이 batch의 side effect 목록에 없다.

## 6. PM이 고정할 두 내부 결정과 다음 owner

| 정확 결정 | 추천 / 단일 unblock owner | 완료 입력과 후속 |
| --- | --- | --- |
| D-B-01: B/A 플랫폼·실제 trust/root/epoch producer | PM이03에 위10경로(backend7+native2+test1)를 단독 지정;02는 Windows Python3.12 B/A와 fresh provision 완료된 HTTPS root의 CLOSED startup 범위를 좁게 채택. 기존 HTTP/root/provisioning을 재해석하지 않음 |02가 actual installed/V proof, 코드 결합 bootstrap artifact/loader와 Windows epoch publication adapter의 정확 source 책임/허용 구현 경계를 연결해야 함. 일반 interpreter hash를 B 코드 신원으로 쓰지 않고 존재하지 않는 증빙 함수를 PASS로 반환하지 않음. 이10경로로 충족되지 않으면 추가 exact 경로를 PM이 먼저 고정 |
| D-B-02: native peer adapter 단일 writer | PM이03에 위 desktop/native 두파일 C++/Node-API 구현을 추천 단독 지정;04는 기존 main index의fixed-addon-load→receiveBPrivateContext만 소유.02/08은 namedpipe 양방향 PID/creation/이미지·spawn provenance 및closed wire를 좁게 채택. D1 재조사 아님 | 현재 API는 Win32 후보로 특정했지만 실제native 자격은 없음.04 package/lock/build에 필요한 exact Node-API/Electron headers/toolchain 결합은04 writer와 PM이 별도 고정; node-gyp/MSVC 설치를 묵시 승인하지 않음. 원9개04파일은 유지하고 추가native자동소유0 |

이 결정은 내부 기술/소유권 배정이며 지금 사용자 승인 질문으로 바꾸지 않는다. PM은 병렬04 제출을 이03 준비와 결합해02의 이 두 좁은 mapping을 받고08이 boundary/진입점/provenance/failure를 검토하도록 한다. 모든 provider를 테스트용으로만 구현하거나 all-deny 성공 branch 없는 패키지를 제출할 여지는 없다. 반대로 전체 Phase3/E7 해결을 이 두 내부 결정의 선행조건으로 적용하지 않는다.

## 7. 후속 검증 명령과 실패 판정 — 모두 NOT_RUN

후속 source가 고정되고 PM이 source/test batch를 정확 활성화한 뒤 신규 아래 시험만 필요한1회/같은 수정본·목적 최대2회, 첫 충분한 PASS에서 멈춘다. 기존 publication39·request-ID83·lease61·API-ready37 시험은 반복하지 않는다.

```text
cwd C:/Dev/qa-visual-automation
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_desktop_bootstrap_entry.py --tb=short

04 소유 별도 exact activation 후보, cwd C:/Dev/qa-visual-automation/frontend:
npm.cmd test -- tests/desktop-sender-binding.test.ts
npm.cmd run typecheck -- --incremental false
```

Python 시험은 plugin autoload/bytecode off, extras/plugins empty를 고정하고 fake OS/channel을 production `bootstrap.main()`/A receiver의 실제 등록 call site에 주입한다. real process/fs/clock/network·app/config/DB import는 tripwire로 막는다. 성공 순서는 root lock→실제 journal commit 관측→A/M child 등록→각 recipient context1/ACK1이며 fake provider를 제품 entry의 default로 허용하지 않는다. 시험은 SOURCE_WIRING 증거이지 Windows/배포 trust/native IPC 자격이 아니다. 실제 실행 명령은 아직 없음; 위 Python command도 지금 실행하지 않았다.

| 실패 주입 | source batch가 검증할 실제 처분 |
| --- | --- |
| root busy/mismatch, V/slot 불일치, epoch publication unknown | spawn0/context0, INSTANCE_BUSY/ROOT_INVALID/TRUST_REJECTED/RECOVERY_REQUIRED; 다른root/환경fallback0 |
| Job/child creation identity·inheritance 불충분 | resume/context 발행0, 소유 launch-in-progress 정리의 positive 증거 필요. bare PID cleanup0 |
| wrong peer/recipient/epoch, oversized/duplicate/truncated frame | secret/context 공개0 또는 기존 admission revoke; ACK를 성공으로 간주하지 않음 |
| A만 ACK/M timeout 또는 반대, B-channel loss, 지연 ACK | BOTH_CONTEXTS_BOUND 금지, capabilities 폐기, 직접 소유 A/M cleanup/exit 관측. 한쪽 성공을 전체READY로 쓰지 않음 |
| cleanup/exit/drain/증거 저장 UNKNOWN | root/handle reference 유지·quarantine·재launch0; 자동반복·grant reset0 |
|04 M direct electron . / renderer self-issued context | B registry 신뢰값 없이 startup 거부, privileged handler/asset exposure 금지 |

source wiring이 수락된 뒤의 native test/build/package/OS lock·durability·TLS·real M/A 실행은 별도 exact gate다. 현재 존재하지 않는 signed bootstrap/asset/provider를 fake 수락으로 채우지 않는다. D1/failedURL/native qualification은 이번에 다시 조사하지 않았다.

## 8. 수행·증거·안전 인계

Actual: liveAGENTS/03prompt/board, named r3 B/A sections,04/02/08 sender 준비 및 own Desktop composition18/19/20 저장근거, backend main/config/db와 기존 pure 소스의 한정 읽기·파일명/경로 존재·SHA256 대조. 첫 큰 결합표시는 잘려 r3 §§2–4와 board/관련근거를 한정 재표시했다. 이 MD만 작성했다. native/runtime/DB/API/OCR/설치/보안ACL/삭제/push/제품/sharedboard/다른owner source수정0. 시험/import/build0. 이전 pure 결과 재사용이며 새PASS 없음.

Pin: r3 SHA256 2b4ee1f81fc877d074903ccbfea05afef164ea6e2e007031ef2023a78be2e0e3;04 준비245083abcc7ef68c0d865288b338f775fe1a4e9e5ecd3452718811328561c2ff;08 통합준비bab350ef2185ee9df2b9acfb558b7506f8ad56a465ce8eca63e631b94e902223. main6736890e117a0d6ccc933ec7492e9202b0a3fdfdcc3b0e0cf10011fd4c9c9773/configa2cb11dbd6772352a96086860fb2bfba30d54ef6b44dfd737f44466fa992ba28/db0939d944182a656d6274b44439976471a877f61cae8bd9bfdd5cf20a9251bcf4는 읽은 기존dev조합이며Desktop qualified source 아님. liveAGENTS c8c5e9e9ef27f19090c6e206dbcc14eaf7e0d73f111f5af30b2cb0b219c3f739. 통상 파일자율/소유권·정확실행/무우회·history 규칙 준수,10/30 일일권한 만료로 제품실행을 유도하지 않음.

04 최종 consumer8271/bda2b40eeb536ef0ea8afaaf0f525dd6fa302d850d56a7ce220149eee4a5e303을 전체읽기/hash확인해 여섯 producer/consumer 행과receiveBPrivateContext에 결합했다. 기존 inProgress 조회·전달 성공과04 최종 준비완료 접수를 구분한다.03의 native 두경로/메커니즘은 새 추천이며04 최종문서가 이를이미채택했다고 쓰지 않는다. E7 UNKNOWN/actual01소진/actual02 NOT_AUTHORIZED/Phase3 BLOCKED 유지. 새agent/task0. 원본writer는 MD-first 안전 경계, running command/approvalwait 이전 없음. 후속은 이 MD와04 최종 제출을 결합해 exact owner/경로를 PM이 고정하고,02/08 좁은 검토 뒤에만 제품 batch를 활성화한다.
