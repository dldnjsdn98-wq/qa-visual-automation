"""Saved-data r2 intake and independent-review readiness."""
import json,os,pathlib,runpy
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
read=runpy.run_path(str(D/'update_state.py'))['read'];p=D/'record.json';raw=read(p);r=json.loads(raw)
with (D/'record-before-r2-review-ready.json').open('xb') as f:f.write(raw)
r['status']='MANAGEMENT_AMENDMENT_R2_READY_FOR_INDEPENDENT_REVIEW';r['current_stage']='R2_REVIEW_READY'
a=r['tasks']['ARCH-DESKTOP-Q0-SPEC-001'];a.update(status='READY_FOR_REVIEW',execution='Turn01a10c3a-6d6a-7952-8919-16e3a20af23a completed/errornull/idle cursor21; owner r2 complete',support_status='OwnerJason001-003 andHubble004C01 high/sol-highrequestedactualunverified completedclosed; no independentapproval',implementation_progress='FourexclusiveNEWr2documents submitted; required001-004 owner-addressed pending08',pm_intake='1d63b2exit0PASS25pins/99648NEWbytes/strictUTF8/no-link/consistentread; wholeownerpair4ca737exit0read; no normativeacceptance',test_status='All20+r2examplesNOT_RUN;actualtests0;realqueries0',publication={'amendment':'docs/architecture/q0-management-admission-amendment-r2.md','amendment_sha256':'7573fb3110d3a9b9cd1d596cf25cd65a191e19b24bd9a96d36a85a6085b157dc','amendment_bytes':75680,'input_pins':'.orchestration/reports/ARCH-DESKTOP-Q0-SPEC-001-02-management-20261005-02/input-pins.md','input_pins_sha256':'531c8df2cbe77cc8e8bec137fb922e9f2cff45fe0b2a756470b9e6bca633f0f1','input_pins_bytes':4903,'report':'.orchestration/reports/ARCH-DESKTOP-Q0-SPEC-001-02-management-20261005-02.md','report_sha256':'88fbb9fbd3f378a242730d1f8a909c3280e6c8e0a0544e25eda2b8dfd350aa50','report_bytes':11757,'handoff':'.orchestration/handoffs/ARCH-DESKTOP-Q0-SPEC-001-02-management-20261005-02.md','handoff_sha256':'b7a5a86b0ef8874bd55e58183a99055b832a6a7a73ea41ecd44dc59b49a90c68','handoff_bytes':7308,'total_new_bytes':99648})
v=r['tasks']['REVIEW-DESKTOP-Q0-SPEC-001'];v.update(status='READY',dependency='Satisfiedexactr2RFR/PMpins and existing08idlecursor58; PMactivationprepared',scope='OwnNEWr2report/handoff;exact25namedinputs;finite001-004andaffectedregression/optionalC01; no runtime',activation='.orchestration/handoffs/REVIEW-DESKTOP-Q0-SPEC-001-management-r2-20261005-02.md',delivery='NOT_DISPATCHED_R2',execution='NOT_STARTED_R2',current_review_revision=r['revision'],pending_review_revision=None,pm_intake='r2authorpackage1d63b2PASS; reviewerpairnotpublished',support_status='R2_NOT_STARTED; twoindependentdisjointquestionsauthorized')
r['history']['review_inputs_r1']=r['review_inputs']
r['review_inputs']={'manifest':'.orchestration/reports/PM-q0-management-preparation-20261005-01/review-inputs-02.json','sha256':'dc77ee45d9ebee083b3807215803e79c70718b9062ad0bf6c570aa8610a712e2','files':25,'input_bytes':349735,'manifest_bytes':4478,'total_bytes':354213,'scope':'STATIC_R2_REVIEW_NOT_RUNTIME_ENVELOPE'}
r['next']='Existing08narrowr2review -> PMexactpairadoption -> onlycontractACCEPTED permits03purepackage/fake ->08code/fakereview; actualqueryNO_GO'
r['project_state_updates']['current_milestone']='Q0_MANAGEMENT_AMENDMENT_R2_REVIEW_READY'
r['project_state_updates']['blocked_tasks']=[x for x in r['project_state_updates']['blocked_tasks'] if x!='REVIEW-DESKTOP-Q0-SPEC-001']
r['pm_checks']['r2author_intake']='1d63b2exit0PASS25exactpins/strictUTF8/regular/no-link/readconsistency354213packetbytes'
r['pm_report']='.orchestration/reports/PM-q0-management-r2-review-dispatch-20261005-02.md'
new=json.dumps(r,ensure_ascii=False,separators=(',',':')).encode()+b'\n';assert read(p)==raw
tmp=D/'record.r2-review-ready.tmp'
with tmp.open('xb') as f:f.write(new);f.flush();os.fsync(f.fileno())
os.replace(tmp,p);assert read(p)==new
print('R2_REVIEW_READY_RECORDED; shared updater required')
