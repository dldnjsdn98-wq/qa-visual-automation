"""Record observed named-input review work after direct resume confirmation."""
import json,os,pathlib
DIR=pathlib.Path('C:/Dev/qa-visual-automation/.orchestration/reports/PM-q0-management-preparation-20261005-01')
p=DIR/'record.json';raw=p.read_bytes();r=json.loads(raw);t=r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
assert t['status']=='IN_PROGRESS' and t['revision']=='management-implementation-20261006-02' and 'initial_dispatch_observation_corrected' in t
with (DIR/'record-before-rereview-work-start-20261006-02.json').open('xb') as f:f.write(raw)
t['execution']='Observednewturn01a1116a-262b-7023-ab86-28274d94980d inProgress/errornull/activecursor7; reviewer firsthanddirectUSERresumeconfirmed/namedfrozeninputreads and completedcommandmarker exec-1cde9735-107b-405f-a592-f969caf27bcd; actualreviewpreparation underway notfinalverdict'
t['resume_confirmation_result']='Reviewer independentlydirectread human再開quote; previouspausehistorical; no newuserquestion/currentpermissiondenial'
t['support_status']='Reviewerplans3disjointindependentslices schema/control/oracles; actualspawn/completionnotyetPMobserved'
r['current_stage']='FINITE_INDEPENDENT_STATIC_SOURCE_REREVIEW_IN_PROGRESS'
r['project_state_updates']['current_milestone']='Q0_MANAGEMENT_INDEPENDENT_SOURCE_REREVIEW_IN_PROGRESS_BEHAVIOR_NOT_RUN'
r['pm_checks']['rereview_actual_work_observation']='Cursor7 firsthandhumanresumeconfirmed/namedinputreviewreads/commandcompleted; initialack-onlyturnhistorycorrected; no sourceexecution'
data=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');temp=DIR/'record-rereview-work-start-20261006-02.tmp'
with temp.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
assert p.read_bytes()==raw;os.replace(temp,p)
print(json.dumps({'status':'PASS','scope':'ACTUAL_NAMED_INPUT_REVIEW_WORK_OBSERVED','08':'IN_PROGRESS','findings':'10STILL_OPEN','behavior':'NOT_RUN'},separators=(',',':')))
