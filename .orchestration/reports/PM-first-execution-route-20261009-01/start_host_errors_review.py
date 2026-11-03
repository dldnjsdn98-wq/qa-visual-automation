"""PM saved-data dispatch/start record only."""
import hashlib,json,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
assert pathlib.Path.cwd()==ROOT
def read(p):
 assert ROOT in p.parents
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&0x400)
 b=p.read_bytes();assert len(b)<=1048576;b.decode('utf-8-sig');return b
def pin(p):
 b=read(p);return dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):
 b=(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 with p.open('xb') as f:f.write(b)
 assert read(p)==b
 return pin(p)
r=json.loads(read(ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'));ops=[]
def op(keys,v):
 d=r
 for k in keys[:-1]:d=d[k]
 ops.append(dict(keys=keys,expected=d.get(keys[-1]),value=v))
tid='REVIEW-DESKTOP-ISOLATION-PREPARATION-001';assert r['tasks'][tid]['status']=='READY'
exe=dict(id='01a11eec-fa6b-7130-9588-f64cb1065a28',status='inProgress',error=None,startedAt=1791520209,completedAt=None,durationMs=None)
dispatch=save(DIR/'host-errors-proposal-review-dispatch-receipt.json',dict(status='SEND_SUCCEEDED_ACTUAL_REVIEW_TURN_IN_PROGRESS',task_id=tid,target='01a06d9e-1f60-74e0-b8f2-c5af626c0f32',tool_isError=False,returned_identity_matches=True,activation=pin(ROOT/'.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-host-errors-proposal-20261009-01.md'),owner_intake=pin(DIR/'host-errors-owner-draft-adoption-receipt.json'),execution=exe,difficulty='상',requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',candidate_execution='NOT_RUN',source_correction_authorized=False,user_run_authorized=False))
op(['tasks',tid,'status'],'IN_PROGRESS');op(['tasks',tid,'execution'],exe);op(['tasks',tid,'delivery'],'SEND_SUCCEEDED_EXISTING08_NEW_UNAPPLIED_PROPOSAL_REVIEW');op(['tasks',tid,'proposal_review_dispatch'],dispatch)
op(['host_errors_proposal_20261009','status'],'OWNER_DRAFT_READY_FOR_REVIEW_INDEPENDENT_NEW_DELTA_REVIEW_IN_PROGRESS');op(['host_errors_proposal_20261009','review_dispatch'],dispatch)
stage='HOST_ERRORS_UNAPPLIED_PROPOSAL_INDEPENDENT_DELTA_REVIEW_IN_PROGRESS'
op(['status'],stage);op(['current_stage'],stage);op(['project_state_updates','current_milestone'],stage);op(['project_state_updates','active_roles'],['01','08']);op(['project_state_updates','waiting_roles'],['02','03','04','05','06','07','09'])
pp=save(DIR/'host-errors-proposal-review-start.patch.json',dict(operations=ops))
print(json.dumps(dict(status='PASS_SAVED_REVIEW_DISPATCH_AND_START_PATCH',dispatch=dispatch,patch=pp,candidate_execution='NOT_RUN')))
