"""PM saved R2 source receipt and finite re-review readiness, not source execution."""
import hashlib
import json
import os
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'
RECORD=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
def main():
    assert Path.cwd()==ROOT
    old=RECORD.read_bytes();rec=json.loads(old)
    prep=rec['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001'];review=rec['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
    assert prep['status']=='IN_PROGRESS' and review['status']=='BLOCKED' and prep['revision']==review['revision']=='management-wrapper-preparation-20261008-02'
    receipt_raw=(DIR/'wrapper-r2-intake-receipt.json').read_bytes()
    assert len(receipt_raw)==2146 and hashlib.sha256(receipt_raw).hexdigest()=='2d13b175504ee9df7767a2787d968f8de5a12e271bfd6e63333066c96f4f6f9f'
    receipt=json.loads(receipt_raw);index=receipt['index'];data_index=(ROOT/index['path']).read_bytes()
    assert len(data_index)==index['bytes'] and hashlib.sha256(data_index).hexdigest()==index['sha256']
    assert receipt['status']=='PASS_PM_R2_INDEPENDENT_SAVED_DATA_INTAKE_ONLY'
    snapshot=DIR/'record-before-r2-review.json';assert not snapshot.exists()
    with snapshot.open('xb') as file:file.write(old);file.flush();os.fsync(file.fileno())
    assert snapshot.read_bytes()==old
    path='.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-wrapper-20261008-02.md'
    activation=(ROOT/path).read_bytes();activation.decode('utf-8','strict')
    prep.update(status='READY_FOR_REVIEW',delivery='FinalR2 source delivered; PM570ea4 independent136saved-input exact intake complete',
        execution='R2finite source-preparation slice submitted; appfinalstatus separately observed; allbehaviorNOT_RUN',
        pm_intake=receipt,publication=dict(report=receipt['report'],handoff=receipt['handoff'],manifest=receipt['manifest'],integrity=receipt['integrity'],golden=receipt['golden']),
        owner_source_status='CORRECTED_PENDING_INDEPENDENT08',review_result=None,test_status='75declarations actualnull/NOT_RUN; PMsaved-byte/metadata checks PASS only')
    review.update(status='READY',dependency='Satisfied formalR2sourceRFR/fullpairread/PM570ea4 frozen136pins/domain/source-golden data checks/08idle/exactNEWpairabsent',
        activation=path,activation_sha256=hashlib.sha256(activation).hexdigest(),activation_bytes=len(activation),
        review_inputs=index,delivery='NOT_SENT_EXACT_R2_ACTIVATION_READY',execution='NOT_STARTED_R2_REVIEW')
    rec.update(status='R2_CORRECTION_SOURCE_INTAKEN_INDEPENDENT_REREVIEW_READY',current_stage='WRAPPER_R2_SOURCE_RFR_INDEPENDENT08_READY_BEHAVIOR_NOT_RUN',
        next='Existing08 only001002/affectedgoldenprivacybinding R2source rereview -> PMexactpairintake; execution/usercommand stillNO_GO')
    rec['project_state_updates']['current_milestone']=rec['current_stage'];rec['project_state_updates']['active_roles']=['01','08'];rec['project_state_updates']['waiting_roles']=['02','03','04','05','06','07','09']
    rec['project_state_updates']['blocked_tasks']=[p for p in rec['project_state_updates']['blocked_tasks'] if p!='REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
    rec['next_source_review'].update(status='READY',delivery=review['delivery'],activation=path,review_inputs=index)
    rec['operational_control_20261008']['wrapper_r2_source_intake']=dict(receipt='.orchestration/reports/PM-daytime-resume-20261008-01/wrapper-r2-intake-receipt.json',index=index,scope='SAVED_SOURCE_INTEGRITY_ONLY_FINDINGS_CLOSURE_PENDING')
    rec['operational_control_20261008']['role_execution_claim']='03R2finalsourcesubmitted/PMexactintake complete/RFR;08R2READY not yet dispatched;001002notclosed'
    rec['coordination_notice']='R2 source/golden metadata intake complete and independentfinite08READY; do not mark001002closed/behavioraccepted from owner data checks'
    assert rec['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN' and not rec['external_user_fake_execution_gate']['user_run_authorized']
    data=(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert len(data)<=1048576
    tmp=RECORD.with_name('record.r2-review-activation-pm.tmp');assert not tmp.exists()
    with tmp.open('xb') as file:file.write(data);file.flush();os.fsync(file.fileno())
    assert RECORD.read_bytes()==old;os.replace(tmp,RECORD);assert RECORD.read_bytes()==data
    print(json.dumps(dict(status='PASS_SAVED_R2_REVIEW_READY_ONLY',backend='READY_FOR_REVIEW',reviewer='READY',activation_sha256=hashlib.sha256(activation).hexdigest(),activation_bytes=len(activation),behavior='NOT_RUN')))
if __name__=='__main__':main()
