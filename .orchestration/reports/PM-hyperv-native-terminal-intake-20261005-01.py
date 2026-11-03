"""DATA-only terminal native publication intake; never execute owner source."""
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

ROOT=Path('C:/Dev/qa-visual-automation')
PYTHON=Path('C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')
BASE='.orchestration/reports/HYPERV-READINESS-001-03-native-one-shot-20261005-01'
CONTROL='.orchestration/reports/PM-hyperv-native-terminal-expected-pins-20261005-01.json'
READS={}

def require(ok, message):
    if not ok: raise ValueError(message)

def no_link(path):
    for component in reversed((path,)+tuple(path.parents)):
        info=component.lstat()
        require(not stat.S_ISLNK(info.st_mode) and not(getattr(info,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT),'Link/reparse rejected')
        require(stat.S_ISREG(info.st_mode) if component==path else stat.S_ISDIR(info.st_mode),'Unexpected named type')
    return info

def read(rel, cap):
    require(isinstance(rel,str) and not any(c in rel for c in '\\:\x00\r\n') and all(p not in ('','.','..') for p in rel.split('/')),'Unsafe relative path')
    if rel in READS: return READS[rel]
    path=ROOT/rel;before=no_link(path)
    require(before.st_size<=cap,'Named byte cap exceeded')
    with path.open('rb') as f:
        opened=os.fstat(f.fileno());data=f.read(cap+1);after=os.fstat(f.fileno())
    current=no_link(path);sig=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
    require(sig(before)==sig(opened)==sig(after)==sig(current) and len(data)==before.st_size,'Input changed/incomplete')
    require(sum(map(len,READS.values()))+len(data)<=1048576,'Aggregate DATA cap exceeded')
    READS[rel]=data;return data

def unique(pairs):
    result={}
    for key,value in pairs:
        require(key not in result,'Duplicate JSON key');result[key]=value
    return result

def decode(data):
    return json.loads(data.decode('utf-8','strict'),object_pairs_hook=unique,parse_constant=lambda value: (_ for _ in ()).throw(ValueError('Invalid JSON constant')))

def exact(record,expected,label):
    for key,value in expected.items():
        require(key in record and type(record[key]) is type(value) and record[key]==value,label+': '+key)

def main():
    require(not sys.argv[1:] and Path(sys.executable)==PYTHON and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'Established metadata Python -I -S -B required')
    control=decode(read(CONTROL,16384))
    expected={}
    for row in control['pins']:
        require(row['path'] not in expected and type(row['bytes']) is int and row['bytes']>=0,'Duplicate/invalid expected pin')
        data=read(row['path'],min(row['bytes'],983040))
        require(len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256'],'Pin mismatch: '+row['path'])
        expected[row['path']]=row
    raw=READS[BASE+'/evidence.json'];e=decode(raw)
    require(len(raw)==5414 and raw.endswith(b'\n') and len(raw.rstrip(b'\n'))==5413,'Evidence JSON/LF accounting mismatch')
    require(json.dumps(e,ensure_ascii=False,separators=(',',':')).encode('utf-8')==raw[:-1],'Source JSON bytes differ from compact record')
    exact(e,dict(schema_version=3,task_id='HYPERV-READINESS-001',purpose='INFORMATION_ONLY',attempt_id='HYPERV-READINESS-001/r3/one',overall='ERROR',transport_status='COMMAND_EXIT_OBSERVED',cancel_status='NOT_REQUESTED',exit_code=1,session_id=None,no_session=False,input_attempted=False,input_response_ok=False),'Native evidence')
    require(e['counts']=={'controller':{'launch':1,'input':0,'poll':0},'payload':{'R1':1,'R2':None,'R3':0}},'Intent/native count conflation')
    exact(e['reads']['R1'],dict(execution='START_OBSERVED',outcome='OBSERVED',value={'Name':'vmms','Status':'Running'}),'R1')
    error_id='HRESULT 0x80041003,Microsoft.Management.Infrastructure.CimCmdlets.GetCimClassCommand'
    exact(e['reads']['R2'],dict(execution='UNKNOWN',outcome='ERROR',value=None,reason='UNRESOLVED_ENTRY_ATTRIBUTION',error_id=error_id,error_category='PermissionDenied',error_code='-2146233088'),'R2')
    exact(e['reads']['R3'],dict(execution='NOT_RUN',outcome='NOT_RUN',value=None,reason='INVOCATION_ERROR'),'R3')
    exact(e['primary_error'],dict(source='E',reason='OBSERVED_PAYLOAD_ERROR',step='R2',selected_id=error_id,category='PermissionDenied',code='-2146233088'),'Primary error')
    require(len(e['transport_samples'])==1,'Extra transport sample')
    sample=e['transport_samples'][0]
    exact(sample,dict(source='INITIAL_RESPONSE',chunk_id='55d1f4',exit_code=1,session_id=None,wall_time_seconds=0.6081818,original_token_count=325),'Actual initial response')
    require(isinstance(sample['output'],str) and 'R1_Status="Running"' in sample['output'] and 'R2_error_id="'+error_id+'"' in sample['output'] and 'R2_count="UNKNOWN"' in sample['output'] and 'R3_reason="INVOCATION_ERROR"' in sample['output'],'Missing preserved selected raw row')
    names=[row['name'] for row in e['events']]
    require(names==['LAUNCH_ATTEMPTED','INVALID_SCALAR_ROW','UNEXPECTED_RETURNED_ROW','TIMER_GATE_SETTLED','NONZERO_COMMAND_EXIT'] and e['events'][3]['detail']=='DISARMED','Lost terminal/error/wrap events')
    exact(e['evidence'],dict(completeness='EVIDENCE_INCOMPLETE',truncated=False,omitted=False,omitted_bytes=None,upstream_total_bytes=None,upstream_capture='UNKNOWN',serialized_bytes=5413,aggregate_reserved_bytes=70949),'Evidence limits')
    require(all(e[key]=='UNKNOWN' for key in ('provider_stop','full_domain_stop','input_caused_exit')),'Invented stop qualification')
    require(all(row==dict(handles=None,memory=None,peak=None,status='UNKNOWN') for row in e['domains'].values()),'Invented resource qualification')
    require(e['timing']['controller_elapsed_ms'] is None and e['timing']['overshoot_ms'] is None and e['timing']['origin_mapping']=='UNKNOWN','Invented controller timing')
    manifest=decode(READS['.orchestration/reports/PM-hyperv-r5-native-admission-inputs-20261005-01.json'])
    plan=manifest['admission_store_plan']
    require(e['pins']=={key:plan[key] for key in ('payload_sha256','policy_sha256','agent_sha256','invocation_sha256','activation_sha256')},'Native/source/admission pins differ')
    require(e['routing']['invocation']==manifest['future_launch']['arguments'] and e['admission']['implementation_reviewed'] is True and e['admission']['pm_one_attempt_activated'] is True,'Routing/admission differs')
    integrity=decode(READS[BASE+'/publication-integrity.json'])
    # Publication schema is supplied by frozen owner metadata; inspect actual rows.
    declared=integrity.get('artifacts')
    require(isinstance(declared,list),'Unknown integrity row schema')
    require(len(declared)==3,'Expected evidence/report/handoff pins')
    for row in declared:
        rel=row['path'];require(rel in expected,'Unexpected integrity file')
        require(row['sha256']==expected[rel]['sha256'] and row['bytes']==expected[rel]['bytes'],'Integrity row pin differs')
    pair_bytes=sum(expected[rel]['bytes'] for rel in (BASE+'.md','.orchestration/handoffs/HYPERV-READINESS-001-03-native-one-shot-20261005-01.md'))
    integrity_bytes=expected[BASE+'/publication-integrity.json']['bytes']
    require(pair_bytes+integrity_bytes<=65536 and len(raw)+pair_bytes+integrity_bytes<=1048576,'Owner publication budget exceeded')
    print(json.dumps(dict(result='PASS_NATIVE_TERMINAL_SAVED_DATA_INTAKE_NOT_READINESS_PASS',files=len(READS),data_bytes=sum(map(len,READS.values())),owner_publication_bytes=len(raw)+pair_bytes+integrity_bytes,owner_summary_integrity_bytes=pair_bytes+integrity_bytes,overall='ERROR',exit_code=1,controller=e['counts']['controller'],actual_read_counts=e['counts']['payload'],actual_management_read_total=None,evidence_completeness='EVIDENCE_INCOMPLETE',primary_error=e['primary_error'],grant='CONSUMED_NO_RESET_NO_RETRY',reservation_basis='OWNER_ROLE_AND_ACTUAL_SINGLETON_RESULT_NOT_PM_STORE_ACCESS',evidence_pin=expected[BASE+'/evidence.json'],artifact_pins=list(expected.values()),independent_review='PENDING',native_readiness='NOT_ESTABLISHED',parent_native_queries='NOT_RUN',limitations=['Sequential file checks not continuous atomic observation','Store state is owner-reported; no parent context store read','Source grammar/projection adequacy is independent08 scope','No reconstruction of wrapped row or hidden entry/count','PermissionDenied cause/security remedy unestablished;no approval-review rejection observed']),ensure_ascii=True,indent=2))

if __name__=='__main__':
    try:main()
    except Exception as error:
        print(json.dumps(dict(result='FAIL_NATIVE_TERMINAL_DATA_INTAKE',error=str(error),native_queries='NOT_RUN',retry=False)),file=sys.stderr)
        raise SystemExit(1)
