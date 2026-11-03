"""PM saved exact source submission and dependent static review activation."""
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
    assert prep['status']=='IN_PROGRESS' and review['status']=='BLOCKED'
    assert prep['revision']==review['revision']=='management-wrapper-preparation-20261008-01'
    receipt=json.loads((DIR/'wrapper-intake-receipt.json').read_bytes());index=receipt['index']
    raw=(ROOT/index['path']).read_bytes();assert len(raw)==index['bytes'] and hashlib.sha256(raw).hexdigest()==index['sha256']
    assert receipt['status']=='PASS_PM_INDEPENDENT_SAVED_DATA_INTAKE_ONLY'
    snapshot=DIR/'record-before-wrapper-review.json';assert not snapshot.exists()
    with snapshot.open('xb') as file:file.write(old);file.flush();os.fsync(file.fileno())
    assert snapshot.read_bytes()==old
    path='.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-wrapper-20261008-01.md'
    activation=(ROOT/path).read_bytes();activation.decode('utf-8','strict')
    prep.update(status='READY_FOR_REVIEW',delivery='Final03pair and24publications delivered; PM36d2fa exact independent saved-byte intake completed',
        execution='Owner source-preparation slice completed/submitted; full behavior NOT_RUN; app turn final status observed separately',
        pm_intake=receipt,publication=dict(report=receipt['final_report'],handoff=receipt['final_handoff'],manifest=receipt['final_manifest'],integrity=receipt['final_integrity']),
        review_result=None,remaining_gate='Independent08 new wrapper source review; no user runtime activation',test_status='PM staticpins/identity/domain checks PASS;46authoredcases and allbehavior NOT_RUN')
    review.update(status='READY',dependency='Satisfied final03sourceRFR/fullpairread/PM36d2fa frozen106savedfilepins/08idle/NEWpairclaimsabsent',
        activation=path,activation_sha256=hashlib.sha256(activation).hexdigest(),activation_bytes=len(activation),
        review_inputs=index,delivery='NOT_SENT_READY_EXACT_STATIC_ACTIVATION',execution='NOT_STARTED_NEW_WRAPPER_REVIEW',
        completion='Static wrapper-only ACCEPTED or finite CHANGES_REQUESTED plus separate future usercommand NO_GO/readiness; fullbehavior still NOT_RUN')
    rec.update(status='FINAL_WRAPPER_SOURCE_INTAKEN_DEPENDENT_STATIC_REVIEW_READY',current_stage='WRAPPER_NEW_SOURCE_RFR_INDEPENDENT08_READY_BEHAVIOR_NOT_RUN',
        next='Dispatch existing08 finite newwrapper static review; exact finalpair intake then source fixes/readiness assessment; no runtime now')
    rec['project_state_updates']['current_milestone']=rec['current_stage']
    rec['project_state_updates']['active_roles']=['01','08']
    rec['project_state_updates']['waiting_roles']=['02','03','04','05','06','07','09']
    rec['project_state_updates']['blocked_tasks']=[p for p in rec['project_state_updates']['blocked_tasks'] if p!='REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
    rec['next_source_review'].update(status='READY',delivery='Exact PM static activation ready, not yet sent',activation=path,review_inputs=index)
    rec['operational_control_20261008']['role_execution_claim']='03 exact finalsource submitted/PM intake completed, app finalstatus separately;08 READY, sent/start not yet observed'
    rec['operational_control_20261008']['wrapper_final_source_intake']=dict(receipt='.orchestration/reports/PM-daytime-resume-20261008-01/wrapper-intake-receipt.json',index=index,scope='STATIC_ONLY_NO_BEHAVIOR_OR_EXECUTION_ADOPTION')
    rec['coordination_notice']='New03 final wrapper source independently intakePASS; dependent08READY static-only. OriginalR3 source acceptance unchanged; no runtime/userchoice/behavior gate opened'
    assert rec['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN' and not rec['external_user_fake_execution_gate']['user_run_authorized']
    data=(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert len(data)<=1048576
    tmp=RECORD.with_name('record.wrapper-review-activation-pm.tmp');assert not tmp.exists()
    with tmp.open('xb') as file:file.write(data);file.flush();os.fsync(file.fileno())
    assert RECORD.read_bytes()==old;os.replace(tmp,RECORD);assert RECORD.read_bytes()==data
    print(json.dumps(dict(status='PASS_SAVED_SOURCE_REVIEW_ACTIVATION_ONLY',backend='READY_FOR_REVIEW',reviewer='READY',activation_sha256=review['activation_sha256'],activation_bytes=len(activation),behavior='NOT_RUN')))
if __name__=='__main__':main()
