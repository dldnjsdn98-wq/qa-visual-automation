"""PM saved-file/result-report intake only; no candidate/runtime/probe or retries."""
import hashlib,json,pathlib,os,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
assert pathlib.Path.cwd()==ROOT
def read(rel):
 p=ROOT/rel;assert ROOT in p.parents and '..' not in p.parts
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&0x400)
 s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
 with p.open('rb') as f:
  a=os.fstat(f.fileno());b=f.read(1048577);z=os.fstat(f.fileno())
 t=p.stat();sig=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns)
 assert sig(s)==sig(a)==sig(z)==sig(t) and len(b)<=1048576
 b.decode('utf-8');return b
def pin(rel):
 b=read(rel);return {'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(name,value):
 b=(json.dumps(value,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(b)<=1048576
 with (D/name).open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert (D/name).read_bytes()==b
 return pin('.orchestration/reports/PM-first-execution-route-20261009-01/'+name)
idxrel='.orchestration/reports/PM-first-execution-route-20261009-01/trial-source-r2-review-inputs.json'
idxpin=pin(idxrel);assert idxpin['bytes']==35901 and idxpin['sha256']=='590f1f947a53a23109d850329dad9003e3dd2c773d0faf58b2ea910a389ec881'
idx=json.loads(read(idxrel));assert len(idx['inputs'])==167
checks=[];drift=[]
for row in idx['inputs']:
 current=pin(row['path']);checks.append(current)
 if current!=row:drift.append({'expected':row,'observed':current})
assert len({x['path'] for x in checks})==167
finalrel='.orchestration/reports/PM-first-execution-route-20261009-01/trial-final-adoption-receipt.json'
finalpin=pin(finalrel);assert finalpin['bytes']==2134 and finalpin['sha256']=='2b90d8151c6be4367812dd98879df1909c2de8a88b0b211791549a93c3d948a7'
final=json.loads(read(finalrel));reviewpins=[]
for key in ['report','handoff']:
 row=final['independentReview'][key];actual=pin(row['path']);assert actual==row;reviewpins.append(actual)
assert final['maxAttempts']==1 and final['retryAllowed'] is False and final['agentExecutionAuthorized'] is False and final['actualQ0Authorized'] is False
for a in [ROOT/'.orchestration/reports',ROOT/'.orchestration',ROOT]:
 s=a.lstat();assert stat.S_ISDIR(s.st_mode) and not(getattr(s,'st_file_attributes',0)&0x400)
evidence='.orchestration/reports/PM-pure-fake-trial-execution-20261009-01'
observations=[]
for rel in [evidence,evidence+'/receipt.json',evidence+'/attempt-reservation.json',evidence+'/prestart-receipt.json']:
 try:
  s=(ROOT/rel).lstat();outcome='PRESENT_NOT_INTERPRETED';size=s.st_size
 except FileNotFoundError:outcome='FILE_NOT_FOUND_CURRENT_OBSERVATION';size=None
 except OSError:outcome='OBSERVATION_ERROR_UNKNOWN';size=None
 observations.append({'path':rel,'observation':outcome,'bytes':size})
receipt={'status':'PASS_PM_SAVED_REPORTED_FAILURE_INTAKE_ONLY' if not drift else 'PM_CURRENT_SOURCE_PIN_DRIFT_OBSERVED_REPORTED_FAILURE_CAUSE_UNKNOWN','user_report':{'source_thread_id':'01a0d49d-f040-7e93-954c-25fcebdae0a8','source_turn_id':'01a11eb6-f712-75e0-9f2b-6a03917e77e2','user_message_id':'01a11eb6-f754-7dc0-951e-e10a222fda0e','exact_text':'WRAPPER_REJECTED_START0_OR_INCOMPLETE_NO_RETRY','direct_user_text_read':True,'ambient_browser_context_excluded':True},'current_index':idxpin,'current_metadata_pins_checked':167,'current_metadata_bytes':sum(x['bytes'] for x in checks),'current_source_pin_drift':drift,'independent_source_review_pair':reviewpins,'historical_final_adoption':finalpin,'artifact_observations':observations,'generic_output_source':{'path':'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2/wrapper.ps1','outer_catch_line':1042,'output_line':1045,'meaning':'REJECTED_START0_OR_INCOMPLETE_BRANCH_UNDISAMBIGUATED','exception_details':'NOT_PUBLISHED_BY_THIS_CATCH'},'reported_wrapper_outcomes':1,'child_start_calls':None,'child_start_state':'UNKNOWN','reservation_consumed':'UNKNOWN','grant_disposition':'REPORTED_ATTEMPT_CLOSED_NO_RETRY_NO_RESET','failure_cause':'UNKNOWN','user_host_powershell_dotnet':'UNKNOWN_NOT_QUERIED','known_runtime3_current_raw_requery':'NOT_RUN','agent_candidate_runtime_fake_execution':'NOT_RUN','actual_fake_test_results':'UNVERIFIED_NO_RECEIPT','source_only_acceptance':'PRESERVED_NOT_REOPENED','actual_q0_authorized':False,'limitations':'Current sequential stored-file identities and absence observations are not execution trace, continuous existence, Start0 proof, grant freshness, or environment recovery evidence'}
outpin=save('reported-r2-failure-intake-receipt.json',receipt)
print(json.dumps({'status':receipt['status'],'receipt':outpin,'pins_checked':167,'pin_drift_count':len(drift),'artifact_observations':observations,'cause':'UNKNOWN','start_calls':'UNKNOWN','reservation_consumed':'UNKNOWN','retry_allowed':False,'candidate_execution_by_PM':'NOT_RUN'},separators=(',',':')))
