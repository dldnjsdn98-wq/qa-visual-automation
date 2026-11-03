"""PM saved-state adoption and explicit user shutdown checkpoint; no source eval."""
import copy,datetime,hashlib,json,pathlib
R=pathlib.Path('C:/Dev/qa-visual-automation');D=R/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
statepath=D/'record.json';before=statepath.read_bytes();r=json.loads(before)
e=json.loads((D/'shutdown-final-observations-20261008-01.json').read_bytes())
assert e['user_shutdown']=='01a1170b-0cc1-7953-b833-29f955efb397' and e['review_role_inactive'] is True
assert e['pm_logical_adoption_after_complete_read'] is True
e['paused_at_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z')
intake=json.loads((D/'review-final-intake-20261008-01.json').read_bytes());assert intake['status']=='PASS_SAVED_FINAL_PUBLICATION_NOT_LOGICAL_ADOPTION'
pin=intake['final_pair'];verdict=pin['verdict'];assert verdict in ('ACCEPTED','CHANGES_REQUESTED')
with(D/'record-before-final-review-adoption-and-pause-20261008-01.json').open('xb') as f:f.write(before)
t=r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
r['history']['r3_pre_final_adoption_shutdown_20261008']={'reviewer':copy.deepcopy(t),'current_stage':r['current_stage']}
t.update(status='DONE',review_result=verdict,execution=e['review_execution'],delivery='ONElimitedcontinuation delivered, currentfinalpairreceived; independentPMintake/adoption complete',publication={'report':pin['report']['path'],'report_sha256':pin['report']['sha256'],'report_bytes':pin['report']['bytes'],'handoff':pin['handoff']['path'],'handoff_sha256':pin['handoff']['sha256'],'handoff_bytes':pin['handoff']['bytes'],'pair_bytes':intake['pair_bytes']},pm_intake=e['intake_receipt']+' exit0 saved58/finalpair pins; completepairread '+e['complete_read_receipt']+' and PM finite logicaldispositionadopted',user_fake_guide='NOT_AUTHORIZED_LATER_EXECUTION_GATES_INACTIVE')
for f in t['findings']:
    if f['id']=='R08-MGMT-IMPL-003':
        f.update(status=e['residual003_disposition'],owner_source_status='R3_INDEPENDENT08_'+e['residual003_disposition'],closure_revision='management-implementation-20261006-03',closure_evidence='Final08R3pair+PMexactintake/logicaladoption; STATICONLY no behaviorPASS')
    else:assert f['status']=='CLOSED_SOURCE_ONLY'
assert e['residual003_disposition']==('CLOSED_SOURCE_ONLY' if verdict=='ACCEPTED' else 'OPEN')
b=r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001'];b.update(status='READY_FOR_REVIEW',source_review_result=verdict,source_review_scope='R3 residual003 only; full behavior NOT_RUN, no fullimplementationacceptance',remaining_gate='Completebehavior evidence+independentbehaviorreview; not activated')
r['current_implementation_gate'].update(status='CLOSED_BEHAVIOR_NOT_RUN',source_review='R3 '+verdict+' SOURCEONLY; allbehaviorNOT_RUN')
r['status']='PAUSED_BY_DIRECT_USER_SHUTDOWN_AFTER_R3_SOURCE_REVIEW'
r['current_stage']='PAUSED_USER_SHUTDOWN_R3_SOURCE_'+verdict+'_FULL_BEHAVIOR_NOT_RUN'
r['project_state_updates'].update(current_milestone=r['current_stage'],active_roles=[],waiting_roles=['01','02','03','04','05','06','07','08','09'])
r['operational_control_20261008'].update(status='PAUSED_BY_EXPLICIT_USER_SHUTDOWN',checkpoint=e['checkpoint_path'],paused_at_utc=e['paused_at_utc'],role_snapshots=e['role_snapshots'],automatic_resume=False,next_direct_human_resume_required=True)
r['next_source_review'].update(status='DONE',review_result=verdict,delivery='Finalpairadopted; no duplicate review planned')
r['pm_checks']['shutdown_source_intake_20261008']={'receipt':e['intake_receipt'],'complete_pair_read':e['complete_read_receipt'],'exit':0,'source_pins':58,'pair_bytes':intake['pair_bytes'],'scope':'SOURCEONLY','behavior':'NOT_RUN'}
r['next']='WAIT_DIRECT_HUMAN_RESUME; firstreadshutdowncheckpoint/currentstate/finalpair; preserveR3sourceadoption, then only approvedeligible nextstage. No runtime/wrapper/userchoice gate activated.'
out=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert len(out)<=1048576 and statepath.read_bytes()==before;statepath.write_bytes(out)
print(json.dumps({'status':'PASS_SAVED_ADOPTION_AND_EXPLICIT_USER_PAUSE','review_verdict':verdict,'003':e['residual003_disposition'],'full_behavior':'NOT_RUN','phase3':'IN_PROGRESS_UNCHANGED','exclusive_writer':'ORIGINAL_PM_PAUSED','automatic_resume':False,'paused_at_utc':e['paused_at_utc']},separators=(',',':')))
