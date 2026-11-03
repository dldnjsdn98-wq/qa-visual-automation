# 기존02 — 승인된 한정 fake trial 정책 반영

현재 루트 C:/Dev/qa-visual-automation. Task ARCH-DESKTOP-Q0-SPEC-001 재사용, 새 revision pure-fake-trial-admission-20261009-01. 기존 management-admission r2 DONE/ACCEPTED는 역사로 보존, 다시 열지 않는다. PM 단일 공유 상태 writer.

직접 사용자 승인: PM01 질문 call_5a71fd26285648709c4d6e277651f130에 답변 `네, 제시한 한정 정책과 조건부 1회 실행 승인`. .orchestration/reports/PM-first-execution-route-20261009-01/user-conditional-trial-authority.json 및 해시 고정된 승인 packet .orchestration/handoffs/PM-first-execution-route-20261009-01.md(9344bytes/d99fccd47188081d4dbc3ab9ec9eedc597a6e83bed35bf8d1d975cd6e5b8e648)를 먼저 전체 읽는다. 권한은 새 한정 정책/준비와 독립 검토·PM exact 채택 충족 뒤 사용자 일반 PowerShell 직접 trial1회. 현재 명령 활성화/실제 실행은 아직 아님. 승인 반복 질문 금지.

목표: 실행 전에 전체 전이 runtime/controller/loader 신원을 확정해야 하는 현 wrapper 조건을 **이 새 순수fake1회만** 명시적으로 면제하는 구현 가능한 짧은 계약을 작성한다. 기존 실제Q0 계약은 보존. 첫 trial에서 실제 runtime/registration/output-fit/동작 증거를 얻고 후속 독립 판정하며, 성공 결과를 최초 trial의 선행조건으로 요구하지 않는다.

범위: known launcher/.venv configuration/확인 가능한 base executable와 reviewed source/manifest/inventory/seals/정확한 argv를 사전 고정, unknown transitive stdlib/DLL/PowerShell/.NET/OSloader 신원은 UNKNOWN으로 기록. mismatch 거절, 완전한 allowlist/VERIFIED_PINNED/complete=true를 조작하지 않는다. 명시적 trial mode와 conditional grant 조건을 두 소비자에서 같은 의미로 검증하도록 field/판정 규칙을 좁게 정한다. 828기대 목록은 actual과 구분. 실제 OS 접근·runtime discovery는 수행하지 않는다. 기본 사용자경로를 보고서에 기록하지 않는다.

사전/사후 단계 구분, grant ID/reservation의 CREATE_NEW1회·재시도금지·정확한 입력 드리프트 처리, 실행 시작 실패/출력 초과/불일치/timeout/권한 차단 receipt의 honest state를 규정한다. 30초 종료 요청목표, 정확한 owned child에 최대1회 종료 요청, complete stop/resource hardcap 보장 아님. 총 evidence1MiB/stdout196608IncludingLF/stderr16384/receipt32768/privacy/exact828result/immutable runner·원본 보존을 유지한다. 이전 grant 소진/실패395970 UNKNOWN noRetry 불변. 새 승인된 trial은 이전 실패 명령을 다시 실행하는 경로가 아니며 별도 identity와 independently reviewed derivative를 가진다.

출력: NEW docs/architecture/pure-fake-trial-admission-20261009-01.md(목표 <=8192bytes)와 자신의 NEW .orchestration/reports/ARCH-DESKTOP-Q0-SPEC-001-02-pure-fake-trial-20261009-01.md + matching handoffs(합계<=16384bytes). 정확한 변경 clause·implementation owner instructions·finite 정적 판단표·필수 pins·미실행 이유·hash/size 제출. 과거 contract/소스/보고/공유4 수정 금지. 불필요한 새 schema/fixture/testpackage/integrity정리/역사 보증 탐색 없음. 기존 named inputs만 필요한 절을 읽는다:
- docs/architecture/q0-management-admission-amendment-r2.md의 순수fixture/UnavailableRealTransport/증거·결과 범위
- .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-case-binding-20261009-01/{wrapper-inputs.json,preflight.py,wrapper.ps1,README.md}
- .orchestration/reports/PM-first-execution-route-20261009-01/intake-receipt.json
- live AGENTS.md,docs/prompts/02_architect.md 및 필요한 shared 현재 task 상태

authority의 현재 preparation/history와 새 trial 실행권한을 구분한다. 현재 manifest예산이 촘촘하므로 과거 증빙 전체를 새 실행권한 목록에 재귀 추가하지 않는다. 새 mode의 필요한 active authority 최소 집합과 immutable source lineage/context를 분리하는 정확한 대안을 제시하되 기존 evidence/output/privacy 한도를 완화하지 않는다. 변경 필요가 진짜 승인 범위를 넘는다면 해당 부분만 PM에 보고한다.

의존성: 직접 사용자 조건부 정책 승인 충족. 현재08 changed-consumer review와 병렬, reviewer 파일/소스 건드리지 않는다. 완료 조건 READY_FOR_REVIEW; 기존08 새 계약 독립 검토/PM 채택 뒤 기존03이 NEW derivative를 구현한다. 원본 Q0/architecture/Phase 승인을 반복하지 않고 이 새 clause만 검토한다. 사용자에게 다시 보증자료/모델/일반 실행 승인 질문하지 않는다.

난이도 최상, 요청 gpt-6.1-sol/xhigh: pre-start 신원 보장 완화와 단일시도·사전/사후 gate의 false-admission 위험. actual 증거 없으면 unverified. 새로운 지원/subagent/chat/TaskID 생성 없이 이미 승인된 자료 재사용; 필요한 잔여 범위만 수행. native/parser/import/compile/fake/harness/encoder/fit/runtime/probe/query/설치·수리·대체런타임·VM·복사·build·security/config/Git/CommitPush/데이터삭제 없음. 실테스트 NOT_RUN.

own pair/own final만 제출, PM이 직접 수신·채택한다. 전송 성공/착수/제출/독립승인/실행 분리. Phase1/2 ACCEPTED,3 IN_PROGRESS,12AC NOT_RUN/fullQ0 NO_GO/PROOF BLOCKED 유지. 삭제 필요 없음; 필요해도 current root 내부 정확 승인 대상 휴지통만/외부 직접승인/불가 보존.
