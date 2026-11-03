"""PM R3 saved-data intake only; imports PM reader, never reviewed source."""
import hashlib
import json
import sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-wrapper-r3-intake-20261009-01'
sys.path.insert(0,str(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'))
from intake_wrapper import read,pin,CACHE
NEW=ROOT/'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261009-03'
OLD=ROOT/'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261008-02'
REV='management-wrapper-preparation-20261009-03'
def exact(a,b):
    if type(a) is not type(b):return False
    if isinstance(a,dict):return set(a)==set(b) and all(exact(a[k],b[k]) for k in a)
    if isinstance(a,list):return len(a)==len(b) and all(exact(x,y) for x,y in zip(a,b))
    return a==b
def save(name,obj):
    data=(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(data)<=65536
    path=DIR/name
    with path.open('xb') as f:f.write(data)
    assert path.read_bytes()==data
    return dict(path=path.relative_to(ROOT).as_posix(),bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def main():
    assert Path.cwd()==ROOT
    seals=[('wrapper-inputs.json',22776,'fb1521c1bdcea2b305e268dc8b3754146f21de0e8ca5c122c331191a7edd8d02'),('publication-integrity.json',34924,'d2313e764f1afe98e212eed2c39f2891104693f10957ba50dccf38bd54d7ee43'),('wrapper.ps1',35213,'bda9e7d99be0d53fcb7b2cac5806a0fd56cc82d73a94888737ffa723eacd9a4a'),('preflight.py',12413,'f9aa6f9352efbee4ca0c78df2ea1b239ff9a0a045b76fa744cc7e7c5e9087c01'),('retained-input-goldens.json',110209,'e8aa326ec8c183a94758b83872432aab2b1bd4354a05ccfc198514f37d99a6fd')]
    primary={name:pin(NEW/name,dict(bytes=size,sha256=sha)) for name,size,sha in seals}
    report=pin(ROOT/'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261009-03.md',dict(bytes=22378,sha256='e2f5071982c0d40ea10161ef06f2742a71b5e50e0beda38705c6c5dfee34ed00'))
    handoff=pin(ROOT/'.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261009-03.md',dict(bytes=5481,sha256='b55382a7f7051693749c27804ec7396455f8aa7aca0ee2a28678c3ef71f60536'))
    manifest=json.loads(read(NEW/'wrapper-inputs.json'));integrity=json.loads(read(NEW/'publication-integrity.json'))
    assert manifest['revision']==integrity['revision']==REV and manifest['owner_source_status']==integrity['owner_source_status']=='CORRECTED_PENDING_INDEPENDENT08'
    names={'shared.py','validation.py','ledger.py','control.py','core.py','observation.py','fixtures.py','test_validation.py','test_ledger.py','test_control.py','test_core.py','test_observation.py','run_fake.py','contract-fixtures.json','interfaces.md','wrapper.ps1','preflight.py','wrapper-inputs.json','README.md','static-cases.json','coverage.json','publication-integrity.json','retained-input-goldens.json'}
    leaves=list(NEW.iterdir());assert len(leaves)==23 and {p.name for p in leaves}==names
    pubs={p.relative_to(ROOT).as_posix():pin(p) for p in leaves};pubs[report['path']]=report;pubs[handoff['path']]=handoff
    assert len(pubs)==25 and sum(p['bytes'] for p in pubs.values())==633129<=1048576
    assert sum(p['bytes'] for p in pubs.values() if p['path'].startswith(NEW.relative_to(ROOT).as_posix()+'/'))==605270
    assert report['bytes']+handoff['bytes']==27859<=32768
    assert len(integrity['outputs'])==24 and {p['path'] for p in integrity['outputs']}==set(pubs)-{primary['publication-integrity.json']['path']}
    for p in integrity['outputs']:assert pin(ROOT/p['path'],p)==p
    inputs=manifest['inputs'];authority=manifest['currentAuthority'];artifacts=manifest['artifacts'];context=integrity['historyContextPins']
    assert len(inputs)==60 and len(authority)==4 and len(artifacts)==21 and len(context)==30
    assert integrity['coreInputPins']==inputs and integrity['currentAuthorityPins']==authority and integrity['sourceBindings']==artifacts
    for p in inputs+authority+context:pin(ROOT/p['path'],p)
    for p in artifacts:pin(NEW/p['name'],p)
    assert {p['name'] for p in artifacts}==names-{'wrapper-inputs.json','publication-integrity.json'}
    assert sum(p['bytes'] for p in inputs)==1021613 and sum(p['bytes'] for p in authority)==28678 and sum(p['bytes'] for p in artifacts)==547570
    assert sum(p['bytes'] for p in context)==673699<=1048576
    assert 1021613+22776==1044389<=manifest['limits']['corePacketBytes']==1048576
    assert 28678+22776==51454<=manifest['limits']['authorityPacketBytes']==65536
    assert manifest['limits']['sourcePackageAndPairBytes']==manifest['limits']['evidenceBytes']==1048576 and manifest['limits']['pairBytes']==32768
    future={p['path']:p for p in inputs+authority};assert len(future)==64
    for path,p in pubs.items():assert path not in future;future[path]=p
    assert len(future)==89 and sum(p['bytes'] for p in future.values())==1683420
    assert len({p['path'] for p in context})==30 and not(set(future)&{p['path'] for p in context})
    oldmanifest=json.loads(CACHE[OLD/'wrapper-inputs.json']);assert exact(inputs,oldmanifest['inputs']) and exact(authority[:3],oldmanifest['currentAuthority'][:3])
    assert authority[3]==dict(path='.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-wrapper-corrections-20261009-03.md',bytes=9539,sha256='a7e1285d8e0346661dcf6f5d6fdb0514de565457b052f7d9e2e4f18b19070247')
    oldpubs={p.relative_to(ROOT).as_posix() for p in OLD.iterdir()}|{'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261008-02.md','.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261008-02.md'}
    expectedcontext=oldpubs|{'.orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-wrapper-20261008-02.md','.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-wrapper-20261008-02.md','.orchestration/reports/PM-daytime-resume-20261008-01/wrapper-review-inputs-20261008-02.json','.orchestration/reports/PM-wrapper-r3-corrections-20261009-01/review-final-intake.json','.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-wrapper-corrections-20261008-02.md'}
    assert {p['path'] for p in context}==expectedcontext
    preserved=names-{'wrapper.ps1','preflight.py','wrapper-inputs.json','publication-integrity.json','README.md','coverage.json','static-cases.json'}
    assert len(preserved)==16
    for name in preserved:assert CACHE[NEW/name]==CACHE[OLD/name]
    oldtext=CACHE[OLD/'wrapper.ps1'].decode();newtext=CACHE[NEW/'wrapper.ps1'].decode()
    normalized=newtext.replace('20261009-03','20261008-02').replace('28678','29579')
    before="    $normal = $value.Normalize([Text.NormalizationForm]::FormKC).Replace('\\','/').ToLowerInvariant()"
    after="    # Inspect secondary literal Unicode markers before replacing separators.\n    $normal = $value.Normalize([Text.NormalizationForm]::FormKC).ToLowerInvariant()"
    assert normalized.count(after)==oldtext.count(before)==1
    normalized=normalized.replace(after,before)
    removed="    $normal = $normal.Replace('\\','/')\n";assert normalized.count(removed)==1;normalized=normalized.replace(removed,'')
    changed="Demand ($normal -notmatch '[a-z]:/|";original="Demand ($normal -notmatch '(?<![a-z0-9])[a-z]:/|"
    assert normalized.count(changed)==oldtext.count(original)==1;normalized=normalized.replace(changed,original)
    assert normalized==oldtext
    assert CACHE[NEW/'preflight.py'].decode().replace('20261009-03','20261008-02').replace('28678','29579')==CACHE[OLD/'preflight.py'].decode()
    cases=json.loads(CACHE[NEW/'static-cases.json']);oldcases=json.loads(CACHE[OLD/'static-cases.json']);coverage=json.loads(CACHE[NEW/'coverage.json']);oldcoverage=json.loads(CACHE[OLD/'coverage.json'])
    for key in ('historicalCases','cases','wireDeclarations'):assert exact(cases[key],oldcases[key])
    for key in ('historicalCases','correctionCases','behavior'):assert exact(coverage[key],oldcoverage[key])
    assert len(cases['residualCases'])==len(coverage['residualCases'])==26 and len(cases['residualWireDeclarations'])==10
    assert {p['id'] for p in cases['residualCases']}=={f'R3-P{i:02d}' for i in range(1,27)}
    rows=cases['historicalCases']+cases['cases']+cases['residualCases'];assert len(rows)==101 and all(p['actual'] is None and p['status']=='NOT_RUN' for p in rows)
    assert coverage['behavior']==dict(attempts=0,tests=0,passed=0,failed=0,actual=None,status='NOT_RUN')
    assert manifest['executionStatus']=='STATIC_PREPARATION_ONLY' and manifest['runtime']['status']=='UNVERIFIED' and manifest['runtime']['transitiveClosureComplete'] is False
    assert manifest['runtime']['files']==manifest['runtime']['modules']==manifest['completeness']['caseIds']==[] and manifest['actual'] is None and manifest['status']=='NOT_RUN'
    assert len(CACHE)==119 and sum(len(d) for d in CACHE.values())==2357119
    for path,data in list(CACHE.items()):assert read(path)==data
    domains=dict(core_records=60,core_bytes=1021613,manifest_bytes=22776,core_packet_bytes=1044389,core_limit=1048576,authority_records=4,authority_bytes=28678,authority_packet_bytes=51454,authority_limit=65536,package_leaves=23,package_bytes=605270,owner_pair_bytes=27859,package_pair_bytes=633129,package_pair_limit=1048576,pair_limit=32768,future_unique_paths=89,future_bytes=1683420,history_records=30,history_bytes=673699,history_limit=1048576,total_saved_paths=119,total_saved_bytes=2357119,runtime_identity_material='ADDITIONAL_UNKNOWN_NOT_OBSERVED_ZERO',actual_evidence_aggregate_limit=1048576,no_global_input_or_memory_claim=True)
    indexpin=save('review-inputs.json',dict(schema='pm-wrapper-static-review-inputs/3',root=ROOT.as_posix(),revision=REV,scope='ONLY002_AFFECTED_PRIVACY_STATIC_REVIEW',inputs=list(future.values()),history_context=context,domains=domains,behavior='NOT_RUN',runtime_execution_authorized=False))
    receipt=dict(status='PASS_PM_R3_INDEPENDENT_SAVED_DATA_INTAKE_ONLY',revision=REV,index=indexpin,report=report,handoff=handoff,manifest=primary['wrapper-inputs.json'],integrity=primary['publication-integrity.json'],wrapper=primary['wrapper.ps1'],preflight=primary['preflight.py'],golden=primary['retained-input-goldens.json'],domains=domains,preserved_whole_leaves=16,full_wrapper_reverse_text_equal_except_two_privacy_edits_and_metadata=True,full_bootstrap_reverse_text_equal_except_metadata=True,old_declarations_unchanged=75,old_wire_unchanged=6,new_not_run=26,new_wire_not_run=10,total_not_run=101,total_wire_not_run=16,findings='001CLOSED_SOURCE_ONLY_PRESERVED_002OPEN_PENDING_INDEPENDENT08',behavior='NOT_RUN',actual_model='unverified',runtime_authorized=False)
    receiptpin=save('intake-receipt.json',receipt);print(json.dumps(dict(receipt=receipt,receipt_pin=receiptpin),separators=(',',':')))
if __name__=='__main__':main()
