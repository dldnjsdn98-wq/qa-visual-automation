"""Exact saved-file metadata intake only; never import or execute candidate."""
import hashlib,json,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
assert pathlib.Path.cwd()==ROOT
def read(p):
 assert ROOT in p.parents and '..' not in p.parts
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&0x400)
 s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
 b=p.read_bytes();t=p.stat();assert (s.st_ino,s.st_size,s.st_mtime_ns)==(t.st_ino,t.st_size,t.st_mtime_ns)
 b.decode('utf-8-sig');return b
def pin(p):
 b=read(p);return dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def check(x):
 p=ROOT/x['path'];a=pin(p);assert a==x,(a,x);return a
intake_pin=dict(path='.orchestration/reports/PM-first-execution-route-20261009-01/reported-r2-failure-intake-receipt.json',bytes=2988,sha256='8adbdb3be0e23bd5adc437cdb3ebe439d9493b111e26184cef8ef720286f6e41')
check(intake_pin);intake=json.loads(read(ROOT/intake_pin['path']))
check(intake['current_index']);index=json.loads(read(ROOT/intake['current_index']['path']))
inputs=[check(x) for x in index['inputs']]
assert len(inputs)==167 and sum(x['bytes'] for x in inputs)==3622635
for x in [*intake['independent_source_review_pair'],intake['historical_final_adoption']]:check(x)
pairs=[]
for owner,stem in [('03','PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2-reported-outcome-analysis-20261009-01'),('08','REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-r2-reported-outcome-intake-20261009-01')]:
 report=pin(ROOT/'.orchestration/reports'/(stem+'.md'));handoff=pin(ROOT/'.orchestration/handoffs'/(stem+'.md'))
 assert report['bytes']+handoff['bytes']<=16384
 pairs.append(dict(owner=owner,report=report,handoff=handoff,pair_bytes=report['bytes']+handoff['bytes']))
receipt=dict(status='PASS_PM_SAVED_PAIR_IDENTITIES_AND_PRIOR_PINS_ONLY',input_count=167,input_bytes=3622635,source_drift=[],pairs=pairs,reported_wrapper_outcomes=1,failure_cause='UNKNOWN',child_start_calls=None,reservation_consumed='UNKNOWN',grant_disposition='REPORTED_ATTEMPT_CLOSED_NO_RETRY_NO_RESET',candidate_execution='NOT_RUN',actual_fake_results='UNVERIFIED_NO_RECEIPT',actual_q0_authorized=False,limitation='Saved-file identity check only; whole prose and final external seals must be separately compared before adoption')
out=DIR/'reported-result-pairs-intake-receipt.json'
b=(json.dumps(receipt,ensure_ascii=False,separators=(',',':'))+'\n').encode()
with out.open('xb') as f:f.write(b)
assert read(out)==b
print(json.dumps(dict(receipt=pin(out),intake=receipt),ensure_ascii=False))
