# ARCH-DESKTOP-Q0-SPEC-001 — 조건부 정책 채택 및 Q0 명세 준비

2026-10-02 KST. PM01 → 기존 Architect02 `01a06f38-6916-7d00-998d-649ed5482d43`.
현재 루트 **C:/Dev/qa-visual-automation**. 실제 cwd와 현재 저장소의 안전한 읽기·지정 산출물 쓰기 가능 여부를 먼저 확인한다.

## 직접 사용자 결정과 제한

PM이 이 채팅에서 “이 방향을 조건부 채택하고, 첫 읽기 전용 사전점검(Q0)의 명세 준비를 진행할까요? 실제 환경 생성·보안 변경·복사·빌드는 아직 실행하지 않습니다.”라고 물었고,사용자가 바로 **“ㄱㄱ”**라고 답했다. 이는 특정 결정안에 대한 직접 응답이며,일반 계속 요청이나 다른 역할의 메시지를 동의로 추정한 것이 아니다.

따라서 D1-D5를 **Q0 명세를 준비하기 위한 조건부 검증 방향으로 채택**한다. Q0 실제 점검도 이번에 승인하지 않았다. host no-link·계정/ACL/보안/설치/데이터 금지는 유지하며,guest-only security/junction의 실제 생성·실험도 별도 선행조건·독립 검토·PM 활성화 전에는 금지한다. AGENTS의 고정 원문과 기존 owner 산출물을 고치지 않는다. 이전 결정안의 WAITING/UNADOPTED 표시는 당시 기록으로 보존하고 현재 결정은 이 인계와 PM 상태에 기록한다.

## 고정 입력

먼저 AGENTS.md,docs/prompts/02_architect.md,현재 TASKS/PROJECT_STATE/ACCEPTANCE/DECISIONS를 읽는다. 이전 route 설계·리뷰와 준비 작업은 DONE/ACCEPTED 그대로 두고 새 Task만 진행한다.

| 현재 루트 기준 파일 | SHA256 |
| --- | --- |
|.orchestration/handoffs/PM-isolation-route-policy-decision-20261002-01.md|31e75ce8b722242457f707c767a9ec3ff2ea604c68547497f221d9405356e3d8|
|.orchestration/reports/ARCH-DESKTOP-ISOLATION-ROUTE-001-02.md|8e75bb8631fde40148d114473fbe948804519177a2f652275173041a384d55c2|
|.orchestration/handoffs/ARCH-DESKTOP-ISOLATION-ROUTE-001-02.md|3d969a8e69c0d9c0782d7d69140e1634c1a370105cb0e76ff241d22f2a418be7|
|.orchestration/reports/REVIEW-DESKTOP-ISOLATION-ROUTE-001-08.md|b9a31b49476374253b68c51318b42722dcc580e6817d51759b0a7f311fdbb490|
|.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-ROUTE-001-08.md|d9cbef7a925a28236b9d056f9a56d7da8f18bdb4c2481e29dfca973f0c551e30|

PM는지정5경로의해시를대조했고기존02idle을확인했다. 이전input-pins의PM상태4개는관측값이며이번합법적변경후해시불일치는owner산출물손상이아니다.고정owner/sourcepins의예외를확대하지않는다.

## 목표·독점 작성 범위

목표:앞선Q0 행을실제로리뷰하고후속담당에게넘길수있는 **읽기전용사전점검명세**로구체화한다.결과는 READY_FOR_REVIEW이고가용환경확인/PASS가아니다.이미끝난메커니즘비교,D1-D5재협상,기존graph/owner테스트를반복하지않는다.

02의쓰기소유권은다음NEW파일뿐이다.

- `.orchestration/reports/ARCH-DESKTOP-Q0-SPEC-001-02.md`
- `.orchestration/handoffs/ARCH-DESKTOP-Q0-SPEC-001-02.md`
- 필요시 `.orchestration/reports/ARCH-DESKTOP-Q0-SPEC-001-02/`의명세/명령목록/증거형식문서.실행가능probe·harness·installer·설정파일은작성하지않는다.

PM만상태YAML/DECISIONS/활성인계를쓴다.03/04/08의기존파일,accepted/raw/product/shared/config는수정하지않는다.기존02prompt의일반architecture쓰기허용보다이번좁은소유권을우선한다.

## 구체적으로 제출할 내용

