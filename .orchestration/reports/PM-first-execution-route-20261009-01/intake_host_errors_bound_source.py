"""PM named bound-source saved identity/domain/preservation intake only."""
import hashlib,json,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
STEM='PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-host-errors-bound-source-20261009-01'
REL='.orchestration/reports/'+STEM;PACKAGE=ROOT/REL
PARENT=ROOT/'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2'
assert pathlib.Path.cwd()==ROOT
def read(p,cap=1048576):
 assert p.is_absolute() and ROOT in p.parents and '..' not in p.parts
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&0x400)
 s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=cap
 a=p.read_bytes();b=p.read_bytes();t=p.stat()
 assert a==b and(s.st_ino,s.st_size,s.st_mtime_ns)==(t.st_ino,t.st_size,t.st_mtime_ns)
 a.decode('utf-8-sig');return a
def pin(p,cap=1048576):
 b=read(p,cap);return dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def check(x):assert pin(ROOT/x['path'])==x,x['path']
ip=PACKAGE/'publication-integrity.json';integ_pin=pin(ip,65536)
assert integ_pin['bytes']==51629 and integ_pin['sha256']=='a51619f0210a667b923800f36b7e7a87a9cc8680e7b346ac6f28d86633ad0bab'
i=json.loads(read(ip));m=json.loads(read(PACKAGE/'wrapper-inputs.json'))
assert i['status']==m['executionStatus']=='SOURCE_PREPARATION_ONLY_NOT_RUN'
assert i['owner_source_status']==m['owner_source_status']=='READY_FOR_REVIEW'
assert m['revision']=='host-errors-bound-source-20261009-01' and m['package']==REL
assert i['commandStatus']=='NO_EXECUTION_COMMAND' and 'exactCommand' not in i and 'trialAdmission' not in m
for flag in ['userCommandActivated','arbitraryCommandAllowed','retryAllowed']:assert m['fixedLaunch'][flag] is False
for container in [m,i]:
 for key in ['user_run_authorized','new_grant_authorized','newIntentCreated','newReservationCreated','newEvidenceCreated','newExternalFinalCreated']:assert container['sourcePreparation'][key] is False
source=m['artifacts'];assert len(source)==22 and len({x['name'] for x in source})==22
assert i['sourceBindings']==source and i['consumerSourceBindings']==m['sourceBindings']
source_names={x['name'] for x in source};assert m['sourceBindings']['wrapperPackage']==m['sourceBindings']['preflightPackage']==REL
for leaf in ['manifest','integrity','preflight']:
 expected={'manifest':'wrapper-inputs.json','integrity':'publication-integrity.json','preflight':'preflight.py'}[leaf]
 assert m['sourceBindings'][leaf]==REL+'/'+expected
owner_paths={'.orchestration/reports/'+STEM+'.md','.orchestration/handoffs/'+STEM+'.md'}
assert set(m['sourceBindings']['ownerPair'])==owner_paths
outputs=i['outputs'];assert len(outputs)==25 and len({x['path'] for x in outputs})==25
expected={REL+'/'+n for n in source_names|{'wrapper-inputs.json'}}|owner_paths
assert {x['path'] for x in outputs}==expected and ip.relative_to(ROOT).as_posix() not in expected
for x in outputs:check(x)
manifest_pin=pin(PACKAGE/'wrapper-inputs.json');assert manifest_pin['bytes']==18695 and manifest_pin['sha256']=='8cdda3ecd0021332af4b0fd5990bdf94d0263a676bff7070ab8aa2784f4b97ab'
for x in source:assert pin(PACKAGE/x['name'])==dict(path=REL+'/'+x['name'],bytes=x['bytes'],sha256=x['sha256'])
for key in ['parentManifest','parentIntegrity','acceptedWrapper']:check(i['historicalProof']['sourceSeal'][key])
pm=json.loads(read(PARENT/'wrapper-inputs.json'));pi=json.loads(read(PARENT/'publication-integrity.json'))
assert source_names=={x['name'] for x in pm['artifacts']}
unchanged=source_names-{'wrapper.ps1','preflight.py','README.md'};assert len(unchanged)==19
for n in sorted(unchanged):assert read(PACKAGE/n)==read(PARENT/n),n
assert m['expectedCaseBinding']==pm['expectedCaseBinding']
assert m['limits']==pm['limits'] and m['actual'] is None and m['completeness']['caseIds']==[]
hist=i['historicalProof']
for nk,pk in [('coreInputPins','coreInputPins'),('closedTrialAuthorityPins','currentAuthorityPins'),('historicalAuthorityPins','historicalAuthorityPins'),('historyContextPins','historyContextPins')]:assert hist[nk]==pi[pk],nk
for k in ['lineage','policyMapping','sourcePreparation','trialAdmission','externalFinalAdoption']:assert hist[k]==pm[k],k
assert hist['cause']==hist['start']==hist['reservationConsumption']=='UNKNOWN' and hist['rawHistoricalDomainsRequeried'] is False
domains=i['currentInputDomains'];assert domains['manifest']==manifest_pin
# These fields are literal references to arrays inside the externally sealed
# manifest, not duplicated arrays. Resolve only these two fixed references.
assert domains['core']['pins']=='sealed manifest inputs'
assert domains['sourceAuthority']['pins']=='sealed manifest currentAuthority'
core=m['inputs'];authority=m['currentAuthority'];union={}
for x in [*core,*authority]:
 if x['path'] in union:assert union[x['path']]==x
 union[x['path']]=x
