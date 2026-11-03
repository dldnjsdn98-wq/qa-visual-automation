"""PM records owner-reported progress, not independent source verification."""
import json
import os
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-wrapper-r3-corrections-20261009-01';RECORD=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
def main():
    assert Path.cwd()==ROOT
    old=RECORD.read_bytes();rec=json.loads(old);progress=json.loads((DIR/'owner-start-progress.json').read_bytes());row=rec['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']
    assert row['status']=='IN_PROGRESS' and row['revision']==progress['revision'] and rec['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['status']=='BLOCKED'
    assert row['required_findings'][0]['id']=='R08-WRAP-002' and row['preserved_source_closures'][0]['status']=='CLOSED_SOURCE_ONLY'
    row['owner_start_progress']=progress;row['implementation_progress']='Owneractualstart fully read assignedinputs;finitehistory30/673699 OWNER_REPORTED;localized002source/declarations/seals preparation;finalsourceNOT_OBSERVED'
    data=(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(data)<=1048576
    tmp=RECORD.with_name('record.wrapper-r3-owner-progress-pm.tmp');assert not tmp.exists()
    with tmp.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
    assert RECORD.read_bytes()==old;os.replace(tmp,RECORD);assert RECORD.read_bytes()==data
    print(json.dumps(dict(status='PASS_SAVED_OWNER_PROGRESS_ONLY',backend='IN_PROGRESS',reviewer='BLOCKED',formal_source_submission='NOT_OBSERVED',behavior='NOT_RUN')))
if __name__=='__main__':main()
