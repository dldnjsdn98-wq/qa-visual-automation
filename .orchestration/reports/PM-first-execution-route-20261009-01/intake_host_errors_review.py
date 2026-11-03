"""Exact saved identities for new proposal review; no verdict inference/runtime."""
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
draft=json.loads(read(DIR/'host-errors-draft-intake-receipt.json'))
for x in draft['artifacts']:check(x)
dispatch=json.loads(read(DIR/'host-errors-proposal-review-dispatch-receipt.json'));check(dispatch['activation']);check(dispatch['owner_intake'])
stem='REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-host-errors-proposal-20261009-01'
report=pin(ROOT/'.orchestration/reports'/(stem+'.md'));handoff=pin(ROOT/'.orchestration/handoffs'/(stem+'.md'));assert report['bytes']+handoff['bytes']<=16384
receipt=dict(status='PASS_PM_EXACT_NEW_PROPOSAL_REVIEW_PAIR_IDENTITIES_ONLY',report=report,handoff=handoff,pair_bytes=report['bytes']+handoff['bytes'],source_input_count=167,source_input_bytes=3622635,source_drift=[],owner_artifacts=draft['artifacts'],review_activation=dispatch['activation'],owner_intake=dispatch['owner_intake'],candidate_execution='NOT_RUN',source_correction_authorized=False,user_run_authorized=False,limitation='Whole pair and external final seals/verdict require separate PM evaluation; not approval or candidate test')
b=(json.dumps(receipt,ensure_ascii=False,separators=(',',':'))+'\n').encode();out=DIR/'host-errors-review-pair-intake-receipt.json'
with out.open('xb') as f:f.write(b)
assert read(out)==b
print(json.dumps(dict(receipt=pin(out),intake=receipt)))
