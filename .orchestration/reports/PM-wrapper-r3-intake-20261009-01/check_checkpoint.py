"""PM named saved checkpoint checks; no reviewed-source execution."""
import hashlib
import json
import sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-wrapper-r3-intake-20261009-01'
def main():
    assert Path.cwd()==ROOT
    sys.path.insert(0,str(ROOT/'.venv/Lib/site-packages'));import yaml
    rec=json.loads((ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json').read_bytes())
    shared={n:yaml.safe_load((ROOT/'.orchestration'/n).read_text(encoding='utf-8-sig')) for n in ('PROJECT_STATE.yaml','TASKS.yaml','ACCEPTANCE.yaml')}
    key='q0_management_preparation_20261005';assert all(v[key]==rec for v in shared.values())
    assert json.loads((ROOT/'.orchestration/DECISIONS.md').read_text(encoding='utf-8-sig').split(key+': ',1)[1])==rec
    tasks=shared['TASKS.yaml']['tasks'];assert len(tasks)==len({t['id'] for t in tasks})==66
    assert [p['status'] for p in shared['ACCEPTANCE.yaml']['phases'] if p['phase'] in (1,2)]==['ACCEPTED','ACCEPTED'] and shared['PROJECT_STATE.yaml']['current_phase']==3
    prep=rec['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001'];review=rec['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
    assert prep['status']=='READY_FOR_REVIEW' and review['status']=='IN_PROGRESS'
    assert prep['revision']==review['revision']=='management-wrapper-preparation-20261009-03'
    assert prep['pm_intake']['total_not_run']==101 and prep['pm_intake']['total_wire_not_run']==16
    assert prep['preserved_source_closures'][0]['status']=='CLOSED_SOURCE_ONLY' and prep['required_findings'][0]['status']=='OPEN'
    assert rec['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN' and not rec['external_user_fake_execution_gate']['user_run_authorized']
    pair=[DIR/'README.md',ROOT/'.orchestration/handoffs/PM-wrapper-r3-intake-20261009-01.md'];assert sum(p.stat().st_size for p in pair)<=32768
    previous=[ROOT/'.orchestration/reports/PM-wrapper-r3-corrections-20261009-01/README.md',ROOT/'.orchestration/handoffs/PM-wrapper-r3-corrections-20261009-01.md']
    marker='R3 formal source intake and new independent review — current'
    note='\n\n'+marker+': formalR3intake840f18/all119pins/16leafpreservation,03READY_FOR_REVIEW andnew08IN_PROGRESS actualturn01a11c38-3f34-7db2-befc-bfeb2f49f2d9. Currentcheckpoint .orchestration/handoffs/PM-wrapper-r3-intake-20261009-01.md;001sourceclosed/002OPEN/101cases16wireNOT_RUN/allruntimegatesclosed. Earlier IN_PROGRESS03/BLOCKED08/formalsourceNOT_OBSERVED notes are history.\n'
    plans=[]
    for p in previous:
        old=p.read_bytes();assert marker not in old.decode('utf-8-sig');plans.append((p,old,old+note.encode()))
    assert sum(len(d) for p,o,d in plans)<=32768
    for p,o,d in plans:assert p.read_bytes()==o
    for p,o,d in plans:p.write_bytes(d);assert p.read_bytes()==d
    pins=[]
    for p in pair+[ROOT/review['activation']]:
        data=p.read_bytes();text=data.decode('utf-8-sig');assert not any(l.rstrip()!=l for l in text.splitlines()) and '<<<<<<<' not in text
        pins.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
    result=dict(status='PASS_PM_SAVED_R3_REVIEW_CHECKPOINT_ONLY',common4_equal=True,task_count=66,history_preserved=True,backend='READY_FOR_REVIEW',reviewer='IN_PROGRESS',closed_source_only=['R08-WRAP-001'],open=['R08-WRAP-002'],declarations_not_run=101,wire_not_run=16,behavior='NOT_RUN',actual_model='unverified',runtime_authorized=False,current_pair_bytes=sum(p.stat().st_size for p in pair),previous_pair_bytes=sum(len(d) for p,o,d in plans),pins=pins)
    with (DIR/'checkpoint-receipt.json').open('xb') as f:f.write((json.dumps(result,separators=(',',':'))+'\n').encode())
    print(json.dumps(result,separators=(',',':')))
if __name__=='__main__':main()
