"""PM saved-data final review adoption and finite NEW revision bookkeeping."""
import copy,hashlib,json,os,pathlib
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
p=DIR/'record.json';raw=p.read_bytes();r=json.loads(raw)
assert r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']['revision']=='management-implementation-20261005-01'
assert r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['review_result'] is None
assert r['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN'
with (DIR/'record-before-corrections-ready-20261006-02.json').open('xb') as f:f.write(raw)
source=copy.deepcopy(r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001'])
review=r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
review.update(status='DONE',review_result='CHANGES_REQUESTED',execution='Turn01a10cb2-82ee-7b91-a79e-55265d2c1e82 completed/errornull/notLoaded; finalpair and stopack submitted; direct resume confirmed separately',pm_intake='558c5f/exit0/PASS exactfinalpair/all53frozenpins/strictUTF8/size/nonlink/sequentialchecks; no behavioral execution',support_status='Independent A/B/C completed+closed per final08; completed findings reused; actualmodelunverified',test_status='STATIC_COUNTEREXAMPLES_ONLY; behavioral0/PASS0/FAIL0/NOT_RUN',user_fake_guide='NO_GO_CURRENT_FROZEN_SOURCE_REVISION')
review['publication']={'report':'.orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-management-source-20261005-01.md','report_sha256':'d931e5929e2f15a4d2eb4a1552f8d42aaebffeb07bdf81095b25898a72952319','report_bytes':28607,'handoff':'.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-management-source-20261005-01.md','handoff_sha256':'c63536a20fa5edd06ed6a097d08d8f987d6185c5f54326905c7f1e6ea1dd1801','handoff_bytes':4052,'pair_bytes':32659}
labels=['Incomplete output semantics','Required null evidence admitted','Selected synthetic guest qualification missing','Expected authority expiry vs actual fact source','Lexicographic timestamp order','Unbounded diagnostic coordinate rejection','Late return erases owned cancel deadline miss','Rejected duplicate return publication','P01 full outcome oracle projection','Positive retained rejection-arm oracle']
review['findings']=[{'id':'R08-MGMT-IMPL-%03d'%i,'priority':'P1' if i<=4 else 'P2','status':'OPEN','summary':s,'evidence':'STATIC_NOT_RUN'} for i,s in enumerate(labels,1)]
review['nonblocking_comment']='R08-MGMT-IMPL-C01 sourcecoverage metadata advisory'
assert 'management_source_r1_reviewed' not in r['history']
r['history']['management_source_r1_reviewed']={'revision':'management-implementation-20261005-01','backend':source,'reviewer':copy.deepcopy(review),'pm_adoption':'558c5f exactsavedpair/pinsPASS; CHANGES_REQUESTED10OPEN/userfakeNO_GO adopted;behaviorNOT_RUN'}
activation='.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-management-source-corrections-20261006-02.md'
act=(ROOT/activation).read_bytes()
newrevision='management-implementation-20261006-02'
r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']={
 'owner':'03','status':'READY','revision':newrevision,'review_result':None,
 'dependency':'Satisfieddirecthumanresume/final08CHANGES_REQUESTED+PM558c5f/adopt/03completednotLoaded/55pinnedinputs/NEWclaimsabsent9d27a5',
 'goal':'FiniteNEWstaticcodecorrections001-010 and affectedoracle/coverage; preserve r1 and acceptedcontract',
 'scope':'ExclusiveNEW03package/report/handoff per pinnedPMactivation; STATIC_CORRECTION_ONLY',
 'completion':'Exact10closuremap/NEWsourcepins/NOT_RUNcoverage/supportclosure/ownpair; READY_FOR_REVIEW_SOURCE_WITH_BEHAVIOR_NOT_RUN',
 'verification':'Namedtext/strictUTF8/hash/size/nonlink/scopedstaticcoherence/whitespace only; sourceexecutionforbidden',
 'difficulty':'high','reason':'Finiteknownschema/control/time/oracle falseestablishment defects; environmentUNKNOWN separatelyclassified',
 'requested_model':'gpt-6.1-sol','requested_reasoning_effort':'high','actual_model':'unverified',
 'activation':activation,'activation_sha256':hashlib.sha256(act).hexdigest(),'activation_bytes':len(act),
 'package':'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-management-20261006-02/',
 'delivery':'NOT_YET_SENT','execution':'NOT_STARTED','support_status':'Atmost3disjointcorrectionslices Aoutput/Bcontrol/Coracles;parentvalidationcoreintegration; notyetdispatched',
 'test_status':'NEWattempt0/behavior0/PASS0/FAIL0/NOT_RUN; historical395970exit1UNKNOWN retained inhistory',
 'required_findings':[x['id'] for x in review['findings']],
 'current_write_claims':'Package20exactnamedleaves+ownreport/handoff; parentonlysharedhelpers/validation/core/coverage/integrity; supportsAobservation+test_observation/Bcontrol+test_control/Crun_fake+fixtures+contractfixtures',
 'pending_dependency_contract_revision':'management-admission-20261005-02'}
r['current_stage']='FINITE_STATIC_SOURCE_CORRECTIONS_READY'
r['project_state_updates']['current_milestone']='Q0_MANAGEMENT_STATIC_SOURCE_CORRECTIONS_READY_BEHAVIOR_NOT_RUN'
r['current_implementation_gate'].update(revision=newrevision,source_review='R1CHANGES_REQUESTED10OPEN; NEWsourcepending',actual_q0_execution_authorized=False)
r['external_user_fake_execution_gate'].update(status='NO_GO_CURRENT_SOURCE_REVISION',user_run_authorized=False,actual_q0_authorized=False,required='NEW03finitecorrection/newpins->independent08sourceconditions->PMexactwrapperbindings->explicituserchoice->completeactualevidence->independentbehaviorreview')
r['next_source_review']={'task_id':'REVIEW-DESKTOP-ISOLATION-PREPARATION-001','owner':'08','revision':newrevision,'status':'BLOCKED_PENDING_NEW03_SUBMISSION_AND_PM_INTAKE','delivery':'NOT_SENT_NO_DUPLICATE_REVIEW','difficulty':'high','requested_model':'gpt-6.1-sol','requested_reasoning_effort':'high','actual_model':'unverified','scope':'Finite001-010closure/affectedregression/reachableeffects/guideconditions; noacceptedarchitecturerepeat'}
r['correction_inputs']={'manifest':'.orchestration/reports/PM-q0-management-preparation-20261005-01/correction-inputs-20261006-02.json','sha256':'c1db4db71fde34246cd28523ae075dbd2697cf9e6773e11a02e431218a4b6303','files':55,'input_bytes':800847,'manifest_bytes':10586,'total_bytes':811433,'scope':'STATIC_PACKET_NOT_RUNTIME_ENVELOPE','new_claims':'ABSENT_AT_9d27a5'}
r['operational_control_20261006']={'status':'RESUMED_DIRECT_USER','human_message':'01a1113d-c07a-7f50-84cd-75ab5c983df1','human_text':'재개 부탁할게','pause_checkpoint':'.orchestration/handoffs/PM-pause-checkpoint-20261006-01.md','pause_retained_as_history':True,'scope':'Existingfinitecorrectioncoordinationonly; nofake/nativegrantreset','pm_requested_model':'gpt-6.1-sol','pm_requested_reasoning_effort':'high','actual_model':'unverified'}
r['pm_checks']['final_source_review_intake']='558c5f/exit0/PASS exactfinalpair32659/all53pins; saved-dataonly'
r['pm_checks']['correction_input_claims']='9d27a5/exit0/PASS55pins/811433packet/NEWclaimsabsent; source/runtimeNOT_RUN'
r['pm_report']='.orchestration/reports/PM-management-source-corrections-resume-20261006-02.md'
data=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')
temp=DIR/'record-corrections-ready-20261006-02.tmp'
with temp.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
assert p.read_bytes()==raw;os.replace(temp,p)
print(json.dumps({'status':'PASS','scope':'SAVED_DATA_FINAL08_ADOPTION_AND_NEW03_READY','source_findings':10,'review_r1':'DONE_CHANGES_REQUESTED','new03':'READY_NOT_SENT','behavior':'NOT_RUN','record_sha256':hashlib.sha256(data).hexdigest()},separators=(',',':')))
