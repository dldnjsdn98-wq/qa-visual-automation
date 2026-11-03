"""PM r4 bounded data intake only. Never import/execute any owner artifact.
Established metadata Python -I -S -B; no discovery, writes, probes or retries.
Exactly pinned candidate/integrity plus declared named inputs; fail on links.
"""
import hashlib
import json
import os
import re
import stat
import sys
from pathlib import Path

ROOT = Path('C:/Dev/qa-visual-automation')
R4 = '.orchestration/reports/PREP-HYPERV-READINESS-001-03-r4-01/'
SRC = '.orchestration/reports/PREP-HYPERV-READINESS-001-03/'
CID = 'PREP-HYPERV-READINESS-001/03/r4-01'
EXTERNAL = {
    R4+'candidate.json': ('b4dae85f12d6440c0c6c4a2f90e1c3b49395d47114aa5ee5860d6d2f03215720',19276),
    R4+'publication-integrity-r4.json': ('ef150ae88ed4c64c24c274321ede7d5943bdc80a19112f3271ac4fd65e10a2b0',10460),
    '.orchestration/reports/PREP-HYPERV-READINESS-001-03-r4-01.md': ('d0d0daa141798ea7897d23a033b365b38686b4036478b56b9f829a18f0471003',14910),
    '.orchestration/handoffs/PREP-HYPERV-READINESS-001-03-r4-01.md': ('a51f232eac8b1f6f6d7e66c2d701679b905bb7a7006a2e9c4d7cf4391106d1e3',8042),
}
EXTRA = {'AGENTS.md','docs/prompts/03_backend.md','docs/architecture/hyperv-readiness-amendment.md',
    '.orchestration/reports/PM-hyperv-implementation-review-inputs-20261004-01.json',
    '.orchestration/handoffs/PM-hyperv-internal-read-policy-20261004-01.md',
    '.orchestration/handoffs/PREP-HYPERV-READINESS-001-r3-corrections-01.md',
    '.orchestration/reports/PM-hyperv-environment-diagnostic-20261004-01.md'}
READS = {}

def need(value, message):
    if not value:
        raise ValueError(message)

def no_link(path):
    for part in reversed((path,)+tuple(path.parents)):
        info = part.lstat()
        need(not stat.S_ISLNK(info.st_mode) and not (getattr(info,'st_file_attributes',0)&0x400), 'link rejected')
        need(stat.S_ISREG(info.st_mode) if part == path else stat.S_ISDIR(info.st_mode), 'nonregular input')
    return info

def verify(row):
    rel, digest, size = (row[k] for k in ('path','sha256','bytes'))
    need(isinstance(rel,str) and all(p not in ('','.','..') and not re.search(r'[\\:\x00-\x1f]',p) for p in rel.split('/')), 'unsafe relative path')
    need(rel in EXTRA or rel.startswith(('.orchestration/reports/PREP-HYPERV-READINESS-001-03',
        '.orchestration/handoffs/PREP-HYPERV-READINESS-001-03',
        '.orchestration/reports/REVIEW-HYPERV-READINESS-001-08',
        '.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-08',
        '.orchestration/reports/REVIEW-ARCH-HYPERV-READINESS-001-08',
        '.orchestration/handoffs/REVIEW-ARCH-HYPERV-READINESS-001-08')), 'outside exact intake families')
    need(type(size) is int and 0 <= size <= 1048576 and re.fullmatch('[0-9a-f]{64}',digest), 'invalid pin')
    if rel in READS:
        need(READS[rel][1:] == (digest,size), 'conflicting duplicate pin')
        return READS[rel][0]
    need(len(READS)<64 and sum(v[2] for v in READS.values())+size<=4194304,'intake bound')
    target = ROOT/rel
    before = no_link(target)
    with target.open('rb') as stream:
        opened = os.fstat(stream.fileno())
        need(opened.st_size == size,'declared size mismatch: '+rel)
        data = stream.read(size+1)
        after = os.fstat(stream.fileno())
    current = no_link(target)
    sig = lambda i:(i.st_dev,i.st_ino,i.st_size,i.st_mtime_ns)
    need(sig(before)==sig(opened)==sig(after)==sig(current),'input changed during read')
    need(len(data)==size and hashlib.sha256(data).hexdigest()==digest,'pin mismatch: '+rel)
    READS[rel]=(data,digest,size)
    return data

def unique(pairs):
    out={}
    for k,v in pairs:
        need(k not in out,'duplicate JSON key')
        out[k]=v
    return out

def decode(data):
    def bad(value):
        raise ValueError('invalid JSON constant')
    return json.loads(data.decode('utf-8-sig'),object_pairs_hook=unique,parse_constant=bad)

def declared_json(path):
    need(path in READS,'JSON not verified')
    return decode(READS[path][0])

