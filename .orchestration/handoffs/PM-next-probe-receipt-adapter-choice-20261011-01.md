# PM 1회 판단 — 감독 결과와 runtime reader의 소스 연결

Root C:/Dev/qa-visual-automation. 2026-10-11 KST. PM requested gpt-6-astra/medium, actual unverified. 완료 supervisor/05/08을 재개하지 않았다. 정확 두 소스와 PM 활성 인계만 읽었다(c0c4a9); 시험/실제 조회/광범위 검색0.

## 판단과 좁은 결정 하나

추천: **감독 snapshot을 기존 BoundedRuntimeReader의 결과 형식으로 연결하는 별도 기본 비활성 adapter 소스와 fake 통합 시험**을 다음 범위로 선택한다. 전체 live 실행기나 전체 PRE_CREATE 통합이 아니다.

현재 BoundedRuntimeReader.read는 runner.run(request)의 정확8필드(request/stdout/exit_code/ownership/termination/output_complete/elapsed_ms/error_code)를 요구한다. 승인된 supervisor는 begin/poll/cancel/release와 stepwise snapshot을 제공하며 FAKE_JOB_API_TEST_ONLY provenance를 유지한다. 둘 사이에는 검증된 변환·연결이 없다. 필드 이름을 맞추는 것만으로는 fake 결과가 실제 관측처럼 취급될 위험이 있다.

기존 supervisor 활성 인계는 binding/collector/guard 통합을 명시적으로 제외했다. 따라서 이번에는 자동 배정하지 않는다. 현재 범위 안에서 새로 반드시 고칠 결함이나 미완료 단위를 확인하지 못했다. 새 delta는 이 결과 형식·provenance 경계 한 곳이며, 완료 명세 전체를 다시 작성할 사유가 아니다.

## 선택 시 범위·방법·완료 기준

- 별도 새 adapter에서 정확 요청/cycle/session과 snapshot을 결합하고, 제한된 fake supervisor 진행 결과를 reader가 소비할 형식으로 변환한다. 최초에는 explicit fake seam만, 실제 supervisor factory는 연결하지 않는다.
- 기본 비활성, 유한 poll/명시 실패 중단, 취소·부분 결과·timeout·미확인 소유권/종료는 UNKNOWN과 진단으로 보존한다. 적합한 정상 합성 결과만 fake reader 경로에서 소비한다. 자동 취소/종료/재시도/release 또는 새 process 생성 경로를 추가하지 않는다.
- 외부 결과에는 fake provenance, real_observations=false/live_authority=false 및 현재 전역 UNKNOWN을 보존한다. reader가 생성하는 OBSERVED 형태의 내부 합성 Fact를 현재 물리 관측으로 승격하지 않는다. 합성 표시 유실 시 실패해야 한다.
- 정상 요청, request/session 교체, 늦은 결과·부분 stdout, timeout/cancel/closure 불확실, provenance 유실, 기본 zero-call을 새 fake 통합 시험으로 검증한다. 기존 source/tests는 필요 없으면 불변, 정확 추가 파일 claim은 승인 뒤 PM 고정한다.
- 최소02 delta는 adapter 입력/출력·provenance 유지 규칙만 필요할 때 작성한다.05 구현,08 새 연결 범위 독립 리뷰,PM 채택 순서. 상 gpt-6.1-sol/high 권고: 합성 결과를 실제 증거로 오귀속할 실패 영향. 실제 적용은 증거 전 unverified. 새 고정 목적 pure 시험 필요1/max2, 과거 소진 주기 미사용.

위험: 잘못된 필드 변환·과거 snapshot 재사용·fake 표시 손실이 미확인 결과를 성공으로 보이게 할 수 있다. 그래서 이 단계에서도 실제 API/Job/launcher/조회/시작·종료/native/설치/DB/Docker/model 호출은0이고 live capability/사용자 실행 결정은 별도다. 이 소스 연결의 수락이 실제 패킷 준비 완료를 뜻하지 않는다.

## 조율자용 선택 문장 — PM은 아직 발행하지 않음

“다음으로 감독 모듈의 결과를 Python 정보 판독기에 연결하는 작은 adapter와 가짜 입력 통합 시험을 준비하는 것을 추천합니다. 합성 결과가 실제 관측으로 표시되지 않도록 검증하며, 실제 프로세스 조회·시작·종료나 설치는 하지 않습니다. 이 연결 소스 준비까지 진행할까요?”

새 선택을 사용자에게 실제 제시할 때만 qa와 후속 지시를 회신까지 PAUSED로 처리한다. 현재 PM은 질문/자동화 변경/새 역할배정0이며 no-user-action 상태를 임의 변경하지 않았다. 조율자의 이번 불필요한 과거 디렉터리 os error5는 별도 발견 이력이고 supervisor/runtime 결함 근거가 아니다. 해당 경로 검색·재접근·복구0. NB01과 완료 승인, UNKNOWN/consumed/live0/Phase3 IN_PROGRESS/fullQ0 NO_GO/product12AC NOT_RUN 보존.
