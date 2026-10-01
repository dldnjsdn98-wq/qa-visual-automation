# 독립 격리 설계 판정과 병렬 준비 작업

PM01,현재 루트 `C:\Dev\qa-visual-automation`,2026-10-01 KST. Branch/commit null/null;commit/push 없음.

Exact 별도08 design-only ACCEPTED: report `442cbbf79f3f2d9548f22e3bad36a9225b14f9c3025b0b40e680c3cfe1187105`,handoff `04be7676e05380bcf27135568bf241fe52a8067bdb7bd9840048ee12c6f76611`.PM이 완전한 saved 문서와 위2+author2+current-r2 review2의6 hash 일치,completed/no-error/idle08을 확인했다.필수 설계 수정 finding 없음;02 제안 작성과08 설계 review DONE.

PM 결정: **junction fixture 예외 채택은 admissible capability/manifest 준비·독립 검토까지 유보한다.** current no-link/no-shared-write는 그대로다.이유는 API/보안 변경 없이 실제 child read/write confinement 및172 alias 보호를32 handle 예산 안에서 달성 가능한지 미확정이기 때문이다.더 많은 개념 검토 대신 명확한 구현 경로·검증 패키지 또는 증거 기반 NO-GO를 요구한다.준비만 READY;fixture 생성/복사/junction/native/API probe/compiler/build/export는 활성화하지 않는다.

## 공통 exact 선행 입력·소유권

-02 report `.orchestration/reports/ARCH-DESKTOP-PROOF-ISOLATION-001-02.md` SHA256 `4f620219fe35295b9be471ad272fc925c0e5ec943828505fe68dc1b56f5cb702`;handoff `3e5ce545c4f2c86e3b1f0139e5618b25884c3187da4d520032eb0aba7e2b7afe`.
-08 review 위 full hashes와 current-r2 `.orchestration/reports/REVIEW-DESKTOP-DEPENDENCY-COPY-001-08-r2.md` `a4afafd84278f2b8f9729f96f7601e4a485ae7d6e186873c7e7380b54609d2b1`/paired handoff `b4a934f11e6221770b2cc44abdbb50d268e5e923c9848b7f4d8ca617834c9cc3`.
-original04 `.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/` saved graph/files/lock-binding/projection/summary/manifest의 기존 pin을 보존한다. 현재 live dependency 보존을 새로 증명한 것은 아니다. 원본 collector/실패한 custom-object 집계를 재실행·다른 runtime 재구성하지 않는다.
-각 owner는 아래 own NEW directory/report/handoff만 쓴다.제품/PM-state/다른 역할/accepted bytes/원본16 evidence/lock/config/pyproject/DB/서비스 수정 없음.서로 directory·코드·보고서를 덮어쓰지 않는다.
-현재 no-link는 fixture 동작에 적용한다.새 준비 문서는 선언적 mapping/code 후보이며 실행 가능한 fixture 승인으로 승격하지 않는다.

## 03 — PREP-DESKTOP-ISOLATION-CAPABILITY-001 READY

담당 기존03 Backend.수정 범위 NEW `.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03/`,NEW 동명 `.md` report와own handoff만.과거 OCR/native/core20 HOLD 재개·재실행 없음.기존 자신의 Windows binding/runner/observer 코드는 text로만 읽어 관련 API·제약을 근거로 활용할 수 있다.

목표는 실현 가능한 API/enforcement 경로와 제한된 qualification package를 제출하는 것이다.각 gate에 AVAILABLE_UNQUALIFIED/NO_ADMISSIBLE_ROUTE/UNKNOWN/NOT_RUN을 구분하고 exact 사용 API·현재 이용 가능한 승인 runtime·원문 근거·파일/handle/권한/child 효과·필요한 추가 동작·failure case·예산을 적는다.정적 문서만으로 실제 AVAILABLE_VERIFIED를 선언하지 않는다.

-stable root/ancestor/object/followed-target Windows handles,volume/file-ID,nlink,raw reparse tag andmount-point target,source read-only native owner/ACL baseline,same-handle bytes andflush/reopen checks를 구체화한다.
-172 alias 및 physical namespace의 보호 lifetime/경로 교체 방지와32 live handle 예산이 동시에 가능한지 증명 전략/반례를 적는다.예산 충족을 위해 protection을 약화시키지 않는다.
-child및transitive child reads/writes를destination/pinned limited host-runtime exceptions에 한정하는 실제 enforcement 경로를 검토한다.Job/TMP/TEMP/cwd/posthash는 sandbox로 인정하지 않는다.현재 금지된 ACL/security/account/OS setting 변경·설치·helper acquisition·승인 우회가 필요하면 NO_ADMISSIBLE_ROUTE 또는 UNKNOWN으로 명시한다.
-있는 binding/runtime로 만들 수 있는 **검토 가능한 candidate probe/qualification script와falsifiable case matrix**를 own directory에 작성할 수 있다.무해한 syntax/format 검사는 허용하되candidate import/실행·Win32 호출·native helper/child 시작·권한 시도는 이번 범위에서 NOT_RUN이다.후속 허용될 harmless read-only/self-owned probe와fixture 동작을 명확히 분리하여 exact command/허용 대상/예상 결과/위험/중단 조건을 제출한다.
-원문 근거가 필요하면 관련 공식 API 사이트 읽기는 가능하다.실제 접근/미접근을 구분하고untrusted reference로 취급하며system/account 설정을 변경하지 않는다.

