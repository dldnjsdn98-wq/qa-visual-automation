# D1 invoke terminal evidence delta — 독립 Reviewer08 검토

- 날짜: 2026-10-30 Asia/Seoul. Root: C:/Dev/qa-visual-automation.
- Reviewer08: 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM: 01a06f36-8c18-7e01-8783-34f726415b9b.
- Requested: gpt-6.1-sol/high. Actual: unverified. Branch/commit: null/null. 모델 전환·재시작 없음.
- 판정: **ACCEPTED_EVIDENCE_DELTA_ONLY / 필수 문서 수정 0 / M1 미충족 / D1 UNKNOWN / 연결 구현 NOT_READY**.

## 범위와 고정 입력

이번 수락은 02가 새로 제출한 invoke 경로 관측 및 명시적인 종료 처분에 한정한다. 기존 통합 준비 리뷰를 다시 열거나 전체 API 조사·제품 소스·runtime 적격성을 수락하지 않는다. 명시된 종료 조건인 정확한 missing link와 획득 불가한 고정 버전 자료를 식별했으므로 terminal delta 제출로 타당하다.

| 입력 | bytes | SHA256 |
| --- | ---: | --- |
| .orchestration/handoffs/ARCH-OCR-001-02-D1-invoke-evidence-20261030-01.md | 14125 | 1e137921363f8dd94fd7b7d327e2c169705d32e529ab658206999cb2cf70d757 |
| AGENTS.md — 현재 읽기 | 35926 | 01209977bbbaa5bf2ad4e9b0f1890695b9d1e384e593be996aa46fe5794ae0a4 |
| docs/prompts/08_reviewer.md | 2740 | 28384182d4a24d51f09bc4b62809bdfae68889e9efd21c72b520abd72caab951 |

새 handoff를 whole-read하고 PM pin 및 최종 작성 전 hash 일치를 확인했다. 기존 feasibility 16126/6270dc474c53d2524592801884201ffc1f8c3c508c9afe8d04586f1da87a8fdb와 수락된 통합 준비 handoff 4726/bab350ef2185ee9df2b9acfb558b7506f8ad56a465ce8eca63e631b94e902223의 판정은 재사용한다. 기존 source/result 시험 재감사·재실행은 하지 않았다.

## 독립 대조의 실제 근거

02의 해당 원 turn **01a18d2e-a49b-72b3-8549-e81693f04267** 한 개만 read_thread로 조회했다. 이 도구의 MCP 항목에는 호출 인자/완료 상태가 있으나 web 반환 본문이 없어, 동일 turn의 기존 로컬 session에 저장된 네 source 반환만 좁혀 읽었다. 새 URL 요청이나 실패 URL 재시도는 없다.

원 session: C:/Users/dldnj/.codex/sessions/2026/09/05/rollout-2026-09-05T10-39-23-01a06f38-6916-7d00-998d-649ed5482d43.jsonl.

| session 행 / 원 call ID | 재사용한 원 반환 |
| --- | --- |
| 6986 / call_4a6a81d952a84d03bb59ec2c1c6e4481 | DEPS, browser client, api.mojom, renderer IPC open |
| 6993 / call_00bc1394c18247fd95c1bd2e74addd15 | 고정 Chromium URL 진단, patch manifest, browser binder 및 renderer context/reset find |
| 7000 / call_e0059bfe0921493f9fb2d2749c07185c | V8 util, SerializedValue, renderer observer, named Chromium patch |
| 7009 / call_16734baf5a5742cab648b46fa7166b02 | invoke handler, SerializedValue converter/header |

각 반환을 source 구분자별로 나누어 관련 L 행만 대조했다. 이 보고서의 L 좌표는 고정 URL에 대해 원 web reader가 부여한 zero-based source 행이며 local diff 좌표가 아니다. 초기 로컬 출력 가공에서 여러 source가 합쳐진 부분은 source별 분리와 명시적 행 범위로 바로잡은 출력으로 대조했다. 원 호출을 재실행한 것이 아니다.

아래 새 관측은 이 저장된 공식 source 출력에서 독립 확인했다. 실제 native 호출 순서, 누락된 Chromium 구현, V8 typed-array 세부 동작 및 빌드된 제품 동작은 독립 미확인이다.

## C0–C5의 증거와 주장 경계

