"""PM saved-data-only new unapplied proposal revision; no source/run authorization."""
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
r=json.loads(read(ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'));ops=[]
def op(keys,value):
 d=r
 for k in keys[:-1]:d=d[k]
 ops.append(dict(keys=keys,expected=d.get(keys[-1]),value=value))
revision='host-errors-unapplied-change-proposal-20261009-01'
act=pin(ROOT/'.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-host-errors-draft-20261009-01.md')
exe=dict(id='01a11edd-9e74-7f82-b531-f3e8880bbc60',status='inProgress',error=None,startedAt=1791519202,completedAt=None,durationMs=None)
dispatch=save(DIR/'host-errors-draft-dispatch-receipt.json',dict(status='SEND_SUCCEEDED_ACTUAL_TURN_IN_PROGRESS',target='01a06f50-21ad-7d41-9c55-676bf7d3d4fd',task_id='PREP-DESKTOP-ISOLATION-CAPABILITY-001',revision=revision,activation=act,tool_isError=False,returned_identity_matches=True,execution=exe,requested_model='gpt-6.1-sol',requested_reasoning_effort='high',difficulty='상',actual_model='unverified',scope='Unapplied plaintext diff and own documentation only; no source modification',candidate_execution='NOT_RUN',source_correction_authorized=False,user_run_authorized=False,new_grant_authorized=False))
for n,tid in enumerate(['PREP-DESKTOP-ISOLATION-CAPABILITY-001','REVIEW-DESKTOP-ISOLATION-PREPARATION-001']):
 t=r['tasks'][tid];assert t['status']=='DONE' and t['revision']=='r2-reported-result-static-analysis-20261009-01'
 past={k:t.get(k) for k in ['revision','status','goal','scope','review_result','accepted_scope','analysis_result','execution','pm_adoption','reported_result_adoption','reported_result_dispatch','requested_model','requested_reasoning_effort','actual_model']}
 op(['tasks',tid,'last_completed_reported_result_revision'],past)
 changes=dict(revision=revision,status='IN_PROGRESS' if n==0 else 'BLOCKED',review_result=None,accepted_scope=None,analysis_result=None,pm_adoption=None,goal='Concrete unapplied host-prerequisite/error-publication diff' if n==0 else 'Independent review of concrete unapplied host/error delta and single source-only decision boundary',scope='NEW unapplied .patch and own report/handoff only; no source writes or execution' if n==0 else 'After PM exact draft intake, NEW delta-only proposed change review; no repeated reported-result/source inventory review',completion='Exact unified diff with inert execution veto/host prerequisite/allowlisted128byte failure publication, finite NOT_RUN oracles and bounded future writable scope' if n==0 else 'Finite ACCEPTED_CHANGE_PROPOSAL_ONLY or CHANGES_REQUESTED; not implementation/runtime approval',dependency='Existing immutable r2 source and completed03analysis/08intake reused; direct human PM continuation confirmed; own docs preparation authorized' if n==0 else 'BLOCKED until owner draft submission and PM exact whole artifacts intake; no message dispatched',verification='Named source plaintext and saved data/bytes/SHA/UTF8 only; all candidate execution NOT_RUN',reason='Host guards and privacy-safe stage markers could falsely attest Start0/grant freshness or leak errors',requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',owner_scope='UNAPPLIED_DRAFT_PREPARATION_ONLY' if n==0 else 'PLANNED_NEW_DELTA_REVIEW_NOT_ACTIVATED',delivery='SEND_SUCCEEDED_EXISTING03_UNAPPLIED_CHANGE_PROPOSAL' if n==0 else 'NOT_DISPATCHED_DEPENDENCY_BLOCKED',execution=exe if n==0 else None,activation=act if n==0 else None,test_status='Saved-data checks only; candidate/runtime/fake/parser/import/compile/probe NOT_RUN',support_status='Existing03 then08; no new chat/support/subagent/TaskID; completed evidence reused')
 for k,v in changes.items():op(['tasks',tid,k],v)
op(['tasks','PREP-DESKTOP-ISOLATION-CAPABILITY-001','current_proposal_dispatch'],dispatch)
prep=dict(revision=revision,status='UNAPPLIED_OWNER_DRAFT_IN_PROGRESS_REVIEW_DEPENDENT_BLOCKED',human_continuation_source=dict(thread='01a0d49d-f040-7e93-954c-25fcebdae0a8',turn='01a11edb-2d03-7a83-8b82-759864a3e88c',message='01a11edb-2d50-7f10-bbc4-5357d49ed0cc',exact_request='진행중인 쓰레드가 없엋',directly_read=True,ambient_context_excluded=True),preparation_authorized=True,source_correction_authorized=False,execution_authorized=False,draft_dispatch=dispatch,single_future_decision='Authorize exact independently reviewed source-only derivative correction with unconditional execution veto; no new grant/reset/command/runtime/retry',closed_attempt='PRESERVED_UNKNOWN_NO_RETRY_NO_RESET')
op(['host_errors_proposal_20261009'],prep)
stage='HOST_ERRORS_UNAPPLIED_DRAFT_IN_PROGRESS_SOURCE_CORRECTION_AND_EXECUTION_BLOCKED'
op(['status'],stage);op(['current_stage'],stage);op(['project_state_updates','current_milestone'],stage)
op(['project_state_updates','active_roles'],['01','03']);op(['project_state_updates','waiting_roles'],['02','04','05','06','07','08','09'])
op(['external_user_fake_execution_gate','required'],'Existing03 concrete unapplied patch preparation -> PM exact draft intake -> existing08 delta-only proposal review -> one concrete source-only correction decision; no execution/repair/newgrant/reset/retry activated')
op(['next'],'Complete existing03 unapplied concrete diff -> PM exact intake -> existing08 changed-proposal review -> submit one reviewable source-only correction decision to coordinator. Runtime and closed-attempt retry remain disabled.')
pp=save(DIR/'host-errors-draft-start.patch.json',dict(operations=ops))
print(json.dumps(dict(status='PASS_SAVED_DRAFT_SCOPE_AND_START_PATCH_PREPARED',dispatch=dispatch,patch=pp,source_correction_authorized=False,candidate_execution='NOT_RUN')))
