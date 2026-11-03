"""PM saved-byte preservation and checkpoint consistency, not product tests."""
import json,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-wrapper-r3-acceptance-20261009-01'
def main():
    assert Path.cwd()==ROOT
    sys.path.insert(0,str(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'))
    from intake_wrapper import read,pin
    sys.path.insert(0,str(ROOT/'.venv/Lib/site-packages'))
    import yaml
    record=json.loads(read(ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'))
    for name in ('PROJECT_STATE.yaml','TASKS.yaml','ACCEPTANCE.yaml'):
        doc=yaml.safe_load(read(ROOT/'.orchestration'/name).decode('utf-8-sig'))
        assert doc['q0_management_preparation_20261005']==record
        if name=='TASKS.yaml':assert len(doc['tasks'])==len({row['id'] for row in doc['tasks']})==66
    text=read(ROOT/'.orchestration/DECISIONS.md').decode('utf-8-sig')
    rows=[line for line in text.splitlines() if line.startswith('q0_management_preparation_20261005: ')]
    assert len(rows)==1 and json.loads(rows[0].split(': ',1)[1])==record
    index=json.loads(read(ROOT/'.orchestration/reports/PM-wrapper-r3-intake-20261009-01/review-inputs.json'))
    entries=index['inputs']+index['history_context'];assert len(entries)==119
    for row in entries:pin(ROOT/row['path'],row)
    intake=json.loads(read(DIR/'intake-receipt.json'))
    for name in ('report','handoff','index'):pin(ROOT/intake[name]['path'],intake[name])
    historical=record['history']['wrapper_r3_accepted_rows_20261009']
    assert all(row['status']=='DONE' and row['review_result']=='ACCEPTED' for row in historical.values())
    assert record['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']['status']=='IN_PROGRESS'
    assert record['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['status']=='BLOCKED'
    assert record['external_user_fake_execution_gate']['user_run_authorized'] is False
    assert record['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN'
    pin(ROOT/'AGENTS.md',dict(bytes=11071,sha256='7435c8025eff810c1278d24081cdb87a1d700d2971e16160d9109b7ef2e3ed3a'))
    current=pin(DIR/'README.md');handoff=pin(ROOT/'.orchestration/handoffs/PM-wrapper-r3-acceptance-20261009-01.md')
    assert current['bytes']+handoff['bytes']<=32768
    result=dict(status='PASS_SAVED_DATA_CHECKPOINT_ONLY',records_equal=True,task_count=66,unchanged_frozen_paths=119,accepted_wrapper_history_preserved=True,role03='IN_PROGRESS',role08='BLOCKED',pm_pair_bytes=current['bytes']+handoff['bytes'],policy_unchanged=True,behavior='NOT_RUN',runtime_authorized=False)
    with (DIR/'checkpoint-check-receipt.json').open('xb') as f:f.write((json.dumps(result,separators=(',',':'))+'\n').encode())
    print(json.dumps(result,separators=(',',':')))
if __name__=='__main__':main()
