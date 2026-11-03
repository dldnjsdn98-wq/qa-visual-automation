# PM01 — 실제 연동의 최소 준비 작업

2026-10-09, root C:/Dev/qa-visual-automation. 기존 prototype source/synthetic 수락과 결과 인계는 보존한다. 사용자 조율 채팅의 직접 요청 01a11fcb-901b-7813-8826-b9cc46bb41df `고마워 진행해줘`와 선행 환경 준비 설명을 PM이 읽어 확인했다. 이번 revision은 기존 BACKEND-OCR-001/OCR-001의 새 준비 범위이며 완료 소스 구현을 재개하지 않는다. 새 Task ID/채팅 없음.

## 작업과 소유권

| Task / 역할 | 지금 READY인 범위 | 의존성 / 완료 조건 | 검증 / 난이도·요청 모델 |
| --- | --- | --- | --- |
| BACKEND-OCR-001 /03, revision prototype-integration-preparation-20261009-01 | 명시된 프로젝트 DB/storage 설정과 기존 증거를 바탕으로 기존 데이터 충돌 없는 최소 개발 환경 준비안을 구체화. 실행 전에 필요한 정확 사용자 선택과 명령 순서, 검증 결과 회신 형식을 제공. 의미 있는 재사용 가능한 준비 구현이 필요하면 backend/ 안에서만 작성 | source/synthetic 수락 충족. 실제 DB target 선택·서비스·migration 실행은 별도 미충족. 완료는 구체 target/storage 추천, 기존값/UNKNOWN, 단계별 효과·위험·명령·후속 검증을 갖춘 제출 | 저장 자료/소스 검토; 새 순수 구현이면 필요한 합성 테스트 최대2. DB 접속·서비스·migration은 NOT_RUN. 중 / gpt-6.1-sol medium |
| OCR-001 /05, 같은 revision | 이미 존재하는 qualification/profile/lock/model 계약에서 첫 실제 OCR에 필요한 최소 runtime 준비 순서와 정확 지원 target를 선정. 기존 승인 payload 재사용 가능성·재검증 필요한 변경점과 첫 사용자 결정 구체화 | 완료 source/synthetic 보존. native inference/설치/다운로드/admission 발급은 아직 활성화하지 않음. 정확 필요 파일/버전/경로/수량/현재근거, 가능한 준비물과 실행 조건 제출 | 명시 저장 입력/소스만. native import·probe·실행 없음. 상 / gpt-6.1-sol high: 기존 qualification과 현재 runtime 불일치·실행 경계 |
| REVIEW-OCR-001 /08, 같은 하위 revision | 두 owner 제출 후 최소 독립 검토 대기 | 구체 제출·고정 입력·PM 접수 후 READY. 안전하게 전달 가능한 사용자 선택/명령인지 검토; 전체 제품 수락 아님 | 중 / gpt-6.1-sol medium, 실제 명령 실행 없음 |
| PM /01 | 공유4/모델정책/최소 준비 범위와 actionable 인계 통합 | 소유자 제출·독립 검토 후 기존 조율 채팅에 사용자 조치 한 번 전달 | 요청 gpt-6-astra medium, actual unverified |

03은 backend/ 및 자기 보고서·인계,05는 worker/ocr/ 및 자기 보고서·인계만 쓴다. 공통 파일과 .env/Compose/pyproject/lock/profile/admission은 동시 수정하지 않는다. 현재 비밀값·credential·QA 원본은 출력/복사하지 않는다. 필요하면 기존 역할이 명확한 비중복 측면 작업에 서브에이전트를 사용하며 난이도 모델표를 따른다. 별도 새 사용자 채팅은 만들지 않는다.

## 실행 경계와 다음 단계

지금은 저장된 설정/증거에 근거한 준비 범위다. 새 hostprobe/VM/서비스시작/migrate/설치/native추론/보안ACL/계정/push배포/삭제를 활성화하지 않는다. 거부된 plan 파일은 재작성하지 않는다. 권한 차단은 재시도·우회하지 않고 근거를 남긴다. 삭제를 필요 없이 시작하지 않으며 필요 시 내부 정확 승인 대상 휴지통, 외부는 별도 사용자 허락 규칙이다.

명령을 작성했다는 이유로 실행됐거나 검증됐다고 표시하지 않는다. 기존 시험을 이번 준비의 시험으로 재귀속하지 않는다. 새 검증은 고정 소스·목적 한 사이클 필요한1/최대2, 잔존 불확실 실행에 중첩 금지. 실제 부족한 사용자 선택을 먼저 최소화하고 실행 가능한 구체 내용으로 보고한다. UNKNOWN 목록만 반복하거나 완료 명세를 다시 작성하지 않는다.

두 준비는 독립적으로 병렬 가능. 사용자가 지정한 개발 DB와 원본 저장소를 먼저 고정하고, native qualification/runtime/model/admission 준비의 가능한 경로를 이어간다. API→원본/메타데이터→Expected→OCR→Web의 실제 확인과08독립 수락은 별도 후속이다. Phase1·2 ACCEPTED / Phase3 IN_PROGRESS, fullQ0 NO_GO / 제품12AC NOT_RUN / aggregate REVIEW-OCR-001·PROOF BLOCKED 유지.

전달·실제착수·완료는 별도 기록. 기존 UI43 PASS 한정 권한은 소진됐고 폴더전체 권한 회복 근거가 아니다. Commit/Push 없음. branch/commit null.
