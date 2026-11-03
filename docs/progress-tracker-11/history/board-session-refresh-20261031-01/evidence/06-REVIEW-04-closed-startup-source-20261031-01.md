# FRONTEND-OCR-001 /04 closed-startup — Reviewer08 source/result review

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM01a06f36-8c18-7e01-8783-34f726415b9b.
상/requested gpt-6.1-sol/high; actual unverified. Branch/commit null/null.

**ACCEPTED_04_CLOSED_STARTUP_SOURCE_AND_RECORDED_RESULTS_ONLY / 필수 finding0.**

수락 범위는 고정04 소스9파일의 M 진입·codec·등록/해제 연결과 저장된 native-double 시험53 PASS 및 frontend typecheck exit0이다. 03 producer 전체, 실제 verifier·native factory/Win32 peer·ABI/build/load·B finalizer/root-last·실제 M exit/설치 자격은 수락하지 않는다. 전체 B/A/M 경로는 PARTIAL이다.

## 입력과 정확 핀

04 handoff/report를 전체 읽고 strict UTF-8·조상 non-reparse·hash를 확인했다.

| 입력(.orchestration/ 기준) | bytes / SHA256 |
| --- | --- |
| handoffs/FRONTEND-OCR-001-04-closed-startup-source-20261031-01.md | 3593 / 2230909a7421c9d07a6205702cc313605ea2ba534757ac7738bd974aa9681850 |
| reports/FRONTEND-OCR-001-04-closed-startup-source-20261031-01.md | 9792 / e99b9b545b80628fd32eb70f01f113ec7c6c062de71d58c6c80bcf6931d1069d |

아래9파일만 소스 전체를 읽었다. 현재 bytes/SHA256은 저장된 실행 전·후 핀과 모두 일치한다. Report 표의 SHA256은8파일이 일치하며, desktop/preload/control-request-bridge.ts 한 행에는 ...49fcff575...의65자리 오타가 있다. 해당 파일의 실제 Get-FileHash·before/after 기록·아래 reviewer 표는 모두 ...49fcf575...의 같은64자리 값이다. 원보고는 변경하지 않았으며 아래 표와 한정 수락 판정도 유지한다. 이번 정정은 “report와 전부 일치” 서술에 이 예외를 반영한 것으로, 수정 전 리뷰 SHA256 4570cd52874ecdb5ee1d1dcc249b5a855388057a036073347f9d9941618ccb21은 PM 접수의 역사 pin이다. 소스·증거 경로의 조상 non-reparse를 확인했다. Live AGENTS는 38308/c8c5e9e9ef27f19090c6e206dbcc14eaf7e0d73f111f5af30b2cb0b219c3f739로 이전 확인값과 같다.

| File | bytes | SHA256 |
| --- | ---: | --- |
| desktop/package.json | 593 | b19ab98b7277f01c1ac515580515e8172782d31eef2baa21be0e776101b088c4 |
| desktop/package-lock.json | 213 | ec828c66f4308024f187281a714f58bfa6a884b3f1a890842fdf767fa1924a01 |
| desktop/tsconfig.json | 354 | 98a1d80896ba3d45bc40fccdcd12fdebe095a4ac89fc76651559116fb2e3c108 |
| desktop/scripts/build.mjs | 2468 | 575a2e22ec73cc5aba6b74c1d1ee7b0aaa281d379d54be6edfef3f4be388327b |
| desktop/main/index.ts | 8041 | 0ac964b4a75330740b628260afa48ce6c5430b91eba44a06a000b693dfef4fa2 |
| desktop/main/control-request-boundary.ts | 6567 | 57de90da2dcddaa96f0004ecd11265d0dd0c58cfe5df2ab97197962c52fd918a |
| desktop/preload/index.ts | 227 | 68823b9696d1f8d7e13ee8acab4d1286627c8937cb4e92fc3308198c65178eaf |
| desktop/preload/control-request-bridge.ts | 222 | 370b9f526d98da643f98ec737fe227b11449fcf575ec9b116208378736882b61 |
| frontend/tests/desktop-sender-binding.test.ts | 13501 | 104e724f99d381e97aa5fdf5ab3ebb4b216e00da4413f065287ef0689e3a2ce3 |

input-before.json의 test 초안13234/2613eab376f49cc415fcaf12e073cacb2113014d7f3bc1567fc3b15154cc62be는 최종 실행본이 아니다. 별도 test-before-execution.json의13501/104e724f…를 실행 입력으로 사용하면 input-after·현재 test와 정확히 일치한다. 나머지8파일은 일반 before/after/current가 일치한다. 보호15파일의 before/after 메타데이터도 전부 일치한다. 이15파일의 현재 소스를 재독하거나 03 변경 중 소스를 검사한 것은 아니다. comparison.json의24개 true를 원 배열과 대조했으며 초안→실행전 교체를 숨기지 않는다.

## 소스 판단

