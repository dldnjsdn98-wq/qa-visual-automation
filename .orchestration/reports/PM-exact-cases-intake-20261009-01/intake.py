"""PM exact saved publication/input/list intake; no reviewed source execution."""
import collections,hashlib,json,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-exact-cases-intake-20261009-01'
PACKAGE=ROOT/'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-exact-cases-20261009-01'
REV='management-exact-case-readiness-20261009-01'
def save(name,data):
    assert len(data)<=1048576
    with (DIR/name).open('xb') as f:f.write(data)
    return dict(path=(DIR/name).relative_to(ROOT).as_posix(),bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def main():
    assert Path.cwd()==ROOT
    sys.path.insert(0,str(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'))
    from intake_wrapper import read,pin,CACHE
    exact=[('expected-case-inventory.json',111470,'485df78fd03f7674ffc58a74ea1b1b616c59e5c951e69264680591f94499cd96'),('README.md',5183,'e71016bb2b7544014fdb4a8789190bf173ac2158b6f464683e553ceea33a7495'),('publication-integrity.json',13203,'caadc90723bcedfebefe1ff2854daf506b35b9e8cce7678e34942c059f1013c7')]
    publications=[pin(PACKAGE/name,dict(bytes=size,sha256=sha)) for name,size,sha in exact]
    report=pin(ROOT/'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-exact-cases-20261009-01.md',dict(bytes=18961,sha256='5db9ba034c101a3378f3e98c5e0bf959a55f1a7ee242c5bf8a15c7ee4d4e63be'))
    handoff=pin(ROOT/'.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-exact-cases-20261009-01.md',dict(bytes=4853,sha256='dcb3558c6ecbef197237f5d95f4345e819fefb01ceaf04cb5bb8c10fe0f11965'))
    publications.extend([report,handoff]);assert {p.name for p in PACKAGE.iterdir()}=={p[0] for p in exact}
    integrity=json.loads(read(PACKAGE/'publication-integrity.json'));inventory=json.loads(read(PACKAGE/'expected-case-inventory.json'))
    assert integrity['readinessRevision']==inventory['readinessRevision']==REV
    assert integrity['status']=='READY_FOR_REVIEW_STATIC_ONLY'
    assert integrity['actualExecution']==inventory['executionStatus']=='NOT_RUN'
    nonself={p['path']:p for p in publications if not p['path'].endswith('/publication-integrity.json')}
    assert {p['path']:p for p in integrity['outputs']}==nonself
    sources=integrity['sourceInputs'];context=integrity['authorityAndReadContext'];inputs=sources+context
    assert len(sources)==13 and len(context)==12 and len({p['path'] for p in inputs})==25
    frozen=json.loads(read(ROOT/'.orchestration/reports/PM-wrapper-r3-intake-20261009-01/review-inputs.json'))
    old={p['path']:p for p in frozen['inputs']}
    for p in sources:
        assert p=={key:old[p['path']][key] for key in ('path','bytes','sha256')}
    assert inventory['sourcePins']==sources
    for p in inputs:pin(ROOT/p['path'],p)
    assert sum(p['bytes'] for p in inputs)==2019505
    cases=inventory['cases'];units=inventory['registrationUnits'];ids=[p['id'] for p in cases]
    assert len(cases)==len(set(ids))==828 and len(units)==78 and inventory['unresolved']==[]
    assert all(type(i) is str and i.isascii() and '\n' not in i and '\r' not in i for i in ids)
    assert [c['ordinal'] for c in cases]==list(range(1,829))
    sites={u['key']:u for u in units};assert len(sites)==78
    group_counts=collections.Counter();class_counts=collections.Counter();seen=collections.Counter()
    for c in cases:
        unit=sites[c['site']];seen[c['site']]+=1
        assert c['withinSite']==seen[c['site']]
        group_counts[unit['group']]+=1;class_counts[unit['classification']]+=1
        src=next(p for p in sources if p['path'].endswith('/'+unit['file']))
        assert 1<=unit['line']<=len(read(ROOT/src['path']).decode('utf-8').splitlines())
    assert all(seen[u['key']]==u['declaredCount'] for u in units)
    expected={'test_validation':140,'test_ledger':44,'test_control':46,'test_core':48,'test_observation':436,'runner_P01':51,'runner_O01O05':2,'runner_retained':61}
    assert dict(group_counts)==expected=={g['name']:g['count'] for g in inventory['groups']}
    assert inventory['groups']==integrity['groups'] and dict(class_counts)==inventory['classifications']==integrity['classifications']
    group_order={g['name']:g['registrationGroupOrder'] for g in inventory['groups']}
    ordered=[group_order[sites[c['site']]['group']] for c in cases];assert ordered==sorted(ordered)
    encoded=(''.join(i+'\n' for i in sorted(ids))).encode('utf-8')
    assert len(encoded)==26290 and hashlib.sha256(encoded).hexdigest()=='1fe805f7218f2008ee9c004d2285dcedc2d5576833ab3f670d68d47af493318d'
    assert inventory['sortedSetDigest']==integrity['sortedExpectedSet']
    assert inventory['behavior']==integrity['behavior']==dict(attempts=0,tests=0,passed=0,failed=0)
    manifest=json.loads(read(ROOT/next(p['path'] for p in sources if p['path'].endswith('/wrapper-inputs.json'))))
    assert manifest['completeness']['caseIds']==[] and manifest['runtime']['transitiveClosureComplete'] is False
    assert manifest['executionStatus']=='STATIC_PREPARATION_ONLY'
    assert report['bytes']+handoff['bytes']==23814<=32768
    assert sum(p['bytes'] for p in publications)==153670<=1048576
    for path,data in list(CACHE.items()):assert read(path)==data
    # Preserve current saved observations BEFORE PM changes shared state or appends successor docs.
    review_inputs=[];snapshots=[]
    mutable={'.orchestration/PROJECT_STATE.yaml','.orchestration/TASKS.yaml','.orchestration/ACCEPTANCE.yaml','.orchestration/DECISIONS.md','.orchestration/reports/PM-wrapper-r3-acceptance-20261009-01/README.md'}
    for p in inputs:
        if p['path'] in mutable:
            name='context-'+Path(p['path']).name
            if name=='context-README.md':name='context-PM-wrapper-r3-README.md'
            snap=save(name,read(ROOT/p['path']));assert snap['bytes']==p['bytes'] and snap['sha256']==p['sha256']
            snap['original_path']=p['path'];snap['meaning']='Exact owner read-time PM context snapshot, not current shared state'
            snapshots.append(snap);review_inputs.append(snap)
        else:review_inputs.append(p)
    review_inputs.extend(publications);assert len(review_inputs)==30 and len({p['path'] for p in review_inputs})==30
    index=dict(schema='pm-exact-case-review-inputs/1',revision=REV,inputs=review_inputs,named_source_count=13,named_context_count=12,new_publications_count=5,input_bytes=2173175,snapshot_mapping=snapshots,scope='NEW_INVENTORY_SOURCE_DERIVATION_ONLY_NOT_RUNTIME_OR_REOPENED_SOURCE_REVIEW')
    indexpin=save('review-inputs.json',(json.dumps(index,separators=(',',':'))+'\n').encode())
    receipt=dict(status='PASS_PM_EXACT_SAVED_INVENTORY_INTAKE_ONLY',revision=REV,index=indexpin,publications=publications,report=report,handoff=handoff,named_source_pins=13,context_pins=12,source_context_bytes=2019505,review_paths=30,review_input_bytes=2173175,new_publication_bytes=153670,owner_pair_bytes=23814,expected_ids=828,unique_ids=828,registration_units=78,groups=expected,unresolved_owner_entries=0,sorted_set_digest=inventory['sortedSetDigest'],full_owner_pair_read='1bfd1c/exit0 complete',read_boundary_note='Owner displayed unused literal line13 beyond header12; recorded, no usedinventorydata or function execution; not a source/runtime approval',scope='Saveddata identity/list/metadata only; dynamic family transcription still requires independent08 judgment',behavior='NOT_RUN',runtime_authorized=False,user_command='NO_GO')
    receiptpin=save('intake-receipt.json',(json.dumps(receipt,separators=(',',':'))+'\n').encode())
    print(json.dumps(dict(receipt=receipt,receipt_pin=receiptpin),separators=(',',':')))
if __name__=='__main__':main()
