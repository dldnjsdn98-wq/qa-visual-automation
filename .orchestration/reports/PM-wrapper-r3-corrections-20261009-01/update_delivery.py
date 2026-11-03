"""PM saved R3 derivative dispatch metadata; product finding002 only."""
import hashlib
import json
import os
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-wrapper-r3-corrections-20261009-01';RECORD=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
def main():
    assert Path.cwd()==ROOT
    old=RECORD.read_bytes();rec=json.loads(old);receipt=json.loads((DIR/'dispatch-receipt.json').read_bytes());row=rec['tasks'][receipt['task_id']]
    assert row['status']=='READY' and row['revision']==receipt['revision']
    data=(ROOT/receipt['activation']).read_bytes();assert len(data)==receipt['activation_bytes'] and hashlib.sha256(data).hexdigest()==receipt['activation_sha256']
    assert receipt['delivery_result']['isError'] is False and receipt['observed_turn']['status']=='inProgress' and receipt['observed_turn']['error'] is None
    row.update(status='IN_PROGRESS',delivery='SEND_SUCCEEDED_EXISTING03_ONLY002_R3_STATIC_CORRECTION',execution=receipt['observed_turn'],dispatch_receipt='.orchestration/reports/PM-wrapper-r3-corrections-20261009-01/dispatch-receipt.json')
    rec.update(status='R2_SOURCE_DISPOSITION_ADOPTED_ONLY002_R3_CORRECTION_DISPATCHED_AND_STARTED',current_stage='WRAPPER_ONLY002_R3_STATIC_CORRECTION_IN_PROGRESS_BEHAVIOR_NOT_RUN')
    rec['project_state_updates']['current_milestone']=rec['current_stage']
    rec['operational_control_20261008']['wrapper_r3_dispatch']=row['dispatch_receipt']
    rec['operational_control_20261008']['role_execution_claim']='08R2review DONE/CHANGES_REQUESTED adopted001sourceclosed002open;03R3newturninProgress/errornull;08R3BLOCKED until newsource/pins/PMactivation'
    rec['coordination_notice']='Only002R3source correction sent/actualstart observed;001sourceclosed/R2review/history preserved;new08review blocked/allruntimegatesclosed'
    assert rec['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN' and not rec['external_user_fake_execution_gate']['user_run_authorized']
    result=(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(result)<=1048576
    tmp=RECORD.with_name('record.wrapper-r3-delivery-pm.tmp');assert not tmp.exists()
    with tmp.open('xb') as f:f.write(result);f.flush();os.fsync(f.fileno())
    assert RECORD.read_bytes()==old;os.replace(tmp,RECORD);assert RECORD.read_bytes()==result
    print(json.dumps(dict(status='PASS_SAVED_R3_DELIVERY_METADATA_ONLY',backend='IN_PROGRESS',reviewer_next='BLOCKED',reviewer_last='DONE_CHANGES_REQUESTED',closed_source_only=['R08-WRAP-001'],open=['R08-WRAP-002'],actual_model='unverified',behavior='NOT_RUN')))
if __name__=='__main__':main()
