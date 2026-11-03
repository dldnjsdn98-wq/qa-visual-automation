"""Exact named NEW contract saved-data intake; no target parsing/execution."""
import hashlib,json,os,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
D=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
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
def save(name,obj):
 with (D/name).open('xb') as f:f.write((json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode())
assert pathlib.Path.cwd()==ROOT
new=['docs/architecture/pure-fake-trial-admission-20261009-01.md','.orchestration/reports/ARCH-DESKTOP-Q0-SPEC-001-02-pure-fake-trial-20261009-01.md','.orchestration/handoffs/ARCH-DESKTOP-Q0-SPEC-001-02-pure-fake-trial-20261009-01.md']
sources=new+['AGENTS.md','docs/prompts/08_reviewer.md','.orchestration/handoffs/ARCH-DESKTOP-Q0-SPEC-001-pure-fake-trial-20261009-01.md','.orchestration/handoffs/PM-first-execution-route-20261009-01.md','.orchestration/reports/PM-first-execution-route-20261009-01/user-conditional-trial-authority.json','.orchestration/reports/PM-first-execution-route-20261009-01/known-launcher-inputs.json','.orchestration/reports/PM-first-execution-route-20261009-01/intake-receipt.json','docs/architecture/q0-management-admission-amendment-r2.md']
pkg='.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-case-binding-20261009-01/'
sources += [pkg+x for x in ['preflight.py','wrapper.ps1','wrapper-inputs.json','README.md']]
pins=[pin(x) for x in sources]
assert pins[0]['bytes']<=8192 and sum(x['bytes'] for x in pins[1:3])<=16384
assert pins[0]['bytes']==8161 and pins[0]['sha256']=='78daff199a30ca83ff07961c8a85f1aa83d9ab1161c9bd4a7f6367a13f990a6b'
assert pins[1]['bytes']==10056 and pins[1]['sha256']=='6548db2f5e31bc05e837b96af25768ea4385c6c5f081ec5f31440f528fa49c57'
assert pins[2]['bytes']==6172 and pins[2]['sha256']=='6edc2d2a3ffdd27d9c0c3d5189a58809d14d4c4a1fd14f02096c1e98b31bf46a'
assert len({x['path'] for x in pins})==15
authority=json.loads(read(sources[7]));assert pin(authority['approved_packet']['path'])==authority['approved_packet']
old=json.loads(read('.orchestration/reports/PM-first-execution-route-20261009-01/review-inputs.json'))
oldpins={x['path']:x for x in old['inputs']}
for row in pins[-4:]:assert row==oldpins[row['path']]
index={'schema':'pm-finite-trial-clause-review-inputs/1','revision':'pure-fake-trial-admission-20261009-01','inputs':pins,'input_count':15,'input_bytes':sum(x['bytes'] for x in pins),'scope':'NEW_CONDITIONAL_POLICY_CLAUSE_ONLY_OLD_ACCEPTANCE_PRESERVED','runtime_authorized':False}
save('contract-review-inputs.json',index)
receipt={'status':'PASS_PM_NAMED_CONTRACT_SAVED_DATA_INTAKE_ONLY','index':pin('.orchestration/reports/PM-first-execution-route-20261009-01/contract-review-inputs.json'),'new_publications':pins[:3],'unchanged_candidate_gate_sources':4,'independent_contract_review':'PENDING','candidate_execution':'NOT_RUN','runtime_authorized':False,'limitation':'Integrity only; normative judgment requires independent08review/PMadoption'}
save('contract-intake-receipt.json',receipt);print(json.dumps(receipt,separators=(',',':')))
