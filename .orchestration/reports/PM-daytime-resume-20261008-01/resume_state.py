"""PM saved-byte/JSON bookkeeping only; no reviewed-source import or execution."""
import copy
import hashlib
import json
import os
from pathlib import Path
import stat

ROOT = Path('C:/Dev/qa-visual-automation')
DIR = ROOT / '.orchestration/reports/PM-daytime-resume-20261008-01'
RECORD = ROOT / '.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
REV = 'management-wrapper-preparation-20261008-01'
PREP = 'PREP-DESKTOP-ISOLATION-CAPABILITY-001'
REVIEW = 'REVIEW-DESKTOP-ISOLATION-PREPARATION-001'

def read(path):
    assert path == ROOT or ROOT in path.parents
    for ancestor in [path, *path.parents]:
        info = ancestor.lstat()
        assert not stat.S_ISLNK(info.st_mode) and not (getattr(info, 'st_file_attributes', 0) & 0x400)
    before = path.stat()
    assert stat.S_ISREG(before.st_mode) and before.st_size <= 1048576
    data = path.read_bytes()
    after = path.stat()
    assert (before.st_ino, before.st_size, before.st_mtime_ns) == (after.st_ino, after.st_size, after.st_mtime_ns)
    return data

def main():
    assert Path.cwd() == ROOT
    old = read(RECORD)
    assert old == read(DIR / 'record-before.json')
    assert hashlib.sha256(old).hexdigest() == '6d2ac9f5134a54584f4d09a949e4dffa1a2c2afde766b2e0408af241f15d8951'
    rec = json.loads(old)
    assert rec['status'] == 'PAUSED_BY_DIRECT_USER_SHUTDOWN_AFTER_R3_SOURCE_REVIEW'
    previous = {key: copy.deepcopy(rec.get(key)) for key in ('status','current_stage','next','project_state_updates','operational_control_20261008','next_source_review')}
    previous['tasks'] = {key: copy.deepcopy(rec['tasks'][key]) for key in (PREP, REVIEW)}
    assert 'pre_daytime_resume_wrapper_20261008' not in rec['history']
    rec['history']['pre_daytime_resume_wrapper_20261008'] = {'event':'DAYTIME_DIRECT_HUMAN_RESUME_WRAPPER_PREPARATION_ONLY', 'prior':previous, 'snapshot':'.orchestration/reports/PM-daytime-resume-20261008-01/record-before.json'}
    activation = '.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-wrapper-20261008-01.md'
    activation_raw = read(ROOT / activation)
    policy_raw = read(ROOT / 'AGENTS.md')
    snapshot_raw = read(DIR / 'AGENTS-before.md')
    assert len(snapshot_raw) == 9012 and hashlib.sha256(snapshot_raw).hexdigest() == '622d7b46d2f59b53205c11ce9261657f37e9651fbab2e6e57ce28f147e01eb2e'
    rec['tasks'][PREP] = dict(owner='03',status='READY',revision=REV,review_result=None,
        goal='Concrete pure-fake wrapper/pre-import bootstrap/bounded evidence/DRAFT guide preparation',
        scope='Exclusive NEW22-leaf wrapper package and ownpair; STATIC_ONLY; preserve original R3 and12 nonrunner modules',
        dependency='Satisfied direct human resume+approved management preparation+adopted independent R3 source verdict+idle03+finite PM NEW claims',
        completion='Exact new binding/receipt source, draft guide, independently declared NOT_RUN cases, manifest/pins/finite limitations submitted sourceRFR',
        verification='Named saved text/JSON/hash/size/UTF8/nonreparse/sequential/static coherence only; no reviewed-source execution',
        difficulty='high',reason='Pre-import runtime/module binding, bounded stdout-stderr/partial evidence and false admission risk',
        requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',
        activation=activation,activation_sha256=hashlib.sha256(activation_raw).hexdigest(),activation_bytes=len(activation_raw),
        package='.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261008-01/',
        delivery='NOT_SENT_YET',execution='NOT_STARTED_NEW_REVISION',test_status='Behavior0/actualnull/NOT_RUN; static cases are declarations',
        prior_source_revision='management-implementation-20261006-03',prior_source_review_result='ACCEPTED_STATIC_SOURCE_ONLY_WITH_BEHAVIOR_NOT_RUN',
        remaining_gate='Exact new source submission/PM pins -> independent08 wrapper review -> separate userchoice/actualbehavior/independentbehaviorreview')
    rec['tasks'][REVIEW] = dict(owner='08',status='BLOCKED',revision=REV,review_result=None,
        last_completed_revision='management-implementation-20261006-03',last_completed_review_result='ACCEPTED',
        accepted_prior_scope='R3 STATIC_SOURCE_ONLY_WITH_BEHAVIOR_NOT_RUN;003/prior9/C01 closed and not reopened',
        goal='Independent new wrapper/bootstrap/binding/receipt delta and affected source review only',
        scope='Future exclusive NEW08 wrapper report/handoff pair after PM exact source intake; no closed source/architecture re-audit',
        dependency='BLOCKED on exact NEW03 wrapper source submission/pins and finite PM review activation; not behavior prerequisite for a static review',
        completion='Scoped ACCEPTED or CHANGES_REQUESTED and finite concrete command/evidence limitations; behavior/userchoice/Q0 not accepted',
        verification='Independent finite source/pins/expected outcome judgment only; no runtime or source evaluation',
        difficulty='high',reason='Independent reachable effects, pre-import trust boundary, stderr/output and evidence completeness',
        requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',
        delivery='NOT_SENT_DEPENDENCY_BLOCKED',execution='NOT_STARTED_NEW_REVISION',test_status='NOT_RUN; no behavioral PASS',
        findings=[],support_status='Reuse historical Hubble; no new support generation')
    rec.update(status='DIRECT_HUMAN_RESUMED_STATIC_WRAPPER_PREPARATION_READY',current_revision=REV,
        current_stage='WRAPPER_STATIC_PREPARATION_READY_SOURCE_R3_PRESERVED_BEHAVIOR_NOT_RUN',current_stage_date_kst='2026-10-08',
        next='Existing03 static wrapper preparation -> exact PM source intake -> existing08 new wrapper-only review -> concrete separate user execution choice; no runtime now',
        pm_report='.orchestration/reports/PM-daytime-resume-20261008-01/README.md')
    rec['next_source_review'] = dict(task_id=REVIEW,owner='08',revision=REV,status='BLOCKED',delivery='Not dispatched; requires NEW03 source/pins/PM activation',
        requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',scope='New wrapper delta only; adopted R3 history preserved')
    rec['project_state_updates']['current_milestone'] = rec['current_stage']
    rec['project_state_updates']['active_roles'] = ['01','03']
    rec['project_state_updates']['waiting_roles'] = ['02','04','05','06','07','08','09']
    if REVIEW not in rec['project_state_updates']['blocked_tasks']:
        rec['project_state_updates']['blocked_tasks'].append(REVIEW)
    rec['operational_control_20261008'] = dict(status='DIRECT_HUMAN_RESUMED_STATIC_PREPARATION',original_pm_sole_writer=True,candidate_transfer=False,
        direct_human_thread='01a0d49d-f040-7e93-954c-25fcebdae0a8',direct_human_turn='01a11b7f-11ca-7da2-a073-cc39c1bddc6e',
        direct_human_message='01a11b7f-1386-7162-9fe5-cb571e62c922',authority_report=rec['pm_report'],new_shutdown_deadline=None,
        prior_cutoffs='Historical nighttime checkpoint preserved; do not apply to this direct resume',automatic_execution=False,
        next_direct_human_resume_required=False,role_execution_claim='03 assigned READY, actual new start not yet observed;08 blocked',
        deletion_policy='Necessary exact inside-root targets via Recycle Bin only; outside requires exact explicit human permission; unavailable means preserve; no deletion needed',
        live_policy=dict(path='AGENTS.md',bytes=len(policy_raw),sha256=hashlib.sha256(policy_raw).hexdigest()),
        historical_policy=dict(path='.orchestration/reports/PM-daytime-resume-20261008-01/AGENTS-before.md',bytes=9012,sha256=hashlib.sha256(snapshot_raw).hexdigest()),
        frozen_manifest_policy='Preserve original review58/current59; NEW derivative maps old AGENTS to exact snapshot and pins live policy separately')
    rec['current_implementation_gate']['wrapper_preparation'] = 'STATIC_ONLY_AUTHORIZED; full behavior gate unchanged'
    rec['external_user_fake_execution_gate']['wrapper_preparation'] = 'New finite source preparation only; no user command/run activated'
    rec['coordination_notice'] = 'Current direct human resume/NEW wrapper revision supersedes historical PAUSED; R3 source acceptance retained; sent/start/submit/review distinct'
    data=(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')
    assert len(data)<=1048576
    tmp=RECORD.with_name('record.daytime-resume-pm.tmp')
    assert not tmp.exists()
    with tmp.open('xb') as file:
        file.write(data);file.flush();os.fsync(file.fileno())
    assert read(RECORD)==old
    os.replace(tmp,RECORD)
    assert read(RECORD)==data
    print(json.dumps(dict(status='PASS_SAVED_RECORD_ONLY',revision=REV,backend='READY',review='BLOCKED',old_tasks_preserved=True,
        behavior='NOT_RUN',actual_q0='NO_GO',activation_sha256=hashlib.sha256(activation_raw).hexdigest(),activation_bytes=len(activation_raw))))

if __name__=='__main__':
    main()
