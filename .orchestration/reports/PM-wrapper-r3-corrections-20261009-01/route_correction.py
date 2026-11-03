"""PM saved R2 disposition adoption and finite002 successor readiness only."""
import copy
import hashlib
import json
import os
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-wrapper-r3-corrections-20261009-01'
RECORD=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
PREP='PREP-DESKTOP-ISOLATION-CAPABILITY-001';REVIEW='REVIEW-DESKTOP-ISOLATION-PREPARATION-001'
REV='management-wrapper-preparation-20261009-03'
def main():
    assert Path.cwd()==ROOT
    old=RECORD.read_bytes();rec=json.loads(old);receipt=json.loads((DIR/'review-final-intake.json').read_bytes())
    assert rec['tasks'][PREP]['status']=='READY_FOR_REVIEW' and rec['tasks'][REVIEW]['status']=='IN_PROGRESS'
    assert rec['tasks'][PREP]['revision']==rec['tasks'][REVIEW]['revision']==receipt['revision']=='management-wrapper-preparation-20261008-02'
    assert receipt['review_result']=='CHANGES_REQUESTED' and [f['status'] for f in receipt['findings']]==['CLOSED_SOURCE_ONLY','OPEN']
    observations=json.loads((DIR/'role-observations.json').read_bytes())
    back=json.loads(observations['backend']['content'][0]['text'])['polls'][0];review=json.loads(observations['reviewer']['content'][0]['text'])['polls'][0]
    for p in (back,review):assert p['thread']['status']['type']=='idle' and p['latestTurn']['status']=='completed' and p['latestTurn']['error'] is None
    package='.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261009-03/'
    ownreport=package.rstrip('/')+'.md';ownhandoff=ownreport.replace('/reports/','/handoffs/')
    assert all(not (ROOT/p).exists() for p in (package,ownreport,ownhandoff))
    activationpath='.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-wrapper-corrections-20261009-03.md'
    activation=(ROOT/activationpath).read_bytes();activation.decode('utf-8','strict')
    with (DIR/'record-before-r3.json').open('xb') as f:f.write(old)
    history=dict(tasks={t:copy.deepcopy(rec['tasks'][t]) for t in (PREP,REVIEW)},stage=rec['current_stage'],next_source_review=copy.deepcopy(rec['next_source_review']),final_review=receipt,pm_pin_intake='4992c7/exit0',fullpair_read='ef5ff0/c2f6ee exit0')
    history['tasks'][PREP]['review_result']='CHANGES_REQUESTED'
    history['tasks'][REVIEW].update(status='DONE',review_result='CHANGES_REQUESTED',findings=copy.deepcopy(receipt['findings']),execution=review['latestTurn'],pm_intake=receipt)
    assert 'wrapper_source_r2_reviewed_20261009' not in rec['history'];rec['history']['wrapper_source_r2_reviewed_20261009']=history
    preserved=copy.deepcopy(receipt['findings'][0]);residual=copy.deepcopy(receipt['findings'][1])
    rec['tasks'][PREP]=dict(owner='03',status='READY',revision=REV,review_result=None,goal='Only residual002 secondaryUnicode-before-separators and embedded absolute-drive detector correction',scope='Exclusive NEW23leaf R3derivative+ownpair;preserve001/golden/14acceptedbytes/runnerregions',dependency='Satisfied exactR2finalpair/4992c7 intake/finite disposition/03idle/NEWclaims absent',completion='Finite002source fixes/newNOT_RUNcases/newseals/domain/context arithmetic/ownpair RFR;not closure',verification='Named saved text/JSON/hash/size/UTF8/nonreparse/sequential/plaintext/staticchecks only',difficulty='high',reason='Two known privacyfalseacceptance residuals before resultpublication;bounded source changes',requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',activation=activationpath,activation_sha256=hashlib.sha256(activation).hexdigest(),activation_bytes=len(activation),package=package,permitted_package_leaves=23,required_findings=[residual],preserved_source_closures=[preserved],prior_wrapper_revision=receipt['revision'],prior_wrapper_review_result='CHANGES_REQUESTED',delivery='NOT_SENT_R3_READY',execution='NOT_STARTED_R3_CORRECTION',test_status='Prior75NOT_RUN;newfinite declarations NOT_RUN/nobehavior',support_status='Parent03 finite002 slice;completed support reused/no new support')
    rec['tasks'][REVIEW]=dict(owner='08',status='BLOCKED',revision=REV,review_result=None,last_completed_revision=receipt['revision'],last_completed_review_result='CHANGES_REQUESTED',goal='Future independent002privacy residual closure and actually affected consumers',scope='New finalR3submission only;no completedR2review/001/R3architecture/Hubble repeat',dependency='BLOCKED_NEW03_R3_FINAL_SOURCE_SUBMISSION_AND_PM_EXACT_INTAKE_ACTIVATION',completion='Finite002source disposition;001 preserved unless concrete affecteddefect;no behavior/runtime acceptance',verification='Named saved source/NOT_RUNmutation/staticpins only',difficulty='high',reason='Independent privacy normalization/boundary false acceptance risk',requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',delivery='NOT_SENT_DEPENDENCY_BLOCKED',execution='NOT_STARTED_R3_REVIEW',findings=copy.deepcopy(receipt['findings']),test_status='NOT_RUN',transmission_restriction='Localpair/ownfinal only;no outgoing reviewer PMmessages')
    rec.update(status='R2_INDEPENDENT_CHANGES_REQUESTED_ADOPTED_ONLY002_R3_CORRECTION_READY',current_revision=REV,current_stage='WRAPPER_ONLY002_R3_STATIC_CORRECTION_READY_BEHAVIOR_NOT_RUN',next='Existing03 residual002 sourcecorrection -> exactPMnewsubmission intake -> newindependent08 finite review;runtime/usercommandNO_GO')
    rec['project_state_updates'].update(current_milestone=rec['current_stage'],active_roles=['01','03'],waiting_roles=['02','04','05','06','07','08','09'])
    if REVIEW not in rec['project_state_updates']['blocked_tasks']:rec['project_state_updates']['blocked_tasks'].append(REVIEW)
    rec['next_source_review']=dict(task_id=REVIEW,owner='08',revision=REV,status='BLOCKED',delivery='Not sent;R3source/pins/PMentry required',requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',scope='Only002/actuallyaffectedprivacy;001sourceclosed preserved',transmission='Localpair only;no outgoingreviewermessages')
    rec['operational_control_20261008']['wrapper_r2_review_adoption']=receipt
    rec['operational_control_20261008']['role_execution_claim']='R2review completed/CHANGES_REQUESTED adopted;001sourceclosed/002open;03R3READY notyet sent;08R3BLOCKED'
    rec['external_user_fake_execution_gate']['source_gate']='OriginalR3source acceptance retained;wrapperR2CHANGES_REQUESTED001CLOSED_SOURCE_ONLY/002OPEN;R3correctionpending;no runtime/usercommandgrant'
    rec['coordination_notice']='R2exactindependentverdict adopted;only002 successor correction READY;001closed/historypreserved;allbehavior/runtimegatesclosed'
    assert rec['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN' and not rec['external_user_fake_execution_gate']['user_run_authorized']
    data=(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(data)<=1048576
    tmp=RECORD.with_name('record.wrapper-r3-route-pm.tmp');assert not tmp.exists()
    with tmp.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
    assert RECORD.read_bytes()==old;os.replace(tmp,RECORD);assert RECORD.read_bytes()==data
    print(json.dumps(dict(status='PASS_PM_R2_SOURCE_DISPOSITION_ADOPTION_ONLY002_R3_READY',backend='READY',reviewer='BLOCKED',closed_source_only=['R08-WRAP-001'],open=['R08-WRAP-002'],activation_bytes=len(activation),activation_sha256=hashlib.sha256(activation).hexdigest(),runtime_authorized=False)))
if __name__=='__main__':main()
