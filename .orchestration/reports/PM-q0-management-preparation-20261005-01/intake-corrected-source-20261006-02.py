"""Saved bytes/metadata intake and bounded rereview manifest; no source evaluation."""
import hashlib,json,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
stem='PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-management-20261006-02'
package='.orchestration/reports/'+stem+'/'
oldstem='PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-management-20261005-01'
def read(rel):
    p=ROOT/rel;assert ROOT in p.parents
    for a in (p,*p.parents):
        s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not getattr(s,'st_file_attributes',0)&0x400
    s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
    with p.open('rb') as f:
        before=__import__('os').fstat(f.fileno());b=f.read(1048577);after=__import__('os').fstat(f.fileno())
    t=p.stat();sig=lambda v:(v.st_dev,v.st_ino,v.st_size,v.st_mtime_ns)
    assert sig(s)==sig(before)==sig(after)==sig(t) and len(b)<=1048576
    b.decode('utf-8-sig',errors='strict');return b
def check(item):
    b=read(item['path']);assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256'],item['path'];return b
manifest=read('.orchestration/reports/PM-q0-management-preparation-20261005-01/correction-inputs-20261006-02.json')
assert len(manifest)==10586 and hashlib.sha256(manifest).hexdigest()=='c1db4db71fde34246cd28523ae075dbd2697cf9e6773e11a02e431218a4b6303'
old=json.loads(manifest);assert len(old['inputs'])==55
for item in old['inputs']:check(item)
ip={'path':package+'publication-integrity.json','sha256':'bb1e4b2834e23b2ceea4e2c2e8944f16eb4e55a4ab8315d4c1043bdf7a3673b1','bytes':50916}
integrity=json.loads(check(ip));assert len(integrity['outputPins'])==21
authority=integrity['authority'];assert authority['manifestSha256']=='c1db4db71fde34246cd28523ae075dbd2697cf9e6773e11a02e431218a4b6303'
check({'path':authority['activationPath'],'sha256':authority['activationSha256'],'bytes':authority['activationBytes']})
assert [(i['path'],i['bytes'],i['sha256']) for i in integrity['inputPins']]==[(i['path'],i['bytes'],i['sha256']) for i in old['inputs']]
outputs=[{k:i[k] for k in ('path','sha256','bytes')} for i in integrity['outputPins']]+[ip]
assert len({i['path'] for i in outputs})==22
expected={'shared.py','validation.py','ledger.py','control.py','core.py','observation.py','fixtures.py','test_validation.py','test_ledger.py','test_control.py','test_core.py','test_observation.py','run_fake.py','contract-fixtures.json','interfaces.md','README.md','raw-run-01.json','coverage.json','supports.json','publication-integrity.json'}
assert {i['path'] for i in outputs}=={package+n for n in expected}|{'.orchestration/reports/'+stem+'.md','.orchestration/handoffs/'+stem+'.md'}
for i in outputs:check(i)
entries=list((ROOT/package).iterdir());assert len(entries)==20 and {p.name for p in entries}==expected
for p in entries:
    s=p.lstat();assert stat.S_ISREG(s.st_mode) and not getattr(s,'st_file_attributes',0)&0x400
pins={i['path']:i for i in outputs}
for rel,sha,size in [('.orchestration/reports/'+stem+'.md','79ce7a15e83e1413da4572b52fcc3e5ee25ee4cfa5c295d1f0152d8f402810d4',11090),('.orchestration/handoffs/'+stem+'.md','46435b8d5fcb969b0fc0878ba669f66a899e2ad051ce1d57273ec703156388e4',5496)]:
    assert pins[rel]['sha256']==sha and pins[rel]['bytes']==size
