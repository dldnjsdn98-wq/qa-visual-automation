"""Saved-data exact proposal intake and dependent review READY only."""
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
 b=(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 with p.open('xb') as f:f.write(b)
 assert read(p)==b
 return pin(p)
ir=DIR/'host-errors-draft-intake-receipt.json';assert pin(ir)['sha256']=='be1b384c22b7b77354bb4581a6245973bf96648249fa53d6a54707475f079947'
i=json.loads(read(ir));expected=[(8839,'3725b4518a0a7082edce3de8b3e5caee9a2f41ada58a27979c2d2ab5c2b2ae17'),(12772,'4ce79e1a8bca7b4de9bb67a6a397f7b17b275994ec16c7bef967ced1e0e6f6d3'),(2252,'d108a0e4b933e9694fb3ec5fcecce0908f284ddab0963bb444e47b6d06dcb5cf')]
for x,(size,h) in zip(i['artifacts'],expected):assert pin(ROOT/x['path'])==x and (x['bytes'],x['sha256'])==(size,h)
assert i['total_bytes']==23863 and i['source_drift']==[] and i['patch_applied'] is False
exe=dict(id='01a11edd-9e74-7f82-b531-f3e8880bbc60',status='completed',error=None,startedAt=1791519202,completedAt=1791520109,durationMs=906639)
ad=dict(status='PASS_PM_EXACT_OWNER_UNAPPLIED_DRAFT_INTAKE_ONLY',intake=pin(ir),whole_three_read='8ed016/exit0_complete',artifacts=i['artifacts'],owner_final='msg_0f0eff87b60125e2016ac86d64d2b48191b8a27fd527034784',execution=exe,independent_delta_review='PENDING',source_correction_authorized=False,candidate_execution='NOT_RUN',single_decision_scope='NEW derivative wrapper only plus own evidence; later metadata/preflight bindings require future scope',limitations='No syntax/behavior/compatibility/source application or runtime proof')
ap=save(DIR/'host-errors-owner-draft-adoption-receipt.json',ad)
r=json.loads(read(ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'));ops=[]
def op(keys,v):
 d=r
 for k in keys[:-1]:d=d[k]
 ops.append(dict(keys=keys,expected=d.get(keys[-1]),value=v))
tid='PREP-DESKTOP-ISOLATION-CAPABILITY-001';assert r['tasks'][tid]['status']=='IN_PROGRESS'
op(['tasks',tid,'status'],'READY_FOR_REVIEW');op(['tasks',tid,'execution'],exe);op(['tasks',tid,'proposal_owner_intake'],ap)
tid='REVIEW-DESKTOP-ISOLATION-PREPARATION-001';assert r['tasks'][tid]['status']=='BLOCKED'
op(['tasks',tid,'status'],'READY');op(['tasks',tid,'activation'],pin(ROOT/'.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-host-errors-proposal-20261009-01.md'))
op(['tasks',tid,'dependency'],'Satisfied03exactwhole3/finalseals/PMffbcae167pins preserved/new proposedelta only; existing08idle')
op(['host_errors_proposal_20261009','status'],'OWNER_DRAFT_EXACT_INTAKE_COMPLETE_NEW_DELTA_REVIEW_READY')
op(['host_errors_proposal_20261009','owner_draft_intake'],ap)
stage='HOST_ERRORS_UNAPPLIED_DRAFT_EXACT_INTAKE_COMPLETE_DELTA_REVIEW_READY'
op(['status'],stage);op(['current_stage'],stage);op(['project_state_updates','current_milestone'],stage)
op(['project_state_updates','active_roles'],['01']);op(['project_state_updates','waiting_roles'],['02','03','04','05','06','07','08','09'])
pp=save(DIR/'host-errors-review-ready.patch.json',dict(operations=ops))
print(json.dumps(dict(status='PASS_SAVED_PROPOSAL_SEALS_AND_REVIEW_READY_PATCH',adoption=ap,patch=pp,candidate_execution='NOT_RUN')))
