"""PM saved R3 submission intake/readiness; not source acceptance or execution."""
import hashlib
import json
import os
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-wrapper-r3-intake-20261009-01';RECORD=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
def main():
    assert Path.cwd()==ROOT
    old=RECORD.read_bytes();rec=json.loads(old);prep=rec['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001'];review=rec['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
    assert prep['status']=='IN_PROGRESS' and review['status']=='BLOCKED' and prep['revision']==review['revision']=='management-wrapper-preparation-20261009-03'
    raw=(DIR/'intake-receipt.json').read_bytes();assert len(raw)==2909 and hashlib.sha256(raw).hexdigest()=='c25cf6ac68782e091d4c4b4403a2702f06cd1b392c0571fa068e277d2766716c';receipt=json.loads(raw)
    idx=(ROOT/receipt['index']['path']).read_bytes();assert len(idx)==receipt['index']['bytes'] and hashlib.sha256(idx).hexdigest()==receipt['index']['sha256']
    outputs=['.orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-wrapper-20261009-03.md','.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-wrapper-20261009-03.md'];assert all(not(ROOT/p).exists() for p in outputs)
    activationpath='.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-wrapper-20261009-03.md';activation=(ROOT/activationpath).read_bytes();activation.decode('utf-8','strict')
    with (DIR/'record-before-review-ready.json').open('xb') as f:f.write(old)
    prep.update(status='READY_FOR_REVIEW',owner_source_status='CORRECTED_PENDING_INDEPENDENT08',pm_intake=receipt,publication={k:receipt[k] for k in ('report','handoff','manifest','integrity','golden','wrapper','preflight')},execution=dict(id='01a11c21-fa1c-7221-ba06-aa19ea522a5c',status='completed',error=None,startedAt=1791473351,completedAt=1791474418,durationMs=1067667),implementation_progress='FormalR3finalsource submitted/PM840f18 exact119pins/staticpreservation/domainintake complete;independent002 closure pending',test_status='101authoredcases/16wireNOT_RUN;actualbehavior0;PMsaveddata checks only')
    review.update(status='READY',activation=activationpath,activation_bytes=len(activation),activation_sha256=hashlib.sha256(activation).hexdigest(),review_inputs=receipt['index'],dependency='Satisfied immutableR3formalRFR/fullownerpairread/PM840f18 exact119pins/16wholebytes/finite002entry/08idle/NEWpairabsent',delivery='NOT_SENT_NEW_R3_FINITE_REVIEW_READY',execution='NOT_STARTED_R3_REVIEW')
    rec.update(status='R3_FINAL_SOURCE_INTAKEN_ONLY002_INDEPENDENT_REVIEW_READY',current_stage='WRAPPER_R3_SOURCE_RFR_ONLY002_INDEPENDENT08_READY_BEHAVIOR_NOT_RUN')
    rec['project_state_updates'].update(current_milestone=rec['current_stage'],active_roles=['01','08'],waiting_roles=['02','03','04','05','06','07','09'])
    rec['project_state_updates']['blocked_tasks']=[t for t in rec['project_state_updates']['blocked_tasks'] if t!='REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
    rec['next_source_review'].update(status='READY',activation=activationpath,review_inputs=receipt['index'],delivery=review['delivery'])
    rec['operational_control_20261008']['wrapper_r3_source_intake']=dict(receipt='.orchestration/reports/PM-wrapper-r3-intake-20261009-01/intake-receipt.json',index=receipt['index'],scope='SAVED_SOURCE_INTEGRITY_ONLY_NOT_002_CLOSURE_OR_BEHAVIOR')
    rec['operational_control_20261008']['role_execution_claim']='03R3finalsourceRFR/appturncompleted/PM119pins verified;08newfiniteR3READY notyet sent;001sourceclosed002OPEN/behaviorNOT_RUN'
    rec['coordination_notice']='ExactR3submission saveddataintake complete;only002 new08review READY;allruntimegatesclosed'
    assert rec['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN' and not rec['external_user_fake_execution_gate']['user_run_authorized']
    data=(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(data)<=1048576
    tmp=RECORD.with_name('record.wrapper-r3-review-ready-pm.tmp');assert not tmp.exists()
    with tmp.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
    assert RECORD.read_bytes()==old;os.replace(tmp,RECORD);assert RECORD.read_bytes()==data
    print(json.dumps(dict(status='PASS_SAVED_R3_SOURCE_RFR_ONLY002_REVIEW_READY',backend='READY_FOR_REVIEW',reviewer='READY',activation_bytes=len(activation),activation_sha256=hashlib.sha256(activation).hexdigest(),actual_model='unverified',behavior='NOT_RUN')))
if __name__=='__main__':main()
