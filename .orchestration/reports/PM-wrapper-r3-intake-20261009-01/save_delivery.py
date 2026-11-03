"""PM saved new R3 review delivery/start metadata only."""
import hashlib
import json
import os
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-wrapper-r3-intake-20261009-01';RECORD=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
def main():
    assert Path.cwd()==ROOT
    old=RECORD.read_bytes();rec=json.loads(old);receipt=json.loads((DIR/'review-dispatch-receipt.json').read_bytes());row=rec['tasks'][receipt['task_id']]
    assert row['status']=='READY' and row['revision']==receipt['revision'] and row['review_result'] is None
    data=(ROOT/receipt['activation']).read_bytes();assert len(data)==receipt['activation_bytes'] and hashlib.sha256(data).hexdigest()==receipt['activation_sha256']
    assert receipt['delivery_result']['isError'] is False and receipt['observed_turn']['status']=='inProgress' and receipt['observed_turn']['error'] is None
    row.update(status='IN_PROGRESS',delivery='SEND_SUCCEEDED_EXISTING08_NEW_R3_ONLY002_STATIC_REVIEW',execution=receipt['observed_turn'],dispatch_receipt='.orchestration/reports/PM-wrapper-r3-intake-20261009-01/review-dispatch-receipt.json',test_status='101declarations/16wireNOT_RUN;actualbehavior0;source-only independent review')
    rec.update(status='R3_FINAL_SOURCE_INTAKEN_NEW_ONLY002_INDEPENDENT_REVIEW_DISPATCHED_AND_STARTED',current_stage='WRAPPER_R3_ONLY002_INDEPENDENT08_STATIC_REVIEW_IN_PROGRESS_BEHAVIOR_NOT_RUN')
    rec['project_state_updates']['current_milestone']=rec['current_stage']
    rec['next_source_review'].update(status='IN_PROGRESS',delivery=row['delivery'],execution=row['execution'],dispatch_receipt=row['dispatch_receipt'])
    rec['operational_control_20261008']['wrapper_r3_review_dispatch']=row['dispatch_receipt']
    rec['operational_control_20261008']['role_execution_claim']='03R3finalsourceRFR/completed;PM119pins/domain/preservation exact;08NEW_R3turninProgress/errornull/only002privacy/localpair-only;independentverdict pending'
    rec['coordination_notice']='R3newfinite002 review sent/actualstart observed;001sourceclosed preserved/002OPEN/101behaviorNOT_RUN/allruntimegatesclosed'
    assert rec['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN' and not rec['external_user_fake_execution_gate']['user_run_authorized']
    result=(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(result)<=1048576
    tmp=RECORD.with_name('record.wrapper-r3-review-delivery-pm.tmp');assert not tmp.exists()
    with tmp.open('xb') as f:f.write(result);f.flush();os.fsync(f.fileno())
    assert RECORD.read_bytes()==old;os.replace(tmp,RECORD);assert RECORD.read_bytes()==result
    print(json.dumps(dict(status='PASS_SAVED_NEW_R3_REVIEW_DISPATCH_ONLY',backend='READY_FOR_REVIEW',reviewer='IN_PROGRESS',turn=row['execution']['id'],actual_model='unverified',behavior='NOT_RUN',finding002='OPEN_PENDING_INDEPENDENT08')))
if __name__=='__main__':main()
