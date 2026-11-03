"""PM final review saved-byte intake only; no reviewed-source execution."""
import hashlib
import json
import os
from pathlib import Path
import stat
ROOT=Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'
CACHE={}
def read(path):
    path=Path(os.path.abspath(path));assert ROOT in path.parents
    for ancestor in [path,*path.parents]:
        info=ancestor.lstat();assert not stat.S_ISLNK(info.st_mode) and not (getattr(info,'st_file_attributes',0)&0x400)
    s=path.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
    before=hashlib.sha256(path.read_bytes()).hexdigest()
    with path.open('rb') as file:
        a=os.fstat(file.fileno());data=file.read(1048577);b=os.fstat(file.fileno())
    c=path.stat();after=hashlib.sha256(path.read_bytes()).hexdigest()
    sig=lambda v:(v.st_dev,v.st_ino,v.st_size,v.st_mtime_ns)
    assert sig(s)==sig(a)==sig(b)==sig(c) and before==after==hashlib.sha256(data).hexdigest()
    data.decode('utf-8','strict')
    if path in CACHE:assert CACHE[path]==data
    CACHE[path]=data;return data
def check(path,sha,size):
    data=read(ROOT/path);assert len(data)==size and hashlib.sha256(data).hexdigest()==sha
    return dict(path=path,sha256=sha,bytes=size)
def main():
    assert Path.cwd()==ROOT
    indexpin=check('.orchestration/reports/PM-daytime-resume-20261008-01/wrapper-review-inputs-20261008-01.json','2ab504eeafe550ea043de2b1ae8df3c623cbeac7044ba463fbe8d83e22f09edb',21453)
    index=json.loads(CACHE[ROOT/indexpin['path']]);rows=index['inputs']+index['history_context']
    assert len(rows)==len({p['path'] for p in rows})==106
    for row in rows:check(row['path'],row['sha256'],row['bytes'])
    assert sum(p['bytes'] for p in rows)==1933604
    report=check('.orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-wrapper-20261008-01.md','079fc2a5d58ed482bfddb7afabb4b85c99b83bc3e1c06a31c9d115bf023ade1c',18346)
    handoff=check('.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-wrapper-20261008-01.md','e227dc273ea31bc3be95d8495f0d034f927186ddd72262727f3719f10fb22695',6022)
    assert report['bytes']+handoff['bytes']==24368<=32768
    findings=[dict(id='R08-WRAP-001',priority='P1',status='OPEN',scope='Exact typed/unique scoped and retained inputs + independent golden/source/digest binding'),
              dict(id='R08-WRAP-002',priority='P2',status='OPEN',scope='Bounded recursive decoded-string/key privacy normalization including escaping variants')]
    receipt=dict(status='PASS_PM_EXACT_REVIEW_PAIR_INTAKE_ONLY',revision='management-wrapper-preparation-20261008-01',report=report,handoff=handoff,
        pair_bytes=24368,frozen_source_inputs_unchanged=106,frozen_source_input_bytes=1933604,index=indexpin,
        review_result='CHANGES_REQUESTED',findings=findings,user_command_readiness='NO_GO_NOT_AUTHORIZED',
        source_behavior='NOT_RUN',runtime_authorized=False,limitations='Sequential saved data integrity only, not atomic/hardlink/continuous confinement or source behavior')
    path=DIR/'wrapper-review-final-intake.json';assert not path.exists()
    data=(json.dumps(receipt,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert len(data)<=32768
    for p,before in CACHE.items():assert read(p)==before
    with path.open('xb') as file:file.write(data);file.flush();os.fsync(file.fileno())
    assert path.read_bytes()==data
    print(json.dumps(dict(receipt=receipt,receipt_sha256=hashlib.sha256(data).hexdigest(),receipt_bytes=len(data)),separators=(',',':')))
if __name__=='__main__':main()
