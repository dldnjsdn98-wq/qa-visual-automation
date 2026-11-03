# ARCH-OCR-001/02 — 다음 Desktop sender 경계 연결안

- 날짜: 2026-10-30 Asia/Seoul
- 작성 역할/원본: 02 Software Architect, 01a06f38-6916-7d00-998d-649ed5482d43
- 제출: PM 01a06f36-8c18-7e01-8783-34f726415b9b
- 요청 모델: gpt-6.1-sol/high. actual: unverified.
- 상태: 좁은 연결 mapping 제출. 계약 보완/owner 지정/08 검토 필요. 제품 소스 착수·실행 활성화 아님.

## 결론과 선택한 한 단위

다음 단위는 privileged main/preload IPC 진입점에서 sender-origin-frame-generation을 확인하고 기존 inspectDesktopControlRequest(raw)를 호출하는 연결이다. 새 독립 sender matcher만 추가하지 않는다. 실제 production 등록 call site와 preload 연결까지 확인되지 않으면 연결 완료로 수락하지 않는다.

현재는 조건부 계획이다. desktop/ 및 main/preload 진입점이 없고, frontend/package.json에는 Electron 의존성이 없다. privileged 신원·문서 세대를 제공할 API/버전과 실행 진입점/build 연결이 확정되지 않았다. bool 또는 renderer payload로 이 공백을 메우지 않는다. PM이 아래 내부 owner/API 결정을 정리한 뒤 08이 좁은 보완안을 검토해야 한다.

app.status, update.status, navigation.initial, lifecycle.requestExit의 empty payload 검사는 이미 있다. 이 네 동작의 실제 결과·admission 계약과 B의 runtime authority를 새로 발명하면 작은 연결 범위를 넘으므로 이번 선택에서 제외한다. sender 연결만으로 이 네 동작을 dispatch하지 않는다.

## 현재 관측과 재사용할 증거

모든 경로 기준은 C:/Dev/qa-visual-automation 이다. 아래는 이번에 읽은 입력 pin이며 과거 시험을 재실행하거나 raw 시험 로그를 재감사한 결과가 아니다.

| 입력 | bytes | SHA256 |
| --- | ---: | --- |
| AGENTS.md | 35926 | 01209977bbbaa5bf2ad4e9b0f1890695b9d1e384e593be996aa46fe5794ae0a4 |
| frontend/lib/desktop-ipc-preflight.ts | 5345 | 97cecf3279a04b6a2b1a19a303b900f1b602f90d506f191f7a28883197917f31 |
| frontend/package.json | 793 | d0fc3711f372c21581a66757133f2171f34c05d5f6331f1b39db0a17956198bd |
| docs/architecture/desktop-local-contract-r3.md | 84523 | 2b4ee1f81fc877d074903ccbfea05afef164ea6e2e007031ef2023a78be2e0e3 |
| .orchestration/handoffs/REVIEW-FRONTEND-OCR-001-request-id-binding-result-20261030-01.md | 3041 | 17209018f48ca9f4f56d10bc68960751b3bc6e705b2182d6ef464864df4eefe6 |

기존 request-ID binding은 08 수락·PM 채택된 83 selected PASS / 238 NOT_RUN / typecheck PASS 기록을 재사용한다. 수정 요구 0. 완료된 preflight/error/request-ID 시험 전체와 06 checkpoint/producer lease memory를 다시 배정하지 않는다.

현재 preflight는 35 closed actions, 네 empty controls, 공통 request-ID 규칙을 검사한다. dispatchAllowed는 항상 false이며 sender-origin-frame-generation 및 admission은 pending이다. 나머지 31 actions에는 domain schema도 pending이다. privileged 경계와 실제 호출 연결은 현재 없다.

## 먼저 닫아야 할 좁은 보완과 담당

r3 §4는 매 호출마다 main의 expected app asset origin, webContents/frame identity, current navigation generation 확인을 요구한다. r3 §11은 desktop/bootstrap/, desktop/main/, desktop/preload/, desktop/tests/의 단일 source owner를 PM이 지정하도록 한다. 04의 현재 frontend adapter 소유권만으로 이 경로를 자동 소유하지 않는다.

