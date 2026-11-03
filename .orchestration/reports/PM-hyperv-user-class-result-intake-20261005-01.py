"""PM named saved-DATA intake/state only. No diagnostic execution or new query."""
import copy,hashlib,json,os,re,stat,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
assert Path(sys.executable)==Path('C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')
FILES=('.orchestration/PROJECT_STATE.yaml','.orchestration/TASKS.yaml','.orchestration/ACCEPTANCE.yaml')
KEY='hyperv_user_class_probe_20261005';TASK='REVIEW-HYPERV-READINESS-001'
def unique(pairs):
    out={}
    for k,v in pairs:
        assert k not in out;out[k]=v
    return out
def parse_json(raw):return json.loads(raw.decode('utf-8-sig','strict'),object_pairs_hook=unique)
def read(rel,limit=65536):
    p=ROOT/rel
    assert p.is_relative_to(ROOT) and not any(s in rel for s in ('..','\\',':','\x00'))
    for n in (p,)+tuple(p.parents):
        s=n.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT)
    before=p.stat();assert stat.S_ISREG(before.st_mode) and before.st_size<=limit
    with p.open('rb') as f:
        opened=os.fstat(f.fileno());raw=f.read(limit+1);after=os.fstat(f.fileno())
    sig=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
    assert sig(before)==sig(opened)==sig(after)==sig(p.stat()) and len(raw)==before.st_size
    raw.decode('utf-8-sig','strict');return raw
source='.orchestration/reports/PM-hyperv-user-class-probe-20261005-02/probe-user-context.ps1'
reservation='.orchestration/reports/PM-hyperv-user-class-probe-20261005-02/attempt-reservation.txt'
evidence='.orchestration/reports/PM-hyperv-user-class-probe-20261005-02/evidence.json'
pins={source:('2b215d776f591bc9168e5f067294e69f27a74689dfdf61938d19e979f64bd017',10982),reservation:('81b343174ba817e26cf2b3a1346db3419301afcea9bd9a84d9d23bae28fdfea3',35),evidence:('90e32a826fbe417511ed8d14ab4c2ed1301801261a1f3bac21e3a63c7c668b9d',602)}
cached={}
for rel,(digest,size) in pins.items():
    raw=read(rel,size);assert len(raw)==size and hashlib.sha256(raw).hexdigest()==digest;cached[rel]=raw
assert cached[reservation]==b'PM-USER-CLASS-METADATA-20261005/one'
receipt=parse_json(cached[evidence])
expected=dict(attempt_identity='PM-USER-CLASS-METADATA-20261005/one',reservation_status='RESERVED_NO_RESET_NO_RETRY',status='CLASS_NAME_OBSERVED',stage='CLASS_NAME_OBSERVATION',failure_kind='NONE',context_matches=True,admin_role_enabled=False,class_name_matches=True,token_read_intent_count=1,admin_role_check_intent_count=1,query_intent_count=1,actual_token_read_count=None,actual_cim_call_count=None,provider_entry='UNKNOWN',error_fields_status='NOT_APPLICABLE',error_id=None,error_category=None,exception_hresult=None,error_id_truncated=None,error_category_truncated=None)
assert set(receipt)==set(expected)
for k,v in expected.items():assert receipt[k]==v and type(receipt[k]) is type(v),k
reply='.orchestration/reports/PM-hyperv-user-class-console-report-20261005-01.json'
activation='.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-user-class-result-activation-20261005-01.md'
inputs=['AGENTS.md','docs/prompts/08_reviewer.md',source,reservation,evidence,reply,
 '.orchestration/reports/REVIEW-HYPERV-READINESS-001-08-user-class-plan-20261005-02.md',
 '.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-08-user-class-plan-20261005-02.md',
 '.orchestration/handoffs/PM-hyperv-user-class-human-one-run-20261005-01.md',activation]
