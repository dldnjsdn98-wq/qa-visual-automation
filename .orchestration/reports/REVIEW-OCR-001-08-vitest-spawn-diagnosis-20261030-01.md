# Vitest spawn EPERM — 진단·실행 경계 독립 확인

2026-10-30. **ACCEPTED_BOUNDED_STATIC_DIAGNOSIS_ONLY**. 새 프로젝트 수정 요구0, 근본 enforcer UNKNOWN, 행동 NOT_RUN. 기존08/상/requested gpt-6.1-sol/high/actual unverified. root/cwd C:/Dev/qa-visual-automation, live AGENTS29346/4ef46366… 유지. 실행 허가·차단 해소·원인 확정 판정이 아니다.

04 handoff6390/SHA2565c817927a1fb3175b78bf2f276d50917fab7b2276d9ea04d0a2a0990e16b57ce를 전체 읽었다. 실제 manifest는 .orchestration/reports/FRONTEND-OCR-001-04-vitest-spawn-diagnosis-20261030-01/pins.json2429/SHA2566aa0c17da08d3b136b0e9db282a547f2fa88406ded48c6e9c08960d25dd15f8e다. 없는 evidence-pins 이름을 재조회하지 않았고 기존 notfound를 권한 거부로 분류하지 않는다. manifest13개 파일의 현재 bytes/hash 전부 MATCH다.

## 확인된 사실과 미확정 원인

- 저장 c37ff3(exit1) stack의 node:child_process exec→optimizeSafeRealPathSync2438→windowsSafeRealPathSync2424→getRealPath28972를 실제 설치 Vite8.3.0 chunk와 대조했다. 18행은 node:child_process의 exec import이고2438행은 `exec("net use", { windowsHide: true }, callback)`이다. 비동기 error callback의 무시는 동기 spawn throw를 잡지 않는다. config externalize-deps의 bare-import resolution이 이 helper로 이어지는 해석은 원문과 정합한다. test assertion이나 이미지 decode 단계 실패가 아니다.
- 실제 bundled config 경로의 Rolldown1.2.10 #build133은 결과 unwrap 지점이다. 이 stack은 esbuild.exe 실패 증거가 아니다. 다른 곳에 esbuild가 전혀 없다는 주장도 하지 않는다.
- shim→Vitest junction5.0.1→peer Vite junction8.3.0/Rolldown1.2.10은 저장 stack과 일치한다. npm lock의5.0.0/8.2.2/1.2.7 및 top-level Vite8.2.2는 별개 경로다. 버전 혼재는 재현성 차이이며 EPERM 인과는 입증되지 않았다.
- 정확 실패 자식의 shell exe/full args/환경·당시 ComSpec은 저장되지 않았다. 현재 ComSpec이나 현재 approval never/fullaccess는 당시 값·거부 주체·해소 증거가 아니다. 도구·OS process 정책/보안 제품/실행 파일 권한 등은 가설이며 어느 하나로 특정하지 않는다. 제품 auto-review 실행·rejection 원문도 해당 receipt에 없다. 원04 실행과 receipt의 기존 독립 대조는 재사용했고 이번 재현 실행은0이다.

핵심 source pin: Vite chunk1369132/2d7a6a7a48f06baada8f6ceec415505c2426aa308fd23b8ace5da443bc7a9673, 저장 실패3619/434447ef6030484730bc04f37ac0fd8a5d71461c6ca17c51ce1bb1c58d6322fa. config265/bf3d742a…·shim974/724bda78…·lock98458/052ff56e…도 manifest와 일치한다. 제품31601/852687d0…·image test8229/69d332bd…·preview test6951/3b695d89…는 보존됐다.

## 다음 조치 하나 — 이 정확 동작의 권한 처분 요청

**PM이 아래 한 명령과 부수 효과에 대해 실제 적용 가능한 실행 승인/정책 경로의 명시적 처분을 확보하는 것**을 권고한다. 새로운 권한 context가 실제 허용됐다는 근거가 없는 동안에는 실행하지 않는다. 단순 사용자 오류 해결 요청·일반 자율 정책·현재 sandbox 표시·남은 숫자 슬롯을 허용 완료로 취급하지 않는다. 이 검토에서 요청을 발행하거나 새 context를 생성하지 않았다.

