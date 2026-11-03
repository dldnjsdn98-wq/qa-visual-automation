# PM01 — 다음 실제 연동 단계의 선택

2026-10-09 / C:/Dev/qa-visual-automation. Owner03/05 제출과 독립08 판정을 PM이 접수했다. 두 준비안 모두 **ACCEPTED_PREPARATION_ONLY**, 선택용 blocking findings 없다. 현재 파일은 사용자 선택을 위한 인계이며 즉시 실행 지시가 아니다.

## 먼저 정할 한 가지

기존 데이터는 보존하면서, 이 PC의 기존 PostgreSQL 서버에 새 개발 DB를 추가하는 구성을 추천한다.

- 서버/기존 로그인: `127.0.0.1:5433` / `qa_visual`. 현재 연결·생성 권한·서버 소유는 아직 확인하지 않았다.
- 새 DB 이름: `qa_visual_proto_20261009_03`.
- 새 저장소: `C:/Dev/qa-visual-automation/storage/prototype-integration-20261009-03`.
- API 주소: `http://127.0.0.1:8003`. 기존 8001과 기존 DB·원본 저장소는 유지한다.

첫 선택의 권장 회신은 “추천한 새 개발 DB 구성으로, 우선 읽기 전용 연결 확인 1회 진행”이다. 이 선택은 위 대상 채택과 지정 확인에 한정하며 DB 생성·마이그레이션·서비스 시작·설치·계정/권한 변경을 한꺼번에 승인하는 것이 아니다. 대상이 이미 존재하거나 서버를 본인의 개발 서버로 확인할 수 없으면 먼저 그 사실만 알려주면 된다. 비밀번호는 채팅으로 보내지 않는다.

## 선택 뒤 첫 확인의 내용

정확한 명령 초안은 `.orchestration/reports/BACKEND-OCR-001-03-prototype-integration-preparation-20261009-01.md`의 “첫 작은 확인 명령” PowerShell 블록이다. 현재 명령 실행 횟수는0이다. 독립 준비 검토는 완료됐으며 사용자 대상 선택과 PM의 정확한 읽기 활성화 전에는 실행하지 않는다.

이 블록은 프로젝트 `.venv/Scripts/python.exe`와 기존 psycopg로 지정 서버의 `postgres` DB에 읽기 전용으로 접속한다. 서버 버전·문자 인코딩·현재 로그인·새 DB 생성 권한·제안 DB 이름의 존재 여부만 읽는다. DB 내용·스키마·저장소를 쓰지 않으며 서비스 시작이나 설치를 하지 않는다. 기존 qa_visual 비밀번호는 실행하는 전용 로컬 터미널에서 가려진 입력으로 받고, 일시적으로 해당 프로세스와 자식 환경에 전달한 뒤 해제한다. 접속 기록이 서버 로그에 남을 수 있다. 접속·각 SQL의5초 제한은 전체 프로세스의 완전 종료 보장이 아니다.

실행을 활성화할 때는 정확 명령/보고서 핀, 전용 터미널과 비밀번호 입력 방법을 함께 전달한다. 회신은 출력 JSON의 `stage/endpoint/identity/can_create/new_database_exists/status`, exit code, 실행시각, 서버가 본인 개발용인지 여부만 받는다. 비밀번호·접속 문자열·DB 원본 행은 보내지 않는다. 실패·권한 차단·불확실한 잔존 실행이면 중단하고 재시도/설치/권한 변경/다른 이름으로 전환하지 않는다. PASS여도 생성 단계로 자동 진행하지 않는다.

그다음 새 DB/저장소 부재와 정확한 대상·소유권이 확인되면 해당 대상만 생성하는 작업을 구체화한다. 이어 새 DB에 한정한 마이그레이션, API 연결, synthetic 이미지1개와 다국어 메타데이터·원본 보존의 Web 확인을 진행한다. 실제 OCR은 아래 별도 조건이 필요하다.

## OCR은 DB와 독립적으로 준비

현재 프로젝트의 기록된 Python3.12.10을 별도 후보 환경으로 준비하고 새 unified OCR 프로필로 검증하는 경로를 추천한다. 기존3.12.14 프로필 수락은 보존한다. 기존3.12.14 원본 배포물·출처·해시를 이미 알고 있다면 그것을 쓰는 대안도 있으나, 저장자료만으로 공급원은 특정하지 못했다.

