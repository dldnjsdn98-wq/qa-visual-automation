"""PM saved-data observed user-notice bookkeeping. No candidate or notification execution."""
import json,pathlib
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
assert pathlib.Path.cwd()==ROOT
r=json.loads((ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json').read_bytes())
n=json.loads((D/'coordinator-user-notice-posted-receipt.json').read_bytes())
assert n['user_notice_posted'] is True and n['execution']['status']=='completed' and n['execution']['error'] is None
assert n['final_notice_command_matches_adopted_text'] is True
assert r['pure_fake_trial_gate_20261009']['user_command_delivered'] is False
assert r['pure_fake_trial_gate_20261009']['pm_final_pins_adopted'] is True
assert r['external_user_fake_execution_gate']['actual_q0_authorized'] is False
ops=[]
def op(keys,value):
 current=r
 for k in keys[:-1]:current=current[k]
 ops.append({'keys':keys,'expected':current.get(keys[-1]),'value':value})
op(['pure_fake_trial_gate_20261009','user_command_delivered'],True)
op(['pure_fake_trial_gate_20261009','user_command_delivery_status'],'COORDINATOR_FINAL_NOTICE_POSTED_ONCE_USER_EXECUTION_NOT_OBSERVED')
op(['pure_fake_trial_gate_20261009','user_notice_posted'],n)
op(['first_execution_route_20261009','user_notice_posted'],n)
op(['status'],'R2_EXACT_USER_ONCE_NOTICE_POSTED_AWAITING_RESULT_ACTUAL_BEHAVIOR_UNVERIFIED')
stage='CONDITIONAL_R2_USER_ONCE_NOTICE_POSTED_AWAITING_RESULT_BEHAVIOR_NOT_RUN'
op(['current_stage'],stage)
op(['project_state_updates','current_milestone'],stage)
op(['next'],'Await user one-shot result without duplicate notice -> PM saved receipt intake -> existing08 independent actual evidence; absent/partial result UNKNOWN and noRetry; no agent candidate execution/Phase3 acceptance')
out=D/'trial-user-notice-posted.patch.json'
with out.open('xb') as f:f.write((json.dumps({'operations':ops},ensure_ascii=False,separators=(',',':'))+'\n').encode())
print(json.dumps({'status':'PASS_SAVED_USER_NOTICE_POSTED_PATCH_ONLY','user_notice_posted':True,'user_execution':'NOT_OBSERVED','candidate_execution_by_PM':'NOT_RUN','evidence_directory_exists':(ROOT/'.orchestration/reports/PM-pure-fake-trial-execution-20261009-01').exists()}))
