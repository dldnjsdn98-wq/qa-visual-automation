"""PM-only metadata adoption of verified saved terminal evidence; no native calls."""
import json, re, sys, stat
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
PYTHON=Path('C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')
assert Path(sys.executable)==PYTHON and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
sys.path.insert(0,str(ROOT/'.venv/Lib/site-packages'))
import yaml
FILES=['.orchestration/TASKS.yaml','.orchestration/PROJECT_STATE.yaml','.orchestration/ACCEPTANCE.yaml']
BASE='.orchestration/reports/HYPERV-READINESS-001-03-native-one-shot-20261005-01'
INTAKE='.orchestration/reports/PM-hyperv-native-terminal-intake-result-20261005-01.json'
assert json.loads((ROOT/INTAKE).read_text())['result']=='PASS_NATIVE_TERMINAL_SAVED_DATA_INTAKE_NOT_READINESS_PASS'
ACT='hyperv_native_one_shot_activation_20261005'
RESULT='hyperv_native_execution_result_20261005'
REVIEW='hyperv_native_evidence_review_20261005'
counts={'R1':1,'R2':None,'R3':0}
grant='CONSUMED_NO_RESET_NO_RETRY'
execution='COMPLETED_TERMINAL_ERROR_NO_RETRY_DEPENDENT_READINESS_BLOCKED'
pins=json.loads((ROOT/'.orchestration/reports/PM-hyperv-native-terminal-expected-pins-20261005-01.json').read_text())['pins'][:4]
result=dict(task_id='HYPERV-READINESS-001',identity='HYPERV-READINESS-001/r3/one',status='TERMINAL_ERROR_SAVED_EVIDENCE_PENDING_INDEPENDENT_REVIEW',overall='ERROR',exit_code=1,launch_attempts=1,input_attempts=0,poll_attempts=0,controller_launch_count=1,payload_intent_count=2,reservation=True,actual_read_counts=counts,actual_management_read_total=None,grant=grant,automatic_approval_review_rejection_observed=False,evidence_completeness='EVIDENCE_INCOMPLETE',readiness_qualified=False,retry_eligible=False,observations={'R1':{'outcome':'OBSERVED','service_state':'Running'},'R2':{'outcome':'ERROR','native_entry':'UNKNOWN','error_code':'0x80041003','error_name':'PermissionDenied'},'R3':{'outcome':'NOT_RUN'}},qualifications={'memory_64MiB':False,'handles_32':False,'full_stop':False},publication_pins=pins,pm_intake=INTAKE,pm_intake_receipt='b11df7/exit0',owner_turn='01a10b5f-944f-7711-9471-46f5e3762156',owner_execution='COMPLETED_ERROR_NULL_IDLE',initial_chunk='55d1f4',tests='NOT_RUN_BY_PM_OR_OWNER_NATIVE_PUBLICATION',security_remedy='UNESTABLISHED_OUTSIDE_CURRENT_SCOPE')
review=dict(task_id='REVIEW-HYPERV-READINESS-001',revision='native-result-01',owner='08',subject_task_id='HYPERV-READINESS-001',subject_identity=result['identity'],subject_record=RESULT,status='READY',result=None,executable=None,difficulty='medium',difficulty_reason='Bound saved terminal evidence interpretation; no design or runtime changes',requested_model='gpt-6.1-sol',requested_reasoning_effort='medium',actual_model='unverified',delivery_status='NOT_DISPATCHED',execution_status='NOT_STARTED',activation='.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-native-result-20261005-01.md',report=None,report_sha256=None,report_bytes=None,handoff=None,handoff_sha256=None,handoff_bytes=None,native_readiness='NOT_ESTABLISHED',future_execution='NOT_AUTHORIZED_GRANT_EXHAUSTED')
def top(text,key,value):
    pattern=r'^'+re.escape(key)+r':.*?(?=^[^\s#]|\Z)'
    replacement=key+': '+json.dumps(value,ensure_ascii=True,separators=(',',':'))+'\n\n'
    updated,n=re.subn(pattern,lambda _:replacement,text,flags=re.M|re.S)
    assert n==1,(key,n)
    return updated
def block(text,task_id,values):
    pattern=r'^- id: '+re.escape(task_id)+r'\n.*?(?=^- id: |^[^\s#-]|\Z)'
    found=re.search(pattern,text,re.M|re.S);assert found,task_id
    updated=found.group(0)
    for key,value in values.items():
        row='  '+key+': '+json.dumps(value,ensure_ascii=True,separators=(',',':'))+'\n'
        updated,n=re.subn(r'^  '+re.escape(key)+r':[^\n]*\n',lambda _:row,updated,flags=re.M)
        assert n<=1,(task_id,key)
        if n==0:updated=updated.rstrip()+'\n'+row+'\n'
    return text[:found.start()]+updated+text[found.end():]
