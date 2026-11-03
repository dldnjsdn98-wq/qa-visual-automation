"""PM saved-data bookkeeping only; preserve current and historical gates."""
import copy, hashlib, json, os, pathlib
ROOT = pathlib.Path('C:/Dev/qa-visual-automation')
DIR = ROOT / '.orchestration/reports/PM-q0-management-preparation-20261005-01'
path = DIR / 'record.json'
raw = path.read_bytes()
record = json.loads(raw)
assert record['current_stage'] == 'INDEPENDENT_STATIC_SOURCE_REVIEW_IN_PROGRESS'
assert record['current_implementation_gate']['status'] == 'CLOSED_BEHAVIOR_NOT_RUN'
review = record['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
assert review['status'] == 'IN_PROGRESS' and review['review_result'] is None
snapshot = DIR / 'record-before-plan-resume-20261006-01.json'
with snapshot.open('xb') as f:
    f.write(raw)
review['prior_execution_before_resume_20261006'] = copy.deepcopy({k:review[k] for k in ('delivery','execution','support_status')})
review['delivery'] = 'Remaining finite source disposition/pair resume to existing idle08; matchingthreadId/isErrorfalse observed; original activation unchanged'
review['execution'] = 'Observed newturn01a10cb2-82ee-7b91-a79e-55265d2c1e82 inProgress/errornull/activecursor69; owner confirms reuse completed support/no execution'
review['support_status'] = 'Prior independent A/B completed+close observed; C result/close pending parent reconciliation; do not duplicate completed slices'
review['unrelated_diagnostic'] = {'turn':'01a10c98-726e-78b1-814c-781919c13661','state':'COMPLETED_OTHER_HUMAN_DIRECTED_DIAGNOSTIC_SOURCE_REVIEW_UNFINISHED','scope':'2026-09-25 historical never/user MCP approval diagnostic; not current source review or current Auto-review denial'}
review['resume_pin_check'] = '7bddd7/exit0/PASS; original9984byte manifest hash and all53pins unchanged; saved-data-only'
record['product_priority_20261006'] = {
    'parent_task':'CR-DESKTOP-001',
    'human_message':'01a10ca7-20f9-75d3-9ad3-5df50780f9ee',
    'instruction':'페이즈3 완료되면 ocr 포함 초기형 만들고 그 뒤로 다음거 구현해서 추가하는 방식으로 진행해줘',
    'order':['Phase3 actual ACCEPTED','OCR Windows initial program scoped acceptance','Phase4','Phase5','Phase6','Phase7'],
    'plan':'docs/phases/ocr-desktop-first-cut.md',
    'handoff':'.orchestration/handoffs/PM-ocr-desktop-first-cut-priority-20261006-01.md',
    'activation':'NONE_PLANNING_ONLY_NO_NEW_IDS_OR_CHATS',
    'retained':'66IDs/Phase1+2ACCEPTED/Phase3IN_PROGRESS/12ACNOT_RUN/current08review/fullQ0NO_GO/PROOFBLOCKED/consumedgrants',
    'updater_delta':'Exactfuture02NEWrevision/08independentreview/PMadoption needed before conflicting acceptedr3firstcut assumptions change; full8desktopAC retained',
    'role_prompt_resolution':'Actual05_ocr_verification.md and06_screenshot_agent.md exist;07 AUTO/RECORD/GRAPH and09 INTEGRATION confirmed; support originals preserved',
    'support':[{'id':i,'status':'COMPLETED_CLOSED','requested_model':'gpt-6.1-sol','requested_reasoning_effort':'medium','actual_model':'unverified','report':'.orchestration/reports/PM-ocr-first-cut-plan-20261006-01/'+name} for i,name in [('01a10caa-4f22-7123-a039-5eb2dd66cc33','support-feature-map.md'),('01a10caa-4fe0-7733-b3eb-945a85164145','support-gate-map.md'),('01a10cae-14f5-7db0-ba93-68a5e9ed975c','support-reference-map.md')]],
    'references':{'lingualens':'c23cb317c7ad3102a83d9217835b3ab2ae668eab','relay':'2d512f1ce144b25f426e81461c398808cc7f0481','connector_reads':6,'license':'UNKNOWN_CODE_REUSE_BLOCKED','manifest_chronology':'UNVERIFIED_DEFAULT_BRANCH','adoption':'UX_AND_PHASE4_5_CANDIDATES_ONLY_NO_POLICY_REPLACEMENT'},
    'tests':'PRODUCT_BEHAVIOR_NOT_RUN_PLANNING_ONLY',
    'git':'Currentcommitpushfalse; conditionalPhase3actualACCEPTED1cycle authority preserved/unmet/cycles0'
}
record['pm_checks']['source_resume_pin_check']='7bddd7/exit0/PASS all53frozenpins/UTF8/size/no-link; no source execution'
data = (json.dumps(record, ensure_ascii=False, separators=(',',':'))+'\n').encode('utf-8')
temp = DIR / 'record-plan-resume-20261006-01.tmp'
with temp.open('xb') as f:
    f.write(data); f.flush(); os.fsync(f.fileno())
assert path.read_bytes()==raw
os.replace(temp,path)
print(json.dumps({'status':'PASS','scope':'SAVED_DATA_PLAN_AND_REVIEW_RESUME','record_sha256':hashlib.sha256(data).hexdigest(),'no_task_or_gate_promotion':True}))
