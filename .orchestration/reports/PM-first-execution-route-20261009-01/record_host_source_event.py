"""PM event receipt and expected-value state patch for named saved data only."""
import hashlib,json,pathlib,stat,sys
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
assert pathlib.Path.cwd()==ROOT and len(sys.argv)==2
def read(p):
 assert p.is_absolute() and ROOT in p.parents and '..' not in p.parts
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&0x400)
 s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
 b=p.read_bytes();t=p.stat();assert(s.st_ino,s.st_size,s.st_mtime_ns)==(t.st_ino,t.st_size,t.st_mtime_ns)
 b.decode('utf-8-sig');return b
def pin(p):
 b=read(p);return dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):
 b=(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(b)<=1048576
 with p.open('xb') as f:f.write(b)
 assert read(p)==b;return pin(p)
event=json.loads(read(ROOT/sys.argv[1]));name=event['name'];assert name.replace('-','').isalnum()
for x in event.get('checks',[]):assert pin(ROOT/x['path'])==x,x['path']
r=json.loads(read(ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'))
assert r['external_user_fake_execution_gate']['actual_q0_authorized'] is False
assert r['host_errors_proposal_20261009']['execution_authorized'] is False
receipt=dict(event['receipt']);receipt['event_input']=pin(ROOT/sys.argv[1]);receipt['checked_pins']=event.get('checks',[])
rp=save(DIR/(name+'-receipt.json'),receipt)
def replace(v):
 if v=='$EVENT_RECEIPT_PIN':return rp
 if isinstance(v,dict):return {k:replace(x) for k,x in v.items()}
 if isinstance(v,list):return [replace(x) for x in v]
 return v
ops=[]
for item in event['operations']:
 keys=item['keys'];d=r
 for k in keys[:-1]:d=d[k]
 ops.append(dict(keys=keys,expected=d.get(keys[-1]),value=replace(item['value'])))
pp=save(DIR/(name+'-state.patch.json'),dict(operations=ops))
print(json.dumps(dict(status='PASS_PM_NAMED_SAVED_EVENT_PREPARED',receipt=rp,patch=pp)))
