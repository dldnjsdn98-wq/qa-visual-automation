# PM01 — 초기형 실제 개발 병렬 착수

Root C:/Dev/qa-visual-automation. Revision prototype-first-cut-20261009-01.
새 직접 사용자 메시지01a11f6b-ad69-7361-bc7e-f9182dcbfa7e와01a11f6c-0e62-7bf0-9455-da5c6a16a9d0를 PM이 직접 읽었다. 원문과 정확 범위는 .orchestration/reports/PM-prototype-first-cut-20261009-01/user-authority.json 및 live AGENTS에 기록했다.
전체 Phase3 ACCEPTED 전에 OCR 포함 Windows 초기형의 실제 작은 개발 단위를 우선 착수한다. 기존 추가1회 질문은 SUPERSEDED이며 다시 묻지 않는다.

## 공통 실행·검토 규칙

같은 고정 소스 수정본/같은 검증 목적의 한 사이클 기본1회·최대2회. 실행 명령·환경·목적·source version·cycle count·결과를 기록한다. 과거 검사 결과는 이번 PASS로 기록하지 않는다.
변경 없이 rename/새grant로 카운터를 늘리지 않는다. 실제 권한 차단은 반복·우회하지 않는다. 잔존 프로세스 소유/종료가 불확실하면 중첩 실행하지 않는다. 환경·사용량 실패는 모델 역량 부족으로 취급하지 않는다.
과거 관리 실행기/조회/395970/폐쇄trial의 CLOSED/noRetry/noReset/UNKNOWN은 역사로 보존하고 해당 명령을 재생하지 않는다. 새 초기형 개발 시험과 별도로 구분한다.
fullQ0 NO_GO, native qualification, Phase3 ACCEPTED와 초기형 기능 구현/소규모 시험을 혼동하지 않는다. mock 계약/화면 테스트는 실제 OCR 결과/qualified profile/제품 AC PASS가 아니다.
필요한 설정이 있으면 프로젝트 파일·기존 지정 증거로 confirmed/UNKNOWN·정확 항목·목적·방법·위험을 PM에 전달한다. 설치·보안/ACL/계정·대체 runtime·hostprobe는 임의 수행하지 않는다. 이를 모든 UI/순수 로직 구현의 blanket blocker로 삼지 않는다.
문서는 문제나 실제 API/설정 영향이 있을 때 필요한 delta만. 이전 완료 명세/실행기 리뷰 반복·새chat/TaskID 없음. PM 공유4 단일 writer, owner 보고서와 사용자 변경 보존.
각 역할은 disjoint 실제 코드/테스트 단위를 서브에이전트에 병렬 위임할 수 있다. 작업 단위 위험으로 sol xhigh/high/medium/low 명시, actual 증거 없으면 unverified. 임계 선행 작업은 직접 처리하고 완료 지원을 재사용·종료한다.

## READY 역할과 파일 소유권

### 04 — FRONTEND-OCR-001 / 중 / gpt-6.1-sol medium

목표: 현재 React/Next 화면을 초기형 작업 흐름으로 바로 사용할 수 있게 구현한다. 이미지/메타데이터 선택→Expected Strings 확인→OCR 실행 요청→처리상태/결과/실패/미준비 확인을 한 흐름으로 연결한다. 현재 OCR UI 제출과 기존 API 타입/함수를 먼저 읽고 필요한 실제 기능 차이만 고친다.
범위: 기존 frontend/lib/types.ts,api.ts,navigation.ts, components/screenshots.tsx,workspace.tsx, app/globals.css, tests/api.test.ts,components.test.tsx,integration/contract.test.ts 및 tests/frontend/run_integration.py. 필요한 신규 prototype UI 컴포넌트/표준 Next route는 frontend/ 안의 disjoint claim으로 own report에 기록하고 backend/worker/PM 파일은 수정하지 않는다.
dependency: Phase2/기존 OCR API 계약 승인 + 새 초기형 개발 우선 직접 지시(충족). UI·contract 테스트는 Backend/OCR 최종 qualification과 독립 진행. 실제 end-to-end는03/05 matching readiness 후에만.
공유 package.json/lock/common 컴포넌트는04 단독 소유, 필요한 실제 변경만 한다. 신규 패키지 설치·외부 native shell runtime 획득은 실행하지 말고 정확 필요를 보고한다. 기존 frontend source를 사용한 개발 초기형과 브라우저 없는 설치형 Windows 배포 완료를 구분한다.
완료: 실제 코드 제출, synthetic component/API flow 검증, 타입검사, 실행 가능한 기존-tool 개발 안내, OCR 미준비/오류/결과 상태의 진실한 화면. 단순 디자인 계획으로 끝내지 않는다. 빌드/실제 브라우저 검증은 변경 위험·설치된 도구 확인에 맞춰 짧게 수행하고 NOT_RUN 이유 구분. 운영 static-export proof/물리 dependency copy/native packaging은 기존 BLOCKED 범위로 보존한다.
검증: 변경된 UI 행동의 targeted Vitest + npm.cmd run typecheck. 필요한 build/dev preview는 cycle 기록과 새 범위로 구분하며 기존 dependency/install 상태가 미충족이면 source/tests 준비는 계속한다. 실제 API/OCR 부족은 UI synthetic PASS와 따로 보고.
난이도 근거: 승인된 API를 소비하는 유한 UI/상태 연결이며 DB/새 IPC 설계는 변경하지 않는다.

