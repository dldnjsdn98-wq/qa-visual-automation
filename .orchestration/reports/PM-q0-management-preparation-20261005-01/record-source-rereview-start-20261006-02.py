"""Saved-data single delivery and observed independent rereview start."""
import json,os,pathlib
DIR=pathlib.Path('C:/Dev/qa-visual-automation/.orchestration/reports/PM-q0-management-preparation-20261005-01')
p=DIR/'record.json';raw=p.read_bytes();r=json.loads(raw);t=r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
assert t['revision']=='management-implementation-20261006-02' and t['status']=='READY' and t['delivery']=='NOT_YET_SENT'
assert r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']['status']=='READY_FOR_REVIEW'
with (DIR/'record-before-source-rereview-start-20261006-02.json').open('xb') as f:f.write(raw)
t['status']='IN_PROGRESS'
t['delivery']='OneexactfiniteR2sourceactivation to existing리뷰01a06d9e-1f60-74e0-b8f2-c5af626c0f32 matchingtargetthreadId/isErrorfalse; modelsol/highrequested actualunverified'
t['execution']='Observedturn01a11166-920a-7ba3-813b-857ec635943d inProgress/errornull/activecursor2; finalverdictnotreceived'
r['next_source_review'].update(status='IN_PROGRESS',delivery='ONE_MATCHING_TARGET_DELIVERY_SUCCESS_START_SEPARATELY_OBSERVED')
r['current_stage']='FINITE_INDEPENDENT_STATIC_SOURCE_REREVIEW_IN_PROGRESS'
r['project_state_updates']['current_milestone']='Q0_MANAGEMENT_INDEPENDENT_SOURCE_REREVIEW_IN_PROGRESS_BEHAVIOR_NOT_RUN'
data=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');temp=DIR/'record-source-rereview-start-20261006-02.tmp'
with temp.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
assert p.read_bytes()==raw;os.replace(temp,p)
print(json.dumps({'status':'PASS','scope':'SAVED_REREVIEW_DELIVERY_AND_START','03':'READY_FOR_REVIEW','08':'IN_PROGRESS','findings':'10STILL_OPEN','behavior':'NOT_RUN'},separators=(',',':')))
