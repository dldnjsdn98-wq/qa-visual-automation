# PM01 — 승인된 첫 읽기 전용 DB 확인의 실행 준비

2026-10-09, root C:/Dev/qa-visual-automation. 사용자 원문 `추천 구성으로 읽기 전용 연결 확인부터 진`(조율 채팅 메시지01a11ff0-dd10-7b52-b12d-59277e4e1088)와 앞선 설명을 PM이 직접 읽었다. 추천 대상 채택+첫 연결/권한 확인1회 승인으로 기록한다. 같은 승인을 다시 묻지 않는다. 비밀번호는 채팅이나 도구 인수로 받지 않는다. 서버 소유 여부가 확인됐다고 주장하지 않는다.

기존 BACKEND-OCR-001의 새 revision prototype-db-target-read-20261009-01 준비를03에 READY 배정한다. 기존 준비안과 소스 수락은 보존한다. 기존03 report15013/077b38f2c0090f9949b5df62d8ec2ea82bfc765337ec388c55fe2cf296555167의 readonly블록을 기준으로 일반 로컬 Windows PowerShell용 작은 단일 실행 파일을 own reports 범위에 준비한다. 목적은 사용자에게 긴 블록 대신 정확 명령1줄을 전달하는 것이다. 거부된 backend문서의 재작성이나 우회가 아니다. 새 범용 실행기·설치기·DB 생성 도구는 만들지 않는다.

대상은127.0.0.1:5433/기존qa_visual로그인/postgresDB. 조회는 identity(현재DB/로그인/서버17.x/UTF8),현재role의createdb속성,qa_visual_proto_20261009_03 이름 존재만이다. readonly/5sconnect/5sstatement와safeJSON을 유지한다. DB연결은1회,실패·불확실잔존이면STOP. 5s설정은hard전체종료보장이아니다. 기존DB행·원본·계정변경과다른DB목록조회없음.

로컬 사용자에게 서버 소유 확인 여부를 명시적으로 입력받고 알 수 없으면 연결하지 않고STOP_NO_QUERY를 반환하는 최소 가드를 둔다. 이것은 새로운 포괄 승인 요청이 아니라 미확인 서버 소유 사실 확인이다. 비밀번호는Read-Host -AsSecureString으로만 받고 로컬전용터미널의임시환경·자식범위외저장/출력하지않는다. 명령의powershell5.1호환/오류시STOP/안전한exit표시를정적으로확인한다. 파일쓰기카운터·복잡한상태기계·새timeout실행기는불필요하다. 1회규칙은명시적운영조건으로기록한다.

03수정범위는새ownpacket/report/handoff,완료조건은정확.ps1/실행1줄/byteSHA/원블록대비작은delta/입력·안전한결과회신/실패STOP/실제NOT_RUN구분. 난이도중/gpt-6.1-sol medium,actualunverified. 필요한경우사이드작업만지원agent에비중복배정한다. 지금스크립트나psycopg실행/비밀번호수집/DB연결은하지않는다. 정적파서검사만가능. 기존03/08대기확인완료.

REVIEW-OCR-001/08은03고정packet제출뒤기존수락에서달라진로컬입력/guard/실행명령만최소독립검토한다. 중/solmedium. 준비안수락을exact실행수락으로승격하지않는다. PM은최종핀접수후사용자승인범위내의해당로컬실행1회만활성화하고기존조율채팅에명령·입력·출력회신방법을한번전달한다. 결과가오기전실제실행/완료PASS를기록하지않는다.

새DB생성/storage생성/migration/API서비스시작/설치/OCRnative/ACL계정/VM/hostprobe/삭제/CommitPush없음. 기존거부파일·모델파일을재접근하지않는다. 기존source·Phase1/2수락과Phase3/fullQ0/제품12AC상태보존,공유4PM단일writer.
