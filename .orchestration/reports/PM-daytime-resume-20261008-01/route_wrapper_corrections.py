"""PM saved final independent disposition and finite dependent correction revision."""
import copy
import hashlib
import json
import os
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'
RECORD=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
PREP='PREP-DESKTOP-ISOLATION-CAPABILITY-001'
REVIEW='REVIEW-DESKTOP-ISOLATION-PREPARATION-001'
REV='management-wrapper-preparation-20261008-02'
def main():
    assert Path.cwd()==ROOT
    old=RECORD.read_bytes();rec=json.loads(old)
    assert rec['tasks'][PREP]['status']=='READY_FOR_REVIEW' and rec['tasks'][REVIEW]['status']=='IN_PROGRESS'
    snapshot=DIR/'record-before-wrapper-corrections-r2.json';assert not snapshot.exists()
    with snapshot.open('xb') as file:file.write(old);file.flush();os.fsync(file.fileno())
    assert snapshot.read_bytes()==old
    raw=(DIR/'wrapper-review-final-intake.json').read_bytes()
    assert len(raw)==1373 and hashlib.sha256(raw).hexdigest()=='a1bdd98351908654d0b309bc002606622f3a6a90aae3d1e8bb2b75805fc1bfb3'
    receipt=json.loads(raw);assert receipt['review_result']=='CHANGES_REQUESTED'
    previous=dict(tasks={t:copy.deepcopy(rec['tasks'][t]) for t in (PREP,REVIEW)},stage=rec['current_stage'],next_source_review=copy.deepcopy(rec['next_source_review']),
        final_review=receipt,fullpair_read_receipt='46dcb9/exit0',pm_pin_intake_receipt='f59353/exit0')
    previous['tasks'][PREP]['review_result']='CHANGES_REQUESTED'
    previous['tasks'][REVIEW].update(status='DONE',review_result='CHANGES_REQUESTED',pm_intake=receipt)
    rec['history']['wrapper_source_r1_reviewed_20261008']=previous
    path='.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-wrapper-corrections-20261008-02.md'
    activation=(ROOT/path).read_bytes();activation.decode('utf-8','strict')
    rec['tasks'][PREP]=dict(owner='03',status='READY',revision=REV,review_result=None,
        goal='Only R08-WRAP-001 retained-input independent golden/digest binding and002 decoded privacy correction',
        scope='Exclusive NEW23leaf correction package+ownpair;14 accepted preserved bytes/case construction; no model rewrite',
        dependency='Satisfied final independent08CHANGES_REQUESTED pair/f59353PMpins/03idle/NEWr2claims absent/finite PM scope',
        completion='Corrected source/independent sealed goldens/newNOT_RUN mutations/final source seals/domain arithmetic/ownpair RFR; not finding closure',
        verification='Named saved text/JSON/hash/size/UTF8/nonreparse/sequential/plaintext preservation/staticchecks only',
        difficulty='high',reason='Prevent lost retained evidence and decoded privatepath being falsely complete; finite known NEWconsumer fixes',
        requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',
        activation=path,activation_sha256=hashlib.sha256(activation).hexdigest(),activation_bytes=len(activation),
        package='.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261008-02/',
        permitted_package_leaves=23,additional_golden_file='retained-input-goldens.json',required_findings=copy.deepcopy(receipt['findings']),
        prior_wrapper_revision='management-wrapper-preparation-20261008-01',prior_wrapper_review_result='CHANGES_REQUESTED',
        delivery='NOT_SENT_YET',execution='NOT_STARTED_R2_CORRECTION',test_status='All actualnull/NOT_RUN; no reviewedsource execution',
        support_status='Parent03 finite slice; no new support generation; historical Hubble reused')
    rec['tasks'][REVIEW]=dict(owner='08',status='BLOCKED',revision=REV,review_result=None,
        last_completed_revision='management-wrapper-preparation-20261008-01',last_completed_review_result='CHANGES_REQUESTED',
        goal='Finite001/002 independent correction closure and actually affected golden/binding/privacy consumers',
        scope='Future exclusive NEW08r2pair after exact NEW03submission/PMpins; no R3/architecture/closedfinding/Hubble repeat',
        dependency='BLOCKED_NEW03_R2_CORRECTION_SOURCE_SUBMISSION_AND_PM_ACTIVATION',
        completion='Source-only disposition with001/002 CLOSED_SOURCE_ONLY or finite residual OPEN; no behavior/usercommand approval',
        verification='Independent source/golden/mutation/staticpins only; actualbehaviorNOT_RUN',
        difficulty='high',reason='Independent source-to-golden binding and escaped/nested privacy enforcement',
        requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',
        delivery='NOT_SENT_DEPENDENCY_BLOCKED',execution='NOT_STARTED_R2_REVIEW',findings=copy.deepcopy(receipt['findings']),test_status='NOT_RUN')
    rec.update(status='WRAPPER_R1_CHANGES_REQUESTED_ADOPTED_R2_STATIC_CORRECTION_READY',current_revision=REV,
        current_stage='WRAPPER_TWO_OPEN_FINDINGS_R2_STATIC_CORRECTION_READY_BEHAVIOR_NOT_RUN',
        next='Existing03 finite001/002 STATICcorrections -> exact PMsubmissionintake -> existing08 finite rereview; usercommand/runtime still NO_GO')
    rec['project_state_updates']['current_milestone']=rec['current_stage']
    rec['project_state_updates']['active_roles']=['01','03'];rec['project_state_updates']['waiting_roles']=['02','04','05','06','07','08','09']
    if REVIEW not in rec['project_state_updates']['blocked_tasks']:rec['project_state_updates']['blocked_tasks'].append(REVIEW)
    rec['next_source_review']=dict(task_id=REVIEW,owner='08',revision=REV,status='BLOCKED',delivery='Not sent; newR2source/pins/PMentry required',
        requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',scope='001/002 only and actually affected source')
    rec['operational_control_20261008']['wrapper_r1_review_adoption']=receipt
    rec['operational_control_20261008']['role_execution_claim']='R1 review finalsourceCHANGES_REQUESTED adopted;03R2READY not yet sent;08R2BLOCKED'
    rec['external_user_fake_execution_gate']['source_gate']='OriginalR3acceptedsource retained; NEWwrapperR1CHANGES_REQUESTED001002OPEN; no runtime/usercommand grant'
    rec['coordination_notice']='Exact independent R1 twofinding verdict adopted; only finite R2 correction NEWscope ready. OriginalR3/history and all executiongates unchanged'
    assert rec['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN' and not rec['external_user_fake_execution_gate']['user_run_authorized']
    data=(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert len(data)<=1048576
    tmp=RECORD.with_name('record.wrapper-r2-correction-pm.tmp');assert not tmp.exists()
    with tmp.open('xb') as file:file.write(data);file.flush();os.fsync(file.fileno())
    assert RECORD.read_bytes()==old;os.replace(tmp,RECORD);assert RECORD.read_bytes()==data
    print(json.dumps(dict(status='PASS_SAVED_R1_REVIEW_ADOPTION_R2_CORRECTION_ONLY',r1_verdict='CHANGES_REQUESTED',open_findings=2,
        backend='READY',reviewer='BLOCKED',activation_sha256=hashlib.sha256(activation).hexdigest(),activation_bytes=len(activation),runtime='NOT_AUTHORIZED')))
if __name__=='__main__':main()
