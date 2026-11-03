"""PM saved-DATA-only update; no product imports or runtime/query execution."""
import json, os, pathlib, stat, sys, hashlib
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-phase3-resume-20261005-01'
KEY='phase3_resume_20261005'
NAMES=('PROJECT_STATE.yaml','TASKS.yaml','ACCEPTANCE.yaml','DECISIONS.md')
LIMIT=1024*1024
NOTE=b'\n2026-10-05 PM Phase3 resume: approved existing coverage-disclosure correction only; original submissions/history retained; no Q0/runtime/VM/copy/build/final-review activation. Current revision progress follows.\n'
def read(p):
 p=pathlib.Path(os.path.abspath(p)); assert p==ROOT or ROOT in p.parents
 for a in list(reversed(p.parents))+[p]:
  s=a.lstat(); assert not stat.S_ISLNK(s.st_mode) and not (getattr(s,'st_file_attributes',0)&0x400)
 s=p.stat(); assert stat.S_ISREG(s.st_mode) and s.st_size<=LIMIT
 with p.open('rb') as f:
  opened=os.fstat(f.fileno()); data=f.read(LIMIT+1); end=os.fstat(f.fileno())
 after=p.stat()
 sig=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns)
 assert sig(s)==sig(opened)==sig(end)==sig(after) and len(data)<=LIMIT
 return data
def main():
 assert pathlib.Path.cwd()==ROOT
 sys.path.insert(0,str(ROOT/'.venv/Lib/site-packages'))
 import yaml
 raw=read(DIR/'resume-record.json').rstrip(b'\r\n'); assert b'\n' not in raw and b'\r' not in raw
 record=json.loads(raw); assert isinstance(record,dict)
 line=KEY.encode()+b': '+raw+b'\n'
 bdir=DIR/'before'; bdir.mkdir(exist_ok=True)
 plans=[]; seen=[]
 for n in NAMES:
  p=ROOT/'.orchestration'/n; current=read(p); before=bdir/n
  if not before.exists():
   if n.endswith('.yaml'): assert KEY not in yaml.safe_load(current.decode('utf-8-sig'))
   with before.open('xb') as f: f.write(current)
  baseline=read(before)
  prefix=baseline+(b'' if baseline.endswith(b'\n') else b'\n')
  if n.endswith('.yaml'):
   old=yaml.safe_load(baseline.decode('utf-8-sig')); live=yaml.safe_load(current.decode('utf-8-sig'))
   if KEY in live:
    prev=live.pop(KEY); seen.append(prev)
    assert current.startswith(prefix) and len(current[len(prefix):].splitlines())==1
   else: assert current==baseline
   assert old==live
   result=prefix+line
  else:
   assert current==baseline or current.startswith(baseline+NOTE)
   if current!=baseline:
    tail=current[len(baseline+NOTE):]; assert tail.startswith(KEY.encode()+b': ') and len(tail.splitlines())==1
    seen.append(json.loads(tail[len(KEY)+2:]))
   result=baseline+NOTE+line
  assert len(result)<=LIMIT; plans.append((p,current,result))
 if seen: assert len(seen)==4 and all(x==seen[0] for x in seen)
 for p,current,result in plans: assert read(p)==current
 for p,current,result in plans:
  temp=p.with_name(p.name+'.phase3-resume-pm.tmp')
  assert not temp.exists()
  with temp.open('xb') as f: f.write(result); f.flush(); os.fsync(f.fileno())
  assert read(p)==current; os.replace(temp,p); assert read(p)==result
 for n in NAMES[:3]:
  d=yaml.safe_load(read(ROOT/'.orchestration'/n).decode('utf-8-sig')); assert d.pop(KEY)==record
  assert d==yaml.safe_load(read(bdir/n).decode('utf-8-sig'))
 print(json.dumps({'status':'PASS','scope':'SAVED_DATA_APPEND_ONLY','task_ids_unchanged':True,'all_previous_fields_unchanged':True,'hashes':{n:hashlib.sha256(read(ROOT/'.orchestration'/n)).hexdigest() for n in NAMES}},separators=(',',':')))
if __name__=='__main__': main()
