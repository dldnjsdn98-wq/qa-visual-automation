"""PM saved-data coordinator handoff bookkeeping; no candidate or notifications run."""
import hashlib,json,pathlib
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
assert pathlib.Path.cwd()==ROOT
r=json.loads((ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json').read_bytes())
d=json.loads((D/'user-action-ready-coordinator-dispatch-receipt.json').read_bytes())
assert d['delivery']=='SEND_SUCCEEDED' and d['tool_isError'] is False and d['user_notification']=='NOT_OBSERVED'
assert r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']['status']=='DONE'
assert r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['status']=='DONE'
assert r['pure_fake_trial_gate_20261009']['pm_final_pins_adopted'] is True
assert r['pure_fake_trial_gate_20261009']['user_command_activated'] is True
assert r['pure_fake_trial_gate_20261009']['user_command_delivered'] is False
assert r['external_user_fake_execution_gate']['actual_q0_authorized'] is False
assert not (ROOT/'.orchestration/reports/PM-pure-fake-trial-execution-20261009-01').exists()
for key in ['ready_doc','final_record']:
 row=d[key];b=(ROOT/row['path']).read_bytes()
 assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
final=json.loads((D/'trial-final-adoption-receipt.json').read_bytes());cmd=final['fixedLaunch']['command'].encode()
assert len(cmd)==d['exact_command_bytes'] and hashlib.sha256(cmd).hexdigest()==d['exact_command_sha256']
assert final['agentExecutionAuthorized'] is False and final['actualQ0Authorized'] is False
ops=[]
def op(keys,value):
 current=r
 for k in keys[:-1]:current=current[k]
 ops.append({'keys':keys,'expected':current.get(keys[-1]),'value':value})
op(['pure_fake_trial_gate_20261009','user_action_handoff'],d)
op(['pure_fake_trial_gate_20261009','user_command_delivery_status'],'COORDINATOR_HANDOFF_SENT_USER_NOTICE_NOT_OBSERVED')
op(['first_execution_route_20261009','user_action_handoff'],d)
op(['status'],'R2_FINAL_SOURCE_COMMAND_ADOPTED_COORDINATOR_USER_NOTICE_HANDOFF_SENT_EXECUTION_NOT_OBSERVED')
stage='CONDITIONAL_R2_USER_ONCE_READY_COORDINATOR_NOTICE_PENDING_BEHAVIOR_NOT_RUN'
op(['current_stage'],stage)
op(['project_state_updates','current_milestone'],stage)
op(['next'],'Coordinator posts exact final useronce notice once -> user ordinaryPowerShell exact command once -> PM saved receipt intake -> existing08 independent actual evidence; no duplicate notification/agent execution/retry/Phase3 acceptance')
out=D/'trial-user-action-handoff.patch.json'
with out.open('xb') as f:f.write((json.dumps({'operations':ops},ensure_ascii=False,separators=(',',':'))+'\n').encode())
print(json.dumps({'status':'PASS_SAVED_COORDINATOR_USER_ACTION_HANDOFF_PATCH_ONLY','delivery':'SEND_SUCCEEDED','user_notification':'NOT_OBSERVED','user_execution':'NOT_OBSERVED','candidate_execution':'NOT_RUN'}))