def main():
    need(not sys.argv[1:] and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'use -I -S -B')
    need(Path(sys.executable)==Path('C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'),'metadata runtime only')
    for path,(digest,size) in EXTERNAL.items():
        verify({'path':path,'sha256':digest,'bytes':size})
    candidate=declared_json(R4+'candidate.json')
    integrity=declared_json(R4+'publication-integrity-r4.json')
    need(candidate['candidate_id']==integrity['candidate_id']==CID,'candidate identity')
    groups={'authority_pins':7,'source_test_adapter_pins':9,'before_snapshot_pins':5,'metadata_note_pins':8,'historical_preserved_pins':17}
    inputs=[]
    for group,count in groups.items():
        rows=candidate[group]
        need(isinstance(rows,list) and len(rows)==count,'candidate category count')
        inputs+=rows
    inputs.append(candidate['historical_diagnostic_pointer'])
    need(len(inputs)==47 and len({r['path'].casefold() for r in inputs})==47,'47 unique inputs required')
    for row in inputs:
        verify(row)
    pins=lambda rows:{r['path']:(r['sha256'],r['bytes']) for r in rows}
    predecessor=declared_json('.orchestration/reports/PM-hyperv-implementation-review-inputs-20261004-01.json')
    old=pins(predecessor['files'])
    need(len(old)==22,'predecessor inventory')
    for row in candidate['before_snapshot_pins']:
        need(old[row['source_path']]==(row['sha256'],row['bytes']),'before snapshot mismatch')
    untouched={k:v for k,v in old.items() if k not in {r['source_path'] for r in candidate['before_snapshot_pins']}}
    need(untouched==pins(candidate['historical_preserved_pins']),'17 immutable predecessor mappings')
    published=integrity['published_file_pins']
    expected=pins(candidate['source_test_adapter_pins']+candidate['before_snapshot_pins']+candidate['metadata_note_pins'])
    expected.update({k:v for k,v in EXTERNAL.items() if not k.endswith('publication-integrity-r4.json')})
    need(len(published)==25 and len(expected)==25 and pins(published)==expected,'25 publication pins')
    for row in published:
        verify(row)
    total=sum(r['bytes'] for r in published)+10460
    summary=14910+8042+10460
    need(total==547895<=1048576 and summary==33412<=65536,'publication accounting')
    accounting=integrity['accounting']
    need(accounting['publication_bytes_including_self']==total and accounting['pair_integrity_bytes']==summary,'accounting declarations')
    ps_old=READS[R4+'before/readiness.ps1.txt'][1]
    ps_new=READS[SRC+'readiness.ps1'][1]
    js=READS[SRC+'agent-binding.js.txt'][0]
    need(js.count(ps_new.encode())==1 and js.replace(ps_new.encode(),ps_old.encode())==READS[R4+'before/agent-binding.js.txt.txt'][0],'JS one-pin exact restoration')
    inv_old=declared_json(SRC+'invocation.json')
    inv_new=declared_json(R4+'invocation-r4.json')
    need(inv_old['future_launch']['arguments']==inv_new['future_launch']['arguments'] and inv_old['future_input']==inv_new['future_input'],'fixed arguments changed')
    need(inv_old['attempt_id']==inv_new['attempt_id']=='HYPERV-READINESS-001/r3/one','attempt changed')
    need(inv_old['tests']['command']==inv_new['tests']['command'],'future test command changed')
    fake=declared_json(R4+'fake-results-r4.json')
    need(fake['candidate_id']==CID and fake['suite_started'] is False and fake['runs']==[],'fake truth')
    need(all(fake[k] is None for k in ('collected','passed','failed','executed_source_sha256','executed_candidate_sha256','exit_code','raw_receipt','execution_time')),'fake run attribution')
    need(set(fake['requirements'])=={'F%02d'%i for i in range(1,14)}|{'T%d'%i for i in range(1,6)} and set(fake['requirements'].values())=={'NOT_RUN_CURRENT_CANDIDATE'},'18 NOT_RUN requirements')
    need(set(candidate['findings'])=={'HYI08-%03d'%i for i in range(1,8)} and all(v['owner_status']=='CORRECTION_PROPOSED' and v['independent_status']=='OPEN' for v in candidate['findings'].values()),'seven proposed OPEN findings')
    result={'status':'PASS_PM_R4_DATA_INTAKE_ONLY','candidate_id':CID,'candidate_inputs':47,'unique_verified_files':len(READS),'verified_bytes':sum(v[2] for v in READS.values()),'publication_files':26,'publication_bytes':total,'pair_integrity_bytes':summary,'immutable_predecessor_files':17,'exact_before_snapshots':5,'current_sources':9,'JS_single_pin_restoration':'MATCH','future_arguments':'UNCHANGED','behavior':'NOT_RUN','findings':'7_PROPOSED_INDEPENDENT_OPEN','management_reads':0,'grant':'UNCONSUMED','files':[{'path':k,'sha256':v[1],'bytes':v[2]} for k,v in READS.items()]}
    print(json.dumps(result,ensure_ascii=True))

if __name__=='__main__':
    try:
        main()
    except Exception as error:
        print(json.dumps({'status':'FAIL_PM_R4_DATA_INTAKE','error_type':type(error).__name__,'error':str(error),'behavior':'NOT_RUN','reads_completed':len(READS),'retry':'NONE'}))
        raise SystemExit(1)
