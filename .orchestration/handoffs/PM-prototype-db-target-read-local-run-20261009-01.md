# 승인된 읽기 전용 DB 확인 — 로컬 1회 실행

2026-10-09 / root C:/Dev/qa-visual-automation. PM은 직접 사용자 응답01a11ff0-dd10-7b52-b12d-59277e4e1088과08의 **ACCEPTED_EXACT_READONLY_PACKET / findings[]**를 접수했다. 아래 고정 파일의 최초 로컬 실행 **1회만 활성화**한다. 추가 승인 질문이 아니다. 현재 실제 실행0/NOT_RUN이며 사용자 결과를 기다린다. 과거 승인·소진 횟수는 바꾸지 않는다.

## 실행 방법

일반 Windows PowerShell 창을 새로 열어 아래 한 줄을 **한 번만** 실행한다. 관리자 권한이나 실행 정책 변경은 필요하다고 가정하지 않는다. 정책·권한으로 차단되면 우회하거나 다시 실행하지 말고 차단 문구만 알려준다.

```powershell
& 'C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-prototype-db-target-read-20261009-01/readonly-db-check.ps1'
```

1. 첫 질문은 `127.0.0.1:5433`이 본인이 사용하려는 개발용 PostgreSQL 서버인지 확인한다. **확실한 경우만 `YES`**를 입력한다. 모르면 `YES`를 입력하지 않고 Enter를 누른다. 그러면 비밀번호·DB 연결 전에 `STOP_NO_QUERY`로 종료한다.
2. 확인한 경우에만 기존 `qa_visual` 비밀번호를 가려진 로컬 입력란에 넣는다. 비밀번호를 채팅, 명령행 인수, 로그나 transcript에 적지 않는다. 비밀번호를 모르면 실행 전에 그 사실만 알려주고 값을 추측하지 않는다.
3. 출력된 JSON 한 줄과 `exit_code=...`, 실행시각(KST), 첫 실행인지 여부를 기존 「지시」 채팅에 회신한다. 이 고정 파일을 바꾸지 않았다면 아래 파일 해시를 참조하면 된다. 비밀번호·접속 URL·DB 원본 행은 보내지 않는다.

`STOP`, 오류, 권한 거부 또는 실행 종료가 불확실하면 재시도하거나 다른 runtime으로 바꾸지 않는다. 결과가 없다고 두 번째 창에서 중복 실행하지 않는다. 이 실행 파일은 조회 뒤 자동으로 DB를 만들거나 서비스를 시작하지 않는다.

## 정확한 대상과 결과의 의미

- Python: 프로젝트 `.venv/Scripts/python.exe`, cwd는 프로젝트 루트로 고정.
- 연결: `127.0.0.1:5433`, database `postgres`, login `qa_visual`.
- 조회: 현재DB·로그인·서버17.x·UTF8, 현재role의새DB생성권한속성, `qa_visual_proto_20261009_03` 이름 존재 여부. 다른 DB 목록이나 QA 행을 읽지 않는다.
- `PASS`/exit0은 이 작은 조회 조건이 맞았다는 뜻이다. 서버의 물리 볼륨 출처, 향후 CREATE 성공, DB 생성·migration·API 실행 승인은 아니다.
- 소유 미확인: `STOP_NO_QUERY`/exit5. Python 누락·기존 비밀번호환경 충돌: exit6. 조건 불일치: exit2. DB 오류: exit3. 로컬/import/결과 오류: exit4.

비밀번호는 전용 터미널과 그 Python 자식의 환경에 잠시 평문으로 존재하며 일반 종료 시 정리한다. 강제 종료나 충돌 때 정리를 보장하지 않는다. 서버에는 접속 로그가 남을 수 있다. 연결5초·각SQL5초 제한 요청은 전체 실행의 hard timeout/완전 종료 보장이 아니다. 데이터·계정·ACL·서비스·설치는 변경하지 않는다.

## 고정 증거와 실제 검증

실행 파일4521bytes/SHA256 **b17c0e72581117d807ab60794c8c0c304c6a4ae3cbb7da0c480aa2faeeab5ecc**. 실행 파일 상단의 준비 주석은 이 PM 승인 인계가 충족하며 파일 자체를 고쳐 핀을 바꾸지 않는다.

Owner03 report6125/b0c846bbea68845e8dd2d088ca975b4d5518a041b136fe93f4b46c80a34e525f와handoff2036/1e16103dbed095e97539275f6c24264d9ec98c1565a738bb61c2bce8d49627f9를 PM이 전체 읽고 핀을 확인했다. Owner의 정적 검사: 초기본·cwd보완본 각1회, PowerShell7.6.5 parser오류0. 실제 Windows PowerShell5.1/DB연결 시험은 NOT_RUN.

독립08 report `.orchestration/reports/REVIEW-OCR-001-08-prototype-db-target-read-20261009-01.md`6630/3bd0cfae82b4cb65ea71fb5af4c523c0716bba55e32ea57d3d776c06b8f3b978, matching handoff2459/4ed697db9994bf7ea28386f0aa46a224430128001d93c9f55b05117ba323c4bf. 원래3조회·조건·입력7핀·로컬확인·비밀번호정리·안전한결과/종료상태를 정적으로 검토했다. Reviewer 실제 DB/script 실행0.

PM 요청gpt-6-astra/medium,03·08중/gpt-6.1-sol medium, actual모델은unverified. Phase1/2수락·Phase3 IN_PROGRESS/fullQ0 NO_GO/제품12AC NOT_RUN 유지. CREATE/migrate/storage생성/APIstart/설치/OCRnative/보안·계정변경/삭제/CommitPush없음. 결과 수신 뒤 PM이 실제 횟수·결과와 다음 가능한 단계만 접수한다.
