# PM — 별도 CPython3.12.10 OCR 후보 준비 활성화

Root C:/Dev/qa-visual-automation. PM 직접 조율 채팅01a0d49d-f040-7e93-954c-25fcebdae0a8의 직전 질문 msg_0e88c6c68cc94110016ac8d92512248191978d205bafacacec와 인간01a12096-a6f6-7150-a22c-464483f63470 `넹`을 읽었다. 별도 후보 준비코드·합성시험·독립검토 선택 승인. 설치/실제OCR/차단파일재접근/DB조회 제외가 명시됨. 기록된3.12.10은 현재 실행version/AMD64확인값이 아니다. PM requested gpt-6-astra/medium, actual unverified.

## 02 우선 배정

기존 ARCH-OCR-001, owner02, revision prototype-ocr31210-candidate-20261009-01, READY. 기존02 latest turn completed/notLoaded로 진행중 중복없음 확인. 상/gpt-6.1-sol high requested, actual unverified. 새candidate와 기존qualified profile/available/admission의 혼동은 실제 잘못된 실행·수락으로 이어지므로 상; 단순 서식 편집은 포함하지 않는다.

목표: 이미 선택용 준비안이 수락된 CPython3.12.10 WindowsAMD64 별도 후보의 **작은 새 계약 delta와 05가 구현할 순수 guard 입출력 계약**을 고정한다. 기존계약 전체/Q0 명세 재작성 금지. 참고: PM-prototype-next-work-audit-20261009-01.md, OCR-001-05-prototype-integration-preparation-20261009-01 및 REVIEW-OCR-001-08-prototype-integration-preparation-20261009-01 report/handoff. 저장된 profile/schema/registry 소스와 관련 lock/manifest만 최소 읽기; 기존74wheel 다시 inventory/hash하거나 차단모델/archives를 읽지 않는다.

02 소유권: 새 docs/architecture/ocr31210-candidate-preparation-20261009-01.md + own report/handoff. 필요시 작은 계약 예시는 문서에 포함. 기존registered profile/qualification/worker registry/API/schema를 수정하지 않는다. 기존3.12.14 profile ID/digest/history 불변. 새candidate 식별자와 desired runtime조건은 명확히 정하되 validated qualification/AVAILABLE/admission으로 등록하지 않는다. 파일생성 차단시 우회/같은호출반복 없이 정확원문을 PM에 보고하고 가능한 독립 범위만 계속한다.

필수 구현가능 계약:
- 후보의 고정 expected interpreter/platform 및 후보 절대root 제안(기존05제안 경로 활용), 기존project/historicalruntime·QA·DB 보존 경계.
- supplied evidence의 observed/UNKNOWN/denied/missing 구분. 순수 evaluator가 파일·host를 직접조회하거나 caller주장을 authenticated proof로 승격하지 않도록 명시.
- root containment/no-link/fullancestor/targetabsence/collision/version·arch mismatch/lock-wheel expected pins/cache-scratch 분리의 fail-closed 입력·reason·출력 규칙. UNKNOWN일때 진행불가. 실제 경로부재/성공을 추정하지 않는다.
- future creation/install success·failure gating 및 partial candidate 보존, 다음행동이 자동실행되지 않는 plan결과. 계획검증PASS와 설치·native·admission·제품수락 구분. 현재 설치명령 실행기를 구현하라는 요청이 아니다.
- 05가 fake입력만으로 구현할 수 있는 작은 deterministic 자료형/함수행동/최소 경계사례. 새 일반 실행framework/정책완화 금지.

완료조건: 정확새ID/범위/변경점/파일claim/05완료조건/검증oracle/명령효과한계가 담긴 실행가능한 인계, own report/handoff+pins READY_FOR_REVIEW. 계약 자체는 저장근거 정합검사로 충분하며 불필요 pure시험 없음. 필요한 focused지원1개는 동일 난이도규칙으로 활용가능, 새사용자chat/중복작업없음. liveAGENTS/role02 적용.

## 종속 배정 (현재 비활성)

기존 REVIEW-ARCH-OCR-001/08: 02제출뒤 좁은 새 계약 delta 독립검토, 중/solmedium 권고. 이는 완료전체계약 재검토가 아니며 기존 승인계약 선행조건을 지키는 최소검토다. PM 계약채택 전05구현활성화없음.

기존 OCR-001/05: 채택된 delta에 따라 worker/ocr/의 새 pure 준비guard와 tests/ocr/의 좁은 합성시험만 구현. 소유파일 exact claim은 계약접수뒤 PM이 확정. 상/solhigh 권고(경로/기존runtime보존/실패단계 가드 위험). native/installer/host import가 없는 pure입출력 분리. 고정소스·목적 필요1/max2, 실패도기록/무변경reset없음. observed 입력을 production증거로 만들지 않음.

기존 REVIEW-OCR-001/08: 05제출뒤 구현·pure증거 독립리뷰, 중/solmedium 권고; PM exactintake로준비수락. 모든 requested/actual 분리; 지금05/08 중복배정없음. 기존ID만재사용, PM공유4단독writer.

## 금지·보존

설치/download/venv생성/modelcopy/차단파일·archive재접근/native/host/Docker/DB조회/start/계정ACL/관리자ExecutionPolicy/삭제/push배포 금지. 파일쓰기·순수시험은 승인범위 안에서 수행하되 실제 차단우회금지. 소진grant/oldSTOP4causeUNKNOWN/childterminationUNKNOWN/DBownershipUNKNOWN/remaininglive0 보존. 74wheel과immutable3.12.14 기록을 currentnativePASS로 재분류하지 않음. Phase1/2ACCEPTED,Phase3IN_PROGRESS/fullQ0NO_GO/product12ACNOT_RUN 유지. 새사용자조치가 필요하면 PM이정확범위로조율채팅한번안내하고qa/지시갱신pause;자동화재개는조율담당,PM이변경안함.
