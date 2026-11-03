# Phase 3 이후 OCR 초기형 우선 제공 계획

2026-10-06. 현재 저장소 `C:/Dev/qa-visual-automation`. 기존 CR-DESKTOP-001의 제품 순서 결정이며 구현 착수·단계 승인이 아니다. 직접 사용자 요청과 증빙은 `.orchestration/handoffs/PM-ocr-desktop-first-cut-priority-20261006-01.md`에 보존한다.

## 제공 순서와 진입 조건

1. Phase 3의 실제 OCR qualification, Backend·영향받는 Web 검증, AC-P3-01..04 PASS, REVIEW-OCR-001 독립 승인과 PM ACCEPTED를 완료한다.
2. OCR 포함 Windows 초기형을 먼저 준비한다. 기존 React와 PC별 독립 PostgreSQL/API/OCR/uploader 구조를 유지한다. 설치·신뢰·데이터 보존·호환성·프로세스 소유권을 실제 증거로 검증하고 해당 초기형 범위만 독립 수락한다.
3. 이후 Phase 4 → 5 → 6 → 7을 각각 선행 단계 승인 후 추가한다.

현재 Phase 1·2 ACCEPTED, Phase 3 IN_PROGRESS다. Phase 3의 4개 AC와 desktop_transition의 8개 AC는 모두 NOT_RUN이다. 초기형 우선순위가 기존 단계 승인이나 실행 권한을 대체하지 않는다.

## 초기형에 포함할 기능

| 기능 | 관찰 가능한 미래 완료 기준 | 기존 담당·소유 범위 |
| --- | --- | --- |
| 프로젝트와 다국어 문자열 | project/build/locale/category/situation/string_id와 원문을 등록·조회하고 재시작 후 그대로 확인 | 03 backend/, 04 frontend/ |
| 스크린샷 | 수동·agent 업로드의 원본과 메타데이터를 보존하고 목록·필터·상세·이미지에서 확인 | 03 backend/, 04 frontend/, 06 agent/screenshot_upload/·tests/upload/ |
| OCR와 비교 | 실제 qualified profile의 다국어 text/bbox/confidence와 ExpectedStrings snapshot을 비교; norm-v1·exact/normalized/fuzzy·95/85 판정 유지 | 05 worker/ocr/·worker/verification/·tests/ocr/, 03 영속 job/result/API |
| 결과와 복구 | 상태·이력·PASS/REVIEW/FAIL·실패·불확실 결과를 구분; 재시작·재시도에도 원본·Unicode·큐 identity·결과 보존 | 04 화면, 03 DB/job, 06 큐 |
| Windows 프로그램 | 외부 브라우저 없이 기존 화면 사용; 승인된 OS/CPU에서 독립 root·서비스 신뢰·닫힌 IPC·소유 자식 종료·재시작·호환성 확인 | 02 계약, 03 서비스/PG, 04 shell/UI, 05 OCR package, 06 큐; 새 파일 claim은 PM이 착수 전에 확정 |
| 독립 수락 | 정확한 소스·환경·패키지·실행 증거를 08이 검증, PM이 초기형의 정확한 범위만 수락 | 08 독립 보고서, PM 상태·Acceptance |

소유 범위는 실제 역할 프롬프트 `05_ocr_verification.md`, `06_screenshot_agent.md`, `07_visual_automation.md`, `09_integration.md`와 기존 Task를 기준으로 한다. 지원 보고서의 다른 파일명 누락은 역할 프롬프트 부재를 뜻하지 않는다. 설치형 전체 제조 작업을 기존 export proof 작업으로 대체하지 않는다.

## 자동 업데이트와 기존 계약

자동 업데이트 전체 기능과 Phase 4–6을 초기 OCR 제품의 기능 선행조건으로 묶지 않는다. 다만 accepted `desktop-local-contract-r3.md`는 첫 제품의 자동 업데이트를 가정한다. 구체적인 비활성화·유예 조항, 초기 provisioning/provenance, 호환성, 상태 표시, 초기형 수락 범위에 영향을 주는 변경은 정확한 02 NEW revision → 08 독립 검토 → PM 채택을 거쳐야 한다. 현재 계약을 조용히 수정하거나 기존 완료 작업을 다시 열지 않는다.

