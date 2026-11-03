# REVIEW-DESKTOP-ISOLATION-ROUTE-001 — 독립 설계·결정안 검토

2026-10-02 KST. PM01 → 기존08 「리뷰」 `01a06d9e-1f60-74e0-b8f2-c5af626c0f32`.
현재 루트 **C:/Dev/qa-visual-automation**. 표시 경로가 과거 New project2여도 역할과 실제 접근을 확인한다. 현재 루트의 정확한 파일을 안전하게 읽고 자신의 새 산출물만 쓸 수 있는지 먼저 확인하며 차단을 우회하지 않는다.

## 목표와 활성화 범위

02의 유한한 격리 대안 비교 및 D1-D5 사용자 결정안이 **근거·범위·qualification 순서·판정 기준 면에서 독립 검토를 통과할 수 있는지** 검토한다. 정책 채택이나 실행 가능 경로 인증이 아니다. 앞선 준비 리뷰/지적001·002·003은 정확한 r2에서 CLOSED이며 재검토하지 않는다.

선행조건은02 최종 READY_FOR_REVIEW,정확한5출력·17고정입력 PM 접수,02 완료/오류없음/idle,08 idle과 이 PM 활성화다. 전달 및 실제 실행 상태는 PM TASKS에 별도로 기록한다. PM이 읽은02 최종turn은 `01a0fcdd-49ca-72b2-8943-242bcb62734a`다.

## 정확한 검토 대상

경로는 현재 루트 기준이다. 아래5파일은 고정한다.

| 산출물 | SHA256 |
| --- | --- |
|.orchestration/reports/ARCH-DESKTOP-ISOLATION-ROUTE-001-02.md|8e75bb8631fde40148d114473fbe948804519177a2f652275173041a384d55c2|
|.orchestration/handoffs/ARCH-DESKTOP-ISOLATION-ROUTE-001-02.md|3d969a8e69c0d9c0782d7d69140e1634c1a370105cb0e76ff241d22f2a418be7|
|.orchestration/reports/ARCH-DESKTOP-ISOLATION-ROUTE-001-02/input-pins.md|f6200687386834b768612f15aaf94266f5920668d5df09d506f2be781bdc1a14|
|.orchestration/reports/ARCH-DESKTOP-ISOLATION-ROUTE-001-02/os-research.md|2ffa6c2c2ee7621ea4b6a71465fa7920a58c05db0b65cd1808373d33a73a56b3|
|.orchestration/reports/ARCH-DESKTOP-ISOLATION-ROUTE-001-02/loader-research.md|a3a082a65ef263455ed95fb1da64caf7e5a548bf79858d968bd263d872f57f6c|

원래02 활성인계 `.orchestration/handoffs/ARCH-DESKTOP-ISOLATION-ROUTE-001-01.md` SHA256 `3aa935f9b408b81796be8e0cdb8a4fb2991d94d2486368ee114f036a2ab851a6`를 함께 읽는다. AGENTS.md와docs/prompts/08_reviewer.md,현재 PM 상태,PM-isolation-r2-closure-20261002-01 인계 및 accepted prior review를 재사용한다. Input-pins의21항목 중 PM YAML3개·DECISIONS는 명시적인 읽은 시점 관측이므로 이번 합법적 PM 상태 갱신 후 동일 해시를 요구하지 않는다. 나머지17개는 고정입력이다. 과거03 AGENTS 스냅샷 예외를 새02 입력으로 확대하지 않는다.

## 검토할 핵심

