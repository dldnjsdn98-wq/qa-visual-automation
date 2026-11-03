"""PM saved-data approval and finite task revision registration only."""
import copy,hashlib,json,pathlib,os
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
D=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
P=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
assert pathlib.Path.cwd()==ROOT
raw=P.read_bytes();r=json.loads(raw)
assert r['first_execution_route_20261009']['user_choice_received'] is False
assert r['external_user_fake_execution_gate']['user_run_authorized'] is False
with (D/'record-before-user-approval.json').open('xb') as f:f.write(raw)
def pin(rel):
 b=(ROOT/rel).read_bytes();return {'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
authority=json.loads((D/'user-conditional-trial-authority.json').read_bytes())
assert pin(authority['approved_packet']['path'])==authority['approved_packet']
rev='pure-fake-trial-admission-20261009-01'
oldarch=copy.deepcopy(r['tasks']['ARCH-DESKTOP-Q0-SPEC-001'])
oldreview=copy.deepcopy(r['tasks']['REVIEW-DESKTOP-Q0-SPEC-001'])
assert oldarch['status']==oldreview['status']=='DONE'
assert oldarch['review_result']==oldreview['review_result']=='ACCEPTED'
r['tasks']['ARCH-DESKTOP-Q0-SPEC-001']={'owner':'02','status':'READY','revision':rev,'goal':'Finite implementation-ready clause for approved conditional pure-fake one-shot admission exception','scope':'NEWshortcontract/ownpair; preserve old accepted management/realQ0/source files','dependency':'Satisfieddirecthumananswer call_5a71fd26285648709c4d6e277651f130 and pinned approved9344byte packet','completion':'READY_FOR_REVIEW exactclause/pins/finitejudgmenttable; no execution','verification':'Namedsourceplaintext/savedhash/size only; actualtestsNOT_RUN','difficulty':'highest','reason':'Startupidentity assurance relaxation/singletrial/prepost gate can falsely admit runtime','requested_model':'gpt-6.1-sol','requested_reasoning_effort':'xhigh','actual_model':'unverified','delivery':'NOT_SENT','execution':'NOT_STARTED','activation':pin('.orchestration/handoffs/ARCH-DESKTOP-Q0-SPEC-001-pure-fake-trial-20261009-01.md'),'review_result':None,'prior_accepted_management_revision':oldarch}
r['tasks']['REVIEW-DESKTOP-Q0-SPEC-001']={'owner':'08','status':'BLOCKED','revision':rev,'goal':'Independent finite NEW conditional trial clause review','scope':'New exception only; old management/architecture/source/inventory acceptance preserved','dependency':'02formalNEWclauseRFR plus PMexactpins and completionof ongoing08changedconsumerreview','completion':'ACCEPTED or finite CHANGES_REQUESTED contractonly; no runtime activation','verification':'Finite static contract/source gate coherence; behaviorNOT_RUN','difficulty':'high','reason':'No false VERIFIED/complete claims, realtransport escalation or circular pretrial success gate','requested_model':'gpt-6.1-sol','requested_reasoning_effort':'high','actual_model':'unverified','delivery':'NOT_SENT','execution':'NOT_STARTED','review_result':None,'prior_accepted_management_revision':oldreview}
route=r['first_execution_route_20261009']
route.update(status='DIRECT_HUMAN_CONDITIONAL_POLICY_APPROVED_NOT_ACTIVATED',user_choice_received=True,authority=pin('.orchestration/reports/PM-first-execution-route-20261009-01/user-conditional-trial-authority.json'),policy_preparation_authorized=True,user_conditional_one_shot_authorized=True,runtime_authorized=False,user_command_activated=False,actual_q0_authorized=False)
r['pure_fake_trial_gate_20261009']={'revision':rev,'status':'HUMAN_POLICY_APPROVED_CONTRACT_PREPARATION_READY','human_conditional_one_shot_authorized':True,'contract_review':'PENDING','derivative_review':'PENDING','pm_final_pins_adopted':False,'user_command_activated':False,'agent_execution_authorized':False,'actual_q0_authorized':False,'max_attempts':1,'retry_allowed':False,'no_repeat_human_approval_within_exact_scope':True}
r['status']='CONDITIONAL_TRIAL_POLICY_APPROVED_NEW02_READY_CONSUMER08_IN_PROGRESS'
r['current_revision']=rev;r['revision']=rev
r['current_stage']='APPROVED_CONDITIONAL_TRIAL_CONTRACT_PREPARATION_AND_CONSUMER_REVIEW_RUNTIME_CLOSED'
r['project_state_updates']['current_milestone']=r['current_stage']
r['next']='Existing02finiteNEWclause; ongoing08changedconsumerverdict; newclause08review/PMadoption -> existing03NEWderivative -> exactcommand08review/PMpins -> conditional userone-shot; no repeatedauthorization or firsttrial success prerequisite'
r['external_user_fake_execution_gate'].update(status='HUMAN_CONDITIONAL_NEW_TRIAL_APPROVED_PREACTIVATION_GATES_PENDING',user_run_authorized=False,conditional_user_one_shot_authorized=True,required='Newclauseindependentreview/PMadoption,NEWderivative/exactcommandindependentreview/PMpins then activate conditionalusertrial; actualbehaviorreview AFTER firsttrial',actual_q0_authorized=False)
new=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode()
assert len(new)<=1048576 and P.read_bytes()==raw
tmp=D/'record-approved-next.json'
with tmp.open('xb') as f:f.write(new);f.flush();os.fsync(f.fileno())
os.replace(tmp,P);assert P.read_bytes()==new
print(json.dumps({'status':'PASS_SAVED_CONDITIONAL_AUTHORITY_REGISTRATION_ONLY','architect':'READY','contractreview':'BLOCKED','consumerreview':r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['status'],'old_accepted_management_preserved':True,'conditional_user_trial_authorized':True,'current_command_activated':False,'actual_q0_authorized':False}))
