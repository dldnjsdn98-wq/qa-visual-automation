"""PM finite saved source provenance clarification; no target evaluation."""
import json,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-wrapper-r3-acceptance-20261009-01'
def main():
    assert Path.cwd()==ROOT
    sys.path.insert(0,str(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'))
    from intake_wrapper import read,pin
    path=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
    raw=read(path);r=json.loads(raw)
    assert r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']['status']=='IN_PROGRESS'
    idx=json.loads(read(ROOT/'.orchestration/reports/PM-wrapper-r3-intake-20261009-01/review-inputs.json'))
    source='.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261009-03/observation.py'
    expected=next(row for row in idx['inputs'] if row['path']==source)
    sourcepin=pin(ROOT/source,expected)
    text=read(ROOT/source).decode('utf-8').splitlines()
    assert text[10].startswith('FULL_KEYS={') and text[11].startswith('REJECTION_KEYS={')
    addendum=pin(ROOT/'.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-exact-cases-constants-20261009-01.md')
    decision=dict(status='FINITE_IN_SCOPE_READONLY_PROVENANCE_CLARIFICATION',source=sourcepin,semantic_lines=[11,12],registration_sites=['test_observation.py:129','test_observation.py:190'],addendum=addendum,plaintext_check='26c12a/exit0',no_target_evaluation=True,runtime_authorized=False,delivery='NOT_SENT',no_duplicate_assignment=True)
    with (DIR/'record-before-constant-provenance.json').open('xb') as f:f.write(raw)
    r['static_case_readiness_20261009']['constant_provenance_addendum']=decision
    r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']['scope_addendum']=decision
    assert read(path)==raw
    with path.open('wb') as f:f.write((json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n').encode())
    print(json.dumps(decision,separators=(',',':')))
if __name__=='__main__':main()
