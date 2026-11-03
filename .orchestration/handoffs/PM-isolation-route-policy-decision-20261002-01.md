# 사용자 결정안 — 격리된 Windows 환경의 제한적 검증 준비

2026-10-02 KST. PM01. 현재 상태 **사용자 정책 결정 대기**,D1-D5 **UNADOPTED**.

## 검토 결과와 추천

Architect02의 대안 비교와 Reviewer08의 독립 검토가 완료됐다. **02의 정확한 설계·사용자 결정 패킷과 qualification 요구사항만08에서ACCEPTED**이고 필수 수정은 없다. 이새PM요약자체에대한독립승인주장은아니다. 다만 현재 제약 아래 실행 가능한 완전한 경로는 입증되지 않았다. 독립 검토는 가상 환경 생성·보안 변경·복사·빌드를 허용하지 않으며,Q0 읽기 전용 사전점검도 아직 활성화하지 않았다.

추천은 **호스트의 원본·공유 폴더와 연결하지 않은 별도 Windows 가상 환경에서,아래 제한적 예외를 조건부 검증 대상으로 채택하는 것**이다. 먼저 읽기 전용 사전점검의 구체적 명세·담당·성공/중단 기준을 정리한다. 실제 사용할 환경·이미지·출력 경로·강제 종료 수단·전체 handle 예산이 확인되고 독립 검토·PM 활성화가 끝나기 전에는 설정·실험하지 않는다.

사용자선택후진행범위는Q0명세준비뿐이다.Q0실행은선행조건충족·독립검토·별도PM활성화가필요하며,Q0활성화도후속설정·실험승인이아니다.

현재 환경에 지원되는 hypervisor와 적법한 Windows 이미지가 이미 있는지 모른다. 신규 설치,호스트 기능 활성화,호스트 계정·ACL·보안 변경이 필요하면 이 결정 범위를 벗어나므로 중단하고 정확한 추가 선택지를 제시한다. 정책상 허용된 방향을 선택하는 것과 실제 검증 성공은 별개다.

## 선택할 예외 D1-D5

| 항목 | 조건부 채택할 범위 | 유지되는 제한과 주요 비용·위험 |
| --- | --- | --- |
|D1 별도 환경|승인된 기존 hypervisor와 고정된 적법한 이미지로 Windows guest 검증1회 준비|호스트 원본·공유폴더 실시간 연결,네트워크·클립보드·드라이브/장치전달·워크로드가 사용할 broker 금지.환경·이미지 가용성 미확인.설치 허가 아님.|
|D2 guest 보안|그 새 guest 내부에만 제한된 실행 계정과 새 fixture/tool/output 접근권한 설정을 검증 대상으로 허용|호스트·원본·공유 데이터 계정/ACL 변경 금지.권한 상속·부모 폴더 삭제권한·자식/native 접근을 확인하기 전 실행 불가.설정 오류는guest 내부 보호를 무너뜨릴 수 있음.|
|D3 guest junction|정확한 manifest에 있는 directory junction만 같은 guest의 동일 fixture 내부 대상으로 허용|현재 호스트 no-link 유지.외부·원본·공유 경로,연쇄 junction,root junction,hardlink·파일 symlink 금지.생성과 변경은검증된준비단계에만한정.|
|D4 자원 예산|가상 환경1개,최대2vCPU·고정RAM4GiB·OS/tool32GiB+fixture4GiB=가상디스크용량총36GiB,세션900초 제안|기존fixture4GiB·일반파일128MiB·copy/최종검증600초 등 유지.워크로드합계2GiB·최대8프로세스.32livehandle의전체책임범위·강제상한이불명확하면Q0도실행불가.자원수치충분성은미검증.실제host출력root는별도구체화해야함.|
|D5 입력·증거 이동|별도로검토된읽기전용producer로정확한원본bytes/identity를묶고,guest완전정지후제한된비실행증거만회수하는절차준비|VM은hostproducer/parser를보호하지않음.고정된실행파일·동일handle검증·출력경로·제한된reader의독립검토필수.원본쓰기·데이터삭제·임의archive실행금지.|

