"""PM r5 bounded DATA-only intake; never import/execute owner code or tests.
Established metadata Python -I -S -B. Named pin reads only, no discovery/writes.
Independent review and behavioral execution remain separate gates.
"""
import hashlib
import json
import os
import re
import stat
import sys
from pathlib import Path

ROOT = Path('C:/Dev/qa-visual-automation')
PYTHON = Path('C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')
R5 = '.orchestration/reports/PREP-HYPERV-READINESS-001-03-r5-01/'
R4 = '.orchestration/reports/PREP-HYPERV-READINESS-001-03-r4-01/'
SRC = '.orchestration/reports/PREP-HYPERV-READINESS-001-03/'
CID = 'PREP-HYPERV-READINESS-001/03/r5-01'
RECEIPT = '.orchestration/reports/PM-hyperv-r4-pure-verification-20261004-01/run-20261004T134532716Z-cc838af614dd48bd91bd4f471fadd220/receipt.json'
EXTERNAL = {
    R5+'candidate.json': ('4ceba39e880fd8b6ed0f82af1f91788ad4b35c16110fd0a20c9723e82c82930f',19345),
    R5+'publication-integrity-r5.json': ('b39e1ccdcf2a1d8a5fde8cd7e4f4cca8cc61e32424f2174cf5538d5e5df9a2ad',10439),
    '.orchestration/reports/PREP-HYPERV-READINESS-001-03-r5-01.md': ('cc647830849520e927681b3e8d959a1e3b19c7128667f49e5545f770c40c17c7',16079),
    '.orchestration/handoffs/PREP-HYPERV-READINESS-001-03-r5-01.md': ('0cb5e8bb78824d4de24400318e6039ababe247902cdfdd8ed1c320721c594b6f',8574),
    R5+'invocation-r5.json': ('d8777d49ac381a6e29057df316faf4d9062a47682b7248231623feb8fa7096d6',15166),
    R5+'test-case-map-r5.json': ('c0a7d5e6ca53bc5130bf0fef6eaed628bdad7ab7df867e7f974fc6407717030e',56495),
    R5+'fake-results-r5.json': ('80c1bd020a59feb704f5cc308964822d00d67aa10509ab5e2e2eb170e3d4116e',3496),
}
EXTRA = {'AGENTS.md','docs/prompts/03_backend.md','docs/architecture/hyperv-readiness-amendment.md',
         '.orchestration/handoffs/PREP-HYPERV-READINESS-001-r4-corrections-01.md',
         '.orchestration/handoffs/PM-hyperv-internal-read-policy-20261004-01.md',
         '.orchestration/reports/REVIEW-HYPERV-READINESS-001-08-r4-implementation-01.md',
         '.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-08-r4-implementation-01.md',
         '.orchestration/reports/PREP-HYPERV-READINESS-001-03-r4-01.md',
         '.orchestration/handoffs/PREP-HYPERV-READINESS-001-03-r4-01.md', RECEIPT}
READS = {}

def need(value,message):
    if not value:
        raise ValueError(message)

def no_link(path):
    for part in reversed((path,)+tuple(path.parents)):
        info = part.lstat()
        need(not stat.S_ISLNK(info.st_mode) and not(getattr(info,'st_file_attributes',0)&0x400),'link/reparse rejected')
        need(stat.S_ISREG(info.st_mode) if part==path else stat.S_ISDIR(info.st_mode),'nonregular named input')
    return info

def verify(row):
    rel,digest,size = (row[k] for k in ('path','sha256','bytes'))
    need(isinstance(rel,str) and all(p not in ('','.','..') and not re.search(r'[\\:\x00-\x1f]',p) for p in rel.split('/')),'unsafe path')
    need(rel in EXTERNAL or rel in EXTRA or rel.startswith((R5,R4,SRC)),'outside named intake families: '+rel)
    need(type(size) is int and 0<=size<=1048576 and isinstance(digest,str) and re.fullmatch('[0-9a-f]{64}',digest),'invalid pin')
    if rel in READS:
        need(READS[rel][1:]==(digest,size),'conflicting duplicate pin')
        return READS[rel][0]
    need(len(READS)<64 and sum(v[2] for v in READS.values())+size<=4194304,'total read bound')
    target=ROOT/rel
    before=no_link(target)
    with target.open('rb') as stream:
        opened=os.fstat(stream.fileno())
        need(opened.st_size==size,'size mismatch: '+rel)
        data=stream.read(size+1)
        after=os.fstat(stream.fileno())
    current=no_link(target)
    sig=lambda i:(i.st_dev,i.st_ino,i.st_size,i.st_mtime_ns)
    need(sig(before)==sig(opened)==sig(after)==sig(current),'file changed during read')
    need(len(data)==size and hashlib.sha256(data).hexdigest()==digest,'hash mismatch: '+rel)
    READS[rel]=(data,digest,size)
    return data

