"""PM shared-state adoption of independently intaken local R3 source review only."""
import copy, hashlib, json, sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-wrapper-r3-acceptance-20261009-01'
RECORD=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
def main():
    assert Path.cwd()==ROOT
    sys.path.insert(0,str(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'))
    from intake_wrapper import read, pin
    receipt_path=DIR/'intake-receipt.json'
    pin(receipt_path,dict(bytes=1567,sha256='03645ae421fdcb746e50a41017c89b500440e0660a942df0abdc75787636f675'))
    intake=json.loads(read(receipt_path))
    for key in ('report','handoff','index'):pin(ROOT/intake[key]['path'],intake[key])
    raw=read(RECORD);record=json.loads(raw)
    assert record['status']=='R3_FINAL_SOURCE_INTAKEN_NEW_ONLY002_INDEPENDENT_REVIEW_DISPATCHED_AND_STARTED'
    assert intake['review_result']=='ACCEPTED' and intake['behavior']=='NOT_RUN' and intake['runtime_authorized'] is False
    with (DIR/'record-before-adoption.json').open('xb') as f:f.write(raw)
    record['history']['wrapper_r3_before_source_adoption_20261009']=copy.deepcopy({k:record[k] for k in ('status','current_stage','next','next_source_review','project_state_updates','external_user_fake_execution_gate')})
    record['history']['wrapper_r3_task_rows_before_source_adoption_20261009']=copy.deepcopy({k:record['tasks'][k] for k in ('PREP-DESKTOP-ISOLATION-CAPABILITY-001','REVIEW-DESKTOP-ISOLATION-PREPARATION-001')})
    execution=dict(id='01a11c38-3f34-7db2-befc-bfeb2f49f2d9',status='completed',error=None,startedAt=1791474810,completedAt=1791475743,durationMs=932532)
    record['status']='WRAPPER_R3_ACCEPTED_STATIC_SOURCE_ONLY_WITH_BEHAVIOR_NOT_RUN'
    record['current_stage']='WRAPPER_R3_STATIC_SOURCE_ACCEPTED_READINESS_PENDING_BEHAVIOR_NOT_RUN'
    record['next']='Assess genuinely new static exact-case readiness; runtime identity/userchoice/behavior remain closed; no repeated source review'
    record['coordination_notice']='Independent08 R3localfinal completed; PM0bc053 exact pair/119bindings intake adopted;001 preserved/002 CLOSED_SOURCE_ONLY;behavior0/runtimeNO_GO'
    record['pm_report']='.orchestration/reports/PM-wrapper-r3-acceptance-20261009-01/README.md'
    record['project_state_updates'].update(current_milestone=record['current_stage'],active_roles=['01'],waiting_roles=['02','03','04','05','06','07','08','09'])
    prep=record['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']
    prep.update(status='DONE',review_result='ACCEPTED',accepted_scope='IMMUTABLE_WRAPPER_R3_STATIC_SOURCE_ONLY_WITH_BEHAVIOR_NOT_RUN',owner_source_status='INDEPENDENTLY_ACCEPTED_STATIC_SOURCE_ONLY',implementation_progress='FormalR3source independently accepted/PMadopted; no behavior or runtime acceptance')
    prep['required_findings']=copy.deepcopy(intake['findings'])
    prep['independent_review_adoption']=copy.deepcopy(intake)
    review=record['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
    review.update(status='DONE',review_result='ACCEPTED',last_completed_revision=intake['revision'],last_completed_review_result='ACCEPTED',execution=execution,findings=copy.deepcopy(intake['findings']),publication={k:intake[k] for k in ('report','handoff')},accepted_scope=intake['accepted_scope'],pm_intake=copy.deepcopy(intake))
    record['next_source_review'].update(status='DONE',execution=execution,review_result='ACCEPTED',accepted_scope=intake['accepted_scope'])
    record['external_user_fake_execution_gate']['source_gate']='OriginalimplementationR3 and immutablewrapperR3 accepted STATIC_SOURCE_ONLY;001/002 CLOSED_SOURCE_ONLY;runtime/exactcase/userchoice/behavior gates unchanged'
    record['operational_control_20261008']['role_execution_claim']='03R3/08R3 completed/errornull/idle;PMexactlocalfinalpair+119sourcebindings adopted STATIC_SOURCE_ONLY;no behavior/runtime acceptance'
    record['operational_control_20261008']['wrapper_r3_review_adoption']=copy.deepcopy(intake)
    record['operational_control_20261008']['wrapper_r3_review_adoption']['completed_reviewer_turn']=execution
    record['operational_control_20261008']['wrapper_r3_review_adoption']['receipt']='.orchestration/reports/PM-wrapper-r3-acceptance-20261009-01/intake-receipt.json'
    record['pm_checks']['wrapper_r3_final_review_intake']=dict(command='0bc053',exit=0,scope='Saveddata only',source_paths=119,review_pair_bytes=29074,behavior='NOT_RUN')
    assert record['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN'
    assert record['external_user_fake_execution_gate']['user_run_authorized'] is False
    data=(json.dumps(record,separators=(',',':'),ensure_ascii=False)+'\n').encode('utf-8')
    assert read(RECORD)==raw
    with RECORD.open('wb') as f:f.write(data)
    print(json.dumps(dict(status='PASS_RECORD_SOURCE_ADOPTION_ONLY',record_bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),runtime_authorized=False)))
if __name__=='__main__':main()
