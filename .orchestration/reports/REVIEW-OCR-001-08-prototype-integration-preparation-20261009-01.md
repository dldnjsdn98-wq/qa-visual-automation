# REVIEW-OCR-001 /08 — integration preparation /03·05

2026-10-09 KST. Root C:/Dev/qa-visual-automation. Subrevision prototype-integration-preparation-20261009-01. 중/requested gpt-6.1-sol/medium, actual unverified; branch/commit null/null. 기존 task 사용, 지원 agent 없음.

## 판정

**03 ACCEPTED_PREPARATION_ONLY / 05 ACCEPTED_PREPARATION_ONLY**, 선택용 준비안의 blocking findings []. 실행 명령 READY 또는 설치/native qualification 수락은 아니다. 처음05만 검토한 뒤 같은 작업 중 PM의03 exactpair 보충 활성화를 받아03을 추가했다. 05검토를 반복하지 않았다. 최초 공유4 투영의03-pending은 그 시점 기록이며 최신03접수 receipt로 보완한다. product_execution_authorized=false 유지.

추천은 **현재 프로젝트에 기록된 3.12.10을 별도 후보로 선택하고 02가 새 profile 경계를 정하는 것**이다. 사용자에게 미상 공급자 attestation을 먼저 확보하라고 요구할 필요는 없다. 선택은 설치·추론 허가가 아니다. 이미 정확한 3.12.14 공급물과 증빙을 제공할 수 있는 경우에만 역사 baseline 복원을 대안으로 남긴다.

## 근거와 경계

- 직접 읽은 project .venv/pyvenv.cfg는 version=3.12.10, include-system-site-packages=false를 기록하고 pyproject requires-python은 >=3.12,<3.13이다. 이는 저장 설정의 사실이지 현재 interpreter 실행·architecture·native 건강 증거가 아니다. 과거 source pytest 실행은 owner 귀속이며 이번에 재실행하거나 역사 로그를 재감사하지 않았다.
- 지정 immutable registered profile의 qualification.platforms는 Windows-AMD64-CPython3.12.14이고 file pin이 일치한다. 3.12.10으로 같은 profile ID/qualification을 재지정하지 않는 별도 후보 제안은 이 차이를 보존한다. file SHA와 canonical digest를 구분하며 canonical digest를 이번에 재계산했다고 주장하지 않는다.
- 74 wheels/220256232 bytes 현재 hash 및 74 profile package 일치는 **05 소유 read-proof 보고**로만 접수했다. Reviewer wheel 재hash/inventory 0. cp312와 Python 요구범위는 후보 검토의 근거일 뿐 ABI/DLL/native load PASS가 아니다.
- 모델6개/139110993 bytes는 기대 입력이다. 정확 det/inference.json read의 filesystem denial 때문에 현재 모델 bytes/hash는 UNKNOWN이다. owner의 원문 `Access to the path 'C:\Dev\qa-visual-automation\.pytest_cache\phase3-ocr-05\model-cache\official_models\PP-OCRv6_medium_det\inference.json' is denied.`를 보존하며 auto-review 거부로 분류하지 않는다. Reviewer model/archives/외부경로/대체 runtime 접근 0; 이 판정이나 사용자 후보 선택은 denial 해결·재시도 승인이 아니다.
- 3.12.14의 venv cfg/과거 smoke는 standalone runtime 공급주체·archive·hash를 증명하지 않는다는 설명이 적절하다. 복원에 필요한 정확 공급물 증빙은 해당 대안을 선택할 때의 입력이며 추천 후보 선택의 전제는 아니다.
- source qualification, 현재 native import/en smoke, Backend admission, fullQ0/제품 수락은 서로 별도다. native 성공 전 실제 Web/OCR 미준비 표시, 03/PM worker target/release/profile digest와 admission bytes/SHA 필요, 02 profile 결정은 유지한다. 영어 한 장은 첫 확인 제안일 뿐 한국어/다른 언어/Linux 의무의 면제가 아니다. DB 단독 준비를 OCR 미준비 때문에 멈추지 않는다.

## 실행 전 반드시 완성할 항목 — 현재 recipe는 NOT_RUN 초안

보고서의 venv/pip 블록은 목표 위치와 offline hash-lock 설치 효과를 설명하는 데 충분하지만 **복사 실행 가능한 승인 명령으로 수락하지 않는다**. 이 준비안은 이미 후속 별도 승인/정확 version·architecture·profile 결정을 요구하고 있으므로 실행 완결성 부족을 현재 선택안의 blocking finding으로 승격하지 않는다. 다음 실행 패킷에서 03/05/02와 PM이 필요한 부분만 고정·검토해야 한다.

