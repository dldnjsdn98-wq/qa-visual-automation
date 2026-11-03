"""PM saved dispatch/start observation; no owner source execution."""
import json,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-wrapper-r3-acceptance-20261009-01'
def main():
    sys.path.insert(0,str(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'))
    from intake_wrapper import read,pin
    path=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
    raw=read(path);r=json.loads(raw);receipt=json.loads(read(DIR/'case-dispatch-receipt.json'))
    snap=json.loads(receipt['snapshot']['content'][0]['text']);p=snap['polls'][0]
    assert p['thread']['id']==receipt['delivery']['threadId'] and p['latestTurn']['status']=='inProgress' and p['latestTurn']['error'] is None
    assert r['status']=='EXACT_CASE_STATIC_READINESS_PREP_READY'
    row=r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']
    row.update(status='IN_PROGRESS',delivery='SEND_SUCCEEDED_EXISTING03_FINITE_CASE_SIDECAR',execution=p['latestTurn'],dispatch_receipt='.orchestration/reports/PM-wrapper-r3-acceptance-20261009-01/case-dispatch-receipt.json')
    r.update(status='EXACT_CASE_STATIC_READINESS_PREP_DISPATCHED_AND_STARTED',current_stage='EXACT_CASE_STATIC_READINESS_PREP_IN_PROGRESS_BEHAVIOR_NOT_RUN')
    r['project_state_updates']['current_milestone']=r['current_stage']
    r['static_case_readiness_20261009'].update(status='IN_PROGRESS_OWNER_ONLY',delivery=row['delivery'],execution=p['latestTurn'],dispatch_receipt=pin(DIR/'case-dispatch-receipt.json'),cursor=p['cursor'])
    r['operational_control_20261008']['role_execution_claim']='AcceptedwrapperR3 source unchanged;newfinite03exactcase sidecar actualstart/errornull;08BLOCKED;behaviorNOT_RUN'
    assert read(path)==raw
    with path.open('wb') as f:f.write((json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n').encode())
    print(json.dumps(dict(status='PASS_DELIVERY_AND_START_RECORDED_SEPARATELY',turn=p['latestTurn'],completion='NOT_OBSERVED',actual_model='unverified')))
if __name__=='__main__':main()
