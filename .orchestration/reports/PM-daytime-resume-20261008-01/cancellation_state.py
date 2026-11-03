"""PM static-scope saved metadata only, never reviewed wrapper execution."""
import hashlib
import json
import os
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
RECORD=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
def main():
    assert Path.cwd()==ROOT
    old=RECORD.read_bytes();rec=json.loads(old)
    row=rec['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']
    assert row['revision']=='management-wrapper-preparation-20261008-01' and row['status']=='IN_PROGRESS'
    path='.orchestration/reports/PM-daytime-resume-20261008-01/wrapper-cancellation-scope.md'
    raw=(ROOT/path).read_bytes();raw.decode('utf-8','strict')
    scope=dict(path=path,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),decision='APPROVED_FINITE_STATIC_IMPLEMENTATION_CHOICE_ONLY',
        external_harness_monotonic_target_ms=30000,owned_single_child_cancel_requests_max=1,postrequest_observation_target_ms=5000,
        stdout_json_and_newline_bytes_max=196608,stderr_bytes_max=16384,receipt_bytes_max=32768,evidence_bytes_max=1048576,
        no_guarantee='Clock targets/source bounds NOT actual hard stop/wholeprovider guarantee; timeout or output failure cannot PASS',
        management_model_25s_30s_unchanged=True,execution_authorized=False,delivery='SEND_SUCCEEDED_EXISTING03_CONTINUATION_REPLY; not duplicate assignment',actual='NOT_RUN')
    assert 'wrapper_cancellation_source_scope' not in row
    row['wrapper_cancellation_source_scope']=scope
    rec['operational_control_20261008']['wrapper_cancellation_source_scope']=scope
    rec['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['future_review_addendum']=path
    assert rec['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN'
    assert not rec['external_user_fake_execution_gate']['user_run_authorized']
    data=(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert len(data)<=1048576
    tmp=RECORD.with_name('record.daytime-cancellation-pm.tmp');assert not tmp.exists()
    with tmp.open('xb') as file:file.write(data);file.flush();os.fsync(file.fileno())
    assert RECORD.read_bytes()==old;os.replace(tmp,RECORD);assert RECORD.read_bytes()==data
    print(json.dumps({'status':'PASS_SAVED_SCOPE_ONLY','addendum':scope,'backend':'IN_PROGRESS','review':'BLOCKED'}))
if __name__=='__main__':main()