def unique(pairs):
    out={}
    for k,v in pairs:
        need(k not in out,'duplicate JSON key')
        out[k]=v
    return out

def decode(path):
    need(path in READS,'unverified JSON')
    def bad(value):
        raise ValueError('invalid JSON constant')
    return json.loads(READS[path][0].decode('utf-8-sig'),object_pairs_hook=unique,parse_constant=bad)

def pins(rows):
    need(isinstance(rows,list) and len({r['path'].casefold() for r in rows})==len(rows),'duplicate pin paths')
    return {r['path']:(r['sha256'],r['bytes']) for r in rows}

def main():
    need(not sys.argv[1:] and Path(sys.executable)==PYTHON and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'use established metadata Python -I -S -B')
    for path,(digest,size) in EXTERNAL.items():
        verify({'path':path,'sha256':digest,'bytes':size})
    candidate=decode(R5+'candidate.json')
    integrity=decode(R5+'publication-integrity-r5.json')
    need(candidate['candidate_id']==integrity['candidate_id']==CID,'identity')
    groups={'authority_pins':5,'contract_pins':2,'source_test_adapter_pins':9,'before_snapshot_pins':4,'metadata_note_pins':7,'historical_preserved_pins':18}
    inputs=[]
    for key,count in groups.items():
        rows=candidate[key]
        need(isinstance(rows,list) and len(rows)==count,'category count: '+key)
        inputs+=rows
    need(len(inputs)==45 and len(pins(inputs))==45,'45 unique candidate inputs')
    for row in inputs:
        verify(row)
    old_candidate=decode(R4+'candidate.json')
    old_integrity=decode(R4+'publication-integrity-r4.json')
    old_sources=pins(old_candidate['source_test_adapter_pins'])
    current_sources=pins(candidate['source_test_adapter_pins'])
    need(set(old_sources)==set(current_sources),'source path ownership changed')
    changed={'payload_source_fake.py','test_payload_stream_regression.py','readiness_policy.py','test_evidence_regression.py'}
    before_sources={SRC+Path(r['path']).name.removesuffix('.txt'):(r['sha256'],r['bytes']) for r in candidate['before_snapshot_pins']}
    need(set(before_sources)=={SRC+name for name in changed},'before snapshot scope')
    need(all(old_sources[path]==value for path,value in before_sources.items()),'before bytes differ from reviewed r4')
    untouched={path:value for path,value in old_sources.items() if path not in before_sources}
    need(len(untouched)==5 and untouched==pins(candidate['unchanged_source_pins']),'five unchanged declaration')
    need(all(current_sources[path]==value for path,value in untouched.items()),'unassigned source drift')
    need(all(current_sources[path]!=old_sources[path] for path in before_sources),'expected four source changes')
    expected_history={r['path']:(r['sha256'],r['bytes']) for r in old_integrity['published_file_pins'] if r['path'] not in old_sources}
    expected_history[R4+'publication-integrity-r4.json']=('ef150ae88ed4c64c24c274321ede7d5943bdc80a19112f3271ac4fd65e10a2b0',10460)
    expected_history[RECEIPT]=('a82393b556aaffa3f26b3c40ff30ba633d2e994f4ff8af159cb7a5a88e73821b',42717)
    need(len(expected_history)==18 and expected_history==pins(candidate['historical_preserved_pins']),'18 immutable historical pins')
    expected=pins(candidate['source_test_adapter_pins']+candidate['before_snapshot_pins']+candidate['metadata_note_pins'])
    expected.update({path:value for path,value in EXTERNAL.items() if path.endswith(('candidate.json','r5-01.md'))})
    published=integrity['published_file_pins']
    need(len(expected)==23 and pins(published)==expected,'23 exact publication pins')
    for row in published:
        verify(row)
    total=sum(r['bytes'] for r in published)+10439
    pair=16079+8574+10439
    need(total==527928<=1048576 and pair==35092<=65536,'publication accounting')
    need(integrity['accounting']['publication_bytes_including_self']==total and integrity['accounting']['pair_integrity_bytes']==pair,'declared accounting')
    old_inv=decode(R4+'invocation-r4.json')
    inv=decode(R5+'invocation-r5.json')
    need(old_inv['future_launch']==inv['future_launch'] and old_inv['future_input']==inv['future_input'],'fixed prospective invocation changed')
    need(old_inv['attempt_id']==inv['attempt_id']=='HYPERV-READINESS-001/r3/one','attempt changed')
    need(old_inv['tests']['command']==inv['tests']['command'],'base command changed')
    fake=decode(R5+'fake-results-r5.json')
    need(fake['candidate_id']==CID and fake['suite_started'] is False and fake['runs']==[],'NOT_RUN truth')
    need(all(fake[k] is None for k in ('collected','passed','failed','executed_source_sha256','executed_candidate_sha256','exit_code','raw_receipt','execution_time')),'execution attribution')
    need(set(fake['requirements'])=={'F%02d'%i for i in range(1,14)}|{'T%d'%i for i in range(1,6)} and set(fake['requirements'].values())=={'NOT_RUN_R5_CANDIDATE'},'18 NOT_RUN')
    dispositions=candidate['independent_dispositions']
    need(dispositions['r4_closed']==['HYI08-001','HYI08-003','HYI08-004','HYI08-007'],'four prior closures')
    need({r['id'] for r in dispositions['r5_pending']}=={'HYI08-002','HYI08-005','HYI08-006'} and all(r['severity']=='P2' and r['owner_status']=='CORRECTION_PROPOSED' and r['independent_status']=='OPEN' for r in dispositions['r5_pending']),'three corrections not closures')
    test_map=decode(R5+'test-case-map-r5.json')
    aliases=[]
    added=[]
    for module in test_map['test_inventory']:
        source=READS[module['path']][0].decode('utf-8-sig')
        names=re.findall(r'^def (test_[A-Za-z0-9_]+)\(',source,re.M)
        need(names==[r['name'] for r in module['definitions']],'literal source name mapping')
        aliases.extend(r['root_alias'] for r in module['definitions'])
        added.extend(r['root_alias'] for r in module['definitions'] if r['revision_scope']=='ADDED_R5')
    need(len(aliases)==len(set(aliases))==142 and len(added)==5,'authored inventory only')
    print(json.dumps({'status':'PASS_PM_R5_DATA_INTAKE_ONLY','candidate_id':CID,'candidate_inputs':45,'unique_verified_files':len(READS),'verified_bytes':sum(v[2] for v in READS.values()),'publication_files':24,'publication_bytes':total,'pair_integrity_bytes':pair,'immutable_history':18,'exact_before_snapshots':4,'unchanged_sources':5,'source_literal_definitions':142,'new_definitions':5,'source_name_correspondence':'MATCH_NOT_COLLECTION_OR_ASSERTION_ACCEPTANCE','future_arguments':'UNCHANGED','behavior':'NOT_RUN','findings':'FOUR_PRIOR_CLOSED_THREE_NEW_CORRECTION_PROPOSED_OPEN_P2','management_reads':0,'grant':'UNCONSUMED','files':[{'path':k,'sha256':v[1],'bytes':v[2]} for k,v in READS.items()]},ensure_ascii=True))

if __name__=='__main__':
    try:
        main()
    except Exception as error:
        print(json.dumps({'status':'FAIL_PM_R5_DATA_INTAKE','error_type':type(error).__name__,'error':str(error),'behavior':'NOT_RUN','reads_completed':len(READS),'retry':'NONE'},ensure_ascii=True))
        raise SystemExit(1)