**Production 진입.** package main은 dist/main/index.cjs이고 실제 Electron browser 진입이 productionMain을 부른다. 설정된 public policy, win32/browser/runtime version, 고정 __filename, execArgv/NODE_OPTIONS/ELECTRON_RUN_AS_NODE 제한을 확인한 뒤 고정 dist/native/qa_b_startup_peer.node만 load한다. native export는 openBStartupDelivery 단일 함수여야 한다. 정책의 truthy 필드 검사는 public gate이며 실제 installed V/서명/peer 인증의 대체가 아니다. productionMain→시험에서 import한 동일 runClosedStartup body의 호출 연결이 존재한다. productionMain의 실제 Electron load/실행은 NOT_RUN이다.

**Native API와 context.** 정확4 CLI token만 locator로 소비하며 canonical positive u64 handle 및 고정 pipe namespace를 검사한다. API v1 factory 호출에 M-local5s를 전달하고 native delivery를 module-level Set에 강하게 보유한 뒤 loss listener를 설치한다. 독립 static B image expectation과 native server 관측을 비교하고, 실제 prefixed frame을 codec에 넣어 native self PID/FILETIME과 대조한다. 동적 root/epoch/component/registration 값은 인증된 B의 주장이다. 같은 frame을 재hash한 독립 기대값이라고 주장하지 않는다. 실제 image/main/addon·owned-spawn/pipe 결합은 native factory가 이행할 미검증 계약이다.

**ACK와 수명.** read/ACK stage는 loss와 race하며 stage 시작 전·완료 후 active/lost를 확인한다. ACK 뒤 타이머를 닫고 loss를 기다리므로 ACK만으로 pipe를 닫거나 app.exit를 요청하지 않는다. revoke는 native inactive 처리 후 binding revoke/loss settlement를 연결한다. cleanup은 closeAndDrain(10000)과 로컬10s ceiling을 race하고 DRAINED에서만 종료 요청으로 진행한다. UNKNOWN/timeout/rejection에는 delivery의 강참조를 남기고 exit/reconnect/relaunch하지 않는다. 반환 EXIT_REQUESTED는 실제 M exit/owned descendant 종료가 아니다. B의 파일·root·self 보호 해제 증거와 구분한다.

**예외와 지연 callback.** delivery 취득 후 listener/facts/read/codec/ACK 오류는 catch 후 revoke/drain 경로로 간다. revoke throw는 revocationFailed를 남겨 DRAINED여도 UNKNOWN이고, drain throw/reject도 UNKNOWN이다. 지연 read/ACK는 lost 검사와 race 때문에 재등록/성공으로 복구하지 않는다. UNKNOWN은 정상 반환이므로 productionMain의 outer catch에서 exit로 변환되지 않는다. 이 예외 분기들은 소스로 확인했으며 각각이 별도 시험됐다고 주장하지 않는다.

Factory reject에는 아직04 delivery가 없으므로 rejected exit를 요청한다. 이는 addon-coordination.json에 명시한 **reject는 work 시작 전 또는 positive partial drain 후에만 가능**하다는03 계약에 의존한다. Partial UNKNOWN은 inactive delivery+native 강참조 또는 pending Promise+native 참조 유지이며 reject로 바꾸면 안 된다. Pending factory는04 Set에 들어오기 전이므로 그 참조 보존은 native 책임이다. 보고된 계약에는 현재04와의 불일치 finding이 없지만 실제03 구현의 이행을 독립 검증한 것은 아니다.

**Codec.** 길이 prefix와 실제 Uint8Array view 범위를 먼저 확인하고 context total65536/body65532·depth12, fatal UTF-8/BOM, decoded duplicate key, trailing/복수 frame, 정확18 context keys/2 process keys를 검사한다. canonical u63 string과 FILETIME bits를 보존하고 닫힌 M/NOT_STARTED/UNAVAILABLE profile만 받는다. 서비스/TLS/capability/asset 필드는 허용하지 않는다. ACK는 정확8keys와1024 total bound이고 immutable binding은 dispatchAllowed:false다. 실제 전송에서 뒤늦게 도착하는 추가 frame/loss 검출은 native transport 계약이지 이 parser 시험만으로 입증된 사실이 아니다.

**Build와 dependency.** CommonJS emit 후 main/index.js를 index.cjs로 바꾸고 상대 helper control-request-boundary.js는 남기므로 require 연결이 성립한다. helper도 M closure로03에 전달된 기록이 있다. Preload는 이 windowless profile에서 미사용 forbidden-entry guard이며 renderer 기능 완료로 수락하지 않는다. build script는 policy gate/native input 존재/기존 sibling TypeScript5.9.3 version을 확인하고 emit/copy하며 download/native-build fallback이 없다. native 파일 존재와 compiler version 비교만으로 해당 artifact가 qualified됐다고 볼 수는 없다. 실제 build/산출물/catalog/keeper 보호는 미검증이다.

빈 npm v3 lock은 package의 실제 zero-dependency closure와 일치한다. Electron45.2.1은 외부 B verified installed-current runtime target이고 이 npm lock이 executable/headers/ABI/compiler를 고정한다는 주장은 없다. public npm integrity도 native binary pin이 아니다. 이 경계를 유지하므로 외부 runtime 미설치만으로04 소스 제출을 거부하지 않는다.

## 저장된 실제 시험 결과와 한계

