"""PM finite saved-data re-entry verification; never imports reviewed source."""
import hashlib
import json
import sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-r2-review-resume-20261009-01'
def main():
    assert Path.cwd()==ROOT
    sys.path.insert(0,str(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'))
    from intake_wrapper import read, pin
    state=json.loads(read(ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'))
    row=state['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
    assert row['status']=='IN_PROGRESS' and row['review_result'] is None and row['revision']=='management-wrapper-preparation-20261008-02'
    assert state['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']['status']=='READY_FOR_REVIEW'
    assert state['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN' and not state['external_user_fake_execution_gate']['user_run_authorized']
    activation=pin(ROOT/row['activation'],dict(bytes=row['activation_bytes'],sha256=row['activation_sha256']))
    indexpin=pin(ROOT/row['review_inputs']['path'],row['review_inputs'])
    index=json.loads(read(ROOT/row['review_inputs']['path']))
    entries=index['inputs']+index['history_context'];assert len(entries)==136 and len({r['path'] for r in entries})==136
    for entry in entries:pin(ROOT/entry['path'],entry)
    assert sum(e['bytes'] for e in entries)==2596234
    outputs=['.orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-wrapper-20261008-02.md','.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-wrapper-20261008-02.md']
    assert all(not (ROOT/p).exists() for p in outputs)
    result=dict(status='PASS_SAVED_REENTRY_SOURCE_PINS_ONLY',activation=activation,index=indexpin,unchanged_inputs=136,input_bytes=2596234,pair_absent=True,review_result=None,source_task='READY_FOR_REVIEW',review_task_saved_status='IN_PROGRESS',app_execution_status='SEPARATE_OBSERVATION_REQUIRED',behavior='NOT_RUN',runtime_authorized=False,actual_model='unverified')
    with (DIR/'entry-receipt.json').open('xb') as f:f.write((json.dumps(result,separators=(',',':'))+'\n').encode())
    print(json.dumps(result,separators=(',',':')))
if __name__=='__main__':main()
