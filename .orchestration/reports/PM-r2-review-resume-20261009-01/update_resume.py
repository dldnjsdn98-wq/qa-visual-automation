"""PM saved metadata only: unfinished review resumed after separate audit."""
import json
import os
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-r2-review-resume-20261009-01'
RECORD=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
def main():
    assert Path.cwd()==ROOT
    old=RECORD.read_bytes();rec=json.loads(old);receipt=json.loads((DIR/'dispatch-receipt.json').read_bytes())
    row=rec['tasks'][receipt['task_id']]
    assert row['status']=='IN_PROGRESS' and row['revision']==receipt['revision'] and row['review_result'] is None
    assert receipt['delivery_result']['isError'] is False
    prior=receipt['before_snapshot']['polls'][0]
    assert prior['thread']['status']['type']=='idle' and prior['latestTurn']['status']=='completed' and prior['latestTurn']['error'] is None
    assert receipt['observed_turn']['status']=='inProgress' and receipt['observed_turn']['error'] is None
    assert receipt['observed_turn']['id']!=prior['latestTurn']['id']
    with (DIR/'record-before-resume.json').open('xb') as f:f.write(old)
    assert 'review_resume_20261009' not in rec
    rec['review_resume_20261009']=dict(previous_review_row=json.loads(json.dumps(row)),previous_app_turn=prior['latestTurn'],previous_final_scope='HISTORICAL_SEND_AUDIT_ONLY_NOT_R2_PRODUCT_REVIEW',prior_audit_no_retry=True,current_restrictions='No reviewer outgoing messages/settings/permission expansion; localpair and ownfinal only',dispatch_receipt='.orchestration/reports/PM-r2-review-resume-20261009-01/dispatch-receipt.json',source_pins='136unchanged_5f11bc_exit0',reason='Same unfinished finite review; priorappcompleted but R2finalpair absent',actual_model='unverified',behavior='NOT_RUN')
    row.update(delivery='SEND_SUCCEEDED_EXISTING08_R2_REMAINING_STATIC_REVIEW_RESUME',execution=receipt['observed_turn'],dispatch_receipt=rec['review_resume_20261009']['dispatch_receipt'],resume_handoff=receipt['resume_handoff'])
    rec.update(status='R2_REMAINING_INDEPENDENT_STATIC_REVIEW_RESUMED_AFTER_SEPARATE_AUDIT',current_stage='WRAPPER_R2_INDEPENDENT08_STATIC_REVIEW_RESUMED_BEHAVIOR_NOT_RUN')
    rec['project_state_updates']['current_milestone']=rec['current_stage']
    rec['next_source_review'].update(status='IN_PROGRESS',delivery=row['delivery'],execution=row['execution'],dispatch_receipt=row['dispatch_receipt'])
    rec['operational_control_20261008']['role_execution_claim']='03R2 RFR;08 priorapp completed separate historicalaudit only/noR2finalpair;08 resumed remaining finite review newappturn inProgress/errornull, no outgoing reviewer messages'
    rec['coordination_notice']='Existing08 unfinishedR2 resumed once/actualstart observed;oldsend audit not product failure/permission block;001002OPEN/allruntimegatesclosed'
    assert rec['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN' and not rec['external_user_fake_execution_gate']['user_run_authorized']
    data=(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(data)<=1048576
    tmp=RECORD.with_name('record.r2-review-resume-20261009-pm.tmp');assert not tmp.exists()
    with tmp.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
    assert RECORD.read_bytes()==old;os.replace(tmp,RECORD);assert RECORD.read_bytes()==data
    print(json.dumps(dict(status='PASS_SAVED_REVIEW_RESUME_METADATA_ONLY',reviewer='IN_PROGRESS',turn=row['execution']['id'],product_review_result=None,behavior='NOT_RUN',actual_model='unverified')))
if __name__=='__main__':main()
