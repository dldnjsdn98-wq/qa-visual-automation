"""PM exact finite saved-data intake only. No candidate parser/import/runtime/helper."""
import hashlib,json,os,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
PREFIX='.orchestration/reports/PM-first-execution-route-20261009-01/'
D=ROOT/PREFIX
OLD='.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01'
PKG=OLD+'-r2'
assert pathlib.Path.cwd()==ROOT
def read(rel):
 p=ROOT/rel;assert ROOT in p.parents and '..' not in p.parts
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&0x400)
 s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
 with p.open('rb') as f:
  a=os.fstat(f.fileno());b=f.read(1048577);z=os.fstat(f.fileno())
 t=p.stat();sig=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns)
 assert sig(s)==sig(a)==sig(z)==sig(t) and len(b)<=1048576
 b.decode('utf-8');return b
def pairs(rows):
 d={}
 for k,v in rows:assert k not in d;d[k]=v
 return d
def load(rel):return json.loads(read(rel).decode('utf-8'),object_pairs_hook=pairs)
def pin(rel):
 b=read(rel);return {'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def plain(row):return {k:row[k] for k in ('path','bytes','sha256')}
def save(name,obj):
 b=(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(b)<=1048576
 with (D/name).open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(PREFIX+name)==b
 return pin(PREFIX+name)
ip=pin(PKG+'/publication-integrity.json')
assert ip['sha256']=='0df217303fc5c6266d70a5ddb073ff0013bcc9abe8e20d210b807beadebd9da4'
assert ip['bytes']==46019<=65536
j=load(ip['path']);m=load(PKG+'/wrapper-inputs.json');prior=load(OLD+'/publication-integrity.json');oldm=load(OLD+'/wrapper-inputs.json')
oldidx=load(PREFIX+'trial-source-review-inputs.json')
assert len(oldidx['inputs'])==136 and sum(x['bytes'] for x in oldidx['inputs'])==2778026
unique={};priorunique={};current={}
def check_add(rows,target):
 for row in rows:
  expected=plain(row);assert pin(row['path'])==expected,row['path']
  if row['path'] in target:assert target[row['path']]==expected,row['path']
  target[row['path']]=expected
check_add(oldidx['inputs'],priorunique)
check_add(j['coreInputPins']+j['currentAuthorityPins']+j['historicalAuthorityPins']+j['historyContextPins'],current)
assert len(current)==113 and sum(x['bytes'] for x in current.values())==2085406
check_add(list(priorunique.values())+list(current.values()),unique)
assert len(unique)==141 and sum(x['bytes'] for x in unique.values())==2817089
check_add(j['outputs']+[ip],unique)
assert len(j['outputs'])==25 and sum(x['bytes'] for x in j['outputs'])==759527
assert len(unique)==167 and sum(x['bytes'] for x in unique.values())==3622635
assert len(j['coreInputPins'])==60 and sum(x['bytes'] for x in j['coreInputPins'])==1021613
assert len(j['currentAuthorityPins'])==5 and sum(x['bytes'] for x in j['currentAuthorityPins'])==33115
assert len(j['historicalAuthorityPins'])==6 and sum(x['bytes'] for x in j['historicalAuthorityPins'])==39464
assert len(j['historyContextPins'])==49 and sum(x['bytes'] for x in j['historyContextPins'])==1041749<=1048576
oldctx={x['path'] for x in prior['historyContextPins']};newctx={x['path'] for x in j['historyContextPins']}
assert len(oldctx-newctx)==8 and len(newctx-oldctx)==11
assert (oldctx-newctx)<=set(priorunique)
assert set(priorunique)-set(current) and len(set(priorunique)-set(current))==28
assert j['priorImmutablePacket']['integrityPin']==pin(OLD+'/publication-integrity.json')
assert j['priorImmutablePacket']['paths']==136 and j['priorImmutablePacket']['bytes']==2778026
assert len(j['sourceBindings'])==22
preserved=[]
for row in j['sourceBindings']:
 assert pin(PKG+'/'+row['name'])=={'path':PKG+'/'+row['name'],'bytes':row['bytes'],'sha256':row['sha256']}
 if row['name'] not in {'wrapper.ps1','preflight.py','README.md','coverage.json','static-cases.json'}:
  assert read(PKG+'/'+row['name'])==read(OLD+'/'+row['name']);preserved.append(row['name'])
assert len(preserved)==17
assert read(PKG+'/expected-case-inventory.json')==read('.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-exact-cases-20261009-01/expected-case-inventory.json')
oldcases=load(OLD+'/static-cases.json');newcases=load(PKG+'/static-cases.json')
for key in ['historicalCases','cases','residualCases','bindingCases','wireDeclarations','residualWireDeclarations']:assert newcases[key]==oldcases[key],key
assert sum(len(newcases[k]) for k in ['historicalCases','cases','residualCases','bindingCases'])==121
assert len(newcases['trialCases'])==24 and all(x['actual'] is None and x['status']=='NOT_RUN' for x in newcases['trialCases'])
oldtrials={x['id']:x for x in oldcases['trialCases']};newtrials={x['id']:x for x in newcases['trialCases']}
assert set(oldtrials)==set(newtrials) and {k for k in oldtrials if oldtrials[k]!=newtrials[k]}=={'T07','T16','T24'}
for key in ['inputs','policyMapping','lineage','completeness','limits','runtime','historicalAuthority','expectedCaseBinding','evidence']:assert m[key]==oldm[key],key
for ik,mk in [('sourceBindings','artifacts'),('coreInputPins','inputs'),('currentAuthorityPins','currentAuthority'),('historicalAuthorityPins','historicalAuthority'),('trialAdmission','trialAdmission'),('expectedCaseBinding','expectedCaseBinding'),('externalFinalAdoption','externalFinalAdoption'),('sourcePreparation','sourcePreparation')]:assert j[ik]==m[mk],ik
assert m['package']==PKG and m['revision']=='pure-fake-trial-admission-20261009-01-r2'
assert m['fixedLaunch']['userCommandActivated'] is False and m['runtime']['transitiveClosureComplete'] is False
assert m['trialAdmission']['grantId']=='PM-PURE-FAKE-TRIAL-20261009-01'
assert m['trialAdmission']['mode']=='PURE_FAKE_ONE_SHOT_PARTIAL_RUNTIME'
assert pin(m['trialAdmission']['activationPin']['path'])==m['trialAdmission']['activationPin']
oldintent=load(PREFIX+'conditional-trial-activation-intent.json');intent=load(PREFIX+'conditional-trial-activation-intent-r2.json')
expected=json.loads(json.dumps(oldintent));expected['derivative']=PKG;expected['fixedLaunchTemplate']['argv'][3]=PKG+'/preflight.py'
assert intent==expected and m['fixedLaunch']['argv']==intent['fixedLaunchTemplate']['argv']
assert m['trialAdmission']['knownStartupPins']==oldm['trialAdmission']['knownStartupPins']==intent['knownStartupPins']
assert sum(x['bytes'] for x in intent['knownStartupPins'])==379695
assert not (ROOT/intent['evidencePath']).exists() and not (ROOT/intent['reservationPath']).exists()
assert not (D/'trial-final-adoption-receipt.json').exists()
manifestpin=pin(PKG+'/wrapper-inputs.json');wrapperpin=pin(PKG+'/wrapper.ps1')
assert manifestpin['bytes']==26482 and manifestpin['sha256']=='50aa1c930b3c1d2d03c0044e5c90ab58d97acd673367722e579b8f8dfb57bc2b'
assert wrapperpin['bytes']==69305 and wrapperpin['sha256']=='f69225b5f7c146d7b242a22f15337a0062a0c6e1e3b564677006ec3c02672bde'
assert j['budgets']['corePacket']==1021613+manifestpin['bytes']==1048095<=1048576
assert j['budgets']['authorityPacket']==33115+manifestpin['bytes']==59597<=65536
assert manifestpin['bytes']<=min(27000,1048576-1021613,65536-33115)==26963
reportpin=pin(PKG+'.md');handoffpin=pin('.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2.md')
assert reportpin['bytes']==12653 and handoffpin['bytes']==6463 and reportpin['bytes']+handoffpin['bytes']==19116<=32768
command=j['exactCommand'];assert type(command) is str and len(command.encode())==669<=2048
assert wrapperpin['sha256'] in command and manifestpin['sha256'] in command and ip['sha256'] not in command
for rel in [reportpin['path'],handoffpin['path']]:assert '\n'+command+'\n' in read(rel).decode()
assert sum(x['bytes'] for x in j['outputs'])+ip['bytes']==805546<=1048576
index={'schema':'pm-conditional-trial-r2-source-command-review-inputs/1','revision':m['revision'],'inputs':list(unique.values()),'metadata_input_count':167,'metadata_input_bytes':3622635,'current_scoped_external_count':113,'current_scoped_external_bytes':2085406,'prior_preservation_inputs':136,'prior_preservation_bytes':2778026,'combined_external_count':141,'combined_external_bytes':2817089,'finite_context_count':49,'finite_context_bytes':1041749,'removed_context_paths':sorted(oldctx-newctx),'added_context_paths':sorted(newctx-oldctx),'known_startup_roles':intent['knownStartupPins'],'known_startup_bytes':379695,'known_startup_raw_requery':'NOT_RUN','mutable_ancillary_observations':'NOT_IMMUTABLE_REVIEW_DEPENDENCIES','scope':'R08_TRIAL_001_002_AND_R2_PATH_INTENT_SEALS_BUDGET_PRESERVATION_ONLY','candidate_execution':'NOT_RUN','current_command_activated':False,'actual_q0_authorized':False}
indexpin=save('trial-source-r2-review-inputs.json',index)
receipt={'status':'PASS_PM_EXACT_R2_SOURCE_COMMAND_SAVED_DATA_INTAKE_ONLY','index':indexpin,'integrity':ip,'wrapper':wrapperpin,'manifest':manifestpin,'report':reportpin,'handoff':handoffpin,'metadata_inputs':167,'metadata_bytes':3622635,'prior136_preserved':True,'preserved_original16_plus_inventory':preserved,'old121_and_wire16_preserved':True,'changed_trial_design_ids':['T07','T16','T24'],'all24_actual_not_run':True,'source_package_pair_bytes':805546,'owner_pair_bytes':19116,'core_packet_bytes':1048095,'active_packet_bytes':59597,'context49_bytes':1041749,'known3_reused_reference_bytes':379695,'known3_current_raw_requery':'NOT_RUN','whole_owner_pair_read':'a49561/exit0_complete','backend_execution':{'id':'01a11e6d-e249-7ac0-9abc-352388d7a47b','status':'completed','error':None,'startedAt':1791511880,'completedAt':1791513100,'durationMs':1219709},'independent_re_review':'PENDING','candidate_execution':'NOT_RUN','current_command_activated':False,'actual_q0_authorized':False,'limitations':'Sequential saved-file/JSON/size/hash/byte comparison only; no candidate syntax/behavior/fit/atomicity/containment/known-runtime requalification'}
save('trial-source-r2-intake-receipt.json',receipt)
print(json.dumps(receipt,separators=(',',':')))