완료 조건: gate별 근거/실행 가능한 제한적 qualification package 또는 구체적 NO_ADMISSIBLE_ROUTE,own exact input/output hashes,실제syntax/data검사·NOT_RUN 목록·명확한 다음판정.알 수 없는 역량을 일반 권한 요청으로 해결됐다고 하지 않는다.난이도 **상**,요청 `gpt-6.1-sol/high`,actual unverified.제약을 바꾸거나 native concurrency 구현 범위가 확대되면 재평가하고 PM과 조율한다.

## 04 — PREP-DESKTOP-ISOLATION-MANIFEST-001 READY

담당 기존04 Frontend.수정 범위 NEW `.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04/`,NEW 동명 `.md` report와own handoff만.저장 증빙 기반의독립 prospective generator/package로기존원 collector/projector/verify.mjs를 재실행하지 않는다.

-새 static manifest generator를 own directory에 작성하고 **saved JSON/text만 입력으로 실행**할 수 있다.원본 dependency 코드/설치도구/Node/TS/Next/native를 import/실행하지 않으며fixture/copy/link/alias를 만들지 않는다.이는 예전에 차단된 custom-object display 재구성이 아니라별도 검토된 C(n)/k(v)/T 선언적 mapping을 machine-readable 산출물로 만드는 새로운 작업이다.
-121 physical root/172 alias provenance 및context/importer split,각 source-file identity/hash/size→prospective destination suffix,case/ADS/reserved name/component containment/collision/injectivity/shared-versus-distinct consistency와finite budgets를 명시한다.파일hash만으로instance identity를 판정하지 않는다.
-모든source nlink개별baseline/ACL 미확정의미,83 witnessed graph negatives,57 snapshot skips(56 observed+1 UNKNOWN),n048 sharp slot등full closure/native/CJS/ESM/TS/Webpack/runtime certificate의 미확정을structured blockers로 보존한다.누락된 alias를부재증거로 만들지 않는다.
-physical payload와alias ingress/UI/config/generated/cache/journal/native path의범주별 제한·exact root인자/UUID길이 검사를 분리한다.지정 실제 root를생성/예약하지 않는다.전체 file/path mapping을새로계산하면그것은이번 static generator결과이며02 historical239/derived237의새검증으로소급기록하지 않는다.
-UI/config 입력은frontend tracked/명시적 파일 목록을bounded text/metadata로 확인해 copying할prospective list와copy-only config delta만 기술할 수 있다.원본14k dependency rescan,arbitrary global/private data 탐색 또는package resolution 실행 금지.글로벌 lock 불일치는product/release gate로 유지한다.
-완료 조건: 정확한 input/output pins,NEW manifest/schema/generator와validation 결과·실제 command·샘플 rejection cases·remaining blockers.전체 mapping알고리즘/데이터의 정합성을 확인하되실제materializer/runtime GO를 선언하지 않는다.모든 산출물은 declarative NOT_MATERIALIZED.

난이도 **상**,요청 `gpt-6.1-sol/high`,actual unverified.공유context/provenance/path의 오류가후속materialization을무효화할수있는구체새code/data작업이다.단순report편집에고난도를역할별고정하지않는다.

## 병렬 분담·검토·권한 차단

03은Windows capability/admissibility,04는prospective manifest를소유해독립진행한다.기존own지원agents를disjoint API/confinement와mapping/path slices로재사용하되originalaudit/다른역할/paused work중복없음.사용할수있는agent가없으면승인된boundedsubagent만필요한구체산출물에사용하고사용량/권한실패는반복/우회하지않는다.새사용자chat은만들지않는다.

새 `REVIEW-DESKTOP-ISOLATION-PREPARATION-001` /08은 BLOCKED.두 exact outputs와PM activation전독립review를착수하지않는다.검토 후에야허용가능한qualification probes/fixture조건을구체판정한다.예상밖contract/data문제는중단·재평가하고실제permissionblock은대상·명령·목적·원문이유·위험과specificapproval을알린다.현재차단명령재시도/다른runtime우회없음.

Phase1/2와acceptedr3/r2documentclosures유지.Phase3 IN_PROGRESS/12desktop-P3 AC NOT_RUN/PROOF export BLOCKED.계획·정적검증·runtime qualification·fixture채택·단계승인은별개이며이번준비완료후각owner가READY_FOR_REVIEW+fullpins를PM에인계한다.전달·실제착수·완료는확인후별도기록한다.
