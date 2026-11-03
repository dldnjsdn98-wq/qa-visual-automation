"""PM-only exact saved-data review dispatch metadata; no messages/native calls."""
import json,re,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
stage=sys.argv[1];assert stage in ('PREPARED','DELIVERED','STARTED')
extras=json.loads(sys.argv[2]) if len(sys.argv)>2 else {}
sys.path.insert(0,str(ROOT/'.venv/Lib/site-packages'))
import yaml
MANIFEST='.orchestration/reports/PM-hyperv-native-result-review-inputs-20261005-01.json'
ACTIVATION='.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-native-result-20261005-01.md'
KEY='hyperv_native_evidence_review_20261005'
values=dict(input_manifest=MANIFEST,input_manifest_sha256='071def92f12024caa62945becaef07676bdc36ead1ab8dc476096c6300d6564a',input_manifest_bytes=4765,input_count=20,input_bytes=271906,activation=ACTIVATION,activation_sha256='80ccce0a4e0b1e3227c8206fce847533cdfbb65e5a3bdb75bf071a193f36e095',activation_bytes=5684)
if stage in ('DELIVERED','STARTED'):values.update(delivery_status='DELIVERED_EXISTING08_MATCHING_THREAD_ID_ISERROR_FALSE')
if stage=='STARTED':values.update(status='IN_PROGRESS',execution_status='STARTED_EXISTING08_SAVED_NATIVE_RESULT_REVIEW')
assert set(extras)<=set(('observed_turn','latest_cursor','dispatch_clock_observed_utc'))
values.update(extras)
outputs=[]
for rel in ('.orchestration/TASKS.yaml','.orchestration/PROJECT_STATE.yaml','.orchestration/ACCEPTANCE.yaml'):
    path=ROOT/rel;raw=path.read_bytes();assert len(raw)<=2097152
    text=raw.decode('utf-8-sig').replace('\r\n','\n');doc=yaml.safe_load(text)
    record=dict(doc[KEY]);assert record['result'] is None and record['executable'] is None
    if stage=='PREPARED':assert record['delivery_status']=='NOT_DISPATCHED'
    if stage=='STARTED':assert record['delivery_status'].startswith('DELIVERED')
    record.update(values)
    text,n=re.subn(r'^'+KEY+r':[^\n]*$',lambda _:KEY+': '+json.dumps(record,separators=(',',':')),text,flags=re.M);assert n==1
    if rel.endswith('TASKS.yaml'):
        pattern=r'^- id: REVIEW-HYPERV-READINESS-001\n.*?(?=^- id: )'
        found=re.search(pattern,text,re.M|re.S);assert found
        block=found.group(0);mapped=dict(values)
        mapped['activation_handoff']=mapped.pop('activation');mapped['activation_handoff_sha256']=mapped.pop('activation_sha256');mapped['activation_handoff_bytes']=mapped.pop('activation_bytes')
        mapped['current_input_manifest']=mapped.pop('input_manifest');mapped['current_input_manifest_sha256']=mapped.pop('input_manifest_sha256');mapped['current_input_manifest_bytes']=mapped.pop('input_manifest_bytes')
        for key,value in mapped.items():
            row='  '+key+': '+json.dumps(value)+'\n';block,n=re.subn(r'^  '+re.escape(key)+r':[^\n]*\n',lambda _:row,block,flags=re.M);assert n<=1
            if n==0:block=block.rstrip()+'\n'+row+'\n'
        text=text[:found.start()]+block+text[found.end():]
    if stage=='STARTED':
        text=text.replace('NATIVE_TERMINAL_ERROR_INTAKE_PASS_INDEPENDENT_SAVED_RESULT_REVIEW_READY','NATIVE_TERMINAL_ERROR_INDEPENDENT_SAVED_RESULT_REVIEW_IN_PROGRESS')
        if rel.endswith('PROJECT_STATE.yaml'):text=re.sub(r'^current_milestone:.*$', 'current_milestone: NATIVE_TERMINAL_ERROR_PERMISSIONDENIED_CONSUMED_INDEPENDENT_RESULT_REVIEW_IN_PROGRESS',text,flags=re.M)
    new=yaml.safe_load(text);assert new['hyperv_r5_implementation_review_20261005']==doc['hyperv_r5_implementation_review_20261005']
    outputs.append((path,raw,text.encode('utf-8')))
for path,raw,updated in outputs:
    assert path.read_bytes()==raw,'concurrent edit detected';path.write_bytes(updated)
print(json.dumps({'stage':stage,'native_queries':'NOT_RUN','delivery_not_completion':True}))
