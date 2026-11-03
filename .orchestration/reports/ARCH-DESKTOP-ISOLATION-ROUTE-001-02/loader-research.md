# Sidecar B — attributed research result

Captured by Parent02 for this task. This is support evidence, not independent Reviewer08 acceptance. Requested gpt-6-astra/high; actual unverified. Completed 2026-10-02 before expiry; no file writes by sidecar. Parent owns final decision.

**Sidecar B 완료: 현재 정책 안에서 실행 가능한 no-link 경로는 입증되지 않았습니다.** 일반 계층 배치는 **UNKNOWN**이며, loader/PnP는 별도 정책 변경과 큰 호환성 검증 범위를 요구합니다. 부모의 **격리된 Windows 환경 + 명시적으로 제한된 fixture junction 예외를 사용자 결정안으로 제출**하는 방향보다 강한 대안을 이번 근거에서 찾지 못했습니다. 해당 방향도 채택·실행 가능 판정은 아닙니다.

난이도 high, 요청 `gpt-6-astra/high`, actual **unverified**. 파일 변경 없음, branch/commit **null/null**. 모든 실행 qualification·제품 테스트 **NOT_RUN**.

**실제로 읽은 공식 근거**

| URL / 제목 / 절 | 읽어서 확인한 범위 | 보장하지 않는 것 |
|---|---|---|
| [Node.js — Modules: `node:module` API](https://nodejs.org/api/module.html), `module.registerHooks`, “Synchronous customization hooks”, “Caveats of asynchronous customization hooks”, “Import maps” | 페이지 표시 버전 **v26.10.0**. 동기 hooks로 resolution/loading을 변경할 수 있음. 비동기 hooks는 `createRequire()` 및 일부 CJS 경로를 포괄하지 않음. 동기 hooks는 worker에 기본 상속되지 않으며 preload/`execArgv` 상속 조건이 있음. import-map 예제는 스스로 작은 부분집합 구현이라고 명시함. | 저장된 **Node24.19.0**에서의 정확한 API·동작, TypeScript/Next/Webpack resolver 포괄, 임의 자식 프로세스/native DLL 검색과 파일 접근 통제. v26 설명을 v24 qualification으로 사용하면 안 됨. |
| [Yarn — Plug’n’Play](https://yarnpkg.com/features/pnp), “How does it work?”, “Shared installs across disks”, “Perfect and correct hoisting”, “Peer dependencies”, “When migrating an existing project” | `.pnp.cjs` loader가 dependency tree와 package 위치를 전달함. 기본 접근은 cache 경로를 직접 참조함. peer dependency set별 인스턴스 구분을 설명함. 안전한 hoisting이 불가능하여 중복 인스턴스가 발생하는 일반적인 패턴 및 기존 프로젝트 migration 부담을 설명함. | 현재 pnpm 저장 그래프와 Yarn locator/peer identity의 정확한 동치, clone-only 저장소, 모든 도구/native 호환성, 현재 host Yarn availability. 일반 설명은 현재 그래프의 불가능성 증명이 아님. |

Node CommonJS/cache 상세 문서, Yarn unplug/native 문서, pnpm 공식 문서는 **이번에 읽지 않았습니다**. 아래 관련 검증 항목은 아키텍처 요구사항·보존된 프로젝트 근거에서 도출한 것이며 새 공식문서 보장으로 주장하지 않습니다.

접근 기록: Node/Yarn 본문은 실제 가져왔습니다. 추가 탭 생성에는 **“IAB visibility is not supported in a subagent thread”**가 반환되어 visibility 요청을 반복하지 않았고, 기존 탭으로 Yarn을 읽었습니다. 인증·권한 거부나 사이트 보안 경고는 관찰하지 않았습니다. 로컬 activation 본문의 한국어는 출력에서 깨졌으므로 정확한 작업 범위는 전달된 활성 지시와 읽을 수 있는 영문 근거를 함께 사용했습니다.

**세 가지 loader/배치 선택지**

| 선택지 | 구체적 요구 | 평가와 정책 차이 |
|---|---|---|
| 물리적 계층 배치/hoisting | 각 source instance를 한 곳에만 배치하고 모든 consumer의 실제 검색 순서에서 정확한 provider가 최초 선택되어야 함. 공유 provider의 공통 검색 위치와 서로 다른 버전의 shadowing·negative lookup을 동시에 만족해야 함. | Flat 배치는 저장된 복수 버전 때문에 부적합. n013 공유 관계 하나의 hoisting은 전체 증명이 아님. 일반 해 존재 여부 **UNKNOWN**. 단순 중복 복사 허용은 동일 source의 런타임 instance 분리를 허용하는 **별도 identity 정책 변경**이며 추천하지 않음. solver 실행 없음. |
| clone-only canonical map + Node 동기 hooks | issuer의 **정확한 source-context ID + specifier + conditions**를 exact provider/file로 매핑. 공유 source는 동일 canonical identity, 서로 다른 source context는 분리. exports/imports/self-reference와 상대경로 의미를 보존하고 미정 lookup은 중단. | no-link 자체는 유지할 수 있지만 **loader/preload 금지의 명시적 예외**가 필요함. TS/Next/Webpack 별도 resolver adapter 가능성, worker/child bootstrap, 직접 filesystem/native lookup이 남음. 하나의 hooks 파일로 confinement을 해결하지 못함. |
| Yarn PnP 전환 | 저장된 pnpm source/peer context와 PnP locator의 검증 가능한 전단사 대응, fixture 내부의 독립 payload만 참조하는 map, fallback/자동 dependency 보정 금지 필요. | **새 loader 및 패키지 관리 방식 도입**이라는 더 넓은 변경. 기본 cache 직접 참조는 현재 source/global 접근 금지와 맞지 않음. `packageExtensions`로 Sharp unknown slot을 “수리”하면 안 됨. 이번 목적에 추천하지 않음. |

현재 junction 제안은 기존 graph sharing을 이미 제한적으로 검토한 장점이 있습니다. 예외를 선택하더라도 **정확히 manifest에 든 directory junction만 동일 fixture의 canonical physical root로 연결**하고, hardlink·외부 target·source/shared execution을 허용하지 않는 범위를 유지해야 합니다. OS 격리의 실제 적합성은 sidecar A/부모 평가 사항입니다.

**후속 qualification 요구사항 — 전부 미실행, 별도 활성화 필요**

아래 owner는 제안이며 새 배정이 아닙니다. 04는 manifest/resolver 증거, 03은 native/helper·실행 통제, 02는 계약 조정, 08은 독립 검토, PM은 활성화를 담당하도록 분리할 수 있습니다.

| 항목 | 최소 harness / 증빙 | PASS / FAIL 기준 |
|---|---|---|
| Full resolver — 04 | 핀된 runtime·도구·조건 집합으로 모든 저장된 present/root 관계와 observed negatives를 검사. CJS, ESM, `createRequire`, exports/imports/self-reference, 실제 TS·Next/Webpack resolver를 각각 기록. resolved file, provider/context ID, 조건, 시도한 fallback을 산출. | 정확한 provider/file와 negative 결과가 모두 일치하고 외부 lookup 없음. 미검증 조건·unbound lookup·ancestor/global fallback은 실패 또는 UNKNOWN으로 차단. 172 aliases만으로 완전성 선언 금지. |
| Canonical cache — 04, 08 | n000/n001/n002→n013 및 n008 공유 관계, 저장된 서로 다른 aria-query/postcss 등의 canonical identity를 각 resolver에서 비교. 같은 realm/cache 내 CJS 동일성, ESM URL/namespace 동일성 및 실제 번들러 module ID를 구분하여 확인. | 같은 source의 같은 entry가 같은 cache identity를 가지며 distinct source context가 합쳐지지 않음. 서로 다른 realm 간 object equality나 서로 다른 conditional entry의 무조건 동일성을 요구하지 않음. case/URL/query/ingress로 비의도 분리되면 실패. |
| Sharp 및 native — 04 + 03 | `n048 sharp → @types/node24.13.6`의 **UNOBSERVED** 상태를 정확한 승인된 closure 증거로 해소. Sharp JS entry→실제 `.node`→의존 DLL/asset의 경로·identity·ABI/platform을 연결하고 원본/global fallback이 없는지 확인. | unknown slot을 존재/부재로 추정하지 않음. 승인되지 않은 provider, native fallback/download/rebuild, 외부 DLL/asset 의존은 중단. `@types/node` slot 해소는 Sharp native 정상 동작 증명과 별개. |
| Generated whitelist — 04 + 02 | 부모 확인대로 여섯 prefix는 선언일 뿐임. 실행 전 exact generated-file 목록을 확정할 수 있는지 검사하고, 생성된 코드를 나중에 읽거나 load하는 단계까지 구분. | 정확한 목록 정책을 유지하면 미열거 파일 생성·load는 실패. **prefix/wildcard 아래 동적 생성 허용은 독립적인 정책 완화**이며 junction 예외에 포함시키지 않음. 생성 코드가 필요하면 writer 종료→정확한 파일/해시 확정→immutable 전환→별도 loader 단계라는 추가 설계와 qualification 필요. |
| Helper/interpreter/root binding — 03 | 검토된 interpreter, candidate, sibling `cleanup_policy.py`, root의 hash와 실제 파일 identity를 **load 전에** 바인딩. worker/child 별 실제 executable·argv·환경·preload·root를 확인. | helper/path 교체·다른 interpreter·누락된 bootstrap·임의 child 실행은 실패. 현재 candidate의 sibling import가 preflight보다 먼저라는 검토 한계가 해결되어야 함. Node hook은 Python helper나 임의 native child에 적용되는 통제가 아님. |
| Original identity 보존 — 03 + 04 | source별 정확한 file identity/nlink/metadata 및 native owner/DACL baseline을 유지하고, 복사 파일은 별도 ID/nlink1임을 검증. loaded payload/map/helper의 실행 중 불변성을 별도로 입증. | 원본 **12670 nlink2 / 1429 nlink3..62**의 per-file 기준을 유지. byte hash만 같거나 nlink≥2라는 조건은 불충분. baseline 부재·identity/ACL 변경·공유 원본 직접 실행은 실패. |

qualification harness는 아직 존재·승인된 것으로 확인하지 않았으므로 실행 명령을 꾸며 제시하지 않습니다. 기존 전체 상한 **600초, 32 live handles, 4GiB, 80,000 files, path240/depth24** 안에 들어갈 하위 예산과 hard memory/child 종료 통제를 부모가 먼저 확정해야 합니다. 상한 충족이 입증되지 않으면 실행하지 않습니다. 실패 시 새 작업 admission 중지→소유 child 종료 및 실제 종료 확인→자원별 1회 release→primary/cleanup 오류 분리 기록→INCOMPLETE 보존 순서가 필요하며 자동 재시도·삭제·대체 loader는 금지입니다.

**직접 확인한 로컬 입력 SHA256**

기준 경로: `C:/Dev/qa-visual-automation/`. 모두 이번 `Get-FileHash -Algorithm SHA256` 출력입니다.

| 상대 경로 | SHA256 |
|---|---|
| `AGENTS.md` | `dcc6fd7f63c2d1532454abbba7dd6350e6a29937fccb3d1f13fa22de1a08e55d` |
| `.orchestration/handoffs/ARCH-DESKTOP-ISOLATION-ROUTE-001-01.md` | `3aa935f9b408b81796be8e0cdb8a4fb2991d94d2486368ee114f036a2ab851a6` |
| `.orchestration/reports/ARCH-DESKTOP-PROOF-ISOLATION-001-02.md` | `4f620219fe35295b9be471ad272fc925c0e5ec943828505fe68dc1b56f5cb702` |
| `.orchestration/reports/REVIEW-DESKTOP-PROOF-ISOLATION-001-08.md` | `442cbbf79f3f2d9548f22e3bad36a9225b14f9c3025b0b40e680c3cfe1187105` |
| `.orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-r2.md` | `5fe5c69172f34a9ecefc72cdbef5103276304fddd7f96a96b17c751ed2020515` |
| `.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04-r2.md` | `9518ec0e526da3ce05ab53f0e7151c586a5b70d70b601b46d20e02cb90e3194c` |

실제 로컬 작업은 지정 문서 `Get-Content` 및 위 해시 확인뿐입니다. 일부 묶음 출력은 잘렸으므로 문서 전체 재검토로 주장하지 않습니다. model/helper 원본은 직접 열지 않았으며 해당 설명은 부모 확인과 08 검토 보고서에 귀속합니다. graph solver·재집계·과거 차단 명령 재구성·native·fixture·copy·link·build·install·설정/ACL/Git 작업·PM 메시지는 수행하지 않았습니다.

