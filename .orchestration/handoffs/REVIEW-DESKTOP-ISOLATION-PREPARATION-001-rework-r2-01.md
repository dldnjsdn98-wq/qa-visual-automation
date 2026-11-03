# 격리 준비 독립 검토 접수 및 r2 병렬 보완 배정

2026-10-01 KST. PM01. Root C:/Dev/qa-visual-automation. Branch/commit null/null. 기존 Task/역할 스레드 재사용;새 사용자 채팅 없음.

## 착수 근거와 고정 입력

Reviewer08의 CHANGES_REQUESTED를 정확한 준비 패키지 범위로 접수했다. PM이 report/handoff 전체를 읽고 아래 해시를 확인했다. 필수3findings는 OPEN이며 owner 수정만으로 CLOSED/PASS를 선언하지 않는다. 현재 두 owner idle 확인,accepted graph/r2/design/Phase1-2 작업 재개 없음.

| 현재 루트 기준 입력 | SHA256 |
| --- | --- |
| .orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08.md | 44ce670ef9db5f61221d1f7704d3e2a3746b01dd4d677ab81a4eb841cabb7478 |
| .orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08.md | 2bf273ec616bed1b70da16737a6022902a693f93e3c49b121d7bd2415ad29db2 |
| .orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-01.md | dc5d93805863ba6ebdc0352169da8d032fd83a254db07a1ec1094b30b9bf2707 |
| .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03.md | 02101fce1ac2ac92e32048c27e800c375d8fef8dc65a71fb58384d88d6e469dd |
| .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03/readonly_handle_probe.py | de5f7e23ccafcd81343eb409e5881b867126f718400f1ce530c1d56304362e7f |
| .orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04.md | 6eb7944c97957ac73b965bb9b20e6914947e0806c50ee904325b8eb75a0db24f |
| .orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04/package-index.json | 42b97a5ebb72ce936b8123af3d73a07cc5845783b034583ad61ad730985d34c2 |

원래 전체 input/output pins는 독립 review와각owner 기존 manifest/index에 있다. 이 PM r2 문서는 저장 후 외부 hash로 고정하며 기존 authority/activation/published package는 편집하지 않는다. 실제cwd가 다르면 current root에서 안전한 read/own NEW write 가능 여부부터 확인한다. AGENTS.md와각 docs/prompts/03_backend.md,04_frontend.md 적용;이번 좁은 준비 scope가 일반제품 테스트 지시보다 우선한다.

##03 — PREP-DESKTOP-ISOLATION-CAPABILITY-001 / r2

목표: R08-ISOLATION-PREP-001/002 폐쇄 요청이 가능한 bounded candidate/claims를 제출. 선행조건은 정확한 CHANGES_REQUESTED와PM r2 배정이며04 r2를 기다리지 않는다. Owner03은 아래 새 범위만 작성한다.

- Directory `.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2/`.
- NEW report `.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2.md`와NEW handoff `.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2.md`.
- 기존03패키지/04/제품/PM상태/accepted/raw자료 수정 금지. 기존 own candidate/code를 새로운 r2 준비 파일로 파생하는 것은 허용하며 dependency/fixture payload 복사는 아니다.

001: primary operation/type/code와cleanup operation/type/code를 별도 보존한다. 확보한각resource는release attempted/succeeded를 명시하고 최대한번만 release 시도. 성공경로release실패를finally에서재시도하지 않고 primary와cleanup실패가함께 있어도원문primary를덮지않는다. LocalFree도같은정책 적용. cleanup단독실패는STOP/qualification NOT_ESTABLISHED. one-self-file/no-retry/no-fallback 경계 유지. 미래sample실행은 여전히미활성화.

002:65536는 accepted/copied descriptor-byte limit으로claims/matrix/API notes를보정. GetSecurityInfo의선행nativeallocation cap은 UNQUALIFIED로명시;hardallocation필요후속단계는BLOCKED. 새로운WindowsAPI/설계변경/조회/네이티브프로브로범위를확장하지 않는다.

검증 허용: NEW r2 source AST/JSON/syntax 검사와,NEW 순수 stdlib cleanup-policy helper에 대한 fake-operation/release callback deterministic failure simulation. Real Win32/native ctypes/handle/security calls/import/sample은 실행하지 않는다. Candidate 자체는 text/AST 검사하며 import/실행 금지. Test helper와candidate의policy연결은source anchors로명시. 사례는 ReadFile-like primarycode5+CloseHandle-like cleanupcode6,성공뒤close실패at-most-once,descriptor-processing+LocalFree실패,cleanup단독실패STOP,성공release1회 등 실제오류보존정책을 검증하고각결과/raw output을보존한다. 시뮬레이션을native14behavioralcase PASS로기록하지 않는다.

완료: 두finding별old/newsource anchors,primary/cleanup/result/release ledger,수정된claim,실행명령·환경·결과·미실행이유,현재candidate/static helper/test/outputmanifest/report/handoff full pins,unchanged oldpackage pins,남은전체routeNO_ADMISSIBLE_ROUTE/UNKNOWN을제출. 새 outputmanifest는own r2 explicit paths/sizes/hashes를바인드;selfhash제외명시. Owner READY_FOR_REVIEW 요청 후PM접수/독립재검토 필요.

