"""PM saved-data diagnosis/future Git authority metadata only; no host query."""
import hashlib,json,os,re,stat,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.argv[1:]
assert Path(sys.executable)==Path('C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')
FILES=('.orchestration/PROJECT_STATE.yaml','.orchestration/TASKS.yaml','.orchestration/ACCEPTANCE.yaml')
AUTH='.orchestration/reports/PM-hyperv-minimal-diagnosis-authority-20261005-01.json'
REPORT='.orchestration/reports/PM-hyperv-minimal-diagnosis-20261005-01.md'
HANDOFF='.orchestration/handoffs/PM-hyperv-minimal-diagnosis-20261005-01.md'
GIT='.orchestration/handoffs/PM-phase3-conditional-git-authority-20261005-01.md'
SUPPORT='.orchestration/reports/PM-hyperv-minimal-diagnosis-support-20261005-01.md'
CONTEXT='.orchestration/reports/PM-hyperv-minimal-diagnosis-current-context-20261005-01.json'
READS={}
def read(rel,cap):
    assert rel.startswith('.orchestration/') and not any(c in rel for c in ('..','\\',':','\x00'))
    path=ROOT/rel
    for component in (path,)+tuple(path.parents):
        info=component.lstat();assert not stat.S_ISLNK(info.st_mode) and not(getattr(info,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT)
    before=path.stat();assert stat.S_ISREG(before.st_mode) and before.st_size<=cap
    with path.open('rb') as stream:
        opened=os.fstat(stream.fileno());data=stream.read(cap+1);after=os.fstat(stream.fileno())
    now=path.stat();sig=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
    assert sig(before)==sig(opened)==sig(after)==sig(now) and len(data)==before.st_size
    data.decode('utf-8-sig','strict');READS[rel]=data;return data
def unique(pairs):
    obj={}
    for key,value in pairs:assert key not in obj;obj[key]=value
    return obj
authority=json.loads(read(AUTH,32768).decode('utf-8'),object_pairs_hook=unique)
human=lambda item: next(i for i in item['items'] if i['type']=='userMessage')
git_request=human(authority['conditional_git_request'])
assert git_request['id']=='01a10b4a-e78f-71f0-87b3-755535a8927b' and git_request['content'][0]['text'].strip()=='페이즈3 완료되면 커밋/푸시 한번만 진행해줘'
diag_request=human(authority['diagnostic_authorization'])
assert diag_request['id']=='01a10b98-0fd7-70f3-ac38-385d601b769b' and diag_request['content'][0]['text'].strip()=='ㄱㄱ 내가 해야될거 있으면 언제든 알려주고'
pins=[]
for rel in (AUTH,REPORT,HANDOFF,GIT,SUPPORT,CONTEXT):
    raw=READS.get(rel) or read(rel,65536);pins.append(dict(path=rel,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
diagnosis=dict(owner='01',task_context='HYPERV-READINESS-001',status='SAVED_ANALYSIS_COMPLETED_USER_CONTEXT_PROPOSAL_PENDING_DECISION',scope='New saved-only cause separation and exact minimal diagnostic proposal; not repeated implementation/result review',authority_source=AUTH,human_message=diag_request['id'],report=REPORT,handoff=HANDOFF,publication_pins=pins,difficulty='high',difficulty_reason='Uncertain CIM permission cause and boundary between current token, account privileges and security remediation',requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',support_agent='01a10b99-c6ef-70c2-860f-6cd4fa47d71c',support_request='gpt-6.1-sol/high',support_actual_model='unverified',facts='R1Running;R2PermissionDeniedHRESULT0x80041003;R2entryUNKNOWN/countnull;R3NOT_RUN;totalnull;consumedgrant',current_context_evidence=CONTEXT,current_account='wonwoo\\codexsandboxonline',current_integrity='Medium',current_admin_sid_present=False,registered_administrator='wonwoo\\dldnj',historical_native_token='NOT_ESTABLISHED',cause='UNESTABLISHED',recommendation='Decide on separately scoped non-elevated human dldnj single class-metadata read with context guards; no sandbox administrator change or consumed-grant retry',superseded_candidate='Current sandbox token discriminator already observed elsewhere; do not repeat',new_query_authorized=False,new_queries_run=0,admin_retry_required='UNESTABLISHED',security_change_authorized=False,old_grant='CONSUMED_NO_RESET_NO_RETRY',old_grant_reset=False,owner_runtime_tests='NOT_RUN',completed_review_reopened=False,new_task_ids=0,next_owner='Existing coordination/user decision; PM controls any separately authorized reviewed activation')
future=dict(owner='01',status='RECORDED_FUTURE_CONDITION_NOT_MET',source='PM_DIRECT_READ_THREAD_HUMAN_ORIGINAL',source_thread=authority['source_thread_id'],human_message=git_request['id'],human_turn=authority['conditional_git_request']['turn_id'],instruction=git_request['content'][0]['text'].strip(),response_message='msg_0db9089e90c9f778016ac36728778487d08100db07109e8e5c',response=next(i for i in authority['conditional_git_request']['items'] if i['id']=='msg_0db9089e90c9f778016ac36728778487d08100db07109e8e5c')['content'][0]['text'],evidence=AUTH,handoff=GIT,condition='Required Phase3 implementation, actual validation, independent reviews and final PM Phase3 ACCEPTED',scope='One commit/push cycle for reviewed project-related changes only; unrelated/user/private data preserved',authorized_cycle_limit=1,current_condition_met=False,current_commit_authorized=False,current_push_authorized=False,cycles_executed=0,deployment_authorized=False,security_change_authorized=False,data_deletion_authorized=False,blanket_ban_relationship='Current-scope prohibitions remain; directly authorized narrow future conditional Git cycle recorded separately; no present execution')
sys.path.insert(0,str(ROOT/'.venv/Lib/site-packages'))
import yaml
assert Path(yaml.__file__)==ROOT/'.venv/Lib/site-packages/yaml/__init__.py'
class Loader(yaml.SafeLoader):
    def construct_mapping(self,node,deep=False):
        self.flatten_mapping(node);out={}
        for k,v in node.value:
            key=self.construct_object(k,deep=deep);assert key not in out;out[key]=self.construct_object(v,deep=deep)
        return out
def parse(raw):return yaml.load(raw.decode('utf-8-sig'),Loader=Loader)
updates=[];docs=[];newdocs=[]
for rel in FILES:
    raw=read(rel,2097152);doc=parse(raw);docs.append(doc)
    assert 'hyperv_minimal_diagnosis_20261005' not in doc and 'phase3_conditional_git_authority_20261005' not in doc,'Do not repeat completed adoption'
    text=raw.decode('utf-8-sig').replace('\r\n','\n').rstrip()+'\n\n'
    text+='hyperv_minimal_diagnosis_20261005: '+json.dumps(diagnosis,separators=(',',':'))+'\n\n'
    text+='phase3_conditional_git_authority_20261005: '+json.dumps(future,separators=(',',':'))+'\n'
    if rel.endswith('PROJECT_STATE.yaml'):
        text,n=re.subn(r'^current_milestone:.*$', 'current_milestone: SAVED_R2_DIAGNOSIS_COMPLETED_MINIMAL_NEW_QUERY_DECISION_PENDING',text,flags=re.M);assert n==1
    new=parse(text.encode('utf-8'));newdocs.append(new)
    preserved={key:value for key,value in new.items() if key not in ('hyperv_minimal_diagnosis_20261005','phase3_conditional_git_authority_20261005','current_milestone')}
    expected={key:value for key,value in doc.items() if key!='current_milestone'}
    assert preserved==expected,'Other metadata/task/history/phase changed'
    updates.append((ROOT/rel,raw,text.encode('utf-8')))
for key in ('hyperv_native_execution_result_20261005','hyperv_native_evidence_review_20261005','hyperv_minimal_diagnosis_20261005','phase3_conditional_git_authority_20261005'):
    assert newdocs[0][key]==newdocs[1][key]==newdocs[2][key],key
tasks={t['id']:t for t in newdocs[1]['tasks']};assert len(tasks)==len(newdocs[1]['tasks'])==66
assert tasks['HYPERV-READINESS-001']['status']==tasks['REVIEW-HYPERV-READINESS-001']['status']=='DONE'
assert tasks['PROOF-DESKTOP-EXPORT-001']['status']=='BLOCKED'
phases={p['phase']:p for p in newdocs[2]['phases']};assert [phases[n]['status'] for n in (1,2,3)]==['ACCEPTED','ACCEPTED','IN_PROGRESS']
criteria=phases[3]['criteria']+newdocs[2]['desktop_transition']['criteria'];assert len(criteria)==12 and all(c['status']=='NOT_RUN' for c in criteria)
assert 'NO_GO' in newdocs[2]['desktop_q0_spec_review_gate_20261003']['owner_result']
native=newdocs[0]['hyperv_native_execution_result_20261005'];assert native['overall']=='ERROR' and native['retry_eligible'] is False and native['readiness_qualified'] is False and native['grant']=='CONSUMED_NO_RESET_NO_RETRY' and native['actual_read_counts']=={'R1':1,'R2':None,'R3':0} and native['actual_management_read_total'] is None
for path,old,new in updates:assert path.read_bytes()==old,'Concurrent metadata edit';path.write_bytes(new)
for path,old,new in updates:assert path.read_bytes()==new,'Readback changed'
print(json.dumps(dict(result='PASS_SAVED_DIAGNOSIS_AND_CONDITIONAL_GIT_METADATA_ONLY',task_ids=66,tasks_history_unchanged=True,phase_statuses=['ACCEPTED','ACCEPTED','IN_PROGRESS'],ac_not_run=12,full_q0='NO_GO',proof='BLOCKED',native_grant='CONSUMED_NO_RESET_NO_RETRY',new_host_queries='NOT_RUN',runtime_tests='NOT_RUN',commit_push='NOT_RUN_FUTURE_CONDITION_NOT_MET',source_originals_verified=True,publication_pins=pins),indent=2))
