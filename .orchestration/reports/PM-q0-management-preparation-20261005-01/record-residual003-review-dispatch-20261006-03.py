"""Saved PM delivery observations; no reviewed source evaluation."""
import hashlib,json,pathlib
D=pathlib.Path('C:/Dev/qa-visual-automation/.orchestration/reports/PM-q0-management-preparation-20261005-01')
p=D/'record.json';b=p.read_bytes();r=json.loads(b)
assert r['current_stage']=='RESIDUAL003_SOURCE_INTAKE_PASS_INDEPENDENT_REVIEW_READY'
s=D/'record-before-residual003-review-dispatch-20261006-03.json'
with s.open('xb') as f:f.write(b)
t=r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
assert t['status']=='READY' and t['delivery']=='NOT_SENT'
t.update(status='IN_PROGRESS',delivery='One exact activation delivered to existing리뷰 matching threadId/isErrorfalse; gpt-6.1-sol/high requested, actual unverified',execution='Turn01a1119a-cea7-73d2-9e4e-ce90b4cfa9f9 inProgress/errornull/activecursor13: turn start observed only; source work/final verdict not yet observed')
r['next_source_review'].update(status='IN_PROGRESS',delivery=t['delivery'],execution=t['execution'])
r['status']='RESIDUAL003_INDEPENDENT_SOURCE_REVIEW_IN_PROGRESS_BEHAVIOR_NOT_RUN'
r['current_stage']='RESIDUAL003_INDEPENDENT_SOURCE_REVIEW_IN_PROGRESS'
r['project_state_updates'].update(current_milestone='Q0_MANAGEMENT_RESIDUAL003_INDEPENDENT_SOURCE_REVIEW_IN_PROGRESS_BEHAVIOR_NOT_RUN',active_roles=['01','08'],waiting_roles=['02','03','04','05','06','07','09'])
r['pm_checks']['residual003_ready_state']={'record_receipt':'60fff9','shared_state_receipt':'213e7f','exit':0,'task_count':66,'old_accepted_evidence_preserved':True,'records_equal':True}
r['next']='Existing08 residual003 source review finalpair -> PM exact intake/disposition. No wrapper/userfake execution or actualquery activation yet.'
out=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert len(out)<=1048576 and p.read_bytes()==b
p.write_bytes(out)
snapshot=D/'record-at-residual003-review-dispatch-20261006-03.json'
with snapshot.open('xb') as f:f.write(out)
print(json.dumps({'status':'PASS','review':'IN_PROGRESS_TURN_START_ONLY','backend':'READY_FOR_REVIEW','active_roles':r['project_state_updates']['active_roles'],'snapshot_bytes':len(out),'snapshot_sha256':hashlib.sha256(out).hexdigest()},separators=(',',':')))
