"""Saved-data actual owner work and one medium oracle support spawn observation."""
import json,os,pathlib
DIR=pathlib.Path('C:/Dev/qa-visual-automation/.orchestration/reports/PM-q0-management-preparation-20261005-01')
p=DIR/'record.json';raw=p.read_bytes();r=json.loads(raw);t=r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']
assert t['revision']=='management-implementation-20261006-03' and t['status']=='IN_PROGRESS' and len(t['required_findings'])==1
with (DIR/'record-before-residual003-work-20261006-03.json').open('xb') as f:f.write(raw)
t['execution']='Turn01a11183-e20d-70c2-be4b-756de57f0509 inProgress/errornull/activecursor17; PMobservedcurrentturnsourceauthoring commentary+fileChange marker; finalsourcepins/completionpending'
t['owner_progress']={'input_check':'OWNER_REPORTED a70fafexit0 exact59pins/1010542/manifest11806/NEWclaimsabsent','initialization':'OWNER_REPORTED8472ff NEW20authorizedleaves initialized','semantic_change':'OWNER_REPORTED two-line selected_guest_gaps DECLARATION exclusion/DECLARATION_ONLY; core/observation unchanged existinghelper propagation','process_exception':'Applypatch Delete+Add shape rejected beforeedits; correctedUpdate, notpermission/runtimefailure','verification_scope':'Progress only, not independent003closure or finalpublicationintake'}
t['support_plan'].update(status='SPAWN_CONFIRMED_RESULT_PENDING',id='01a11186-3663-7fe3-83fe-7fdd5f8f950d',spawn_tool_call='exec-b1333755-6765-49e3-91b6-f00c32ded3e4',requested_model='gpt-6.1-sol',requested_reasoning_effort='medium',actual_model='unverified')
r['pm_checks']['residual003_actualwork']='Current03read_thread observedsourceauthoring commentary andonecompletedspawnAgent withmodelsol/medium/threeexclusiveNEWtestfiles; parentstillactive/sourcecompletionpending'
data=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');temp=DIR/'record-residual003-work-20261006-03.tmp'
with temp.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
assert p.read_bytes()==raw;os.replace(temp,p)
print(json.dumps({'status':'PASS','scope':'OWNER_SOURCE_WORK_AND_ONE_MEDIUM_SUPPORT_OBSERVED','03':'IN_PROGRESS','open':'003P1','closed_source_only':9,'support_result':'PENDING','behavior':'NOT_RUN'},separators=(',',':')))
