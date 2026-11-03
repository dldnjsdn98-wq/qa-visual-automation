"""PM saved-state wording reconciliation after independent bookkeeping support."""
import copy,json,pathlib
D=pathlib.Path('C:/Dev/qa-visual-automation/.orchestration/reports/PM-q0-management-preparation-20261005-01')
p=D/'record.json';before=p.read_bytes();r=json.loads(before)
assert r['current_stage']=='RESIDUAL003_INDEPENDENT_SOURCE_REVIEW_IN_PROGRESS'
with (D/'record-before-residual003-bookkeeping-reconciliation-20261006-03.json').open('xb') as f:f.write(before)
r['history']['residual003_pre_reconciliation_observations']={'pm_actualwork':r['pm_checks']['residual003_actualwork'],'pm_support':copy.deepcopy(r.get('pm_support')),'prior_closed_owner_source_status':{f['id']:f['owner_source_status'] for f in r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['findings'] if f['status']=='CLOSED_SOURCE_ONLY'}}
r['pm_checks']['residual003_actualwork']='Historical pre-intake observation only; superseded by Backend R3 completed/errornull/idlecursor21 and PM738cf1 source publication intake; READY_FOR_REVIEW; behavior NOT_RUN'
t=r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
for f in t['findings']:
    if f['status']=='CLOSED_SOURCE_ONLY':f['owner_source_status']='R2_OWNER_ADDRESSED_INDEPENDENT08_CLOSED_SOURCE_ONLY'
t['execution']='Turn01a1119a-cea7-73d2-9e4e-ce90b4cfa9f9 inProgress/errornull; PM observed scope commentary and completed named text/hash intake/source-search markers, actual source review underway; no final verdict/adoption'
t['support_status']='One independent oracle/metadata support spawn confirmed exec-a509c3ae-aa42-40f5-812d-3fd8fa8e318b, agent01a1119d-9910-7411-8eff-d3d344e1778d, gpt-6.1-sol/medium requested actualunverified; result/close pending; parent owns helper/consumers without duplicate slice'
t['independent_support']={'id':'01a1119d-9910-7411-8eff-d3d344e1778d','status':'SPAWN_CONFIRMED_RESULT_PENDING','scope':'Finite residual003 authored oracles/current59 metadata; read-only','difficulty':'medium','requested_model':'gpt-6.1-sol','requested_reasoning_effort':'medium','actual_model':'unverified','spawn_tool_call':'exec-a509c3ae-aa42-40f5-812d-3fd8fa8e318b'}
r['next_source_review']['execution']=t['execution']
r['pm_support']={'id':'01a1119c-69f5-75b1-9710-6bf2680648eb','nickname':'Boyle','status':'COMPLETED_AND_CLOSED','close_previous_status':'completed','scope':'Immutable PM current-state/report wording audit only, no source review','difficulty':'low','reason':'Finite descriptive metadata comparison; no algorithm/contract decisions','requested_model':'gpt-6.1-sol','requested_reasoning_effort':'low','actual_model':'unverified','input_snapshot_sha256':'8cb183b16f67bac5b915e73bf207c15825305622e42dd69aa4ef6b8b81d0fe40','corrections_adopted':['Historical label for superseded Backend progress field','Current nine source-closed owner status labels; history preserved'],'behavior':'NOT_RUN','writes':0}
r['pm_checks']['residual003_dispatch_state']={'receipt':'e1eb93','exit':0,'task_count':66,'records_equal':True,'old_accepted_evidence_preserved':True}
r['pm_checks']['residual003_pm_artifact_format']={'receipt':'ca589d','exit':0,'files':6,'strict_utf8_nonreparse_sequential_format_cap':'PASS'}
r['pm_checks']['residual003_shared_diff_check']={'receipt':'c895ee','exit':0,'result':'PASS scoped whitespace; LF-to-CRLF warnings only','product_tests':'NOT_RUN'}
out=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert len(out)<=1048576 and p.read_bytes()==before
p.write_bytes(out)
print(json.dumps({'status':'PASS','bookkeeping_corrections':2,'support':'Boyle_completed_closed','review_support':'ONE_SPAWN_CONFIRMED_RESULT_PENDING','review':'IN_PROGRESS_ACTUAL_NAMED_WORK_OBSERVED','behavior':'NOT_RUN','history_preserved':True},separators=(',',':')))
