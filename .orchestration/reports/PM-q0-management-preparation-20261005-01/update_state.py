"""PM exact saved-data update; baseline preservation and only named task revision changes."""
import copy,hashlib,json,os,pathlib,re,stat,sys
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
KEY='q0_management_preparation_20261005'
NAMES=('PROJECT_STATE.yaml','TASKS.yaml','ACCEPTANCE.yaml','DECISIONS.md')
LEGACY_NOTE=b'\n2026-10-05 PM direct human Q0 management-admission preparation choice confirmed. Existing66IDs reused for genuinely new revision;old accepted evidence retained;only02 amendment active,dependent review/preparation blocked;no actualquery/security/VM/copy/build.\n'
NOTE=b'\n2026-10-05 PM direct human Q0 management-admission preparation choice confirmed. Existing66IDs reused for genuinely new revision;old accepted evidence retained;current stage/dependencies follow this exact record;no actualquery/security/VM/copy/build.\n'
def read(p):
 p=pathlib.Path(os.path.abspath(p));assert p==ROOT or ROOT in p.parents
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not (getattr(s,'st_file_attributes',0)&0x400)
 s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
 with p.open('rb') as f:
  a=os.fstat(f.fileno());data=f.read(1048577);b=os.fstat(f.fileno())
 c=p.stat();sig=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns)
 assert sig(s)==sig(a)==sig(b)==sig(c) and len(data)<=1048576
 return data
