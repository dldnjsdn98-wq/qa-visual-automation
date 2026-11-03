"""PM saved-data exact unapplied patch intake. No patch application/code parsing."""
import hashlib,json,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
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
def check(x):assert pin(ROOT/x['path'])==x,x['path']
ir=DIR/'reported-r2-failure-intake-receipt.json';check(dict(path=ir.relative_to(ROOT).as_posix(),bytes=2988,sha256='8adbdb3be0e23bd5adc437cdb3ebe439d9493b111e26184cef8ef720286f6e41'))
intake=json.loads(read(ir));check(intake['current_index']);idx=json.loads(read(ROOT/intake['current_index']['path']))
assert len(idx['inputs'])==167 and sum(x['bytes'] for x in idx['inputs'])==3622635
for x in [*idx['inputs'],*intake['independent_source_review_pair'],intake['historical_final_adoption']]:check(x)
stem='PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-host-errors-draft-20261009-01'
artifacts=[pin(ROOT/'.orchestration/reports'/(stem+'.patch')),pin(ROOT/'.orchestration/reports'/(stem+'.md')),pin(ROOT/'.orchestration/handoffs'/(stem+'.md'))]
total=sum(x['bytes'] for x in artifacts);assert total<=24576
# Named proposed source path only, no directory enumeration or creation.
target=ROOT/'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-host-errors-source-20261009-01'
try:target.lstat();observation='EXISTS_CURRENT_OBSERVATION_UNEXPECTED_PENDING_REVIEW'
except FileNotFoundError:observation='FILE_NOT_FOUND_CURRENT_OBSERVATION'
receipt=dict(status='PASS_PM_EXACT_UNAPPLIED_PROPOSAL_SAVED_IDENTITIES_ONLY',revision='host-errors-unapplied-change-proposal-20261009-01',artifacts=artifacts,total_bytes=total,source_input_count=167,source_input_bytes=3622635,source_drift=[],proposed_source_path_observation=observation,patch_applied=False,source_correction_authorized=False,candidate_execution='NOT_RUN',actual_q0_authorized=False,reported_trial='CLOSED_NO_RETRY_NO_RESET_CAUSE_START_RESERVATION_UNKNOWN',limitation='Saved identities and current observations only. Whole prose/diff/context and owner final seals separately required; no syntax/behavior/fit/permission proof.')
b=(json.dumps(receipt,ensure_ascii=False,separators=(',',':'))+'\n').encode();out=DIR/'host-errors-draft-intake-receipt.json'
with out.open('xb') as f:f.write(b)
assert read(out)==b
print(json.dumps(dict(receipt=pin(out),intake=receipt)))
