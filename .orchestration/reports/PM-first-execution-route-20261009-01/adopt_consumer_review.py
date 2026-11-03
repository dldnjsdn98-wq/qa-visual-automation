"""Intake immutable local independent review and adopt its SOURCE-only verdict."""
import hashlib,json,os,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
D=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
P=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
assert pathlib.Path.cwd()==ROOT
def read(rel):
 p=ROOT/rel;assert ROOT in p.parents and '..' not in p.parts
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&0x400)
 s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
 with p.open('rb') as f:
  a=os.fstat(f.fileno());b=f.read(1048577);z=os.fstat(f.fileno())
 t=p.stat();sig=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns)
 assert sig(s)==sig(a)==sig(z)==sig(t) and len(b)<=1048576;b.decode('utf-8');return b
def pin(rel):
 b=read(rel);return {'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
report='.orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-case-binding-20261009-01.md'
handoff='.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-case-binding-20261009-01.md'
rp=pin(report);hp=pin(handoff)
assert rp['bytes']==18051 and rp['sha256']=='5d229440bee8d859ba5b5583c56d2542ea7ff1a1dadbb7339f6ed9eea47e6f07'
assert hp['bytes']==6025 and hp['sha256']=='68d903b6d835b9c740f81992ba3c7fbaf44fa6fedbe0442cea25c6d08ca3840b'
assert rp['bytes']+hp['bytes']==24076<=32768
scope='ACCEPTED_STATIC_CHANGED_CONSUMER_BINDING_ONLY_WITH_BEHAVIOR_NOT_RUN'
assert scope in read(report).decode() and scope in read(handoff).decode()
idxrel='.orchestration/reports/PM-first-execution-route-20261009-01/review-inputs.json'
ip=pin(idxrel);assert ip['bytes']==23579 and ip['sha256']=='3fb449b5972937ef3bd8b5bab6bd39d0a043d2750e625d0d86af72763252f2b2'
index=json.loads(read(idxrel));assert len(index['inputs'])==121
for row in index['inputs']:assert pin(row['path'])==row,row['path']
receipt={'status':'PASS_PM_EXACT_INDEPENDENT_SOURCE_VERDICT_INTAKE_AND_ADOPTION_ONLY','accepted_scope':scope,'report':rp,'handoff':hp,'pair_bytes':24076,'index':ip,'unchanged_input_paths':121,'input_bytes':2599186,'whole_pair_read_receipt':'8ce694/exit0_complete','findings':[],'reviewer_execution':{'id':'01a11e12-f43d-7a21-a578-24eea495b914','status':'completed','error':None,'startedAt':1791505921,'completedAt':1791506614,'durationMs':693341},'behavior':'NOT_RUN','current_command_activated':False,'actual_q0_authorized':False,'reviewer_pending_trial_statement':'Historical frozen review activation context; subsequent direct human conditional choice recorded separately; review does not grant runtime','limitations':'SOURCE_ONLY; no actual bootstrap-ID attestation, runtime closure/output-fit/stop/atomicity proof'}
with (D/'consumer-review-adoption-receipt.json').open('xb') as f:f.write((json.dumps(receipt,ensure_ascii=False,separators=(',',':'))+'\n').encode())
raw=P.read_bytes();r=json.loads(raw)
assert r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']['status']=='READY_FOR_REVIEW'
assert r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['status']=='IN_PROGRESS'
assert r['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN'
with (D/'record-before-consumer-adoption.json').open('xb') as f:f.write(raw)
for tid in ['PREP-DESKTOP-ISOLATION-CAPABILITY-001','REVIEW-DESKTOP-ISOLATION-PREPARATION-001']:
 row=r['tasks'][tid];row.update(status='DONE',review_result='ACCEPTED',accepted_scope=scope,pm_adoption=receipt)
r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['execution']=receipt['reviewer_execution']
r['static_case_binding_preparation_20261009'].update(status='PM_ADOPTED_INDEPENDENT_STATIC_CONSUMER_BINDING_ONLY',final_adoption=receipt)
r['current_implementation_gate']['source_review']='OriginalR3/privacy/inventory and NEWchangedconsumerbinding ACCEPTED_SOURCE_ONLY; behaviorNOT_RUN'
r['external_user_fake_execution_gate']['source_gate']='NEWchangedconsumerbinding independentACCEPTED/PMadopted; approvedconditionaltrial stillrequires NEWclause/derivative/exactcommand reviews+PMpins; currentcommandfalse'
r['status']='CONSUMER_BINDING_SOURCE_ADOPTED_NEW_TRIAL_CLAUSE02_IN_PROGRESS'
r['current_stage']='APPROVED_CONDITIONAL_TRIAL_CLAUSE_IN_PROGRESS_CONSUMER_SOURCE_ACCEPTED_RUNTIME_CLOSED'
r['project_state_updates']['current_milestone']=r['current_stage']
r['project_state_updates']['active_roles']=['01','02']
r['project_state_updates']['waiting_roles']=['03','04','05','06','07','08','09']
r['next']='Existing02finiteNEWtrialclause formalRFR -> PMintake -> nowidleexisting08 finiteclausereview -> existing03NEWderivative -> exactcommand08review/PMpins -> conditional userone-shot; no repeatedhumanapproval'
new=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode()
assert len(new)<=1048576 and P.read_bytes()==raw
tmp=D/'record-consumer-adopted-next.json'
with tmp.open('xb') as f:f.write(new);f.flush();os.fsync(f.fileno())
os.replace(tmp,P);assert P.read_bytes()==new
print(json.dumps(receipt,separators=(',',':')))
