"""PM saved correction delivery metadata only; no source runtime."""
import json
import os
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'
RECORD=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
def main():
    assert Path.cwd()==ROOT
    old=RECORD.read_bytes();rec=json.loads(old)
    receipt=json.loads((DIR/'r2-dispatch-receipt.json').read_bytes());row=rec['tasks'][receipt['task_id']]
    assert row['status']=='READY' and row['revision']==receipt['revision']
    assert receipt['observed_turn']['status']=='inProgress' and receipt['observed_turn']['error'] is None
    row.update(status='IN_PROGRESS',delivery='SEND_SUCCEEDED_EXISTING03_R2_FINITE_CORRECTIONS',execution=receipt['observed_turn'],
        dispatch_receipt='.orchestration/reports/PM-daytime-resume-20261008-01/r2-dispatch-receipt.json')
    rec.update(status='WRAPPER_R1_CHANGES_REQUESTED_ADOPTED_R2_STATIC_CORRECTION_STARTED',current_stage='WRAPPER_001002_R2_STATIC_CORRECTION_IN_PROGRESS_BEHAVIOR_NOT_RUN')
    rec['project_state_updates']['current_milestone']=rec['current_stage']
    rec['operational_control_20261008']['role_execution_claim']='R1 independent CHANGES_REQUESTED adopted;03R2newturninProgress/errornull;08R2BLOCKED until exact source submission/pins'
    rec['operational_control_20261008']['wrapper_r2_dispatch']=row['dispatch_receipt']
    rec['coordination_notice']='Finite001002 R2sourcecorrection sent/actualstart observed; dependent08BLOCKED; originalR3 accepted/r1 review preserved and all runtime gates closed'
    assert rec['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN' and not rec['external_user_fake_execution_gate']['user_run_authorized']
    data=(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert len(data)<=1048576
    tmp=RECORD.with_name('record.wrapper-r2-delivery-pm.tmp');assert not tmp.exists()
    with tmp.open('xb') as file:file.write(data);file.flush();os.fsync(file.fileno())
    assert RECORD.read_bytes()==old;os.replace(tmp,RECORD);assert RECORD.read_bytes()==data
    print(json.dumps(dict(status='PASS_SAVED_R2_DELIVERY_ONLY',backend='IN_PROGRESS',turn=receipt['observed_turn']['id'],reviewer='BLOCKED',findings_open=2,actual_model='unverified',behavior='NOT_RUN')))
if __name__=='__main__':main()
