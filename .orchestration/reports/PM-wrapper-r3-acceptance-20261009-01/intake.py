"""PM exact local final review/source binding intake; no target execution."""
import hashlib
import json
import sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-wrapper-r3-acceptance-20261009-01'
def main():
    assert Path.cwd()==ROOT
    sys.path.insert(0,str(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'))
    from intake_wrapper import read,pin,CACHE
    index=pin(ROOT/'.orchestration/reports/PM-wrapper-r3-intake-20261009-01/review-inputs.json',dict(bytes=23752,sha256='e51d1da3f909e5d7caeb099490a0f15f9c6ac08fb9754d570b69a2d298d600f3'))
    saved=json.loads(read(ROOT/index['path']));entries=saved['inputs']+saved['history_context'];assert len(entries)==len({e['path'] for e in entries})==119
    for e in entries:pin(ROOT/e['path'],e)
    assert sum(e['bytes'] for e in entries)==2357119
    package=ROOT/'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261009-03'
    manifest=json.loads(read(package/'wrapper-inputs.json'));integrity=json.loads(read(package/'publication-integrity.json'))
    assert manifest['artifacts']==integrity['sourceBindings'] and manifest['inputs']==integrity['coreInputPins'] and manifest['currentAuthority']==integrity['currentAuthorityPins']
    assert len(manifest['artifacts'])==21 and len(integrity['outputs'])==24
    for row in manifest['artifacts']:pin(package/row['name'],row)
    for row in integrity['outputs']:pin(ROOT/row['path'],row)
    assert manifest['executionStatus']=='STATIC_PREPARATION_ONLY' and manifest['runtime']['status']=='UNVERIFIED' and manifest['runtime']['transitiveClosureComplete'] is False
    assert manifest['runtime']['files']==manifest['runtime']['modules']==manifest['completeness']['caseIds']==[]
    report=pin(ROOT/'.orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-wrapper-20261009-03.md',dict(bytes=21263,sha256='f28aad46b0dea991d7644b9c34e4cffbcf7a8f1259f03899e57ab661ad45ec2d'))
    handoff=pin(ROOT/'.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-wrapper-20261009-03.md',dict(bytes=7811,sha256='13bdebca6a7190a57ee253cf662f624cd9e6c08e88cead70213f36842e1f8302'))
    assert report['bytes']+handoff['bytes']==29074<=32768
    for path,data in list(CACHE.items()):assert read(path)==data
    result=dict(status='PASS_PM_R3_EXACT_LOCAL_REVIEW_AND_SOURCE_BINDING_INTAKE_ONLY',revision='management-wrapper-preparation-20261009-03',index=index,report=report,handoff=handoff,pair_bytes=29074,frozen_source_paths=119,frozen_source_bytes=2357119,fullpair_read='f10ade/a23b33 exit0 complete',source_bindings=21,external_nonself_bindings=24,review_result='ACCEPTED',accepted_scope='STATIC_SOURCE_ONLY_WITH_BEHAVIOR_NOT_RUN',findings=[dict(id='R08-WRAP-001',status='CLOSED_SOURCE_ONLY',closure_revision='management-wrapper-preparation-20261008-02',scope='Preserved prior independent source closure'),dict(id='R08-WRAP-002',status='CLOSED_SOURCE_ONLY',closure_revision='management-wrapper-preparation-20261009-03',scope='Only two residual privacy source paths/affectedconsumers')],declarations_not_run=101,wire_not_run=16,behavior='NOT_RUN',user_command='NO_GO',runtime_authorized=False,limitations='Sequential saveddata integrity only;not behavior/runtime/exclusivity/confinement/atomic proof')
    data=(json.dumps(result,separators=(',',':'))+'\n').encode()
    with (DIR/'intake-receipt.json').open('xb') as f:f.write(data)
    print(json.dumps(dict(receipt=result,receipt_bytes=len(data),receipt_sha256=hashlib.sha256(data).hexdigest()),separators=(',',':')))
if __name__=='__main__':main()
