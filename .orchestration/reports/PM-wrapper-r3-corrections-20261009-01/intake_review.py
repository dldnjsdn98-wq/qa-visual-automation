"""PM independently pins final local R2 review and unchanged saved source data."""
import json
import sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-wrapper-r3-corrections-20261009-01'
def main():
    assert Path.cwd()==ROOT
    sys.path.insert(0,str(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'))
    from intake_wrapper import pin,read,CACHE
    index=pin(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01/wrapper-review-inputs-20261008-02.json',dict(bytes=27275,sha256='5ce9b816cf6c5af3ba2e6c659f640a6a75fa4bac96e3e9d393f9a25d20363ce6'))
    saved=json.loads(read(ROOT/index['path']));entries=saved['inputs']+saved['history_context'];assert len(entries)==len({e['path'] for e in entries})==136
    for e in entries:pin(ROOT/e['path'],e)
    assert sum(e['bytes'] for e in entries)==2596234
    report=pin(ROOT/'.orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-wrapper-20261008-02.md',dict(bytes=22215,sha256='d62f5226481ef805761a6d52a27f447827ac46b5d3dfe6a9e9444763bf54e196'))
    handoff=pin(ROOT/'.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-wrapper-20261008-02.md',dict(bytes=7326,sha256='f9c96970166e33c319263a5ce8793e99b2094ffb286f982e742ac26ccfc8abb8'))
    assert report['bytes']+handoff['bytes']==29541<=32768
    for p,data in list(CACHE.items()):assert read(p)==data
    findings=[dict(id='R08-WRAP-001',priority='P1',status='CLOSED_SOURCE_ONLY',closure_revision='management-wrapper-preparation-20261008-02',scope='Independent retained golden/digest/scoped-input source binding'),dict(id='R08-WRAP-002',priority='P2',status='OPEN',scope='SecondaryUnicode marker before separator normalization;embedded drive alphanumeric-prefix detection')]
    receipt=dict(status='PASS_PM_EXACT_R2_FINAL_REVIEW_INTAKE_ONLY',revision='management-wrapper-preparation-20261008-02',report=report,handoff=handoff,pair_bytes=29541,index=index,frozen_source_inputs_unchanged=136,frozen_source_input_bytes=2596234,fullpair_read='ef5ff0/c2f6ee exit0 full no truncation',review_result='CHANGES_REQUESTED',findings=findings,behavior='NOT_RUN',user_command_readiness='NO_GO',runtime_authorized=False,limitations='Sequential saveddata only;no atomic/exclusive/hardlink/behavior proof')
    with (DIR/'review-final-intake.json').open('xb') as f:f.write((json.dumps(receipt,separators=(',',':'))+'\n').encode())
    print(json.dumps(receipt,separators=(',',':')))
if __name__=='__main__':main()
