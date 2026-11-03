"""PM independent local inventory verdict intake/adoption; source/runtime immutable."""
import copy,hashlib,json,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-exact-cases-acceptance-20261009-01'
def save(name,data):
    with (DIR/name).open('xb') as f:f.write(data)
    return dict(path=(DIR/name).relative_to(ROOT).as_posix(),bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def main():
    assert Path.cwd()==ROOT
    sys.path.insert(0,str(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'))
    from intake_wrapper import read,pin,CACHE
    indexpin=pin(ROOT/'.orchestration/reports/PM-exact-cases-intake-20261009-01/review-inputs.json',dict(bytes=8272,sha256='3bee88706bf132a178ac793ac6090f82494bc9d38a4db839f124d88ae4ebc8a0'))
    index=json.loads(read(ROOT/indexpin['path']));assert len(index['inputs'])==30
    for row in index['inputs']:pin(ROOT/row['path'],row)
    assert sum(row['bytes'] for row in index['inputs'])==2173175
    report=pin(ROOT/'.orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-exact-cases-20261009-01.md',dict(bytes=22735,sha256='2c9daf430ed453b489e55d37e7e4dae0f212a1ae2780ca68a1809ffa7eef101d'))
    handoff=pin(ROOT/'.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-exact-cases-20261009-01.md',dict(bytes=5022,sha256='77d1a04785a62f2a36267cac3c119795eefe6046c9f5e8ce5129d52b3daf571b'))
    assert report['bytes']+handoff['bytes']==27757<=32768
    inventorypath=ROOT/'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-exact-cases-20261009-01/expected-case-inventory.json'
    inventory=json.loads(read(inventorypath));assert inventory['counts']['expected']==828 and inventory['unresolved']==[]
    integrity=json.loads(read(inventorypath.parent/'publication-integrity.json'));assert inventory['sourcePins']==integrity['sourceInputs']
    mapped={row['original_path']:row for row in index['snapshot_mapping']}
    for row in integrity['authorityAndReadContext']:
        got=pin(ROOT/mapped.get(row['path'],row)['path']);assert got['bytes']==row['bytes'] and got['sha256']==row['sha256']
    sourcepath=ROOT/'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261009-03/wrapper-inputs.json'
    manifest=json.loads(read(sourcepath))
    assert manifest['runtime']['status']=='UNVERIFIED' and manifest['runtime']['transitiveClosureComplete'] is False
    assert manifest['completeness']['caseIds']==[] and manifest['executionStatus']=='STATIC_PREPARATION_ONLY'
    for path,data in list(CACHE.items()):assert read(path)==data
    verdict='ACCEPTED_STATIC_EXPECTED_CASE_INVENTORY_ONLY_WITH_BEHAVIOR_NOT_RUN'
    completed=dict(id='01a11de9-0bf5-7160-8d10-0eabc97c7ad8',status='completed',error=None,startedAt=1791503174,completedAt=1791503657,durationMs=482471)
    receipt=dict(status='PASS_PM_EXACT_FINAL_INVENTORY_REVIEW_INTAKE_ONLY',accepted_scope=verdict,report=report,handoff=handoff,index=indexpin,pair_bytes=27757,unchanged_review_paths=30,review_input_bytes=2173175,independent_expected_ids=828,registration_units=78,groups=8,findings=[],readtime_context_mapping=5,whole_pair_read='5b15b3/exit0 complete',reviewer_execution=completed,behavior='NOT_RUN',runtime_authorized=False,current_manifest_caseIds_empty=True,limitations='Saved sequential integrity and independent static expectation approval only;not actual registration/runtime/fit/atomicity/containment proof')
    receiptpin=save('intake-receipt.json',(json.dumps(receipt,separators=(',',':'))+'\n').encode())
    recordpath=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
    raw=read(recordpath);r=json.loads(raw);save('record-before-adoption.json',raw)
    ids=('PREP-DESKTOP-ISOLATION-CAPABILITY-001','REVIEW-DESKTOP-ISOLATION-PREPARATION-001')
    assert r['tasks'][ids[0]]['status']=='READY_FOR_REVIEW' and r['tasks'][ids[1]]['status']=='IN_PROGRESS'
    r['history']['exact_case_rows_before_static_adoption_20261009']=copy.deepcopy({i:r['tasks'][i] for i in ids})
    prep=r['tasks'][ids[0]];review=r['tasks'][ids[1]]
    prep.update(status='DONE',review_result='ACCEPTED',accepted_scope=verdict,owner_source_status='INDEPENDENTLY_ACCEPTED_STATIC_EXPECTED_INVENTORY_ONLY',independent_review_adoption=receipt)
    review.update(status='DONE',review_result='ACCEPTED',accepted_scope=verdict,execution=completed,publication=dict(report=report,handoff=handoff),pm_intake=receipt,last_completed_revision=review['revision'],last_completed_review_result='ACCEPTED',runtime_turn_result='Final localinventory verdict completed/PMexactintake adopted;not historicalaudit or behavior')
    r.update(status='EXACT_CASE_INVENTORY_ACCEPTED_STATIC_ONLY_BEHAVIOR_NOT_RUN',current_stage='STATIC_EXPECTED_CASE_INVENTORY_ACCEPTED_RUNTIME_READINESS_PENDING',next='Assess remaining allowed static readiness versus needed finite runtime admission decision; no completed source/inventory review repeated',pm_report='.orchestration/reports/PM-exact-cases-acceptance-20261009-01/README.md')
    r['project_state_updates'].update(current_milestone=r['current_stage'],active_roles=['01'],waiting_roles=['02','03','04','05','06','07','08','09'])
    r['next_source_review'].update(status='DONE',execution=completed,review_result='ACCEPTED',accepted_scope=verdict)
    r['static_case_readiness_20261009'].update(status='PM_ADOPTED_INDEPENDENT_STATIC_EXPECTATION_ONLY',review_execution=completed,final_adoption=receipt,final_adoption_receipt=receiptpin,installed_in_wrapper=False)
    r['external_user_fake_execution_gate']['source_gate']='Immutableimplementation/wrapperR3source accepted;001002closed;independent828expectedcase sidecar accepted statically;runtime/currentmanifest/userchoice/behavior gates unchanged'
    r['external_user_fake_execution_gate']['exact_case_expectation']='Independent static sidecar accepted,828/78/8; current executionmanifest caseIds[] unchanged; not actualregistration readiness'
    r['operational_control_20261008']['role_execution_claim']='03inventoryDONE/08inventoryDONE finalreviewcompleted/errornull/idle;PMexact30pins/localpairadopted STATIC_EXPECTATION_ONLY;runtime/usercommand/behaviorclosed'
    r['coordination_notice']='Independentinventory final acceptedstaticscope and PMadopted;old audit history separate;no new runtime or stageactivation'
    assert r['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN'
    assert r['external_user_fake_execution_gate']['user_run_authorized'] is False
    assert read(recordpath)==raw
    with recordpath.open('wb') as f:f.write((json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n').encode())
    print(json.dumps(dict(receipt=receipt,receipt_pin=receiptpin,status='PASS_NARROW_STATIC_EXPECTATION_ADOPTION',runtime_authorized=False),separators=(',',':')))
if __name__=='__main__':main()
