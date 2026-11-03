"""Saved exact r2 proposal seals and dependent finite review READY only."""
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
ir=DIR/'host-errors-r2-draft-intake-receipt.json';i=json.loads(read(ir));expected=[(9326,'9f51170ad24388d43ee50835352cbcfcc964730424906b5ad47dfe1d06866d38'),(12226,'872b89299591856940561f0bbe0b8fea6a4e13f46de577716d559c4620ab9992'),(2257,'d8eb0436d9854ac41a65ccec25241b228dbd217cda374f7003f0b1803552313e')]
for x,(s,h) in zip(i['artifacts'],expected):assert pin(ROOT/x['path'])==x and (x['bytes'],x['sha256'])==(s,h)
assert i['total_bytes']==23809 and i['source_drift']==[] and i['r1_owner_and_review_preserved']
exe=dict(id='01a11efc-3a53-7402-940c-eb5a087938b3',status='completed',error=None,startedAt=1791521208,completedAt=1791521607,durationMs=398317)
ad=dict(status='PASS_PM_EXACT_UNAPPLIED_R2_OWNER_PROPOSAL_INTAKE_ONLY',intake=pin(ir),artifacts=i['artifacts'],whole_three_read='930100/exit0_complete',owner_final='msg_02d502877f19eef2016ac8733f5eb88191ae3ce753261c1076',execution=exe,independent_review='PENDING',source_correction_authorized=False,candidate_execution='NOT_RUN')
ap=save(DIR/'host-errors-r2-owner-adoption-receipt.json',ad)
r=json.loads(read(ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'));ops=[]
def op(keys,v):
 d=r
 for k in keys[:-1]:d=d[k]
 ops.append(dict(keys=keys,expected=d.get(keys[-1]),value=v))
tid='PREP-DESKTOP-ISOLATION-CAPABILITY-001';assert r['tasks'][tid]['status']=='IN_PROGRESS'
op(['tasks',tid,'status'],'READY_FOR_REVIEW');op(['tasks',tid,'execution'],exe);op(['tasks',tid,'proposal_r2_owner_intake'],ap)
tid='REVIEW-DESKTOP-ISOLATION-PREPARATION-001';assert r['tasks'][tid]['status']=='BLOCKED'
op(['tasks',tid,'status'],'READY');op(['tasks',tid,'activation'],pin(ROOT/'.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-host-errors-proposal-r2-20261009-01.md'));op(['tasks',tid,'dependency'],'Satisfied03r2whole3/externalfinalseals/current167pins/r1+reviewpairpreserved; only HOST01/02 and derivative impacts')
op(['host_errors_proposal_20261009','r2_owner_adoption'],ap);op(['host_errors_proposal_20261009','status'],'R2_EXACT_OWNER_PROPOSAL_INTAKE_COMPLETE_FINITE_REVIEW_READY')
stage='HOST_ERRORS_UNAPPLIED_R2_EXACT_INTAKE_FINITE_REREVIEW_READY'
op(['status'],stage);op(['current_stage'],stage);op(['project_state_updates','current_milestone'],stage);op(['project_state_updates','active_roles'],['01']);op(['project_state_updates','waiting_roles'],['02','03','04','05','06','07','08','09'])
pp=save(DIR/'host-errors-r2-review-ready.patch.json',dict(operations=ops))
print(json.dumps(dict(status='PASS_SAVED_R2_DRAFT_SEALS_AND_FINITE_REVIEW_READY',adoption=ap,patch=pp,candidate_execution='NOT_RUN')))
