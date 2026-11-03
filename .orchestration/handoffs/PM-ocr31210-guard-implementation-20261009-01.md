# PM — accepted OCR31210 contract adoption and pure guard implementation

Root C:/Dev/qa-visual-automation. 기존 OCR-001/05, revision prototype-ocr31210-guard-20261009-01 READY. 05 latest completed/notLoaded 확인, 진행중 중복 없음. 상/requested gpt-6.1-sol high/actual unverified: untrusted nested input/schema와 단계우선순위·path/identity보존의 복합 정확성 위험. PM Astra/medium requested actual unverified.

## 계약 채택 근거

PM이 저장된 독립08 r1 report4586/d09a7e0292c14832050c67d400a637edc8ab64dbddbf7fa59fdd72997b740467와 handoff2080/52631d1671cb1f32bc19fb2ee8f05f51d5067a8b92769b83ad92c785de39317f를 전체 읽고 핀 일치 확인. ACCEPTED_CONTRACT_PREPARATION_ONLY, R08-ARCH-OCR31210-001 P2 CLOSED/findings[] 채택. 무관한 채팅 final이나 전달상태를 수락근거로 쓰지 않으며 전송차단 재시도 요청도 아니다.

채택된 docs/architecture/ocr31210-candidate-preparation-20261009-01.md 정확30357bytes/SHA2563dd2f191eed9288decfee9cf5975afc69bbb9287e998a7d677053ec7f37f1d0f. 39oracle는 아직NOT_RUN. 과거26305 snapshot/CHANGES_REQUESTED와owner/reviewer 이력 보존. 기존registered3.12.14 profile/registry/locks/schema 불변.

## 정확 파일 claim

05만 NEW worker/ocr/preparation_guard.py, NEW tests/ocr/test_preparation_guard.py, 필요한 경우 NEW tests/ocr/preparation_guard_fixtures.py를 작성한다. PM이 세 경로 부재 확인. own OCR-001-05-prototype-ocr31210-guard-20261009-01 report/handoff 및 같은 named own evidence폴더를 작성할 수 있다. 다른 source/__init__/registry/API/schema/lock/architecture/PMshared4 수정금지. 구조가 실제로 더 필요하면 PM에 좁은 claim 조율하며 임의확장하지 않는다.

구현목표: evaluate_preparation(stage,input) 한 deterministic pure evaluator. acceptedcontract의 exactidentities/paths/pins,strictstructuralvalidation,OBSERVED/MISSING/UNKNOWN/DENIED,canonicalpath/fullancestry/nolink/collision/identitycontinuity,phasebinding/resultgate/conditionalnull우선순위,정렬된reasons와모든falseflags를 구현한다. Callerdata는consistency input뿐이며 authenticatedproof/currentobservation/authority로승격하지 않는다. Invalid/extra/type/hostileinput은safeoutput으로failclosed,입력미변경·반복동일·nodes순서독립 유지. 파일조회/환경/platform/process/native/설치/network/random/sleep/timestamp 없음. 출력plan은 실행명령이 아니며 action0.

가짜 사실로39rows+문서smallvariants 및 실제중요경계만 검증한다. fulloutput/falseflags/nextstep/preservation/reasonorder 검증,구현을복사한기대값으로대체하지않는다. schema-vs-earliestphase 조합37~39 필수. 공급Fact DENIED/UNKNOWN을absence로바꾸지않는다. 후보profile을등록하거나runtime를실제로확인하지않는다.

## 검증·실행 경계

기존project.venv와저장된puretest경로의승인범위에서필요1/max2 고정소스·목적cycle. 먼저 importchain/pytest설정을소스로확인하여이선택시험이nativeOCR/hostcollector를실행하지않도록한다. worker/ocr/__init__.py가adapter 등을import하므로정적dependency확인 필요; 테스트전용direct-fileimport같은통상적순수분리는가능하나실제차단후다른runtime로우회하는권한이아니다. productionexport를바꾸지않는다. pytestplugin autoload 억제와bytecode/cache 최소화를사용하고정확명령/환경/원천pin/출력/시도수를저장한다. 설치/의존추가/전체suite/native시험 금지. 실패·차단이면원문과기록을보존하고같은차단요청/다른runtime반복없음. 기존소진grant는재사용하지않는다. 이번은새실제구현고정cycle이며live조회권한은0.

가능하면 focused subagent에 **테스트파일만** 분담해 source와교차검증하되동일파일중복쓰기금지. 난이도에따라solhigh 또는solmedium명시/actualunverified. 통합시험은05한writer만실행;지원이없어도별도userchat을만들지않는다. 기존지원과완료명세재사용.

완료조건: source/test/evidence정확pins,최소meaningful pure결과·실패·NOT_RUN귀속,계약coverage/잔여blocker와ownreport/handoff READY_FOR_REVIEW. 08독립구현검토는제출뒤PM이기존REVIEW-OCR-001에배정;05자가수락/08직접활성화없음. 계약문구모순을발견하면작은예시로PM조율하고silently새정책선택하지않는다.

## 유지할 금지·상태

설치/download/venv/modelcopy/차단modelmetadata·archive재읽기/74wheel재inventory/native/host/Docker/DB/start/계정ACL/adminExecutionPolicy/삭제/CommitPush금지. 실제candidateabsence/runtime/AMD64는미확인. 기존sourceaccepted/oldUNKNOWN/remaininglive0/DBownershipUNKNOWN/Phase3IN_PROGRESS/fullQ0NO_GO/product12ACNOT_RUN유지. 사용자조치가필요하면PM한번안내후pause규칙,자동화설정은05가변경하지않음. 삭제불필요;기존정확root휴지통/외부개별승인규칙유지.
