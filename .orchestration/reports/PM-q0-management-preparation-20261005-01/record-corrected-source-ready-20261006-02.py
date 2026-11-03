"""PM saved-data publication adoption and finite independent rereview readiness."""
import copy,hashlib,json,os,pathlib
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
p=DIR/'record.json';raw=p.read_bytes();r=json.loads(raw)
owner=r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001'];prior=r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
assert owner['revision']=='management-implementation-20261006-02' and owner['status']=='IN_PROGRESS'
assert prior['status']=='DONE' and prior['review_result']=='CHANGES_REQUESTED'
assert r['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN'
with (DIR/'record-before-corrected-source-ready-20261006-02.json').open('xb') as f:f.write(raw)
r['history']['reviewer_r1_before_r2_activation']=copy.deepcopy(prior)
stem='PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-management-20261006-02'
owner.update(status='READY_FOR_REVIEW',execution='Turn01a11144-7753-7ea2-9f3b-1ea1f09f7fd0 completed/errornull/idlecursor12; explicitfinalsourceRFRsubmission',submission_status='READY_FOR_REVIEW_SOURCE_WITH_BEHAVIOR_NOT_RUN',pm_intake='0cb208/exit0/PASS55oldpins/22NEWartifacts/inventory20/hashsize/strictUTF8/fstatnonlink/caps/rawNOT_RUN;wholepair432e50read; no behavioral conformance',test_status='NEWattempt0/launch0/behavior0/PASS0/FAIL0/NOT_RUN; syntax/import/runtime/transitiveeffects unverified',support_status='A/B/C completedclosed ownerreported; PMobserved3completed closeAgent calls atfinalturn; coding supports notindependentreviewers')
owner['publication']={'report':'.orchestration/reports/'+stem+'.md','report_sha256':'79ce7a15e83e1413da4572b52fcc3e5ee25ee4cfa5c295d1f0152d8f402810d4','report_bytes':11090,'handoff':'.orchestration/handoffs/'+stem+'.md','handoff_sha256':'46435b8d5fcb969b0fc0878ba669f66a899e2ad051ce1d57273ec703156388e4','handoff_bytes':5496,'integrity':'.orchestration/reports/'+stem+'/publication-integrity.json','integrity_sha256':'bb1e4b2834e23b2ceea4e2c2e8944f16eb4e55a4ab8315d4c1043bdf7a3673b1','integrity_bytes':50916,'package_leaves':20,'all_new_files':22,'package_bytes':533702,'pair_bytes':16586,'all_new_bytes':550288}
owner['source_coverage']={'literal_sites':170,'dynamic_sites':31,'optional_uninvoked_sites':1,'literal_mutations':36,'dynamic_mutations':43,'groups':20,'P01_expected_objects':9,'complete_operation_records':2,'finding_maps':10,'static_metadata_records':321,'behavior_actual':None,'status':'NOT_RUN','not_runtime_test_totals':True}
for s in owner['supports']:s['status']='COMPLETED_CLOSED_OWNER_REPORTED_CLOSE_TOOL_OBSERVED'
activation='.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-management-source-r2-20261006-02.md';b=(ROOT/activation).read_bytes()
findingcopy=copy.deepcopy(prior['findings'])
for f in findingcopy:f['owner_source_status']='ADDRESSED_PENDING_INDEPENDENT08_R2'
r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']={
 'owner':'08','status':'READY','revision':'management-implementation-20261006-02','review_result':None,
 'last_completed_revision':'management-implementation-20261005-01','last_completed_review_result':'CHANGES_REQUESTED',
 'dependency':'SatisfiedNEW03completed/finalRFR/PM0cb208pins+savedNOT_RUN/exact60packet/08completednotLoaded/ownNEWpairabsent1d2fd4; explicitSTATICscope only',
 'goal':'Finite001-010closure/affectedregression source-only independent rereview plus separatecurrentuserfakeguideconditions',
 'scope':'OwnexclusiveNEW08pair; complete60frozeninputs; no sourceexecution/acceptedarchitecturerepeat',
 'completion':'Each10 CLOSED_SOURCE_ONLY or OPEN withfinitecounterexample; scopedACCEPTEDorCHANGES_REQUESTED and separateconditionalREADYorNO_GO guide; finalpairpins',
 'verification':'Exactnamedsource/text/crossmodule/oracle/reachableeffect/hashchecks; no import/AST/parser/compile/runtime',
 'difficulty':'high','reason':'Finiteknownfalseestablishment/time/cancel/positiveoracle changes plus reachableharness/receipt bounds; environmentalUNKNOWN separate',
 'requested_model':'gpt-6.1-sol','requested_reasoning_effort':'high','actual_model':'unverified',
 'activation':activation,'activation_sha256':hashlib.sha256(b).hexdigest(),'activation_bytes':len(b),
 'delivery':'NOT_YET_SENT','execution':'NOT_STARTED','findings':findingcopy,
 'test_status':'Allstaticcounterexamples/closureoracles NOT_RUN/actualnull; fullbehavior0',
 'support_status':'Atmost3disjointindependent readonly A001006/B007008/C009010+C01+effects; reuse prior08context; noauthor-support approval; notyetdispatched'}
