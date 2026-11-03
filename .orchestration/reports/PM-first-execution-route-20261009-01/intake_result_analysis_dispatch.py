"""PM saved-data-only dispatch bookkeeping. No candidate execution."""
import hashlib,json,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
assert pathlib.Path.cwd()==ROOT
def read(p):
 assert ROOT in p.parents
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&0x400)
 assert p.stat().st_size<=1048576
 b=p.read_bytes();b.decode('utf-8-sig');return b
def pin(p):
 b=read(p);return dict(path=str(p.relative_to(ROOT)).replace('\\','/'),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 b=(json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert len(b)<=1048576
 with p.open('xb') as f:f.write(b)
 assert read(p)==b
 return pin(p)
r=json.loads(read(ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'))
ops=[];dispatch=[]
rows=[('PREP-DESKTOP-ISOLATION-CAPABILITY-001','03','01a06f50-21ad-7d41-9c55-676bf7d3d4fd','01a11ec0-b2fe-7a50-b664-837944a1aa2a','PREP-DESKTOP-ISOLATION-CAPABILITY-001-r2-reported-outcome-analysis-20261009-01.md','Static failure-path and host capability hypotheses for newly reported result','Own analysis pair only; immutable sources; no implementation or execution','Finite hypotheses with source anchors, conditions and missing evidence; cause UNKNOWN without direct evidence','Incomplete observation and host capability uncertainty affect diagnosis and noRetry', 'ddd24372-1b8b-4c9a-8b6d-b2548c0099b5:34'),('REVIEW-DESKTOP-ISOLATION-PREPARATION-001','08','01a06d9e-1f60-74e0-b8f2-c5af626c0f32','01a11ec0-b3d6-7fa2-8b69-fc3c5845753b','REVIEW-DESKTOP-ISOLATION-PREPARATION-001-r2-reported-outcome-intake-20261009-01.md','Independent reported-result observability and noRetry interpretation review','Own review pair only; no duplicate owner cause analysis or full source review','Finite independent intake verdict; distinguish report/current files/trace; UNKNOWN noRetry preserved','Unsupported Start0 or unused-grant conclusions could authorize an unsafe repeat','ef8b9b8e-d491-4d5f-be12-792b3c3c3b15:59')]
def op(keys,value):
 d=r
 for k in keys[:-1]:d=d[k]
 ops.append(dict(keys=keys,expected=d.get(keys[-1]),value=value))
for tid,owner,thread,turn,hand,goal,scope,completion,reason,cursor in rows:
 t=r['tasks'][tid];assert t['status']=='READY' and t['revision']=='r2-reported-result-static-analysis-20261009-01'
 execution=dict(id=turn,status='inProgress',error=None,startedAt=1791517307,completedAt=None,durationMs=None)
 activation=pin(ROOT/'.orchestration/handoffs'/hand)
 entry=dict(task_id=tid,owner=owner,target=thread,revision=t['revision'],delivery='SEND_SUCCEEDED',delivery_evidence='Prior send result isError=false and returned identity matched; current read_thread has matching dispatch marker and actual commentary',execution=execution,cursor=cursor,activation=activation,difficulty='상',reason=reason,requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',completion='NOT_OBSERVED',candidate_execution='NOT_RUN',user_run_authorized=False,actual_q0_authorized=False)
 dispatch.append(entry)
 for k,v in dict(status='IN_PROGRESS',goal=goal,scope=scope,completion=completion,verification='Named plaintext and saved JSON/hash/size only; candidate/runtime/fake/probe NOT_RUN',reason=reason,delivery='SEND_SUCCEEDED_EXISTING'+owner+'_REPORTED_RESULT_STATIC_ONLY',execution=execution,activation=activation,test_status='Actual fake UNVERIFIED_NO_RECEIPT; agent candidate execution NOT_RUN',support_status='Existing03/08 reused; no new support/chat/TaskID; distinct parallel scopes').items():op(['tasks',tid,k],v)
receipt=save(DIR/'reported-result-analysis-dispatch-receipt.json',dict(status='PASS_PM_DISPATCH_AND_ACTUAL_START_OBSERVATION_ONLY',revision=rows and 'r2-reported-result-static-analysis-20261009-01',scope='Saved bookkeeping only',dispatches=dispatch,no_retry=True,no_reset=True,cause='UNKNOWN',child_start_calls=None,reservation_consumed='UNKNOWN'))
for tid,*rest in rows:op(['tasks',tid,'reported_result_dispatch'],receipt)
stage='REPORTED_R2_OUTCOME_STATIC_ANALYSIS_AND_INDEPENDENT_INTAKE_IN_PROGRESS_NO_RETRY'
op(['status'],'USER_R2_GENERIC_REJECTION_STATIC_ANALYSIS_IN_PROGRESS_NO_RETRY')
op(['current_stage'],stage)
op(['project_state_updates','current_milestone'],stage)
op(['project_state_updates','active_roles'],['01','03','08'])
op(['project_state_updates','waiting_roles'],['02','04','05','06','07','09'])
patch=save(DIR/'reported-result-analysis-start.patch.json',dict(operations=ops))
print(json.dumps(dict(status='PASS_SAVED_DISPATCH_PATCH_PREPARED_ONLY',receipt=receipt,patch=patch,candidate_execution='NOT_RUN')))
