# PM r2 사용자 직접 1회 실행 안내 — 조율 채팅 전달용

현재 root C:/Dev/qa-visual-automation. 수신 조율 채팅 「지시」01a0d49d-f040-7e93-954c-25fcebdae0a8. 이 안내는 조율자가 사용자에게 한 번 모아 전달할 정보이며 별도 알림 자동화·독촉을 생성하지 않는다. 같은 조건부 승인 질문을 반복하지 않는다. PM/다른 에이전트는 아래 후보 명령을 실행하지 않는다.

최종08 turn01a11e85-3fa5-7162-9099-ab3e3b72cf3c completed/error=null/820627ms와 own final을 직접 확인했다. PM713560/exit0에서 report19493+handoff6701 전체 읽기; 합26194<=32768. report SHA47a7c37019a51b5a3f75848150cb4deec90c5f86080562135123e9aab3642365, handoff SHAb73d4973d14c52cf7ecc91ed884b873992857c41411dded1e1048867bdd339ea. 독립 verdict ACCEPTED_CONDITIONAL_TRIAL_SOURCE_AND_COMMAND_ONLY_WITH_BEHAVIOR_NOT_RUN/findings[]. R08-TRIAL-001/002는 SOURCE_ONLY 해결, 실제 동작은 NOT_RUN이다.

PM ed34c5/exit0은 정확 pair/index167(3622635bytes)/r2 source·manifest·integrity·명령·intent·same unused grant/예약 부재를 직접 대조해 채택했다. 최종 record .orchestration/reports/PM-first-execution-route-20261009-01/trial-final-adoption-receipt.json:2134bytes/SHA2562b90d8151c6be4367812dd98879df1909c2de8a88b0b211791549a93c3d948a7. 이 record의 effective fixedLaunch=true는 아래 정확 명령에만 적용하고 source manifest의 false는 준비 이력으로 유지한다. AgentExecutionAuthorized=false/actualQ0Authorized=false/transitiveClosureComplete=false. 56321d/exit0 shared4 일치/66IDs/기존승인보존 PASS.

## 사용자에게 전달할 안내

소스·명령 독립 검토와 PM 봉인이 완료됐습니다. 앞서 승인한 한정 범위로 일반 PowerShell에서 아래 명령을 **정확히 한 번** 실행하세요. 프로젝트 .venv의 순수 fake만 수행합니다. 실행 중 후보·환경·운영지침 파일을 변경하지 마세요. 성공·실패·결과 부재 모두 재실행하지 않습니다.

```powershell
& { Set-Location -LiteralPath 'C:/Dev/qa-visual-automation' -ErrorAction Stop; & 'C:/Dev/qa-visual-automation/.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2/wrapper.ps1' -ExplicitReviewedActivation -SealedWrapperSha256 'f69225b5f7c146d7b242a22f15337a0062a0c6e1e3b564677006ec3c02672bde' -SealedManifestSha256 '50aa1c930b3c1d2d03c0044e5c90ab58d97acd673367722e579b8f8dfb57bc2b' -SealedIntegritySha256 (Get-FileHash -LiteralPath 'C:/Dev/qa-visual-automation/.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2/publication-integrity.json' -Algorithm SHA256).Hash.ToLowerInvariant() }
```

실행은 exclusive reservation 생성 시 1회 시도를 소진하며 Start 실패/timeout/응답·receipt 부재에도 되돌리지 않습니다. 30초 진행 중단과 정확히 소유한 자식에 종료 요청 최대1회를 적용하지만, 전이 runtime/controller/loader 신원과 자원/전체 종료는 UNKNOWN이며 hard 종료·격리 보장이 아닙니다. 증거1MiB/출력·receipt 제한은 유지합니다. 실제 조회·Hyper-V/VM/설치·설정/보안 변경·운영 복사·build 범위를 열지 않습니다.

끝난 뒤 **이 조율 채팅**에 출력된 상태 문구와 다음 receipt의 존재 여부/경로를 보내주세요:

`C:\Dev\qa-visual-automation\.orchestration\reports\PM-pure-fake-trial-execution-20261009-01\receipt.json`

receipt가 없거나 게시 불완전/거절 문구가 나오면 그대로 알려주세요. 추가 실행·수리·예약/증거 삭제는 하지 않습니다. receipt나 exit0만으로 실제 PASS를 선언하지 않고 PM 접수 후 기존08이 실제 증거를 독립 검토합니다.

## 현재 상태와 다음 소유자

PREP-DESKTOP-ISOLATION-CAPABILITY-001 및 REVIEW-DESKTOP-ISOLATION-PREPARATION-001의 r2 source/command 범위 DONE/ACCEPTED. 요청 상gpt-6.1-sol/high, actual unverified. 사용자 직접 실행은 준비 완료/미실행이며 아직 증거 미수신이다. Phase1/2 ACCEPTED/Phase3 IN_PROGRESS/fullQ0 NO_GO/12AC NOT_RUN/PROOF BLOCKED/oldgrants CONSUMED/과거395970 UNKNOWN noRetry 유지.

조율자: 위 최종 안내를 이 채팅의 사용자에게 NOTIFY1회로 모아 전달하고 중복 알림·독촉·후보 실행·새 작업 배정 없음. PM: 전달 성공과 실제 사용자 안내/실행/receipt 접수는 구분한다. 사용자 결과 후 saved-data intake→기존08 actual-evidence 독립 검토; 이전 완료 소스 리뷰 재개·실제 PASS 첫trial 사전요구 없음.

이번 PM 검증은 bundled PM saved-data interpreter의 -I -S -B bookkeeping이며 project .venv 시작/후보/runtime/fake/parser/import/compile/probe/query는 NOT_RUN이다. 테스트 과거 결과 전용 없음. Commit/Push·설정/보안/ACL·설치·DB초기화·삭제 없음. 삭제 불필요; 승인 inside-root exact 대상 휴지통/외부 직접허락/불가 보존 정책 유지.
