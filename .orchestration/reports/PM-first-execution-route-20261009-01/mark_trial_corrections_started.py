"""PM bookkeeping from successful existing03 dispatch, no target execution."""
import hashlib,json,pathlib
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
D=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
assert pathlib.Path.cwd()==ROOT
r=json.loads((ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json').read_bytes())
d=json.loads((D/'backend-trial-corrections-dispatch-receipt.json').read_bytes())
assert d['delivery']=='SEND_SUCCEEDED' and d['execution']['status']=='inProgress' and d['execution']['error'] is None
assert r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']['status']=='READY'
assert r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['status']=='BLOCKED'
assert r['pure_fake_trial_gate_20261009']['derivative_review']=='CHANGES_REQUESTED'
assert r['external_user_fake_execution_gate']['actual_q0_authorized'] is False
assert not (ROOT/'.orchestration/reports/PM-pure-fake-trial-execution-20261009-01').exists()
assert not (D/'trial-final-adoption-receipt.json').exists()
rel='.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-pure-fake-trial-corrections-20261009-01.md'
b=(ROOT/rel).read_bytes();pin={'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
ops=[]
def op(keys,value):
 current=r
 for k in keys[:-1]:current=current[k]
 ops.append({'keys':keys,'expected':current.get(keys[-1]),'value':value})
tid='PREP-DESKTOP-ISOLATION-CAPABILITY-001'
op(['tasks',tid,'status'],'IN_PROGRESS')
op(['tasks',tid,'execution'],d['execution'])
op(['tasks',tid,'delivery'],'SEND_SUCCEEDED_EXISTING03_FINITE_R2_CORRECTIONS')
op(['tasks',tid,'corrections_dispatch'],d)
op(['tasks',tid,'corrections_activation'],pin)
op(['tasks',tid,'owner_scope'],'FINITE_R08_TRIAL_001_002_AND_R2_BINDING_CAP_IMPACTS_SOURCE_ONLY_NOT_RUN')
op(['pure_fake_trial_gate_20261009','status'],'SOURCE_COMMAND_CHANGES_REQUESTED_FINITE_R2_CORRECTIONS_IN_PROGRESS')
op(['trial_source_review_20261009','corrections_dispatch'],d)
op(['first_execution_route_20261009','status'],'CONDITIONAL_TRIAL_TWO_SOURCE_FINDINGS_R2_CORRECTIONS_IN_PROGRESS')
stage='CONDITIONAL_TRIAL_FINITE_R2_SOURCE_CORRECTIONS_IN_PROGRESS_RUNTIME_CLOSED'
op(['status'],'NEW_TRIAL_SOURCE_TWO_FINDINGS_EXISTING03_R2_STARTED_RUNTIME_CLOSED')
op(['current_stage'],stage)
op(['project_state_updates','current_milestone'],stage)
op(['project_state_updates','active_roles'],['01','03'])
op(['project_state_updates','waiting_roles'],['02','04','05','06','07','08','09'])
op(['next'],'Existing03 r2 formalRFR -> PM exact corrected intake -> existing08 finite re-review -> ACCEPTED/PM final seals -> already approved conditional user once -> independent actual evidence; sourcecommand still inactive/no agent runtime/no repeat approval')
out=D/'trial-source-corrections-started.patch.json'
with out.open('xb') as f:f.write((json.dumps({'operations':ops},ensure_ascii=False,separators=(',',':'))+'\n').encode())
print(json.dumps({'status':'PASS_SAVED_CORRECTIONS_STARTED_PATCH_PREPARATION_ONLY','patch':str(out.relative_to(ROOT)),'03':'IN_PROGRESS','08':'BLOCKED','behavior':'NOT_RUN','activation':pin}))
