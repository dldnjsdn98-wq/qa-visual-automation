# REVIEW-OCR-001 /08 — exact readonly DB packet

2026-10-09 KST. Root C:/Dev/qa-visual-automation. Revision prototype-db-target-read-20261009-01. 중/requested gpt-6.1-sol/medium, actual unverified. Branch/commit null/null. 기존 task, 지원 agent 없음. 지난 source/03·05 준비 수락 재심사 없음.

## 판정

**ACCEPTED_EXACT_READONLY_PACKET**, findings []. PM은 아래 exact pin의 패킷을 이미 승인된 **최초 로컬 실행 1회** 범위로 활성화할 수 있다. Reviewer가 실행을 활성화하거나 수행한 것은 아니다. 실제 Python/psycopg/DB/SQL은 모두 **NOT_RUN, 0회**이며 runtime/DB PASS나 CREATE/migrate/service 승인이 아니다.

PM saved authority는 직접 사용자 메시지01a11ff0-dd10-7b52-b12d-59277e4e1088 `추천 구성으로 읽기 전용 연결 확인부터 진`와 앞문맥을 PM이 읽어 대상채택+최초readonly1회로 확인한 기록이다. Reviewer는 지정 authority 원문/핀을 확인했고 사용자 채팅 전체를 다시 수집하지 않았다. server ownership는 여전히 NOT_CONFIRMED이며 로컬 확인 가드가 필요하다. 공유4의 관련 revision은 READY_FOR_INDEPENDENT_PACKET_REVIEW로 일치한다.

## 변경분 정적 검토

- root Set-Location은 try 안에서 소유 확인/비밀번호/launch보다 먼저 실행되고 실패 시 safe STOP으로 끝난다. 기존 stdin Python의 project cwd를 유지한다.
- 로컬 확인이 exact YES가 아니면 STOP_NO_QUERY/5이다. 이는 사용자에게 서버 소유·의도한 대상 확인이 되는 경우만 YES를 입력하도록 안내할 사실 확인이며 새 포괄 권한 허가가 아니다. missing project interpreter와 Env:PROTOTYPE_DB_PASSWORD 기존값 존재는 STOP_NO_QUERY/6, 기존값은 덮어쓰거나 지우지 않는다.
- 비밀번호는 local Read-Host -AsSecureString만 사용한다. owned환경 설정 뒤 BSTR zero/free와 SecureString dispose, 일반 실패·종료의 finally owned환경 clear가 있다. arguments/file/report/정상 회신에 credential을 넣지 않는다. 전용 terminal과 Python child에는 일시적 plaintext 환경이 존재한다. 강제 종료/host crash에서 cleanup을 보장하지 않으며 비밀번호를 채팅·transcript로 받지 않는다.
- 정적 launch callsite1/psycopg.connect1/conn.execute3이다. 원본 preparation의 identity/can_create/exists SQL·parameter 및 ok predicate 4행을 독립 비교해 정확 일치했다. host127.0.0.1:5433/postgres/qa_visual, server17.x/UTF8, 현재role의rolsuper OR rolcreatedb, candidate qa_visual_proto_20261009_03 이름부재만 조회한다. 다른DB 목록/QA행/쓰기SQL/CREATE/GRANT 없음. readonly session 옵션/connect5s/statement5000을 유지한다.
- import를 안전한 exception 처리 안으로 옮겼다. child stdout 정확1개 JSON, stage/status/exit 조합 검사 후 JSON과 exit_code만 반환한다. DB error는 SQLSTATE, import/general error는 종류만 제공하고 parent local/malformed failure는 generic STOP/4이다. native stderr는 버린다. PS5.1 native stderr 처리 차이 때문에 구체 진단 대신 generic STOP이 될 수 있으나 실패를 PASS로 처리하는 근거는 없다.
- owner의 초기·수정본 PS7.6.5 ParseFile 오류0은 **owner 정적 증거**다. Reviewer parser/test 재실행0. PS5.1-era syntax/ASCII packet을 정적으로 검토했지만 실제 Windows PowerShell5.1 실행 호환성은 NOT_RUN이다.
- 한 번 규칙은 운영 조건이지 persistent counter/lock으로 강제되는 것이 아니다. PM 안내는 1/1, 중복 launch 금지, 실패/권한거부/잔존불확실 STOP 및 무재시도를 유지해야 한다. ExecutionPolicy/permission denial에는 bypass·대체runtime·설치 없음. 5s 설정은 총hardwallclock/cancel/containment 보장이 아니다.