1. 정확 approved interpreter/3.12.10/Windows AMD64 및 후보 절대 경로·새 profile ID를 고정한다. cfg 기록만으로 실제 version/architecture를 Verified로 표시하지 않는다.
2. 후보가 **존재하면 중단**하고 root containment/full ancestor no-link, 기존 project/historical venv·QA/DB 보존을 명시한다. 현재 recipe에는 후보 부재/충돌/no-link 가드가 없다. 경로가 실제로 비어 있다고 이번에 조회하거나 주장하지 않았다.
3. venv 생성 실패 또는 잘못된 candidate interpreter이면 중단하고 pip를 호출하지 않는 명시적 성공·exit-code 가드를 넣는다. 현재 두 줄은 첫 native command 실패 후 두 번째를 자동 차단하지 않는다. pip 실패 시도 중단·부분 candidate 보존·증거 회신 기준도 고정하며 임의 정리/삭제/재시도는 하지 않는다.
4. 기존 wheelhouse/lock의 정확 핀, 별도 cache/scratch, 모델 read의 별도 처리와 이후 기대 hash 확인, 최소 contained native/en 시험 범위·횟수·종료 증거를 후속 승인에 포함한다. user route choice + 03 runtime 연결 + 02 profile 결정 + 정확 실행 승인 전에는 설치하지 않는다. 기존 UI grant는 소진되었으며 재사용 불가.

## 검증·입력 핀·미해결

실행한 검증은 정적 파일 읽기/JSON 투영/핀 비교만이다. 05 pair/receipt/profile/liveAGENTS 5개를 root/regular/full ancestor nonreparse/strictUTF8/2reads/bytesSHA 확인 PASS (`676001`, exit0). 공유4의 관련 preparation 상태 투영 `3d7e87` exit0. 첫 결합 읽기의 출력 truncation은 지정 PM handoff/receipt와 owner report 앞65행·나머지로 보완했다. 공유4 광범위 정규식 출력은 truncate되어 전체 역사 감사로 사용하지 않고 관련 JSON 투영으로 대체했다. 다른 폴더 inventory는 하지 않았다.

| 고정 입력 | Bytes | SHA256 |
| --- | ---: | --- |
| reports/OCR-001-05-prototype-integration-preparation-20261009-01.md | 16498 | 58350805d7111722624e284a3560ea6935c9b76b590b55b8104fb7eb95aed5c0 |
| handoffs/OCR-001-05-prototype-integration-preparation-20261009-01.md | 6010 | faf466030d3f50000bb3b2034861b2372d0b66a5bd796ec572ac6b84c7904b82 |
| reports/PM-first-execution-route-20261009-01/prototype-integration-05-intake-review-ready-receipt.json | 766 | b309279918f52614a02b4a260f1fca91e0d18835eba85abe724196fe209d4457 |
| worker/ocr/profiles/registered/paddleocr-unified-medium-windows-amd64-cpython312-v1.profile.json | 25849 | f73d83fa82d15cc27aff79c8f9e7b25f34782ae6db12d68f2c64490c9fee467e |
| AGENTS.md | 15721 | 99145b016db5b87c3f37bddd9bda2d8118d57ec0a626b433773bc4b4c38e89be |

표의 reports/handoffs는 root/.orchestration 기준이다. 변경은 신규 own report/handoff뿐. Tests/native/DB/probes/install/migrate/services/ACL/deletion/CommitPush 모두 NOT_RUN/0. 과거 UI/source 수락·Phase3 IN_PROGRESS/fullQ0 NO_GO/12AC NOT_RUN 보존. 미해결: 사용자 대상·후보 선택, 02 새 profile, 정확 실행 packet/승인, 모델 read 차단 및 현재 native/admission 증거. PM에 exact final pair pins 전달하며 delivery/intake/start/completion은 구분한다.

## 03 추가 판정 — 동일 검토의 별도 DB 선택 범위

**ACCEPTED_PREPARATION_ONLY**, findings []. 첫 선택은 관리자가 소유를 확인하는 기존127.0.0.1:5433 PostgreSQL17/기존qa_visual 로그인에 새 logical DB `qa_visual_proto_20261009_03`, 새 storage `C:/Dev/qa-visual-automation/storage/prototype-integration-20261009-03`, API127.0.0.1:8003 대상을 채택하는 것이다. 물리 서버/volume 격리가 아니며 기존qa_visual/postgres_data/storage/local/8001 소유 process를 보존한다. 선택 하나로 후속 좁은 read-only 조회 준비를 진행할 수 있고 CREATE/migrate/start/install/새 계정·권한 변경으로 자동 확대하지 않는다.

