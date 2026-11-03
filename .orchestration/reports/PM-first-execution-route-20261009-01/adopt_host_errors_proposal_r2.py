"""PM saved-file proposal adoption and decision packet; no candidate code evaluation."""
import hashlib, json, pathlib, stat

ROOT = pathlib.Path('C:/Dev/qa-visual-automation')
DIR = ROOT / '.orchestration/reports/PM-first-execution-route-20261009-01'
assert pathlib.Path.cwd() == ROOT

def read(p):
    assert ROOT in p.parents
    for a in [p, *p.parents]:
        s = a.lstat()
        assert not stat.S_ISLNK(s.st_mode) and not (getattr(s, 'st_file_attributes', 0) & 0x400)
    s = p.stat()
    assert stat.S_ISREG(s.st_mode) and s.st_size <= 1048576
    b = p.read_bytes()
    t = p.stat()
    assert (s.st_ino, s.st_size, s.st_mtime_ns) == (t.st_ino, t.st_size, t.st_mtime_ns)
    b.decode('utf-8-sig')
    return b

def pin(p):
    b = read(p)
    return dict(path=p.relative_to(ROOT).as_posix(), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())

def save(p, b):
    assert ROOT in p.parents and len(b) <= 16384
    with p.open('xb') as f:
        f.write(b)
    assert read(p) == b
    return pin(p)

