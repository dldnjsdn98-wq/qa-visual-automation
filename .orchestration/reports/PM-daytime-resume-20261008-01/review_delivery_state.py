"""PM saved review delivery/start metadata only; no reviewed-source execution."""
import json
import os
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'
RECORD=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
def main():
    assert Path.cwd()==ROOT
    old=RECORD.read_bytes();rec=json.loads(old)
    receipt=json.loads((DIR/'review-dispatch-receipt.json').read_bytes())
    row=rec['tasks'][receipt['task_id']]
    assert row['status']=='READY' and row['revision']==receipt['revision']
    assert receipt['observed_turn']['status']=='inProgress' and receipt['observed_turn']['error'] is None
    row.update(status='IN_PROGRESS',delivery='SEND_SUCCEEDED_EXISTING08_REVIEW; no new chat',execution=receipt['observed_turn'],
        dispatch_receipt='.orchestration/reports/PM-daytime-resume-20261008-01/review-dispatch-receipt.json')
    rec.update(status='WRAPPER_INDEPENDENT_STATIC_REVIEW_DISPATCHED_AND_STARTED',current_stage='WRAPPER_INDEPENDENT08_STATIC_REVIEW_IN_PROGRESS_BEHAVIOR_NOT_RUN')
    rec['project_state_updates']['current_milestone']=rec['current_stage']
    rec['next_source_review'].update(status='IN_PROGRESS',delivery=row['delivery'],execution=receipt['observed_turn'],dispatch_receipt=row['dispatch_receipt'])
    rec['operational_control_20261008']['role_execution_claim']='03 finalsource submitted/PMpins verified/RFR;08 NEWappturn inProgress/errornull; independentverdict not yet observed'
    rec['operational_control_20261008']['wrapper_review_dispatch']=row['dispatch_receipt']
    rec['coordination_notice']='Exact NEWwrapper owner submission/PM saved-byte intake complete; existing08 sent and actualturn started for source-only review; all behavior/execution gates unchanged'
    assert rec['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN' and not rec['external_user_fake_execution_gate']['user_run_authorized']
    data=(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert len(data)<=1048576
    tmp=RECORD.with_name('record.wrapper-review-delivery-pm.tmp');assert not tmp.exists()
    with tmp.open('xb') as file:file.write(data);file.flush();os.fsync(file.fileno())
    assert RECORD.read_bytes()==old;os.replace(tmp,RECORD);assert RECORD.read_bytes()==data
    print(json.dumps(dict(status='PASS_REVIEW_DELIVERY_SAVED_METADATA_ONLY',reviewer='IN_PROGRESS',turn=receipt['observed_turn']['id'],backend='READY_FOR_REVIEW',actual_model='unverified',behavior='NOT_RUN')))
if __name__=='__main__':main()
