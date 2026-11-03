"""Independent PM saved-byte publication intake only; no source evaluation."""
import hashlib,json,pathlib,stat
R=pathlib.Path('C:/Dev/qa-visual-automation');D=R/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
def read(p):
    p=R/p if not isinstance(p,pathlib.Path) else p
    assert R in p.parents
    for a in(p,*p.parents):
        s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not getattr(s,'st_file_attributes',0)&0x400
    s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
    b=p.read_bytes();t=p.stat();assert(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns)
    b.decode('utf-8-sig',errors='strict');return b
pin=json.loads(read(D/'review-final-pins-20261008-01.json'))
assert pin['verdict'] in ('ACCEPTED','CHANGES_REQUESTED') and pin['scope']=='RESIDUAL003_STATIC_SOURCE_ONLY'
mp=D/'source-rereview-inputs-20261006-03.json';mb=read(mp);assert len(mb)==11485 and hashlib.sha256(mb).hexdigest()=='a734cece2840e10f04f5e502b7f5dd78e1ed1ecf6003ce2950ffbaf429232e88'
m=json.loads(mb);assert len(m['inputs'])==58 and sum(i['bytes'] for i in m['inputs'])+len(mb)==1046176
for i in m['inputs']:
    b=read(i['path']);assert len(b)==i['bytes'] and hashlib.sha256(b).hexdigest()==i['sha256'],i['path']
stem='REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-management-source-20261006-03';total=0
for kind in('report','handoff'):
    i=pin[kind];assert i['path']=='.orchestration/'+('reports' if kind=='report' else 'handoffs')+'/'+stem+'.md'
    b=read(i['path']);assert len(b)==i['bytes'] and hashlib.sha256(b).hexdigest()==i['sha256'];total+=len(b)
assert 0<total<=32768
out={'status':'PASS_SAVED_FINAL_PUBLICATION_NOT_LOGICAL_ADOPTION','input_pins_checked':58,'review_manifest_sha256':hashlib.sha256(mb).hexdigest(),'final_pair':pin,'pair_bytes':total,'behavior':'NOT_RUN','phase_acceptance_changed':False,'limitations':'Sequential byte consistency/nonreparse only; no atomic file ownership/hardlink guarantee; source judgment requires PM complete report read/adoption'}
data=(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')
with(D/'review-final-intake-20261008-01.json').open('xb') as f:f.write(data)
print(json.dumps(out,separators=(',',':')))
