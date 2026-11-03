"""Saved-data independent9sourceclosures and only residual003 NEW correction."""
import copy,hashlib,json,os,pathlib
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
p=DIR/'record.json';raw=p.read_bytes();r=json.loads(raw)
owner=r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001'];review=r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
assert owner['revision']==review['revision']=='management-implementation-20261006-02' and owner['status']=='READY_FOR_REVIEW' and review['status']=='IN_PROGRESS'
assert r['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN'
with (DIR/'record-before-residual003-ready-20261006-03.json').open('xb') as f:f.write(raw)
review.update(status='DONE',review_result='CHANGES_REQUESTED',execution='Turn01a1116a-262b-7023-ab86-28274d94980d completed/errornull/idlecursor12; finalr2pair exactPMintake',pm_intake='3e2bdb/exit0/PASS finalpair32654/all60oldpins/UTF8/nonlink/size/9sourceclosures+003P1OPEN; wholepair266d52+92e433read',user_fake_guide='NO_GO_CURRENT_REVISION_RESIDUAL003',support_status='IndependentCarver/Bacon/Mencius completedclosed perfinal08; sol/highrequested actualunverified')
review['publication']={'report':'.orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-management-source-20261006-02.md','report_sha256':'4cbb1d831bbdcacfebc86406c0e8bdc4057308e7226ad90cfda769978c25d87a','report_bytes':28827,'handoff':'.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-management-source-20261006-02.md','handoff_sha256':'774461dc822eaf0a3bf22e633ea86bd93fd3f82c1be2b5cdf2b112e7902d20ac','handoff_bytes':3827,'pair_bytes':32654}
for f in review['findings']:
    if f['id']=='R08-MGMT-IMPL-003':f.update(status='OPEN',residual='SelectedGUEST_CONFIGURATION sourceKindDECLARATION admitted as effectivequalifiedobservation',closure_required='DECLARATION_ONLY qualificationgap/predispatchMISSING_INPUT0/directNOT_ESTABLISHED+UNESTABLISHED/forgedINFOrejected; preserveexpecteddeclarations/qualifiedpositives/unselectednull')
    else:f.update(status='CLOSED_SOURCE_ONLY',closure_revision='management-implementation-20261006-02',closure_evidence='Independent08finalR2report/PM3e2bdbadoption; nobehaviorPASS')
review['nonblocking_comment']='R08-MGMT-IMPL-C01 CLOSED_SOURCE_ONLY; no runtimecoverageclosure'
assert 'management_source_r2_reviewed' not in r['history']
r['history']['management_source_r2_reviewed']={'revision':'management-implementation-20261006-02','backend':copy.deepcopy(owner),'reviewer':copy.deepcopy(review),'pm_adoption':'9CLOSED_SOURCE_ONLY/003P1OPEN/C01sourceclosed/currentguideNO_GO; fullbehaviorgateclosed'}
activation='.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-residual003-corrections-20261006-03.md';b=(ROOT/activation).read_bytes()
r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']={
 'owner':'03','status':'READY','revision':'management-implementation-20261006-03','review_result':None,
 'dependency':'Satisfieddirecthumanresume/finalR2independentreview+PM3e2bdb/source9closed+003OPEN/03idlecursor12/NEWclaimsabsent/59inputpins',
 'goal':'Onlyresidual003 qualification DECLARATION provenance admission and three-stage independentlydeclaredmutationoracles',
 'scope':'ExclusiveNEW03R3package20leaves+ownpair; STATIC_CORRECTION_ONLY; preserveclosed9/C01/history',
 'completion':'003source/oracle/propagationmap/NEWpins/NOT_RUNcoverage/supportclose/9closurepreservation; sourceRFR only',
 'verification':'Namedtext/hashsize/strictUTF8/nonlink/sequential/scopedstaticcoherence; no targetsourceexecution',
 'difficulty':'high','reason':'P1 falseeffectiveguestqualification andsharedadmission/consumer propagation, finiteknowncounterexample; notenvironmentfailure',
 'requested_model':'gpt-6.1-sol','requested_reasoning_effort':'high','actual_model':'unverified',
 'activation':activation,'activation_sha256':hashlib.sha256(b).hexdigest(),'activation_bytes':len(b),
 'package':'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-management-20261006-03/',
 'delivery':'NOT_YET_SENT','execution':'NOT_STARTED','test_status':'NEWattempt0/behavior0/actualnullNOT_RUN; historical395970UNKNOWNnoRetry',
 'required_findings':['R08-MGMT-IMPL-003'],
 'preserved_closed_source_findings':[f['id'] for f in review['findings'] if f['status']=='CLOSED_SOURCE_ONLY'],
 'support_plan':{'count_max':1,'scope':'NEWtest_validation.py/test_core.py/test_observation.py; one-fieldqualificationmutation+finitepositive/expectedDECL/unselectednull oracles','difficulty':'medium','reason':'Knowncounterexample/truth-table authoring; no newpolicy/algorithm decisions','requested_model':'gpt-6.1-sol','requested_reasoning_effort':'medium','actual_model':'unverified','status':'NOT_DISPATCHED'},
 'parent_claims':'validation/shared/core/observation minimal003propagation; run_fake currentmanifestreadpins/countbytes ONLY; allmetadata/finalpins/ownpair. Supportowns3testfiles exclusively.'}
