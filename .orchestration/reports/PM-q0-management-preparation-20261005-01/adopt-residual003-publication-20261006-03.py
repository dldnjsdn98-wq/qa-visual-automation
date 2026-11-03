"""PM saved JSON/bytes only: adopt source publication and prepare finite review."""
import copy,hashlib,json,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
def read(p):
    p=ROOT/p if not isinstance(p,pathlib.Path) else p
    assert ROOT in p.parents
    for a in (p,*p.parents):
        s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not getattr(s,'st_file_attributes',0)&0x400
    s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
    b=p.read_bytes();t=p.stat();assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns)
    b.decode('utf-8-sig',errors='strict');return b
recordpath=DIR/'record.json';previous=read(recordpath);r=json.loads(previous)
assert r['current_stage']=='RESIDUAL003_STATIC_SOURCE_CORRECTION_IN_PROGRESS'
snapshot=DIR/'record-before-residual003-source-intake-20261006-03.json'
assert not snapshot.exists()
manifest='.orchestration/reports/PM-q0-management-preparation-20261005-01/source-rereview-inputs-20261006-03.json'
b=read(manifest);assert len(b)==11485 and hashlib.sha256(b).hexdigest()=='a734cece2840e10f04f5e502b7f5dd78e1ed1ecf6003ce2950ffbaf429232e88'
m=json.loads(b);assert len(m['inputs'])==58 and sum(x['bytes'] for x in m['inputs'])==1034691
for i in m['inputs']:
    v=read(i['path']);assert len(v)==i['bytes'] and hashlib.sha256(v).hexdigest()==i['sha256'],i['path']
activation='.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-management-source-r3-20261006-03.md'
ab=read(activation);asha=hashlib.sha256(ab).hexdigest()
stem='REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-management-source-20261006-03'
for folder in ('reports','handoffs'):assert not (ROOT/'.orchestration'/folder/(stem+'.md')).exists()
backend=r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001'];review=r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
r['history']['implementation_r3_before_pm_publication_intake']={'backend':copy.deepcopy(backend),'reviewer':copy.deepcopy(review),'current_stage':r['current_stage'],'snapshot':str(snapshot.relative_to(ROOT)).replace('\\','/')}
backend.update(status='READY_FOR_REVIEW',execution='Turn01a11183-e20d-70c2-be4b-756de57f0509 completed/errornull/idlecursor21; final source publication received and PM intake passed; behavior NOT_RUN',pm_intake='738cf1/exit0 PASS all59 inputs,22 outputs,20 leaves,569253 bytes,9 stable leaf hashes,two-line validation insertion; not source acceptance',publication={'package':backend['package'],'package_bytes':555493,'pair_bytes':13760,'total_bytes':569253,'integrity_sha256':'4e6fcea963f783719566d0e7c4d9e6b4354b113dab8acd3cd11a509808eab82a','report_sha256':'31adebbc3ba554cc9d448c923da2208a5f8e1361b056688083a145cf021554ca','report_bytes':9362,'handoff_sha256':'a6dd1b47c2c82f6fc6d01aa39835a5b5c0f50fe9407d221eab12dc3befa967bc','handoff_bytes':4398})
backend['support_plan'].update(status='COMPLETED_AND_CLOSED',close_previous_status='completed',authored_rows=12,source_check_sites=9,actual_tests=0)
backend['support_inventory_error']={'receipt':'bf0f5d','exit':1,'classification':'Unnecessary broad inventory outside named scope;7 unrelated legacy os error5 paths recorded in supports.json','underlying_cause':'UNKNOWN','automatic_approval_review_involvement':'UNKNOWN','retry':False,'bypass':False,'required_for_task':False}
review.update(status='READY',revision='management-implementation-20261006-03',review_result=None,last_completed_revision='management-implementation-20261006-02',last_completed_review_result='CHANGES_REQUESTED',dependency='Satisfied03 final sourceRFR/PM738cf1 pins and saved NOT_RUN metadata/58 frozen review inputs/08idlecursor12/NEWpairabsent',goal='Independent residual003 source closure and actually affected helper/oracle/current59 manifest wiring only',scope='Exclusive NEW08 pair; STATIC_ONLY; prior9/C01 CLOSED_SOURCE_ONLY preserved without whole re-audit',completion='Scoped ACCEPTED or CHANGES_REQUESTED;003 CLOSED_SOURCE_ONLY or finite residual OPEN; exactpair pins and separate future behavior gates',verification='Finite named text/crossmodule/oracle/pins checks; no source evaluation',reason='P1 false effective qualification and consumer propagation; finite changed slice, environment failures separate',activation=activation,activation_sha256=asha,activation_bytes=len(ab),delivery='NOT_SENT',execution='NOT_STARTED_R3',support_status='Up to2 disjoint independent read-only slices; parent high/high, helper high/high, oracle metadata medium/medium; actual unverified; not yet created',pm_intake='R2 exact adoption retained in history; R3 review not submitted',publication=None,user_fake_guide='NOT_AUTHORIZED_PENDING_R3_SOURCE_AND_LATER_WRAPPER_GATES')
for f in review['findings']:
    if f['id']=='R08-MGMT-IMPL-003':f['owner_source_status']='R3_OWNER_ADDRESSED_PENDING_INDEPENDENT08';assert f['status']=='OPEN'
    else:assert f['status']=='CLOSED_SOURCE_ONLY'
