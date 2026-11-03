"""PM saved-data delivery bookkeeping only."""
import json,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-wrapper-r3-acceptance-20261009-01'
def main():
    sys.path.insert(0,str(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'))
    from intake_wrapper import read,pin
    path=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
    raw=read(path);r=json.loads(raw);delivery=json.loads(read(DIR/'constant-provenance-delivery.json'))
    assert delivery['result']['isError'] is False
    for target in (r['static_case_readiness_20261009'],r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']):
        row=target['constant_provenance_addendum'] if 'constant_provenance_addendum' in target else target['scope_addendum']
        assert row['delivery']=='NOT_SENT'
        row.update(delivery=delivery['delivery'],delivery_receipt=pin(DIR/'constant-provenance-delivery.json'),owner_adoption='NOT_OBSERVED',completion='NOT_OBSERVED')
    assert read(path)==raw
    with path.open('wb') as f:f.write((json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n').encode())
    print(json.dumps(dict(status='PASS_DELIVERY_ONLY_RECORDED',owner_adoption='NOT_OBSERVED',runtime_authorized=False)))
if __name__=='__main__':main()