1. PM source owner 지정: 기존 04(01a070d8-d6fd-7773-bb3b-64813e89e1d8)에 이 연결의 main/preload source와 관련 시험만 좁게 확대하는 방안을 추천한다. B의 root lock/journal/epoch/slot/private lifecycle 및 bootstrap business/update 권한은 별개다. 동시 writer와 기존 진행 중 배정이 없는 것을 PM이 확인한다.
2. 지정 owner의 API feasibility 보완: 사용할 Electron 버전/API와 공식 근거, privileged 문서별 delivery identity 및 teardown 동작, trusted main-window/top-frame 등록과 verified app asset origin/slot 입력의 생산자를 명시한다. 현재 소스에서 확인하지 못한 필드나 API의 보장을 이미 존재하는 것처럼 기록하지 않는다. 이 문서 단계에서는 설치나 native 실행을 하지 않는다.
3. PM/owner는 production startup 및 build/package 연결 파일을 정확 경로로 추가 확정한다. 새 main/index.ts의 존재만으로 실제 진입점이라고 인정하지 않는다. 해당 파일이 필요하면 현재 frontend/config 소유권을 넓히기 전에 별도 claim 범위를 명시한다.
4. 02 보완 mapping → 08의 계약·연결성 검토 → PM의 명시적 채택/정확 source claim 및 검증 활성화 순서다. 현재 전달은 이 선행조건의 충족이나 04 착수를 대신하지 않는다. 통상 내부 결정은 사용자 반복 질문으로 넘기지 않는다. 플랫폼/지원 범위를 실질적으로 바꾸는 선택만 별도 제품 결정 대상이다.

## 보완 계약의 필수 조건

- 신뢰 입력은 main이 등록한 app window/top frame, 검증된 asset origin/slot, native delivery에 결합된 문서 identity 및 그 문서의 generation이다. renderer가 보낸 generation, isTrusted, URL, token 또는 bool은 신원 증거가 아니다.
- closed renderer envelope {v,request_id,action,payload}는 유지한다. privileged 문서 binding은 이 envelope 바깥의 main 내부 수명 정보다. public request-ID를 sender credential로 쓰지 않는다.
- 같은 origin으로 navigation한 뒤 webContents/frame object 또는 routing ID가 유지·재사용될 수 있다. 도착 시점의 current URL을 읽고 counter를 올리는 것만으로 이전 문서의 지연 invocation을 새 문서와 구별했다고 주장하지 않는다.
- 가능한 보완 방향은 main 소유의 문서별 IPC/port 등록과 navigation/destroy 시 revoke다. 특정 MessagePort/Electron API가 이 보장을 충족한다는 판정은 아직 없다. 선택 API가 문서별 delivery를 증명하지 못하면 UNKNOWN으로 거부하며 해당 sender pending을 제거하지 않는다.
- subframe, detached/destroyed frame, foreign origin, 미등록/new window를 거부한다. navigation 시작 시 기존 binding을 무효화하고 새 문서가 권한 있는 절차로 등록되기 전에는 거부한다. 비동기 완료도 현재 binding을 재확인하여 revoke 뒤 결과를 발행하지 않는다.
- app://bundle/ 비교는 검증된 custom scheme의 URL 의미를 기준으로 한다. 문자열 prefix 비교, app://bundle.evil 또는 opaque/null origin의 무조건 수락을 금지한다. standard/secure scheme의 ready 이전 등록, verified assets/path confinement/MIME/CSP는 r3의 별도 생산자 전제다.
- sender가 입증된 호출만 기존 preflight로 넘긴다. raw-only preflight의 출력에서 sender pending을 전역 제거하지 않는다. 필요 시 privileged wrapper가 자신의 검증 사실만 별도로 기록한다. admission/domain은 계속 pending이고 dispatchAllowed:false를 유지한다. 실제 control 실행/응답 schema 확장은 이 연결 범위에 넣지 않는다.

## 조건 충족 후의 후보 source claim

아래 경로는 현재 없는 후보다. 지금 생성하거나 담당자를 활성화하지 않는다.