검토할 실행 대상은 cwd C:/Dev/qa-visual-automation/frontend, PowerShell 명령 프로세스의 QA_API_BASE_URL='' 후 **npm.cmd test -- tests/image-recovery.test.tsx**, 새 정확 활성화가 있는 경우에만1회다. project/config/runtime/pool 변경 없이 현재 pinned 입력을 사용한다. 명령·부수 효과가 허용됐다는 처분을 확보할 수 없으면 행동 NOT_RUN으로 보존하고 해당 제한만 보고한다. 포괄 host 조사나 별도 net use/spawn probe를 먼저 요구하지 않는다.

권한 처분에는 최소 다음 실제 효과가 드러나야 한다:

- dependency가 shell을 통해 **net use 인자 없는 연결 열람**을 시도한다. 연결/드라이브명 등이 관측될 수 있으며 mapping 생성·삭제 명령은 아니다. 실제 실패 당시 어느 executable까지 시작됐는지는 미확정이다. 진단 출력에 연결 목록을 수집·공개할 필요는 없다.
- 단일 선택 시험을 위한 npm/Node/Vitest/Rolldown의 정상 child/worker lifecycle 및 project-local cache·임시 config 효과가 있다. 정확 worker 수와 실제 cache 생성은 이번에 관측하지 않았다. API/fetch mock은 프로젝트 HTTP 경로를 차단하지만 tool/dependency의 모든 OS 효과를 sandbox로 막는 장치는 아니다.
- Vite source37482–37502는 config bundle을 통상 frontend/node_modules/.vite-temp/vitest.config.mts.timestamp-*.mjs에 쓰고 load 후 **자체 unlink**한다. 소스에는 권한 상황에 따른 config 옆 임시파일 fallback도 있다. 따라서 ‘순수 읽기 실행’ 또는 ‘파일 삭제0’으로 승인 요청하면 부정확하다. 생성된 임시 config의 lifecycle을 정확 범위로 처분하고 기존 사용자·소스·증거 파일 삭제와 혼동하지 않는다. 이 부수 효과도 아직 실행 허가하지 않았다.

새 exact authority가 실제 확보된 뒤에만 PM이 동일 명령의 구체 입력/UTC 시작·종료/raw output/exit/session/실행 전후 핀을 지정할 수 있다. 충분한 PASS 또는 거부에서 중단하고, 종료 미확인에 중첩하지 않으며 재거부 시 반복·권한 확대·대체 runtime을 쓰지 않는다. 기존 실패·소진 기록은 reset하지 않는다. 이 단계는 원인 확정 실험이나 여러 조치 병렬 시행 제안이 아니다.

## 수정·실행하지 않은 범위

현재 근거로 정당화되는 정적 제품 수정은 없다. config loader/preserveSymlinks/pool/runtime 변경, defineConfig 제거, node_modules patch, 오류 삼키기, 재설치를 거부 call 회피 목적으로 제안하지 않는다. lock/install 정리는 별도 재현성 선택이며 지금의 EPERM 해결이라고 부를 수 없다.

Reviewer는 named source/package/lock/junction metadata/저장 raw/read/hash와 own NEW MD만 작성했다. 새 runtime/import/test/build/net use/probe/admin/ACL/설치/삭제0, 제품·설정·shared/history 수정0. 05 구현·완료 UI/mapping 재개0, 광범위 host/환경 조사0, 새 helper/chat0. Phase3/actual02 미승인/역사 UNKNOWN·소진 권한 유지.

Next PM01a06f36-8c18-7e01-8783-34f726415b9b가 위 구체 권한 처분 여부만 결정한다. 진단 수락·승인 요청·승인 완료·실제 실행·행동 PASS를 분리한다. 후속 실행은 여전히 **NOT_ACTIVATED**다.
