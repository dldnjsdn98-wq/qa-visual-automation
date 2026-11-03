"""PM saved source byte/text identities and exact reviewed diff application only."""
import hashlib,json,pathlib,re,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
assert pathlib.Path.cwd()==ROOT
def read(p,cap=1048576):
 assert ROOT in p.parents
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&0x400)
 s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=cap
 b=p.read_bytes();t=p.stat();assert(s.st_ino,s.st_size,s.st_mtime_ns)==(t.st_ino,t.st_size,t.st_mtime_ns)
 b.decode('utf-8-sig');return b
def pin(p,cap=1048576):
 b=read(p,cap);return dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def check(x):assert pin(ROOT/x['path'])==x,x['path']
old=json.loads(read(DIR/'reported-r2-failure-intake-receipt.json'));check(old['current_index']);idx=json.loads(read(ROOT/old['current_index']['path']))
assert len(idx['inputs'])==167 and sum(x['bytes'] for x in idx['inputs'])==3622635
for x in [*idx['inputs'],*old['independent_source_review_pair'],old['historical_final_adoption']]:check(x)
proposal=json.loads(read(DIR/'host-errors-r2-proposal-adoption-receipt.json'))
assert proposal['findings']==[] and proposal['resolved']==['R08-HOST-01','R08-HOST-02']
for x in [*proposal['owner_artifacts'],proposal['report'],proposal['handoff']]:check(x)
ref=ROOT/'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2/wrapper.ps1'
assert pin(ref)==dict(path=ref.relative_to(ROOT).as_posix(),bytes=69305,sha256='f69225b5f7c146d7b242a22f15337a0062a0c6e1e3b564677006ec3c02672bde')
patch=read(ROOT/proposal['owner_artifacts'][0]['path']).decode('utf-8-sig').replace('\r\n','\n').splitlines()
headers=[i for i,line in enumerate(patch) if line.startswith('@@ ')]
assert len(headers)==16
old_lines=read(ref).decode('utf-8-sig').replace('\r\n','\n').splitlines(keepends=True)
output=[];old_cursor=0;delta=0
for j,i in enumerate(headers):
 m=re.fullmatch(r'@@ -(\d+),(\d+) \+(\d+),(\d+) @@',patch[i]);assert m
 a,ac,b,bc=map(int,m.groups());assert b==a+delta and a-1>=old_cursor
 body=patch[i+1:headers[j+1] if j+1<len(headers) else len(patch)]
 while body and body[-1]=='':body.pop()
 assert all(line and line[0] in ' +-' for line in body)
 old_hunk=[line[1:]+'\n' for line in body if line[0] in ' -']
 new_hunk=[line[1:]+'\n' for line in body if line[0] in ' +']
 assert len(old_hunk)==ac and len(new_hunk)==bc
 assert old_lines[a-1:a-1+ac]==old_hunk
 output.extend(old_lines[old_cursor:a-1]);output.extend(new_hunk);old_cursor=a-1+ac;delta+=bc-ac
output.extend(old_lines[old_cursor:]);assert delta==112
stem='PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-host-errors-source-20261009-01'
wrapper=ROOT/'.orchestration/reports'/stem/'wrapper.ps1';candidate=read(wrapper,98304)
assert candidate.decode('utf-8-sig').replace('\r\n','\n')==''.join(output)
report=pin(ROOT/'.orchestration/reports'/(stem+'.md'));handoff=pin(ROOT/'.orchestration/handoffs'/(stem+'.md'))
assert report['bytes']+handoff['bytes']<=24576
for p in [wrapper,ROOT/report['path'],ROOT/handoff['path']]:assert read(p)==read(p)
receipt=dict(status='PASS_PM_EXACT_APPLIED_WRAPPER_SAVED_TEXT_AND_PIN_INTAKE_ONLY',wrapper=pin(wrapper),report=report,handoff=handoff,pair_bytes=report['bytes']+handoff['bytes'],reviewed_patch=proposal['owner_artifacts'][0],source_input_count=167,source_input_bytes=3622635,source_drift=[],historical_source_and_review_preserved=True,proposal_preserved=True,hunks=16,net_lines=112,normalized_applied_text_matches_reviewed_patch=True,candidate_execution='NOT_RUN',candidate_syntax='NOT_RUN',behavior_tests=0,source_only_authorized=True,user_run_authorized=False,actual_q0_authorized=False,limitations='Saved text and file identities only; whole owner evidence and external final seals still required; no host/syntax/behavior/containment proof')
out=DIR/'host-errors-applied-source-intake-receipt.json';raw=(json.dumps(receipt,ensure_ascii=False,separators=(',',':'))+'\n').encode()
with out.open('xb') as f:f.write(raw)
assert read(out)==raw
print(json.dumps(dict(receipt=pin(out),intake=receipt)))
