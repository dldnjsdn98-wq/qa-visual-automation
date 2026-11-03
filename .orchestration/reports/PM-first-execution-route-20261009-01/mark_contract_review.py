"""Saved-data finite contract RFR / independent review start bookkeeping."""
import json,pathlib,os
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
P=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
assert pathlib.Path.cwd()==ROOT
raw=P.read_bytes();r=json.loads(raw)
assert r['tasks']['ARCH-DESKTOP-Q0-SPEC-001']['status']=='IN_PROGRESS'
assert r['tasks']['REVIEW-DESKTOP-Q0-SPEC-001']['status']=='BLOCKED'
with (D/'record-before-contract-review.json').open('xb') as f:f.write(raw)
intake=json.loads((D/'contract-intake-receipt.json').read_bytes())
dispatch=json.loads((D/'contract-review-dispatch-receipt.json').read_bytes())
arch=r['tasks']['ARCH-DESKTOP-Q0-SPEC-001']
arch.update(status='READY_FOR_REVIEW',execution={'id':'01a11e19-534a-7650-b431-a00cc99b59f4','status':'completed','error':None,'startedAt':1791506338,'completedAt':1791507007,'durationMs':668522},pm_intake=intake,publication=intake['new_publications'],whole_pair_and_clause_read='e60257/exit0_complete;44f662exactfinalpins unchanged')
review=r['tasks']['REVIEW-DESKTOP-Q0-SPEC-001']
review.update(status='IN_PROGRESS',dependency='Satisfied02formalRFR/PM44f662exact15pins/previousconsumerreviewDONE/08idle',delivery='SEND_SUCCEEDED_EXISTING08_NEW_FINITE_TRIAL_CLAUSE_REVIEW',execution=dispatch['execution'],activation='.orchestration/handoffs/REVIEW-DESKTOP-Q0-SPEC-001-pure-fake-trial-20261009-01.md',review_inputs=intake['index'],dispatch_receipt='.orchestration/reports/PM-first-execution-route-20261009-01/contract-review-dispatch-receipt.json')
r['pure_fake_trial_gate_20261009']['status']='CLAUSE_FORMAL_RFR_INDEPENDENT08_REVIEW_IN_PROGRESS'
r['status']='NEW_TRIAL_CLAUSE02_RFR_INDEPENDENT08_STARTED'
r['current_stage']='APPROVED_CONDITIONAL_TRIAL_CLAUSE_INDEPENDENT_REVIEW_IN_PROGRESS_RUNTIME_CLOSED'
r['project_state_updates']['current_milestone']=r['current_stage']
r['project_state_updates']['active_roles']=['01','08']
r['project_state_updates']['waiting_roles']=['02','03','04','05','06','07','09']
r['next']='Existing08 NEWfiniteclauseverdict/PMadoption -> existing03NEWderivative -> exactcommand08review/PMpins -> conditional userone-shot; norepeathumanapproval/firsttrialsuccessgate'
new=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode()
assert len(new)<=1048576 and P.read_bytes()==raw
tmp=D/'record-contract-review-next.json'
with tmp.open('xb') as f:f.write(new);f.flush();os.fsync(f.fileno())
os.replace(tmp,P);assert P.read_bytes()==new
print(json.dumps({'status':'PASS_SAVED_CONTRACT_REVIEW_START_BOOKKEEPING_ONLY','02':'READY_FOR_REVIEW','08_contract':'IN_PROGRESS','03_consumer_binding':'DONE','conditional_user_trial_authorized':True,'current_command_activated':False}))
