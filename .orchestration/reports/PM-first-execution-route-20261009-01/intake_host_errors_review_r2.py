"""PM exact saved new r2 review pair and retained proposal/source pins."""
import hashlib,json,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
assert pathlib.Path.cwd()==ROOT
def read(p):
 assert ROOT in p.parents
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&0x400)
 s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
 b=p.read_bytes();t=p.stat();assert (s.st_ino,s.st_size,s.st_mtime_ns)==(t.st_ino,t.st_size,t.st_mtime_ns)
 b.decode('utf-8-sig');return b
def pin(p):
 b=read(p);return dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def check(x):assert pin(ROOT/x['path'])==x,x['path']
old=json.loads(read(DIR/'reported-r2-failure-intake-receipt.json'));check(old['current_index']);idx=json.loads(read(ROOT/old['current_index']['path']))
assert len(idx['inputs'])==167 and sum(x['bytes'] for x in idx['inputs'])==3622635
for x in [*idx['inputs'],*old['independent_source_review_pair'],old['historical_final_adoption']]:check(x)
r1=json.loads(read(DIR/'host-errors-review-pair-intake-receipt.json'))
for x in [*r1['owner_artifacts'],r1['report'],r1['handoff']]:check(x)
r2=json.loads(read(DIR/'host-errors-r2-draft-intake-receipt.json'))
for x in r2['artifacts']:check(x)
dispatch=json.loads(read(DIR/'host-errors-r2-review-dispatch-receipt.json'));check(dispatch['activation']);check(dispatch['owner_adoption'])
stem='REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-host-errors-proposal-20261009-01-r2'
report=pin(ROOT/'.orchestration/reports'/(stem+'.md'));handoff=pin(ROOT/'.orchestration/handoffs'/(stem+'.md'));total=report['bytes']+handoff['bytes'];assert total<=16384
receipt=dict(status='PASS_PM_EXACT_R2_PROPOSAL_REVIEW_PAIR_SAVED_IDENTITIES_ONLY',report=report,handoff=handoff,pair_bytes=total,r2_owner_artifacts=r2['artifacts'],r1_owner_and_review_preserved=True,source_input_count=167,source_input_bytes=3622635,source_drift=[],review_activation=dispatch['activation'],owner_adoption=dispatch['owner_adoption'],candidate_execution='NOT_RUN',source_correction_authorized=False,user_run_authorized=False,limitation='Whole pair verdict and owner external final seals separately required; no candidate test/source application proof')
b=(json.dumps(receipt,ensure_ascii=False,separators=(',',':'))+'\n').encode();out=DIR/'host-errors-r2-review-pair-intake-receipt.json'
with out.open('xb') as f:f.write(b)
assert read(out)==b
print(json.dumps(dict(receipt=pin(out),intake=receipt)))