이 조건부 채택은 **실제 계정·ACL 생성,guest 시작,fixture 복사,코드 실행,빌드 또는export 명령의 즉시 허가가 아니다**. 사용자 선택 후PM은 첫 단계의명세를완성하고별도검토·활성화게이트를적용한다. 검증 실패·필수 기능 부재·강제 종료 미확인 시자동대안전환·재시도·삭제없이중단한다.여섯generatedprefix전체쓰기를허용하지않고정확한파일목록정책을유지한다.

표를해석할때다음원문경계도모두유지한다. D1은정지후소유증거디스크를보존할수있는전용관리guest이며호스트사용자데이터·socket연결도금지한다. D2의신뢰된guestOS서비스쓰기는별도일회용OS디스크에한정하며워크로드권한과구분한다. D3는실행전자신의junction항목·대상·모든조상을봉인해야한다. D4의900초는부팅·정지를포함하고,워크로드2GiB는aggregate committed memory,소형capability worker는256MiB이하다. 호스트이미지의128MiB파일상한예외는인프라에만적용하며모든새이미지·증거는별도승인된단일호스트인프라root에한정한다. 그밖의기존경로·깊이·파일수·상한과상세검증기준은02보고서§5–6을그대로유지한다.

## 대안

- 추천:위 D1-D5를 **조건부 검증 방향으로 채택**하고첫읽기전용사전점검명세를준비한다.예외·환경가용성과예산이확정되기전에는실행하지않는다.
- 현정책유지:guest보안/junction등의예외를채택하지않고PROOF BLOCKED를유지한다.추가근거없는동일정적탐색은반복하지않는다.

AppContainer를호스트에설정하는대안은호스트보안예외가더크고,loader교체는도구·native호환성검증이더넓어이번추천에포함하지않는다.일반no-link계층해의존재는UNKNOWN이며불가능하다고단정하지않는다.

## 확인이 필요한 이유와 현재 경계

현재 AGENTS.md는 “원격 push, 배포, 사용자 데이터 삭제, DB 초기화, 계정·보안 설정 변경은 이번 작업에서 하지 않는다.”와 “요구사항을 크게 바꾸거나 담당 범위를 넘어야 한다면 확인한다.”를명시한다. D2guest내계정/보안과D3junction은기존정책에새예외를제안하므로일반적인계속진행지시만으로채택하지않는다. 이는실제도구승인거절알림이아니라검토된정책선택이다. 이번작업에새권한차단은없다.

현재D1-D5 UNADOPTED,no-link/junctionUNADOPTED,NOT_MATERIALIZED,executionGo=false,PROOF BLOCKED,12AC NOT_RUN,Phase1/2 ACCEPTED·Phase3 IN_PROGRESS를유지한다.03/04/08완료작업은재개하지않고사용자결정전어떤qualification도새로배정하지않는다.새자동화·Commit·Push없음.

## 고정 승인 증빙

- 설계 `.orchestration/reports/ARCH-DESKTOP-ISOLATION-ROUTE-001-02.md`:SHA2568e75bb8631fde40148d114473fbe948804519177a2f652275173041a384d55c2.
- 독립보고서 `.orchestration/reports/REVIEW-DESKTOP-ISOLATION-ROUTE-001-08.md`:SHA256b9a31b49476374253b68c51318b42722dcc580e6817d51759b0a7f311fdbb490,20737bytes.
- 독립인계 `.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-ROUTE-001-08.md`:SHA256d9cbef7a925a28236b9d056f9a56d7da8f18bdb4c2481e29dfca973f0c551e30,7370bytes.

PM은새독립최종문서와hash를확인했다.최종08turn01a0fcff-cebd-7620-bf75-b5bc6b860bb9 completed/errornull/idle도확인했으며초기dispatchturn과구분한다.독립검토requestedAstra/high,난이도상,actualunverified.정적승인·메시지전달·PM접수·사용자선택·후속실행은각각별도기록한다.
