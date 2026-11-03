# Backend03 — 격리 API/DB/storage 다음 단계 준비

Task BACKEND-OCR-001 / existing03 / revision prototype-integration-preparation-20261009-01. 2026-10-09 KST, cwd/root C:/Dev/qa-visual-automation. 요청 난이도 중 / gpt-6.1-sol / medium; actual unverified. branch/commit null/null. **READY_FOR_REVIEW — 준비 제출만**. 기존 prototype source/synthetic DONE/ACCEPTED를 보존하며 새 DB 연동 수락·실행을 주장하지 않는다.

## 첫 결정과 추천

PM이 독립08 준비 검토 후 사용자에게 전달할 첫 선택:

> 기존 qa_visual DB와 postgres_data/storage/local을 그대로 두고, 관리자가 소유를 확인한 기존127.0.0.1:5433 PostgreSQL 서버에 **qa_visual_proto_20261009_03**라는 새 DB와 **C:/Dev/qa-visual-automation/storage/prototype-integration-20261009-03**라는 새 저장소를 만들어 API를 **127.0.0.1:8003**에 연결하는 안을 채택할까요?

추천은 이 조합이다. 기존 로그인 qa_visual을 쓰며 계정 생성/권한 변경을 제안하지 않는다. 별도 logical DB이지 물리 서버/volume 격리라고 주장하지 않는다. 첫 선택은 현재 준비안의 대상 확정이며 CREATE/migration/서비스 실행을 일괄 승인하거나 검증한 것이 아니다. 서버 소유/권한 확인이 불가하면 설치·새 서버·권한 변경으로 자동 전환하지 않고 PM에게 필요한 다음 선택만 보고한다.

| 대상 | 고정안 / 보존 조건 |
| --- | --- |
| 서버/로그인 | 127.0.0.1:5433 / 기존 qa_visual; 관리자 소유 확인 필요 |
| 새 DB | qa_visual_proto_20261009_03; 이미 있으면 STOP, 재사용/이름 변경/초기화 없음 |
| 새 저장소 | C:/Dev/qa-visual-automation/storage/prototype-integration-20261009-03; 생성 전 부재·부모 reparse 부재 확인 필요 |
| API origin | http://127.0.0.1:8003; 기존8001이나 그 소유 process를 종료하지 않음 |
| UI 후속 | 04 소유 실행 환경에서 NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8003, 기존 UI3001/CORS 유지; 지금 변경 없음 |
| 보존 대상 | 기존 qa_visual DB, Compose postgres_data,storage/local,원본baseline/IDs/hash,root .env/Compose 및 현재 수락 소스 |

## 왜 기존 target을 바로 쓰지 않는가

지정 역사 R08-WEB-002-closure-08.md(7822/c9f8159a5973d73248bef1578d76bce818d21c9f6b452d8b77756524e76c9865), PHASE-1-acceptance-01.md(2104/5863aeb38080aff2a647fe9294b33ad8da092dab0494dd76936533b5675a8635)를6a1691/exit0로 읽었다.2026-09-13 당시 configured qa_visual/기존volume/0002_phase1_domain,storage/local의2개 screenshot 참조와원본hash/ID보존·readback이 확인됐다. ENV-P1-DB-001-records.json478/0ab5f214eac550f4da5924a550d49f3c9cf3b16aebc9b0ba02c421cf5ef8ad5b는 saved synthetic baseline이다. 이미지 원본을 열거나 복사하지 않았다.

현재 Compose source는postgres:17-alpine,127.0.0.1:5433→5432와postgres_data,backend의./storage/local bind를 사용한다. Settings source 기본 DBqa_visual/로그인qa_visual/127.0.0.1:5433/storage/local이며 environment override가 root.env보다 우선한다. 현재효과적인credential/설정값을.env에서읽거나출력하지 않았다(.env 존재만확인). 최신 migration source는0004_phase3_ocr_verification이다. 기존0002 DB를 현재empty/new/fresh로간주하거나그대로0004에upgrade하지 않는다.

역사PASS가현재 daemon/authentication/생성권한/같은physicalvolume/현재schema를 증명하지 않는다. 기존 DB데이터를쓰기용으로 안전재사용할수있다는 결론은 불가다. 기존서버에새DB를추가할수있는지는 아래 좁은읽기 확인과관리자의서버소유확인 후 결정한다. 이름/버전SQL은physicalvolume provenance proof가아니다. Docker/runtime UNKNOWN때문에 새probe를하지않고 이한정후속만 제안한다.