r['source_rereview_inputs']={'manifest':'.orchestration/reports/PM-q0-management-preparation-20261005-01/source-rereview-inputs-20261006-02-complete.json','sha256':'43832fd4d5f15bc2f7e995165a814f275d26dc66d4c8916e439f1342f823611d','files':60,'input_bytes':1019769,'manifest_bytes':11934,'total_bytes':1031703,'scope':'FINITE_STATIC_REVIEW_NOT_RUNTIME_ENVELOPE','preliminary58_59':'Savedpreparationonly_neverdispatched','historical_source_policy':'All55oldpins preserved/checked; reviewNEWsource+acceptedcontract+oldreview+originalpinmanifest+707raw; unchangedledgerhashesverified'}
r['next_source_review'].update(status='READY_EXPLICIT_STATIC_SCOPE',delivery='NOT_SENT',scope='Exact001-010closure/affectedregression/reachableeffects/guideconditions only')
r['current_stage']='FINITE_INDEPENDENT_SOURCE_REREVIEW_READY'
r['project_state_updates']['current_milestone']='Q0_MANAGEMENT_SOURCE_REREVIEW_READY_BEHAVIOR_NOT_RUN'
r['current_implementation_gate']['source_review']='R2sourceREADY_FOR_REVIEW; tenfindings owneraddressednotclosed; fullbehaviorNOT_RUN'
r['external_user_fake_execution_gate'].update(status='NO_GO_UNTIL_R2_SOURCE_AND_WRAPPER_GATES',user_run_authorized=False,actual_q0_authorized=False)
r['pm_checks']['corrected_source_intake']='0cb208exit0PASS55oldpins/22NEWpublications/20leafinventory/caps/UTF8/fstatnonlink/rawNOT_RUN; notbehaviorPASS'
r['pm_checks']['complete_source_rereview_packet']='9fc86eexit0PASS60inputs1031703including11934manifest; 58/59draftpackets4c7a05 preserved neverdispatched; finalpacketonly'
r['pm_report']='.orchestration/reports/PM-management-source-rereview-dispatch-20261006-02.md'
data=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');temp=DIR/'record-corrected-source-ready-20261006-02.tmp'
with temp.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
assert p.read_bytes()==raw;os.replace(temp,p)
print(json.dumps({'status':'PASS','scope':'SAVED_NEW_SOURCE_INTAKE_NOT_ACCEPTANCE','03':'READY_FOR_REVIEW','08':'READY_NOT_SENT','findings':'10STILL_OPEN','behavior':'NOT_RUN'},separators=(',',':')))
