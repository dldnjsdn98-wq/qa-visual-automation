"""PM saved-data result intake and closed operational one-shot gate; no retry/reset."""
import json,pathlib,hashlib
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
assert pathlib.Path.cwd()==ROOT
r=json.loads((ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json').read_bytes())
receipt=json.loads((D/'reported-r2-failure-intake-receipt.json').read_bytes())
assert receipt['status']=='PASS_PM_SAVED_REPORTED_FAILURE_INTAKE_ONLY' and receipt['current_source_pin_drift']==[]
assert receipt['user_report']['direct_user_text_read'] is True
assert receipt['failure_cause']=='UNKNOWN' and receipt['child_start_calls'] is None and receipt['reservation_consumed']=='UNKNOWN'
assert r['pure_fake_trial_gate_20261009']['user_command_activated'] is True
assert r['pure_fake_trial_gate_20261009']['user_command_delivered'] is True
assert r['external_user_fake_execution_gate']['actual_q0_authorized'] is False
ops=[]
def op(keys,value):
 current=r
 for k in keys[:-1]:current=current[k]
 ops.append({'keys':keys,'expected':current.get(keys[-1]),'value':value})
for tid in ['PREP-DESKTOP-ISOLATION-CAPABILITY-001','REVIEW-DESKTOP-ISOLATION-PREPARATION-001']:
 task=r['tasks'][tid];assert task['status']=='DONE' and task['review_result']=='ACCEPTED'
 history={k:task[k] for k in ['revision','status','review_result','accepted_scope','pm_adoption','execution']}
 op(['tasks',tid,'last_accepted_r2_source_command'],history)
 op(['tasks',tid,'status'],'READY')
 op(['tasks',tid,'review_result'],None)
 op(['tasks',tid,'accepted_scope'],None)
 op(['tasks',tid,'revision'],'r2-reported-result-static-analysis-20261009-01')
 op(['tasks',tid,'new_revision_basis'],'New direct user rejection/incomplete output without receipt; READ_ONLY_RESULT_ANALYSIS, no implementation or complete source review reopening')
op(['tasks','PREP-DESKTOP-ISOLATION-CAPABILITY-001','owner_scope'],'READ_ONLY_STATIC_BRANCH_AND_HOST_CAPABILITY_HYPOTHESES_FOR_NEW_REPORTED_RESULT_ONLY')
op(['tasks','REVIEW-DESKTOP-ISOLATION-PREPARATION-001','owner_scope'],'INDEPENDENT_REPORTED_RESULT_OBSERVABILITY_AND_NO_RETRY_CONCLUSIONS_ONLY_NO_COMPLETE_SOURCE_REVIEW')
op(['tasks','PREP-DESKTOP-ISOLATION-CAPABILITY-001','dependency'],'Direct user report+PM exact saved167pins/result intake; existing03idle; no candidate/source changes authorized')
op(['tasks','REVIEW-DESKTOP-ISOLATION-PREPARATION-001','dependency'],'Direct user report+PM exact saved167pins/result intake; existing08idle; independent result/limits review only')
op(['pure_fake_trial_gate_20261009','status'],'USER_REPORTED_REJECTED_OR_INCOMPLETE_NO_RECEIPT_CAUSE_UNKNOWN_OPERATIONAL_GATE_CLOSED')
op(['pure_fake_trial_gate_20261009','user_command_activated'],False)
op(['pure_fake_trial_gate_20261009','attempts_observed'],None)
op(['pure_fake_trial_gate_20261009','reported_wrapper_outcomes'],1)
op(['pure_fake_trial_gate_20261009','reservation_consumed'],'UNKNOWN')
op(['pure_fake_trial_gate_20261009','grant_disposition'],'REPORTED_ATTEMPT_CLOSED_NO_RETRY_NO_RESET')
op(['pure_fake_trial_gate_20261009','reported_failure_intake'],receipt)
op(['trial_source_review_20261009','r2_review','current_command_activated'],False)
op(['first_execution_route_20261009','status'],'REPORTED_R2_REJECTION_INCOMPLETE_RESULT_RECEIVED_CAUSE_UNKNOWN_NO_RETRY')
op(['first_execution_route_20261009','user_command_activated'],False)
op(['first_execution_route_20261009','user_execution_authorized'],False)
op(['first_execution_route_20261009','reported_failure_intake'],receipt)
op(['external_user_fake_execution_gate','status'],'REPORTED_R2_OUTCOME_CLOSED_NO_RETRY_RESERVATION_START_UNKNOWN')
op(['external_user_fake_execution_gate','user_run_authorized'],False)
op(['external_user_fake_execution_gate','source_gate'],'R2_SOURCE_COMMAND_INDEPENDENT_ACCEPTED_AND_PM_FINAL_SEALS_PRESERVED; actual user result REJECTED_OR_INCOMPLETE without receipt; no additional execution')
op(['external_user_fake_execution_gate','wrapper_preparation'],'Accepted r2 immutable source/final record retained as history; operational one-shot closed after reported outcome; no repeat/freshness inference')
op(['external_user_fake_execution_gate','required'],'Saved-data reported-result/static cause analysis and independent limits review only; cause/start/reservation UNKNOWN; no candidate/runtime/probe/repair/newgrant/reset/retry')
op(['status'],'USER_R2_GENERIC_REJECTION_RECEIVED_NO_RECEIPT_STATIC_ANALYSIS_READY_NO_RETRY')
stage='REPORTED_R2_OUTCOME_NO_RECEIPT_CAUSE_UNKNOWN_STATIC_ANALYSIS_READY_NO_RETRY'
op(['current_stage'],stage)
op(['project_state_updates','current_milestone'],stage)
op(['project_state_updates','active_roles'],['01'])
op(['project_state_updates','waiting_roles'],['02','03','04','05','06','07','08','09'])
op(['next'],'Existing03 read-only static branch/host capability hypotheses and existing08 independent result observability/noRetry review -> PM exact intake; cause remains UNKNOWN unless evidence supports; no full source review/candidate/probe/newgrant/reset')
out=D/'trial-reported-failure-intake.patch.json'
with out.open('xb') as f:f.write((json.dumps({'operations':ops},ensure_ascii=False,separators=(',',':'))+'\n').encode())
print(json.dumps({'status':'PASS_SAVED_REPORTED_OUTCOME_CLOSED_GATE_PATCH_PREPARATION_ONLY','reported_wrapper_outcomes':1,'start_calls':'UNKNOWN','reservation_consumed':'UNKNOWN','cause':'UNKNOWN','retry_allowed':False,'previous_source_acceptance':'PRESERVED','03':'READY_STATIC_ANALYSIS_ONLY','08':'READY_INDEPENDENT_RESULT_REVIEW_ONLY'}))
