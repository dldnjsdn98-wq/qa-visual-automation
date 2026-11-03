"""PM named saved-data integrity intake; does not parse/import/execute reviewed code."""
import hashlib
import json
import os
from pathlib import Path
import stat

ROOT=Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'
PACKAGE=ROOT/'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261008-01'
OLDPACKAGE=ROOT/'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-management-20261006-03'
REV='management-wrapper-preparation-20261008-01'
CACHE={}

def read(path):
    path=Path(os.path.abspath(path));assert path==ROOT or ROOT in path.parents
    for ancestor in [path,*path.parents]:
        info=ancestor.lstat();assert not stat.S_ISLNK(info.st_mode) and not (getattr(info,'st_file_attributes',0)&0x400)
    before=path.stat();assert stat.S_ISREG(before.st_mode) and before.st_size<=1048576
    h1=hashlib.sha256(path.read_bytes()).hexdigest()
    with path.open('rb') as file:
        opened=os.fstat(file.fileno());data=file.read(1048577);closed=os.fstat(file.fileno())
    after=path.stat();h2=hashlib.sha256(path.read_bytes()).hexdigest()
    sig=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
    assert sig(before)==sig(opened)==sig(closed)==sig(after) and len(data)<=1048576
    assert h1==h2==hashlib.sha256(data).hexdigest();data.decode('utf-8','strict')
    if path in CACHE:assert CACHE[path]==data
    CACHE[path]=data;return data

