"""PM saved-data submission intake/ready transition only."""
import copy,json,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-exact-cases-intake-20261009-01'
def main():
    sys.path.insert(0,str(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'))
    from intake_wrapper import read,pin
    path=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
    raw=read(path);r=json.loads(raw);receipt=json.loads(read(DIR/'intake-receipt.json'))
    assert receipt['status']=='PASS_PM_EXACT_SAVED_INVENTORY_INTAKE_ONLY'
    prep=r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001'];review=r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
    assert prep['status']=='IN_PROGRESS' and review['status']=='BLOCKED'
    with (DIR/'record-before-intake-ready.json').open('xb') as f:f.write(raw)
    for p in receipt['publications']:pin(ROOT/p['path'],p)
    activation=pin(ROOT/'.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-exact-cases-20261009-01.md')
    for folder in ('reports','handoffs'):assert not (ROOT/'.orchestration'/folder/'REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-exact-cases-20261009-01.md').exists()
    prep.update(status='READY_FOR_REVIEW',execution=dict(id='01a11dcc-20b0-77b0-8c1b-3615ffb68ffe',status='completed',error=None,startedAt=1791501279,completedAt=1791502203,durationMs=924536),publication=receipt['publications'],pm_intake=receipt,owner_source_status='COMPLETE_SOURCE_DERIVED_EXPECTATION_PENDING_INDEPENDENT08')
    if 'scope_addendum' in prep:prep['scope_addendum']['owner_adoption']='Owner formal report confirms literal11/12 used; incidentalunused13 display recorded'
    review.update(status='READY',dependency='Satisfied formal immutable03 sidecar RFR/fullownerpairread/PM764299 exact5pub13source12context30paths+saved828ids/08inactive/NEWpairabsent',activation=activation['path'],activation_bytes=activation['bytes'],activation_sha256=activation['sha256'],review_inputs=receipt['index'],delivery='NOT_SENT',execution='NOT_STARTED')
    r.update(status='EXACT_CASE_INVENTORY_INTAKEN_INDEPENDENT08_READY',current_stage='EXACT_CASE_INVENTORY_NEW_INDEPENDENT08_READY_BEHAVIOR_NOT_RUN',next='Existing08 new inventory/source-derivation-only review -> PM exactfinalpair intake;runtime/userchoice/behavior remain closed',pm_report='.orchestration/reports/PM-exact-cases-intake-20261009-01/README.md')
    r['project_state_updates'].update(current_milestone=r['current_stage'],active_roles=['01','08'],waiting_roles=['02','03','04','05','06','07','09'])
    r['static_case_readiness_20261009'].update(status='OWNER_RFR_PM_INTAKEN_PENDING_NEW_INDEPENDENT08',owner_execution=prep['execution'],pm_intake=receipt,review_activation=activation)
    r['next_source_review']=dict(task_id='REVIEW-DESKTOP-ISOLATION-PREPARATION-001',owner='08',revision=prep['revision'],status='READY',activation=activation,review_inputs=receipt['index'],requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',delivery='NOT_SENT',scope='NEW_EXPECTED_CASE_INVENTORY_ONLY_NOT_REOPENED_WRAPPER_SOURCE')
    r['operational_control_20261008']['role_execution_claim']='03finitecaseinventory completed/errornull/idle and PMexactsource13/context12/new5intake;08NEWinventoryREADY;immutablewrapperR3accepted unchanged;behaviorNOT_RUN'
    r['coordination_notice']='New828expectedcase sidecar source/list integrity intaken;independent08newreview ready, not exactset acceptance or runtime'
    assert read(path)==raw
    with path.open('wb') as f:f.write((json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n').encode())
    print(json.dumps(dict(status='PASS_OWNER_RFR_REVIEW_READY',activation=activation,behavior='NOT_RUN',runtime_authorized=False)))
if __name__=='__main__':main()