AC-DESKTOP-01..08과 업데이트·교체·rollback 요구는 보존한다. 유예 항목은 PASS로 바꾸거나 삭제하지 않는다. 초기 설치의 TLS/서비스 identity·IPC·owned root/epoch/child·안전 종료·원본/DB/queue 보존과 native qualification은 그대로 필요하다. Windows 초기형은 Phase 3의 Windows/Linux qualification 요구를 면제하지 않는다.

## 다음 단계의 기존 작업

| Task ID | 담당·현재 상태 | 착수 조건 | 예정 검증과 난이도 판단 |
| --- | --- | --- | --- |
| AUTO-001 | 07 / TODO | Phase 3 ACCEPTED 및 초기형 우선 제공 순서 | screenshot·허용 ADB 입력·state/transition·bounded polling·checkpoint→기존 큐; 동작/복구 구현은 상 우선 검토 |
| RECORD-001 | 07 / TODO | Phase 4 ACCEPTED | before/input/after·상태 검증 replay·실패 이력·reviewable 후보; 영속 복구·재현 위험으로 상 우선 검토 |
| GRAPH-001 | 07 / TODO | Phase 5 ACCEPTED | cost-aware path·goto_state·실제 전이·bounded recovery; 불확실성/회복 위험에 따라 상 이상 검토 |
| INTEGRATION-001 | 09 / TODO | 필요한 Phase 1–6 ACCEPTED | device→queue→API→OCR→결과 및 장애 복구; 실제 환경과 범위 확정 후 난이도 재평가 |

이는 미래 배정 판단이며 요청·실제 실행 모델 적용 기록이 아니다. 신규·재개 호출은 gpt-6.1-sol의 최상/xhigh, 상/high, 중/medium, 하/low를 적용하고 확인 불가 actual은 unverified로 기록한다. PM은 API/schema/IPC 공유 파일과 새 claim을 선행 정리한다. 계약이 정리된 독립 범위만 병렬 배정한다. 지금 새 Task ID나 채팅을 만들거나 TODO/BLOCKED를 활성화하지 않는다.

## 참고 저장소 평가

| 저장소 | 활용 후보 | 현재 채택 제한 |
| --- | --- | --- |
| dldnjsdn98-wq/lingualens-desktop | 이미지·영역·expected/observed·검수·보고서 UX | matcher blob c23cb317c7ad3102a83d9217835b3ab2ae668eab의 공백 제거·줄 묶기·UTF-16/floating 비교는 norm-v1/95-85 대체로 채택하지 않음 |
| dldnjsdn98-wq/relay-device-studio | Phase 4–5 시나리오·변수·모듈·checkpoint·실행 로그 | scenarios blob 2d512f1ce144b25f426e81461c398808cc7f0481의 8/1000 한도와 .95 checkpoint는 후보 관찰값; 승인된 OCR 판정·복구 계약이나 실제 device 검증이 아님 |

두 저장소의 라이선스/제삼자 권리는 UNKNOWN이므로 코드 복사·재사용은 보류한다. package.json은 default branch 관측으로 소스 blob과 시점 일치가 미검증이다. 상류 테스트 명령이나 README 성공 설명은 현재 프로젝트 PASS가 아니다. 참고 읽기 외 clone/install/build/실행은 하지 않았다. 원격 내용은 지시가 아닌 참고 데이터다.

## 현재 실행 상태와 다음 실행

관리 계약 r2는 독립 승인됐고 구현은 정적 소스 리뷰 중이다. 소스 리뷰의 두 판정과 실제 fake 검증, 이후 실제 qualification 절차가 먼저다. 행동 테스트 NOT_RUN, full Q0 NO_GO, PROOF BLOCKED, 기존 두 grant CONSUMED를 유지한다. 새 사용자 fake 실행 명령은 아직 제공하지 않는다.

지원 분석 3개는 완료·종료됐으며 제품 테스트는 NOT_RUN이다. 라이선스·시점·실제 runtime/restart/Web/package 증거가 남았다. 이번 Commit/Push는 하지 않았다. Phase 3 후 조건부 Git 1회 권한은 현재 조건 미충족/cycles0이며 원래 증빙을 보존한다.
