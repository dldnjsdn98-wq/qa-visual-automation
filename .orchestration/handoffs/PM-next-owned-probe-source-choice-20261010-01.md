# PM 1회 판단 — 지정 probe 자식 프로세스 소유권·종료 감독 소스

Root C:/Dev/qa-visual-automation. PM requested gpt-6-astra/medium, actual unverified. 2026-10-10 KST. 완료 binding/guard/collector/review를 다시 배정하지 않았다. NB01은 비차단 역사 주석이며 이번 판단 사유가 아니다.

## 최신 근거와 단일 추천

현재 master의 windows_precreate_binding은 DONE_ACCEPTED_SOURCE_FAKE_WINDOWS_BINDING_ONLY, live_authorized=false다. 정확 worker/ocr/preparation_windows_binding.py의 _PopenRuntimeOps/run과 기존 활성 인계의 범위를 대조했다(6f3caf). 현재 구현은 direct child 출력만 수집하고 ownership/termination을 항상 UNKNOWN으로 남긴다. BoundedRuntimeReader는 두 값이 CONFIRMED가 아니면 정상 JSON도 관측 Fact로 채택하지 않는다. 따라서 지정 Python 사실을 향후 유효하게 수집하려면 이 결과 소유권 경계가 실제 미완료 연결점이다.

추천 한 가지: **향후 새로 만드는 지정 probe 자식만 관리하는 소유권·종료 감독 모듈의 소스와 fake 시험 준비**. 현재 접수한 binding의 결함 수정이나 재리뷰가 아니라 별도 새 구현 delta다. 단순 UNKNOWN→CONFIRMED 치환은 금지한다.

기존 승인 소스 범위는 버전/아키텍처 및 경로 존재/link/identity 읽기다. 자식 트리 격리·수명 관리·취소 결과 의미를 추가하는 것은 이 읽기 구현보다 넓고, 기존 인계는 cleanup/retry를 제외했다. 따라서 지금 기존05를 자동 재개하지 않는다. 조율자가 아래 좁은 소스 범위 선택을 제시할 수 있도록 준비만 한다. 현재 권한 안에서 반드시 해야 할 미완료 수정은 확인되지 않았다.

## 선택 범위와 완료 조건

대상은 프로젝트의 정확 지정 .venv/Scripts/python.exe -I -S probe로 새로 생성할 자식뿐이다. 기존·다른 소유자 프로세스 검색/연결/종료는 설계에서 제외한다. 소스는 Windows Job Object 등 구체 소유권 방법, 생성·귀속·실행 순서와 실패 시 미확인 상태, 제한된 stdout 반환 및 시간 초과/취소 요청/관측된 종료를 분리해 구현한다. 특정 Windows 방법의 타당성은 구현·독립 검토에서 확인할 사항이며 현재 작동을 단정하지 않는다.

최소 제출은 기본 비활성 새 모듈, OS/process 전부 fake로 주입되는 시험, 권한/소유권/종료 상태 전이와 동시성·실패 증거, 정확 source/test pins다. 소유권 확보 실패, 출력 상한/timeout, 취소 실패, 종료 미확인, 핸들 정리 불확실을 fail-closed로 다루고 관측 전 CONFIRMED를 만들지 않는다. 완료 조건은 새 기능의 source+fake 독립 수락이며 실제 probe 실행이나 전체 트리 완전종료 보장 인증이 아니다.

이 선택으로 실제 process/Job API 호출, probe 시작·종료·조회, 설치/DB/Docker/모델 접근을 허용하지 않는다. 기존 binding/collector/guard 통합, 전체 quiescence 증명 또는 실제 실행 capability 발급도 자동 포함하지 않는다. 구체 integration contract delta가 필요하면02에 그 차이만 전달하고 독립08 검토 후 별도로 판단한다. 기존 잔존 child UNKNOWN은 새 모듈로 소급 해결하지 않는다.

위험: 잘못된 소유권/취소 설계는 미래 실행 시 다른 프로세스에 영향을 주거나 자식을 남길 수 있다. fake PASS는 Windows ABI·프로세스 트리 격리·취소 성공의 실제 증거가 아니다. 코드 단계에서 이 구분을 유지하고, 실제 실행 전 정확 packet/명령/pins/횟수/위험/회신방법을 별도 검토해야 한다.

승인 후 제안 소유자05 OCR-001, 상/gpt-6.1-sol high(소유권·동시 종료·증거 불확실성); 필요 최소02 delta, 기존08 독립 검토. 현재 배정0, 신규 claim 활성화0. 시험은 새 목적의 project.venv pure fake 필요1/max2, 실제 API 호출0. 현재 source tests/196PASS는 역사로 보존한다.

## 조율자용 선택 문장 — 아직 사용자에게 발행하지 않음

“다음으로 지정 Python 확인용 자식 프로세스만 소유·종료 확인하는 감독 기능을 소스와 가짜 API 시험까지만 준비하는 것을 추천합니다. 잘못된 감독 코드가 향후 다른 프로세스에 영향을 주거나 자식을 남길 위험을 검토하며, 지금 실제 프로세스 조회·시작·종료나 설치는 하지 않습니다. 이 소스 준비 범위로 진행할까요?”

앞선 `소스 준비 진행`은 읽기 binding 소스 승인이고, 이 감독 범위 선택은 아직 확인되지 않았다. 같은 선택이 이미 안내됐다면 재질문하지 않는다. 조율자가 실제 새 사용자 조치 요청을 제시할 때 qa와 후속 지시갱신을 PAUSED로 전환하고 회신을 기다린다. PM은 이번에 사용자 질문/자동화 변경/역할 배정을 하지 않았다. Phase3 IN_PROGRESS/fullQ0 NO_GO/product12AC NOT_RUN/live0/과거 UNKNOWN·consumed와 삭제 정책을 유지한다.
