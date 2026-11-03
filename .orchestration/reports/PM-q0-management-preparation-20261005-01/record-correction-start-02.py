"""Record observed start; saved data only."""
import json,os,pathlib,runpy
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
read=runpy.run_path(str(D/'update_state.py'))['read'];p=D/'record.json';raw=read(p);r=json.loads(raw)
with (D/'record-before-correction-start-02.json').open('xb') as f:f.write(raw)
r['status']='MANAGEMENT_AMENDMENT_CORRECTION_IN_PROGRESS';r['current_stage']='ARCHITECT_CORRECTION_IN_PROGRESS'
a=r['tasks']['ARCH-DESKTOP-Q0-SPEC-001'];a.update(status='IN_PROGRESS',execution='Observed turn01a10c3a-6d6a-7952-8919-16e3a20af23a inProgress/errornull/active cursor8; owner commentary confirms scopedr2correction',delivery='Matchingexisting02threadId/isErrorfalse; correctionprompt delivered; observedstart separately recorded')
r['project_state_updates']['current_milestone']='Q0_MANAGEMENT_AMENDMENT_CORRECTION_IN_PROGRESS'
blocked=r['project_state_updates']['blocked_tasks']
if 'REVIEW-DESKTOP-Q0-SPEC-001' not in blocked:blocked.append('REVIEW-DESKTOP-Q0-SPEC-001')
r['coordination_notice']='Existing지시 matchingthreadId/isErrorfalse; finalr1verdict and actualr2start notice delivered; low/sol-lowrequested actualunverified; no reply/newwork requested'
r['pm_checks']={'review_intake':'3f7038exit0PASS exactpair/17pins/UTF8/no-link/readconsistency','shared_preservation':'809774,aab8ba exit0PASS;66IDs/pastacceptances/records_equal','scoped_diff_check':'91dd55exit0;LF-to-CRLFwarnings only; no whitespace diagnostics','runtime_tests':0,'real_queries':0,'all20contract_designs':'NOT_RUN'}
new=json.dumps(r,ensure_ascii=False,separators=(',',':')).encode()+b'\n';assert read(p)==raw
tmp=D/'record.correction-start.tmp'
with tmp.open('xb') as f:f.write(new);f.flush();os.fsync(f.fileno())
os.replace(tmp,p);assert read(p)==new
print('OBSERVED_R2_START_RECORDED; shared updater required')
