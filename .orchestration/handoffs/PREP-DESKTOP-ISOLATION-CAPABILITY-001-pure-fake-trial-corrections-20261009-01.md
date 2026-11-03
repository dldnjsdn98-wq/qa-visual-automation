# 기존03 조건부 trial 유한 수정 — READY / PM 전달로 착수

Task PREP-DESKTOP-ISOLATION-CAPABILITY-001 재사용/new revision pure-fake-trial-admission-20261009-01-r2. 현재 루트 C:/Dev/qa-visual-automation. 기존08 게시 마무리 turn01a11e6b-8c8c-7562-9609-46625d88c16e completed/error=null/65691ms와 own final을 확인했다. PM f97916/exit0 exact pair29187bytes와136inputs 불변 접수 PASS이며 CHANGES_REQUESTED의 두 finding만 채택했다. 0c6222/exit0 expected-value record patch, af4ac0/exit0 공통4 일치/66IDs/기존acceptance 보존 PASS. 이 인계를 담은 PM의 정식 후속 메시지로 착수한다. 사용자 직접 한정정책·조건부1회 승인 유지, 재질문 없음; 명령은 아직 비활성이다.

로컬08pair 전체를 PM e23bac/exit0으로 읽고 exact source/최종 pair를 f97916/exit0으로 접수했다. report22891bytes/SHA40f9cd248d4b9af9964e39b2af2afbfbde3662262c04c6813e2ea1a975d80438, handoff6296bytes/SHA05c63f87df9acb50dba6e475e61586e4cb7c1920decdc37aa77309dc3f344d21. receipt는 .orchestration/reports/PM-first-execution-route-20261009-01/trial-source-changes-intake-receipt.json(1264bytes/SHA c36ef2d48e2ab676f9abfd6220cc877e14e7384afb25a6b34dc0f8c262501acc). 보고된 유한 수정은 다음 두 P2 finding이며 실제 반례를 실행하지 않았다.

- R08-TRIAL-001(P2): wrapper.ps1:425의 future final.independentReview.findings.Count=0를 명시적인 array 타입+count0으로 고쳐 preflight.py:378의 빈 배열 의미와 일치시킨다. 빈 객체 {}는 reservation/Start 전에 start0으로 거절하도록 T07의 source-only 선언을 보완한다. 현재 immutable preparation adoption404의 count-only는 고정 봉인 입력이며 이번 필수 수정 대상과 구분한다. 완료된 preparation 의미 승인을 다시 열지 않는다.
- R08-TRIAL-002(P2): wrapper.ps1:814가 FinishTrial의 기존 primary를 게시 실패 코드로 덮어쓰지 않도록 한다. 기존 primary가 있으면 보존하고 별도의 bounded safe publication/secondary marker를 기록한다. primary가 없을 때만 게시 실패가 최초 오류가 될 수 있다. T16/T24에 두 경우를 구분한 source-only 선언을 보완한다. outcome/result는 incomplete로 내릴 수 있으나 noRetry/CREATE_NEW/privacy/B-N-R 및 terminal<=R 제한을 유지한다.

관련 static oracle/design만 수정하며 actual은 null/NOT_RUN을 유지한다. 정확한 source line/문장 근거는 기존08 보고서와 matching handoff의 R08-TRIAL-001/002 절이다.

기존 제출 package/report/handoff와08pair는 보존한다. 수정본 쓰기는 .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2/와 matching owner report/handoff만. 새 PM compact intent는 .orchestration/reports/PM-first-execution-route-20261009-01/conditional-trial-activation-intent-r2.json(2972bytes/SHA1c89f47f10664e9b501b6deb56b52f7933f60ac84aa2dabf12a5e3275650e951). 이전 intent와 비교해 derivative/고정 preflight argv 경로만 r2로 변경했다. revision/mode/grant/known3/승인/source pins/limits는 유지한다. 동일 미활성·미소진 grant PM-PURE-FAKE-TRIAL-20261009-01, 동일 evidence/reservation을 유지하고 새grant·시도횟수·reservation 생성 없음. 기존 intent·승인clause·run_fake·원본16·accepted828inventory·old121declarations·wire16·shared4는 변경하지 않는다. Active authority의 intent pin만 새 r2 intent로 파생하고 전역 1MiB/active/core/manifest/pair 상한을 유지한다. 경로 바인딩과 sealed command 변경은 필수 파생 수정으로 명시하고 불필요한 변경은 하지 않는다.

완료조건은 최종 두 finding 해결의 source/design 대응, 두 소비자의 동일 gate, 주 오류 보존, 수정본 source/manifest/integrity/exact command/ownerpair의 정확한 봉인과 예산 준수, READY_FOR_REVIEW_SOURCE_AND_COMMAND_ONLY 제출이다. 재검토는 수정 지점과 경로/intent 파생 binding·예산·보존 영향만 다룬다. 완료된 계약·privacy·inventory 승인은 다시 열지 않는다. source/design 대조는 실제 동작 성공이 아니다.

검증은 named source plaintext와 저장 JSON/해시/크기/유한 비교만 허용한다. candidate parser/AST/import/compile/functions/helper/fake/harness/encoder/fit/runtime/probe/query 실행은 금지하며 NOT_RUN 이유를 기록한다. 사용자 직접 일반PowerShell1회 승인은 유지되지만 독립 source/exactcommand ACCEPTED와 PM final seals 전에 명령 전달·실행 활성화 금지. agent 실행권한 없음.

난이도 상: 두 소비자 admission 정합성과 실패증거 보존이 단일 시도·진단 신뢰성에 영향을 준다. 요청 gpt-6.1-sol/high, actual은 확인증거 없으면 unverified. 새 지원/subagent/chat/TaskID 생성 금지; 기존03/08 재사용, 진행 중 동일 작업 중복 배정 금지. 공유상태 PM 단일 작성, owner는 자기 새 package/report/handoff 및 own final만 작성하고 outgoing 없이 PM이 수신한다.

Phase1/2 ACCEPTED,Phase3 IN_PROGRESS,12AC NOT_RUN/fullQ0 NO_GO/PROOF BLOCKED/oldgrants CONSUMED/failedPython395970 UNKNOWN/noRetry 유지. Git mutation/CommitPush/배포/설정·보안·ACL·계정/설치·수리·대체runtime/DB초기화/사용자데이터 삭제/운영복사·build 없음. 삭제 필요 없음; 현재폴더의 승인된 정확대상만 휴지통, 외부대상은 직접허락, 불가하면 보존. 실제 cwd가 다르면 현재루트에서 안전하게 named 작업 가능한지 먼저 확인하고 차단 시 기록·무재시도·우회없음.
