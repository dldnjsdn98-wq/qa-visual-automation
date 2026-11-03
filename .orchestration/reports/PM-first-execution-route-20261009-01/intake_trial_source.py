"""PM finite saved-source intake. No candidate execution/import/parser/fit helper."""
import hashlib,json,os,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
PKG='.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01'
BASE='.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-case-binding-20261009-01'
assert pathlib.Path.cwd()==ROOT
def rawread(p,limit=1048576):
 assert p.is_absolute()
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&0x400)
 s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=limit
 with p.open('rb') as f:
  a=os.fstat(f.fileno());b=f.read(limit+1);z=os.fstat(f.fileno())
 t=p.stat();sig=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns)
 assert sig(s)==sig(a)==sig(z)==sig(t) and len(b)<=limit;return b
def read(rel):
 p=ROOT/rel;assert ROOT in p.parents and '..' not in p.parts;return rawread(p)
def pin(rel):
 b=read(rel);b.decode('utf-8');return {'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def pairs(rows):
 d={}
 for k,v in rows:assert k not in d;d[k]=v
 return d
def decode(b):return json.loads(b.decode('utf-8'),object_pairs_hook=pairs)
def save(name,obj):
 with (D/name).open('xb') as f:f.write((json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode())
ip=pin(PKG+'/publication-integrity.json')
assert ip['bytes']==39651 and ip['sha256']=='b71058df3818b190eb67fbb75cc4058fc26ee6f9a724c8c67214a4040318cc5d'
j=decode(read(ip['path']));assert len(j['outputs'])==25
assert sum(x['bytes'] for x in j['outputs'])==764586
unique={}
for row in j['outputs']+j['coreInputPins']+j['currentAuthorityPins']+j['historicalAuthorityPins']+j['historyContextPins']+[ip]:
 expected={k:row[k] for k in ('path','bytes','sha256')}
 assert pin(row['path'])==expected,row['path']
 if row['path'] in unique:assert unique[row['path']]==expected
 unique[row['path']]=expected
assert len(unique)==136 and sum(x['bytes'] for x in unique.values())==2778026
assert len(j['coreInputPins'])==60 and sum(x['bytes'] for x in j['coreInputPins'])==1021613
assert len(j['currentAuthorityPins'])==5 and sum(x['bytes'] for x in j['currentAuthorityPins'])==33109
assert len(j['historicalAuthorityPins'])==6 and sum(x['bytes'] for x in j['historicalAuthorityPins'])==39464
assert len(j['historyContextPins'])==46 and sum(x['bytes'] for x in j['historyContextPins'])==930138
assert len(j['sourceBindings'])==22
changed={'preflight.py','wrapper.ps1','README.md','coverage.json','static-cases.json','expected-case-inventory.json'}
preserved=[]
for row in j['sourceBindings']:
 if row['name'] not in changed:
  assert read(PKG+'/'+row['name'])==read(BASE+'/'+row['name']);preserved.append(row['name'])
assert len(preserved)==16
assert read(PKG+'/expected-case-inventory.json')==read(BASE+'/expected-case-inventory.json')
old=decode(read(BASE+'/static-cases.json'));new=decode(read(PKG+'/static-cases.json'))
for k in ['historicalCases','cases','residualCases','bindingCases','wireDeclarations','residualWireDeclarations']:assert new[k]==old[k],k
assert sum(len(new[k]) for k in ['historicalCases','cases','residualCases','bindingCases'])==121
assert len(new['trialCases'])==24 and all(x['status']=='NOT_RUN' and x['actual'] is None for x in new['trialCases'])
m=decode(read(PKG+'/wrapper-inputs.json'))
assert m['fixedLaunch']['userCommandActivated'] is False and m['runtime']['transitiveClosureComplete'] is False
assert m['trialAdmission']['mode']=='PURE_FAKE_ONE_SHOT_PARTIAL_RUNTIME'
assert m['trialAdmission']['grantId']=='PM-PURE-FAKE-TRIAL-20261009-01'
assert pin(m['trialAdmission']['activationPin']['path'])==m['trialAdmission']['activationPin']
known=decode(read('.orchestration/reports/PM-first-execution-route-20261009-01/known-launcher-inputs.json'))
roles=['VENV_LAUNCHER','VENV_CONFIG','CONFIGURED_BASE']
expectedknown=[{'role':role,'bytes':x['bytes'],'sha256':x['sha256']} for role,x in zip(roles,known['pins'])]
assert m['trialAdmission']['knownStartupPins']==expectedknown
cfgraw=read('.venv/pyvenv.cfg');settings={}
for line in cfgraw.decode('utf-8-sig').splitlines():
 if '=' in line:
  k,v=line.split('=',1);settings[k.strip()]=v.strip()
basepath=pathlib.Path(settings['executable']);assert basepath.is_absolute() and basepath.name.lower()=='python.exe'
paths=[ROOT/'.venv/Scripts/python.exe',ROOT/'.venv/pyvenv.cfg',basepath]
for p,row in zip(paths,expectedknown):
 try:b=rawread(p,33554432)
 except Exception:raise AssertionError('KNOWN_SAVED_FILE_READ_FAILED:'+row['role']) from None
 assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['role']
assert sum(x['bytes'] for x in expectedknown)==379695
budgets=j['budgets'];assert budgets['manifest']==25632 and budgets['corePacket']==1047245<=1048576 and budgets['authorityPacket']==58741<=65536
assert sum(x['bytes'] for x in j['outputs'])+ip['bytes']==804237<=1048576
assert not (ROOT/'.orchestration/reports/PM-pure-fake-trial-execution-20261009-01').exists()
assert not (D/'trial-final-adoption-receipt.json').exists()
ownerreport=unique[PKG+'.md'];ownerhandoff=unique['.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01.md']
assert ownerreport['bytes']==16275 and ownerreport['sha256']=='ed73f627e1fff5c3e47f8d93e76dc51347fd21cc4501eded2661069f24215fa2'
assert ownerhandoff['bytes']==7268 and ownerhandoff['sha256']=='45d73a007afb9183fc3e8362cffa3b582db5b1a4e9ec7170b62f64b3c8743226'
assert ownerreport['bytes']+ownerhandoff['bytes']==23543<=32768
index={'schema':'pm-conditional-trial-source-command-review-inputs/1','revision':'pure-fake-trial-admission-20261009-01','inputs':list(unique.values()),'metadata_input_count':136,'metadata_input_bytes':2778026,'known_startup_roles':expectedknown,'known_startup_bytes':379695,'private_base_locator_withheld':True,'all_named_roles':139,'scope':'NEW_CHANGED_TRIAL_SOURCE_AND_EXACT_COMMAND_ONLY_BEHAVIOR_NOT_RUN','candidate_execution':'NOT_RUN','current_command_activated':False,'actual_q0_authorized':False}
save('trial-source-review-inputs.json',index)
receipt={'status':'PASS_PM_EXACT_TRIAL_SOURCE_SAVED_DATA_INTAKE_ONLY','index':pin('.orchestration/reports/PM-first-execution-route-20261009-01/trial-source-review-inputs.json'),'metadata_inputs':136,'metadata_bytes':2778026,'known_roles':3,'known_bytes':379695,'package_pair_bytes':804237,'owner_pair_bytes':23543,'integrity':ip,'preserved_source_leaves':preserved,'prior_declarations':121,'new_trial_designs_not_run':24,'wire_declarations':16,'core_packet_bytes':1047245,'authority_packet_bytes':58741,'whole_owner_pair_read':'21e98e/exit0_complete','independent_source_command_review':'PENDING','candidate_execution':'NOT_RUN','evidence_reservation_final_record':'NOT_CREATED','current_command_activated':False,'actual_q0_authorized':False,'limitations':'Sequential saved-data/file identity only; no syntax/import/runtime/behavior/fit/atomicity/containment proof'}
save('trial-source-intake-receipt.json',receipt);print(json.dumps(receipt,separators=(',',':')))
