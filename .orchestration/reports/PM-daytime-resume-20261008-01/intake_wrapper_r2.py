"""PM saved-data R2 intake; imports only the PM saved-byte helper, never target code."""
import copy
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'
sys.path.insert(0,str(DIR))
from intake_wrapper import read,pin,save,CACHE
PACKAGE=ROOT/'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261008-02'
R1=ROOT/'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261008-01'
REV='management-wrapper-preparation-20261008-02'

def exact(a,b):
    if type(a) is not type(b):return False
    if isinstance(a,dict):return set(a)==set(b) and all(exact(a[k],b[k]) for k in a)
    if isinstance(a,list):return len(a)==len(b) and all(exact(x,y) for x,y in zip(a,b))
    return a==b

def main():
    assert Path.cwd()==ROOT
    seals=[('wrapper-inputs.json',21649,'62030023601e33c534471faecff9519069b1ec0544e10c12b7094c2bd7c1eaaa'),
           ('publication-integrity.json',26857,'3d8923ded78a6636e35fd065b58017d4c3741c21dfcd1454a6cfc10754d9ce50'),
           ('retained-input-goldens.json',110209,'e8aa326ec8c183a94758b83872432aab2b1bd4354a05ccfc198514f37d99a6fd')]
    primary={name:pin(PACKAGE/name,dict(bytes=size,sha256=sha)) for name,size,sha in seals}
    reportpin=pin(ROOT/'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261008-02.md',dict(bytes=17120,sha256='48c83489335ea95354323f6c077071d653eb1a1b6fafb759c02b9cae8ecfde34'))
    handoffpin=pin(ROOT/'.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261008-02.md',dict(bytes=5060,sha256='fe06fd6f40682cea6b1279176afe70801fad5cf069bd799c533e5157dbb2c28e'))
    manifest=json.loads(CACHE[PACKAGE/'wrapper-inputs.json']);integrity=json.loads(CACHE[PACKAGE/'publication-integrity.json'])
    assert manifest['revision']==integrity['revision']==REV
    assert manifest['owner_source_status']==integrity['owner_source_status']=='CORRECTED_PENDING_INDEPENDENT08'
    names={'shared.py','validation.py','ledger.py','control.py','core.py','observation.py','fixtures.py','test_validation.py','test_ledger.py','test_control.py','test_core.py','test_observation.py','run_fake.py','contract-fixtures.json','interfaces.md','wrapper.ps1','preflight.py','wrapper-inputs.json','README.md','static-cases.json','coverage.json','publication-integrity.json','retained-input-goldens.json'}
    leaves=list(PACKAGE.iterdir());assert len(leaves)==23 and {p.name for p in leaves}==names
    pubs={p.relative_to(ROOT).as_posix():pin(p) for p in leaves}
    pubs[reportpin['path']]=reportpin;pubs[handoffpin['path']]=handoffpin
    assert len(pubs)==25 and sum(p['bytes'] for p in pubs.values())==604996<=1048576
    assert sum(p['bytes'] for p in pubs.values() if p['path'].startswith(PACKAGE.relative_to(ROOT).as_posix()+'/'))==582816
    assert reportpin['bytes']+handoffpin['bytes']==22180<=32768
    outputs=integrity['outputs'];assert len(outputs)==len({p['path'] for p in outputs})==24
    assert {p['path'] for p in outputs}==set(pubs)-{primary['publication-integrity.json']['path']}
    for p in outputs:assert pin(ROOT/p['path'],p)==p
    inputs=manifest['inputs'];authority=manifest['currentAuthority'];artifacts=manifest['artifacts']
    assert len(inputs)==60 and len(authority)==4 and len(artifacts)==21
    assert integrity['coreInputPins']==inputs and integrity['currentAuthorityPins']==authority and integrity['sourceBindings']==artifacts
    for p in inputs+authority:pin(ROOT/p['path'],p)
    for p in artifacts:pin(PACKAGE/p['name'],p)
    assert {p['name'] for p in artifacts}==names-{'wrapper-inputs.json','publication-integrity.json'}
    assert sum(p['bytes'] for p in inputs)==1021613 and sum(p['bytes'] for p in authority)==29579 and sum(p['bytes'] for p in artifacts)==534310
    assert 1021613+21649==1043262<=manifest['limits']['corePacketBytes']==1048576
    assert 29579+21649==51228<=manifest['limits']['authorityPacketBytes']==65536
    assert manifest['limits']['sourcePackageAndPairBytes']==1048576 and manifest['limits']['pairBytes']==32768 and manifest['limits']['evidenceBytes']==1048576
    future={p['path']:p for p in inputs+authority};assert len(future)==64
    for key,p in pubs.items():assert key not in future;future[key]=p
    assert len(future)==89 and sum(p['bytes'] for p in future.values())==1656188
    oldindexpath=DIR/'wrapper-review-inputs-20261008-01.json'
    oldindexpin=pin(oldindexpath,dict(bytes=21453,sha256='2ab504eeafe550ea043de2b1ae8df3c623cbeac7044ba463fbe8d83e22f09edb'))
    oldindex=json.loads(CACHE[oldindexpath]);oldrows=oldindex['inputs']+oldindex['history_context'];assert len(oldrows)==106
    for p in oldrows:pin(ROOT/p['path'],p)
    context={p['path']:p for p in oldrows if p['path'] not in future}
    context[oldindexpin['path']]=oldindexpin
    for path,size,sha in [('.orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-wrapper-20261008-01.md',18346,'079fc2a5d58ed482bfddb7afabb4b85c99b83bc3e1c06a31c9d115bf023ade1c'),
                         ('.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-wrapper-20261008-01.md',6022,'e227dc273ea31bc3be95d8495f0d034f927186ddd72262727f3719f10fb22695'),
                         ('.orchestration/reports/PM-daytime-resume-20261008-01/wrapper-review-final-intake.json',1373,'a1bdd98351908654d0b309bc002606622f3a6a90aae3d1e8bb2b75805fc1bfb3')]:
        context[path]=pin(ROOT/path,dict(bytes=size,sha256=sha))
    assert len(context)==47 and sum(p['bytes'] for p in context.values())==940046<=1048576
    oldmanifest=json.loads(CACHE[R1/'wrapper-inputs.json'])
    assert manifest['inputs']==oldmanifest['inputs'] and manifest['currentAuthority'][:3]==oldmanifest['currentAuthority']
    assert authority[3]==dict(path='.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-wrapper-corrections-20261008-02.md',bytes=10440,sha256='5c30a2f6df4b4e622601d6a885a023468db208b97c1a8c4bb00a30d8183ea659')
    preserved={'shared.py','validation.py','ledger.py','control.py','core.py','observation.py','fixtures.py','test_validation.py','test_ledger.py','test_control.py','test_core.py','test_observation.py','contract-fixtures.json','interfaces.md'}
    for name in preserved:assert CACHE[PACKAGE/name]==CACHE[R1/name]
    oldrunner=CACHE[R1/'run_fake.py'].decode('utf-8');newrunner=CACHE[PACKAGE/'run_fake.py'].decode('utf-8')
    for start,end in [('def comparable(', 'def main():'),('    cases={}', '    names=[')]:
        assert oldrunner.count(start)==newrunner.count(start)==1 and oldrunner.count(end)==newrunner.count(end)==1
        assert oldrunner[oldrunner.index(start):oldrunner.index(end)]==newrunner[newrunner.index(start):newrunner.index(end)]
    cases=json.loads(CACHE[PACKAGE/'static-cases.json']);coverage=json.loads(CACHE[PACKAGE/'coverage.json']);oldcases=json.loads(CACHE[R1/'static-cases.json'])
    assert exact(cases['historicalCases'],oldcases['cases']) and len(cases['historicalCases'])==46 and len(cases['cases'])==29
    expected_new={f'R2-I{i:02d}' for i in range(1,18)}|{f'R2-P{i:02d}' for i in range(1,13)}
    assert {p['id'] for p in cases['cases']}==expected_new and len(cases['wireDeclarations'])==6
    for rows in (cases['historicalCases'],cases['cases'],coverage['historicalCases'],coverage['correctionCases']):
        assert all(p['actual'] is None and p['status']=='NOT_RUN' for p in rows)
    assert len(coverage['historicalCases'])==46 and len(coverage['correctionCases'])==29
    golden=json.loads(CACHE[PACKAGE/'retained-input-goldens.json']);assert len(golden['retained'])==3 and len(golden['scoped'])==2
    assert golden['ownerSourceStatus']=='CORRECTED_PENDING_INDEPENDENT08' and golden['behavior']['status']=='NOT_RUN' and golden['behavior']['actual'] is None
    for p in golden['provenance']:
        got=pin(ROOT/p['path'],p);assert got['path'] in future or got['path'] in context
    literal_expected={'OBSERVER_ARCH_RESULT':(4082,'b65ebaf4c86dd315e2529ac5a65460147b3d87a8bebe88f7f515c7a463cbc43b'),
                      'GUEST_EFFECTIVE_RESULT':(10942,'dcec2d91e3c6496c459a90b1c2b03d771f0b16dd691d6948926ef468ee71cb4e'),
                      'MANAGEMENT_DOMAIN_RESULT':(4849,'6c7e4b4ade05ff48f78ec14d34e7420cce533b0e1fbfbc78fd0c3e3f717507d3')}
    assert {p['kind'] for p in golden['retained']}==set(literal_expected)
    for p in golden['retained']:
        literal=p['canonicalText'].encode('ascii','strict');size,sha=literal_expected[p['kind']]
        assert len(literal)==size==p['canonicalUTF8Bytes'] and hashlib.sha256(literal).hexdigest()==sha==p['canonicalSha256']
        assert exact(json.loads(literal),p['expectedEnvelope'])
    fixture=json.loads(CACHE[PACKAGE/'contract-fixtures.json']);assert exact(golden['observationTemplate'],fixture['retainedPositiveExpected'])
    # fixture-writer is an opaque writer identity, not an absolute Windows path.
    expectedpaths=[p['identity'] for p in fixture['P01']['subjects'] if isinstance(p['identity'],str) and p['identity'].startswith('C:\\')]
    assert len(expectedpaths)==len(set(expectedpaths))==4
    assert exact(golden['syntheticPathIdentities'],expectedpaths)
    op=fixture['O01O05'];scoped={p['caseId']:p for p in golden['scoped']}
    for cid,expected in op['expectedOutputs'].items():
        p=scoped['r2-'+cid+'-complete-output'];assert exact(p['expectedCaseResult'],expected)
        supplied=copy.deepcopy(expected);supplied['comparisons']=[];assert exact(p['suppliedOperationResult'],supplied)
        envelope=p['retainedInput'];assert exact(envelope['targets'],[op['target']]) and exact(envelope['sources'],op['sources']) and exact(envelope['operations'],[op['operation']])
    assert manifest['runtime']['status']=='UNVERIFIED' and manifest['runtime']['transitiveClosureComplete'] is False
    assert manifest['runtime']['files']==manifest['runtime']['modules']==[] and manifest['completeness']['caseIds']==[]
    assert manifest['actual'] is None and manifest['status']=='NOT_RUN'
    assert len(CACHE)==136 and sum(map(len,CACHE.values()))==2596234
    for path,data in CACHE.items():assert read(path)==data
    index=dict(schema='pm-wrapper-static-review-inputs/2',revision=REV,root=ROOT.as_posix(),scope='FINITE001002_STATIC_REREVIEW_ONLY_NO_EXECUTION',
        inputs=list(future.values()),history_context=list(context.values()),
        domains=dict(core_records=60,core_input_bytes=1021613,manifest_bytes=21649,core_packet_bytes=1043262,core_limit=1048576,
            authority_records=4,authority_input_bytes=29579,authority_packet_bytes=51228,authority_limit=65536,
            package_leaves=23,package_bytes=582816,owner_pair_bytes=22180,whole_package_pair_bytes=604996,package_pair_limit=1048576,pair_limit=32768,
            future_unique_paths=89,future_known_unique_bytes=1656188,runtime_identity_material='UNKNOWN_NOT_INCLUDED_NOT_ZERO_PROOF',
            history_context_records=47,history_context_bytes=940046,history_context_limit=1048576,actual_evidence_aggregate_limit=1048576,no_global_input_1mib_claim=True),
        source_verdict='PENDING_INDEPENDENT08',findings=['R08-WRAP-001','R08-WRAP-002'],behavior='NOT_RUN',runtime_execution_authorized=False)
    indexpin=save('wrapper-review-inputs-20261008-02.json',index)
    receipt=dict(status='PASS_PM_R2_INDEPENDENT_SAVED_DATA_INTAKE_ONLY',revision=REV,index=indexpin,manifest=primary['wrapper-inputs.json'],integrity=primary['publication-integrity.json'],golden=primary['retained-input-goldens.json'],report=reportpin,handoff=handoffpin,
        exact_new_publications=25,actual_unique_saved_intake_paths=136,actual_unique_saved_intake_bytes=2596234,known_future_unique_paths=89,known_future_unique_bytes=1656188,
        history_context_records=47,history_context_bytes=940046,preserved_r1_publications=24,preserved_accepted_byte_equal=14,
        comparator_case_region_plaintext_equal=True,legacy_declarations_unchanged=46,new_not_run_declarations=29,total_not_run_declarations=75,
        independent_literal_sha_and_saved_data_equality='PASS_METADATA_ONLY_NOT_TARGET_ENCODER_OR_TRANSCRIPTION_BEHAVIOR_PROOF',
        findings_disposition='OWNER_CORRECTED_PENDING_INDEPENDENT08_NOT_CLOSED',source_review='PENDING',actual_behavior='NOT_RUN',runtime_identity='UNVERIFIED_DEFAULT_CLOSED',execution_authorized=False)
    receiptpin=save('wrapper-r2-intake-receipt.json',receipt)
    print(json.dumps(dict(receipt=receipt,receipt_pin=receiptpin),separators=(',',':')))

if __name__=='__main__':main()