outputs=[]
for rel in FILES:
    path=ROOT/rel
    for component in (path,)+tuple(path.parents):
        info=component.lstat();assert not stat.S_ISLNK(info.st_mode) and not(getattr(info,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT)
    original=path.read_bytes();assert len(original)<=2097152
    text=original.decode('utf-8-sig').replace('\r\n','\n');doc=yaml.safe_load(text)
    assert RESULT not in doc and REVIEW not in doc,'already adopted'
    native=dict(doc[ACT]);native.update(status='EXECUTED_TERMINAL_ERROR_PENDING_REVIEW',execution_status=execution,independent_native_evidence_review='READY_SAVED_DATA_ONLY',latest_cursor='9b361c85-cd2f-4fd8-a896-ab2399c31357:13',publication_pins=pins)
    text=top(text,ACT,native)
    authority=dict(doc['hyperv_necessary_query_authority_20261004']);authority.update(actual_queries=None,observed_native_attempts=1)
    text=top(text,'hyperv_necessary_query_authority_20261004',authority)
    text=text.rstrip()+'\n\n'+RESULT+': '+json.dumps(result,separators=(',',':'))+'\n\n'+REVIEW+': '+json.dumps(review,separators=(',',':'))+'\n'
    text=text.replace('NATIVE_ONE_ATTEMPT_ERROR_PERMISSIONDENIED_CONSUMED_OWNER_PUBLICATION_PENDING','NATIVE_TERMINAL_ERROR_INTAKE_PASS_INDEPENDENT_SAVED_RESULT_REVIEW_READY')
    if rel.endswith('PROJECT_STATE.yaml'):
        text,n=re.subn(r'^current_milestone:.*$', 'current_milestone: NATIVE_TERMINAL_ERROR_PERMISSIONDENIED_CONSUMED_INDEPENDENT_RESULT_REVIEW_READY',text,flags=re.M);assert n==1
    if rel.endswith('TASKS.yaml'):
        tasks={row['id']:row for row in doc['tasks']};old=tasks['REVIEW-HYPERV-READINESS-001']
        aliases={'historical_r5_'+key:value for key,value in old.items() if key not in ('id','phase','owner','depends_on','tests') and not key.startswith('historical_')}
        vals=dict(aliases);vals.update(status='READY',goal='Independently review saved terminal native evidence and conservative result record',scope='NEW saved-data result review pair only; no source/shared metadata edits or native execution',completion_condition='Independent ACCEPTED or CHANGES_REQUESTED for record integrity; readiness remains NOT_ESTABLISHED',verification='Bounded named saved DATA/hash/provenance review; no runtime/tests/probes',difficulty='medium',difficulty_reason=review['difficulty_reason'],requested_model='gpt-6.1-sol',requested_reasoning_effort='medium',planned_request='gpt-6.1-sol/medium',actual_model='unverified',current_revision='native-result-01',review_result=None,executable_result=None,delivery_status='NOT_DISPATCHED',execution_status='NOT_STARTED',observed_turn=None,latest_cursor=None,dispatch_clock_observed_utc=None,activation_handoff=review['activation'],activation_handoff_sha256=None,current_input_manifest=None,current_input_manifest_sha256=None,report=None,report_sha256=None,report_bytes=None,handoff=None,handoff_sha256=None,handoff_bytes=None,current_report_expected='.orchestration/reports/REVIEW-HYPERV-READINESS-001-08-native-result-20261005-01.md',current_handoff_expected='.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-08-native-result-20261005-01.md',closed_findings=[],required_findings=[],scope_recovery='NATIVE_RESULT_SAVED_DATA_ONLY_SEPARATE_MILESTONE',report_scope='NATIVE_RESULT_PENDING_NOT_READINESS_APPROVAL',entry_condition='Completed native publication and PM bounded DATA intake b11df7; exact manifest and dispatch required; historical PREP/r5 remains accepted')
        text=block(text,'REVIEW-HYPERV-READINESS-001',vals)
        text=block(text,'HYPERV-READINESS-001',dict(status='READY_FOR_REVIEW',execution_status=execution,blocker='CIM_PERMISSIONDENIED_NO_RETRY;INDEPENDENT_RESULT_RECORD_REVIEW_PENDING;READINESS_NOT_ESTABLISHED',overall='ERROR',exit_code=1,actual_read_counts=counts,actual_management_read_total=None,reservation=True,retry_eligible=False,readiness_qualified=False,latest_cursor='9b361c85-cd2f-4fd8-a896-ab2399c31357:13',report=BASE+'.md',report_sha256=pins[1]['sha256'],report_bytes=pins[1]['bytes'],handoff=pins[2]['path'],handoff_sha256=pins[2]['sha256'],handoff_bytes=pins[2]['bytes'],evidence=pins[0]['path'],evidence_sha256=pins[0]['sha256'],evidence_bytes=pins[0]['bytes'],evidence_completeness='EVIDENCE_INCOMPLETE'))
    new=yaml.safe_load(text)
    assert new['hyperv_r5_implementation_review_20261005']==doc['hyperv_r5_implementation_review_20261005']
    if 'tasks' in doc:assert [row['id'] for row in new['tasks']]==[row['id'] for row in doc['tasks']]
    outputs.append((path,original,text.encode('utf-8')))
for path,original,updated in outputs:
    assert path.read_bytes()==original,'concurrent edit detected'
    path.write_bytes(updated)
print(json.dumps({'result':'ADOPTED_TERMINAL_SAVED_ERROR_PENDING_REVIEW','files':FILES,'new_task_ids':0,'native_queries':'NOT_RUN','grant':grant}))
