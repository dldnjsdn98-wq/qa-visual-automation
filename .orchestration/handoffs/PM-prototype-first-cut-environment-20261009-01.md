# 초기형 개발 환경 — 확인값과 남은 준비

2026-10-09 / PM01 / root C:/Dev/qa-visual-automation. prototype-first-cut-20261009-01.
Owner03/04/05 최종 보고서를 PM이 전체 읽고 source/pair bytesSHA를 대조했다. 아래 환경 관측은 각 owner의 지정 자료 확인이며 PM의 설치·서비스·native 실행 결과가 아니다. 승인된 작은 소스 구현과 전체 native/fullQ0 수락은 구분한다.

| 필요한 항목 | 현재 확인된 증거 | 다음 준비와 영향 |
| --- | --- | --- |
| Frontend 합성 시험 실행 | 최종 typecheck PASS. runner loader는 require-is-not-defined, default loader는 spawn EPERM. 사례 실행0, U1 최대2 소진 | 현재 소스 독립 리뷰 이후, 정확 default Vitest 명령의 일반 개발 환경 자식 프로세스 실행에 대한 별도 disposition이 필요. 재시도·ACL/보안 변경·runtime 교체를 수행하지 않았다 |
| API/DB | 프로젝트 .venv에서 합성 API 검사는20 PASS. 실제 DB 접속·현재 마이그레이션·서비스 상태 UNKNOWN | 승인된 개발 DB를 명확히 정하고 기존 .env/UTF8 설정과 현재 schema를 맞춘다. migration은 선택 DB에 쓰므로 대상 확인 전 실행하지 않는다 |
| Native Python/OCR | project pyvenv.cfg3.12.10; 과거 qualified tuple3.12.14. numpy/RapidFuzz/PaddleOCR/PaddlePaddle/PaddleX/OpenCV dist-info 없음(05 확인) | 기존 Windows hash-lock/offline payload와 정확한 reviewed target 환경으로 준비해야 함. metadata 부재는 의존성 준비 부족의 근거이며 DLL/inference health 검사는 NOT_RUN. 임의 최신 설치·fallback 없음 |
| 모델·cache | QA_OCR_MODEL_ROOT와 PADDLE_HOME 미설정, 실제 모델 위치·무결성/cache UNKNOWN | 승인된 immutable 모델 root의 선택6file sizeSHA 및 격리cache 필요. 다운로드/모델 대체/ACL 변경 없음 |
| Admission/API와 runner | QA_OCR_ADMISSION_PATH, QA_OCR_ADMISSION_SHA256, QA_OCR_WORKER_TARGET, QA_OCR_RELEASE_ID 미설정(03 process-presence 확인) | 검증된 정확 profile/release/target의 외부 assertion을 API·별도 supervised runner가 동일 소비해야 함. 단순 AVAILABLE/ready는 현재 native 실행 증거가 아니며 가짜 assertion을 생성하지 않는다 |
| Phase 계획 파일 편집 | docs/phases/ocr-desktop-first-cut.md WriteAllBytes1회 access denied. IsReadOnly False, 원인 UNKNOWN | 원본·snapshot 보존, 재시도/우회/ACL 변경 없음. latest liveAGENTS/directauthority/activation 우선으로 구현 계속. 해당 정확 파일의 편집 경로 disposition은 별도 |

Frontend 원문 대상 명령(cwd C:/Dev/qa-visual-automation/frontend):
`npm.cmd test -- tests/prototype.test.tsx tests/components.test.tsx tests/api.test.ts`
원문 요점: `[plugin externalize-deps] Error: spawn EPERM` at Vite optimizeSafeRealPathSync/ChildProcess.execFile loading vitest.config.mts.
목적: 신규4 UI사례와 기존 components/API 회귀. 위험: local test child processes와 ordinary tool caches. 자동승인 검토 거절 증거가 없으며 실제 process permission failure로 기록한다. 현재 명령은 사용자 실행 지시가 아닌 차단 대상 정보다. 독립 리뷰/추가정확실행선택 전 실행하지 않으며 기존U1카운터를 초기화하지 않는다.

문서 편집 차단 정확 대상:
C:/Dev/qa-visual-automation/docs/phases/ocr-desktop-first-cut.md
`[IO.File]::WriteAllBytes($pmPlan,$pmNewBytes)` → `Access to the path ... is denied.`
원본7045 bytes/SHA256edd9b6f01138a031aa66132cf942d11cbbe2fd07240afb7b92bf04de83ba5f5f. 목적은 초기형 우선/max2 순서를 반영하는 문서 delta였으며 파일 내용은 바뀌지 않았다.

기존 실제 개발 안내는 backend/README.md와 FRONTEND-OCR-001-04-prototype-first-cut-20261009-01.md에 있다. API8001/UI3001/CORS와 NEXT_PUBLIC_API_BASE_URL은 source 설정 확인값이며 실제 서비스 가동 확인이 아니다. 현재 source review와 순수 구현을 unrelated 환경조사로 막지 않는다. 현재 단계에서 실제 DB migrate/서비스 launch/native package install/VM/보안·계정/삭제/CommitPush/build배포를 실행하지 않았다.

증거: .orchestration/reports/{BACKEND-OCR-001-03,FRONTEND-OCR-001-04,OCR-001-05}-prototype-first-cut-20261009-01.md 및 PM-first-execution-route-20261009-01의04-05-owner-intake/03-intake-review-start receipts. PM 저장자료 시험은 제품 시험 재실행이 아니다. Phase1·2 ACCEPTED, Phase3 IN_PROGRESS, fullQ0 NO_GO, 12AC NOT_RUN 유지.

다음 순서: 제출3slice 독립검토 → 필요한 실제수정/증거문제만 담당owner에게 반환 → 정확 개발환경/시험 disposition → 그 환경의 실제 API/이미지/metadata/OCR 흐름 확인 → independent behavior review. native qualification/fullQ0와 Windows 설치형 package proof는 각 증거가 갖춰질 때 별도 처리.