## 첫 작은 확인 명령 — DRAFT / NOT_RUN

독립08 검토와사용자대상선택,PM의정확한후속읽기활성화 이후에만 관리자전용터미널에서 아래블록1회 실행을 제안한다. 프로젝트.venv/psycopg를사용하며 대체runtime/설치없음. 효과: localhost의 지정postgres DB에read-only세션으로접속하고role/version/UTF8/createdb권한/새DB이름부재만읽는다. DB행·schema·storage·volume·서비스·계정 변경없음; local 연결 기록 등의 서버운영로그 효과는있을수있다. 기존.env비밀번호를도구로덤프하지않고관리자가기존로그인비밀번호를로컬보안입력한다.

```powershell
Set-Location -LiteralPath 'C:/Dev/qa-visual-automation'
$prototypePython='C:/Dev/qa-visual-automation/.venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $prototypePython -PathType Leaf)) { throw 'PROJECT_PYTHON_MISSING' }
$prototypeSecret=Read-Host '기존 qa_visual 비밀번호 (회신/로그 금지)' -AsSecureString
$prototypeBstr=[Runtime.InteropServices.Marshal]::SecureStringToBSTR($prototypeSecret)
try { $env:PROTOTYPE_DB_PASSWORD=[Runtime.InteropServices.Marshal]::PtrToStringBSTR($prototypeBstr) }
finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($prototypeBstr); $prototypeSecret.Dispose() }
try {
@'
import json, os, sys
import psycopg
try:
    with psycopg.connect(host="127.0.0.1",port=5433,dbname="postgres",user="qa_visual",password=os.environ["PROTOTYPE_DB_PASSWORD"],connect_timeout=5,options="-c default_transaction_read_only=on -c statement_timeout=5000") as conn:
        identity=conn.execute("SELECT current_database(),current_user,current_setting('server_version_num')::int,current_setting('server_encoding')").fetchone()
        can_create=conn.execute("SELECT rolsuper OR rolcreatedb FROM pg_roles WHERE rolname=current_user").fetchone()[0]
        exists=conn.execute("SELECT EXISTS(SELECT 1 FROM pg_database WHERE datname=%s)",("qa_visual_proto_20261009_03",)).fetchone()[0]
        ok=(identity[0]=="postgres" and identity[1]=="qa_visual" and 170000<=identity[2]<180000 and identity[3]=="UTF8" and can_create and not exists)
        print(json.dumps({"stage":"target-read","endpoint":"127.0.0.1:5433","identity":identity,"can_create":can_create,"new_database_exists":exists,"status":"PASS" if ok else "STOP"}))
        sys.exit(0 if ok else 2)
except psycopg.Error as exc:
    print(json.dumps({"stage":"target-read","status":"STOP","sqlstate":exc.sqlstate}))
    sys.exit(3)
except Exception as exc:
    print(json.dumps({"stage":"target-read","status":"STOP","error_type":type(exc).__name__}))
    sys.exit(4)
'@ | & $prototypePython -B -
    if ($LASTEXITCODE -ne 0) { throw 'TARGET_READ_STOP' }
}
finally { $env:PROTOTYPE_DB_PASSWORD=$null }
```

임시process환경에비밀번호가평문으로전달되는범위는이전용터미널과자식연결뿐이며finally에서해제한다. 명령행인수·로그·report·파일에는credential을넣지않는다. 소스상read-only설정/connect5s/각statement5s를요청하지만 hard wallclock/cancel/containment 보장이나새nativequalification이아니다. auth/permissiondenial,고정대상불일치,현재잔존실행불확실이면중단하며명칭변경/대체runtime/반복연결우회없음.

정상회신 예시는 실제PASS가아닌 형식설명이다: stage=target-read,endpoint=127.0.0.1:5433,identity=[postgres,qa_visual,<17xxxx>,UTF8],can_create=true,new_database_exists=false,status=PASS,exit0. 실행시각KST/명령의본reportSHA/목적/한cycle시도번호/실제exitcode를붙이고관리자의서버소유확인 여부를함께보낸다. 비밀번호·connectionURL·예외본문·QA rows·다른DB목록은제외한다. 최초조회기본1/최대2라는정책이같은거부동작의재시도권한은아니다. 현재시도수0;unknownoldtrial은재생하지않는다.