def main():
 assert pathlib.Path.cwd()==ROOT
 sys.path.insert(0,str(ROOT/'.venv/Lib/site-packages'))
 import yaml
 raw=read(DIR/'record.json').rstrip(b'\r\n');assert b'\n' not in raw and b'\r' not in raw
 record=json.loads(raw);ids=set(record['tasks']);assert ids=={'ARCH-DESKTOP-Q0-SPEC-001','REVIEW-DESKTOP-Q0-SPEC-001','PREP-DESKTOP-ISOLATION-CAPABILITY-001','REVIEW-DESKTOP-ISOLATION-PREPARATION-001'}
 line=KEY.encode()+b': '+raw+b'\n'
 bdir=DIR/'before';bdir.mkdir(exist_ok=True)
 plans=[];previous=[]
 for n in NAMES:
  p=ROOT/'.orchestration'/n;cur=read(p);bp=bdir/n
  if not bp.exists():
   if n.endswith('.yaml'):assert KEY not in yaml.safe_load(cur.decode('utf-8-sig'))
   with bp.open('xb') as f:f.write(cur)
  base=read(bp)
  if n.endswith('.yaml'):
   original=yaml.safe_load(base.decode('utf-8-sig'));now=yaml.safe_load(cur.decode('utf-8-sig'))
   if KEY in now:
    prior=now.pop(KEY);previous.append(prior);expectedprior=copy.deepcopy(original)
    if n=='PROJECT_STATE.yaml':expectedprior.update(prior.get('project_state_updates',{}))
    if n=='TASKS.yaml':
     for row in expectedprior['tasks']:
      if row['id'] in ids:
       if prior.get('row_review_result_updates') and 'review_result' in row:
        row['prior_review_result_20261005']=row['review_result'];row['review_result']=prior['tasks'][row['id']].get('review_result')
       row['status']=prior['tasks'][row['id']]['status'];row['prior_status_20261005']= 'DONE';row['current_revision_20261005']=prior['tasks'][row['id']].get('revision',prior['revision'])
    assert now==expectedprior
   else:assert cur==base
   body=base
   if n=='PROJECT_STATE.yaml':
    updates=record.get('project_state_updates',{});assert set(updates) in ({'current_milestone','blocked_tasks'},{'current_milestone','blocked_tasks','active_roles','waiting_roles'})
    for key,value in updates.items():
     pattern=rb'^'+key.encode()+rb':[\s\S]*?(?=^[A-Za-z_][A-Za-z0-9_]*:|\Z)'
     matches=list(re.finditer(pattern,body,re.M));assert len(matches)==1
     replacement=yaml.safe_dump({key:value},sort_keys=False,allow_unicode=True).encode('utf-8')
     match=matches[0];body=body[:match.start()]+replacement+body[match.end():]
   if n=='TASKS.yaml':
    for tid in ids:
     pattern=rb'(^- id: '+re.escape(tid.encode())+rb'\r?\n)([\s\S]*?)(?=^- id: |\Z)'
     m=re.search(pattern,body,re.M);assert m
     block=m.group(0);status=record['tasks'][tid]['status'];assert status in ['READY','IN_PROGRESS','READY_FOR_REVIEW','BLOCKED','DONE']
     assert len(re.findall(rb'^  status: DONE\r?$',block,re.M))==1
     changed=re.sub(rb'^  status: DONE\r?$',('  status: '+status+'\n  prior_status_20261005: DONE\n  current_revision_20261005: '+record['tasks'][tid].get('revision',record['revision'])).encode(),block,count=1,flags=re.M)
     oldrow=next(x for x in original['tasks'] if x['id']==tid)
     if record.get('row_review_result_updates') and 'review_result' in oldrow:
      matches=list(re.finditer(rb'^  review_result:.*\r?$',changed,re.M));assert len(matches)==1
      value=record['tasks'][tid].get('review_result');assert value in (None,'ACCEPTED','CHANGES_REQUESTED')
      fields={'review_result':value,'prior_review_result_20261005':oldrow['review_result']}
      replacement=b''.join(b'  '+l+b'\n' for l in yaml.safe_dump(fields,sort_keys=False).encode().splitlines()).rstrip(b'\n')
      mrev=matches[0];changed=changed[:mrev.start()]+replacement+changed[mrev.end():]
     body=body[:m.start()]+changed+body[m.end():]
   result=body+(b'' if body.endswith(b'\n') else b'\n')+line
   parsed=yaml.safe_load(result.decode('utf-8-sig'));assert parsed.pop(KEY)==record
   expected=copy.deepcopy(original)
   if n=='PROJECT_STATE.yaml':expected.update(record['project_state_updates'])
   if n=='TASKS.yaml':
    for row in expected['tasks']:
     if row['id'] in ids:
      if record.get('row_review_result_updates') and 'review_result' in row:
       row['prior_review_result_20261005']=row['review_result'];row['review_result']=record['tasks'][row['id']].get('review_result')
      row.update(status=record['tasks'][row['id']]['status'],prior_status_20261005='DONE',current_revision_20261005=record['tasks'][row['id']].get('revision',record['revision']))
    assert len(expected['tasks'])==len({x['id'] for x in expected['tasks']})==66
    assert next(x for x in expected['tasks'] if x['id']=='PROOF-DESKTOP-EXPORT-001')['status']=='BLOCKED'
   assert parsed==expected
  else:
   assert cur==base or cur.startswith(base+NOTE) or cur.startswith(base+LEGACY_NOTE)
   if cur!=base:
    note=NOTE if cur.startswith(base+NOTE) else LEGACY_NOTE
    tail=cur[len(base+note):];assert tail.startswith(KEY.encode()+b': ') and len(tail.splitlines())==1
    previous.append(json.loads(tail[len(KEY)+2:]))
   result=base+NOTE+line
  assert len(result)<=1048576;plans.append((p,cur,result))
 if previous:assert len(previous)==4 and all(x==previous[0] for x in previous)
 for p,cur,result in plans:assert read(p)==cur
 for p,cur,result in plans:
  temp=p.with_name(p.name+'.q0-management-pm.tmp');assert not temp.exists()
  with temp.open('xb') as f:f.write(result);f.flush();os.fsync(f.fileno())
  assert read(p)==cur;os.replace(temp,p);assert read(p)==result
 for n in NAMES[:3]:assert yaml.safe_load(read(ROOT/'.orchestration'/n).decode('utf-8-sig'))[KEY]==record
 print(json.dumps({'status':'PASS','scope':'SAVED_DATA_NAMED_REVISION_ONLY','task_count':66,'old_accepted_evidence_preserved':True,'records_equal':True,'sha256':{n:hashlib.sha256(read(ROOT/'.orchestration'/n)).hexdigest() for n in NAMES}},separators=(',',':')))
if __name__=='__main__':main()