### 03 — BACKEND-OCR-001 / 상 / gpt-6.1-sol high

목표: 현재 구현된 OCR job/result API를 초기형에서 소비할 수 있도록 실제 startup/health/readiness/config/API 연결의 부족한 부분만 수정하고04에 연결 정보를 넘긴다. 기존 BACKEND-OCR source·보고서를 먼저 확인한다. 완료된 management wrapper/source reviews는 재개하지 않는다.
범위: backend/,tests/backend/; pyproject.toml·backend lock·alembic.ini는03 단독 소유이며 새 dependency 불필요하면 변경하지 않는다. frontend/와 worker/ocr/,worker/verification/은 수정하지 않는다. 신규 startup 안내/도구가 필요하면 backend/ 내부로 한정하고 별도 프로세스/DB 설치·서비스 등록·공유 DB migrate/reset은 하지 않는다.
dependency: Phase2/OCR API 계약 + 초기형 우선 직접 지시(충족).05의 현재 adapter/profile 준비 정보가 필요한 native 연동은 수신 후 필요한 정확 범위만 연결한다. 이것을 순수 API/설정/health 구현의 선행 blocker로 만들지 않는다.
완료: 실제 필요한 코드 delta 또는 기존 구현으로 실행 가능한 연결 확인, synthetic API smoke/regression evidence, 정확한 local origin/설정 키/선행조건 및 confirmed/UNKNOWN 환경 보고. 비밀 값은 출력하지 않는다. unavailable profile은 AVAILABLE/PASS로 위장하지 않는다.
검증: 변경된 API·readiness의 bounded synthetic targeted pytest, 새 목적/수정본/횟수 기록. 필요한 실제 DB test는 자신의 격리 synthetic resource와 기존 안전한 도구가 있을 때만; 사용자/공유 데이터에 실행하지 않는다. native harness/Q0/VM/hostquery/과거 실패명령 재시도 없음.
03/05 인터페이스는 기존 worker.ocr.adapter/worker.verification.adapter와 등록 schema/profile을 그대로 소비한다. unilateral 새로운 API/schema 계약 변경이 필요하면 실제 문제/최소 delta만 PM/02에 전달.
난이도 근거: 영속 job/result 원본 보존·경계/오류 상태 및 분리된 runtime 소비가 잘못 연결되면 데이터를 오인할 수 있다.

### 05 — OCR-001 / 상 / gpt-6.1-sol high

목표: 기존 Windows OCR profile/adapter/verification을 초기형 Backend에 연결 가능한 작은 단위로 다듬고03/04에 exact callable·schema·profile·준비/미준비 조건을 전달한다. 과거 qualification 증거는 재사용하며 전체 benchmark/정적 명세를 반복하지 않는다.
범위: worker/ocr/,worker/verification/,tests/ocr/ 및 기존 본인 격리 .pytest_cache/phase3-ocr-05/. pyproject/Backend/API/frontend 파일은 수정하지 않는다. 이미지·모델 원본/metadata/license/hash는 보존.
dependency: Phase2/OCR 계약 및 초기형 우선 지시(충족). 등록된 현재 Windows profiles와 기존 submission을 읽어 actual runtime evidence와 owner/독립 수락 차이를 구분한다.
완료: 필요한 실제 adapter/환경 readiness/실패 경로의 작은 source delta, bounded deterministic/adapter tests 및03이 소비할 exact 핸드오프. 이미 기능이 구현돼 있으면 불필요 코드를 쓰지 말고 실제 연결/시험 가능한 최소 단위를 확인한다. 실행 불가능한 상태는 정확한 dependency/설정 근거와 방법을 보고하고 순수 matching/adapter 수정은 계속한다.
검증: 관련 synthetic matching/adapter tests 우선. 실제 native OCR invocation은 등록된 해당 환경/profile/모델 준비와 기존 위험 게이트가 만족하는 exact 작은 test에만, 새cyclemax2/소유 프로세스·원본 보존 기록. 현재 fullQ0/native admission NOT_RUN/NO_GO를 임의 qualified PASS로 승격하지 않는다. 설치/모델 획득/대체runtime/hostprobe/VM 없음. 그 조건 미충족이면 actual inference NOT_RUN으로 보고하면서 코드·연동 준비는 제출한다.
난이도 근거: Unicode/text/bbox/confidence/95-85 판정과 실제/fixture 구분의 오류 영향.

## PM와 독립 Reviewer

03/04/05는 READY이며 지시 전달과 실제 착수·제출을 별도로 기록한다. 기존 Task의 과거 RFR/BLOCKED/모델/증빙은 before snapshot 및 prior 필드에 보존한다.
08은 이번 구현 제출 뒤 변경된 초기형 범위만 독립 리뷰한다. 현재 완료된 host/errors/binding reviews나 Phase3 전체 Review를 다시 열지 않는다. 제품 AC-P3-01..04/AC-DESKTOP-01..08은 실제 증거가 있을 때만 바꾸며 지금 모두 NOT_RUN 유지.
02는 구체적 계약 문제 발견 시 필요한 delta만 담당한다.06은 승인된 업로더 변경 근거 없으므로 DONE 유지.07/09의 이후 단계 전체 작업은 이번 초기형 구현으로 임의 활성화하지 않는다.
No Commit/Push/deploy/security/ACL/account/DB-userdata deletion/VM/operational copy-build. 삭제 불필요; 필수 내부 정확 대상만 휴지통/불가 보존, 외부 개별 허락.

