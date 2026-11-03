"""Read-only saved publication intake; no source evaluation."""
import hashlib, json, pathlib, stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
def read(p):
    p=ROOT/p
    assert ROOT in p.parents
    for a in (p,*p.parents):
        s=a.lstat(); assert not stat.S_ISLNK(s.st_mode) and not getattr(s,'st_file_attributes',0)&0x400
    s=p.stat(); assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
    with p.open('rb') as f:
        data=f.read(1048577)
    t=p.stat(); assert (s.st_ino,s.st_size,s.st_mtime_ns)==(t.st_ino,t.st_size,t.st_mtime_ns)
    data.decode('utf-8-sig',errors='strict')
    return data
manifest=read('.orchestration/reports/PM-q0-management-preparation-20261005-01/source-review-inputs-01.json')
assert len(manifest)==9984 and hashlib.sha256(manifest).hexdigest()=='f66f7835708505e8a954339a67ad219fe1da47e8db93e1a6f40e1a8ee2c15eb8'
items=json.loads(manifest)['inputs'];assert len(items)==53
for item in items:
    b=read(item['path']);assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256'],item['path']
name='REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-management-source-20261005-01.md'
report=read('.orchestration/reports/'+name)
handoff=read('.orchestration/handoffs/'+name)
assert len(report)==28607 and hashlib.sha256(report).hexdigest()=='d931e5929e2f15a4d2eb4a1552f8d42aaebffeb07bdf81095b25898a72952319'
assert len(handoff)==4052 and hashlib.sha256(handoff).hexdigest()=='c63536a20fa5edd06ed6a097d08d8f987d6185c5f54326905c7f1e6ea1dd1801'
assert len(report)+len(handoff)<=32768
text=report.decode('utf-8'); handtext=handoff.decode('utf-8')
assert '**Source review_result: CHANGES_REQUESTED.**' in text and 'NO_GO for the current frozen revision' in text
for n in range(1,11):assert '### R08-MGMT-IMPL-%03d'%n in text
assert 'CLOSED_BEHAVIOR_NOT_RUN' in text and 'CHANGES_REQUESTED' in handtext
assert 'NO_GO' in handtext and 'Tests0/PASS0/FAIL0' in handtext
print(json.dumps({'status':'PASS','scope':'FINAL08_PAIR_AND53_SAVED_PINS_ONLY','report_sha256':hashlib.sha256(report).hexdigest(),'report_bytes':len(report),'handoff_sha256':hashlib.sha256(handoff).hexdigest(),'handoff_bytes':len(handoff),'pair_bytes':len(report)+len(handoff),'verdict':'CHANGES_REQUESTED','required_findings':10,'user_fake_guide':'NO_GO','behavior':'NOT_RUN','limitations':'Sequential saved-data checks; not atomic/exclusive/hardlink or behavioral proof'},separators=(',',':')))
