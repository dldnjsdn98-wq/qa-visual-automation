"""Data-only exact source/raw-failure/NOT_RUN coverage intake; never imports owner package."""
import hashlib,json,pathlib,runpy
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
read=runpy.run_path(str(D/'update_state.py'))['read']
PACKAGE='.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-management-20261005-01'
integrity_path=PACKAGE+'/publication-integrity.json';raw=read(ROOT/integrity_path)
assert len(raw)==9577 and hashlib.sha256(raw).hexdigest()=='38da0771008957c4537814be2aa39c93fb7301c1189baca9449f970848985c4c'
integrity=json.loads(raw.decode('utf-8','strict'));rows=integrity['artifacts']
pair={PACKAGE+'.md','.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-management-20261005-01.md'}
assert len(rows)==len({r['path'] for r in rows})==20
for r in rows:
 assert r['path'] in pair or (pathlib.PurePosixPath(r['path']).parent==pathlib.PurePosixPath(PACKAGE))
 b=read(ROOT/r['path']);b.decode('utf-8-sig',errors='strict')
 assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'],r['path']
assert sum(r['bytes'] for r in rows)+len(raw)==361865<=1048576
assert sum(r['bytes'] for r in rows if r['path'] in pair)==16504
expected={pathlib.PurePosixPath(r['path']).name for r in rows if r['path'] not in pair}|{'publication-integrity.json'}
assert {p.name for p in (ROOT/PACKAGE).iterdir()}==expected and len(expected)==19
manifest_raw=read(D/'implementation-inputs-01.json')
assert len(manifest_raw)==5218 and hashlib.sha256(manifest_raw).hexdigest()=='859346de3b28fa3881fccc9b56f82b7ae924d7ed25fe77a0361451a46866d377'
inputs=json.loads(manifest_raw)['inputs'];assert len(inputs)==29
for r in inputs+integrity['provenance']['namedPins']:
 b=read(ROOT/r['path']);b.decode('utf-8-sig',errors='strict')
 assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'],r['path']
execution=integrity['execution'];assert execution['executedBehavioralTests']==execution['assertionPassCount']==execution['assertionFailCount']==0
assert execution['allBehavioralStatus']=='NOT_RUN' and execution['underlyingPermissionCause']=='UNKNOWN' and not execution['automaticApprovalReviewRejectionObserved']
assert not execution['retry'] and not execution['alternateRuntime'] and not execution['repair']
failure=json.loads(read(ROOT/PACKAGE/'raw-run-01.json'));assert failure['chunk_id']=='395970' and failure['exit_code']==1
assert failure['command']==execution['command'] and failure['output'].startswith('Unable to create process using ')
coverage=json.loads(read(ROOT/PACKAGE/'coverage.json'));supports=json.loads(read(ROOT/PACKAGE/'supports.json'))
assert len(supports['supports'])==3 and all(s['status']=='COMPLETED_CLOSED' and s['behavioralTests']=='NOT_RUN' for s in supports['supports'])
allrows=inputs+[{'path':r['path'],'bytes':r['bytes'],'sha256':r['sha256']} for r in rows]+[{'path':integrity_path,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}]
for rel in ('.orchestration/reports/PM-q0-management-preparation-20261005-01/implementation-inputs-01.json','.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-management-implementation-20261005-01.md','.orchestration/reports/PM-q0-management-preparation-20261005-01/user-python-evidence-20261005-01.json'):
 b=read(ROOT/rel);b.decode('utf-8-sig',errors='strict');allrows.append({'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
assert len(allrows)==len({r['path'] for r in allrows})==53
review={'scope':'STATIC_SOURCE_REVIEW_WITH_BEHAVIOR_NOT_RUN_NOT_RUNTIME_ENVELOPE','revision':'management-implementation-20261005-01','inputs':allrows,'input_bytes':sum(r['bytes'] for r in allrows),'behavioral_status':'NOT_RUN','actual_q0':'NO_GO_NOT_RUN','external_user_execution':'NOT_AUTHORIZED_BY_THIS_MANIFEST'}
out=json.dumps(review,ensure_ascii=False,separators=(',',':')).encode()+b'\n';assert review['input_bytes']+len(out)<=1048576
dest=D/'source-review-inputs-01.json';assert not dest.exists()
with dest.open('xb') as f:f.write(out)
assert read(dest)==out
print(json.dumps({'status':'PASS','scope':'DATA_ONLY_PUBLICATION_INTAKE_NOT_BEHAVIOR','publication_files':21,'publication_bytes':361865,'report_handoff_bytes':16504,'package_files':19,'frozen_inputs':29,'source_review_inputs':53,'source_review_input_bytes':review['input_bytes'],'source_review_manifest_bytes':len(out),'source_review_manifest_sha256':hashlib.sha256(out).hexdigest(),'strict_utf8_regular_no_link_hash_size_consistent_read':True,'coverage_top_keys':list(coverage),'owner_behavioral_tests':0,'owner_assertion_pass':0,'owner_assertion_fail':0,'raw_failure_class':'PROCESS_CREATION_UNDERLYING_UNKNOWN','real_queries':0},separators=(',',':')))
