"""PM finite saved-data adoption; no implementation or execution approval."""
import hashlib,json,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
assert pathlib.Path.cwd()==ROOT
def read(p):
 assert ROOT in p.parents
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&0x400)
 assert p.stat().st_size<=1048576
 b=p.read_bytes();b.decode('utf-8-sig');return b
def pin(p):
 b=read(p);return dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):
 b=(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(b)<=1048576
 with p.open('xb') as f:f.write(b)
 assert read(p)==b
 return pin(p)
pairs=json.loads(read(DIR/'reported-result-pairs-intake-receipt.json'))
assert pairs['input_count']==167 and pairs['source_drift']==[]
expected=[(12911,'3a4a6def5cb77cd893392d537789c90bd1216fe9842b43ff3de990cc263ccbdf',2726,'9491df0f92a7e100168fab6f665248d6e7804780204c1827a3cde36113717232'),(9981,'fa227a38b1d5c5aada4406c7b774449c392b84a5935be6c30bde930b8e86239c',4332,'cad61b684ce22d23912bccc89bcbd5720f7027540b8b6aa605e18387733fc63f')]
for row,(rb,rh,hb,hh) in zip(pairs['pairs'],expected):
 assert (row['report']['bytes'],row['report']['sha256'],row['handoff']['bytes'],row['handoff']['sha256'])==(rb,rh,hb,hh)
 for x in [row['report'],row['handoff']]:assert pin(ROOT/x['path'])==x
review_scope='ACCEPTED_REPORTED_R2_OUTCOME_INTAKE_ONLY_WITH_CAUSE_START_RESERVATION_UNKNOWN_NO_RETRY'
assert review_scope in read(ROOT/pairs['pairs'][1]['report']['path']).decode()
execs=[dict(id='01a11ec0-b2fe-7a50-b664-837944a1aa2a',status='completed',error=None,startedAt=1791517307,completedAt=1791517737,durationMs=429481),dict(id='01a11ec0-b3d6-7fa2-8b69-fc3c5845753b',status='completed',error=None,startedAt=1791517307,completedAt=1791517734,durationMs=426815)]
adoption=dict(status='PASS_PM_REPORTED_RESULT_ANALYSIS_AND_INDEPENDENT_INTAKE_ADOPTION_ONLY',pairs_intake=pin(DIR/'reported-result-pairs-intake-receipt.json'),owner_analysis=dict(pairs['pairs'][0],scope='STATIC_ANALYSIS_COMPLETE_ROOT_CAUSE_UNKNOWN_NO_IMPLEMENTATION_ACCEPTANCE',whole_pair_read='6130b5/exit0_complete',external_final_id='msg_0e6b9164f77bbde7016ac8642283948191acf655ac68587cd3',execution=execs[0],hypotheses='Conditional only; host edition/version/loaded APIs and original exception UNKNOWN'),independent_intake_review=dict(pairs['pairs'][1],accepted_scope=review_scope,findings=[],whole_pair_read='f015f6/exit0_complete',external_final_id='msg_0f3c37aaf7237938016ac8641e62c48191b53b04ee006f0237',execution=execs[1],exclusions='Not independent approval of owner hypotheses, actual fake tests, implementation or Phase3'),source_input_count=167,source_input_bytes=3622635,source_drift=[],cause='UNKNOWN',child_start_calls=None,reservation_consumed='UNKNOWN',reported_wrapper_outcomes=1,grant_disposition='REPORTED_ATTEMPT_CLOSED_NO_RETRY_NO_RESET',user_run_authorized=False,candidate_execution='NOT_RUN',actual_fake_results='UNVERIFIED_NO_RECEIPT',actual_q0_authorized=False,next='No further information required for intake. Optional existing original-window banner/title clue can narrow host-family hypothesis without new command. Any fresh diagnostics/repair/execution requires a separate concrete scope; do not activate here.',source_acceptance='PRESERVED_NOT_REOPENED',phase3='IN_PROGRESS')
ap=save(DIR/'reported-result-analysis-adoption-receipt.json',adoption)
r=json.loads(read(ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'));ops=[]
assert r['external_user_fake_execution_gate']['user_run_authorized'] is False
assert r['pure_fake_trial_gate_20261009']['grant_disposition']=='REPORTED_ATTEMPT_CLOSED_NO_RETRY_NO_RESET'
def op(keys,value):
 d=r
 for k in keys[:-1]:d=d[k]
 ops.append(dict(keys=keys,expected=d.get(keys[-1]),value=value))
for n,tid in enumerate(['PREP-DESKTOP-ISOLATION-CAPABILITY-001','REVIEW-DESKTOP-ISOLATION-PREPARATION-001']):
 assert r['tasks'][tid]['status']=='IN_PROGRESS' and r['tasks'][tid]['revision']=='r2-reported-result-static-analysis-20261009-01'
 op(['tasks',tid,'status'],'DONE');op(['tasks',tid,'execution'],execs[n]);op(['tasks',tid,'reported_result_adoption'],ap)
 op(['tasks',tid,'pm_adoption'],adoption['owner_analysis' if n==0 else 'independent_intake_review'])
 op(['tasks',tid,'review_result'],None if n==0 else 'ACCEPTED')
 op(['tasks',tid,'accepted_scope'],None if n==0 else review_scope)
 if n==0:op(['tasks',tid,'analysis_result'],'COMPLETED_STATIC_HYPOTHESES_CAUSE_UNKNOWN_NOT_IMPLEMENTATION_REVIEW')
op(['pure_fake_trial_gate_20261009','independent_reported_result_intake'],adoption['independent_intake_review'])
op(['first_execution_route_20261009','reported_result_analysis_adoption'],ap)
stage='REPORTED_R2_OUTCOME_STATIC_ANALYSIS_AND_INDEPENDENT_INTAKE_COMPLETE_CAUSE_UNKNOWN_NO_RETRY'
op(['status'],'REPORTED_R2_OUTCOME_INTAKE_COMPLETE_CAUSE_START_RESERVATION_UNKNOWN_NO_RETRY')
op(['current_stage'],stage);op(['project_state_updates','current_milestone'],stage)
op(['project_state_updates','active_roles'],['01']);op(['project_state_updates','waiting_roles'],['02','03','04','05','06','07','08','09'])
op(['next'],adoption['next'])
pp=save(DIR/'reported-result-analysis-complete.patch.json',dict(operations=ops))
print(json.dumps(dict(status='PASS_SAVED_PAIR_FINAL_SEALS_AND_FINITE_ADOPTION_PATCH_PREPARED',adoption=ap,patch=pp,independent_scope=review_scope,candidate_execution='NOT_RUN')))
