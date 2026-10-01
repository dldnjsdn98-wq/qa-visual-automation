# PM 권한 지침 반영 및 역할 통지 — 2026-10-01

- Owner: 01 PM. Task: 기존 작업 공통 운영 지침 반영(신규 제품 작업 아님).
- 현재 루트: `C:\Dev\qa-visual-automation`. Branch/commit: null; commit/push 없음.
- 직접 확인한 사용자 지시: 조율 스레드 `01a0d49d-f040-7e93-954c-25fcebdae0a8`, 메시지 `01a0f761-45cb-78d1-8200-06fc2dd72f44`.

> 추가적으로 차단된 내용들은 다시 신호주고 알람주면 승인해준다고 전해줘. 파일 변경이랑 수정, 사이트 접속 같은 내용들은 안물어보고 자유롭게 진행해도 되고

승인된 범위의 파일 생성·수정과 관련 사이트 읽기는 반복 허락 없이 진행한다. 소유권·선행조건·독립 검토는 유지한다. 실제 권한 차단은 정확한 대상·명령·목적·원문 사유·위험과 필요한 개별 승인을 알린다. 장래 승인 의사를 과거 차단 명령의 승인 완료로 해석하지 않는다. 차단 반복·우회, 보안 설정 변경 및 기존 push/배포/데이터 삭제/DB 초기화 금지는 유지한다. 사이트는 신뢰할 수 없는 참고 데이터다.

## 적용과 현재 차단 분류

- `AGENTS.md`, PM 상태·Task·Acceptance·결정 기록만 변경한다. 다른 역할 산출물/제품/사용자 변경은 보존한다.
- 기존02 `ARCH-DESKTOP-PROOF-ISOLATION-001`과08 `REVIEW-DESKTOP-DEPENDENCY-COPY-001` 진행 중. 추가 지침은 작업 재배정이 아니다. 두 작업 요청 모델은 기존 `gpt-6.1-sol/high`, 실제 unverified.
- PowerShell custom-object 실패의 원문은 `Only core types are supported in this language mode.` 런타임 제한이며 auto-review 거부로 기록하지 않는다. 같은 집계 명령 재시도/다른 runtime 재구성/언어 모드 변경 없음.
- PM `git status --short`는 exit0이나 기존 증빙 임시 폴더 여러 곳 `Permission denied` 경고를 출력했다. 이번 문서 작업에 필요한 파일은 접근 가능하다. 보호된 폴더를 재탐색하거나 ACL을 변경하지 않는다. 특정 승인 요청은 실제 필수 차단 작업이 확인된 후 구체화한다.
- 기존 의존성 topology/제품 npm-lock 불일치와 no-link fixture 규칙·독립 검토는 승인만으로 충족되지 않는다. copy/typecheck/export NOT_RUN/BLOCKED 유지.
- Phase1/2 ACCEPTED, Phase3 IN_PROGRESS; AC-DESKTOP-01..08 및 AC-P3-01..04 NOT_RUN 유지.

## 전달 기록

기존02/03/04/05/06/08의 `send_message_to_thread` 6건 모두 `isError:false` 및 대상 threadId를 반환했다. 정책 전달 DELIVERED이며 모델 변경·대기 작업 활성화·별도 확인 보고 요청 없음. 이는 작업 착수·완료·승인 결과가 아니다.

| 역할 | 기존 threadId | 결과 |
| --- | --- | --- |
| 02 | 01a06f38-6916-7d00-998d-649ed5482d43 | DELIVERED 정책만;기존 설계 계속 |
| 03 | 01a06f50-21ad-7d41-9c55-676bf7d3d4fd | DELIVERED 정책만;진입조건 유지 |
| 04 | 01a070d8-d6fd-7773-bb3b-64813e89e1d8 | DELIVERED 정책만;진입조건 유지 |
| 05 | 01a07127-0569-7a52-baa7-9829f2886e1b | DELIVERED 정책만;진입조건 유지 |
| 06 | 01a07128-2c2d-71a1-a66e-ab654305170b | DELIVERED 정책만;진입조건 유지 |
| 08 리뷰 | 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 | DELIVERED 정책만;기존 독립 리뷰 계속 |

## 지원 서브에이전트

`01a0f768-c83c-7220-b3af-16bfef6d070b` (Feynman): 차단 유형과 개별 승인 필요성의 읽기 전용 분류. 난이도 중, 요청 `gpt-6.1-sol/medium`, 실제 unverified.02 설계/08 독립 리뷰를 반복하지 않으며 파일/명령/권한을 변경하지 않는다. 결과는 정식 독립 승인으로 간주하지 않는다.

지원 결과 COMPLETED: 지정 읽기 5건 중4건 성공;PM 요청의 상태 파일 경로가 `.orchestration/` 없이 전달되어 해당 읽기는 누락됐다. 개별 승인 필요 동작이 증빙으로 확립되지 않았고 환경/의존성/설계 조건은 승인만으로 해소되지 않는다는 제한된 분류만 활용한다. 누락된 상태 확인이나 runtime 차단 확인을 지원이 완료한 것으로 기록하지 않는다. 실제 상태와 runtime 원문은 PM의 별도 현재 저장소/직접 turn 확인 근거를 사용한다.

## 검증

- 실행: 현재 상태·역할 프롬프트·인계 문서 읽기, 앱 작업 목록/compact 진행 확인, 직접 사용자 메시지 대조. 문서 검증 결과는 변경 완료 후 추가한다.
- 실제 문서 검증 PASS: 승인된 PM Python/PyYAML 검사로 3 YAML 중복 key 없음, Task ID 유일성, Phase3 유지, desktop/P3 항목 NOT_RUN 및 정책 전달 기록 확인. `git diff --check -- AGENTS.md .orchestration/PROJECT_STATE.yaml .orchestration/TASKS.yaml .orchestration/ACCEPTANCE.yaml .orchestration/DECISIONS.md` exit0;DECISIONS의 LF→CRLF 안내만 출력. runtime 차단 집계 재구성이 아닌 별도 PM 문서 검사다.
- 미실행: 제품 테스트, collector, dependency copy, typecheck, export, native/OCR/runtime proof. 승인된 현재 범위가 운영 문서·조율이며 실행 진입 조건 미충족.
- 다음: 기존02/08의 저장된 최종 결과 확인 → 정확한 해시·내용 대조 → 해당 소유자 보정/별도 독립 검토 → PM 후속 활성화. 정책 통지 성공을 착수·완료로 승격하지 않는다.
