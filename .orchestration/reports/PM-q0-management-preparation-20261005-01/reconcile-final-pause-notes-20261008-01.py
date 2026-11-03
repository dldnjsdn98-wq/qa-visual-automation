"""Final PM saved-note reconciliation only, operational work already paused."""
import copy,json,pathlib
D=pathlib.Path('C:/Dev/qa-visual-automation/.orchestration/reports/PM-q0-management-preparation-20261005-01');p=D/'record.json';before=p.read_bytes();r=json.loads(before)
assert r['status']=='PAUSED_BY_DIRECT_USER_SHUTDOWN_AFTER_R3_SOURCE_REVIEW'
with(D/'record-before-final-pause-note-reconciliation-20261008-01.json').open('xb') as f:f.write(before)
t=r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
r['history']['pre_pause_stale_support_gate_labels_20261008']={'independent_support':copy.deepcopy(t.get('independent_support')),'external_user_fake_execution_gate':copy.deepcopy(r['external_user_fake_execution_gate']),'next_source_review_execution':r['next_source_review'].get('execution')}
t['independent_support'].update(status='COMPLETED_HISTORICAL_RESULT_REUSED',lifecycle_close='UNVERIFIED_PREVIOUS_NOT_FOUND_NO_RETRY',final_message='msg_0066830388262283016ac505fc1a5487d0ad5effb97a58a054',parent_source_verdict='ACCEPTED_R3_STATIC_ONLY',new_support_created=False)
for f in t['findings']:
    if f['id']=='R08-MGMT-IMPL-003' and 'residual' in f:f['prior_R2_residual']=f.pop('residual')
r['next_source_review']['execution']=t['execution']
r['external_user_fake_execution_gate'].update(status='NO_GO_FUTURE_WRAPPER_USERCHOICE_BEHAVIOR_GATES',source_gate='R3_SOURCEONLY_ACCEPTED_003_CLOSED; not runtimeauthorization',required='Separatelyapprovedexactwrapper/current59-preimport/runtime/outputprivacy-completeness/userchoice/actualevidence/independentbehaviorreview; nothingactivated',user_run_authorized=False,actual_q0_authorized=False)
r['pm_checks']['shutdown_shared_state_20261008']={'adoption_pause_receipt':'c6da60','shared_receipt':'048bbf','exit':0,'task_count':66,'history_preserved':True,'records_equal':True}
out=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert len(out)<=1048576 and p.read_bytes()==before;p.write_bytes(out)
print(json.dumps({'status':'PASS_FINAL_PAUSE_NOTES','operational_status':'PAUSED','automatic_resume':False,'source003':'CLOSED_SOURCE_ONLY','support':'COMPLETED_REUSED_CLOSE_UNVERIFIED','future_execution':'NO_GO_NOT_ACTIVATED'},separators=(',',':')))