r['residual003_correction_inputs']={'manifest':'.orchestration/reports/PM-q0-management-preparation-20261005-01/correction-inputs-20261006-03.json','sha256':'61a9560d43ae855e086ab33971f015fd347578610ff35cf55c9ad15e14df2899','files':59,'input_bytes':1010542,'manifest_bytes':11806,'total_bytes':1022348,'scope':'STATIC_PACKET_NOT_RUNTIME_ENVELOPE','old60pins_preserved':True,'NEWclaims':'ABSENT_AT_3e2bdb'}
r['next_source_review']={'task_id':'REVIEW-DESKTOP-ISOLATION-PREPARATION-001','owner':'08','revision':'management-implementation-20261006-03','status':'BLOCKED_PENDING_NEW003_SOURCE_SUBMISSION_AND_PM_INTAKE','delivery':'NOT_SENT','scope':'Residual003only+actuallyaffectedqualificationhelper/positive/negative/runnerpinwiring; no closed9audit','difficulty':'high','requested_model':'gpt-6.1-sol','requested_reasoning_effort':'high','actual_model':'unverified'}
r['current_stage']='RESIDUAL003_STATIC_SOURCE_CORRECTION_READY'
r['project_state_updates']['current_milestone']='Q0_MANAGEMENT_RESIDUAL003_STATIC_CORRECTION_READY_BEHAVIOR_NOT_RUN'
r['current_implementation_gate'].update(revision='management-implementation-20261006-03',source_review='R2CHANGES_REQUESTED;9CLOSED_SOURCE_ONLY/003OPEN; R3pending; fullbehaviorNOT_RUN')
r['external_user_fake_execution_gate'].update(status='NO_GO_RESIDUAL003_AND_FUTURE_WRAPPER_GATES',user_run_authorized=False,actual_q0_authorized=False)
r['pm_checks']['source_r2_review_intake']='3e2bdbexit0PASS exactpair32654/all60pins/9staticclosures+003P1OPEN/C01sourceclosed/new59packet1022348/NEWclaimsabsent'
r['pm_report']='.orchestration/reports/PM-management-residual003-dispatch-20261006-03.md'
data=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');temp=DIR/'record-residual003-ready-20261006-03.tmp'
with temp.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
assert p.read_bytes()==raw;os.replace(temp,p)
print(json.dumps({'status':'PASS','scope':'INDEPENDENT9SOURCECLOSURES_AND_ONLY003READY','03':'READY_NOT_SENT','08R2':'DONE_CHANGES_REQUESTED','open':'003P1','closed_source_only':9,'behavior':'NOT_RUN'},separators=(',',':')))
