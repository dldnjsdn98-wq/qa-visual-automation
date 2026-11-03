"""Saved-data packet includes current03 activation as an explicit authority input."""
import hashlib,json,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
def read(p):
    assert ROOT in p.parents
    for a in (p,*p.parents):
        s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not getattr(s,'st_file_attributes',0)&0x400
    s=p.stat();b=p.read_bytes();t=p.stat();assert stat.S_ISREG(s.st_mode) and (s.st_ino,s.st_size,s.st_mtime_ns)==(t.st_ino,t.st_size,t.st_mtime_ns)
    b.decode('utf-8-sig',errors='strict');return b
raw=read(DIR/'source-rereview-inputs-20261006-02-final.json')
assert hashlib.sha256(raw).hexdigest()=='9993c556e67e1ce6ad18c5d8d089a81b4ee28c8f246d636786818cf80a016b47' and len(raw)==11673
obj=json.loads(raw);assert len(obj['inputs'])==59
rel='.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-management-source-corrections-20261006-02.md'
b=read(ROOT/rel);assert len(b)==9222 and hashlib.sha256(b).hexdigest()=='f8ebcc138dbb6b2b62b4d1218730d5e7e38d1ffffaae275a52cd5250447ab38b'
obj['inputs'].append({'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
obj['input_bytes']=sum(i['bytes'] for i in obj['inputs']);assert obj['input_bytes']==1019769
assert len(obj['inputs'])==len({i['path'] for i in obj['inputs']})==60
obj['packet_note']='Complete60 pins runner correction manifest and current03 activation explicitly; preliminary58/59 manifests retained, never dispatched. Inputs and ownreviewoutput have separate caps; no runtime envelope or execution authority. Future binding includes all55runnerinputs.'
data=(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert obj['input_bytes']+len(data)<=1048576
with (DIR/'source-rereview-inputs-20261006-02-complete.json').open('xb') as f:f.write(data)
print(json.dumps({'status':'PASS','scope':'COMPLETE_STATIC_REREVIEW_PACKET','files':60,'input_bytes':obj['input_bytes'],'manifest_bytes':len(data),'total_bytes':obj['input_bytes']+len(data),'sha256':hashlib.sha256(data).hexdigest(),'source_execution':False},separators=(',',':')))
