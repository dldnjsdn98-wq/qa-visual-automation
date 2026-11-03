"""Only named saved UTF8 TEXT/DATA. No diagnostic parsing or execution."""
import hashlib,json,os,stat,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
assert Path(sys.executable)==Path('C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')
def read(rel,limit=65536):
    assert isinstance(rel,str) and not any(x in rel for x in ('..','\\',':','\x00')) and not Path(rel).is_absolute()
    p=ROOT/rel
    for n in (p,)+tuple(p.parents):
        s=n.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT)
    before=p.stat();assert stat.S_ISREG(before.st_mode) and before.st_size<=limit
    with p.open('rb') as f:
        opened=os.fstat(f.fileno());raw=f.read(limit+1);after=os.fstat(f.fileno())
    sig=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
    assert sig(before)==sig(opened)==sig(after)==sig(p.stat()) and len(raw)==before.st_size
    raw.decode('utf-8-sig','strict');return raw
DATA=json.loads(read(sys.argv[1]))
for prefix in ('manifest','activation','report','handoff'):
    raw=read(DATA[prefix]);assert len(raw)==DATA[prefix+'_bytes'] and hashlib.sha256(raw).hexdigest()==DATA[prefix+'_sha256'],prefix
manifest=json.loads(read(DATA['manifest']))
assert manifest['input_count']==len(manifest['inputs']) and len({r['path'] for r in manifest['inputs']})==len(manifest['inputs'])
total=0
for row in manifest['inputs']:
    raw=read(row['path']);assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path'];total+=len(raw)
assert total==manifest['input_bytes'] and total+DATA['manifest_bytes']<=1048576
assert DATA['report_bytes']+DATA['handoff_bytes']<=24576
assert DATA['independent_verdict'] in ('ACCEPTED','CHANGES_REQUESTED')
print(json.dumps(dict(result='PASS_FINAL_REVIEW_PAIR_AND_FROZEN_INPUTS_ONLY',data=DATA,input_count=manifest['input_count'],input_bytes=total,native_queries='NOT_RUN',runtime_tests='NOT_RUN'),indent=2))
