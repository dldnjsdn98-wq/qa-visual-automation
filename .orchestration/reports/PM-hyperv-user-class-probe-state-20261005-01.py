"""PM-only bounded metadata stage changes; never run diagnostic source."""
import hashlib,json,os,re,stat,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
assert Path(sys.executable)==Path('C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')
STAGE=sys.argv[1];assert STAGE in ('PREPARING','REVIEW_READY','REVIEW_DELIVERED','REVIEW_STARTED','REVIEW_ACCEPTED_USER_ACTION_READY')
DATA=json.loads(sys.argv[2]) if len(sys.argv)>2 else {}
assert set(DATA)<=set(('manifest','manifest_sha256','manifest_bytes','activation','activation_sha256','activation_bytes','input_count','input_bytes','observed_turn','latest_cursor','dispatch_clock_utc','report','report_sha256','report_bytes','handoff','handoff_sha256','handoff_bytes','independent_verdict','independent_executable'))
KEY='hyperv_user_class_probe_20261005'
FILES=('.orchestration/PROJECT_STATE.yaml','.orchestration/TASKS.yaml','.orchestration/ACCEPTANCE.yaml')
def read(rel,limit):
    assert rel.startswith('.orchestration/') and not any(c in rel for c in ('..','\\',':','\x00'))
    path=ROOT/rel
    for node in (path,)+tuple(path.parents):
        info=node.lstat();assert not stat.S_ISLNK(info.st_mode) and not(getattr(info,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT)
    before=path.stat();assert stat.S_ISREG(before.st_mode) and before.st_size<=limit
    with path.open('rb') as stream:
        opened=os.fstat(stream.fileno());raw=stream.read(limit+1);after=os.fstat(stream.fileno())
    current=path.stat();sig=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
    assert sig(before)==sig(opened)==sig(after)==sig(current) and len(raw)==before.st_size
    raw.decode('utf-8-sig','strict');return raw
for prefix in ('manifest','activation','report','handoff'):
    if prefix in DATA:
        raw=read(DATA[prefix],65536);assert len(raw)==DATA[prefix+'_bytes'] and hashlib.sha256(raw).hexdigest()==DATA[prefix+'_sha256'],prefix
sys.path.insert(0,str(ROOT/'.venv/Lib/site-packages'))
import yaml
assert Path(yaml.__file__)==ROOT/'.venv/Lib/site-packages/yaml/__init__.py'
class Loader(yaml.SafeLoader):
    def construct_mapping(self,node,deep=False):
        self.flatten_mapping(node);out={}
        for keynode,valuenode in node.value:
            key=self.construct_object(keynode,deep=deep);assert key not in out;out[key]=self.construct_object(valuenode,deep=deep)
        return out
parse=lambda raw:yaml.load(raw.decode('utf-8-sig'),Loader=Loader)
initial=dict(owner='01',task_context='HYPERV-READINESS-001',review_task_id='REVIEW-HYPERV-READINESS-001',revision='user-class-probe-plan-01',identity='PM-USER-CLASS-METADATA-20261005/one',status='PREPARING',authority='.orchestration/reports/PM-hyperv-user-class-probe-authority-20261005-01.json',human_message='01a10baa-32a8-7413-b632-08575210e636',human_text='ㄱㄱ',new_scope_authorized=True,independent_verdict=None,independent_executable=None,execution_admission='BLOCKED_PENDING_CANDIDATE_AND_INDEPENDENT_REVIEW',execution_by='HUMAN_EXTERNAL_ORDINARY_DLDNJ_ONLY',native_queries='NOT_RUN',new_attempt_launches=0,new_reservation='NOT_CREATED',old_grant='CONSUMED_NO_RESET_NO_RETRY',old_native_reset=False,worker='01a10bac-5fa4-7150-8ff1-4054d891411a',worker_difficulty='high',worker_requested_model='gpt-6.1-sol',worker_requested_reasoning='high',worker_actual_model='unverified',review_difficulty='high',review_difficulty_reason='New execution-context boundary, durable one-shot admission and truthful interrupted evidence',review_requested_model='gpt-6.1-sol',review_requested_reasoning='high',review_actual_model='unverified',review_delivery_status='NOT_DISPATCHED',review_execution_status='NOT_STARTED',scope='Exact class metadata, account/admin-role guards and named local reservation/evidence publication; no security changes/VM/runtime/Q0 qualification',cancel_boundary='Human 30s cancellation request target; full stop/resources UNKNOWN; no retry',commit_push_now=False)
def taskblock(text,values):
    match=re.search(r'^- id: REVIEW-HYPERV-READINESS-001\n.*?(?=^- id: )',text,re.M|re.S);assert match
    block=match.group(0)
    for key,value in values.items():
        row='  '+key+': '+json.dumps(value,separators=(',',':'))+'\n'
        block,n=re.subn(r'^  '+re.escape(key)+r':[^\n]*\n',lambda _:row,block,flags=re.M);assert n<=1
        if n==0:block=block.rstrip()+'\n'+row+'\n'
    return text[:match.start()]+block+text[match.end():]
updates=[];docs=[]
for rel in FILES:
    raw=read(rel,2097152);doc=parse(raw);text=raw.decode('utf-8-sig').replace('\r\n','\n')
    if STAGE=='PREPARING':assert KEY not in doc;record=dict(initial)
    else:record=dict(doc[KEY])
    record.update(DATA)
    if STAGE=='REVIEW_READY':
        assert record['status']=='PREPARING';record.update(status='INDEPENDENT_REVIEW_READY',review_delivery_status='NOT_DISPATCHED',review_execution_status='NOT_STARTED')
    if STAGE=='REVIEW_DELIVERED':
        assert record['status']=='INDEPENDENT_REVIEW_READY';record.update(review_delivery_status='DELIVERED_EXISTING08_MATCHING_THREAD_ID_ISERROR_FALSE')
    if STAGE=='REVIEW_STARTED':
        assert record['review_delivery_status'].startswith('DELIVERED');record.update(status='INDEPENDENT_REVIEW_IN_PROGRESS',review_execution_status='STARTED_EXISTING08_STATIC_NEW_PLAN_REVIEW')
    if STAGE=='REVIEW_ACCEPTED_USER_ACTION_READY':
        assert DATA['independent_verdict']=='ACCEPTED' and isinstance(DATA['independent_executable'],str) and DATA['report_bytes']+DATA['handoff_bytes']<=24576
        assert record['status']=='INDEPENDENT_REVIEW_IN_PROGRESS';record.update(status='APPROVED_EXACT_HUMAN_ONE_RUN_AWAITING_USER_EXECUTION',review_execution_status='COMPLETED_INDEPENDENT_STATIC_REVIEW_ERROR_NULL_IDLE',execution_admission='EXACT_HUMAN_ONE_RUN_PM_ACTIVATED_NOT_AGENT_EXECUTION')
    replacement=KEY+': '+json.dumps(record,separators=(',',':'))+'\n'
    if KEY in doc:text,n=re.subn(r'^'+KEY+r':[^\n]*\n',lambda _:replacement,text,flags=re.M);assert n==1
    else:text=text.rstrip()+'\n\n'+replacement
    if rel.endswith('PROJECT_STATE.yaml'):text,n=re.subn(r'^current_milestone:.*$', 'current_milestone: USER_CLASS_PROBE_'+STAGE,text,flags=re.M);assert n==1
    if rel.endswith('TASKS.yaml') and STAGE!='PREPARING':
        old={t['id']:t for t in doc['tasks']}['REVIEW-HYPERV-READINESS-001']
        values=dict(status='READY' if STAGE in ('REVIEW_READY','REVIEW_DELIVERED') else 'IN_PROGRESS',goal='Independently review NEW human user-context class metadata diagnostic source and exact execution boundaries',current_revision='user-class-probe-plan-01',scope=record['scope'],entry_condition='PM exact new candidate/input pins and direct human scoped approval; historical r5 PREP/native record retained',completion_condition='Exact new plan executable verdict and NEW pair, no native/runtime query',verification='STATIC source/path/one-shot/output/error/cancel review and named saved-data pins only',difficulty='high',difficulty_reason=record['review_difficulty_reason'],requested_model='gpt-6.1-sol',requested_reasoning_effort='high',planned_request='gpt-6.1-sol/high',actual_model='unverified',review_result=None,executable_result=None,report=None,report_sha256=None,report_bytes=None,handoff=None,handoff_sha256=None,handoff_bytes=None,required_findings=[],delivery_status=record['review_delivery_status'],execution_status=record['review_execution_status'],observed_turn=record.get('observed_turn'),latest_cursor=record.get('latest_cursor'),dispatch_clock_observed_utc=record.get('dispatch_clock_utc'),activation_handoff=record.get('activation'),activation_handoff_sha256=record.get('activation_sha256'),current_input_manifest=record.get('manifest'),current_input_manifest_sha256=record.get('manifest_sha256'),current_report_expected='.orchestration/reports/REVIEW-HYPERV-READINESS-001-08-user-class-plan-20261005-01.md',current_handoff_expected='.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-08-user-class-plan-20261005-01.md',report_scope='NEW_USER_CONTEXT_PLAN_ONLY_NOT_NATIVE_RESULT_REOPEN')
        if STAGE=='REVIEW_READY':
            assert old['status']=='DONE' and old['current_revision']=='native-result-01';values['historical_native_result_task_snapshot_20261005']=old
        if STAGE=='REVIEW_ACCEPTED_USER_ACTION_READY':values.update(status='DONE',review_result=DATA['independent_verdict'],executable_result=DATA['independent_executable'],report=DATA['report'],report_sha256=DATA['report_sha256'],report_bytes=DATA['report_bytes'],handoff=DATA['handoff'],handoff_sha256=DATA['handoff_sha256'],handoff_bytes=DATA['handoff_bytes'])
        text=taskblock(text,values)
    new=parse(text.encode('utf-8'))
    for key in ('hyperv_native_execution_result_20261005','hyperv_native_evidence_review_20261005','hyperv_native_one_shot_activation_20261005','hyperv_minimal_diagnosis_20261005','phase3_conditional_git_authority_20261005','hyperv_r5_implementation_review_20261005'):assert new[key]==doc[key],key
    if 'tasks' in doc:
        assert len(new['tasks'])==66 and [t['id'] for t in new['tasks']]==[t['id'] for t in doc['tasks']]
        for oldtask,newtask in zip(doc['tasks'],new['tasks']):
            if oldtask['id']!='REVIEW-HYPERV-READINESS-001':assert oldtask==newtask,oldtask['id']
    docs.append(new);updates.append((ROOT/rel,raw,text.encode('utf-8')))
assert docs[0][KEY]==docs[1][KEY]==docs[2][KEY]
tasks={t['id']:t for t in docs[1]['tasks']};assert tasks['HYPERV-READINESS-001']['status']=='DONE' and tasks['PROOF-DESKTOP-EXPORT-001']['status']=='BLOCKED'
phases={p['phase']:p for p in docs[2]['phases']};assert [phases[n]['status'] for n in (1,2,3)]==['ACCEPTED','ACCEPTED','IN_PROGRESS']
criteria=phases[3]['criteria']+docs[2]['desktop_transition']['criteria'];assert len(criteria)==12 and all(c['status']=='NOT_RUN' for c in criteria)
assert 'NO_GO' in docs[2]['desktop_q0_spec_review_gate_20261003']['owner_result']
for path,old,new in updates:assert path.read_bytes()==old,'Concurrent edit';path.write_bytes(new)
for path,old,new in updates:assert path.read_bytes()==new,'Readback changed'
print(json.dumps(dict(result='PASS_NEW_USER_CLASS_PROBE_METADATA_ONLY',stage=STAGE,task_ids=66,record=record,phases=['ACCEPTED','ACCEPTED','IN_PROGRESS'],ac_not_run=12,full_q0='NO_GO',proof='BLOCKED',old_grant='CONSUMED_NO_RESET_NO_RETRY',new_queries='NOT_RUN',runtime_tests='NOT_RUN',commit_push='NOT_RUN'),indent=2))
