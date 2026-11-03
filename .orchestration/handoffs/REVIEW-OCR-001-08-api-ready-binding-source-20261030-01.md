# REVIEW-OCR-001 /08 — binding source 검토 인계

2026-10-30 Asia/Seoul. **CHANGES_REQUESTED, P2 3건**. 난이도상/requested gpt-6.1-sol/high/actual unverified, PM Astra/medium. Branch/commit null/null. accepted02r1 BIND-CALLBACK-01/BIND-FINISH-01 CLOSED_DESIGN은 그대로다.

Whole-read report: C:/Dev/qa-visual-automation/.orchestration/reports/REVIEW-OCR-001-08-api-ready-binding-source-20261030-01.md. Root C:/Dev/qa-visual-automation. 현재 candidate .orchestration/reports/BACKEND-OCR-001-03-api-ready-binding-20261030-01/candidate-pins.json 6972/SHA256 `8ddf8a768fcbc3b6c380c6961ce6cd42d244f4c7bb269526b46a21fb26e2d4e1`,26 public files bytes/hash/full-ancestor nonreparse MATCH. Owner pair12257/441d0d75ce76bb4dcbcda80a7977930d85142eed5073cf0e16a6e9f54f140ea6;7377/29836ee518387a0e4270b8a027487a5be02957d4dcf0729ac5b369405d72664c MATCH.

첫 단계는 이MD/report 전체읽기 및 기존03 최신MD/liveAGENTS 확인 후 PM을 통한 세 지적의 좁은 수정이다:

- R08-BIND-SOURCE-FINISH-001: runtime-binding.py564–568의 storage-after _set이 gate lock 실패 시 예외로 탈출, CLAIMED/terminal_jsonNone을 남긴다. control-owned TERMINAL UNKNOWN으로 닫고 중간 관측 기록 실패의 once/repeat regression을 추가한다. dispose/listener/lock 재시도·record 추정 복구는 금지다.
- R08-BIND-FAKE-IMPORT-001: test world61–77에서 socket.socket을 deny 함수로 바꾼 뒤 legacy import asyncio를 처음 실행한다. asyncio/ssl이 미로드된 cold child에서 SSLSocket class 초기화가 깨질 수 있는 정적 경로다. 현재 child의 실제 선행 로드/실패는 관측하지 않았다. inert 표준 의존성 초기화 순서 또는 안전한 trap seam을 고치고 실제 효과 차단을 유지한다.
- R08-BIND-FAKE-COVERAGE-001: retained original02 필수 connector-before-handle raise 및 returned-handle proof/handoff failure/first-diagnosis/once-owner-close의 새 wrapper 사례가 없다. 최소 focused 두 경계를 actual registered do_connect fake로 추가하고 case count/새 pins를 맞춘다. 기존 gate matrix를 재실행하지 않는다.

callback strongidentity/lease/context ambiguity/SQL_COMPLETING, actual many와 bounded eligibility, control->gate/foreignwork 밖, observed lifecycle필드, parent53-or-null/full outcome·분리 exit 구조는 소스 대조했다. 하지만 위 지적 때문에 ACCEPTED_SOURCE_AND_FAKE_PLAN_ONLY나 현재candidate의 실행적합을 부여하지 않았다. 제품 source/03/PMshared4 변경0; own NEW pair만 작성했다.

검사 실제결과는 namedstaticread/크기hash경로/목적지 확인이다. **planned31pytest+25parentPS 전부 NOT_RUN**. import/compile/productparser/pytest/runner/native/DB/HTTP/credential/host 실행0. 환경 helper 실행·값출력0. 과거 접근거부 폴더 검색·원로그 차단 재시도0. activation/claim/result는 현재 모두 없다.

후속은 새 수정source+candidate 최소재검토 → PM exact fakeactivation → 지정 실행 → 독립 결과검토다. externally supplied activationhash/candidatehash, scopedbooltrue/attempt1/max1/grant, public26pins/nonreparse/envhash, CreateNew claim이 tests보다 앞서야 한다. 고정 outer PS1/Python1,20s+3s/512reads/4096stream/10ms/ownedkill1,unknownexit/drainSTOP,nooverlap/noretry,outerexit/output/receipt대조를 유지한다. 수정 전 기존8ddf…candidate를 활성화하지 않는다. activation은 내부 PM 선행조건이며 일반 사용자 재승인 질문으로 바꾸지 않는다.

원check49 hash3c1dc5072556efe13002f0388eb08c04cc5983bffb28ebaade2d0e1e79c4999e와 predecessor 보존. 실제saved connect_attempts1/physical0/connection_closedfalse/outer2/parentexit+draintrue를 새 fake로 덮어쓰지 않는다. actual01 CONSUMED/readinessFAIL/DBclosureUNKNOWN; actual02 NOT_AUTHORIZED; Phase3 BLOCKED 유지. 실제 caller/app/driver/종료는 미자격이다.

Next PM01a06f36-8c18-7e01-8783-34f726415b9b / 기존03 owner01a06f50-21ad-7d41-9c55-676bf7d3d4fd. 기존 fixed candidate/history를 보존하고 새 revision만 수정·재제출한다. 11refresh 재검토는 이후 별도 대기. 새agent/chat/설계round 없음. 원Reviewer01a06d9e-1f60-74e0-b8f2-c5af626c0f32, 현재 검토완료/수정·재검토·실행미완료/process·approvalwait전달없음. 필요할 때만 MD-first 전체읽기/원본안전중지/PMregistry·singlewriter 절차를 따른다. 실제 전송 반환과 owner착수·완료는 분리한다.
