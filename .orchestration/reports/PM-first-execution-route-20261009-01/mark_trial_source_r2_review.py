"""PM saved-data bookkeeping only: formal r2 intake and independent review start."""
import hashlib,json,pathlib
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
assert pathlib.Path.cwd()==ROOT
r=json.loads((ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json').read_bytes())
intake=json.loads((D/'trial-source-r2-intake-receipt.json').read_bytes())
dispatch=json.loads((D/'trial-source-r2-review-dispatch-receipt.json').read_bytes())
assert intake['status']=='PASS_PM_EXACT_R2_SOURCE_COMMAND_SAVED_DATA_INTAKE_ONLY'
assert dispatch['delivery']=='SEND_SUCCEEDED' and dispatch['execution']['status']=='inProgress' and dispatch['execution']['error'] is None
assert r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']['status']=='IN_PROGRESS'
assert r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['status']=='BLOCKED'
assert r['external_user_fake_execution_gate']['actual_q0_authorized'] is False
assert not (ROOT/'.orchestration/reports/PM-pure-fake-trial-execution-20261009-01').exists() and not (D/'trial-final-adoption-receipt.json').exists()
rel='.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-pure-fake-source-command-r2-20261009-01.md'
b=(ROOT/rel).read_bytes();activation={'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
ops=[]
def op(keys,value):
 current=r
 for k in keys[:-1]:current=current[k]
 ops.append({'keys':keys,'expected':current.get(keys[-1]),'value':value})
prep='PREP-DESKTOP-ISOLATION-CAPABILITY-001';review='REVIEW-DESKTOP-ISOLATION-PREPARATION-001'
op(['tasks',prep,'status'],'READY_FOR_REVIEW')
op(['tasks',prep,'execution'],intake['backend_execution'])
op(['tasks',prep,'pm_intake'],intake)
op(['tasks',prep,'owner_scope'],'R2_READY_FOR_REVIEW_SOURCE_AND_COMMAND_ONLY_NOT_EXECUTION_ACTIVATION')
op(['tasks',prep,'source_publication_integrity'],intake['integrity'])
op(['tasks',review,'status'],'IN_PROGRESS')
op(['tasks',review,'review_result'],None)
op(['tasks',review,'dependency'],'Satisfied03r2formalRFR/PMfce949exact167pins3622635bytes/25outputs/prior136preserved/caps and existing08idle; finite old001002 and derivative impacts only')
op(['tasks',review,'execution'],dispatch['execution'])
op(['tasks',review,'delivery'],'SEND_SUCCEEDED_EXISTING08_FINITE_R2_SOURCE_COMMAND_RE_REVIEW')
op(['tasks',review,'review_inputs'],intake['index'])
op(['tasks',review,'activation'],activation)
op(['tasks',review,'r2_dispatch'],dispatch)
op(['pure_fake_trial_gate_20261009','status'],'CORRECTED_R2_SOURCE_COMMAND_FORMAL_RFR_INDEPENDENT08_REVIEW_IN_PROGRESS')
op(['pure_fake_trial_gate_20261009','derivative_review'],'R2_IN_PROGRESS_PREVIOUS_R1_CHANGES_REQUESTED_PRESERVED')
op(['pure_fake_trial_gate_20261009','r2_source_intake'],intake)
op(['trial_source_review_20261009','r2_review'],{'status':'IN_PROGRESS','source_intake':intake,'dispatch':dispatch,'activation':activation,'behavior':'NOT_RUN','current_command_activated':False,'actual_q0_authorized':False})
op(['first_execution_route_20261009','status'],'CONDITIONAL_TRIAL_R2_SOURCE_COMMAND_INDEPENDENT_RE_REVIEW_IN_PROGRESS')
stage='CONDITIONAL_TRIAL_FINITE_R2_SOURCE_COMMAND_INDEPENDENT_REVIEW_RUNTIME_CLOSED'
op(['status'],'CORRECTED_R2_SOURCE03_RFR_EXISTING08_FINITE_RE_REVIEW_STARTED')
op(['current_stage'],stage)
op(['project_state_updates','current_milestone'],stage)
op(['project_state_updates','active_roles'],['01','08'])
op(['project_state_updates','waiting_roles'],['02','03','04','05','06','07','09'])
op(['next'],'Existing08 finite corrected-r2 source/exactcommand verdict -> PM exact final r2 seals/reviewpair adoption -> already approved user ordinaryPowerShell exact command once -> independent actual evidence; no old review reopen/repeated approval/agent candidate execution')
out=D/'trial-source-r2-review-started.patch.json'
with out.open('xb') as f:f.write((json.dumps({'operations':ops},ensure_ascii=False,separators=(',',':'))+'\n').encode())
print(json.dumps({'status':'PASS_SAVED_R2_REVIEW_START_PATCH_PREPARATION_ONLY','03':'READY_FOR_REVIEW','08':'IN_PROGRESS','candidate_execution':'NOT_RUN','current_command_activated':False,'activation':activation}))
