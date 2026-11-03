"""Record incomplete review scope mismatch and exact same-task corrective resume."""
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
past=dict(execution=dict(id='01a11eec-fa6b-7130-9588-f64cb1065a28',status='completed',error=None,startedAt=1791520209,completedAt=1791520554,durationMs=345112),final_id='msg_0cf694480c3e349a016ac86f20eac88191b65dbf4205ba8ac8',outcome='INCOMPLETE_SCOPE_MISMATCH_UNRELATED_FINAL_NO_REVIEW_ARTIFACTS',scope_mismatch='Initial named proposal reads followed by unrelated historical permission/self-session audit; final answered old20260925 denial investigation instead of new patch review',audit_basis='PM direct read_thread tool trace/latest final; no raw session reread by PM',report_handoff_observation='180ded/exit0 both named targets absent',no_source_verdict=True,not_permission_or_runtime_or_model_capability_failure=True,actual_model='unverified')
exe=dict(id='01a11ef2-f1eb-7830-aa95-0a43236348c9',status='inProgress',error=None,startedAt=1791520600,completedAt=None,durationMs=None)
receipt=save(DIR/'host-errors-review-scope-resume-receipt.json',dict(status='SAME_INCOMPLETE_TASK_CORRECTIVE_RESUME_SEND_SUCCEEDED_ACTUAL_IN_PROGRESS',past=past,target='01a06d9e-1f60-74e0-b8f2-c5af626c0f32',task_id='REVIEW-DESKTOP-ISOLATION-PREPARATION-001',revision='host-errors-unapplied-change-proposal-20261009-01',tool_isError=False,returned_identity_matches=True,execution=exe,requested_model='gpt-6.1-sol',requested_reasoning_effort='high',difficulty='상',difficulty_reassessment='Source trust/privacy/authority risk unchanged; context scope mismatch does not establish model capability deficiency; keep high and actual unverified',same_incomplete_scope=True,not_duplicate_completed_review=True,candidate_execution='NOT_RUN',source_correction_authorized=False,user_run_authorized=False))
r=json.loads(read(ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'));ops=[]
def op(keys,v):
 d=r
 for k in keys[:-1]:d=d[k]
 ops.append(dict(keys=keys,expected=d.get(keys[-1]),value=v))
tid='REVIEW-DESKTOP-ISOLATION-PREPARATION-001';assert r['tasks'][tid]['status']=='IN_PROGRESS'
op(['tasks',tid,'proposal_review_scope_mismatch'],past);op(['tasks',tid,'execution'],exe);op(['tasks',tid,'delivery'],'SEND_SUCCEEDED_SAME_INCOMPLETE_REVIEW_SCOPE_CORRECTIVE_RESUME');op(['tasks',tid,'proposal_review_resume'],receipt)
op(['host_errors_proposal_20261009','status'],'INCOMPLETE_REVIEW_SCOPE_MISMATCH_RECORDED_SAME_TASK_CORRECTIVE_RESUME_IN_PROGRESS');op(['host_errors_proposal_20261009','review_scope_resume'],receipt)
stage='HOST_ERRORS_INCOMPLETE_DELTA_REVIEW_SCOPE_CORRECTIVE_RESUME_IN_PROGRESS'
op(['status'],stage);op(['current_stage'],stage);op(['project_state_updates','current_milestone'],stage)
pp=save(DIR/'host-errors-review-scope-resume.patch.json',dict(operations=ops))
print(json.dumps(dict(status='PASS_SAVED_INCOMPLETE_SCOPE_AND_CORRECTIVE_RESUME_RECORD',receipt=receipt,patch=pp,candidate_execution='NOT_RUN')))
