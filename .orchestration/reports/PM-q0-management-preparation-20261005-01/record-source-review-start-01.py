"""Saved-data source-review delivery and observed start; no execution promotion."""
import json,os,pathlib,runpy
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
read=runpy.run_path(str(D/'update_state.py'))['read'];p=D/'record.json';raw=read(p);r=json.loads(raw)
with (D/'record-before-source-review-start-01.json').open('xb') as f:f.write(raw)
r['status']='INDEPENDENT_STATIC_SOURCE_REVIEW_IN_PROGRESS_BEHAVIOR_NOT_RUN';r['current_stage']='INDEPENDENT_STATIC_SOURCE_REVIEW_IN_PROGRESS'
v=r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001'];v.update(status='IN_PROGRESS',delivery='Matchingexisting리뷰threadId/isErrorfalse; staticreviewpromptdelivered',execution='Observedturn01a10c98-726e-78b1-814c-781919c13661 inProgress/errornull/activecursor63; ownerconfirmssource/userguideconditionalscope')
r['project_state_updates']['current_milestone']='Q0_MANAGEMENT_STATIC_SOURCE_REVIEW_IN_PROGRESS_BEHAVIOR_NOT_RUN'
r['pm_checks']['scoped_diff_check']='c0f9a3exit0; LF-to-CRLFwarningsonly/nowhitespacediagnostics aftersourceintakeupdate'
r['coordination_notice']='Existing지시 matchingthreadId/isErrorfalse; exactfinalsourceintake/human-evidenceboundary/actual08startnotice; low/sol-lowrequestedactualunverified; no usercommand/reply/newwork/03duplicateresumerequested'
new=json.dumps(r,ensure_ascii=False,separators=(',',':')).encode()+b'\n';assert read(p)==raw
tmp=D/'record.source-review-start-01.tmp'
with tmp.open('xb') as f:f.write(new);f.flush();os.fsync(f.fileno())
os.replace(tmp,p);assert read(p)==new
print('STATIC_SOURCE_REVIEW_DELIVERY_AND_START_RECORDED; shared updater required')
