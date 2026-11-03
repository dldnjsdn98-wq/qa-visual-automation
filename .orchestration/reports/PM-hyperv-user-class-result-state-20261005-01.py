"""PM-only serialized result-review metadata, never run candidate or probe."""
import copy,hashlib,json,os,re,stat,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');KEY='hyperv_user_class_probe_20261005';TASK='REVIEW-HYPERV-READINESS-001'
FILES=('.orchestration/PROJECT_STATE.yaml','.orchestration/TASKS.yaml','.orchestration/ACCEPTANCE.yaml')
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
assert Path(sys.executable)==Path('C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')
STAGE=sys.argv[1];assert STAGE in ('DELIVERED','STARTED','ACCEPTED','CHANGES_REQUESTED')
DATA=json.loads(sys.argv[2]);assert set(DATA)<=set(('observed_turn','latest_cursor','dispatch_clock_utc','report','report_sha256','report_bytes','handoff','handoff_sha256','handoff_bytes','required_findings'))
def read(rel,limit=65536):
    assert isinstance(rel,str) and rel.startswith('.orchestration/') and not any(s in rel for s in ('..','\\',':','\x00'))
    p=ROOT/rel
    for n in (p,)+tuple(p.parents):
        s=n.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT)
    before=p.stat();assert stat.S_ISREG(before.st_mode) and before.st_size<=limit
    with p.open('rb') as f:
        opened=os.fstat(f.fileno());raw=f.read(limit+1);after=os.fstat(f.fileno())
    sig=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
    assert sig(before)==sig(opened)==sig(after)==sig(p.stat()) and len(raw)==before.st_size
    raw.decode('utf-8-sig','strict');return raw
sys.path.insert(0,str(ROOT/'.venv/Lib/site-packages'))
import yaml
assert Path(yaml.__file__)==ROOT/'.venv/Lib/site-packages/yaml/__init__.py'
class Loader(yaml.SafeLoader):
    def construct_mapping(self,node,deep=False):
        out={}
        for kn,vn in node.value:
            k=self.construct_object(kn,deep=deep);assert isinstance(k,(str,int)) and k!='<<' and k not in out;out[k]=self.construct_object(vn,deep=deep)
        return out
parse=lambda raw:yaml.load(raw.decode('utf-8-sig'),Loader=Loader)
raws=[read(rel,2097152) for rel in FILES];docs=[parse(raw) for raw in raws]
assert docs[0][KEY]==docs[1][KEY]==docs[2][KEY]
record=copy.deepcopy(docs[0][KEY]);assert record['revision']=='user-class-probe-result-01' and record['execution_admission']=='CONSUMED_NO_RESET_NO_RETRY' and record['new_query_or_retry_authorized'] is False
oldtask={t['id']:t for t in docs[1]['tasks']}[TASK];assert oldtask['current_revision']==record['revision']
for k in ('observed_turn','latest_cursor','dispatch_clock_utc'):assert isinstance(DATA.get(k),str) and 0<len(DATA[k])<=256
pins={}
for stem in ('receipt','reservation','result_manifest','result_activation'):
    rel=record[stem+'_path'] if stem in ('receipt','reservation') else record[stem]
    raw=read(rel);assert len(raw)==record[stem+'_bytes'] and hashlib.sha256(raw).hexdigest()==record[stem+'_sha256'];pins[rel]=raw
if STAGE=='DELIVERED':
    assert record['result_review_delivery_status']=='NOT_DISPATCHED' and oldtask['status']=='READY'
    record['result_review_delivery_status']='DELIVERED_EXISTING08_MATCHING_THREAD_ID_ISERROR_FALSE'
elif STAGE=='STARTED':
    assert record['result_review_delivery_status'].startswith('DELIVERED') and record['result_review_execution_status']=='NOT_STARTED'
    record.update(status='SAVED_RESULT_INDEPENDENT_REVIEW_IN_PROGRESS',result_review_execution_status='STARTED_EXISTING08_SAVED_DATA_RESULT_REVIEW')
else:
    assert record['result_review_execution_status']=='STARTED_EXISTING08_SAVED_DATA_RESULT_REVIEW' and oldtask['status']=='IN_PROGRESS'
    assert DATA['report']=='.orchestration/reports/REVIEW-HYPERV-READINESS-001-08-user-class-result-20261005-01.md' and DATA['handoff']=='.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-08-user-class-result-20261005-01.md'
    assert DATA['report_bytes']+DATA['handoff_bytes']<=16384
    for stem in ('report','handoff'):
        raw=read(DATA[stem]);assert len(raw)==DATA[stem+'_bytes'] and hashlib.sha256(raw).hexdigest()==DATA[stem+'_sha256'];pins[DATA[stem]]=raw
        for suffix in ('','_sha256','_bytes'):record['result_'+stem+suffix]=DATA[stem+suffix]
    record.update(status='SAVED_RESULT_RECORD_'+STAGE+'_NO_RETRY',independent_result_verdict=STAGE,result_verdict_scope='FAITHFUL_SAVED_SELECTED_OBSERVATION_ONLY_NOT_READINESS_OR_NEW_EXECUTION',result_review_execution_status='COMPLETED_EXISTING08_ERROR_NULL_IDLE')
