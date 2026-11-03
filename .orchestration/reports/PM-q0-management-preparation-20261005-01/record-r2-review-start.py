"""Record observed independent r2 review start; saved data only."""
import json,os,pathlib,runpy
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
read=runpy.run_path(str(D/'update_state.py'))['read'];p=D/'record.json';raw=read(p);r=json.loads(raw)
with (D/'record-before-r2-review-start.json').open('xb') as f:f.write(raw)
r['status']='MANAGEMENT_AMENDMENT_R2_INDEPENDENT_REVIEW_IN_PROGRESS';r['current_stage']='R2_INDEPENDENT_REVIEW_IN_PROGRESS'
v=r['tasks']['REVIEW-DESKTOP-Q0-SPEC-001'];v.update(status='IN_PROGRESS',execution='Observed turn01a10c5d-ab88-78e1-997e-71d40fb54718 inProgress/errornull/active cursor59; owner confirms finite re-review scope',delivery='Matchingexisting리뷰threadId/isErrorfalse; r2prompt delivered; actualstart independentlyobserved')
r['project_state_updates']['current_milestone']='Q0_MANAGEMENT_AMENDMENT_R2_INDEPENDENT_REVIEW_IN_PROGRESS'
r['pm_checks']['scoped_diff_check']='5fd13aexit0; LF-to-CRLFwarnings only; nowhitespacediagnostics aftercurrentr2stateupdate'
for tid in ('PREP-DESKTOP-ISOLATION-CAPABILITY-001','REVIEW-DESKTOP-ISOLATION-PREPARATION-001'):
 r['tasks'][tid]['pending_dependency_contract_revision']=r['revision']
r['next']='Current08r2review -> PMfinalpair/pins/intake/adoption -> onlyexactcontractACCEPTED permits03freshpurepackage/fake ->08code/fakereview; CHANGES_REQUESTED requiresfinite02correction; actualqueryNO_GO'
new=json.dumps(r,ensure_ascii=False,separators=(',',':')).encode()+b'\n';assert read(p)==raw
tmp=D/'record.r2-review-start.tmp'
with tmp.open('xb') as f:f.write(new);f.flush();os.fsync(f.fileno())
os.replace(tmp,p);assert read(p)==new
print('OBSERVED_R2_REVIEW_START_RECORDED; shared updater required')