r['status']='RESIDUAL003_INDEPENDENT_SOURCE_REVIEW_READY_BEHAVIOR_NOT_RUN'
r['current_revision']='management-implementation-20261006-03'
r['current_stage']='RESIDUAL003_SOURCE_INTAKE_PASS_INDEPENDENT_REVIEW_READY'
r['project_state_updates'].update(current_milestone='Q0_MANAGEMENT_RESIDUAL003_INDEPENDENT_SOURCE_REVIEW_READY_BEHAVIOR_NOT_RUN',active_roles=['01'],waiting_roles=['02','03','04','05','06','07','09','08'])
r['source_rereview_inputs_r3']={'manifest':manifest,'sha256':hashlib.sha256(b).hexdigest(),'files':58,'input_bytes':1034691,'manifest_bytes':11485,'total_bytes':1046176,'scope':'RESIDUAL003_ONLY_STATIC_REVIEW; future runtime binds all59 correction inputs'}
r['next_source_review'].update(status='READY',delivery='NOT_SENT',activation=activation)
r['current_implementation_gate']['source_review']='R2 nine CLOSED_SOURCE_ONLY and003OPEN; R3 source intake passed, independent review pending; behavior NOT_RUN'
r['pm_checks']['residual003_intake']={'receipt':'738cf1','exit':0,'status':'PASS_SAVED_SOURCE_PUBLICATION_ONLY','previous_metadata_error':{'receipt':'c4ba49','exit':1,'error':"KeyError: 'activationPath'",'classification':'PM saved metadata shape mismatch, corrected to authority.activation; not source or permission failure'},'behavior':'NOT_RUN'}
r['next']='Dispatch idle existing08 once for residual003 independent source review; then exactPM finalpair intake. Later wrapper binding/user-choice/completebehavior/independentbehaviorreview remain unactivated.'
data=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert len(data)<=1048576
assert read(recordpath)==previous
with snapshot.open('xb') as f:f.write(previous)
with recordpath.open('wb') as f:f.write(data)
print(json.dumps({'status':'PASS','scope':'PM_SAVED_STATE_PREPARATION_ONLY','backend':'READY_FOR_REVIEW','reviewer':'READY_NOT_SENT','activation':activation,'activation_sha256':asha,'activation_bytes':len(ab),'record_bytes':len(data),'phase_acceptance_unchanged':True},separators=(',',':')))
