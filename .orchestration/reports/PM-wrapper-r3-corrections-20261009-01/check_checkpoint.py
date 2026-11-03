"""PM final named saved state/report checkpoint; no target source execution."""
import hashlib
import json
import sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-wrapper-r3-corrections-20261009-01'
def main():
    assert Path.cwd()==ROOT
    sys.path.insert(0,str(ROOT/'.venv/Lib/site-packages'));import yaml
    rec=json.loads((ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json').read_bytes())
    shared={n:yaml.safe_load((ROOT/'.orchestration'/n).read_text(encoding='utf-8-sig')) for n in ('PROJECT_STATE.yaml','TASKS.yaml','ACCEPTANCE.yaml')}
    key='q0_management_preparation_20261005';assert all(v[key]==rec for v in shared.values())
    assert json.loads((ROOT/'.orchestration/DECISIONS.md').read_text(encoding='utf-8-sig').split(key+': ',1)[1])==rec
    rows=shared['TASKS.yaml']['tasks'];assert len(rows)==len({r['id'] for r in rows})==66
    assert [p['status'] for p in shared['ACCEPTANCE.yaml']['phases'] if p['phase'] in (1,2)]==['ACCEPTED','ACCEPTED']
    assert shared['PROJECT_STATE.yaml']['current_phase']==3
    prep=rec['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001'];review=rec['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
    assert prep['status']=='IN_PROGRESS' and review['status']=='BLOCKED' and prep['revision']==review['revision']=='management-wrapper-preparation-20261009-03'
    assert [f['id'] for f in prep['required_findings']]==['R08-WRAP-002'] and prep['preserved_source_closures'][0]['status']=='CLOSED_SOURCE_ONLY'
    history=rec['history']['wrapper_source_r2_reviewed_20261009'];assert history['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['status']=='DONE'
    assert history['final_review']['review_result']=='CHANGES_REQUESTED'
    assert rec['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN' and not rec['external_user_fake_execution_gate']['user_run_authorized']
    pair=[DIR/'README.md',ROOT/'.orchestration/handoffs/PM-wrapper-r3-corrections-20261009-01.md'];assert sum(p.stat().st_size for p in pair)<=32768
    marker='Current only002 R3 correction checkpoint'
    note='\n\n'+marker+': R2review adopted001CLOSED_SOURCE_ONLY/002OPEN;03R3IN_PROGRESS/newturn01a11c21-fa1c-7221-ba06-aa19ea522a5c,08nextBLOCKED. See .orchestration/handoffs/PM-wrapper-r3-corrections-20261009-01.md. Prior appstate sections are history;allbehaviorNOT_RUN/gatesclosed.\n'
    groups=[(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01/README.md',ROOT/'.orchestration/handoffs/PM-daytime-resume-20261008-01.md'),(ROOT/'.orchestration/reports/PM-r2-review-resume-20261009-01/README.md',ROOT/'.orchestration/handoffs/PM-r2-review-resume-20261009-01.md')]
    plans=[]
    for group in groups:
        candidate=[]
        for p in group:
            old=p.read_bytes();assert marker not in old.decode('utf-8-sig');candidate.append((p,old,old+note.encode()))
        assert sum(len(d) for p,o,d in candidate)<=32768;plans+=candidate
    for p,o,d in plans:assert p.read_bytes()==o
    for p,o,d in plans:p.write_bytes(d);assert p.read_bytes()==d
    pins=[]
    for p in pair+[ROOT/prep['activation']]:
        data=p.read_bytes();text=data.decode('utf-8-sig');assert not any(l.rstrip()!=l for l in text.splitlines()) and '<<<<<<<' not in text
        pins.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
    result=dict(status='PASS_PM_SAVED_R3_CHECKPOINT_ONLY',common4_equal=True,task_count=66,history_preserved=True,closed_source_only=['R08-WRAP-001'],open=['R08-WRAP-002'],backend='IN_PROGRESS',reviewer_next='BLOCKED',prior_review='DONE_CHANGES_REQUESTED',behavior='NOT_RUN',actual_model='unverified',runtime_authorized=False,pins=pins,prior_pair_bytes=[sum(len(d) for p,o,d in plans[i:i+2]) for i in (0,2)])
    with (DIR/'checkpoint-receipt.json').open('xb') as f:f.write((json.dumps(result,separators=(',',':'))+'\n').encode())
    print(json.dumps(result,separators=(',',':')))
if __name__=='__main__':main()