## 정확 실행 범위와 후속 회신

PM 최종 접수·활성화 뒤 dedicated ordinary local PowerShell에서만 exact packet을 1회 호출한다. 승인 명령 대상:

`& 'C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-prototype-db-target-read-20261009-01/readonly-db-check.ps1'`

이 보고서는 해당 명령을 실행하지 않았다. 실행 전 packet pin을 유지하고 server ownership가 UNKNOWN이면 YES를 입력하지 않는다. 운영자는 KST 실행시각/attempt1of1/packetSHA/소유확인/안전한JSON/exit_code만 회신한다. 비밀번호·connectionURL·예외본문·QArows는 제외한다. PASS도물리volume provenance/향후CREATE 성공/새DB 생성·migration/APIstart 허가가 아니다. ownership UNKNOWN이면 연결0 STOP_NO_QUERY도 정당한 결과다.

## 입력 핀과 실제 검증

전체 지정 원문읽기 `163d20` exit0. `960b24` exit0: 7pins root containment/regular/fullancestor nonreparse/strictUTF8/2rawreads/bytesSHA PASS, 기존SQL·predicate 일치, static counts 확인, 신규own출력 부재 및 관련shared4 revision 투영. 어떠한 script invocation/dot-source/parser/nativeimport/DBquery도 하지 않았다.

| 입력(root 기준; reports/handoffs는 .orchestration 아래) | Bytes | SHA256 |
| --- | ---: | --- |
| reports/PM-prototype-integration-preparation-20261009-01/db-read-user-authority.json | 1240 | e47688b8fd2acc0b669f86917178cb4530e0bba451767627a3e55e8d7b78f073 |
| handoffs/PM-prototype-db-target-read-20261009-01.md | 3378 | 31c8a5381dd64481d70e5b4f076713f3048cff7f1c4641a8aa0737eff28d4ab5 |
| reports/BACKEND-OCR-001-03-prototype-db-target-read-20261009-01/readonly-db-check.ps1 | 4521 | b17c0e72581117d807ab60794c8c0c304c6a4ae3cbb7da0c480aa2faeeab5ecc |
| reports/BACKEND-OCR-001-03-prototype-db-target-read-20261009-01.md | 6125 | b0c846bbea68845e8dd2d088ca975b4d5518a041b136fe93f4b46c80a34e525f |
| handoffs/BACKEND-OCR-001-03-prototype-db-target-read-20261009-01.md | 2036 | 1e16103dbed095e97539275f6c24264d9ec98c1565a738bb61c2bce8d49627f9 |
| reports/PM-first-execution-route-20261009-01/prototype-db-target-read-owner-intake-receipt.json | 1357 | f509352929d38d145e42cb7d2f1a47d60c3553d03eb0bec0ccb00f4f30eff72a |
| reports/BACKEND-OCR-001-03-prototype-integration-preparation-20261009-01.md | 15013 | 077b38f2c0090f9949b5df62d8ec2ea82bfc765337ec388c55fe2cf296555167 |

변경은 신규own report/handoff뿐이다. Source/shared4/ownerpacket/previousreport/.env/config/ACL 변경 없음. Tests/script/Python/DB/native/probes/install/migrate/services/delete/CommitPush는 NOT_RUN/0. 미해결은 PMactivation, 로컬ownership, 실제 한정DB결과다. Phase3/fullQ0/12AC/기존source/UI/준비판정 보존. PM에 최종pair pins를 보내며 delivery/intake/start/completion을 구분한다.
