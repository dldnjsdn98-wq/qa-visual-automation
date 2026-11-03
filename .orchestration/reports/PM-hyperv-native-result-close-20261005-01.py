"""PM final saved-pair intake, record-only adoption and three-YAML verification."""
import hashlib,json,os,re,stat,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
PYTHON=Path('C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')
assert Path(sys.executable)==PYTHON and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.argv[1:]
CONTROL='.orchestration/reports/PM-hyperv-native-result-final-review-pins-20261005-01.json'
STATEFILES=('.orchestration/TASKS.yaml','.orchestration/PROJECT_STATE.yaml','.orchestration/ACCEPTANCE.yaml')
KEY='hyperv_native_evidence_review_20261005';ACT='hyperv_native_one_shot_activation_20261005';RESULT='hyperv_native_execution_result_20261005'
READS={}
def read(rel,cap):
    assert rel.startswith(('.orchestration/','docs/')) and not any(s in rel for s in ('..','\\',':','\x00','\r','\n'))
    path=ROOT/rel
    for node in (path,)+tuple(path.parents):
        info=node.lstat();assert not stat.S_ISLNK(info.st_mode) and not(getattr(info,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT)
    before=path.stat();assert stat.S_ISREG(before.st_mode) and before.st_size<=cap
    with path.open('rb') as stream:
        opened=os.fstat(stream.fileno());data=stream.read(cap+1);after=os.fstat(stream.fileno())
    current=path.stat();sig=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
    assert sig(before)==sig(opened)==sig(after)==sig(current) and len(data)==before.st_size
    READS[rel]=data;return data
def unique(pairs):
    result={}
    for key,value in pairs:assert key not in result;result[key]=value
    return result
def decode(data):return json.loads(data.decode('utf-8-sig'),object_pairs_hook=unique)
control=decode(read(CONTROL,16384))
assert control['verdict']=='ACCEPTED' and control['pm_full_pair_read'] is True and control['completed_error_null_idle'] is True
assert control['turn']=='01a10b7e-5e36-7811-9a7e-e3bee62891bb'
assert len(control['pins'])==3
for row in control['pins']:
    raw=read(row['path'],262144);assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
pair=control['pins'][:2];prior=decode(READS[control['pins'][2]['path']])
assert sum(row['bytes'] for row in pair)<=24576
assert prior['result']=='PASS_PM_HYPERV_NATIVE_ERROR_STATE_METADATA_ONLY'
sys.path.insert(0,str(ROOT/'.venv/Lib/site-packages'))
import yaml
assert Path(yaml.__file__)==ROOT/'.venv/Lib/site-packages/yaml/__init__.py'
class Loader(yaml.SafeLoader):
    def construct_mapping(self,node,deep=False):
        self.flatten_mapping(node);result={}
        for k,v in node.value:
            key=self.construct_object(k,deep=deep);assert key not in result
            result[key]=self.construct_object(v,deep=deep)
        return result
def parse(data):return yaml.load(data.decode('utf-8-sig'),Loader=Loader)
docs=[parse(read(rel,2097152)) for rel in STATEFILES]
def common(key):
    rows=[doc[key] for doc in docs];assert rows[0]==rows[1]==rows[2],key;return rows[0]
historical=common('hyperv_r5_implementation_review_20261005')
assert historical==prior['historical_approved_r5_review']
assert common('hyperv_r5_submission_20261005')==prior['historical_r5_submission']
assert common('hyperv_r5_correction_20261004')==prior['historical_r5_correction']
assert common('hyperv_r4_implementation_review_20261004')==prior['historical_r4_review']
assert common('hyperv_r4_submission_20261004')==prior['historical_r4_submission']
assert common('hyperv_necessary_query_authority_20261004')==prior['necessary_query_authority']
review=common(KEY);assert review['result'] is None and review['status']=='IN_PROGRESS'
result=common(RESULT);assert result['overall']=='ERROR' and result['grant']=='CONSUMED_NO_RESET_NO_RETRY' and result['actual_read_counts']=={'R1':1,'R2':None,'R3':0} and result['actual_management_read_total'] is None and result['retry_eligible'] is False and result['readiness_qualified'] is False
review=dict(review);review.update(status='DONE',result='ACCEPTED',executable='NOT_AUTHORIZED_GRANT_EXHAUSTED',execution_status='COMPLETED_NATIVE_RESULT_RECORD_REVIEW_ERROR_NULL_IDLE',completed_turn=control['turn'],latest_cursor=control['cursor'],report=pair[0]['path'],report_sha256=pair[0]['sha256'],report_bytes=pair[0]['bytes'],handoff=pair[1]['path'],handoff_sha256=pair[1]['sha256'],handoff_bytes=pair[1]['bytes'],required_findings=[],scope='ACCEPTED_TERMINAL_ERROR_RECORD_ONLY_NOT_READINESS_OR_NEW_EXECUTION',pm_adoption='FULL_PAIR_READ_EXTERNAL_PINS_MATCH_DATA_ONLY')
native=dict(common(ACT));native.update(status='EXECUTED_TERMINAL_ERROR_RECORD_ACCEPTED_NO_READINESS',independent_native_evidence_review='ACCEPTED_ERROR_RECORD_ONLY',review_report_sha256=pair[0]['sha256'],review_handoff_sha256=pair[1]['sha256'])
result=dict(result);result.update(status='TERMINAL_ERROR_SAVED_EVIDENCE_ACCEPTED_RECORD_ONLY',independent_record_verdict='ACCEPTED',independent_review=KEY)
def top(text,key,value):
    updated,n=re.subn(r'^'+key+r':[^\n]*$',lambda _:key+': '+json.dumps(value,separators=(',',':')),text,flags=re.M);assert n==1;return updated
def task(text,task_id,values):
    found=re.search(r'^- id: '+task_id+r'\n.*?(?=^- id: |^[^\s#-]|\Z)',text,re.M|re.S);assert found
    block=found.group(0)
    for key,value in values.items():
        row='  '+key+': '+json.dumps(value)+'\n';block,n=re.subn(r'^  '+key+r':[^\n]*\n',lambda _:row,block,flags=re.M);assert n<=1
        if n==0:block=block.rstrip()+'\n'+row+'\n'
    return text[:found.start()]+block+text[found.end():]
updates=[];newdocs=[]
for rel,doc in zip(STATEFILES,docs):
    text=READS[rel].decode('utf-8-sig').replace('\r\n','\n')
    for key,value in ((KEY,review),(ACT,native),(RESULT,result)):text=top(text,key,value)
    text=text.replace('NATIVE_TERMINAL_ERROR_INDEPENDENT_SAVED_RESULT_REVIEW_IN_PROGRESS','NATIVE_TERMINAL_ERROR_RECORD_ACCEPTED_READINESS_BLOCKED_GRANT_EXHAUSTED')
    text=text.replace('SAVED_RESULT_REVIEW_IN_PROGRESS;FULLQ0_NOT_QUALIFIED','SAVED_RESULT_RECORD_ACCEPTED;FULLQ0_NOT_QUALIFIED')
    text=text.replace('recordreviewIN_PROGRESS;readinessNOT_ESTABLISHED','recordreviewACCEPTED;readinessNOT_ESTABLISHED')
    text=text.replace('INDEPENDENT_RECORD_REVIEW_PENDING','RECORD_ACCEPTED_READINESS_NOT_ESTABLISHED')
    text=text.replace('Independent_saved_native_result_review_then_record_only_disposition;no_next_query_or_security_remedy_authorized','Record_only_disposition_ACCEPTED;CIM_readiness_unestablished;no_next_query_or_security_remedy_authorized')
    if rel.endswith('PROJECT_STATE.yaml'):text=re.sub(r'^current_milestone:.*$','current_milestone: NATIVE_TERMINAL_ERROR_RECORD_ACCEPTED_READINESS_BLOCKED_GRANT_EXHAUSTED',text,flags=re.M)
    if rel.endswith('TASKS.yaml'):
        text=task(text,'REVIEW-HYPERV-READINESS-001',dict(status='DONE',review_result='ACCEPTED',executable_result='NOT_AUTHORIZED_GRANT_EXHAUSTED',execution_status=review['execution_status'],completed_turn=control['turn'],latest_cursor=control['cursor'],report=pair[0]['path'],report_sha256=pair[0]['sha256'],report_bytes=pair[0]['bytes'],handoff=pair[1]['path'],handoff_sha256=pair[1]['sha256'],handoff_bytes=pair[1]['bytes'],required_findings=[],report_scope=review['scope']))
        text=task(text,'HYPERV-READINESS-001',dict(status='DONE',review_result='ACCEPTED_ERROR_RECORD_ONLY',blocker=None,readiness_blocker='R2_CIM_PERMISSIONDENIED_R3_NOT_RUN_FULLQ0_NOT_QUALIFIED;GRANT_EXHAUSTED_NO_RETRY',completion_scope='TERMINAL_INFORMATION_ATTEMPT_AND_ACCEPTED_RECORD_ONLY_NOT_SUCCESSFUL_READINESS',independent_review_report=pair[0]['path'],independent_review_report_sha256=pair[0]['sha256']))
    new=parse(text.encode());assert new['hyperv_r5_implementation_review_20261005']==doc['hyperv_r5_implementation_review_20261005']
    if 'tasks' in doc:
        assert len(new['tasks'])==66 and [t['id'] for t in new['tasks']]==[t['id'] for t in doc['tasks']]
        oldtasks={t['id']:t for t in doc['tasks']};newtasks={t['id']:t for t in new['tasks']}
        for task_id in oldtasks:
            if task_id not in ('HYPERV-READINESS-001','REVIEW-HYPERV-READINESS-001'):assert oldtasks[task_id]==newtasks[task_id],task_id
        assert newtasks['PROOF-DESKTOP-EXPORT-001']['status']=='BLOCKED'
    newdocs.append(new);updates.append((ROOT/rel,READS[rel],text.encode('utf-8')))
for key in (KEY,ACT,RESULT):assert newdocs[0][key]==newdocs[1][key]==newdocs[2][key]
phases={p['phase']:p for p in newdocs[2]['phases']}
assert [phases[n]['status'] for n in (1,2,3)]==['ACCEPTED','ACCEPTED','IN_PROGRESS']
criteria=phases[3]['criteria']+newdocs[2]['desktop_transition']['criteria'];assert len(criteria)==12 and all(c['status']=='NOT_RUN' for c in criteria)
assert newdocs[1]['current_phase']==3 and 'NO_GO' in newdocs[2]['desktop_q0_spec_review_gate_20261003']['owner_result']
for doc in newdocs:
    assert doc[RESULT]['overall']=='ERROR' and doc[RESULT]['retry_eligible'] is False and doc[RESULT]['readiness_qualified'] is False
    assert doc['hyperv_internal_read_policy_r3_20261004']['current_execution_admission']=='EXHAUSTED_NATIVE_ONE_SHOT_ERROR_NO_RETRY'
for path,old,new in updates:assert path.read_bytes()==old,'concurrent edit detected';path.write_bytes(new)
for path,old,new in updates:assert path.read_bytes()==new,'adoption readback changed'
print(json.dumps(dict(result='PASS_FINAL_NATIVE_ERROR_RECORD_PAIR_INTAKE_ADOPTION_AND_METADATA',independent_record_verdict='ACCEPTED',review_pins=pair,review_turn=control['turn'],history_preserved=True,task_ids=66,phase_statuses=['ACCEPTED','ACCEPTED','IN_PROGRESS'],ac_not_run=12,full_q0='NO_GO',proof='BLOCKED',overall='ERROR',actual_read_counts={'R1':1,'R2':None,'R3':0},actual_management_read_total=None,grant='CONSUMED_NO_RESET_NO_RETRY',readiness='NOT_ESTABLISHED',future_execution='NOT_AUTHORIZED_GRANT_EXHAUSTED',native_queries='NOT_RUN_BY_PM',tests='NOT_RUN_BY_PM',limits='Sequential bounded DATA checks; record approval only; no source/runtime/provider readiness qualification'),indent=2))
