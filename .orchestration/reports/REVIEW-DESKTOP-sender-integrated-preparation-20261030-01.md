# Desktop sender 통합 준비 — 독립 Reviewer08 최종 검토

- 날짜: 2026-10-30 Asia/Seoul.
- 역할/원본: Reviewer08 / 01a06d9e-1f60-74e0-b8f2-c5af626c0f32.
- 제출 대상: PM / 01a06f36-8c18-7e01-8783-34f726415b9b.
- Root: C:/Dev/qa-visual-automation.
- 요청 모델: gpt-6.1-sol/high. 실제 적용 모델: unverified. 모델 변경·재시작 없음.
- Branch/commit: null/null. Git 조회·변경 없음.
- 판정: **ACCEPTED_PREPARATION_ONLY / 연결 구현 NOT_READY / 준비 문서 필수 수정 0건**.

## 수락 범위와 한계

02의 버전별 API 증거 한계와 04의 별도 Desktop package/startup/handler/bridge 계획은 함께 읽었을 때 정합하다. 준비 자료가 구현 완료나 실행 자격을 주장하지 않고, D1과 별도 입력 생산자 공백을 남겨 두는 처분을 수락한다. 제품 소스가 제출된 검토가 아니므로 소스 수락이나 소스 결함 0건을 뜻하지 않는다. 아래 조건은 구현 준비의 잔여 조건이며 이번 준비 문서에 대한 수정 요구로 바꾸지 않는다.

Electron 45.1.0은 날짜가 붙은 증거 검토 후보일 뿐이다. 설치·의존성 채택·현재 최신 stable 여부·보안/ABI/runtime 적격성을 이번 리뷰가 확정하지 않는다. 현재 근거 부족은 Electron 취약점, 전역적 구현 불가능, 실제 실행 실패 또는 사용자 승인 차단의 판정이 아니다.

기존 request-ID 83 PASS / 238 NOT_RUN / typecheck PASS는 완료된 별도 검토의 기록을 재사용했다. 재실행·원 결과 재감사하지 않았다. E7, DB closure UNKNOWN, actual02 NOT_AUTHORIZED, Phase3 BLOCKED와 과거 실패·소진 grant는 그대로 남는다. 이 준비 검토를 전역 Phase3 조건으로 확대하지 않는다.

## 고정 입력과 읽기 이력

02 최종 handoff와 04 최종 pair는 이 검토에서 이미 whole-read했고, 최종 작성 직전 크기/해시가 같은 것을 확인했다. PM 요청에는 interim intake가 추가되어 최초 입력과 달라졌으므로 변경된 PM 요청만 다시 whole-read했다. 완료한 source/API 읽기와 시험을 반복하지 않았다.

| 입력 — root 기준 | bytes | SHA256 |
| --- | ---: | --- |
| .orchestration/handoffs/PM-desktop-sender-integrated-review-20261030-01.md — 최종 intake 포함 | 4268 | e14843caba6dc9d6e35ffe55eb7bc8a55b563566b0ac1752fd312a286bc012cc |
| .orchestration/handoffs/ARCH-OCR-001-02-electron-sender-feasibility-20261030-01.md | 16126 | 6270dc474c53d2524592801884201ffc1f8c3c508c9afe8d04586f1da87a8fdb |
| .orchestration/reports/FRONTEND-OCR-001-04-desktop-sender-preparation-20261030-01.md | 13787 | 2abcdd59a6fbecb93166f970486da42f172d8a07365ed7241d91a24093327dd2 |
| .orchestration/handoffs/FRONTEND-OCR-001-04-desktop-sender-preparation-20261030-01.md | 4237 | 245083abcc7ef68c0d865288b338f775fe1a4e9e5ecd3452718811328561c2ff |

검토 초기에 읽은 PM 요청은 3676 bytes / e1041e3a08acf14b854b372d658f13f31aec1d8568560e7a0f646400a01d878d였다. 현재 intake를 최초 입력과 혼동하지 않는다. 보조 입력은 이미 읽은 02 desktop-sender-boundary handoff(11202 bytes / e1621df9a0b98c1576d0c60682bb276e9e389d423042e3f19b34b744b5176795), live AGENTS의 당시 읽기(35926 bytes / 01209977bbbaa5bf2ad4e9b0f1890695b9d1e384e593be996aa46fe5794ae0a4), 08 역할 지침, frontend/next.config.ts, frontend/Dockerfile, frontend/app/page.tsx, frontend/components/common.tsx의 관련 부분이다. 이 AGENTS pin은 당시 입력 기록이며 이후 live 파일이 불변이라는 주장이 아니다.

## D1 — 충족되지 않은 문서별 전달 귀속

D1은 privileged 최초 등록과 이후 매 전달이 발생 문서의 incarnation에 결합되어, navigation/teardown/re-registration/rearm 경합 중 이전 문서의 큐 전달이 새 same-origin 문서에 귀속되지 않는다는 보장이다. same-origin은 same-document의 증거가 아니다.