1. AppContainer/LPAC와 hypervisor guest의 서로 다른 enforcement 보장,host availability UNKNOWN,원래172guards/32한도/root비재귀 한계의 처리. 일반 no-link 계층 가능성을 보편적 불가능으로 주장하지 않는지 확인한다. Sandbox와 전용VM을 독립 메커니즘 두 개로 세지 않는다.
2. 공식문서·지원 관측·부모 해석을 구분하고 결정에 중요한 주장만 필요시 공식 출처로 대조한다. Hyper-V의 상세storage/강제정지/관리보장이 미확보임을 인정한 조건부 추천이 사용자 선택에 충분히 구체적인지 검토한다. Node26 문서가 saved24.19의 증명으로 바뀌지 않아야 한다. 검색 범위를 무한 확장하지 않는다.
3. D1-D5의 예외가 정확하고 분리되어 있는지,host ACL·계정·feature/install 변경을 숨기지 않는지,host mapping/clipboard/network/transfer/producer/parser 신뢰 경계가 명확한지 확인한다. guest-only security와same-clone junction은 UNADOPTED다. 사용자가 동의할 때 무엇이 허용되고 무엇은 여전히 금지인지 명료해야 한다.
4. Q0-Q9+Q4b 순서가 실제로 실행 가능한 제안인지 검토한다. 아직 없는 harness를 실행 가능한 명령으로 속이지 않는지,부트스트랩/보안 sealing/helper pre-load/producer의 선행조건 순환이나 missing authority가 있는지 확인한다.32-live-handle의 scope,900s session/600s copy-verifier와 하위 예산,2GiB workload/4GiB guest/36GiB infra 구분이 상한을 은밀히 완화하거나 중복 계산하지 않는지 본다. 새로운 infra 예산은 승인된 사실이 아니다.
5. Exact generated-file whitelist가 여섯 prefix 허용으로 바뀌지 않는지,생성 코드의 write→seal→load 단계,alias ancestry와child/native/OS read closure,Sharp unknown,source identity/nlink/native ownerDACL 보존,preallocation bound/supervision/stop-then-evidence가 남은 gate로 명확한지 확인한다.
6. 현 제약 내 실행 불가·UNKNOWN·검증 후보·사용자 정책 결정이 구분되고,승인 후에도 첫 한정qualification만 열 수 있으며 실패 시 자동 fallback/재시도/삭제/무한 정적 반복이 없는지 본다. 기본 정책 유지 선택지도 유효하게 남아야 한다.

이는 독립 검토 질문이며 PM이 사전 finding이나 ACCEPTED를 지정한 것이 아니다. 문서 불확실성이 안전하게 gate로 표현되었는지와 결정안 자체의 필수 결함을 구분해 판정한다.

## 파일 소유권·산출물·완료조건

08은 NEW `.orchestration/reports/REVIEW-DESKTOP-ISOLATION-ROUTE-001-08.md`와 NEW `.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-ROUTE-001-08.md`만 쓴다. 필요한 독립 정적 근거는 samebasename의새보고서디렉터리에 한정한다.02/03/04 산출물·accepted/raw/product/PM상태와이활성인계는수정하지않는다.

완료 산출물:정확한입력pins,수행한read/hash/source 검증과환경·결과·미실행이유,필수finding별source anchor/재현 가능한 반례 또는 ACCEPTED근거,판정범위·잔여게이트,requested/actual모델,branch/commit null과외부report/handoff hashes. ACCEPTED는 decision/qualification설계에만한정하며Phase3/실행/정책을승인하지않는다. CHANGES_REQUESTED는실제로수정가능한범위를명시한다.

## 난이도·지원과 실행 제한

상 난이도:VM/guest namespace·host producer·loader·자원·정지/증거반출 경계가연결되어 잘못된선행조건이원본안전을해칠수있다.2026-10-02T16:50Z미만호출은요청gpt-6-astra/high,이후새호출은상gpt-6.1-sol/high.실제모델증거없으면unverified.만료로진행중작업을재시작하지않는다.

기존완료지원결과를재사용하고신규미검토delta만서로겹치지않게병렬지원한다.예:①OS/guest/D1-D5 trust-policy경계 ②Q gate/bootstrap/resource/generated-loader 순서.각호출현재시각·난이도·요청모델을기록하고부모08이최종판정을책임진다.

모든native/hostdiagnostic/selfprobe/fixture/copy/link/junction/build/export/install/보안설정·계정·ACL/Commit/Push/DB·데이터작업은NOT_RUN이다.02의Console.OutputEncoding언어모드오류와과거custom-object/권한차단명령은재시도·다른runtime우회하지않는다.실제권한차단과404/도구capability/문서미확보를구분한다.

최종보고후PMexactintake→독립판정반영→검토된사용자정책결정→별도첫qualification범위활성화순서.현재no-link/junctionUNADOPTED/NOT_MATERIALIZED/executionGo=false/PROOFBLOCKED/12ACNOT_RUN/Phase1-2ACCEPTED/Phase3IN_PROGRESS유지.