def encoded(x):
    return (json.dumps(x, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8')

intake_path = DIR / 'host-errors-r2-review-pair-intake-receipt.json'
assert pin(intake_path) == dict(path=intake_path.relative_to(ROOT).as_posix(), bytes=1932, sha256='d3b0a98ef61dce7ef5b5f1e09f47709f2829421568435c3faa9cec0a4e7a3801')
intake = json.loads(read(intake_path))
expected_review = [(11211, 'a7bbeee9094e03af04852fa9787808ee71da7595daddc44620f2b0bd3c71ffeb'), (2806, 'd2025e7e110fe43fef90d1ad74389c46f34f78e86209859b4e6f1ca0568eaf3b')]
verdict = 'ACCEPTED_UNAPPLIED_HOST_ERROR_CHANGE_PROPOSAL_ONLY_WITH_SOURCE_AND_BEHAVIOR_NOT_RUN'
for name, expected in zip(('report', 'handoff'), expected_review):
    item = intake[name]
    assert (item['bytes'], item['sha256']) == expected and pin(ROOT / item['path']) == item
    text = read(ROOT / item['path']).decode('utf-8-sig')
    assert verdict in text and 'findings=[]; resolved=[R08-HOST-01,R08-HOST-02]' in text
for item in intake['r2_owner_artifacts']:
    assert pin(ROOT / item['path']) == item
assert intake['source_input_count'] == 167 and intake['source_input_bytes'] == 3622635 and intake['source_drift'] == []
future = ROOT / '.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-host-errors-source-20261009-01/wrapper.ps1'
assert not future.exists()
execution = dict(id='01a11f03-8ce5-74d2-b4a3-2aa2466e22cb', status='completed', error=None, startedAt=1791521688, completedAt=1791522024, durationMs=335801)
adoption = dict(status='PASS_PM_EXACT_INDEPENDENT_UNAPPLIED_R2_PROPOSAL_ADOPTION_ONLY', accepted_scope=verdict, findings=[], resolved=['R08-HOST-01', 'R08-HOST-02'], review_pair_intake=pin(intake_path), report=intake['report'], handoff=intake['handoff'], pair_bytes=intake['pair_bytes'], owner_artifacts=intake['r2_owner_artifacts'], reviewer_execution=execution, reviewer_external_final='msg_031d9189b7802d63016ac874e3350c8191a2d540780ef7ee4c', whole_pair_reads=['794fa1/exit0_complete', '66eb05/exit0_complete'], saved_identity_check='c6b794/exit0', source_input_count=167, source_input_bytes=3622635, source_drift=[], source_correction_authorized=False, user_run_authorized=False, candidate_execution='NOT_RUN', behavior_tests=0, closed_attempt='CLOSED_NO_RETRY_NO_RESET_CAUSE_START_RESERVATION_UNKNOWN', actual_q0_authorized=False, limitation='Proposal acceptance only; no source application, syntax, host compatibility, runtime, behavior or Phase3 acceptance')
adoption_pin = save(DIR / 'host-errors-r2-proposal-adoption-receipt.json', encoded(adoption))
decision = '''# PM01 — 검토 완료된 host/error 패치의 소스 한정 적용 결정

READY_FOR_ONE_USER_SOURCE_SCOPE_DECISION / 2026-10-09.
현재 루트 C:/Dev/qa-visual-automation. Phase1/2 ACCEPTED, Phase3 IN_PROGRESS.
이 문서는 기존 DRAFT와 기존 source/보고서/승인/소진된 시도를 변경하지 않는 새 인계다.

## 사용자에게 필요한 결정 한 가지

독립 검토를 마친 r2 미적용 패치를 **새 실행불활성 wrapper.ps1와 Backend03 자체 증빙에만 적용**하도록 source-only 수정 범위를 허용할지 결정한다. 추천: 이 한정된 소스 수정 허용.

정확한 새 대상:
C:/Dev/qa-visual-automation/.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-host-errors-source-20261009-01/wrapper.ps1

수정 내용은 param 직후 무조건 준비 전용 토큰+return, 그 아래 dormant Core PowerShell>=7.5 전제 검사, 고정 allowlist 오류 토큰, receipt 인코딩 실패 때 첫 primary를 전달하고 return하는 local catch다. 과거 flags/grant/seals로 준비 전용 return을 우회하는 경로를 만들지 않는다. raw exception/path/stack 출력이나 fallback/복구 IO/재시도는 추가하지 않는다. 제어된 토큰은 LF 포함 최대39 ASCII bytes<=기존 console128 설계다. 실제 출력/Start/종료 증거는 아니다.

현재 소스는 아직 생성·적용하지 않았다. Source correction authorized=false, user run authorized=false. 허용 후 기존03에 정확한 wrapper-only 적용과 자체 증빙을 배정하고, 새 소스 봉인을 접수한 뒤 기존08의 변경 소스 독립 검토를 거친다. PM은 제품 소스를 직접 구현하지 않는다.

## 범위가 필요한 이유와 한계

직전 결과 접수 인계가 source/package 수정을 금지한 상태여서 이번에 허용된 준비는 미적용 patch/report/handoff까지였다. 일반 진행 지시를 소스 수정 범위로 확대하지 않았다. 관련 근거:
C:/Dev/qa-visual-automation/.orchestration/handoffs/PM-reported-r2-outcome-intake-20261009-01.md
C:/Dev/qa-visual-automation/.orchestration/handoffs/PM-host-errors-source-only-decision-20261009-01.md
AGENTS의 기존 역할 범위·독립 승인 유지 규칙도 적용한다. 이는 sandbox/자동 승인 거부나 보증자료 재질문이 아니라 현재 결과 접수 범위에서 새 소스 수정 범위로 넘어가는 결정이다.

Windows PowerShell5.1 지원/환경 복구/원래 원인 해결을 보장하지 않는다. 사용자 단서 `dows PowerShe`는 partial manual clue이며 판본·버전·원인 UNKNOWN이다. Parse/parameter/engine/스크립트 진입 전 오류는 guard가 포괄하지 않는다. Stage는 소스 진행 표시일 뿐 Start0/1·reservation 소진·완전 종료 증거가 아니다.

현재 결정에서 preflight.py, wrapper-inputs.json, publication-integrity.json, both-consumer rebinding은 제외하며 **별도 후속 명시적 범위 결정**이 필요하다. 실행 veto 제거/활성화도 별도 리뷰·권한 게이트다. 후보 parser/AST/import/compile/functions/helpers/encoder/fake/runtime/probe/대체runtime/새grant/reset/재시도/실제 조회/VM/copy/build/설치/설정·ACL보안/DB·사용자데이터삭제/CommitPush는 포함하지 않는다. 삭제할 필요가 없으며 증빙과 타 역할 변경을 보존한다.

## 독립 판정과 정확한 제출 봉인

Task PREP-DESKTOP-ISOLATION-CAPABILITY-001 / Backend03: r2 미적용 제안 DONE.
Task REVIEW-DESKTOP-ISOLATION-PREPARATION-001 / 기존08 「리뷰」: r2 제안 독립 재검토 DONE/ACCEPTED.
Revision host-errors-unapplied-change-proposal-20261009-01-r2.
두 작업 상 / requested gpt-6.1-sol/high / actual unverified. 신뢰 경계·오류 우선순위 영향 때문에 상을 유지했다. PM 문서·상태 정리는 하 난이도이며 새 모델 작업 배정 없음.
판정 ACCEPTED_UNAPPLIED_HOST_ERROR_CHANGE_PROPOSAL_ONLY_WITH_SOURCE_AND_BEHAVIOR_NOT_RUN; findings=[]; HOST01/02 RESOLVED_SOURCE_PROPOSAL_ONLY.
Reviewer completed turn01a11f03-8ce5-74d2-b4a3-2aa2466e22cb/error=null, final msg_031d9189b7802d63016ac874e3350c8191a2d540780ef7ee4c.

Root 아래 정확한 제출:
- .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-host-errors-draft-20261009-01-r2.patch: 9326 bytes / SHA256 9f51170ad24388d43ee50835352cbcfcc964730424906b5ad47dfe1d06866d38.
- matching reports .md: 12226 / 872b89299591856940561f0bbe0b8fea6a4e13f46de577716d559c4620ab9992.
- matching handoffs .md: 2257 / d8eb0436d9854ac41a65ccec25241b228dbd217cda374f7003f0b1803552313e.
- .orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-host-errors-proposal-20261009-01-r2.md: 11211 / a7bbeee9094e03af04852fa9787808ee71da7595daddc44620f2b0bd3c71ffeb.
- matching handoffs .md: 2806 / d2025e7e110fe43fef90d1ad74389c46f34f78e86209859b4e6f1ca0568eaf3b.
- immutable reference .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2/wrapper.ps1: 69305 / f69225b5f7c146d7b242a22f15337a0062a0c6e1e3b564677006ec3c02672bde.

독립 계수:16 hunks/연속 diff 변경블록17/net112. Owner의 논리 수정수18과 구분한다.
PM adoption .orchestration/reports/PM-first-execution-route-20261009-01/host-errors-r2-proposal-adoption-receipt.json:
ADOPTION_PIN

## 실제 확인과 미실행

PM 794fa1/66eb05 exit0: 독립 report/handoff 전체 읽기, final 외부 봉인과 일치. c6b794/exit0: -I -S -B로 PM intake_host_errors_review_r2.py 저장자료 검사만 1회 수행; pair14017<=16384, 기존167pins/3622635bytes·r1owner/review·history 불변 PASS. 후보 코드를 import/구문검사/적용/실행하지 않았다. Reviewer 텍스트 문맥·계수·토큰 산술 PASS는 행동 PASS가 아니다.
H01..14/H11a..d expected-only/actual=null/NOT_RUN. 실제 행동 테스트0; reported fake UNVERIFIED_NO_RECEIPT; 기존 시도 CLOSED/noRetry/noReset/cause-start-reservation UNKNOWN. FullQ0 NO_GO/12AC NOT_RUN/PROOF BLOCKED/395970 UNKNOWN noRetry/과거 source-only 승인 유지. Phase3 ACCEPTED 선언 없음.

## 다음 순서

PM exact proposal adoption 및 공유4 일치 -> 「지시」에 한정 결정안1회 전달 -> 직접 사용자 범위 결정 접수 -> 허용 시 기존03 source-only 적용 -> PM exact 새 소스 접수 -> 기존08 변경 소스 독립 검토. 승인 전 새 소스 또는 후속 binding/실행을 활성화하지 않는다. 새 채팅·TaskID·지원 작업·알림 자동화 생성 없음. 전달 성공/실제 게시/사용자 수신·결정은 구분한다. Branch/commit null/null.
'''.replace('ADOPTION_PIN', json.dumps(adoption_pin, ensure_ascii=False))
decision_path = ROOT / '.orchestration/handoffs/PM-host-errors-source-only-decision-reviewed-20261009-01.md'
decision_pin = save(decision_path, decision.encode('utf-8'))
r = json.loads(read(ROOT / '.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'))
assert r['host_errors_proposal_20261009']['source_correction_authorized'] is False
assert r['host_errors_proposal_20261009']['execution_authorized'] is False
ops = []
def op(keys, value):
    d = r
    for key in keys[:-1]:
        d = d[key]
    ops.append(dict(keys=keys, expected=d.get(keys[-1]), value=value))
stage = 'HOST_ERRORS_R2_UNAPPLIED_PROPOSAL_ACCEPTED_SOURCE_ONLY_SCOPE_DECISION_PENDING'
op(['status'], stage)
updates = dict(r['project_state_updates'])
updates.update(current_milestone=stage, active_roles=['01'], waiting_roles=['02','03','04','05','06','07','08','09'])
op(['project_state_updates'], updates)
for tid in ('PREP-DESKTOP-ISOLATION-CAPABILITY-001','REVIEW-DESKTOP-ISOLATION-PREPARATION-001'):
    op(['tasks',tid,'status'], 'DONE')
    op(['tasks',tid,'review_result'], 'ACCEPTED')
    op(['tasks',tid,'accepted_scope'], verdict)
    op(['tasks',tid,'pm_adoption'], adoption_pin)
    op(['tasks',tid,'owner_scope'], 'DONE_UNAPPLIED_PROPOSAL_ONLY_SOURCE_APPLICATION_AND_BEHAVIOR_NOT_AUTHORIZED')
op(['tasks','REVIEW-DESKTOP-ISOLATION-PREPARATION-001','execution'], execution)
op(['host_errors_proposal_20261009','status'], 'R2_FINITE_PROPOSAL_ACCEPTED_SOURCE_ONLY_SCOPE_DECISION_PENDING')
op(['host_errors_proposal_20261009','r2_final_adoption'], adoption_pin)
op(['host_errors_proposal_20261009','reviewed_decision'], decision_pin)
op(['host_errors_proposal_20261009','decision_delivery'], 'NOT_SENT')
patch_pin = save(DIR / 'host-errors-r2-proposal-adoption-state.patch.json', encoded(dict(operations=ops)))
print(json.dumps(dict(status='PASS_PM_SAVED_PROPOSAL_ADOPTION_AND_REVIEWED_DECISION_PREPARED', adoption=adoption_pin, decision=decision_pin, state_patch=patch_pin, source_correction_authorized=False, user_run_authorized=False)))