Evidence root: C:/Dev/qa-visual-automation/.orchestration/reports/FRONTEND-OCR-001-04-closed-startup-source-20261031-01/.

| 기록 | bytes / SHA256 |
| --- | --- |
| test-attempt-1.json | 900 / e2247568e3b6d652f5b16da69d826438d2b7d99f491df7391cb2300b18af365b |
| typecheck-attempt-1.json | 438 / 653fb984059291a00f982cef8b72bf7157f4ca3f04c1003c09aade2e4783f755 |
| test-before-execution.json | 285 / e58a52cffaba0dc55c87fac893aed43ab0aca7b2c907d295023cca3d0cba5075 |
| input-before.json | 4595 / 3d011c0e1d0f575b262b1c24c1be64dc848f325a2f4e3f599399237e98c57612 |
| input-after.json | 4595 / 9d8af6b95eaa195cf3dd3ae240706a85c4f63b2815ef353298112c8445718bd2 |
| comparison.json | 1995 / 65a4258b3b03161b2ccea93332857ea981646c545a6fe7d22a4115cdb4f8aef5 |
| addon-coordination.json | 1994 / a4f6b5186b9ed9f7fc8c62b005b418cc2f483c32ed025bdf04bb5eb9d17be641 |
| dependency-evidence.json | 1073 / 3feebda967718a9aac08bda50df82ee8dbb895dbbc1868e3f7bc00f939a69e37 |

기록된 cwd는 C:/Dev/qa-visual-automation/frontend다. 두 결과 모두04가 실행한 기록을 검토했으며 reviewer는 재실행하지 않았다.

| 정확 command | UTC 2026-10-31 start → end | 원 결과 |
| --- | --- | --- |
| npm.cmd test -- tests/desktop-sender-binding.test.ts | 02:07:49.8582396Z → 02:07:52.3700555Z | chunk980675 / Vitest5.0.1 / 1file・53 passed / duration1.12s / outer exit0 |
| npm.cmd run typecheck -- --incremental false | 02:08:02.1608058Z → 02:08:05.3184627Z | chunk8fce00 / tsc --noEmit --incremental false / exit0 |

두 저장 결과는 exit0와 완전한 짧은 stdout을 가지며 session_id가 없다. 기록된 시각은 순차·비중첩이다. QA_API_BASE_URL=empty, NODE_OPTIONS는 inherited-private+approved trace-r1로 표시되며 인증값을 출력하지 않았다. Sanitized trace에는 SYSTEM32_CMD/NET_USE_TOKEN_PRESENT spawn-attempt가 있다. 이를 native IPC 실행이나 모든 OS/network effect 부재의 증거로 바꾸지 않는다. 과거 실패·EPERM/권한 해소의 새 증거도 아니다.

53사례는 실제 runClosedStartup/codec/guard를 import한다. 유효 context→정확 ACK→retained→loss→drain 완료 뒤 exit-request를 실제 body로 검증하고, peer/self/profile/path 불일치, native factory reject, late read/ACK, UNKNOWN 및 local deadline, immutable binding, frame bounds/view/keys/u63/duplicate UTF-8/BOM/depth/handle/override/preload 금지를 다룬다. Fake helper 자체만 호출한 시험이 아니다. Native doubling이므로 실제 pipe/handle/inactive ordering/IO drain·factory partial cleanup·B keeper 보호나 positive OS exit를 입증하지 못한다.

수락하는 typecheck 결과는 기록된 **frontend command의 exit0**다. Desktop 전용 tsconfig typecheck/build/productionMain/unused preload entry 실행이나 emitted package 자격을 추가 PASS로 만들지 않는다. 03 actual V/test crypto/native ABI/compile/load/설치/real exit는 unresolved 또는 NOT_RUN이며02 fresh-seed 설계는 이번 입력이 아니다.

## 수행·처분·다음 owner

변경은 이 own NEW handoff 한 파일뿐이다. 제품/shared/04·03 source/config 수정0, reviewer 재시험/import/build/native/DB/앱 실행/설치/ACL/삭제0, reviewer 실행시험 **NOT_RUN**. 초기 증거 위치 목록 검색은 무관한 과거 tmp 경로의 읽기 거부로 exit1이었으며 해당 경로 재접근·권한변경·우회는 하지 않았다. 필요한 named04 증거는 모두 읽었다. 이후 읽기는 고정9소스와 지정 증거에 한정했다.

필수 finding은 없다. PM은04 소스와 저장된 한정 결과를 채택할 수 있다. 기존03 담당의 producer/native 구현·실제 verifier/dependency·B finalizer/root-last와 cross-owner API 계약의 독립 검토/관련 검증은 계속 필요하다. 진행 중03 작업을 중단·중복하거나04 시험을 이유 없이 반복할 근거는 없다. 전체 startup/build/native/제품 완료 판정을 보류하고 Phase3 BLOCKED/E7 UNKNOWN/D1 terminal/actual02 NOT_AUTHORIZED/과거 UNKNOWN·소진 기록을 보존한다. 전달·PM 채택·실제 후속 착수·완료는 구분한다.
