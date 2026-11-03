"""PM new inventory reviewer delivery/start, not verdict/adoption."""
import json,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-exact-cases-intake-20261009-01'
def main():
    sys.path.insert(0,str(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'))
    from intake_wrapper import read,pin
    path=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
    raw=read(path);r=json.loads(raw);dispatch=json.loads(read(DIR/'review-dispatch-receipt.json'))
    snap=json.loads(dispatch['snapshot']['content'][0]['text']);p=snap['polls'][0]
    assert p['thread']['id']==dispatch['delivery']['threadId'] and p['latestTurn']['status']=='inProgress' and p['latestTurn']['error'] is None
    review=r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001'];assert review['status']=='READY'
    review.update(status='IN_PROGRESS',delivery=dispatch['delivery']['status'],execution=p['latestTurn'],dispatch_receipt=pin(DIR/'review-dispatch-receipt.json'))
    r['next_source_review'].update(status='IN_PROGRESS',delivery=review['delivery'],execution=p['latestTurn'],dispatch_receipt=review['dispatch_receipt'])
    r.update(status='EXACT_CASE_INVENTORY_NEW_INDEPENDENT08_DISPATCHED_AND_STARTED',current_stage='EXACT_CASE_INVENTORY_NEW_INDEPENDENT08_IN_PROGRESS_BEHAVIOR_NOT_RUN')
    r['project_state_updates']['current_milestone']=r['current_stage']
    r['static_case_readiness_20261009'].update(status='NEW_INDEPENDENT08_IN_PROGRESS_NO_VERDICT_YET',review_execution=p['latestTurn'],review_dispatch=review['dispatch_receipt'],review_cursor=p['cursor'])
    r['operational_control_20261008']['role_execution_claim']='03inventoryRFR/completed;PMexact30pathdataintake;08NEWfiniteinventoryturninProgress/errornull/localpaironly;no verdict yet/immutablewrapperaccepted/behaviorNOT_RUN'
    r['coordination_notice']='Independent08 new finite828expectedcase inventory review delivered/actualstart observed; source closures retained;runtime/usercommand closed'
    assert read(path)==raw
    with path.open('wb') as f:f.write((json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n').encode())
    print(json.dumps(dict(status='PASS_REVIEW_DELIVERY_AND_START_SEPARATE',review_turn=p['latestTurn'],independent_verdict='NOT_OBSERVED',actual_model='unverified',runtime_authorized=False)))
if __name__=='__main__':main()
