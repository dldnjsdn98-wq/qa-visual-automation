"""Saved-data bounded planning context inspection; no task/source execution."""
import json,pathlib,runpy,sys
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
read=runpy.run_path(str(D/'update_state.py'))['read'];sys.path.insert(0,str(ROOT/'.venv/Lib/site-packages'));import yaml
project=yaml.safe_load(read(ROOT/'.orchestration/PROJECT_STATE.yaml').decode('utf-8-sig'))
tasks=yaml.safe_load(read(ROOT/'.orchestration/TASKS.yaml').decode('utf-8-sig'))
acceptance=yaml.safe_load(read(ROOT/'.orchestration/ACCEPTANCE.yaml').decode('utf-8-sig'))
fields=('id','phase','owner','status','goal','depends_on','entry_condition','completion_condition','review_result','activation_handoff','completion_evidence')
selected=[{k:r[k] for k in fields if k in r} for r in tasks['tasks'] if r.get('phase') in (4,5,6,7) or r['id'] in ('CR-DESKTOP-001','ARCH-DESKTOP-CONTRACT-001','REVIEW-DESKTOP-CONTRACT-001','PROOF-DESKTOP-EXPORT-001','REVIEW-DESKTOP-EXPORT-001','BACKEND-OCR-001','OCR-001','FRONTEND-OCR-VERIFY-001','REVIEW-OCR-001')]
print(json.dumps({'phase':project['current_phase'],'milestone':project['current_milestone'],'conditional_git':tasks.get('phase3_conditional_git_authority_20261005'),'acceptance_phases':acceptance['phases'],'desktop_transition':acceptance.get('desktop_transition'),'selected_tasks':selected},ensure_ascii=False,separators=(',',':')))
