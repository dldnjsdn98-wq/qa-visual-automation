"""Saved source bytes/metadata intake; minimal source diff, no source evaluation."""
import difflib,hashlib,json,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
stem='PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-management-20261006-03';pkg='.orchestration/reports/'+stem+'/'
oldstem='PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-management-20261006-02';oldpkg='.orchestration/reports/'+oldstem+'/'
def read(rel):
    p=ROOT/rel;assert ROOT in p.parents
    for a in (p,*p.parents):
        s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not getattr(s,'st_file_attributes',0)&0x400
    s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
    b=p.read_bytes();t=p.stat();assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns)
    b.decode('utf-8-sig',errors='strict');return b
def check(i):
    b=read(i['path']);assert len(b)==i['bytes'] and hashlib.sha256(b).hexdigest()==i['sha256'],i['path'];return b
manifestrel='.orchestration/reports/PM-q0-management-preparation-20261005-01/correction-inputs-20261006-03.json'
b=read(manifestrel);assert len(b)==11806 and hashlib.sha256(b).hexdigest()=='61a9560d43ae855e086ab33971f015fd347578610ff35cf55c9ad15e14df2899'
old=json.loads(b);assert len(old['inputs'])==59
for i in old['inputs']:check(i)
selfpin={'path':pkg+'publication-integrity.json','bytes':56502,'sha256':'4e6fcea963f783719566d0e7c4d9e6b4354b113dab8acd3cd11a509808eab82a'}
integrity=json.loads(check(selfpin));assert len(integrity['inputPins'])==59 and len(integrity['outputPins'])==21
assert [(i['path'],i['bytes'],i['sha256']) for i in integrity['inputPins']]==[(i['path'],i['bytes'],i['sha256']) for i in old['inputs']]
authority=integrity['authority'];activation=dict(authority['activation'])
assert activation=={'path':'.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-residual003-corrections-20261006-03.md','bytes':7960,'sha256':'d4a5f504569854e31ab77fae610bee4ff9437d7845ad70d96422ee3c69ca70b4'}
check(activation)
outputs=[{k:i[k] for k in ('path','bytes','sha256')} for i in integrity['outputPins']]+[selfpin]
names={'shared.py','validation.py','ledger.py','control.py','core.py','observation.py','fixtures.py','test_validation.py','test_ledger.py','test_control.py','test_core.py','test_observation.py','run_fake.py','contract-fixtures.json','interfaces.md','README.md','raw-run-01.json','coverage.json','supports.json','publication-integrity.json'}
assert len(outputs)==len({i['path'] for i in outputs})==22
assert {i['path'] for i in outputs}=={pkg+n for n in names}|{'.orchestration/reports/'+stem+'.md','.orchestration/handoffs/'+stem+'.md'}
for i in outputs:check(i)
entries=list((ROOT/pkg).iterdir());assert len(entries)==20 and {p.name for p in entries}==names
for p in entries:
    s=p.lstat();assert stat.S_ISREG(s.st_mode) and not getattr(s,'st_file_attributes',0)&0x400
newpins={i['path']:i for i in outputs};oldpins={i['path']:i for i in old['inputs']}
for rel,sha,size in [('.orchestration/reports/'+stem+'.md','31adebbc3ba554cc9d448c923da2208a5f8e1361b056688083a145cf021554ca',9362),('.orchestration/handoffs/'+stem+'.md','a6dd1b47c2c82f6fc6d01aa39835a5b5c0f50fe9407d221eab12dc3befa967bc',4398)]:
    assert newpins[rel]['sha256']==sha and newpins[rel]['bytes']==size