직접 확인한 Compose는17-alpine/127.0.0.1:5433/postgres_data 및storage/local bind를 기록하고 Settings 기본값은qa_visual/5433/storage/local이다. migrations/env.py는 supplied config.attributes.connection을 지원한다. 이는 저장 source의 조건 확인이지 실제daemon/auth/physicalvolume/schema/권한 확인이 아니다. owner12pins 전체/역사 acceptance 문서는 재감사하지 않았으며 필요한3 source만 읽고 핀을 확인했다. .env나 차단된 backend runbook은 읽지 않았다.

첫 조회 블록은 **DRAFT/NOT_RUN**으로 적절히 한정되어 있다. 사용자 대상 선택+PM 정확한 읽기 활성화 이후 프로젝트 interpreter/psycopg로postgres DB에 접속해 current_database/current_user/17.x/UTF8, 해당role의rolsuper OR rolcreatedb, 새dbname EXISTS만 읽는다. 지정 named query/parameter binding, readonly session 옵션이 있고 다른DB 목록·QA행 조회·CREATE/GRANT/서비스 시작은 없다. can_create=false/새DB존재/auth·권한거부/대상불일치 시 STOP이며 이름 변경·대체runtime·반복 우회 없음. 조회PASS도DB생성 승인이 아니다. rolsuper OR rolcreatedb는 생성 권한의role 속성 확인이지 향후 CREATE의 무조건 성공이나서버 소유 증명이 아니다.

credential은 관리자 로컬 secure input에서 일시적 process환경으로 전달하므로 plain text가 해당terminal/child에 존재하는 위험은 남는다. BSTR zero/free 및 secret dispose, 실행 finally 환경clear가 있고 command-line/file/report/예외본문에는 넣지 않는다. 실제 회신은 제한된JSON/exit·시각·본reportSHA·시도번호와 관리자 소유확인만이며 credential/connectionURL/QArows 제외가 명시되어 있다. 전용terminal을 사용하는 초안으로 접수하며 새 계정 설정을 허가하지 않는다. connect_timeout5/statement_timeout5000은 개별 timeout 요청이지 총hardwallclock/cancel/containment 보장이 아니다. 현재조회시도0, 잔존 실행이 불확실하면 시작하지 않는다는 조건을 유지한다.

후속 새DB/storage는 absence/no-reparse/exclusivewriter 및 생성OID 고정, migration은 그정확freshDB+검증된동일connection, API는8003 충돌STOP/본인ownedprocess로 별도 활성화한다. 현재CREATE/migrate/start 명령을 제공하거나 실행한 것으로 수락하지 않는다. 부분생성은 보존/보고하고 DROP/reset/삭제/자동재시도는 없다. Backend runbook OpenCreateNew filesystem denial은 미해결 권한회복이 아니라 범위축소로 불필요해진 작업이며 재접근/재작성하지 않았다. 실제 DB 준비는OCR 후보/native/admission과 독립적으로 계속할 수 있다.

보충 owner pair+receipt 전체 읽기 `e2e955` exit0. 03 pair/receipt와 필요한3 namedsource의6핀은 root/regular/fullancestor nonreparse/strictUTF8/2reads/bytesSHA PASS(`cf208a` exit0). 정확입력:

| 추가 입력 | Bytes | SHA256 |
| --- | ---: | --- |
| reports/BACKEND-OCR-001-03-prototype-integration-preparation-20261009-01.md | 15013 | 077b38f2c0090f9949b5df62d8ec2ea82bfc765337ec388c55fe2cf296555167 |
| handoffs/BACKEND-OCR-001-03-prototype-integration-preparation-20261009-01.md | 3811 | 19dabd9ff837a27ad052179fabadd0f3f0b49da57b77d9260bb755b2a5bb18e8 |
| reports/PM-first-execution-route-20261009-01/prototype-integration-03-intake-review-supplement-receipt.json | 902 | c22ff2b0a7fa9524398197e71d9edd6eb316e0eee2945013d1d197916eea0321 |
| backend/app/config.py | 850 | a2cb11dbd6772352a96086860fb2bfba30d54ef6b44dfd737f44466fa992ba28 |
| docker-compose.yml | 1325 | 6d981dad7ddce50c529efef35ca7b603f889d9608cf07c1e79abe140744122c1 |
| backend/migrations/env.py | 923 | 0b0dbdefb916c726adf4ac3998dba66cb7ad1271576b58cc765f8a1baeea349a |

아직 전송하지 않은05slice own draft pair를 root 내부 최종 combined basename으로 옮겨03보충을 합쳤다. 다른role파일/이전수락보고서는 건드리지 않았고 자료삭제 없음. PM에 최종 combined pair만 한 번 전달한다. 03/05 각각의 준비 수락이며 실제 실행·제품 게이트는 그대로다.