rows=[]
for rel in inputs:
    raw=read(rel);cached[rel]=raw;rows.append(dict(path=rel,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
manifest='.orchestration/reports/PM-hyperv-user-class-result-inputs-20261005-01.json'
packet=dict(scope='SAVED_RESULT_RECORD_ONLY_NO_EXECUTION',inputs=rows,input_count=len(rows),input_bytes=sum(r['bytes'] for r in rows),execution_admission='CONSUMED_NO_RESET_NO_RETRY')
packet_raw=json.dumps(packet,ensure_ascii=False,indent=2).encode('utf-8');assert len(packet_raw)+packet['input_bytes']<=1048576
sys.path.insert(0,str(ROOT/'.venv/Lib/site-packages'))
import yaml
assert Path(yaml.__file__)==ROOT/'.venv/Lib/site-packages/yaml/__init__.py'
class Loader(yaml.SafeLoader):
    def construct_mapping(self,node,deep=False):
        out={}
        for kn,vn in node.value:
            k=self.construct_object(kn,deep=deep);assert isinstance(k,(str,int)) and k!='<<' and k not in out;out[k]=self.construct_object(vn,deep=deep)
        return out
parse=lambda raw:yaml.load(raw.decode('utf-8-sig','strict'),Loader=Loader)
raws=[read(rel,2097152) for rel in FILES];docs=[parse(raw) for raw in raws]
assert docs[0][KEY]==docs[1][KEY]==docs[2][KEY]
old=copy.deepcopy(docs[0][KEY]);assert old['status']=='APPROVED_EXACT_HUMAN_ONE_RUN_AWAITING_USER_EXECUTION' and old['independent_verdict']=='ACCEPTED' and old['independent_executable']=='EXECUTABLE_HUMAN_ONLY_ONE_RUN'
oldtask={t['id']:t for t in docs[1]['tasks']}[TASK];assert oldtask['status']=='DONE' and oldtask['current_revision']=='user-class-probe-plan-02'
record=copy.deepcopy(old);record['historical_user_class_plan_r2_record_snapshot_20261005']=old
record.update(revision='user-class-probe-result-01',status='SAVED_CLASS_NAME_OBSERVATION_READY_FOR_INDEPENDENT_RESULT_REVIEW',independent_result_verdict=None,execution_admission='CONSUMED_NO_RESET_NO_RETRY',native_queries='SAVED_CLASS_NAME_OBSERVATION_ACTUAL_ENTRY_UNKNOWN',new_attempt_launches=None,new_attempt_launches_basis='NO_INDEPENDENT_INVOCATION_COUNT_OR_LAUNCH_LOG',new_reservation='PRESENT_VALID_IDENTITY_PINNED',user_reported_status='ADMISSION_FAILED_NO_QUERY',user_reported_output_sequence=['EVIDENCE_WRITTEN','ADMISSION_FAILED_NO_QUERY'],console_report=reply,user_reported_command_basis='PASTED_TEXT_ONLY_CALL_OPERATOR_OMITTED_ACTUAL_SYNTAX_UNKNOWN',invocation_sequence='USER_REPORTED_SUCCESSFUL_PUBLICATION_THEN_ADMISSION_REFUSAL',invocation_sequence_basis='DIRECT_HUMAN_RECALL_CORROBORATED_BY_SAVED_RECEIPT_NOT_INDEPENDENT_LAUNCH_LOG',receipt=receipt,receipt_path=evidence,receipt_sha256=pins[evidence][0],receipt_bytes=602,reservation_path=reservation,reservation_sha256=pins[reservation][0],reservation_bytes=35,result_manifest=manifest,result_manifest_sha256=hashlib.sha256(packet_raw).hexdigest(),result_manifest_bytes=len(packet_raw),result_activation=activation,result_activation_sha256=rows[-1]['sha256'],result_activation_bytes=rows[-1]['bytes'],result_review_delivery_status='NOT_DISPATCHED',result_review_execution_status='NOT_STARTED',result_review_difficulty='medium',result_review_difficulty_reason='Bounded saved-data consistency and invocation provenance limits; no implementation',result_review_requested_model='gpt-6.1-sol',result_review_requested_reasoning='medium',result_review_actual_model='unverified',readiness='NOT_ESTABLISHED',new_query_or_retry_authorized=False)
values=dict(status='READY',current_revision='user-class-probe-result-01',goal='Independently verify faithful saved user-class result and console-status ambiguity',scope='STATIC_AND_SAVED_DATA_RESULT_RECORD_ONLY_NO_NEW_EXECUTION',entry_condition='Pinned current source,35byte reservation,602byte evidence and human reply; oldplan accepted and newattempt consumed',completion_condition='NEW independent result-record report/handoff with faithful observation/unknown limits',verification='Named saved-data pins/types/source trace; no source execution/new query',difficulty='medium',difficulty_reason=record['result_review_difficulty_reason'],requested_model='gpt-6.1-sol',requested_reasoning_effort='medium',planned_request='gpt-6.1-sol/medium',actual_model='unverified',review_result=None,executable_result='NOT_APPLICABLE_RESULT_RECORD_ONLY',report=None,report_sha256=None,report_bytes=None,handoff=None,handoff_sha256=None,handoff_bytes=None,required_findings=[],delivery_status='NOT_DISPATCHED',execution_status='NOT_STARTED',observed_turn=None,latest_cursor=None,dispatch_clock_observed_utc=None,activation_handoff=activation,activation_handoff_sha256=rows[-1]['sha256'],activation_handoff_bytes=rows[-1]['bytes'],current_input_manifest=manifest,current_input_manifest_sha256=hashlib.sha256(packet_raw).hexdigest(),current_input_manifest_bytes=len(packet_raw),current_report_expected='.orchestration/reports/REVIEW-HYPERV-READINESS-001-08-user-class-result-20261005-01.md',current_handoff_expected='.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-08-user-class-result-20261005-01.md',report_scope='SAVED_USER_CLASS_RESULT_ONLY_NOT_PLAN_REOPEN',historical_user_class_plan_r2_task_snapshot_20261005=oldtask)
outputs=[];newdocs=[]
for index,(rel,raw,doc) in enumerate(zip(FILES,raws,docs)):
    text=raw.decode('utf-8-sig','strict').replace('\r\n','\n')
    text,n=re.subn(r'^'+KEY+r':[^\n]*\n',lambda _:KEY+': '+json.dumps(record,separators=(',',':'))+'\n',text,flags=re.M);assert n==1
    if index==0:text,n=re.subn(r'^current_milestone:.*$', 'current_milestone: USER_CLASS_RESULT_REVIEW_READY',text,flags=re.M);assert n==1
    if index==1:
        m=re.search(r'^- id: REVIEW-HYPERV-READINESS-001\n.*?(?=^- id: )',text,re.M|re.S);assert m;block=m.group(0)
        for k,v in values.items():
            line='  '+k+': '+json.dumps(v,separators=(',',':'))+'\n'
            block,n=re.subn(r'^  '+re.escape(k)+r':[^\n]*\n',lambda _:line,block,flags=re.M);assert n<=1
            if n==0:block=block.rstrip()+'\n'+line+'\n'
        text=text[:m.start()]+block+text[m.end():]
    newraw=text.encode('utf-8');new=parse(newraw);assert set(new)==set(doc)
    allowed={KEY,'current_milestone'} if index==0 else {KEY,'tasks'} if index==1 else {KEY}
    for k in doc:
        if k not in allowed:assert new[k]==doc[k],k
    if index==1:
        assert len(new['tasks'])==66 and [t['id'] for t in new['tasks']]==[t['id'] for t in doc['tasks']]
        for ot,nt in zip(doc['tasks'],new['tasks']):
            if ot['id']!=TASK:assert ot==nt,ot['id']
            else:assert nt==dict(ot,**values) and nt['depends_on']==ot['depends_on']
    outputs.append(newraw);newdocs.append(new)
assert newdocs[0][KEY]==newdocs[1][KEY]==newdocs[2][KEY]
phases={p['phase']:p for p in newdocs[2]['phases']};assert [phases[n]['status'] for n in (1,2,3)]==['ACCEPTED','ACCEPTED','IN_PROGRESS']
criteria=phases[3]['criteria']+newdocs[2]['desktop_transition']['criteria'];assert len(criteria)==12 and all(c['status']=='NOT_RUN' for c in criteria)
tasks={t['id']:t for t in newdocs[1]['tasks']};assert tasks['PROOF-DESKTOP-EXPORT-001']['status']=='BLOCKED' and tasks['HYPERV-READINESS-001']['status']=='DONE'
assert 'NO_GO' in newdocs[2]['desktop_q0_spec_review_gate_20261003']['owner_result']
for rel,raw in cached.items():assert read(rel,len(raw))==raw,'Pinned input changed'
for rel,raw in zip(FILES,raws):assert read(rel,2097152)==raw,'Concurrent state edit'
with (ROOT/manifest).open('xb') as f:f.write(packet_raw)
for rel,raw,out in zip(FILES,raws,outputs):
    assert read(rel,2097152)==raw;assert (ROOT/rel).write_bytes(out)==len(out)
for rel,out in zip(FILES,outputs):assert read(rel,2097152)==out
assert read(manifest)==packet_raw
print(json.dumps(dict(result='PASS_SAVED_EVIDENCE_AND_CONSUMED_STATE_RESULT_REVIEW_READY',manifest=manifest,manifest_sha256=record['result_manifest_sha256'],manifest_bytes=len(packet_raw),activation=activation,activation_sha256=record['result_activation_sha256'],activation_bytes=record['result_activation_bytes'],input_count=len(rows),input_bytes=packet['input_bytes'],receipt=receipt,execution_admission='CONSUMED_NO_RESET_NO_RETRY',invocation_sequence=record['invocation_sequence'],task_ids=66,phases=['ACCEPTED','ACCEPTED','IN_PROGRESS'],full_q0='NO_GO',ac_not_run=12,proof='BLOCKED',new_queries='NOT_RUN_BY_PM',source_runtime_and_tests='NOT_RUN_BY_PM',commit_push='NOT_RUN'),indent=2))
