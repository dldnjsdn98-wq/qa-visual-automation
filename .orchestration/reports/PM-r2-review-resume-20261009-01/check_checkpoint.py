"""PM current saved checkpoint consistency, no reviewed-source behavior."""
import hashlib
import json
import sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-r2-review-resume-20261009-01'
def main():
    assert Path.cwd()==ROOT
    sys.path.insert(0,str(ROOT/'.venv/Lib/site-packages'));import yaml
    record=json.loads((ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json').read_bytes())
    shared={n:yaml.safe_load((ROOT/'.orchestration'/n).read_text(encoding='utf-8-sig')) for n in ('PROJECT_STATE.yaml','TASKS.yaml','ACCEPTANCE.yaml')}
    key='q0_management_preparation_20261005';assert all(v[key]==record for v in shared.values())
    assert json.loads((ROOT/'.orchestration/DECISIONS.md').read_text(encoding='utf-8-sig').split(key+': ',1)[1])==record
    phases=shared['ACCEPTANCE.yaml']['phases'];assert [p['status'] for p in phases if p['phase'] in (1,2)]==['ACCEPTED','ACCEPTED']
    assert shared['PROJECT_STATE.yaml']['current_phase']==3
    assert len(shared['TASKS.yaml']['tasks'])==66
    pair=[DIR/'README.md',ROOT/'.orchestration/handoffs/PM-r2-review-resume-20261009-01.md']
    marker='R2 remaining-review checkpoint 2026-10-09'
    oldpair=[ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01/README.md',ROOT/'.orchestration/handoffs/PM-daytime-resume-20261008-01.md']
    note='\n\n'+marker+': prior08appturn completed historicalaudit only, R2finalpair absent; existing08 remaining review resumed/newturn01a11c10-a860-7831-860c-59a988d26523 actualinProgress/errornull. No reviewer outgoing messages. Current exact checkpoint: .orchestration/handoffs/PM-r2-review-resume-20261009-01.md; original source pins unchanged,001002OPEN/allbehaviorNOT_RUN/gatesclosed. Earlier appstate snapshots retained as history.\n'
    plans=[]
    for p in oldpair:
        old=p.read_bytes();assert marker not in old.decode('utf-8-sig');plans.append((p,old,old+note.encode()))
    assert sum(len(d) for p,o,d in plans)<=32768 and sum(p.stat().st_size for p in pair)<=32768
    for p,o,d in plans:assert p.read_bytes()==o
    for p,o,d in plans:p.write_bytes(d);assert p.read_bytes()==d
    pins=[]
    for p in pair+[ROOT/'.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-wrapper-r2-resume-20261009-01.md']:
        d=p.read_bytes();s=d.decode('utf-8-sig');assert not any(l.rstrip()!=l for l in s.splitlines()) and '<<<<<<<' not in s;pins.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=len(d),sha256=hashlib.sha256(d).hexdigest()))
    result=dict(status='PASS_PM_SAVED_CHECKPOINT_ONLY',common4_equal=True,task_count=66,phase1='ACCEPTED',phase2='ACCEPTED',current_phase=3,old_pair_bytes=sum(len(d) for p,o,d in plans),new_pair_bytes=sum(p.stat().st_size for p in pair),source_behavior='NOT_RUN',pins=pins)
    with (DIR/'checkpoint-receipt.json').open('xb') as f:f.write((json.dumps(result,separators=(',',':'))+'\n').encode())
    print(json.dumps(result,separators=(',',':')))
if __name__=='__main__':main()