def pin(path,expected=None):
    data=read(path);row=dict(path=path.relative_to(ROOT).as_posix(),bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    if expected:
        assert row['bytes']==expected['bytes'] and row['sha256']==expected['sha256'],row['path']
    return row

def save(name,value):
    path=DIR/name;assert not path.exists()
    data=(json.dumps(value,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert len(data)<=65536
    with path.open('xb') as file:file.write(data);file.flush();os.fsync(file.fileno())
    assert path.read_bytes()==data
    return dict(path=path.relative_to(ROOT).as_posix(),bytes=len(data),sha256=hashlib.sha256(data).hexdigest())

def main():
    assert Path.cwd()==ROOT
    manifestpin=pin(PACKAGE/'wrapper-inputs.json',dict(bytes=20254,sha256='b8e7f7c95b64014f725857fb528b5eeb65665f1940b7e499f833d8202ca1cd3d'))
    integritypin=pin(PACKAGE/'publication-integrity.json',dict(bytes=25150,sha256='0a94d784c2ade0d1015415facfc744c9ea408e960ec6b2eef59f0162cc7f7c31'))
    report=ROOT/'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261008-01.md'
    handoff=ROOT/'.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261008-01.md'
    reportpin=pin(report,dict(bytes=18030,sha256='ffa0e64a844ebb991f11d778b50e39e1287d32d22c30996d01400d0fc592284f'))
    handoffpin=pin(handoff,dict(bytes=4215,sha256='9e1709fffe54ea213868c5830cbb75ed355f8e58a86c630b872c0b7a4f8d5fe1'))
    manifest=json.loads(CACHE[PACKAGE/'wrapper-inputs.json']);integrity=json.loads(CACHE[PACKAGE/'publication-integrity.json'])
    assert manifest['revision']==integrity['revision']==REV
    assert integrity['status']=='READY_FOR_REVIEW_STATIC_WRAPPER_ONLY'
    names={'shared.py','validation.py','ledger.py','control.py','core.py','observation.py','fixtures.py','test_validation.py','test_ledger.py','test_control.py','test_core.py','test_observation.py','run_fake.py','contract-fixtures.json','interfaces.md','wrapper.ps1','preflight.py','wrapper-inputs.json','README.md','static-cases.json','coverage.json','publication-integrity.json'}
    leaves=list(PACKAGE.iterdir());assert len(leaves)==22 and {p.name for p in leaves}==names
    actual={pin(p)['path']:pin(p) for p in leaves}
    outputs=integrity['outputs'];assert len(outputs)==len({p['path'] for p in outputs})==23
    expected_paths={p.relative_to(ROOT).as_posix() for p in leaves if p.name!='publication-integrity.json'}|{reportpin['path'],handoffpin['path']}
    assert {p['path'] for p in outputs}==expected_paths
    for row in outputs:
        got=pin(ROOT/row['path'],row);assert got==row
    actual[reportpin['path']]=reportpin;actual[handoffpin['path']]=handoffpin
    assert len(actual)==24
    assert sum(p['bytes'] for p in actual.values())==468642
    assert sum(p['bytes'] for p in actual.values() if p['path'].startswith(PACKAGE.relative_to(ROOT).as_posix()+'/'))==446397
    assert reportpin['bytes']+handoffpin['bytes']==22245<=32768
    assert sum(p['bytes'] for p in actual.values())<=1048576
    inputs=manifest['inputs'];authority=manifest['currentAuthority'];artifacts=manifest['artifacts']
    assert len(inputs)==manifest['inputCount']==60 and len(authority)==manifest['authorityCount']==3 and len(artifacts)==20
    assert integrity['coreInputPins']==inputs and integrity['currentAuthorityPins']==authority and integrity['sourceBindings']==artifacts
    assert len({p['path'] for p in inputs+authority})==63
    for row in inputs+authority:pin(ROOT/row['path'],row)
    for row in artifacts:
        got=pin(PACKAGE/row['name'],row);assert got['bytes']==row['bytes'] and got['sha256']==row['sha256']
    assert {p['name'] for p in artifacts}==names-{'wrapper-inputs.json','publication-integrity.json'}
    assert sum(p['bytes'] for p in artifacts)==400993
    assert sum(p['bytes'] for p in inputs)==manifest['inputBytes']==1021613
    assert sum(p['bytes'] for p in authority)==manifest['authorityBytes']==19139
    limits=manifest['limits']
    assert limits['corePacketBytes']==1048576 and limits['authorityPacketBytes']==65536
    assert limits['sourcePackageAndPairBytes']==1048576 and limits['pairBytes']==32768 and limits['evidenceBytes']==1048576
    assert 1021613+20254==1041867<=limits['corePacketBytes']
    assert 19139+20254==39393<=limits['authorityPacketBytes']
    future={p['path']:p for p in inputs+authority}
    for key,row in actual.items():assert key not in future;future[key]=row
    assert len(future)==87 and sum(p['bytes'] for p in future.values())==1509394
    future_pins=list(future.values())
    lineage=manifest['lineage'];lineagepath=ROOT/lineage['originalManifest']
    lineagepin=pin(lineagepath,dict(bytes=11806,sha256='61a9560d43ae855e086ab33971f015fd347578610ff35cf55c9ad15e14df2899'))
    original=json.loads(CACHE[lineagepath]);assert len(original['inputs'])==59
    for old,current in zip(original['inputs'],inputs[:59]):
        expected={k:old[k] for k in ('path','sha256','bytes')}
        if old['path']=='AGENTS.md':
            expected['path']='.orchestration/reports/PM-daytime-resume-20261008-01/AGENTS-before.md'
            expected['logicalOriginalPath']='AGENTS.md'
        assert current==expected
    assert inputs[59]==dict(path='AGENTS.md',sha256='7435c8025eff810c1278d24081cdb87a1d700d2971e16160d9109b7ef2e3ed3a',bytes=11071)
    oldintegritypin=pin(OLDPACKAGE/'publication-integrity.json',dict(bytes=56502,sha256='4e6fcea963f783719566d0e7c4d9e6b4354b113dab8acd3cd11a509808eab82a'))
    oldintegrity=json.loads(CACHE[OLDPACKAGE/'publication-integrity.json'])
    oldpins={p['path']:p for p in oldintegrity['outputPins']}
    preserved={'shared.py','validation.py','ledger.py','control.py','core.py','observation.py','fixtures.py','test_validation.py','test_ledger.py','test_control.py','test_core.py','test_observation.py','contract-fixtures.json','interfaces.md'}
    history=[]
    for name in sorted(preserved|{'run_fake.py'}):
        path=OLDPACKAGE/name;expected=oldpins[path.relative_to(ROOT).as_posix()];got=pin(path,expected);history.append(got)
        if name in preserved:assert CACHE[path]==CACHE[PACKAGE/name]
    oldrunner=CACHE[OLDPACKAGE/'run_fake.py'].decode('utf-8');newrunner=CACHE[PACKAGE/'run_fake.py'].decode('utf-8')
    for start,end in [('def comparable(', 'def main():'),('    cases={}', '    names=[')]:
        assert oldrunner.count(start)==newrunner.count(start)==1 and oldrunner.count(end)==newrunner.count(end)==1
        assert oldrunner[oldrunner.index(start):oldrunner.index(end)]==newrunner[newrunner.index(start):newrunner.index(end)]
    accepted=[]
    for path,sha,size in [('.orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-management-source-20261006-03.md','fdfe5ee5f72b764b6d08c23e0b573c6b3458e16a22c607479e4792638253b9ca',16092),('.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-management-source-20261006-03.md','c6936a34b6122eb82d3c99d4f3987997a81d4730e62cd4b365a479f0981a520e',5756)]:
        accepted.append(pin(ROOT/path,dict(sha256=sha,bytes=size)))
    context=[lineagepin,oldintegritypin,*history,*accepted]
    assert len(context)==19 and sum(p['bytes'] for p in context)<=1048576
    cases=json.loads(CACHE[PACKAGE/'static-cases.json']);coverage=json.loads(CACHE[PACKAGE/'coverage.json'])
    assert len(cases['cases'])==len(coverage['wrapperCases'])==46
    assert {p['id'] for p in cases['cases']}=={f'W{i:02d}' for i in range(1,47)}
    for rows in (cases['cases'],coverage['wrapperCases']):
        assert all(p['actual'] is None and p['status']=='NOT_RUN' for p in rows)
    assert manifest['runtime']['status']=='UNVERIFIED' and not manifest['runtime']['transitiveClosureComplete']
    assert manifest['runtime']['files']==manifest['runtime']['modules']==[]
    assert manifest['completeness']['status']=='UNVERIFIED' and manifest['completeness']['caseIds']==[]
    assert manifest['actual'] is None and manifest['status']=='NOT_RUN'
    for p,data in CACHE.items():assert read(p)==data
    index=dict(schema='pm-wrapper-static-review-inputs/1',revision=REV,root=ROOT.as_posix(),scope='NEW_WRAPPER_SOURCE_ONLY_NO_EXECUTION',
        inputs=future_pins,history_context=context,
        domains=dict(core_records=60,core_input_bytes=1021613,manifest_bytes=20254,core_packet_bytes=1041867,core_limit=1048576,
            authority_records=3,authority_input_bytes=19139,authority_packet_bytes=39393,authority_limit=65536,
            package_leaves=22,package_bytes=446397,owner_pair_bytes=22245,whole_package_pair_bytes=468642,package_pair_limit=1048576,pair_limit=32768,
            future_unique_paths=87,future_known_unique_bytes=1509394,runtime_identity_material='UNKNOWN_NOT_INCLUDED_NOT_ZERO_PROOF',
            history_context_records=19,history_context_bytes=sum(p['bytes'] for p in context),history_context_limit=1048576,
            no_global_input_1mib_claim=True,actual_evidence_aggregate_limit=1048576),
        limits='Sequential static saved-byte checks are not atomic/hardlink/exclusive ownership/continuous confinement; final source semantics and runtime behavior not adopted',
        source_verdict='PENDING_INDEPENDENT08',behavior='NOT_RUN',runtime_execution_authorized=False)
    indexpin=save('wrapper-review-inputs-20261008-01.json',index)
    receipt=dict(status='PASS_PM_INDEPENDENT_SAVED_DATA_INTAKE_ONLY',index=indexpin,
        final_manifest=manifestpin,final_integrity=integritypin,final_report=reportpin,final_handoff=handoffpin,
        exact_new_publications=24,exact_future_known_union=87,future_known_union_bytes=1509394,
        actual_unique_saved_intake_paths=len(CACHE),actual_unique_saved_intake_bytes=sum(map(len,CACHE.values())),
        history_context_records=19,history_context_bytes=sum(p['bytes'] for p in context),fourteen_preserved_byte_equal=True,
        comparator_and_case_blocks_plaintext_equal=True,authored_not_run_cases=46,
        source_review='PENDING',actual_behavior='NOT_RUN',runtime_identity='UNVERIFIED_DEFAULT_CLOSED',
        execution_authorized=False,requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified')
    receiptpin=save('wrapper-intake-receipt.json',receipt)
    print(json.dumps(dict(receipt=receipt,receipt_pin=receiptpin),separators=(',',':')))

if __name__=='__main__':main()
