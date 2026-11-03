"""Saved checkpoint consistency/preservation only; no reviewed-source execution."""
import json,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-exact-cases-intake-20261009-01'
def main():
    sys.path.insert(0,str(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'))
    from intake_wrapper import read,pin
    sys.path.insert(0,str(ROOT/'.venv/Lib/site-packages'))
    import yaml
    r=json.loads(read(ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'))
    for name in ('PROJECT_STATE.yaml','TASKS.yaml','ACCEPTANCE.yaml'):
        doc=yaml.safe_load(read(ROOT/'.orchestration'/name).decode('utf-8-sig'))
        assert doc['q0_management_preparation_20261005']==r
        if name=='TASKS.yaml':assert len(doc['tasks'])==len({t['id'] for t in doc['tasks']})==66
    lines=read(ROOT/'.orchestration/DECISIONS.md').decode('utf-8-sig').splitlines()
    assert json.loads(next(line.split(': ',1)[1] for line in lines if line.startswith('q0_management_preparation_20261005: ')))==r
    index=json.loads(read(DIR/'review-inputs.json'));assert len(index['inputs'])==30
    for p in index['inputs']:pin(ROOT/p['path'],p)
    integrity=json.loads(read(ROOT/'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-exact-cases-20261009-01/publication-integrity.json'))
    mapped={p['original_path']:p for p in index['snapshot_mapping']}
    for p in integrity['authorityAndReadContext']:
        checked=mapped.get(p['path'],p);got=pin(ROOT/checked['path'])
        assert got['bytes']==p['bytes'] and got['sha256']==p['sha256']
    assert r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']['status']=='READY_FOR_REVIEW'
    assert r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['status']=='IN_PROGRESS'
    assert r['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN'
    assert r['external_user_fake_execution_gate']['user_run_authorized'] is False
    assert all(row['status']=='DONE' and row['review_result']=='ACCEPTED' for row in r['history']['wrapper_r3_accepted_rows_20261009'].values())
    pair=sum(len(read(p)) for p in (DIR/'README.md',ROOT/'.orchestration/handoffs/PM-exact-cases-intake-20261009-01.md'));assert pair<=32768
    result=dict(status='PASS_PM_SAVED_CHECKPOINT_ONLY',common4_equal=True,task_count=66,unchanged_review_paths=30,exact_readtime_context_mapping=5,accepted_source_history_preserved=True,owner03='READY_FOR_REVIEW',reviewer08='IN_PROGRESS',pm_pair_bytes=pair,behavior='NOT_RUN',runtime_authorized=False)
    with (DIR/'checkpoint-receipt.json').open('xb') as f:f.write((json.dumps(result,separators=(',',':'))+'\n').encode())
    print(json.dumps(result,separators=(',',':')))
if __name__=='__main__':main()