1. **입력계약**:검사대상host/OS/hypervisor/version/architecture,기존이미지의출처·라이선스·runtime pin,단일승인infra root,환경구성manifest/이미지경로등필요한입력의이름·타입·출처·필수성·기대값을정한다.실제host사실·경로·승인값을꾸며넣지않고미제공은MISSING_INPUT/UNKNOWN으로표시한다.사용자가지정해야하는값과추후승인된읽기로확인할값을분리한다.광역디스크탐색으로대신하지않는다.
2. **정확한읽기목록**:향후사용할API/cmdlet/명령의정확한인자·대상·권한·종료코드/오류·출력필드를정리한다.명령텍스트는명세이며지금실행하지않는다.상태를변경하거나provider를기동·설치·활성화하는부작용가능성이있으면대체읽기근거또는BLOCKED를명시한다.정확한공식출처/지원version을인용하고legacy/newNode정보를혼동하지않는다.
3. **사전조건과bootstrap**:approvedcontroller/runtime/driver의무결성과실제읽기경계,30초전체deadline/64MiB도구메모리/32ownedhandles/1MiB증거,Q0이전전체32livehandle책임범위와강제상한을구체화한다.컨트롤러handle만세어기존상한을완화하지않는다.전체domain에는host/guest/runtime/loader/worker의포함·제외근거가필요하다.명세사전검토로증명할부분과향후관측부분을분리하고,점검을하기위해미승인점을먼저실행하는순환을해소한다.현재상한을지킬수없다면정확한NO_GO와최소추가결정사항으로종료한다.
4. **한정판정표**:version/imageprovenance/license/effectiveconfig의기대값과읽은값,미확인·부재·권한거부·불완전/잘린출력·timeout의판정을정한다.서비스정지/기능부재가실제로확인된경우와읽을수없는경우를구분한다.허용되지않은hostmapping/network/clipboard/device/drive/socket/broker,예상밖root/channel은FAIL또는NOT_ESTABLISHED다.파일명·설정선언만으로effectiveisolation을PASS로삼지않는다.설치/기능활성화가필요하면중단한다.
5. **출력·종료계약**:bounded JSON필드/상태(enum)/입력authorityhash/측정범위/누락목록/primary와cleanup원문/소요·최대자원·중단사유를정한다.민감한hostinventory를광범위수집하지않고필수값만남긴다.승인된root외부쓰기,삭제,자동재시도·fallback·권한승격없음.관측기프로세스의종료검증이필요하면별도검토된감독수단을명시하고없는기능을있는것처럼명령화하지않는다.
6. **검증·인계**:명세의정상/누락/불일치/권한거부/제약초과예시를정적표로제시하되실행한테스트로기록하지않는다.환경/권한장애는모델성능문제와구분한다.실행용driver 구현이필요하면필요한파일·담당03/환경담당·완료조건·독립검토와별도활성화조건을제안한다.지금다른역할을활성화하거나코드를구현하지않는다.

**범위의끝**은review가능한명세또는구체적인충족불가능/추가입력packet이다.불가능한조건을인정하지않고Q0명세만반복세분화하는루프를만들지않는다.검토된방향/사용자채택사항은새근거없이다시묻지않는다.실제정책을더바꿔야할때만정확한차이·이유·최소선택지를모은다.

## 유지되는 D1-D5의 제한

전용관리Windowsguest는정지후증거디스크보존,livehostproject/store/userdata/socket/network/clipboard/redirection/broker노출없음,기존지원hypervisor와적법한고정이미지전제다. D2는guest내새workloadidentity/ACL검증대상,신뢰된guestOS서비스쓰기는별도OSdisk에한정된다. D3는manifest-listed same-clone mount-point directory junction만,항목/대상/조상실행전봉인,host/root/external/chains/hardlinks/symlinks불가다.

D4는1guest/2vCPU/고정4GiBRAM/32+4=36GiB가상diskcapacity,900s부팅·정지포함session,shared600scopy-finalverification,워크로드aggregatecommit2GiB/최대8processes/작은worker256MiB이며기존fixture4GiB·일반파일128MiB·파일수/경로/깊이한도유지다.이미지128MiB예외와새이미지/증거는단일별도승인infra root에한정한다. D5producer/parser/source-binding은별도검토대상이다.정확한generated-file whitelist를prefix허용으로바꾸지않는다.수치는tested sufficiency가아니다.

## 난이도·지원·후속

난이도 **상**:겉으로읽기점검이지만host management API부작용·bootstrap/강제상한·권한·증거완전성의선행관계가불확실하고잘못된PASS가후속위험실행을열수있다.현재시각2026-10-02T14:40:57Z는임시기간이므로요청 **gpt-6-astra/high**,actualunverified.새호출마다현재시각을확인하며16:50Z부터상은gpt-6.1-sol/high,진행중강제재시작없음.

기존지원결과를재사용하고미검토disjoint부분만병렬지원한다.예:①Q0읽기API·권한·부작용·출력계약 ②bootstrap/handle-budget/evidence/termination判定.각작업난이도근거와요청/실제모델을분리한다.부모02가최종명세를통합한다.이번PM지원은상태검사만별도담당한다.

정확한입출력hash/실제문서확인명령·결과/NOT_RUN이유/branch-commit null을report/handoff에넣어PM에READY_FOR_REVIEW로제출한다. `REVIEW-DESKTOP-Q0-SPEC-001` 기존08은현재BLOCKED/NOT_DISPATCHED이며PMexactintake와별도활성화후명세만독립검토한다.그후에도Q0실행은선행조건및driver검토와PM실행활성화가필요하다.

이번native/hostdiagnostic/VMavailability명령·selfprobe/fixture/copy/link/build/export/install/계정·ACLsecurity/Commit/Push/DB·data변경은전부금지다.과거Console.OutputEncoding/customobject/권한차단요청재시도나다른runtime우회도금지한다.문서읽기·관련공식문서접근과지정NEW명세쓰기만수행한다.현재NOT_MATERIALIZED/executionGo=false/PROOFBLOCKED/12ACNOT_RUN/Phase3IN_PROGRESS유지,기존자동화변경없음.
