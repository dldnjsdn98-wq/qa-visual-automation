"""Saved-data delivery and observed start; no owner source execution."""
import json,os,pathlib
DIR=pathlib.Path('C:/Dev/qa-visual-automation/.orchestration/reports/PM-q0-management-preparation-20261005-01')
p=DIR/'record.json';raw=p.read_bytes();r=json.loads(raw)
t=r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']
assert t['revision']=='management-implementation-20261006-02' and t['status']=='READY' and t['delivery']=='NOT_YET_SENT'
with (DIR/'record-before-corrections-start-20261006-02.json').open('xb') as f:f.write(raw)
t['status']='IN_PROGRESS'
t['delivery']='OneexactNEWactivation sent to existing03 matchingtargetthreadId/isErrorfalse; modelgpt-6.1-sol/high requested actualunverified'
t['execution']='Observedturn01a11144-7753-7ea2-9f3b-1ea1f09f7fd0 inProgress/errornull/activecursor2; notcompletion'
r['current_stage']='FINITE_STATIC_SOURCE_CORRECTIONS_IN_PROGRESS'
r['project_state_updates']['current_milestone']='Q0_MANAGEMENT_STATIC_SOURCE_CORRECTIONS_IN_PROGRESS_BEHAVIOR_NOT_RUN'
data=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')
temp=DIR/'record-corrections-start-20261006-02.tmp'
with temp.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
assert p.read_bytes()==raw;os.replace(temp,p)
print(json.dumps({'status':'PASS','scope':'SAVED_DATA_DELIVERY_AND_START_SEPARATE','03':'IN_PROGRESS','08_R2':'BLOCKED_PENDING_NEW03','behavior':'NOT_RUN'},separators=(',',':')))