record.update(result_review_observed_turn=DATA['observed_turn'],result_review_latest_cursor=DATA['latest_cursor'],result_review_dispatch_clock_utc=DATA['dispatch_clock_utc'])
values=dict(status='READY' if STAGE=='DELIVERED' else 'IN_PROGRESS' if STAGE=='STARTED' else 'DONE',delivery_status=record['result_review_delivery_status'],execution_status=record['result_review_execution_status'],observed_turn=DATA['observed_turn'],latest_cursor=DATA['latest_cursor'],dispatch_clock_observed_utc=DATA['dispatch_clock_utc'])
if STAGE in ('ACCEPTED','CHANGES_REQUESTED'):
    values.update(review_result=STAGE,required_findings=DATA.get('required_findings',[]))
    for stem in ('report','handoff'):
        for suffix in ('','_sha256','_bytes'):values[stem+suffix]=DATA[stem+suffix]
outputs=[];newdocs=[]
for index,(rel,raw,doc) in enumerate(zip(FILES,raws,docs)):
    text=raw.decode('utf-8-sig').replace('\r\n','\n')
    text,n=re.subn(r'^'+KEY+r':[^\n]*\n',lambda _:KEY+': '+json.dumps(record,separators=(',',':'))+'\n',text,flags=re.M);assert n==1
    if index==0:text,n=re.subn(r'^current_milestone:.*$', 'current_milestone: USER_CLASS_RESULT_'+STAGE,text,flags=re.M);assert n==1
    if index==1:
        m=re.search(r'^- id: REVIEW-HYPERV-READINESS-001\n.*?(?=^- id: )',text,re.M|re.S);assert m;block=m.group(0)
        for k,v in values.items():
            line='  '+k+': '+json.dumps(v,separators=(',',':'))+'\n';block,n=re.subn(r'^  '+re.escape(k)+r':[^\n]*\n',lambda _:line,block,flags=re.M);assert n==1
        text=text[:m.start()]+block+text[m.end():]
    out=text.encode('utf-8');new=parse(out);assert set(new)==set(doc)
    allowed={KEY,'current_milestone'} if index==0 else {KEY,'tasks'} if index==1 else {KEY}
    for k in doc:
        if k not in allowed:assert new[k]==doc[k],k
    assert new[KEY]['historical_user_class_plan_r2_record_snapshot_20261005']==doc[KEY]['historical_user_class_plan_r2_record_snapshot_20261005']
    if index==1:
        assert len(new['tasks'])==66 and [t['id'] for t in new['tasks']]==[t['id'] for t in doc['tasks']]
        for ot,nt in zip(doc['tasks'],new['tasks']):
            if ot['id']!=TASK:assert ot==nt,ot['id']
            else:assert nt==dict(ot,**values) and nt['depends_on']==ot['depends_on']
    outputs.append(out);newdocs.append(new)
assert newdocs[0][KEY]==newdocs[1][KEY]==newdocs[2][KEY]
phases={p['phase']:p for p in newdocs[2]['phases']};assert [phases[n]['status'] for n in (1,2,3)]==['ACCEPTED','ACCEPTED','IN_PROGRESS']
criteria=phases[3]['criteria']+newdocs[2]['desktop_transition']['criteria'];assert len(criteria)==12 and all(c['status']=='NOT_RUN' for c in criteria)
tasks={t['id']:t for t in newdocs[1]['tasks']};assert tasks['PROOF-DESKTOP-EXPORT-001']['status']=='BLOCKED' and tasks['HYPERV-READINESS-001']['status']=='DONE'
assert 'NO_GO' in newdocs[2]['desktop_q0_spec_review_gate_20261003']['owner_result']
for rel,raw in pins.items():assert read(rel)==raw,'Saved pin changed'
for rel,raw in zip(FILES,raws):assert read(rel,2097152)==raw,'Concurrent state edit'
for rel,raw,out in zip(FILES,raws,outputs):assert read(rel,2097152)==raw;(ROOT/rel).write_bytes(out)
for rel,out in zip(FILES,outputs):assert read(rel,2097152)==out
print(json.dumps(dict(result='PASS_SAVED_RESULT_REVIEW_METADATA_AND_HISTORY_READBACK',stage=STAGE,record_status=record['status'],result_verdict=record['independent_result_verdict'],review_delivery=record['result_review_delivery_status'],review_execution=record['result_review_execution_status'],execution_admission=record['execution_admission'],task_ids=66,phases=['ACCEPTED','ACCEPTED','IN_PROGRESS'],ac_not_run=12,full_q0='NO_GO',proof='BLOCKED',new_queries='NOT_RUN_BY_PM',runtime_tests='NOT_RUN_BY_PM',commit_push='NOT_RUN'),indent=2))
