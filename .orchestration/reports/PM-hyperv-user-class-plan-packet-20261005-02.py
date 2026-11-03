"""r2 named bounded TEXT/DATA only, no diagnostic parsing or execution."""
import hashlib,json,os,stat,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
assert Path(sys.executable)==Path('C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')
def read(rel):
    p=ROOT/rel
    for n in (p,)+tuple(p.parents):
        s=n.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT)
    before=p.stat();assert stat.S_ISREG(before.st_mode) and before.st_size<=65536
    with p.open('rb') as f:
        opened=os.fstat(f.fileno());b=f.read(65537);after=os.fstat(f.fileno())
    sig=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
    assert sig(before)==sig(opened)==sig(after)==sig(p.stat()) and len(b)==before.st_size
    b.decode('utf-8-sig','strict');return b
old=json.loads(read('.orchestration/reports/PM-hyperv-user-class-plan-review-data-20261005-01.json'))
for prefix in ('manifest','activation','report','handoff'):
    b=read(old[prefix]);assert len(b)==old[prefix+'_bytes'] and hashlib.sha256(b).hexdigest()==old[prefix+'_sha256']
oldmanifest=json.loads(read(old['manifest']))
for row in oldmanifest['inputs']:
    b=read(row['path']);assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
inputs=['AGENTS.md','docs/prompts/08_reviewer.md',
 '.orchestration/reports/PM-hyperv-user-class-probe-20261005-02/probe-user-context.ps1',
 '.orchestration/reports/PM-hyperv-user-class-probe-20261005-02/PREPARATION.md',
 '.orchestration/reports/PM-hyperv-user-class-probe-authority-20261005-01.json',
 '.orchestration/handoffs/PM-hyperv-user-class-probe-decision-20261005-01.md',
 '.orchestration/reports/PM-hyperv-user-class-probe-20261005-01/probe-user-context.ps1',
 '.orchestration/reports/PM-hyperv-user-class-probe-20261005-01/PREPARATION.md',
 old['report'],old['handoff'],
 '.orchestration/handoffs/PM-hyperv-user-class-plan-corrections-20261005-01.md',
 '.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-user-class-plan-activation-20261005-02.md']
rows=[]
for rel in inputs:
    b=read(rel);rows.append(dict(path=rel,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b)))
assert rows[2]['bytes']<=16384 and rows[2]['bytes']+rows[3]['bytes']<=24576
for revision in ('01','02'):
    for leaf in ('attempt-reservation.txt','evidence.json'):
        p=ROOT/('.orchestration/reports/PM-hyperv-user-class-probe-20261005-'+revision)/leaf
        try:p.lstat()
        except FileNotFoundError:pass
        else:raise AssertionError('Unexpected attempt/evidence; no activation')
manifest='.orchestration/reports/PM-hyperv-user-class-plan-inputs-20261005-02.json'
payload=dict(scope='NARROW_R08_USERCLASS_001_STATIC_R2_ONLY',identity='PM-USER-CLASS-METADATA-20261005/one',inputs=rows,input_count=len(rows),input_bytes=sum(r['bytes'] for r in rows),runtime_tests='NOT_RUN',native_queries='NOT_RUN')
out=json.dumps(payload,ensure_ascii=False,indent=2).encode('utf-8');assert len(out)+payload['input_bytes']<=1048576
with (ROOT/manifest).open('xb') as f:f.write(out)
assert read(manifest)==out
a=rows[-1];data=dict(manifest=manifest,manifest_sha256=hashlib.sha256(out).hexdigest(),manifest_bytes=len(out),activation=a['path'],activation_sha256=a['sha256'],activation_bytes=a['bytes'],input_count=len(rows),input_bytes=payload['input_bytes'])
with (ROOT/'.orchestration/reports/PM-hyperv-user-class-plan-ready-data-20261005-02.json').open('xb') as f:f.write(json.dumps(data).encode('utf-8'))
print(json.dumps(dict(result='PASS_STATIC_R2_PINNED_PACKET_ONLY',data=data,inputs=rows),indent=2))
