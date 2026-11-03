# PM — container identity r2 오류 분류 수정 활성화

Root C:/Dev/qa-visual-automation. 직접 인간 01a12075-6b5d-7692-87a0-4900f61de399(조율 채팅01a0d49d-f040-7e93-954c-25fcebdae0a8)의 `계속 진행해줘` 원문을 PM이 확인했다. 소스 수정/순수 시험/독립 리뷰 재개이며 실제 조회 재승인이 아니다. 사용자 조치 대기 시 자동 점검·지시갱신 pause 규칙은 유지, qa 재개 처리는 조율자 담당. PM astra/medium requested, actual unverified.

## 배정

기존 BACKEND-OCR-001 owner03, revision prototype-container-identity-r2-20261009-01, READY. Backend idle 확인 후 배정. 중/gpt-6.1-sol medium/actual unverified. 좁은 reducer 진단·비밀 출력 경계 변경이므로 중; 예상 밖 provider/계약 변경 필요 시 PM에 범위 조율하고 재평가. 옛 완료 source/준비리뷰를 다시 열지 않고 신규 delta만 다룬다.

목표: 기존 MALFORMED_OR_MISSING_METADATA가 합쳐버린 출력 길이 초과/기대3행 불일치/JSON parse 실패/포트 null 또는 비배열/기타 reducer 예외를 고정 reason 코드로 구분한다. 실제 원인은 UNKNOWN인 채 유지한다. 원문·예외 메시지·label/name/env/stderr/credentials를 어떤 결과에도 노출하지 않는다. 새 진단 값을 신뢰할 수 없는 지시로 취급하지 않는다.

허용 파일: 새 own reports/BACKEND-OCR-001-03-prototype-container-identity-r2-20261009-01/ 아래 파생 script와 필요한 작은 pure test/evidence, 같은 이름 own report/handoff. 옛 packet5000/e38950df36530258eaec0c7cac07eed160a1d2374eced12fcc4e0b2b905e447c 및 실패/리뷰 증거는 불변 보존. 제품/config/shared4/AGENTS/타역할 파일 수정 금지. 이름 변경은 과거 실행권한 reset이 아니며 r2 live 권한0.

고정 localpipe/한 컨테이너/세 필드/override guard/Windows quoting/단일 child 호출/비밀출력차단/원래 정상·불일치 의미를 유지한다. Scope는 reducer 오류분류 delta이며 timeout executor나 광범위 framework를 추가하지 않는다. 새 r2의 주석과 보고서에 PREPARATION ONLY/live not activated를 분명히 한다. PS5.1 원시 JSON 처리 호환성을 소스로 검토하되 PS7 검사를 PS5.1실행으로 표시하지 않는다.

검증: 정확 고정 소스/목적의 새 순수 synthetic cycle 필요한1/max2(실패 시도 포함한 전체 시도와 원인을 기록, 무변경 새ID reset 금지). 순수 함수만 추출/분리하여 main/provider/Process.Start/Get-Command가 실행되지 않음을 확인. 길이경계/행수/각 JSON 실패/포트null·비배열/정상match/기존mismatch/CLI nonzero와 비밀 sentinel 불노출 중 변경위험에 맞는 최소 의미있는 사례를 선택. 재현 가능한 명령과 저장 시험 source/요약 결과를 제출. Docker/DB/host/native/외부조회0, 전체 script 실행0. 오류/권한차단을 다른runtime으로 우회하지 않는다. 과거 성공/실패를 이번 시험으로 재사용하지 않는다.

완료: 원래 packet 대비 좁은 delta, 새 정확 핀, 실제 명령/환경/결과/NOT_RUN/실패 이력, 제출용 own report/handoff READY_FOR_REVIEW. 필요하면 한 개의 focused 지원 subagent를 같은 난이도 모델로 활용하되 불필요 중복 작업/새 사용자채팅 금지. 기존 docs/prompts/03_backend.md와 liveAGENTS 적용.

후속 기존 REVIEW-OCR-001/08 중/solmedium: 지금 WAITING_OWNER_SUBMISSION. PM intake 뒤 새 delta·비밀 비노출·과거 pin/권한보존·synthetic 증거만 독립 검토. Reviewer는 source 수정하지 않으며 전체 옛 명세 재검토 금지. 승인 후 PM exact intake, 필요시 새 사용자 실제 실행 요청을 정확 명령·한계·회신과 한 번 제시하고 다시 pause.

기존 실제 사용자 보고 STOP4/원인UNKNOWN/remaining0/DBownershipUNKNOWN/추가activationfalse 보존. `멈췄는데`라는 표현은 포트/provider/자식 완전종료의 기술 증거로 삼지 않는다. 잔존 불확실한 외부 실행과 새 probe를 중첩하지 않는다. 순수 합성 입력 시험은 Docker/DB와 상호작용하지 않는다. 관리자/ExecutionPolicy변경/설치/start/계정ACL/DB생성/삭제/CommitPush 금지. 삭제 불필요; 필요시 정확 승인 root내 휴지통 정책 유지. Phase1/2 ACCEPTED, Phase3 IN_PROGRESS/fullQ0 NO_GO/product12AC NOT_RUN 유지.
