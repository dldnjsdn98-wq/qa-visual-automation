"""Saved-data contract adoption and bounded non-executing future trial intent."""
import copy,hashlib,json,os,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
P=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
assert pathlib.Path.cwd()==ROOT
def read(rel):
 p=ROOT/rel;assert ROOT in p.parents and '..' not in p.parts
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&0x400)
 s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
 with p.open('rb') as f:
  a=os.fstat(f.fileno());b=f.read(1048577);z=os.fstat(f.fileno())
 t=p.stat();sig=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns)
 assert sig(s)==sig(a)==sig(z)==sig(t) and len(b)<=1048576;b.decode('utf-8');return b
def pin(rel):
 b=read(rel);return {'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(name,value):
 with (D/name).open('xb') as f:f.write((json.dumps(value,ensure_ascii=False,separators=(',',':'))+'\n').encode())
rp=pin('.orchestration/reports/REVIEW-DESKTOP-Q0-SPEC-001-08-pure-fake-trial-20261009-01.md')
hp=pin('.orchestration/handoffs/REVIEW-DESKTOP-Q0-SPEC-001-08-pure-fake-trial-20261009-01.md')
assert rp['bytes']==12163 and rp['sha256']=='cb13a3c97e0152ea45065156621136ce44a194935b5afa34be80e9c06ee41a62'
assert hp['bytes']==4045 and hp['sha256']=='0a8aa80d04475a20db4ecd6759b6a79e14d1fbc6dc333a44b585f71b58f8c38d'
scope='ACCEPTED_CONDITIONAL_PURE_FAKE_TRIAL_CONTRACT_ONLY_WITH_BEHAVIOR_NOT_RUN'
assert scope in read(rp['path']).decode() and scope in read(hp['path']).decode()
ip=pin('.orchestration/reports/PM-first-execution-route-20261009-01/contract-review-inputs.json')
assert ip['bytes']==2895 and ip['sha256']=='c3cebafe60ebd8b2e566730b3cc50ea9510c549bbe818775cac663042c0e3416'
index=json.loads(read(ip['path']));assert len(index['inputs'])==15
for row in index['inputs']:assert pin(row['path'])==row,row['path']
assert sum(x['bytes'] for x in index['inputs'])==235698
receipt={'status':'PASS_PM_EXACT_INDEPENDENT_NEW_CLAUSE_INTAKE_AND_ADOPTION_ONLY','accepted_scope':scope,'report':rp,'handoff':hp,'pair_bytes':16208,'index':ip,'unchanged_named_inputs':15,'input_bytes':235698,'whole_pair_read':'57b2ab/exit0_complete','findings':[],'reviewer_execution':{'id':'01a11e24-4872-7f51-9609-2503c4f28cfd','status':'completed','error':None,'startedAt':1791507056,'completedAt':1791507428,'durationMs':371826},'candidate_execution':'NOT_RUN','current_command_activated':False,'actual_q0_authorized':False}
save('clause-review-adoption-receipt.json',receipt)
prefix='.orchestration/reports/PM-first-execution-route-20261009-01/'
known=json.loads(read(prefix+'known-launcher-inputs.json'))
roles=['VENV_LAUNCHER','VENV_CONFIG','CONFIGURED_BASE']
startup=[{'role':role,'bytes':row['bytes'],'sha256':row['sha256']} for role,row in zip(roles,known['pins'])]
grant='PM-PURE-FAKE-TRIAL-20261009-01'
derivative='.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01'
evidence='.orchestration/reports/PM-pure-fake-trial-execution-20261009-01'
intent={'schema':'pm-conditional-pure-fake-activation-intent/1','revision':'pure-fake-trial-admission-20261009-01','status':'INTENT_FOR_NEW_DERIVATIVE_REVIEW_NOT_FINAL_EXECUTION_ACTIVATION','grantId':grant,'mode':'PURE_FAKE_ONE_SHOT_PARTIAL_RUNTIME','derivative':derivative,'evidencePath':evidence,'reservationPath':evidence+'/attempt-reservation.json','maxAttempts':1,'retryAllowed':False,'agentExecutionAuthorized':False,'actualQ0Authorized':False,'knownStartupPins':startup,'authorityPin':pin(prefix+'user-conditional-trial-authority.json'),'contractPin':pin('docs/architecture/pure-fake-trial-admission-20261009-01.md'),'contractReviewAdoptionPin':pin(prefix+'clause-review-adoption-receipt.json'),'sourceIndexPin':pin(prefix+'review-inputs.json'),'changedConsumerReviewAdoptionPin':pin(prefix+'consumer-review-adoption-receipt.json'),'fixedLaunchTemplate':{'interpreterRef':'.venv/Scripts/python.exe','argv':['-I','-S','-B',derivative+'/preflight.py','--sealed-manifest','<PM-adopted manifest SHA256>','--sealed-integrity','<PM-adopted integrity SHA256>'],'arbitraryCommandAllowed':False,'ordinaryPowerShellUserExecutionOnly':True},'limits':{'deadlineMs':30000,'terminationRequestMax':1,'evidenceBytes':1048576,'ordinaryBytes':1032192,'terminalBytes':16384,'stdoutIncludingLF':196608,'stderrBytes':16384,'receiptBytes':32768},'remainingPreStartGates':['NEWderivativeAndExactCommandIndependent08Acceptance','PMExternalFinalSealsAndCommandAdoption'],'postTrialReviewRequired':True,'transitiveClosure':'UNKNOWN','transitiveClosureComplete':False,'controllerLoaderIdentity':'UNKNOWN','noPriorActualPassRequired':True,'noExistingReservationCreated':True}
encoded=(json.dumps(intent,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(encoded)<=4096
assert not (ROOT/evidence).exists()
save('conditional-trial-activation-intent.json',intent)
intentpin=pin(prefix+'conditional-trial-activation-intent.json')
raw=P.read_bytes();r=json.loads(raw)
assert r['tasks']['ARCH-DESKTOP-Q0-SPEC-001']['status']=='READY_FOR_REVIEW'
assert r['tasks']['REVIEW-DESKTOP-Q0-SPEC-001']['status']=='IN_PROGRESS'
assert r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']['status']=='DONE'
assert r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['status']=='DONE'
with (D/'record-before-clause-adoption.json').open('xb') as f:f.write(raw)
for tid in ['ARCH-DESKTOP-Q0-SPEC-001','REVIEW-DESKTOP-Q0-SPEC-001']:
 r['tasks'][tid].update(status='DONE',review_result='ACCEPTED',accepted_scope=scope,pm_adoption=receipt)
r['tasks']['REVIEW-DESKTOP-Q0-SPEC-001']['execution']=receipt['reviewer_execution']
prior03=copy.deepcopy(r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001'])
prior08=copy.deepcopy(r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001'])
rev='pure-fake-trial-admission-20261009-01'
r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']={'owner':'03','status':'READY','revision':rev,'goal':'NEW userpurefakeone-shot derivative and exact command under independently accepted conditional trial clause','scope':'NEWexclusivepackage/ownpair; unchangedrunner16andaccepted828; dualconsumertrialmode/knownpins/historyauthority/reservation/receipt','dependency':'Satisfieddirecthumanconditionalchoice+02newclause+08independentACCEPTED+PMexactadoption; priorconsumerbindingDONE','completion':'ExactNEWsourceRFR and reviewablefixedcommand/pins/caps; no execution','verification':'Namedsourceplaintext/savedmetadata/hash/size; candidateparser/runtime/fakeNOT_RUN','difficulty':'high','reason':'Dualruntimeadmission/knownvsunknownidentity/one-shotandfailureevidence can falsely admit or retry','requested_model':'gpt-6.1-sol','requested_reasoning_effort':'high','actual_model':'unverified','delivery':'NOT_SENT','execution':'NOT_STARTED','activation':'.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-pure-fake-trial-20261009-01.md','trial_intent':intentpin,'clause_review_adoption':pin(prefix+'clause-review-adoption-receipt.json'),'review_result':None,'prior_accepted_consumer_revision':prior03}
r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']={'owner':'08','status':'BLOCKED','revision':rev,'goal':'Finite NEWtrialderivative/source/exactcommand independentreview','scope':'Onlychangedtrialmode/admission/pins/authority/reservation/receipt/command; no acceptedsourceinventoryrepeat','dependency':'03NEWformalRFR/exactcommand plus PMpins required','completion':'Finite independent source/command verdict; actualevidenceonly AFTER conditionalusertrial','verification':'Namedsource/savedmetadata only; candidateexecutionNOT_RUN','difficulty':'high','reason':'Prestart admission/onereservation/resourceprivacyboundary and dualconsumer drift risk','requested_model':'gpt-6.1-sol','requested_reasoning_effort':'high','actual_model':'unverified','delivery':'NOT_SENT','execution':'NOT_STARTED','review_result':None,'prior_accepted_consumer_revision':prior08}
r['pure_fake_trial_gate_20261009'].update(status='INDEPENDENT_CLAUSE_ACCEPTED_PM_ADOPTED_NEW03_READY',contract_review='ACCEPTED_CONTRACT_ONLY',clause_adoption=receipt,trial_intent=intentpin,grant_id=grant)
r['first_execution_route_20261009'].update(status='CONDITIONAL_AUTHORITY_AND_CLAUSE_ADOPTED_DERIVATIVE_PREPARATION_READY',trial_intent=intentpin,contract_review_adopted=True)
r['status']='NEW_CONDITIONAL_TRIAL_CLAUSE_ADOPTED_BACKEND03_READY'
r['current_stage']='CLAUSE_ACCEPTED_NEW_CONDITIONAL_TRIAL_DERIVATIVE_READY_RUNTIME_CLOSED'
r['project_state_updates']['current_milestone']=r['current_stage'];r['project_state_updates']['active_roles']=['01'];r['project_state_updates']['waiting_roles']=['02','03','04','05','06','07','08','09']
r['next']='Existing03NEWtrialderivative/exactcommand -> PMsourcepins -> existing08finitechangedsourcecommandreview/PMfinaladoption -> publish one conditionalusercommand -> useronce -> independentactualevidence; no repeatapproval'
new=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(new)<=1048576 and P.read_bytes()==raw
tmp=D/'record-clause-adopted-next.json'
with tmp.open('xb') as f:f.write(new);f.flush();os.fsync(f.fileno())
os.replace(tmp,P);assert P.read_bytes()==new
print(json.dumps({'status':receipt['status'],'accepted_scope':scope,'pair_bytes':16208,'unchanged_inputs':15,'intent':intentpin,'02and08_contract':'DONE','03':'READY','current_command_activated':False,'actual_q0_authorized':False},separators=(',',':')))
