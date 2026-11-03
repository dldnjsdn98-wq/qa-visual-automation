"""PM saved-byte/JSON metadata only; never import reviewed source."""
import copy,hashlib,json,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
def read(p):
    p=ROOT/p if not isinstance(p,pathlib.Path) else p
    assert ROOT in p.parents
    for a in (p,*p.parents):
        s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not getattr(s,'st_file_attributes',0)&0x400
    s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
    b=p.read_bytes();t=p.stat();assert(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns)
    b.decode('utf-8-sig',errors='strict');return b
p=D/'record.json';prior=read(p);r=json.loads(prior)
for n in ('PROJECT_STATE.yaml','TASKS.yaml','ACCEPTANCE.yaml','DECISIONS.md'):
    lines=read(ROOT/'.orchestration'/n).decode('utf-8-sig').splitlines();v=[x.split(': ',1)[1] for x in lines if x.startswith('q0_management_preparation_20261005: ')];assert len(v)==1 and json.loads(v[0])==r
mp=D/'source-rereview-inputs-20261006-03.json';mb=read(mp);assert len(mb)==11485 and hashlib.sha256(mb).hexdigest()=='a734cece2840e10f04f5e502b7f5dd78e1ed1ecf6003ce2950ffbaf429232e88'
m=json.loads(mb);assert len(m['inputs'])==58 and sum(i['bytes'] for i in m['inputs'])+len(mb)==1046176
for i in m['inputs']:
    b=read(i['path']);assert len(b)==i['bytes'] and hashlib.sha256(b).hexdigest()==i['sha256'],i['path']
for name,sha,size in [('PM-residual003-session-migration-decision-20261008-01','5a65b2e86d4f8c4f51b709e51fbfdd47ac44d455f9371439de01f32559d14e5d',15082)]:
    b=read('.orchestration/reports/'+name+'.md');assert len(b)==size and hashlib.sha256(b).hexdigest()==sha
stem='REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-management-source-20261006-03'
for folder in ('reports','handoffs'):assert not (ROOT/'.orchestration'/folder/(stem+'.md')).exists()
with (D/'record-before-limited-resume-20261008-01.json').open('xb') as f:f.write(prior)
r['history']['pre_shutdown_limited_resume_20261008']={'reviewer':copy.deepcopy(r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']),'current_stage':r['current_stage'],'operational_control':copy.deepcopy(r.get('operational_control_20261006'))}
t=r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001'];t.update(status='READY',delivery='NOT_SENT_TODAY',execution='Prior recoveryturn01a11685 completed blocker report only; current renewed normalPMread success,58pinschecked,reviewidle required before one continuation',activation='.orchestration/handoffs/PM-residual003-limited-resume-shutdown-20261008-01.md',review_result=None)
t['support_status']='Historical Hubble completed oracle result reused; close unverified/notfound/no retry; no new support'
r['status']='LIMITED_ORIGINAL_PM_RESUMED_STATIC_REVIEW_READY_BEFORE_SHUTDOWN'
r['current_stage']='RESIDUAL003_R3_REVIEW_READY_UNDER_NEW_DIRECT_USER_LIMITED_RESUME'
r['project_state_updates'].update(current_milestone=r['current_stage'],active_roles=['01'],waiting_roles=['02','03','04','05','06','07','09','08'])
r['operational_control_20261008']={'authority_report':'.orchestration/reports/PM-residual003-limited-resume-shutdown-20261008-01.md','original_pm_sole_writer':True,'candidate_transfer':False,'user_reported_sandbox_change':'unelevated; agent made no settings changes; not same-security migration condition','proceed_user':'01a1170a-4fc5-7e72-9563-f652eed55449','shutdown_user':'01a1170b-0cc1-7953-b833-29f955efb397','no_new_dispatch_at_utc':'2026-10-07T16:15:00Z','checkpoint_stop_at_utc':'2026-10-07T16:25:00Z','user_pc_off_at_utc':'2026-10-07T16:30:00Z','automatic_resume':False,'next_direct_human_resume_required':True,'status':'LIMITED_ACTIVE_BEFORE_CUTOFF'}
r['next_source_review'].update(status='READY',delivery='NOT_SENT_TODAY')
r['next']='Oneexisting08STATICcontinuationbefore01:15; exactPMfinalpairintakeifready; shutdowncheckpointby01:25; no laterstage'
r['pm_checks']['limited_resume_20261008']={'normal_read_receipt':'539081','exit':0,'saved_manifest_pins_checked':58,'fresh_manifest_hash':'a734cece2840e10f04f5e502b7f5dd78e1ed1ecf6003ce2950ffbaf429232e88','review_pair_absent':True,'source_execution':'NOT_RUN'}
out=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert len(out)<=1048576 and read(p)==prior
p.write_bytes(out)
print(json.dumps({'status':'PASS_SAVED_INPUTS_AND_LIMITED_AUTHORITY','review_pins':58,'source_behavior':'NOT_RUN','review':'READY_NOT_SENT','exclusive_writer':'ORIGINAL_PM','migration_same_security_condition':'NOT_MET_NOT_USED'},separators=(',',':')))