| 항목 | 확인한 근거 | 수락하는 주장과 한계 |
| --- | --- | --- |
| C0 dependency/patch hook | [DEPS](https://raw.githubusercontent.com/electron/electron/v45.1.0/DEPS) L2–6,72–75,122–130 | Chromium156.0.8078.49 pin과 조건부 patch hook을 확인했다. upstream tag만으로 patched binary 적격성을 확정하지 않는다. |
| C1 context/frame endpoint | [renderer IPC](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/renderer/api/electron_api_ipc_renderer.cc) L47–53,198–218 | current context에서 RenderFrame을 구하고 associated interface remote를 얻으며 weak context를 보관한다. renderer context와 native frame 연결의 코드 관측이다. originating document incarnation 보장이나 B 인증은 아니다. |
| C2 browser RFH binder | [browser client](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/browser/electron_browser_client.cc) L1712–1734 | 전달된 RFH에 대해 main-frame frame-tree ID 일치 또는 subframe Node preference 조건으로 ElectronApiIPC binder를 등록하고 같은 RFH를 Create에 전달한다. 이 조건을 신뢰 window/top-frame/origin/document admission으로 승격하지 않는다. |
| C3 기존 handler identity | 기존6270dc의 저장 RFH ID/receiver disconnect 관측 재사용; [handler](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/browser/electron_api_ipc_handler_impl.cc) L139–175 대조 | 저장된 RFH ID를 FromID로 해석하고 event 생성에 전달하는 경로를 확인했다. disconnect에 의한 handler 종료와 이미 queued invoke의 순서 관계는 여전히 M1이다. |
| C4 invoke 실제 경로 | renderer L86–108,318–326; handler L61–78; [api.mojom](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/common/api/api.mojom) L91–103 | rest argument array를 V8 serialize하고 remote Invoke로 보내며 browser에서 event/ready 확인 후 V8 변환한 arguments로 dispatch한다. 해당 mojom 인자에 document incarnation 필드가 없다는 관측은 타당하지만, 다른 native layer에 문서 scoping이 없다는 증명은 아니다. |
| C5 context-release reset | renderer L221–231 및 L91–94 | 저장 context가 empty이거나 해제 context와 일치하면 OnDestruct가 remote.reset을 수행한다. reset된 remote의 후속 Invoke는 released-context 오류 분기로 간다. 이 코드는 이미 보낸 메시지의 purge, browser disconnect의 선행 완료 또는 rearm 이전 모든 dispatch 완료를 입증하지 않는다. |

C5의 weak-context-empty 조건도 문서에 보존되어 있다. 모든 script context 해제마다 무조건 해당 remote가 reset된다고 일반화하지 않는다. [ElectronRenderFrameObserver](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/renderer/electron_render_frame_observer.cc) L169–175는 renderer_client로의 별도 callback forwarding이다. 이를 IPCRenderFrame override의 실제 호출자로 오인하지 않은 점도 타당하다. 두 override의 존재로 upstream notify 순서를 만들어내지 않는다.

api.mojom L42–46의 ordering 주석은 ElectronFrame 인터페이스 앞에 붙어 있다. 별도 ElectronApiIPC.Invoke의 document teardown/disconnect/rearm 큐 보장으로 이전할 근거가 아니다. 관련 주석 하나로 M1을 닫지 않은 판단을 수락한다.

[patch manifest](https://raw.githubusercontent.com/electron/electron/v45.1.0/patches/chromium/.patches) L28의 [frame_host_manager.patch](https://raw.githubusercontent.com/electron/electron/v45.1.0/patches/chromium/frame_host_manager.patch) L10–30는 pending site-instance hook이다. 이 읽기는 associated endpoint queue fence나 전체 Chromium patch audit가 아니다.

## C6/M1과 획득 종료의 판정

미충족 **M1**은 하나의 native ordering/귀속 연결이다. 과거 context의 remote reset 및 문서 교체 후에도 이미 전송된 모든 과거 invoke가 원 문서에 귀속되거나 새 문서 handler의 수락 전에 거부됨을 입증해야 한다. context release, receiver disconnect, 이미 enqueued된 browser/JS 전달, delivery 시 RFH identity 및 trusted same-origin rearm의 순서를 함께 연결해야 한다.

02가 한 번 요청한 고정 URL은 다음과 같다. 이 리뷰는 다시 요청하지 않았다.

https://chromium.googlesource.com/chromium/src/+/refs/tags/156.0.8078.49/content/browser/renderer_host/render_frame_host_impl.cc

기존 원 반환에는 **Internal Error ()**와 다음 문구가 있다.

> URL https://chromium.googlesource.com/chromium/src/%2B/refs/tags/156.0.8078.49/content/browser/renderer_host/render_frame_host_impl.cc is not accessible via this tool.

원 진단과 handoff의 인용이 일치한다. HTTP status·account permission·ACL·승인 요구/검토 사유는 제공되지 않았다. 따라서 특정 도구를 통한 pinned-source 획득 불가로 기록하는 것이 맞고, 사용자 계정 권한 문제라고 진단하지 않는다. 이 실패만으로 Electron 결함이나 M1 자체의 불가능성을 입증하지도 않는다.

조건부 반례 설명은 조건부로 유지되어 있다. 과거 invoke가 rearm 이후 현재처럼 관측되는 identity로 전달될 수 있다면 arrival-time lease는 오귀속할 수 있지만, 이 interleaving은 재현되지도 배제되지도 않았다. 그러므로 D1 PASS와 반례 FAIL 모두 근거가 없다. RFH가 반드시 문서마다 교체되거나 반드시 재사용된다는 가정도 하지 않는다.

정확한 missing link와 읽지 못한 version-pinned source를 명시하는 기존 종료 조건을 충족했다. M1이 기술적으로 해결된 것은 아니다. 해당 파일 하나를 나중에 확보하는 것만으로 증거 사슬이 자동 완성되는 것도 아니다. 관련 endpoint/queue/문서 수명과 Electron patch 적용 경계를 실제로 연결하는 새 검증 가능한 고정 버전 근거가 있어야 한다.

**새 근거 없이 동일 조사를 반복하지 않는다.** 실패 URL 재조회, URL 변형·mirror·latest/main 대체, 다운로드·다른 runtime 우회, 일반 Mojo 설명 또는 가짜 ID 시험으로 공백을 메우지 않는다. 이번 검토가 자료 획득을 대신 반복하는 재배정이나 다른 메커니즘 탐색을 활성화하지 않는다.

## original raw bytes와 transport envelope의 독립 조건

[v8_util.cc](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/common/v8_util.cc) L63–76,146–164,183–206에서 Blink/V8 envelope 작성과 ValueSerializer/ValueDeserializer 사용을 확인했다. [SerializedValue](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/common/serialized_value.h) L13–27는 transport buffer의 기록된 size까지만 노출한다. 이는 V8 transport envelope의 길이/용량 경계이고 application request의 원 JSON byteLength와 같다는 뜻이 아니다.

[converter](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/common/gin_converters/serialized_value_converter.cc) L9–19와 [header](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/common/gin_converters/serialized_value_converter.h) L11–17을 대조했다. handler의 ConvertToV8는 DeserializeV8Value를 거치는 실제 역직렬화다. renderer의 원 Uint8Array 객체를 main이 동일 identity/backing store로 직접 받는다는 증거가 아니다.

V8의 고정 revision에 대한 typed-array subview/byteOffset/shared backing/ownership 구현은 이 자료에 없다. byte-for-byte view 보존, zero-copy, 같은 backing-store 소유권 또는 concurrent mutation 안전성을 확인했다고 주장하지 않은 handoff의 한계가 타당하다. 이 조건은 D1과 별개로 미적격이다.

향후 bridge의 요구는 original encoded Uint8Array를 argument로 전달하고, 수신 타입·정확 view 경계·제한 크기를 확인하며 의도한 request bytes만 immutable owned snapshot으로 유지한 채 기존 raw preflight에 넘기는 것이다. 이는 구현·시험 완료 관측이 아니다. structured-clone object를 stringify하거나 transport buffer 전체 길이를 request 길이로 사용하면 원 중복키/encoding/byte-limit 근거를 대신할 수 없다.

## 처분과 다음 단계

필수 문서 수정은 없다. C1/C2/C5와 invoke/serializer의 제한된 양성 관측 및 M1을 남기는 terminal 처분을 수락한다. D1 UNKNOWN, sender connection NOT_READY, sender/admission/domain pending, dispatchAllowed=false를 유지한다. 기존 captured-lease inactive-first revoke/late-completion suppression 요구도 그대로다.

B authenticated startup/private context, verified renderer assets/resolver/MIME/CSP/adapter, exact build/dependency/lock qualification 잔여는 별도이며 이번 delta로 닫히지 않는다. 현재 연결 source 활성화는 0이다. MessagePort 또는 window-per-generation 정책의 자동 채택도 없다. PM은 이 terminal evidence 한정 결과를 채택할 수 있으며, 새 version-pinned 근거가 생기기 전 같은 조사 재개를 반복하지 않는다. 새 증거 제출이나 정책 변경이 필요하면 그 delta만 별도 좁은 검토 범위로 정해야 한다.

## 실제 변경·검증 기록

- own NEW 보고서와 동명 handoff 두 파일만 작성. 제품/source/package/config/shared4 및 다른 역할 파일 변경 0.
- 실제 읽기: named local inputs/metadata, 02의 위 단일 turn 및 해당 turn의 기존 source 출력 네 개. 새 network/source 획득 요청 0.
- read_thread 첫 요청은 maxOutputCharsPerItem=24000이 도구 한도20000을 초과해 인자 검증에서 거부되었다. 한도에 맞춰 수정한 조회는 성공했다. 제품 권한/승인 차단이 아니며 source 획득 재시도도 아니다.
- 시험: 전부 **NOT_RUN**. source/typecheck/build/native/browser/runtime/DB/HTTP 실행·설치·ACL·삭제·Git/push 0. 과거 성공 시험의 반복 검증 0.
- E7/DBclosureUNKNOWN/actual02NOT_AUTHORIZED/Phase3BLOCKED 및 과거 UNKNOWN/실패/소진 grant 보존. 전송 오류/설정 감사 재개 0.
- 최종 pair whole-read/strict UTF-8/전체 조상 non-reparse/bytes/SHA256을 확인해 제출하며 각 파일의 최종 hash는 PM 메시지에 기록한다. 최종 PM 채택·source 착수·runtime qualification은 이 문서 작성 시 미확인이다.
