"""PM saved-data intake only. Never import or execute candidate code."""
import hashlib,json,os,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
OUT=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
PKG='.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-case-binding-20261009-01'
OLD='.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261009-03'
def read(rel):
 p=ROOT/rel
 assert p.is_absolute() and ROOT in p.parents and '..' not in p.parts
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not (getattr(s,'st_file_attributes',0)&0x400)
 s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
 with p.open('rb') as f:
  a=os.fstat(f.fileno());b=f.read(1048577);z=os.fstat(f.fileno())
 t=p.stat();sig=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns)
 assert sig(s)==sig(a)==sig(z)==sig(t) and len(b)<=1048576
 return b
def pairs(items):
 d={}
 for k,v in items:assert k not in d;d[k]=v
 return d
def decode(b):return json.loads(b.decode('utf-8'),object_pairs_hook=pairs)
def pin(rel):
 b=read(rel);return {'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(name,value):
 with (OUT/name).open('xb') as f:f.write((json.dumps(value,ensure_ascii=False,separators=(',',':'))+'\n').encode())
def main():
 assert pathlib.Path.cwd()==ROOT
 integrity_pin=pin(PKG+'/publication-integrity.json')
 assert integrity_pin['bytes']==32217 and integrity_pin['sha256']=='fe4514511dc41af4aec5b5baf899a6be608745b7770545e4c70e6dab4fc66a4d'
 data=decode(read(integrity_pin['path']))
 rows=data['outputs'];assert len(rows)==25
 assert sum(x['bytes'] for x in rows)==720333
 unique={}
 for row in rows+data['coreInputPins']+data['currentAuthorityPins']+data['historyContextPins']+[integrity_pin]:
  expected={k:row[k] for k in ('path','bytes','sha256')}
  assert pin(row['path'])==expected,row['path']
  if row['path'] in unique:assert unique[row['path']]==expected
  unique[row['path']]=expected
 assert len(unique)==121 and sum(x['bytes'] for x in unique.values())==2599186
 assert len(data['sourceBindings'])==22
 changed={'preflight.py','wrapper.ps1','README.md','coverage.json','static-cases.json','expected-case-inventory.json'}
 preserved=[]
 for row in data['sourceBindings']:
  if row['name'] not in changed:
   assert read(PKG+'/'+row['name'])==read(OLD+'/'+row['name']);preserved.append(row['name'])
 assert len(preserved)==16
 assert read(PKG+'/expected-case-inventory.json')==read('.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-exact-cases-20261009-01/expected-case-inventory.json')
 m=decode(read(PKG+'/wrapper-inputs.json'))
 assert m['executionStatus']=='STATIC_PREPARATION_ONLY'
 assert m['runtime']['status']=='UNVERIFIED' and m['runtime']['transitiveClosureComplete'] is False
 assert m['fixedLaunch']['userCommandActivated'] is False and m['fixedLaunch']['retryAllowed'] is False
 budgets=data['budgets'];assert budgets['corePacket']==1046180<=1048576 and budgets['authorityPacket']==64031<=65536
 assert sum(x['bytes'] for x in rows)+integrity_pin['bytes']==752550<=1048576
 index={'schema':'pm-case-binding-review-inputs/1','revision':'management-static-case-binding-20261009-01','inputs':list(unique.values()),'input_count':121,'input_bytes':2599186,'scope':'CHANGED_CONSUMER_SOURCE_REVIEW_ONLY_BEHAVIOR_NOT_RUN','runtime_authorized':False}
 save('review-inputs.json',index)
 receipt={'status':'PASS_PM_EXACT_SAVED_DATA_INTAKE_ONLY','date_kst':'2026-10-09','input_count':121,'input_bytes':2599186,'package_pair_bytes':752550,'preserved_source_leaves':preserved,'core_packet':1046180,'authority_packet':64031,'index':pin('.orchestration/reports/PM-first-execution-route-20261009-01/review-inputs.json'),'integrity':integrity_pin,'candidate_execution':'NOT_RUN','independent_consumer_review':'PENDING','runtime_authorized':False,'limitation':'Sequential saved-file checks only; no behavioral/atomicity/containment proof'}
 save('intake-receipt.json',receipt)
 print(json.dumps(receipt,separators=(',',':')))
if __name__=='__main__':main()
