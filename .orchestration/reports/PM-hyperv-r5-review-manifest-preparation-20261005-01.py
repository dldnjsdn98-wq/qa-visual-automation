"""Named DATA-only review manifest preparation; no owner execution."""
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

ROOT=Path('C:/Dev/qa-visual-automation')
assert Path(sys.executable)==Path('C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
reads={}

def read(rel):
    assert isinstance(rel,str) and not any(c in rel for c in '\\:\x00\n\r')
    assert all(p not in ('','.','..') for p in rel.split('/'))
    if rel in reads: return reads[rel]
    path=ROOT/rel
    for part in reversed((path,)+tuple(path.parents)):
        info=part.lstat()
        assert not stat.S_ISLNK(info.st_mode) and not(getattr(info,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT)
        assert stat.S_ISREG(info.st_mode) if part==path else stat.S_ISDIR(info.st_mode)
    before=path.stat()
    assert before.st_size<=262144
    with path.open('rb') as f:
        opened=os.fstat(f.fileno());data=f.read(262145);after=os.fstat(f.fileno())
    current=path.stat()
    sig=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
    assert sig(before)==sig(opened)==sig(after)==sig(current) and len(data)==before.st_size
    assert sum(map(len,reads.values()))+len(data)<=1048576
    reads[rel]=data
    return data

candidate_rel='.orchestration/reports/PREP-HYPERV-READINESS-001-03-r5-01/candidate.json'
candidate_raw=read(candidate_rel)
assert hashlib.sha256(candidate_raw).hexdigest()=='4ceba39e880fd8b6ed0f82af1f91788ad4b35c16110fd0a20c9723e82c82930f'
candidate=json.loads(candidate_raw)
rows=[]
for key in ('authority_pins','contract_pins','source_test_adapter_pins','before_snapshot_pins','metadata_note_pins'):
    rows.extend(candidate[key])
# Purposeful preservation metadata; old18 blobs remain pinned in candidate/PM intake.
historical_paths={'.orchestration/reports/PREP-HYPERV-READINESS-001-03-r4-01/'+name for name in ('candidate.json','publication-integrity-r4.json','invocation-r4.json','fake-results-r4.json')}
rows.extend(row for row in candidate['historical_preserved_pins'] if row['path'] in historical_paths)
expected={row['path']:(row['sha256'],row['bytes']) for row in rows}
assert len(expected)==len(rows)==31
for rel,(digest,size) in expected.items():
    data=read(rel)
    assert len(data)==size and hashlib.sha256(data).hexdigest()==digest,rel
run='.orchestration/reports/PM-hyperv-r5-pure-verification-20261005-01/run-20261005T083921787Z-19fdd579510146cfa10ec073d6bbf93c/'
extra=[candidate_rel,'.orchestration/reports/PREP-HYPERV-READINESS-001-03-r5-01/publication-integrity-r5.json',
       '.orchestration/reports/PREP-HYPERV-READINESS-001-03-r5-01.md',
       '.orchestration/handoffs/PREP-HYPERV-READINESS-001-03-r5-01.md',
       '.orchestration/reports/PM-hyperv-r5-pure-verification-20261005-01/verify-r5-utf8.ps1',
       '.orchestration/reports/PM-hyperv-r5-pure-verification-preparation-20261005-01.md',
       '.orchestration/reports/PM-hyperv-r5-intake-result-20261005-02.json',
       '.orchestration/reports/PM-hyperv-r5-successful-external-intake-20261005-01.py',
       '.orchestration/reports/PM-hyperv-r5-successful-external-intake-result-20261005-01.json',
       '.orchestration/reports/PM-hyperv-r5-junit-map-summary-20261005-01.md',
       'docs/prompts/08_reviewer.md','pyproject.toml']+[run+name for name in ('receipt.json','stdout.txt','stderr.txt','pytest.xml')]
for rel in extra: read(rel)
assert hashlib.sha256(read('.orchestration/reports/PM-hyperv-r5-junit-map-summary-20261005-01.md')).hexdigest()=='ddac69def43c9fb8932c635a50b753e409348118569d0da24bca9d14260f6d55'
manifest=dict(schema_version=1,task_id='REVIEW-HYPERV-READINESS-001',revision='r5',root=str(ROOT),
              candidate_id=candidate['candidate_id'],candidate_sha256=hashlib.sha256(candidate_raw).hexdigest(),
              input_count=len(reads),input_bytes=sum(map(len,reads.values())),
              runtime_pin_source='Five runtime before-after-current pins verified by PM;binary blobs excluded from text-data budget',
              historical_pin_source='All18 preserved hashes verified by PM intake;four relevant r4 metadata files included;no historical finding reopening',
              map_support='Compact exact saved-data report;detailed327889byte report preserved separately, not part of mandatory packet',
              inputs=[dict(path=rel,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data)) for rel,data in reads.items()])
encoded=(json.dumps(manifest,ensure_ascii=True,indent=2)+'\n').encode('utf-8')
assert manifest['input_bytes']+len(encoded)<=1048576
target=ROOT/'.orchestration/reports/PM-hyperv-r5-review-inputs-20261005-01.json'
assert not target.exists()
target.write_bytes(encoded)
print(json.dumps(dict(result='PASS_FROZEN_R5_REVIEW_MANIFEST',sha256=hashlib.sha256(encoded).hexdigest(),
                     bytes=len(encoded),input_count=manifest['input_count'],input_bytes=manifest['input_bytes'],
                     aggregate_bytes=manifest['input_bytes']+len(encoded),management_reads=0,owner_tests='NOT_RUN')))
