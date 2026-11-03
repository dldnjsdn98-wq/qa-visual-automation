"""PM immutable saved-input check and same unfinished inventory review ready."""
import copy,json,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-exact-cases-review-resume-20261009-01'
def main():
    assert Path.cwd()==ROOT
    sys.path.insert(0,str(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'))
    from intake_wrapper import read,pin
    indexpin=pin(ROOT/'.orchestration/reports/PM-exact-cases-intake-20261009-01/review-inputs.json',dict(bytes=8272,sha256='3bee88706bf132a178ac793ac6090f82494bc9d38a4db839f124d88ae4ebc8a0'))
    index=json.loads(read(ROOT/indexpin['path']));assert len(index['inputs'])==30
    for row in index['inputs']:pin(ROOT/row['path'],row)
    assert sum(row['bytes'] for row in index['inputs'])==2173175
    activation=pin(ROOT/'.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-exact-cases-20261009-01.md',dict(bytes=7563,sha256='9f70fc12d5717e7e9268c96e005c6e2bafacc63ac7a14b85641534a82dc37baa'))
    for folder in ('reports','handoffs'):assert not (ROOT/'.orchestration'/folder/'REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-exact-cases-20261009-01.md').exists()
    path=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
    raw=read(path);r=json.loads(raw);review=r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
    assert review['status']=='IN_PROGRESS' and review['revision']=='management-exact-case-readiness-20261009-01' and review['review_result'] is None
    with (DIR/'record-before-resume.json').open('xb') as f:f.write(raw)
    previous=dict(id='01a11ddd-8987-7112-a12a-ed66b30917c8',status='completed',error=None,startedAt=1791502420,completedAt=1791502761,durationMs=341059)
    audit=dict(previous_turn=previous,scope='HISTORICAL_SEND_AUDIT_FINAL_NOT_INVENTORY_VERDICT',final_pair_absent=True,review_result=None,no_audit_repeat=True,partial_registration_reads='Initialactivation/ownerpair/inventorysummary/registration-site text/validation108-270 observed; not completed independentinventory review')
    r['history']['exact_case_review_first_turn_20261009']=dict(row_before_correction=copy.deepcopy(review),observed_result=audit)
    review.update(status='READY',execution=previous,delivery='RESUME_NOT_SENT',runtime_turn_result='Historicalsend audit completed, inventorylocalpair/independentverdict missing',dependency='Same immutableactivation/frozen30pins rechecked;08 completedidle;latest readablehuman coordination authorization preserved/no newer pause observed;remaining exactcase inventory only')
    r.update(status='EXACT_CASE_INDEPENDENT08_UNFINISHED_REVIEW_RESUME_READY',current_stage='EXACT_CASE_INDEPENDENT08_RESUME_READY_NO_VERDICT_BEHAVIOR_NOT_RUN',next='Resume same unfinished08inventory review; reuse prior partial reads; no historicalsend audit/call repeat; localNEWpair->PMexactintake',pm_report='.orchestration/reports/PM-exact-cases-review-resume-20261009-01/README.md')
    r['project_state_updates']['current_milestone']=r['current_stage']
    r['next_source_review'].update(status='READY',delivery='RESUME_NOT_SENT',execution=previous,result='UNFINISHED_INVENTORY_REVIEW_NO_VERDICT')
    ready=dict(status='READY_TO_RESUME_SAME_UNFINISHED_REVIEW',previous=audit,activation=activation,review_inputs=indexpin,source_pins_unchanged=30,source_bytes=2173175,human_authority_check='PM directly read exact08session usermessage3697/2026-09-28T12:35:58.528Z approvedcoordination;latesttools returned no newer human pause/stop; original localpair restriction retained',authority_read_receipts=['ea35a9/exit0','0b8104/exit0'],first_read_filters='857263 included supportnotifications and2542e2 eventfilter foundnohuman; correctedresponse_item human extractionea35a9, no audit reproduction/config read',requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',delivery='NOT_SENT',runtime_authorized=False)
    r['static_case_readiness_20261009'].update(status='INDEPENDENT_INVENTORY_REVIEW_UNFINISHED_RESUME_READY',review_execution=previous,review_resume=ready)
    r['static_case_readiness_20261009']['execution']=r['static_case_readiness_20261009']['owner_execution']
    r['operational_control_20261008']['role_execution_claim']='03inventoryRFR completed;08firstturncompleted historicalaudit only/localpairabsent; sameunfinishedinventoryreviewREADY;no acceptance;behaviorNOT_RUN'
    r['coordination_notice']='Independentinventory remains unfinished despite appturncompleted;no sourceverdict;immutable30pins preserved/safeidleexisting08resume ready'
    assert read(path)==raw
    with path.open('wb') as f:f.write((json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n').encode())
    with (DIR/'readiness-receipt.json').open('xb') as f:f.write((json.dumps(ready,separators=(',',':'))+'\n').encode())
    print(json.dumps(ready,separators=(',',':')))
if __name__=='__main__':main()
