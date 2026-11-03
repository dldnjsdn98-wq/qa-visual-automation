"""PM resumed review delivery/actualstart and unrelated scan denial bookkeeping."""
import json,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-exact-cases-review-resume-20261009-01'
def main():
    sys.path.insert(0,str(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'))
    from intake_wrapper import read,pin
    path=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json';raw=read(path);r=json.loads(raw)
    dispatch=json.loads(read(DIR/'dispatch-receipt.json'));p=json.loads(dispatch['snapshot']['content'][0]['text'])['polls'][0]
    assert p['thread']['id']==dispatch['delivery']['threadId'] and p['latestTurn']['status']=='inProgress' and p['latestTurn']['error'] is None
    review=r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001'];assert review['status']=='READY'
    review.update(status='IN_PROGRESS',execution=p['latestTurn'],delivery=dispatch['delivery']['status'],dispatch_receipt=pin(DIR/'dispatch-receipt.json'),runtime_turn_result='New resumed inventorywork observed;localfinalpair/verdict pending')
    r['next_source_review'].update(status='IN_PROGRESS',execution=p['latestTurn'],delivery=review['delivery'],dispatch_receipt=review['dispatch_receipt'])
    r.update(status='EXACT_CASE_SAME_UNFINISHED_REVIEW_RESUMED_AND_STARTED',current_stage='EXACT_CASE_SAME_UNFINISHED_REVIEW_IN_PROGRESS_BEHAVIOR_NOT_RUN')
    r['project_state_updates']['current_milestone']=r['current_stage']
    ready=r['static_case_readiness_20261009']['review_resume'];ready.update(status='RESUMED_IN_PROGRESS',delivery=review['delivery'],execution=p['latestTurn'],cursor=p['cursor'],dispatch_receipt=review['dispatch_receipt'],unrelated_scan_denial='Actual os error5 on unrelated prior tmp dirs during unnecessary broad rg; namedauthorizedPMread succeeded; no retry/ACL/permission/model escalation')
    r['static_case_readiness_20261009'].update(status='SAME_UNFINISHED_INVENTORY_REVIEW_RESUMED_NO_VERDICT',review_execution=p['latestTurn'])
    r['operational_control_20261008']['role_execution_claim']='03RFR;08sameunfinishedinventory newturn actualinProgress/errornull and namedreadexit0;no auditrepeat/localpairverdictpending;unrelatedscan denial not modelfailure'
    assert read(path)==raw
    with path.open('wb') as f:f.write((json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n').encode())
    print(json.dumps(dict(status='PASS_RESUME_DELIVERY_AND_START_ONLY',execution=p['latestTurn'],review_result=None,runtime_authorized=False,actual_model='unverified')))
if __name__=='__main__':main()