packagebytes=sum(i['bytes'] for i in outputs if i['path'].startswith(pkg));pairbytes=9362+4398
assert packagebytes==555493 and pairbytes==13760<=32768 and packagebytes+pairbytes==569253<=1048576
stable=['shared.py','core.py','observation.py','control.py','fixtures.py','ledger.py','test_control.py','test_ledger.py','contract-fixtures.json']
for name in stable:assert newpins[pkg+name]['sha256']==oldpins[oldpkg+name]['sha256']
before=read(oldpkg+'validation.py').decode('utf-8-sig').splitlines();after=read(pkg+'validation.py').decode('utf-8-sig').splitlines()
changes=[op for op in difflib.SequenceMatcher(None,before,after,autojunk=False).get_opcodes() if op[0]!='equal']
assert len(changes)==1 and changes[0][0]=='insert' and changes[0][4]-changes[0][3]==2
inserted=after[changes[0][3]:changes[0][4]];assert 'DECLARATION' in inserted[0] and 'DECLARATION_ONLY' in inserted[1]
raw=json.loads(read(pkg+'raw-run-01.json'));cov=json.loads(read(pkg+'coverage.json'));support=json.loads(read(pkg+'supports.json'))
assert all(raw[k]==0 for k in ('attempts','launches','behaviorTests','passed','failed')) and raw['actual'] is None and raw['status']=='NOT_RUN'
hist=raw['historicalAttempt'];assert hist['receipt']=='395970' and hist['exit']==1 and hist['underlyingCause']=='UNKNOWN' and not hist['retry'] and not hist['automaticApprovalReviewRejectionObserved']
assert cov['behavior']['tests']==cov['behavior']['passed']==cov['behavior']['failed']==0 and cov['behavior']['actual'] is None and cov['behavior']['status']=='NOT_RUN'
assert len(cov['findingMap'])==10
for f in cov['findingMap']:
    assert f['actual'] is None and f['status']=='NOT_RUN'
    assert f['reviewStatus']==('OPEN_PENDING_INDEPENDENT08' if f['findingId']=='R08-MGMT-IMPL-003' else 'CLOSED_SOURCE_ONLY')
assert support['support']['status']=='COMPLETED_AND_CLOSED' and support['support']['closePreviousStatus']=='completed'
assert support['support']['agent_id']=='01a11186-3663-7fe3-83fe-7fdd5f8f950d'
excluded={i['path'] for i in old['inputs'] if i['path'].startswith(oldpkg) or i['path'] in ('.orchestration/reports/'+oldstem+'.md','.orchestration/handoffs/'+oldstem+'.md')}
assert len(excluded)==22
excluded|={'.orchestration/reports/PM-q0-management-preparation-20261005-01/correction-inputs-20261006-02.json','docs/prompts/02_architect.md','.orchestration/reports/PM-q0-management-preparation-20261005-01/user-python-evidence-20261005-01.json'}
assert len([i for i in old['inputs'] if i['path'] in excluded])==25
reviewinputs=[dict(i) for i in old['inputs'] if i['path'] not in excluded]+outputs+[{'path':manifestrel,'bytes':11806,'sha256':'61a9560d43ae855e086ab33971f015fd347578610ff35cf55c9ad15e14df2899'},activation]
assert len(reviewinputs)==len({i['path'] for i in reviewinputs})==58
inputbytes=sum(i['bytes'] for i in reviewinputs);assert inputbytes==1034691
obj={'scope':'RESIDUAL003_ONLY_STATIC_REVIEW_NO_EXECUTION','revision':'management-implementation-20261006-03','inputs':reviewinputs,'input_bytes':inputbytes,'history_policy':'All59oldinputscheckedpreserved; replaceoldR2package/pair withNEW22outputs; omitobsoleteR2runner manifest,architectroleprompt anduser-versioncontext fromresidualaudit. Current59manifest/current03authority/latestR2review/acceptedcontract/707failure/originalpinmanifest included. Stable9leafhashes verified; prior9CLOSED_SOURCE_ONLY notreaudited.','behavior':'NOT_RUN','actual_q0':'NO_GO','qualifying_guide':'NOT_AUTHORIZED','support_deviation':'Unnecessarybroadinventoryerrors recorded fromexistingreceipt; no deniedpath reaccess/retry/bypass'}
data=(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert inputbytes+len(data)<=1048576
with (DIR/'source-rereview-inputs-20261006-03.json').open('xb') as f:f.write(data)
print(json.dumps({'status':'PASS','scope':'SAVED_R3_SOURCE_PUBLICATION_NOT_ACCEPTANCE','old_inputs_checked':59,'new_artifacts':22,'package_leaves':20,'package_bytes':packagebytes,'pair_bytes':pairbytes,'total_publication_bytes':packagebytes+pairbytes,'stable_leaf_hashes':9,'validation_diff':'ONE_TWO_LINE_INSERTION_ONLY','source003':'OWNER_ADDRESSED_PENDING08','behavior':'NOT_RUN','review_files':58,'review_input_bytes':inputbytes,'review_manifest_bytes':len(data),'review_total_bytes':inputbytes+len(data),'review_manifest_sha256':hashlib.sha256(data).hexdigest(),'limitations':'Sequentialbyteintegrity only; no source/import/serializer execution or hardlink/atomic ownership guarantee'},separators=(',',':')))
