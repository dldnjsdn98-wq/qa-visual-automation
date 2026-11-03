"""Save directly supplied partial human clue, without host query or attribution."""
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
clue=dict(status='SAVED_DIRECT_HUMAN_PARTIAL_EXISTING_WINDOW_LABEL_CLUE_ONLY',source='Direct user reply in current PM conversation',question_item_id='["request_user_input_async","call_fe5a88eceae241f590f34d42227f6461",0]',exact_answer='dows PowerShe',observation='Partial recalled label; not full transcript or runtime interrogation',interpretation='Consistent with Windows PowerShell label, not confirmed host edition/version/loaded APIs',host_edition='UNVERIFIED_PARTIAL_CLUE',host_version='UNKNOWN',original_exception='UNKNOWN',failure_cause='UNKNOWN',child_start_calls=None,reservation_consumed='UNKNOWN',existing_analysis='03 report describes conditional standard Windows PowerShell5.1/.NET Framework mismatch for modern hashing/JSON APIs; this clue does not prove version, actual branch or cause',new_command_requested=False,new_query_executed=False,candidate_execution='NOT_RUN',retry_allowed=False,reset_allowed=False,prior_independent_intake_scope='Preserved; this new clue was not an input to historical review and is not independently verified')
cp=save(DIR/'reported-result-manual-host-clue-receipt.json',clue)
r=json.loads(read(ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'));ops=[]
def op(keys,value):
 d=r
 for k in keys[:-1]:d=d[k]
 ops.append(dict(keys=keys,expected=d.get(keys[-1]),value=value))
assert r['external_user_fake_execution_gate']['user_run_authorized'] is False
op(['first_execution_route_20261009','manual_host_clue'],cp)
op(['pure_fake_trial_gate_20261009','manual_host_clue'],cp)
op(['next'],'Static analysis and independent intake complete. Direct partial existing-window clue dows PowerShe is consistent with Windows PowerShell but edition/version/loaded APIs and cause remain unverified. No more user action required for intake. Fresh diagnostics/repair/execution requires separate concrete scope; no command/retry/grant/reset activated.')
pp=save(DIR/'reported-result-manual-host-clue.patch.json',dict(operations=ops))
print(json.dumps(dict(status='PASS_PARTIAL_CLUE_SAVED_ONLY',receipt=cp,patch=pp,cause='UNKNOWN',candidate_execution='NOT_RUN')))