pairbytes=11090+5496;packagebytes=sum(i['bytes'] for i in outputs if i['path'].startswith(package))
assert pairbytes==16586<=32768 and packagebytes==533702 and packagebytes+pairbytes==550288<=1048576
raw=json.loads(read(package+'raw-run-01.json'));cov=json.loads(read(package+'coverage.json'));support=json.loads(read(package+'supports.json'))
for k in ('attempts','launches','behaviorTests','passed','failed'):assert raw[k]==0
assert raw['status']=='NOT_RUN' and raw['actual'] is None and raw['historicalAttempt']['receipt']=='395970' and raw['historicalAttempt']['exit']==1 and raw['historicalAttempt']['underlyingCause']=='UNKNOWN' and not raw['historicalAttempt']['retry']
assert raw['historicalAttempt']['sha256']=='e155283b179a55e5ef91998c2c911073607dc1a2d5d17f22d4591a86ffec66c5'
assert not raw['historicalAttempt']['automaticApprovalReviewRejectionObserved']
for behavior in (cov['behavior'],integrity['behavior']):
    assert behavior['actual'] is None and behavior['status']=='NOT_RUN' and behavior['tests']==behavior['passed']==behavior['failed']==0
assert len(integrity['findings'])==len(cov['findingMap'])==10
for i,x in enumerate(cov['findingMap'],1):
    assert x['findingId']=='R08-MGMT-IMPL-%03d'%i and x['priority']==('P1' if i<=4 else 'P2') and x['reviewStatus']=='OPEN_PENDING_INDEPENDENT08' and x['actual'] is None and x['status']=='NOT_RUN'
assert len(support['supports'])==3 and all(s['status']=='COMPLETED_AND_CLOSED' and s['closureToolConfirmed'] for s in support['supports'])
assert len(cov['groups'])==20
oldpins={i['path']:i for i in old['inputs']}
for name in ('ledger.py','test_ledger.py'):
    assert pins[package+name]['sha256']==oldpins['.orchestration/reports/'+oldstem+'/'+name]['sha256']
excluded={i['path'] for i in old['inputs'] if i['path'].startswith('.orchestration/reports/'+oldstem+'/') or i['path'] in ('.orchestration/reports/'+oldstem+'.md','.orchestration/handoffs/'+oldstem+'.md')}
assert len(excluded)==21
reviewinputs=[{k:i[k] for k in ('path','sha256','bytes')} for i in old['inputs'] if i['path'] not in excluded]+outputs
for rel in ['.orchestration/reports/PM-q0-management-preparation-20261005-01/source-review-inputs-01.json','.orchestration/reports/'+oldstem+'/raw-run-01.json']:
    b=read(rel);reviewinputs.append({'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
assert len(reviewinputs)==len({i['path'] for i in reviewinputs})==58
inputbytes=sum(i['bytes'] for i in reviewinputs);assert inputbytes==999961
packet={'scope':'FINITE_STATIC_SOURCE_REREVIEW_NO_EXECUTION','revision':'management-implementation-20261006-02','inputs':reviewinputs,'input_bytes':inputbytes,'historical_source_policy':'Old21sourcepublications preserved and all55pins checked atPMintake; rereview reads NEWsource,acceptedcontract,finalr1review,originalsourcepinmanifest and707bytehistoricalfailure. Oldledger hashes match NEW unchanged ledger. No duplicate old implementation audit.','behavior':'NOT_RUN','actual_q0':'NO_GO','user_fake_execution':'NOT_AUTHORIZED_BY_THIS_PACKET'}
data=(json.dumps(packet,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')
assert inputbytes+len(data)<=1048576
out=DIR/'source-rereview-inputs-20261006-02.json'
with out.open('xb') as f:f.write(data)
print(json.dumps({'status':'PASS','scope':'SAVED_PUBLICATION_INTAKE_ONLY','inputs_checked':55,'outputs_checked':22,'package_leaves':20,'package_bytes':packagebytes,'pair_bytes':pairbytes,'total_publication_bytes':packagebytes+pairbytes,'old_inputs_preserved':True,'unchanged_ledger_hashes':True,'source_findings':'10OWNER_ADDRESSED_PENDING_INDEPENDENT08','behavior':'NOT_RUN','rereview_files':58,'rereview_input_bytes':inputbytes,'rereview_manifest_bytes':len(data),'rereview_total_bytes':inputbytes+len(data),'rereview_manifest_sha256':hashlib.sha256(data).hexdigest(),'limits':'Sequential saved-data integrity only, not source behavior/atomic ownership/hardlink exclusion'},separators=(',',':')))
