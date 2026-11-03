"""PM saved R2 review delivery/start metadata only; no reviewed source execution."""
import hashlib
import json
import os
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'
RECORD=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
def main():
    assert Path.cwd()==ROOT
    old=RECORD.read_bytes(); rec=json.loads(old)
    receipt=json.loads((DIR/'r2-review-dispatch-receipt.json').read_bytes())
    row=rec['tasks'][receipt['task_id']]
    assert row['status']=='READY' and row['revision']==receipt['revision']
    activation=(ROOT/receipt['activation']).read_bytes()
    assert len(activation)==receipt['activation_bytes'] and hashlib.sha256(activation).hexdigest()==receipt['activation_sha256']
    assert receipt['delivery_result']['isError'] is False
    assert receipt['observed_turn']['status']=='inProgress' and receipt['observed_turn']['error'] is None
    backend=receipt['backend_completion_snapshot']['polls'][0]['latestTurn']
    assert backend['id']=='01a11bcd-6dc9-71c0-9261-b57a2c1ee181' and backend['status']=='completed' and backend['error'] is None
    snapshot=DIR/'record-before-r2-review-delivery.json'
    with snapshot.open('xb') as file: file.write(old)
    row.update(status='IN_PROGRESS',delivery='SEND_SUCCEEDED_EXISTING08_R2_FINITE_REVIEW',execution=receipt['observed_turn'],dispatch_receipt='.orchestration/reports/PM-daytime-resume-20261008-01/r2-review-dispatch-receipt.json')
    rec['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']['execution']=backend
    rec.update(status='R2_CORRECTION_SOURCE_INTAKEN_INDEPENDENT_REREVIEW_DISPATCHED_AND_STARTED',current_stage='WRAPPER_R2_INDEPENDENT08_STATIC_REVIEW_IN_PROGRESS_BEHAVIOR_NOT_RUN')
    rec['project_state_updates']['current_milestone']=rec['current_stage']
    rec['next_source_review'].update(status='IN_PROGRESS',delivery=row['delivery'],execution=receipt['observed_turn'],dispatch_receipt=row['dispatch_receipt'])
    rec['operational_control_20261008']['role_execution_claim']='03 R2 finalsource submitted/PM136pins verified/RFR/appturn completed errornull;08 newR2appturn inProgress/errornull; independentverdict pending'
    rec['operational_control_20261008']['wrapper_r2_review_dispatch']=row['dispatch_receipt']
    rec['coordination_notice']='R2source intake complete;existing08 finite001002 re-review sent/actualstart observed;findings OPEN and all runtime gates closed'
    assert rec['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN' and not rec['external_user_fake_execution_gate']['user_run_authorized']
    data=(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert len(data)<=1048576
    tmp=RECORD.with_name('record.wrapper-r2-review-delivery-pm.tmp');assert not tmp.exists()
    with tmp.open('xb') as file:file.write(data);file.flush();os.fsync(file.fileno())
    assert RECORD.read_bytes()==old;os.replace(tmp,RECORD);assert RECORD.read_bytes()==data
    print(json.dumps(dict(status='PASS_SAVED_R2_REVIEW_DELIVERY_METADATA_ONLY',reviewer='IN_PROGRESS',backend='READY_FOR_REVIEW',backend_turn_status='completed',turn=receipt['observed_turn']['id'],actual_model='unverified',behavior='NOT_RUN',findings_open=2)))
if __name__=='__main__':main()