PASS도DB생성승인이나전체실행가능판정이아니다. 기존서비스가정지/누락돼있으면임의dockerup/start/install/repair하지않는다. can_create=false면role변경/GRANT없음. new_database_exists=true면보존/STOP,다른이름을자동할당하지않는다. 실제연결실패의SQLSTATE/안전한오류종류와목적만PM에게반환한다.

## 그 뒤 단계 — 선택/실행 모두 미충족

| 단계 | 정확 효과·선행조건 | 회신 / 중단 |
| --- | --- | --- |
| 새DB/저장소 생성 | 첫조회·서버소유확인·대상채택·별도PM활성화 후,서버에그새DB만CREATE DATABASE OWNER기존qa_visual ENCODING UTF8 TEMPLATEtemplate0; 새저장소정확경로만생성. 양대상부재,기존경로구성요소no reparse,exclusivewriter 조건부터확인. 지금생성명령미제공/미실행 | DBname/OID/owner/encoding와정확storage경로,생성효과/부분생성. 이미존재·race·중단·불확실생성이면보존/보고;DROP/삭제/reset/이름변경/자동재시도없음 |
| 새DB migration | 생성OID를PM이고정한후0user tables인그정확DB에만현재4revision적용. 검증된동일connection을Alembic config.attributes.connection으로전달하여.env/default DB fallback 차단;소스핀·역할/DB/OID/UTF8검증후별도활성화 | 새 DB/OID/head0004;실패는보존/STOP. 기존qa_visualupgrade/stamp/downgrade/복구실행없음 |
| API/storage 확인 | 새DB/절대storage process환경을Settings정확키로고정한후8003 foregroundAPI를별도활성화. 자동migration/worker없음.8003충돌시기존process종료나자동port변경없음 | 본인ownedprocess와origin,GET/health와/ready HTTPstatus/body;DBready는OCRready아님 |
| 최소Web원본보존 | 위실DB/API증거뒤04와새DB의synthetic1업로드·Expected읽기·동일대상restart-readback을별도승인범위로고정 | 新project/screenshot ID·원본SHA/bytes·새storagekey·동일ID/hash;기존원본불변. worker/profile/runtime/admission선택은05 |

backend/tools/verify_default_persistence.py는8001과기존baselinemanifest를고정하며seed/baseline이기록을쓰기때문에이새안에실행하지않는다. check_default_environment.py의Docker조회/기존DB접속과run_postgres_tests.py의서비스생성/자동정리도실행하지않는다. 별도범용provisioner나긴CREATE/migration실행기를 만들지않는다.

## 실제 작업·실패와 한계

48aa12/b0b980/625416/464929/6a1691/31abec: 지정projectsource/역사문서/기본값/정확SHA·크기/새산출물부재·cwd·.env존재만저장자료로확인. 초기긴본문출력일부truncated였으나AGENTS새PM정책은b0b980tail로확인;소스의완전한대규모history audit는주장하지않는다. 기존source/synthetic20PASS는이미수락된과거증거이며이번준비검증으로재귀속하지않는다.

96c50d/exit1: 별도backend DRAFT문서 생성에서실제OS차단. 정확대상 C:/Dev/qa-visual-automation/backend/prototype-integration-preparation-20261009-01.md, 동작 [IO.File]::Open(path,FileMode.CreateNew,FileAccess.Write,FileShare.None), 목적분리된operator DRAFT문서. 원문: Access to the path 'C:\Dev\qa-visual-automation\backend\prototype-integration-preparation-20261009-01.md' is denied. Stream을열지못해내용쓰기단계미실행. 자동approvalreview거절이아니며OS파일쓰기권한이다. 같은파일/다른도구/이름으로그긴runbook을재작성하지않고ACL조사·변경도없음. 이어받은PM범위축소로별도runbook/생성코드는불필요해졌으므로차단동작승인을다시요청하지않는다. 현재의필수ownerreport/handoff는별도승인된결과기록이며긴차단문서의우회복사본이아니다. 차단과범위축소를PM에게전달성공,실제권한회복은주장하지않음.

지원 Schrodinger01a11fd2-be66-7b62-ab73-4c5b8c7970d0 요청중/gpt-6.1-sol/medium actualunverified는최소identity/absence/credential/targetguard 조언을반환하고닫았다. 전용read도구부재/대체명령금지로source read NOT_RUN,일반제안만이며독립08review로표시안함. 파일쓰기/시험/DB명령0.

