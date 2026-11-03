"""PM saved-data source RFR / independent finite review start only."""
import hashlib,json,pathlib,os
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
P=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
assert pathlib.Path.cwd()==ROOT
raw=P.read_bytes();r=json.loads(raw)
assert r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']['status']=='IN_PROGRESS'
assert r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['status']=='BLOCKED'
assert r['pure_fake_trial_gate_20261009']['contract_review']=='ACCEPTED_CONTRACT_ONLY'
with (D/'record-before-trial-source-review.json').open('xb') as f:f.write(raw)
intake=json.loads((D/'trial-source-intake-receipt.json').read_bytes())
dispatch=json.loads((D/'trial-source-review-dispatch-receipt.json').read_bytes())
def pin(rel):
 b=(ROOT/rel).read_bytes();return {'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
prep=r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']
prep.update(status='READY_FOR_REVIEW',execution={'id':'01a11e2d-1398-7550-a3b0-32881bc3eeae','status':'completed','error':None,'startedAt':1791507633,'completedAt':1791510284,'durationMs':2651891},pm_intake=intake,owner_scope='READY_FOR_REVIEW_SOURCE_AND_COMMAND_ONLY; not execution activation',source_publication_integrity=intake['integrity'])
review=r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
review.update(status='IN_PROGRESS',dependency='Satisfied03formalRFR/PMf5b04e136metadata+known3/source16preservation/caps and existing08idle',delivery='SEND_SUCCEEDED_EXISTING08_NEW_TRIAL_SOURCE_EXACTCOMMAND_REVIEW',execution=dispatch['execution'],review_inputs=intake['index'],activation=pin('.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-pure-fake-source-command-20261009-01.md'),dispatch_receipt=pin('.orchestration/reports/PM-first-execution-route-20261009-01/trial-source-review-dispatch-receipt.json'))
r['pure_fake_trial_gate_20261009'].update(status='NEW_TRIAL_SOURCE_FORMAL_RFR_INDEPENDENT08_REVIEW_IN_PROGRESS',source_intake=intake,derivative_review='IN_PROGRESS')
r['first_execution_route_20261009']['status']='CONDITIONAL_TRIAL_SOURCE_AND_COMMAND_INDEPENDENT_REVIEW_IN_PROGRESS'
r['status']='NEW_TRIAL_SOURCE03_RFR_INDEPENDENT08_SOURCE_COMMAND_STARTED'
r['current_stage']='CONDITIONAL_TRIAL_NEW_SOURCE_COMMAND_INDEPENDENT_REVIEW_RUNTIME_CLOSED'
r['project_state_updates']['current_milestone']=r['current_stage'];r['project_state_updates']['active_roles']=['01','08'];r['project_state_updates']['waiting_roles']=['02','03','04','05','06','07','09']
r['external_user_fake_execution_gate']['required']='NEWsource/exactcommand independent08ACCEPTED+PMfinalexternaladoption then publish approvedconditionaluserone-shot; actualbehaviorreview AFTER firsttrial'
r['next']='Existing08 finite NEWsource/exactcommand verdict -> PMexactfinalsource/review pins adoption+bounded final activation record -> publish one conditionalusercommand -> useronce -> independentactualevidence; no repeatedapproval or source-clause reopening'
r['trial_source_review_20261009']={'status':'IN_PROGRESS','source_intake':intake,'dispatch':dispatch,'source_false_effective_external_true':'REQUIRES_INDEPENDENT_SOURCE_COMMAND_JUDGMENT','dynamic_integrity_argument':'MUST_COMPARE_WITH_LITERAL_PM_ADOPTED_SEAL','future_final_record':'NOT_CREATED','behavior':'NOT_RUN','current_command_activated':False,'actual_q0_authorized':False}
new=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(new)<=1048576 and P.read_bytes()==raw
tmp=D/'record-trial-source-review-next.json'
with tmp.open('xb') as f:f.write(new);f.flush();os.fsync(f.fileno())
os.replace(tmp,P);assert P.read_bytes()==new
print(json.dumps({'status':'PASS_SAVED_TRIAL_SOURCE_REVIEW_START_BOOKKEEPING_ONLY','03':'READY_FOR_REVIEW','08_source_command':'IN_PROGRESS','contract':'ACCEPTED_CONTRACT_ONLY','candidate_execution':'NOT_RUN','current_command_activated':False,'actual_q0_authorized':False}))
