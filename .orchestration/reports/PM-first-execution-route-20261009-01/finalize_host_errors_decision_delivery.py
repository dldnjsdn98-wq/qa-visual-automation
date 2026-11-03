"""PM exact delivered-decision bookkeeping only; never candidate execution."""
import hashlib,json,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
assert pathlib.Path.cwd()==ROOT
def read(p):
 assert ROOT in p.parents
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&0x400)
 s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
 b=p.read_bytes();t=p.stat();assert(s.st_ino,s.st_size,s.st_mtime_ns)==(t.st_ino,t.st_size,t.st_mtime_ns)
 b.decode('utf-8-sig');return b
def pin(p):
 b=read(p);return dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):
 b=(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(b)<=16384
 with p.open('xb') as f:f.write(b)
 assert read(p)==b;return pin(p)
r=json.loads(read(ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'))
h=r['host_errors_proposal_20261009'];assert h['decision_delivery']=='NOT_SENT' and not h['source_correction_authorized'] and not h['execution_authorized']
for k in ['r2_final_adoption','reviewed_decision']:assert pin(ROOT/h[k]['path'])==h[k]
obs_path=DIR/'host-errors-decision-delivery-observation.json';obs=json.loads(read(obs_path))
assert obs['execution']['status']=='completed' and obs['execution']['error'] is None
assert obs['finals'][0]['id']=='msg_0ae7a6bd9f096ab3016ac875ca48b081919d20ccca431efee0'
assert '“소스 한정 수정 승인”' in obs['finals'][0]['text'] and '<decision>NOTIFY</decision>' in obs['finals'][0]['text']
receipt=dict(status='PASS_EXISTING_COORDINATOR_DECISION_SEND_AND_ONE_POST_OBSERVED_ONLY',target=obs['thread_id'],title=obs['title'],delivery='SEND_SUCCEEDED',tool_isError=False,returned_identity_matches=True,requested_model='gpt-6.1-sol',requested_reasoning_effort='low',difficulty='low',difficulty_reason='Publish one already reviewed concrete choice and preserve scope; no new technical decision',actual_model='unverified',decision=h['reviewed_decision'],proposal_adoption=h['r2_final_adoption'],observation=pin(obs_path),execution=obs['execution'],notice_message_id=obs['finals'][0]['id'],subsequent_final_id=obs['finals'][1]['id'],user_choice_posted=True,os_notification_delivery='UNVERIFIED',user_direct_scope_decision='NOT_OBSERVED',source_correction_authorized=False,user_run_authorized=False,new_automation_or_chat=False,candidate_execution='NOT_RUN',limitation='Send success and visible choice post are not user reading or approval; no repeat notice or task activation')
receipt_pin=save(DIR/'host-errors-source-only-decision-delivery-receipt.json',receipt)
ops=[]
def op(keys,value):
 d=r
 for k in keys[:-1]:d=d[k]
 ops.append(dict(keys=keys,expected=d.get(keys[-1]),value=value))
stage='HOST_ERRORS_R2_UNAPPLIED_PROPOSAL_ACCEPTED_SOURCE_ONLY_DECISION_POSTED_WAITING_HUMAN'
op(['status'],stage)
u=dict(r['project_state_updates']);u['current_milestone']=stage;op(['project_state_updates'],u)
op(['host_errors_proposal_20261009','status'],'R2_FINITE_PROPOSAL_ACCEPTED_SOURCE_ONLY_DECISION_POSTED_WAITING_HUMAN')
op(['host_errors_proposal_20261009','decision_delivery'],receipt_pin)
patch=save(DIR/'host-errors-decision-delivered-state.patch.json',dict(operations=ops))
print(json.dumps(dict(status='PASS_SAVED_DECISION_DELIVERY_PREPARED',receipt=receipt_pin,patch=patch,source_correction_authorized=False,user_run_authorized=False)))
