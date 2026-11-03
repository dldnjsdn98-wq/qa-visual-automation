"""Correct acknowledgement-only observation and record direct resume clarification."""
import copy,json,os,pathlib
DIR=pathlib.Path('C:/Dev/qa-visual-automation/.orchestration/reports/PM-q0-management-preparation-20261005-01')
p=DIR/'record.json';raw=p.read_bytes();r=json.loads(raw);t=r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
assert t['revision']=='management-implementation-20261006-02' and t['status']=='IN_PROGRESS' and t['review_result'] is None
with (DIR/'record-before-rereview-resume-confirmation-20261006-02.json').open('xb') as f:f.write(raw)
t['initial_dispatch_observation_corrected']={'delivery':t['delivery'],'initial_active_snapshot':t['execution'],'turn':'01a11166-920a-7ba3-813b-857ec635943d','final_status':'COMPLETED_ACK_ONLY_NOT_SOURCE_REVIEW_STARTED','evidence':'Idlecursor3/errornull/finalasksresume/nomarker/pair; directhumanresumealreadyverifiedPM','classification':'Resumeauthoritycontextgap; notenvironment/permission/Auto-review/modelcapabilityfailure'}
t['resume_confirmation']='PMdirectlyread USER01a1113d-c07a-7f50-84cd-75ab5c983df1 재개 부탁할게 inexisting지시; priorpause historical; clarification delivered after08idle; no userapprovalquestion'
t['resume_confirmation_handoff']='.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-management-source-r2-resume-confirmation-20261006-02.md'
t['delivery']='Initialexactsourceactivation acknowledgedonly; oncesafeidlefollowup supplied verifieddirecthumanresumeIDs/originalquote withsamefrozen60scope; matchingtarget/isErrorfalse'
t['execution']='Newturn01a1116a-262b-7023-ab86-28274d94980d inProgress/errornull/activecursor4; sourcereviewworknotyetobserved; do notinferreviewcompletion/start fromturnstatusalone'
r['current_stage']='INDEPENDENT_SOURCE_REREVIEW_RESUME_CONFIRMATION_IN_PROGRESS'
r['project_state_updates']['current_milestone']='Q0_MANAGEMENT_SOURCE_REREVIEW_RESUME_CONFIRMATION_BEHAVIOR_NOT_RUN'
r['pm_checks']['rereview_first_call_correction']='Initialturncompletedackonly/no tools/sourcepair; safeidlefollowup clarification points exactdirectUSERresume; no scope/model/permission escalation'
data=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');temp=DIR/'record-rereview-resume-confirmation-20261006-02.tmp'
with temp.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
assert p.read_bytes()==raw;os.replace(temp,p)
print(json.dumps({'status':'PASS','scope':'ACK_ONLY_OBSERVATION_CORRECTED_DIRECT_RESUME_PROVEN','new_turn':'IN_PROGRESS_SOURCE_WORK_UNCONFIRMED','findings':'10OPEN','behavior':'NOT_RUN'},separators=(',',':')))
