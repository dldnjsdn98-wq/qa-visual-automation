# 이미지 회복 단일 합성 시험 활성화

2026-10-30 Asia/Seoul. 기존 FRONTEND-OCR-001 /04. 중 gpt-6.1-sol/medium 요청, actual unverified. 10/30 사용자 자율개발 및 독립 계획 검토 조건에 따른 PM 내부 활성화다.

PM은 REVIEW-OCR-001-08-image-recovery-plan-20261030-01 report SHA256 0f3e7dad86809a2daf72718e18488b5b50481b2b7c8b4c1e76b50a58f386473d 및 handoff 8fd78d35681db6f12c97faf41ce197eb7688ed3c92567cdd82f65b2b7be838e9 전체읽기/hash 대조 후 ACCEPTED_SINGLE_SYNTHETIC_CASE_PLAN_WITH_CONDITIONS를 채택했다.

소유 파일: NEW frontend/tests/image-recovery.test.tsx 한 case 및 own 새 증거/report/handoff. 제품 소스 변경은 승인하지 않는다. 먼저 검토의 4조건을 모두 구현하고 고정 test/source hashes를 기록한다. 모의 API의 reject뿐 아니라 unexpected 호출 최종0, initial all/succeeded queries baseline, 정확 이미지 alert 안 retry 1click, pending effect 정리 시점, Blob A/B 각 revoke1과 최종2, expectations 유지, 실패 시 cleanup 후 globals 복원 조건을 지킨다.

정확 cwd C:/Dev/qa-visual-automation/frontend. 현재 프로세스 환경에서만 QA_API_BASE_URL=''로 고정하여 unit 분기를 선택한다(영구 환경 변경 없음). 명령은 npm.cmd test -- tests/image-recovery.test.tsx. 관련 typecheck는 npm.cmd run typecheck -- --incremental false. 이 목적의 Vitest 필요1/최대2, typecheck1회; 충분한 첫 PASS에서 멈춘다. 두 번째는 실제 시험 수정/분석 필요가 있고 첫 실행 종료가 확인된 경우만, 무변경 반복이나 기존 grant 재사용 없음. 각 실제 명령/입력 hash/시작·종료·exit/output/횟수 기록. 예상 밖 장기 실행이나 종료 UNKNOWN이면 중첩 실행하지 않고 보류 보고한다.

실제 권한 거부는 동일/대체 runtime 재시도 없이 중단한다. 기존 EPERM 소진 기록을 새 승인으로 소급 바꾸지 않는다. 설치·build·실제 browser/API/DB/native/host·삭제/ACL/push 없음. 현재 새 시험은 synthetic image event/Blob URL 수명주기 검증이며 실제 decoder/HTTP 수락이 아니다. 새 실패가 제품 결함을 입증하면 정확 근거·최소 변경 제안을 보고하고 해당 수정의 별도 검토를 받는다.

결과 제출 후 기존08 최소 독립 결과·시험소스 검토. Phase3 BLOCKED/actual02 NOT_AUTHORIZED/역사 UNKNOWN과 소진 권한은 유지한다. 기존 시험 전체 반복 없음, 새 채팅·중복 수행자 없음.
