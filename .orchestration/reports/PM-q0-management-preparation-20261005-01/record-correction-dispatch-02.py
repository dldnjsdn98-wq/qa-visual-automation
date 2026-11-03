"""Saved-data distinction between completed r1 review and unstarted r2 review."""
import copy,json,os,pathlib,runpy
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
read=runpy.run_path(str(D/'update_state.py'))['read'];p=D/'record.json';raw=read(p);r=json.loads(raw)
with (D/'record-before-correction-dispatch-02.json').open('xb') as f:f.write(raw)
v=r['tasks']['REVIEW-DESKTOP-Q0-SPEC-001'];a=r['tasks']['ARCH-DESKTOP-Q0-SPEC-001']
r['history']={'management_r1':{'revision':'management-admission-20261005-01','architect':copy.deepcopy(a['prior_management_revision_01']),'reviewer':copy.deepcopy(v),'pm_adoption':'3f7038exit0 namedpair/all17pins PASS; CHANGES_REQUESTED adopted;4requiredOPEN;C01nonblocking'}}
v.update(status='BLOCKED',revision=r['revision'],review_result=None,current_review_revision=None,pending_review_revision=r['revision'],last_completed_review_revision='management-admission-20261005-01',last_completed_review_result='CHANGES_REQUESTED',dependency='Exact r2 Architect READY_FOR_REVIEW + PM intake + separate08activation',delivery='NOT_DISPATCHED_R2; r1 retained in history',execution='NOT_STARTED_R2',publication=None,pm_intake='R2_NOT_SUBMITTED; r1 exact adoption in history',support_status='R2_NOT_STARTED; r1 closed support retained in history')
a.update(delivery='Matchingexisting02threadId/isErrorfalse;correctionprompt delivered; execution not yet observed',corrects_revision='management-admission-20261005-01',required_findings=['R08-Q0-MGMT-001','R08-Q0-MGMT-002','R08-Q0-MGMT-003','R08-Q0-MGMT-004'])
r['current_revision']=r['revision'];r['current_stage']='ARCHITECT_CORRECTION_DELIVERED'
r['current_acceptance_gate']={'revision':r['revision'],'status':'CLOSED','required':'Exact independent08 ACCEPTED + PM adoption','execution_authorized':False,'pure_backend_preparation_authorized_after_gate':True}
r['historical_fields_policy']='Baseline row accepted_scope/output_report/execution/model fields and oldAcceptance gates are preserved historical evidence only. Current named task revision and this exact current acceptance gate govern activation.'
r['pm_support'].update(status='COMPLETED_CLOSED',result='Read-only audit found r1/history/currentgate distinction needed; adopted snapshot/history/per-taskrevision/currentgate/exact4IDs; no runtime/tests/writes bysupport')
new=json.dumps(r,ensure_ascii=False,separators=(',',':')).encode()+b'\n';assert read(p)==raw
tmp=D/'record.correction-dispatch.tmp'
with tmp.open('xb') as f:f.write(new);f.flush();os.fsync(f.fileno())
os.replace(tmp,p);assert read(p)==new
print('CORRECTION_DELIVERY_AND_HISTORY_RECORDED; shared updater required')
