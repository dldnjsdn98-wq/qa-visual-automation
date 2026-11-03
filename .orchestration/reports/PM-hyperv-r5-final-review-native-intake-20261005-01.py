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

manifest_rel='.orchestration/reports/PM-hyperv-r5-review-inputs-20261005-01.json'
old_raw=read(manifest_rel)
assert len(old_raw)==10712 and hashlib.sha256(old_raw).hexdigest()=='3fa9550ecb3a8e6335de3457de67781d810fa1964eefecdbc6a7b5f34e0615ed'
old=json.loads(old_raw)
assert len(old['inputs'])==old['input_count']==47 and sum(row['bytes'] for row in old['inputs'])==old['input_bytes']==882622
seen=set()
for row in old['inputs']:
    rel=row['path']; assert rel not in seen;seen.add(rel)
    data=read(rel)
    assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256'],rel
exact={
'.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-r5-implementation-01.md':('6d30c01797d959f926b906017c6062b9f090a96480d200c891a5492258e81355',6452),
'.orchestration/reports/REVIEW-HYPERV-READINESS-001-08-r5-implementation-01.md':('a9c2e5c19ea6f90d8098bd42faf924f1ac2e03f21ca6e8ecc144831a5fc191d6',22472),
'.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-08-r5-implementation-01.md':('02ab49137bc1cd6b497fe66fbc98ced9157e78a792f93f951d7bd1aab5077b8a',2059)}
for rel,(digest,size) in exact.items():
    data=read(rel); assert len(data)==size and hashlib.sha256(data).hexdigest()==digest,rel
    data.decode('utf-8','strict')
assert 22472+2059<=24576
activation='.orchestration/handoffs/HYPERV-READINESS-001-native-one-shot-20261005-01.md'
activation_raw=read(activation)
activation_raw.decode('utf-8','strict')
assert len(activation_raw)<=16384
candidate=json.loads(read('.orchestration/reports/PREP-HYPERV-READINESS-001-03-r5-01/candidate.json'))
inv=json.loads(read('.orchestration/reports/PREP-HYPERV-READINESS-001-03-r5-01/invocation-r5.json'))
assert candidate['candidate_id']=='PREP-HYPERV-READINESS-001/03/r5-01'
assert inv['attempt_id']=='HYPERV-READINESS-001/r3/one'
assert inv['future_launch']['arguments']==dict(cmd=r"& 'C:\Dev\qa-visual-automation\.orchestration\reports\PREP-HYPERV-READINESS-001-03\readiness.ps1'",workdir=r'C:\Dev\qa-visual-automation',login=False,tty=True,yield_time_ms=10000,max_output_tokens=2000)
assert inv['future_launch']['ordinary_sandbox'] is True and inv['future_launch']['shell_override'] is None
assert inv['future_input']['input_limit']==1 and inv['future_input']['poll_limit']==0 and inv['timer']['target_ms']==30000
admission=dict(identity='HYPERV-READINESS-001/r3/one',policy_sha256='f25122df0d90d03a76c9d64d7df216f8b90de048ea954738ce062864308da0a4',payload_sha256='165d01e64a931ae874ee4892aeda2cc7ac1343075a07b83846364f5c40e87670',agent_sha256='a08c2045a52ea8b39e4e6ea8a357527f033f03c48033c13fd669fc6e531e9260',reviewed_agent_sha256='a08c2045a52ea8b39e4e6ea8a357527f033f03c48033c13fd669fc6e531e9260',invocation_sha256='d8777d49ac381a6e29057df316faf4d9062a47682b7248231623feb8fa7096d6',activation_sha256=hashlib.sha256(activation_raw).hexdigest(),implementation_reviewed=True,pm_one_attempt_activated=True)
result=dict(schema_version=1,task_id='HYPERV-READINESS-001',revision='r5',root=str(ROOT),identity=admission['identity'],purpose='INFORMATION_ONLY',admission_status='EXACT_R5_EXECUTABLE_ONE_SHOT_PM_ACTIVATED',review_result='ACCEPTED',executable='EXECUTABLE',review_turn='01a10b47-827b-7c91-817d-1aff438324b5',activation=activation,activation_sha256=admission['activation_sha256'],activation_bytes=len(activation_raw),admission_store_plan=admission,store_population='NOT_PERFORMED_BY_PM_OWNER03_AFTER_FINAL_LOCAL_PIN_CHECK_ONLY',reservation_status='UNCONSUMED_PM_OBSERVED_NO_NATIVE_LAUNCH',future_launch=inv['future_launch'],future_input=inv['future_input'],timer=inv['timer'],publication_budget=inv['publication_budget'],input_count=len(reads),input_bytes=sum(map(len,reads.values())),inputs=[dict(path=rel,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data)) for rel,data in reads.items()])
encoded=(json.dumps(result,ensure_ascii=True,indent=2)+'\n').encode('utf-8')
assert result['input_bytes']+len(encoded)<=1048576
target=ROOT/'.orchestration/reports/PM-hyperv-r5-native-admission-inputs-20261005-01.json'
assert not target.exists();target.write_bytes(encoded)
print(json.dumps(dict(result='PASS_FINAL_R5_REVIEW_AND_NATIVE_ADMISSION_PINS_DATA_ONLY',manifest_sha256=hashlib.sha256(encoded).hexdigest(),manifest_bytes=len(encoded),input_count=result['input_count'],input_bytes=result['input_bytes'],aggregate_bytes=result['input_bytes']+len(encoded),activation_sha256=admission['activation_sha256'],activation_bytes=len(activation_raw),review_pair_bytes=24531,owner_tests='NOT_RUN',management_launch=0,grant='UNCONSUMED')))
