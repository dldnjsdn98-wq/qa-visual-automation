"""PM saved-byte review intake and finite residual003 correction inputs."""
import hashlib,json,pathlib,re,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
def read(rel):
    p=ROOT/rel;assert ROOT in p.parents
    for a in (p,*p.parents):
        s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not getattr(s,'st_file_attributes',0)&0x400
    s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
    b=p.read_bytes();t=p.stat();assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns)
    b.decode('utf-8-sig',errors='strict');return b
rel='.orchestration/reports/PM-q0-management-preparation-20261005-01/source-rereview-inputs-20261006-02-complete.json'
raw=read(rel);assert len(raw)==11934 and hashlib.sha256(raw).hexdigest()=='43832fd4d5f15bc2f7e995165a814f275d26dc66d4c8916e439f1342f823611d'
old=json.loads(raw);assert len(old['inputs'])==60
for i in old['inputs']:
    b=read(i['path']);assert len(b)==i['bytes'] and hashlib.sha256(b).hexdigest()==i['sha256'],i['path']
stem='REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-management-source-20261006-02'
newpins=[];texts={}
for prefix,sha,size in [('reports','4cbb1d831bbdcacfebc86406c0e8bdc4057308e7226ad90cfda769978c25d87a',28827),('handoffs','774461dc822eaf0a3bf22e633ea86bd93fd3f82c1be2b5cdf2b112e7902d20ac',3827)]:
    rel='.orchestration/'+prefix+'/'+stem+'.md';b=read(rel);assert len(b)==size and hashlib.sha256(b).hexdigest()==sha
    newpins.append({'path':rel,'bytes':size,'sha256':sha});texts[prefix]=b.decode('utf-8')
assert sum(i['bytes'] for i in newpins)==32654<=32768
assert '**Canonical source review_result: CHANGES_REQUESTED.**' in texts['reports']
assert '**Qualifying user fake guide: NO_GO for the current revision.**' in texts['reports']
rows={m.group(1):m.group(2) for m in re.finditer(r'^\|\s*(00[1-9]|010)\b[^|]*\|\s*([^|]*)\|',texts['reports'],re.M)}
assert len(rows)==10 and 'OPEN' in rows['003'] and all('CLOSED_SOURCE_ONLY' in v for k,v in rows.items() if k!='003')
assert 'C01 metadata advisory is CLOSED_SOURCE_ONLY' in texts['reports'] and 'DECLARATION_ONLY' in texts['reports']
excluded={'.orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-management-source-20261005-01.md','.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-management-source-20261005-01.md','.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-management-source-corrections-20261006-02.md'}
assert len([i for i in old['inputs'] if i['path'] in excluded])==3
inputs=[dict(i) for i in old['inputs'] if i['path'] not in excluded]+newpins
assert len(inputs)==len({i['path'] for i in inputs})==59
inputbytes=sum(i['bytes'] for i in inputs);assert inputbytes==1010542
ownerstem='PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-management-20261006-03'
claims=['.orchestration/reports/'+ownerstem+'/', '.orchestration/reports/'+ownerstem+'.md','.orchestration/handoffs/'+ownerstem+'.md']
for rel in claims:
    p=ROOT/rel;assert not p.exists() and not p.is_symlink()
    for a in p.parents:
        s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not getattr(s,'st_file_attributes',0)&0x400
obj={'scope':'STATIC_RESIDUAL003_CORRECTION_ONLY','revision':'management-implementation-20261006-03','inputs':inputs,'input_bytes':inputbytes,'new_owner03_claims':claims,'history_policy':'Originalcomplete60 inputs allcheckedandpreserved; replace historicalr1reviewpair with latest r2reviewpair; omit old03activation from currentinputpacket, newactivation is separate authority. Nine source closures preserved, residual003only.','closed_source_only':['001','002','004','005','006','007','008','009','010'],'open':['003'],'C01':'CLOSED_SOURCE_ONLY','behavior':'NOT_RUN','actual_q0':'NO_GO','user_fake_guide':'NO_GO_CURRENT_REVISION'}
data=(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert inputbytes+len(data)<=1048576
with (DIR/'correction-inputs-20261006-03.json').open('xb') as f:f.write(data)
print(json.dumps({'status':'PASS','scope':'FINAL_R2_SOURCE_REVIEW_SAVED_PAIR_INTAKE','review_pair_bytes':32654,'old60pins_preserved':True,'closed_source_only':9,'open_P1':'003','C01':'CLOSED_SOURCE_ONLY','new_claims_absent':True,'correction_files':59,'correction_input_bytes':inputbytes,'correction_manifest_bytes':len(data),'correction_total_bytes':inputbytes+len(data),'correction_manifest_sha256':hashlib.sha256(data).hexdigest(),'behavior':'NOT_RUN'},separators=(',',':')))