for x in union.values():check(x)
cb=sum(x['bytes'] for x in core);ab=sum(x['bytes'] for x in authority);ub=sum(x['bytes'] for x in union.values())
assert len(core)==31 and cb==m['inputBytes']==905548
assert len(authority)==5 and ab==m['authorityBytes']==30515
assert domains['core']['paths']==31 and domains['core']['bytes']==cb
assert domains['sourceAuthority']['paths']==5 and domains['sourceAuthority']['bytes']==ab
assert len(union)==35 and ub==924992 and domains['context']['paths']==35 and domains['context']['bytes']==ub
assert domains['globalInput1MiBClaim'] is False
mb=manifest_pin['bytes'];nonself=sum(x['bytes'] for x in outputs);whole=nonself+integ_pin['bytes']
pair=[x for x in outputs if x['path'] in owner_paths];pair_bytes=sum(x['bytes'] for x in pair)
assert cb+mb<=1048576 and ab+mb<=65536 and ub<=1048576 and mb<=min(27000,1048576-cb,65536-ab)
assert pair_bytes<=32768 and whole<=1048576 and (PACKAGE/'expected-case-inventory.json').stat().st_size<=131072
assert nonself==i['budgets']['nonself25Bytes']==752844 and pair_bytes==i['budgets']['ownPair']==16734
assert sum(x['bytes'] for x in source)==i['budgets']['source22']==717415
wrapper=read(PACKAGE/'wrapper.ps1');accepted=read(ROOT/i['historicalProof']['sourceSeal']['acceptedWrapper']['path'])
newname=STEM.encode();oldname=b'PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-host-errors-source-20261009-01'
assert wrapper.count(newname)==1 and wrapper.replace(newname,oldname)==accepted
wl=wrapper.decode('utf-8-sig').splitlines();pl=read(PACKAGE/'preflight.py').decode('utf-8-sig').splitlines()
assert wl[9]=='try { [Console]::Out.Write("PREPARATION_ONLY_EXECUTION_DISABLED`n") } catch {}' and wl[10]=='return'
assert pl[1]=='raise SystemExit("PREPARATION_ONLY_EXECUTION_DISABLED")' and pl[8]=='import sys' and all(x.startswith('#') for x in pl[2:8])
assert domains['sourceAuthority']['status'] and i['PMFinalActivation']=='NOT_CREATED_NOT_AUTHORIZED'
receipt=dict(status='PASS_PM_EXACT_BOUND_SOURCE_SAVED_DATA_INTAKE_ONLY',integrity=integ_pin,manifest=manifest_pin,wrapper=pin(PACKAGE/'wrapper.ps1'),preflight=pin(PACKAGE/'preflight.py'),owner_pair=pair,pair_bytes=pair_bytes,outputs_checked=26,declared_package_leaves=24,nonself_bytes=nonself,package_pair_bytes=whole,current_core_paths=31,current_core_bytes=cb,current_source_authority_paths=5,current_source_authority_bytes=ab,unique_current_external_paths=35,unique_current_external_bytes=ub,core_packet_bytes=cb+mb,authority_packet_bytes=ab+mb,unchanged_parent_leaves=sorted(unchanged),historical_arrays_preserved=True,historical_raw_requery=False,accepted_wrapper_inverse_text_exact=True,both_entry_veto_prefixes_match=True,preflight_full_semantic_delta='DEFERRED_TO_INDEPENDENT08_SOURCE_REVIEW',candidate_syntax='NOT_RUN',candidate_execution='NOT_RUN',behavior_tests=0,user_run_authorized=False,new_grant_authorized=False,actual_q0_authorized=False,limitation='Named declared output identities, stored text/JSON/size/hash only; no directory-wide extra-file inventory, target parser/runtime/behavior/host/atomicity/containment proof; owner submission is not independent approval')
out=DIR/'host-errors-bound-source-intake-receipt.json';b=(json.dumps(receipt,ensure_ascii=False,separators=(',',':'))+'\n').encode()
with out.open('xb') as f:f.write(b)
assert read(out)==b
print(json.dumps(dict(receipt=pin(out),intake=receipt)))