난이도:001은 상/gpt-6.1-sol/high 요청 — nested cleanup/native-resource 생명주기와실패원문손실위험.002는 하/gpt-6.1-sol/low 문서slice — 확인된allocation/admission구분의정확한수정. 기존03 parent 실행은 상/high로요청;독립ownsupport를필요시에만 재사용하며단순claim편집까지상으로고정하지않는다. 모델재개도구가override를확인못하면actualunverified유지.새지원이필요하면해당slice규칙적용;진행중동일slice중복없음.

##04 — PREP-DESKTOP-ISOLATION-MANIFEST-001 / r2

목표:R08-ISOLATION-PREP-003 생성prefix검증gap수정. 선행조건은exactreview/PM r2 배정;03code나r2출력에의존하지 않음. 기존03판정은pinnedhistoricalreference만사용하고새03출력을읽지않아동시작업을분리한다.

- Directory `.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04-r2/`.
- NEW report `.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04-r2.md`와NEW handoff `.orchestration/handoffs/PREP-DESKTOP-ISOLATION-MANIFEST-001-04-r2.md`.
- 기존04publishedpackage/03/제품/PMstate/accepted/raw/savedUI증거 수정금지. NEW r2 source만새outputroot로명시적으로bind. 원래publishedwriter재실행/overwrite금지. 기존savedgraph/file/lock/UI snapshot은명시된pins로재사용,새liveinventory/source14k/dependency traversal없음.

정확한6개map: GENERATED_OUTPUT→.next,EXPORT_OUTPUT→out,CACHE→.proof-cache,TEMP→.proof-temp,JOURNAL→.proof-journal,LOG→.proof-log. 생성source/validator/schema가같은맵을명시한다. 각prefix에absolute path/depth budgetPath검사,nonnegative safe-integer residualallowance와exactformula일치검사,필드required/type/한도와mapping schema 제약을추가한다. missing/drift/oversized/deep/negative/noninteger/nonfinite declarations 및review TEMP200/−42의bounded rejection cases;정상6prefix positivecase 유지. 실제generatedfiles열거/whitelist enforcement는 UNKNOWN 유지.

검증 허용: host Node builtins만으로NEW r2 generator/validator를저장된boundedinputs에실행;NEW r2 schema/semantic/mutation cases와syntax checks. Publishedoldwriters/原collector/parser/failedaggregate/dep-package/native/TS/Next/runtime/nativeprobe/import/copy/junction/build실행없음. 모든writes는NEWr2ownedpath,create-new/versionedcollision정책. 오류가나면old/new실패로그보존,같은blocked권한요청재시도/다른runtime우회금지. 변경근거가있는자가code수정후별도versionedrun만가능.

완료: finding003 old/newsource anchors/schema/generator/validation、정확한cases와결과、26oldleaf/inputpins보존、freshindex/manifest/schema/validation/code/constraints/report/handoff fullpins、명령/환경/실행귀속/NOT_RUN 명시. Existingcounts/provenance/unknownsharp/frozenUI/copied-onlydelta/sharedinstancebaseline/remainingengineeringgates보존. NOT_MATERIALIZED/executionGo=false. PM READY_FOR_REVIEW 접수 뒤독립재검토필요.

난이도 중/gpt-6.1-sol/medium 요청 — 명확한6map·기존budget helper·schema·boundedmutation대상으로불확실성이줄어든정적보완;runtime/isolation설계범위는확장하지않음. Parent/requested와확인가능actual구분. 기존support를source와schema/case같은disjointslice로최대한재사용;변경없는oldgraph/r2/design감사중복없음. 예상밖계약변경/데이터위험/반복실패발견시PM에근거보고하고재평가;환경/권한을모델역량으로취급하지않음.

## PM/08 상태·재검토 게이트

PM는current state와3OPENfindings단일작성,03/04병렬보완전달/착수/완료분리. 기존review Task ID REVIEW-DESKTOP-ISOLATION-PREPARATION-001은initial CHANGES_REQUESTED exactpins/results보존하고r2독립재검토BLOCKED. 양owner freshREADY_FOR_REVIEW와exactpins/PM검증/가용성/명시적activation이후에만08재개. Requested상/gpt-6.1-sol/high 예정(actualunverified),수정된3finding와변경영향범위만검토;fulloldgraph/design감사반복없음. Reviewer ownNEWr2report/handoff로closed/open과ACCEPTED/CHANGES_REQUESTED 제출. 현재08에r2검토작업을전달하지 않는다.

세finding이닫혀도namespace172guards>32/rootnonrecursive/child-transitivefilesystemconfinement、fullresolver/native/currentbaseline/unknownSharp/generated/supervision 및separatePMexecutionactivation 미해결. No-link/no-shared-write유지,junctionUNADOPTED,PROOFBLOCKED,Phase1/2ACCEPTED,Phase3IN_PROGRESS/12desktop-P3ACNOT_RUN. Windows일반불가능주장없음. Native/selfsample/child/fixture/copy/junction/compiler/build/export/install/security/ACL/Git/data실행미활성화;Commit/Push없음.
