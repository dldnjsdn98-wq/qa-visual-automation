"""PM saved-data manifest and NEW destination check, no target source execution."""
import hashlib,json,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
def read(p):
    for a in (p,*p.parents):
        s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not getattr(s,'st_file_attributes',0)&0x400
    s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
    b=p.read_bytes();t=p.stat();assert (s.st_ino,s.st_size,s.st_mtime_ns)==(t.st_ino,t.st_size,t.st_mtime_ns)
    b.decode('utf-8-sig',errors='strict');return b
old=read(DIR/'source-review-inputs-01.json')
assert hashlib.sha256(old).hexdigest()=='f66f7835708505e8a954339a67ad219fe1da47e8db93e1a6f40e1a8ee2c15eb8'
inputs=json.loads(old)['inputs']
for item in inputs:
    b=read(ROOT/item['path']);assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']
name='REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-management-source-20261005-01.md'
for prefix,size,sha in [('reports',28607,'d931e5929e2f15a4d2eb4a1552f8d42aaebffeb07bdf81095b25898a72952319'),('handoffs',4052,'c63536a20fa5edd06ed6a097d08d8f987d6185c5f54326905c7f1e6ea1dd1801')]:
    rel='.orchestration/'+prefix+'/'+name;b=read(ROOT/rel)
    assert len(b)==size and hashlib.sha256(b).hexdigest()==sha
    inputs.append({'path':rel,'sha256':sha,'bytes':size})
stem='PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-management-20261006-02'
claims=['.orchestration/reports/'+stem+'/', '.orchestration/reports/'+stem+'.md','.orchestration/handoffs/'+stem+'.md']
for rel in claims:
    p=ROOT/rel;assert not p.exists() and not p.is_symlink()
    for a in p.parents:
        s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not getattr(s,'st_file_attributes',0)&0x400
obj={'scope':'STATIC_CORRECTION_INPUTS_ONLY_NO_EXECUTION','revision':'management-implementation-20261006-02','inputs':inputs,'input_bytes':sum(i['bytes'] for i in inputs),'new_owner03_claims':claims,'behavior':'NOT_RUN','actual_q0':'NO_GO'}
data=(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')
assert len(inputs)==55 and obj['input_bytes']+len(data)<=1048576
out=DIR/'correction-inputs-20261006-02.json'
with out.open('xb') as f:f.write(data)
print(json.dumps({'status':'PASS','files':55,'input_bytes':obj['input_bytes'],'manifest_bytes':len(data),'total_bytes':obj['input_bytes']+len(data),'manifest_sha256':hashlib.sha256(data).hexdigest(),'new_claims_absent':True,'behavior':'NOT_RUN'},separators=(',',':')))
