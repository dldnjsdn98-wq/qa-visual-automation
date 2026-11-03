"""PM saved-state delivery bookkeeping, no reviewed source execution."""
import hashlib,json,pathlib
R=pathlib.Path('C:/Dev/qa-visual-automation');D=R/'.orchestration/reports/PM-q0-management-preparation-20261005-01';p=D/'record.json';before=p.read_bytes();r=json.loads(before)
assert r['current_stage']=='RESIDUAL003_R3_REVIEW_READY_UNDER_NEW_DIRECT_USER_LIMITED_RESUME'
with (D/'record-before-review-shutdown-dispatch-20261008-01.json').open('xb') as f:f.write(before)
t=r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
newactivation=t['activation'];ab=(R/newactivation).read_bytes()
t.update(status='IN_PROGRESS',activation='.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-management-source-r3-20261006-03.md',activation_sha256='9991d5c655ef696b04ef6a1ec3765289139e1337f8bd0e59c3b85797bed1ed59',activation_bytes=7131,resumption_activation=newactivation,resumption_activation_sha256=hashlib.sha256(ab).hexdigest(),resumption_activation_bytes=len(ab),delivery='ONE limitedcontinuation matchingexisting08/isErrorfalse requested6.1-sol/highactualunverified',execution='Turn01a11713-0a2c-7ea0-9ce3-87744e31a54d inProgress/errornull/activecursor2; turnstartonly, actualwork/verdictpending')
r['status']='LIMITED_STATIC_REVIEW_IN_PROGRESS_BEFORE_USER_SHUTDOWN'
r['current_stage']='RESIDUAL003_R3_LIMITED_REVIEW_IN_PROGRESS_BEFORE_USER_SHUTDOWN'
r['project_state_updates'].update(current_milestone=r['current_stage'],active_roles=['01','08'],waiting_roles=['02','03','04','05','06','07','09'])
r['next_source_review'].update(status='IN_PROGRESS',delivery=t['delivery'],execution=t['execution'])
r['pm_checks']['limited_resume_20261008'].update(saved_data_receipt='7f9060',common_update_receipt='c7bf76',task_count=66,records_equal=True)
out=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert len(out)<=1048576 and p.read_bytes()==before;p.write_bytes(out)
print(json.dumps({'status':'PASS','dispatch':'DELIVERED_ONCE','turn':'01a11713-0a2c-7ea0-9ce3-87744e31a54d','work':'START_ONLY_NOT_FINAL','original_activation_unchanged':True,'resumption_authority_sha256':hashlib.sha256(ab).hexdigest(),'cutoff':'01:15no_newwork/01:25stop'},separators=(',',':')))