이번변경은본인report/handoff뿐이다. backend소스/README/Settings/Compose/.env/pyproject/lock/migrations/worker/frontend/shared4/AGENTS변경없음. 파일외부삭제/내부삭제없음. 실제API/DB/storage생성/migration/서비스/hostprobe/VM/install/nativeimport/inference/securityACL/account/push/deploy 모두NOT_RUN. 새실행helper없으므로pytest/parse/compile도NOT_RUN; 불필요test/review 반복없음. Phase1/2ACCEPTED3IN_PROGRESS/fullQ0NO_GO/12ACNOT_RUN/PROOFBLOCKED와oldclosedattemptUNKNOWNnoRetrynoReset유지.

## 입력 봉인 (현재namedread references,변경파일아님)

| Absolute input | Bytes | SHA256 |
| --- | ---: | --- |
| C:/Dev/qa-visual-automation/.orchestration/handoffs/PM-prototype-integration-preparation-20261009-01.md | 4733 | 4429e3d8682be77de4874e80bcdd6055f9e60d3b4fa8a85542ef7b4a1315e99d |
| C:/Dev/qa-visual-automation/AGENTS.md | 15721 | 99145b016db5b87c3f37bddd9bda2d8118d57ec0a626b433773bc4b4c38e89be |
| C:/Dev/qa-visual-automation/backend/README.md | 15084 | 94ae6dcf7e8880f6ef95b9de6cf1ea1270e213937efdc1a741bcb57246abd48d |
| C:/Dev/qa-visual-automation/backend/app/config.py | 850 | a2cb11dbd6772352a96086860fb2bfba30d54ef6b44dfd737f44466fa992ba28 |
| C:/Dev/qa-visual-automation/backend/app/main.py | 5497 | 6736890e117a0d6ccc933ec7492e9202b0a3fdfdcc3b0e0cf10011fd4c9c9773 |
| C:/Dev/qa-visual-automation/backend/migrations/env.py | 923 | 0b0dbdefb916c726adf4ac3998dba66cb7ad1271576b58cc765f8a1baeea349a |
| C:/Dev/qa-visual-automation/backend/app/storage/local.py | 6399 | ca93d0dce1418ee0db6b2868fdda5c1328e2cf1958411cb0df2214219f370afc |
| C:/Dev/qa-visual-automation/docker-compose.yml | 1325 | 6d981dad7ddce50c529efef35ca7b603f889d9608cf07c1e79abe140744122c1 |
| C:/Dev/qa-visual-automation/.env.example | 162 | 13b0f8a5f45ce656528f64cc3d528089658b65bac91754f6254d8714e7208713 |
| C:/Dev/qa-visual-automation/.orchestration/reports/R08-WEB-002-closure-08.md | 7822 | c9f8159a5973d73248bef1578d76bce818d21c9f6b452d8b77756524e76c9865 |
| C:/Dev/qa-visual-automation/.orchestration/handoffs/PHASE-1-acceptance-01.md | 2104 | 5863aeb38080aff2a647fe9294b33ad8da092dab0494dd76936533b5675a8635 |
| C:/Dev/qa-visual-automation/.orchestration/reports/ENV-P1-DB-001-records.json | 478 | 0ab5f214eac550f4da5924a550d49f3c9cf3b16aebc9b0ba02c421cf5ef8ad5b |

다음owner PM: 이짧은준비pair를exactintake하고기존08에게첫선택과read-only명령이전달가능한지최소독립검토. 그후조율채팅에첫사용자선택1개를전달한다. 새 운영 작업·소스 수락·fullQ0 수락은 이 보고서로 활성화하지 않는다.05 preparation RFR 통지(report16498/58350805d7111722624e284a3560ea6935c9b76b590b55b8104fb7eb95aed5c0, handoff6010/faf466030d3f50000bb3b2034861b2372d0b66a5bd796ec572ac6b84c7904b82)를 수신했다. OCR의3.12.10 새qualification 후보 선택은05/PM의별도범위이며 본DB 준비와독립이다.05 명령/원본 모델 재접근·추가 검증을 요청하지 않았다. 본pair의외부bytesSHA는제출메시지로제공하며selfhash를본문에재귀삽입하지않는다.