| 경로 | 연결 책임 |
| --- | --- |
| desktop/main/index.ts | 확정된 production entry에서 scheme/app-window lifecycle 및 handler 등록을 실제로 호출. entry/build 연결 증거 필수 |
| desktop/main/control-request-boundary.ts | trusted 등록·문서 수명·매 호출 sender 검사 후 기존 preflight 호출. revoke 및 지연 완료 차단 |
| desktop/preload/control-request-bridge.ts | 확정 API의 문서별 bridge 연결. closed envelope 유지, renderer에 privileged identity 조작 수단 미노출 |
| frontend/tests/desktop-sender-binding.test.ts | 기존 frontend Vitest 환경에서 실제 등록 handler/bridge 경로를 fake privileged API로 구동하는 좁은 연결 시험 |

frontend/lib/desktop-ipc-preflight.ts는 재사용 입력이다. 검증 규칙 재설계나 전체 시험 반복을 claim하지 않는다. 위 경로만으로 production build 연결이 불가능하면 PM은 필요한 startup/package/config 파일을 구체화하고 08 검토 전 claim에 포함해야 한다. 이를 생략한 독립 helper 구현은 활성화하지 않는다. desktop/tests/는 r3 owner 지정 대상이지만 이번 후보 시험 위치를 핑계로 묵시적 소유권을 주장하지 않는다.

## 완료 기준과 후속 짧은 시험

완료는 확정 production call site → preload/main 등록 → privileged sender gate → 기존 preflight 호출의 연결 증거가 있고, 다음을 실제 설치된 handler에 fake delivery로 넣어 확인한 경우다. matcher 함수만 직접 호출한 시험으로 대체하지 않는다.

- 등록된 현재 top document만 기존 preflight에 도달한다. 잘못된 origin/window/subframe/detached/destroyed frame은 도달하지 않는다.
- 같은 origin navigation 뒤 이전 문서의 큐/지연 invocation은 거부되고 새 binding이 필요하다. native delivery identity가 불명확한 경우도 거부한다.
- navigation/destroy revoke 뒤 지연 완료가 결과를 다시 발행하지 않는다.
- renderer envelope에 신원/세대 값을 넣거나 raw payload를 조작해도 self-authorization이 되지 않는다.
- 기존 request-ID/preflight 결과가 유지되고 admission/domain pending 및 dispatchAllowed:false를 보존한다.

미래 후보 명령: cwd C:/Dev/qa-visual-automation/frontend 에서 npm.cmd test -- tests/desktop-sender-binding.test.ts. 후보 파일·runner 범위와 고정 소스가 준비되고 PM이 정확 실행을 활성화한 뒤 필요한 1회, 동일 목적/고정 수정본 사이클 최대 2회만 적용한다. 현재는 파일도 없으므로 실행 가능한 검증 증거가 아니다. 수정 없는 재명명으로 횟수를 초기화하지 않으며 실제 종료·exit 및 결과를 남긴다. 별도 typecheck/build 명령은 확정 entry/config에 맞춰 검토 시 고정한다.

fake privileged API 시험은 source 연결 증거만 제공한다. 실제 Electron 문서 identity/OS frame 수명, scheme 등록, pinned Electron/Node/ABI/CSP, native qualification은 별도 실제 증거가 필요하며 현재 NOT_RUN이다.

## 이번 delta와 다음 단계

이번 작업은 이 NEW handoff 한 파일만 작성한다. named source/docs 읽기와 mapping만 수행했다. 제품/다른 역할/공유4/config 수정, import/test/runtime/process/host/DB/native/HTTP 조사, 설치/ACL/삭제/Git은 수행하지 않았다. 모든 신규 시험·구현·실제 Desktop 연결은 NOT_RUN이다.

PM 권장 다음 단계는 source owner 지정과 위 API/production-entry 보완의 정확 범위 결정, 이어 08 좁은 검토다. 이 두 정보가 없으면 고립 matcher 구현을 활성화하지 않는다. E7, DBclosure UNKNOWN, actual02 NOT_AUTHORIZED, Phase3 BLOCKED 및 과거 소진 실행/UNKNOWN은 그대로다. 문서 전달·후속 배정·실제 착수·구현 완료·runtime 검증 완료를 구분한다.

