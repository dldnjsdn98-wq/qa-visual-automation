"""Saved-data verdict adoption and bounded correction assignment."""
import json,os,pathlib,runpy
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
D=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
read=runpy.run_path(str(D/'update_state.py'))['read']
p=D/'record.json';raw=read(p)
with (D/'record-before-review-adoption-01.json').open('xb') as f:f.write(raw)
r=json.loads(raw);r['status']='MANAGEMENT_AMENDMENT_CHANGES_REQUESTED_CORRECTION_READY'
r['revision']='management-admission-20261005-02'
a=r['tasks']['ARCH-DESKTOP-Q0-SPEC-001']
a['prior_management_revision_01']=json.loads(json.dumps(a))
a.update(status='READY',revision=r['revision'],review_result=None,goal='Close four finite independent review findings in exclusive NEW r2 amendment',dependency='Satisfied r1 final review CHANGES_REQUESTED and PM exact intake3f7038',difficulty='high',reason='Finite known supplied-reference/error/schema/ledger corrections affect false admission',requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',delivery='NOT_DISPATCHED',execution='NOT_STARTED',activation='.orchestration/handoffs/ARCH-DESKTOP-Q0-SPEC-001-management-corrections-20261005-02.md',publication=None,pm_intake='r1 retained in prior_management_revision_01; r2 pending',support_status='r1 support preserved; r2 up to two disjoint bounded supports requested')
v=r['tasks']['REVIEW-DESKTOP-Q0-SPEC-001']
v.update(status='DONE',revision='management-admission-20261005-01',review_result='CHANGES_REQUESTED',execution='Turn01a10c23-ed1f-7e00-af33-6298baf69f4a completed/errornull/idle cursor58',support_status='Mill01a10c25-77bc-7222-8935-c987e51fbb2e and Rawls01a10c25-78c2-7f82-a20f-9327ead4c71d owner-reported completedclosed; sol/high requested actualunverified',pm_intake='3f7038exit0PASS finalpair30052bytes/all17pins; verdictadopted',findings=[{'id':'R08-Q0-MGMT-001','priority':'P1','status':'OPEN'},{'id':'R08-Q0-MGMT-002','priority':'P2','status':'OPEN'},{'id':'R08-Q0-MGMT-003','priority':'P2','status':'OPEN'},{'id':'R08-Q0-MGMT-004','priority':'P2','status':'OPEN'}],nonblocking_comment='C01 totalPublishedBytes conservative-charge distinction',publication={'report':'.orchestration/reports/REVIEW-DESKTOP-Q0-SPEC-001-08-management-20261005-01.md','report_sha256':'47517c3d6bac1d6d8fd004da9b4f193f303c370be9c9e3c171ae0c103d653af0','report_bytes':22631,'handoff':'.orchestration/handoffs/REVIEW-DESKTOP-Q0-SPEC-001-08-management-20261005-01.md','handoff_sha256':'0901a3ecf7db2fff5a7b62619f6ec96221b28fe442d75917d607840f1e9aa8a1','handoff_bytes':7421},test_status='Staticchecks only; all20designsNOT_RUN; runtimequeries0')
for tid in ('PREP-DESKTOP-ISOLATION-CAPABILITY-001','REVIEW-DESKTOP-ISOLATION-PREPARATION-001'):
 r['tasks'][tid]['revision']='management-admission-20261005-01'
r['next']='02r2boundedcorrection -> PMexactintake ->08independentre-review -> onlycontractACCEPTED allows03newpurepackage/fakes ->08code/fakereview; noactualquery'
r['project_state_updates']['current_milestone']='Q0_MANAGEMENT_AMENDMENT_CHANGES_REQUESTED_CORRECTION_READY'
r['pm_support']={'id':'01a10c37-09e0-72f0-a563-94d2cf166875','scope':'Saved-data updater historical preservation sidecar audit','difficulty':'medium','requested_model':'gpt-6.1-sol','requested_reasoning_effort':'medium','actual_model':'unverified','status':'RUNNING'}
r['coordination_notice']='New correction verdict notice pending; previous notice preserved in before-review-adoption snapshot'
new=json.dumps(r,ensure_ascii=False,separators=(',',':')).encode()+b'\n'
assert read(p)==raw
tmp=D/'record.review-adoption.tmp'
with tmp.open('xb') as f:f.write(new);f.flush();os.fsync(f.fileno())
os.replace(tmp,p);assert read(p)==new
print('SAVED_DATA_REVIEW_ADOPTION_PREPARED; shared updater required')
