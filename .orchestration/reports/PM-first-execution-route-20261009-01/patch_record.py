"""Apply explicit expected-value PM bookkeeping patch, never target execution."""
import hashlib,json,os,pathlib,sys,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
P=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
assert pathlib.Path.cwd()==ROOT and len(sys.argv)==2
def read(p):
 assert p.is_absolute() and ROOT in p.parents and '..' not in p.parts
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&0x400)
 assert p.stat().st_size<=1048576
 return p.read_bytes()
q=ROOT/sys.argv[1];patch=json.loads(read(q));raw=read(P);r=json.loads(raw)
assert r['external_user_fake_execution_gate']['actual_q0_authorized'] is False
for op in patch['operations']:
 d=r
 for k in op['keys'][:-1]:d=d[k]
 k=op['keys'][-1]
 if 'expected' in op:assert d.get(k)==op['expected'],op['keys']
 d[k]=op['value']
new=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode()
assert len(new)<=1048576 and read(P)==raw
before=q.with_suffix('.before.json')
with before.open('xb') as f:f.write(raw)
temp=q.with_suffix('.next.json')
with temp.open('xb') as f:f.write(new);f.flush();os.fsync(f.fileno())
os.replace(temp,P);assert read(P)==new
print(json.dumps({'status':'PASS_EXPLICIT_SAVED_DATA_PATCH_ONLY','patch':str(q.relative_to(ROOT)),'record_sha256':hashlib.sha256(new).hexdigest(),'actual_q0_authorized':r['external_user_fake_execution_gate']['actual_q0_authorized']}))
