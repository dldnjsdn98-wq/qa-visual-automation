"""Pin the runner's own correction manifest in the final saved-data review packet."""
import hashlib,json,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
def read(p):
    assert ROOT in p.parents
    for a in (p,*p.parents):
        s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not getattr(s,'st_file_attributes',0)&0x400
    s=p.stat();b=p.read_bytes();t=p.stat()
    assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576 and (s.st_ino,s.st_size,s.st_mtime_ns)==(t.st_ino,t.st_size,t.st_mtime_ns)
    b.decode('utf-8-sig',errors='strict');return b
first=read(DIR/'source-rereview-inputs-20261006-02.json')
assert len(first)==11241 and hashlib.sha256(first).hexdigest()=='e62fd924911ceadc01234c685c750c1fb222ae5005c5b4e5e5bb6e83f504139a'
obj=json.loads(first);assert len(obj['inputs'])==58
rel='.orchestration/reports/PM-q0-management-preparation-20261005-01/correction-inputs-20261006-02.json'
b=read(ROOT/rel);assert len(b)==10586 and hashlib.sha256(b).hexdigest()=='c1db4db71fde34246cd28523ae075dbd2697cf9e6773e11a02e431218a4b6303'
obj['inputs'].append({'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
obj['input_bytes']=sum(i['bytes'] for i in obj['inputs']);assert obj['input_bytes']==1010547
assert len(obj['inputs'])==len({i['path'] for i in obj['inputs']})==59
obj['packet_note']='Final59 adds the runner-read correction manifest itself; preliminary58manifest preserved. Future execution binding requires all55runnerinputs even though oldsource contents are excluded from duplicate source audit.'
data=(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')
assert obj['input_bytes']+len(data)<=1048576
with (DIR/'source-rereview-inputs-20261006-02-final.json').open('xb') as f:f.write(data)
print(json.dumps({'status':'PASS','scope':'FINAL_SAVED_DATA_REVIEW_MANIFEST','files':59,'input_bytes':obj['input_bytes'],'manifest_bytes':len(data),'total_bytes':obj['input_bytes']+len(data),'sha256':hashlib.sha256(data).hexdigest(),'source_execution':False},separators=(',',':')))
