"""PM saved bookkeeping only, no target code or runtime discovery."""
import hashlib,json,pathlib,os
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
D=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
P=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
assert pathlib.Path.cwd()==ROOT
raw=P.read_bytes();r=json.loads(raw)
assert r['current_revision']=='management-static-case-binding-20261009-01'
assert r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']['status']=='IN_PROGRESS'
assert r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['status']=='BLOCKED'
assert r['external_user_fake_execution_gate']['user_run_authorized'] is False
assert r['external_user_fake_execution_gate']['actual_q0_authorized'] is False
assert r['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN'
with (D/'record-before.json').open('xb') as f:f.write(raw)
def pin(rel):
 b=(ROOT/rel).read_bytes();return {'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
intake=json.loads((D/'intake-receipt.json').read_bytes())
dispatch=json.loads((D/'dispatch-receipt.json').read_bytes())
r['status']='STATIC_CASE_BINDING_SUBMITTED_REVIEW_STARTED_FIRST_TRIAL_POLICY_PENDING'
r['current_stage']='CHANGED_CONSUMER_REVIEW_IN_PROGRESS_FIRST_TRIAL_DECISION_PENDING_RUNTIME_CLOSED'
r['current_stage_date_kst']='2026-10-09'
r['pm_report']='.orchestration/reports/PM-first-execution-route-20261009-01/README.md'
r['next']='Existing08 finite changed-consumer source verdict; direct user choice on NEW conditional pure-fake one-shot runtime-admission exception; no execution until separately reviewed derivative/pins/command and explicit choice'
prep=r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']
prep['status']='READY_FOR_REVIEW'
prep['execution']={'id':'01a11df9-6892-7023-8916-9d97e34729db','status':'completed','error':None,'startedAt':1791504246,'completedAt':1791505524,'durationMs':1277730}
prep['pm_intake']=intake
review=r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
review['status']='IN_PROGRESS';review['delivery']='SEND_SUCCEEDED_EXISTING08_FINITE_CHANGED_CONSUMER_REVIEW'
review['dependency']='Satisfied03formalRFR/PMac68ad121pins/16source+accepted828preservation and existing08idle before dispatch'
review['execution']=dispatch['execution']
review['activation']=pin('.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-case-binding-20261009-01.md')
review['dispatch_receipt']=pin('.orchestration/reports/PM-first-execution-route-20261009-01/dispatch-receipt.json')
review['review_inputs']=intake['index']
r['static_case_binding_preparation_20261009'].update(status='FORMAL_SOURCE_RFR_PM_INTAKEN_INDEPENDENT_REVIEW_STARTED',execution=prep['execution'],pm_intake=intake,review_dispatch=dispatch)
r['first_execution_route_20261009']={'status':'PREPARED_USER_POLICY_CHOICE_PENDING','packet':pin('.orchestration/handoffs/PM-first-execution-route-20261009-01.md'),'observations':['HistoricalPythonlaunch395970exit1causeUNKNOWN','20261009venvlauncher/config/baseexecutableexistenceonly','CurrentruntimeclosureUNVERIFIEDfalseEmptyPins','UsercommandfalseSTATIC_PREPARATION_ONLY','BotholdquerygrantsCONSUMED'],'os_or_app_settings_change_required':'NOT_ESTABLISHED_NO_CHANGE_RECOMMENDED','settings_written':False,'proposed_exception':'NEW conditional ordinary-PowerShell project-venv pure-fake one-shot; partial startup identity pins plus honest UNKNOWN transitive loader/controller identity; independently reviewed derivative/command before execution; no repeated runs','user_choice_received':False,'runtime_authorized':False,'not_old_management_waiver':True,'technical_vs_policy_distinction':True,'behavior_before_first_trial_not_prerequisite':True,'actual_q0_authorized':False}
r['external_user_fake_execution_gate']['source_gate']='Previouslyacceptedsource/privacy/inventory retained; NEWconsumerbinding sourceRFR under independent08review; runtime/fullclosure/userchoice remainclosed'
r['external_user_fake_execution_gate']['exact_case_expectation']='Accepted828static sidecar and submittedderivativeconsumers; actualruntimecaseIDs[]/registrationNOT_RUN'
r['project_state_updates']['current_milestone']=r['current_stage']
r['project_state_updates']['active_roles']=['01','08']
r['project_state_updates']['waiting_roles']=['02','03','04','05','06','07','09']
new=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode()
assert len(new)<=1048576 and P.read_bytes()==raw
temp=D/'record-next.json'
with temp.open('xb') as f:f.write(new);f.flush();os.fsync(f.fileno())
os.replace(temp,P)
assert P.read_bytes()==new
print(json.dumps({'status':'PASS_SAVED_RECORD_UPDATE_ONLY','owner03':'READY_FOR_REVIEW','owner08':'IN_PROGRESS','first_trial_decision':'PENDING','runtime_authorized':False,'preserved':r['preserved']}))