이미 캡처한 원래 lease에 대해서는 inactive를 동기적으로 먼저 표시한 뒤 listener 제거/port close/비동기 cleanup을 하고, preflight 및 publication 직전에 같은 captured lease를 다시 검사하는 계획이 타당하다. navigation, destruction, renderer loss, slot 교체에서 revoke하고, 실패·취소된 navigation도 trusted rearm 전까지 거부 상태로 두며, 응답을 현재 문서에 임의 재지정하지 않는 조건을 유지한다.

이 revoke 계획만으로 rearm이 끝난 뒤 처음 도착한 이전 문서 호출의 provenance를 식별할 수는 없다. current URL, webContents/frame identity, frameToken 관측, main 로컬 counter, renderer가 제출한 ID 또는 시험용 가짜 document ID를 D1 자격 증명으로 승격할 근거는 없다. 반대로 특정 RFH/receiver가 문서 수명과 결합될 가능성이 없다고 단정하지도 않는다. 그 수명과 native queued delivery 경로를 잇는 증거가 아직 없다.

이 검토에서 이미 읽은 공식 v45.1.0 자료의 범위는 다음과 같다. 아래는 source/API 읽기이며 binary probe 결과가 아니다.

| 공식 자료 | 확인한 한계 |
| --- | --- |
| [IpcMainInvokeEvent](https://raw.githubusercontent.com/electron/electron/v45.1.0/docs/api/structures/ipc-main-invoke-event.md) | sender/process/frame 관측과 navigation/destruction 후 nullable senderFrame 설명만으로 전체 D1이 입증되지 않는다. |
| [WebFrameMain](https://raw.githubusercontent.com/electron/electron/v45.1.0/docs/api/web-frame-main.md) | frame-scoped ipc와 처리 순서는 문서 incarnation 및 rearm 간 큐 귀속의 완전한 증명이 아니다. |
| [MessagePortMain](https://raw.githubusercontent.com/electron/electron/v45.1.0/docs/api/message-port-main.md) | start/queue/close와 data/ports만으로 최초 authenticated 문서 handoff와 매 전달의 originating document 보장이 확정되지 않는다. |
| [electron_api_ipc_event.cc](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/browser/api/electron_api_ipc_event.cc) | RFH global ID/frame-tree ID 저장 및 FromID 기반 senderFrame 해석 경로를 확인했지만 문서 교체·rearm 전체를 닫지 못했다. |
| [electron_api_ipc_handler_impl.cc](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/browser/electron_api_ipc_handler_impl.cc) | receiver bind, RFH ID 보관, connection/WebContents 수명 및 event 생성 경로만으로 document replacement의 receiver reset과 대기 전달 차단까지 연결되지 않는다. |
| [electron_api_web_frame_main.cc](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/browser/api/electron_api_web_frame_main.cc) | navigation을 가로지르는 frame-tree map과 RFH token map의 구분은 관측했으나 RFH와 문서 수명의 모든 필요 관계를 입증한 것은 아니다. |
| [electron_api_ipc_dispatch.cc](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/browser/api/electron_api_ipc_dispatch.cc) | CollectFrameTargets의 frame-tree-node/mid-swap 처리 관측은 D1을 대체하지 않는다. |
| [WebContents navigation events](https://raw.githubusercontent.com/electron/electron/v45.1.0/docs/api/web-contents.md) | isSameDocument/isMainFrame/frame 등 navigation 관측과 이벤트 적용 범위가 native queue/document fence의 원자성을 보장한다고 추론하지 않는다. |

## 04 startup/handler/bridge 계획과 아홉 경로

별도 private desktop package를 계획하고 04의 좁은 main/preload source 소유권을 명시한 것은 정합하다. 초기 읽기에서 desktop/은 없었으며 이번 리뷰는 아래 제품 파일을 생성하지 않았다. 아홉 경로는 앞으로의 claim이며 생산자 산출물이나 실제 등록의 증거가 아니다.

1. desktop/package.json
2. desktop/package-lock.json
3. desktop/tsconfig.json
4. desktop/scripts/build.mjs
5. desktop/main/index.ts
6. desktop/main/control-request-boundary.ts
7. desktop/preload/index.ts
8. desktop/preload/control-request-bridge.ts
9. frontend/tests/desktop-sender-binding.test.ts

계획의 실제 연결 경로는 qualified B launcher/private context → built package main → scheme/window/boundary 등록 → 검증 asset load → 고정 built preload → installed bridge/native delivery → 실제 main handler → privileged sender gate → 기존 raw preflight다. 각 화살표의 생산자와 실제 등록 call site가 필요하다.

main=dist/main/index.cjs와 preload=dist/preload/index.cjs는 계획된 고정 산출물이다. electron .은 M component의 entry이며 B startup authority를 만들지 않는다. trusted 입력 부재 시 거부해야 한다. 04의 main/preload 소유권은 B root/slot/release/private lifecycle 또는 bootstrap business/update 권한으로 확대되지 않는다.

frontend의 현재 output: standalone, standalone server.js 및 직접 HTTP API 사용은 verified immutable app://bundle renderer가 아니다. 현 Next renderer를 그대로 신뢰 asset으로 승격할 수 없다. exact esbuild pin과 새 desktop lock/build/runtime dependency qualification은 미완료이며 기존 TypeScript 5.9.3 baseline도 새 package 전체 자격을 대신하지 않는다.

## D1과 구분되는 잔여 producer 및 transport 조건

| 잔여 항목 | 현재 처분 |
| --- | --- |
| B authenticated private startup / qualified root·slot·release context | 정확한 생산자 owner/path/출력 미지정. 04 entry 계획으로 충족되지 않음. |
| Verified immutable renderer assets / resolver confinement / MIME·CSP / renderer IPC adapter | 생산자와 검증 산출물 미지정·미적격. 현재 standalone HTTP frontend를 대체 증거로 쓰지 않음. |
| Exact bundler/compiler/runtime dependencies 및 desktop lock/build scope | 전체 pin 및 qualification 미완료. 후보 버전이나 미래 경로 표만으로 충족되지 않음. |
| Production privileged transport의 original raw bytes | 선택된 bridge에서 실제 원래 Uint8Array encoded bytes와 bounded view/ownership을 보존한다는 계약 및 연결 증거 필요. |

기존 preflight의 duplicate-key 검사, byte limit 및 subarray 경계는 원래 encoded bytes를 전제로 한다. structured-clone object를 JSON.stringify한 후 원 입력의 중복키·byte size를 보존했다고 주장하면 안 된다. 어떤 transport를 선택해도 original bounded bytes 전달과 ownership 처리를 명시해야 한다. 이번 준비 리뷰는 transport를 대신 선택하지 않는다.

sender pending, admission 및 나머지 domain pending과 dispatchAllowed=false를 유지한다. app.status/update.status/navigation.initial/lifecycle.requestExit의 empty-shape 검사 통과를 실제 action 결과나 runtime authority로 승격하지 않는다.

## 현재 연결 가능한 유용한 subset과 다음 결정 하나

**현재 제출된 근거에서 수락할 수 있는 유용한 진짜 sender 연결 source subset은 없다.** 필요한 producer 및 D1 증거 없이 고립 matcher, 가짜 documentIdentity 기반 연결 또는 전부 거부하는 package shell을 추가하는 것은 요청된 실제 연결을 충족하지 않는다. 이것은 준비 자료의 가치가 없다는 뜻이나 별개 기능 개발을 전부 막는 전역 판정이 아니다.

**PM의 다음 정확한 내부 결정 하나:** 기존 02를 D1 privileged document-delivery binding 증거의 단일 producer로 명시하고, Electron 45.1.0 후보의 한 전달 메커니즘에 한정된 native 근거 제출을 요구한다. 제출은 최초 authenticated binding → document replacement에서 receiver/port의 teardown/reset 수명 → 이미 대기한 전달의 처리 → same-origin trusted rearm 이후 원 문서 귀속/차단까지 이어지는 정확한 versioned call site와 보장 경계를 연결해야 한다. API 목록 재조사나 URL/counter 기반 대체 증명은 이 산출물이 아니다.

이는 PM이 다음에 결정할 항목의 추천이며, 이번 리뷰가 02 재개·새 배정·native probe를 활성화한 것이 아니다. 새 검증 가능한 근거가 없으면 UNKNOWN/NOT_READY를 유지한다. window-per-generation 같은 정책 변경은 별도 명시적인 좁은 제안/검토가 필요하며 여기서 채택하지 않는다. D1 증거가 제출되더라도 B startup/verified assets/build-lock 잔여가 자동으로 해소되지는 않는다.

## 실행·변경 기록과 제출 경계

- 작성: 이 보고서와 동명 own handoff 두 신규 파일만. 제품/source/package/config/shared4 변경 0.
- 시험: NOT_RUN. reviewer source/type/native/browser/runtime/DB/HTTP 실행 0. 이전 PASS를 이번 실행으로 표시하지 않음.
- 설치·ACL·삭제·Git/push·새 task 생성·대기 기능 활성화 0. 과거 전송 오류/설정 감사·메시지 시험 재개 0.
- 최종화 중 metadata 명령에서 Split-Path의 parameter-set 오류가 한 번 발생했다. 해당 첫 출력의 ancestorsNonReparse=true는 검증 근거로 사용하지 않았다. Read-only 명령을 IO.Path.GetDirectoryName 및 Stop-on-error로 바로잡아 두 대상의 부재와 전체 조상 non-reparse를 확인했다. 권한 차단이나 제품 시험 실패가 아니다.
- 최종 pair는 strict UTF-8 whole-read, 전체 조상 non-reparse, bytes/SHA256을 확인해 PM에 제출한다. 파일 자체의 해시는 순환을 피하기 위해 제출 메시지에 기록한다.
- 이 문서 작성 시 PM 최종 채택은 미확인이다. 준비 자료 수락, 메시지 전달, PM 채택 및 실제 구현 착수/완료를 각각 구분한다.