Owner05가 기존 Windows wheel74개(220256232 bytes)의 현재 크기·해시 일치를 확인했다. 설치·DLL 적합성·native 추론 PASS는 아니다. 같은 패키지를 활용할 수 있는 후보라는 근거이며 새 다운로드부터 요구하지 않는다. 설치 recipe는 아직 실행 가드가 완성되지 않은 NOT_RUN 초안이다. 후보 경로 부재·링크 거부·정확한 interpreter 버전/아키텍처·실패 시 중단을 고정하고 Architect의 새 프로필 결정과 별도 실행 검토가 필요하다. 지금 후보 생성/설치/모델 복사/admission 발급은 하지 않는다. 첫 DB 선택을 OCR 준비 완료까지 기다리게 하지 않는다.

모델 읽기 차단 정확 대상:
`C:/Dev/qa-visual-automation/.pytest_cache/phase3-ocr-05/model-cache/official_models/PP-OCRv6_medium_det/inference.json`.
원래 동작은 bound-path 검사 중 `Get-Item -LiteralPath $ocrBoundCurrent -ErrorAction Stop`, 원문은 `Access to the path 'C:\Dev\qa-visual-automation\.pytest_cache\phase3-ocr-05\model-cache\official_models\PP-OCRv6_medium_det\inference.json' is denied.`이다. 목적은 모델 파일의 링크·크기·해시 확인이었다. OS 읽기 거부이며 자동 승인 검토 거절이 아니다. 해당 파일과 다른 archive를 통한 우회·재시도·ACL 변경은 하지 않았다. 실제 모델 준비 때 이 정확한 읽기 동작의 승인 경로를 따로 고정한다. 현재 모델 파일의 해시는 미확인이다.

`backend/prototype-integration-preparation-20261009-01.md` 신규 문서의 CreateNew 쓰기도 거부됐다. 작은 준비 범위에 필수가 아니어서 재시도와 권한 변경을 하지 않았다. 기존 `docs/phases/ocr-desktop-first-cut.md` 쓰기 거부도 유지된다. 이 두 문서 편집 문제를 DB 대상 선택의 선행조건으로 삼지 않는다.

## 근거와 수락 범위

독립 Reviewer08의 combined report는 `.orchestration/reports/REVIEW-OCR-001-08-prototype-integration-preparation-20261009-01.md`12122bytes/SHA25627e08086d8af1285c76911c84d5667138b1f5c40ae7ee800b7debd712359371a, matching handoff4094/a1328c46c306a37dec69edbb988809af2dcf9f0608d9ded627a67cb0ad07db46다. PM은 전체 본문과 전달된 핀을 대조했다. 검토는 두 선택용 준비안에 한정되며 OCR 설치 recipe는 실행 가드 미완성으로 계속 차단된 초안이다. DB 조회도 선택·PM 활성화 전 NOT_RUN이며 이후 CREATE/migrate/start로 자동 진행하지 않는다.

03 준비 report15013/SHA256077b38f2c0090f9949b5df62d8ec2ea82bfc765337ec388c55fe2cf296555167, handoff3811/19dabd9ff837a27ad052179fabadd0f3f0b49da57b77d9260bb755b2a5bb18e8. 05 준비 report16498/58350805d7111722624e284a3560ea6935c9b76b590b55b8104fb7eb95aed5c0, handoff6010/faf466030d3f50000bb3b2034861b2372d0b66a5bd796ec572ac6b84c7904b82. 각 파일 이름은 `<기존TaskID>-<역할>-prototype-integration-preparation-20261009-01.md`이며 `.orchestration/reports/`와 `handoffs/`에 있다.

이번 실제 검증은 지정 저장 문서·소스·파일 핀 대조다. 새 제품 테스트, DB 접속, 서비스 실행, native 추론은 NOT_RUN. 과거20/36/43 PASS를 이번 준비의 실행 결과로 기록하지 않는다. Phase1·2 ACCEPTED / Phase3 IN_PROGRESS, fullQ0 NO_GO / 제품12AC NOT_RUN / 전체 제품 REVIEW·PROOF BLOCKED 유지.

PM 요청 모델 gpt-6-astra/medium.03 준비는 중 gpt-6.1-sol/medium,05 준비는 상 gpt-6.1-sol/high,08 검토는 중 gpt-6.1-sol/medium. 실제 모델은 모두 unverified. 소유자 지원 서브에이전트는 각 역할 결과에 기록했으며 독립 Reviewer를 대신하지 않는다. Commit/Push/삭제/계정·보안 변경 없음.
