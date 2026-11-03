"""PM saved dispatch metadata update only; no reviewed-source execution."""
import json
import os
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'
RECORD=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
def main():
    assert Path.cwd()==ROOT
    old=RECORD.read_bytes();rec=json.loads(old)
    receipt=json.loads((DIR/'dispatch-receipt.json').read_bytes())
    tid=receipt['task_id'];row=rec['tasks'][tid]
    assert row['revision']==receipt['revision'] and row['status']=='READY'
    assert receipt['observed_turn']['status']=='inProgress' and receipt['observed_turn']['error'] is None
    row.update(status='IN_PROGRESS',delivery='SEND_SUCCEEDED_EXISTING03; no new chat',execution=receipt['observed_turn'],
        dispatch_receipt='.orchestration/reports/PM-daytime-resume-20261008-01/dispatch-receipt.json')
    rec.update(status='STATIC_WRAPPER_PREPARATION_DISPATCHED_AND_STARTED',current_stage='WRAPPER_STATIC_PREPARATION_IN_PROGRESS_SOURCE_R3_PRESERVED_BEHAVIOR_NOT_RUN')
    rec['project_state_updates']['current_milestone']=rec['current_stage']
    rec['operational_control_20261008']['role_execution_claim']='03 exact NEW appturn observed inProgress/errornull; submitted/completed not observed;08 dependency BLOCKED'
    rec['operational_control_20261008']['dispatch_receipt']=row['dispatch_receipt']
    data=(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert len(data)<=1048576
    tmp=RECORD.with_name('record.daytime-delivery-pm.tmp');assert not tmp.exists()
    with tmp.open('xb') as file:file.write(data);file.flush();os.fsync(file.fileno())
    assert RECORD.read_bytes()==old;os.replace(tmp,RECORD);assert RECORD.read_bytes()==data
    print(json.dumps({'status':'PASS_SAVED_DISPATCH_METADATA_ONLY','backend':'IN_PROGRESS','turn':receipt['observed_turn']['id'],'review':'BLOCKED','actual_model':'unverified','behavior':'NOT_RUN'}))
if __name__=='__main__':main()
