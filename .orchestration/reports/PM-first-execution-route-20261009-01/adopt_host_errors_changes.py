"""Saved formal finite changes intake and proposal-only r2 READY bookkeeping."""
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
i=json.loads(read(DIR/'host-errors-review-pair-intake-receipt.json'))
assert (i['report']['bytes'],i['report']['sha256'])==(11025,'307edef5e02e86ad95aeca9b1032fc702393406cb0e1d18a75d6efe824a7a4af')
assert (i['handoff']['bytes'],i['handoff']['sha256'])==(2864,'908d066bd46df0c38b4dc0fe4926beba4fc868ea1dacfcefaf21845f2317d6b7')
for x in [i['report'],i['handoff'],*i['owner_artifacts']]:assert pin(ROOT/x['path'])==x
exe=dict(id='01a11ef2-f1eb-7830-aa95-0a43236348c9',status='completed',error=None,startedAt=1791520600,completedAt=1791521098,durationMs=498245)
ad=dict(status='PASS_PM_FORMAL_FINITE_PROPOSAL_CHANGES_REQUESTED_INTAKE_ONLY',verdict='CHANGES_REQUESTED',findings=[dict(id='R08-HOST-01',priority='P2',scope='receipt-local first publication primary must reach guarded console if later encoding throws'),dict(id='R08-HOST-02',priority='P2',scope='current wrapper-only source decision excludes later preflight/manifest/integrity/bothconsumer bindings and requires separate future scope')],report=i['report'],handoff=i['handoff'],whole_pair_read='68ed18/exit0_complete',pair_bytes=13889,execution=exe,external_final='msg_022826d6a1fe2248016ac871422a088191b02144a3522621d1',source_input_count=167,source_drift=[],candidate_execution='NOT_RUN',source_correction_authorized=False,user_run_authorized=False)
ap=save(DIR/'host-errors-changes-adoption-receipt.json',ad)
r=json.loads(read(ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'));ops=[]
def op(keys,v):
 d=r
 for k in keys[:-1]:d=d[k]
 ops.append(dict(keys=keys,expected=d.get(keys[-1]),value=v))
revision='host-errors-unapplied-change-proposal-20261009-01-r2'
for n,tid in enumerate(['PREP-DESKTOP-ISOLATION-CAPABILITY-001','REVIEW-DESKTOP-ISOLATION-PREPARATION-001']):
 t=r['tasks'][tid];assert t['revision']=='host-errors-unapplied-change-proposal-20261009-01'
 past={k:t.get(k) for k in ['revision','status','execution','proposal_owner_intake','proposal_review_scope_mismatch','proposal_review_resume','review_result']};past.update(formal_proposal_review=ad)
 op(['tasks',tid,'prior_host_errors_r1_revision'],past);op(['tasks',tid,'revision'],revision);op(['tasks',tid,'status'],'READY' if n==0 else 'BLOCKED');op(['tasks',tid,'review_result'],'CHANGES_REQUESTED' if n==0 else None);op(['tasks',tid,'execution'],None)
 op(['tasks',tid,'dependency'],'Formal08HOST01/02 pair exact PMintake; own unapplied r2 docs only' if n==0 else 'Wait owner finite01/02 correction final and PM exactr2draft intake; not dispatched')
 op(['tasks',tid,'reason'],'Reassessed high: fixed-code primary serialization fallback and scope trust boundary; no new runtime/architecture policy; environment/context failures not model inadequacy')
 op(['tasks',tid,'delivery'],'NOT_DISPATCHED_READY_FINITE_PROPOSAL_CORRECTIONS' if n==0 else 'NOT_DISPATCHED_DEPENDENCY_BLOCKED')
op(['tasks','PREP-DESKTOP-ISOLATION-CAPABILITY-001','activation'],pin(ROOT/'.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-host-errors-draft-r2-20261009-01.md'))
op(['host_errors_proposal_20261009','changes_adoption'],ap);op(['host_errors_proposal_20261009','revision'],revision);op(['host_errors_proposal_20261009','status'],'FORMAL_TWO_CHANGES_REQUESTED_ADOPTED_FINITE_UNAPPLIED_R2_CORRECTIONS_READY')
stage='HOST_ERRORS_UNAPPLIED_R2_FINITE_PRIMARY_AND_SCOPE_CORRECTIONS_READY'
op(['status'],stage);op(['current_stage'],stage);op(['project_state_updates','current_milestone'],stage);op(['project_state_updates','active_roles'],['01']);op(['project_state_updates','waiting_roles'],['02','03','04','05','06','07','08','09'])
op(['next'],'Existing03 fixes only HOST01/02 in new unapplied r2 documents -> PM exact intake -> existing08 finite delta re-review -> one concrete wrapper-only source decision after adoption; runtime/newgrant/reset/retry remain disabled')
pp=save(DIR/'host-errors-r2-ready.patch.json',dict(operations=ops))
print(json.dumps(dict(status='PASS_SAVED_FINITE_CHANGES_INTAKE_AND_R2_READY_PATCH',adoption=ap,patch=pp,candidate_execution='NOT_RUN')))
