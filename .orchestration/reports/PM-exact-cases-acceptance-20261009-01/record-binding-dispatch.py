"""PM delivery/actualstart and owner scoped attribution only."""
import json,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-exact-cases-acceptance-20261009-01'
def main():
    sys.path.insert(0,str(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'))
    from intake_wrapper import read,pin
    path=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json';raw=read(path);r=json.loads(raw)
    dispatch=json.loads(read(DIR/'binding-dispatch-receipt.json'));p=json.loads(dispatch['snapshot']['content'][0]['text'])['polls'][0]
    assert p['thread']['id']==dispatch['delivery']['threadId'] and p['latestTurn']['status']=='inProgress' and p['latestTurn']['error'] is None
    prep=r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001'];assert prep['status']=='READY' and prep['revision']=='management-static-case-binding-20261009-01'
    prep.update(status='IN_PROGRESS',delivery=dispatch['delivery']['status'],execution=p['latestTurn'],dispatch_receipt=pin(DIR/'binding-dispatch-receipt.json'),owner_start_progress=dispatch['owner_report'])
    r.update(status='STATIC_CASE_BINDING_NEW03_DISPATCHED_AND_STARTED',current_stage='STATIC_CASE_BINDING_NEW03_IN_PROGRESS_RUNTIME_CLOSED')
    r['project_state_updates']['current_milestone']=r['current_stage']
    r['static_case_binding_preparation_20261009'].update(status='IN_PROGRESS_SOURCE_PREPARATION_ONLY',delivery=prep['delivery'],execution=p['latestTurn'],dispatch_receipt=prep['dispatch_receipt'],owner_start_progress=dispatch['owner_report'])
    r['operational_control_20261008']['role_execution_claim']='Independentstatic828inventoryDONE/ACCEPTED preserved;new03finitecasebindingturn actualinProgress/errornull/authority+sourcereads;08BLOCKED;no newsubmission orruntime'
    assert read(path)==raw
    with path.open('wb') as f:f.write((json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n').encode())
    print(json.dumps(dict(status='PASS_BINDING_DELIVERY_ACTUALSTART_RECORDED',execution=p['latestTurn'],role08='BLOCKED',completion='NOT_OBSERVED',runtime_authorized=False)))
if __name__=='__main__':main()
