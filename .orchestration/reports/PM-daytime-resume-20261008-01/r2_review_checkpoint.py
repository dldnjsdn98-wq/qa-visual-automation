"""PM named saved-data consistency and current report checkpoint; not behavior testing."""
import hashlib
import json
import sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'
def main():
    assert Path.cwd()==ROOT
    sys.path.insert(0,str(ROOT/'.venv/Lib/site-packages'))
    import yaml
    record=json.loads((ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json').read_bytes())
    key='q0_management_preparation_20261005'
    shared={n:yaml.safe_load((ROOT/'.orchestration'/n).read_bytes().decode('utf-8-sig')) for n in ('PROJECT_STATE.yaml','TASKS.yaml','ACCEPTANCE.yaml')}
    assert all(v[key]==record for v in shared.values())
    decision=(ROOT/'.orchestration/DECISIONS.md').read_text(encoding='utf-8-sig')
    assert json.loads(decision.split(key+': ',1)[1])==record
    tasks=shared['TASKS.yaml']['tasks'];assert len(tasks)==len({v['id'] for v in tasks})==66
    assert record['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']['status']=='READY_FOR_REVIEW'
    assert record['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['status']=='IN_PROGRESS'
    assert record['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN'
    assert record['external_user_fake_execution_gate']['user_run_authorized'] is False
    assert all(f['status']=='OPEN' for f in record['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['findings'])
    report=DIR/'README.md';handoff=ROOT/'.orchestration/handoffs/PM-daytime-resume-20261008-01.md'
    marker='## R2 source intake and independent re-review dispatched — current checkpoint'
    additions=[(report, '\n\n'+marker+'\n\nPMef3a56 fully read final03pair22180;570ea4/exit0 independently intaken25NEWpublications/136savedfiles2596234bytes/frozen89current+47history inputs;746f8c source-metadata checks only. Frozen R2 index27275/hash5ce9b816cf6c5af3ba2e6c659f640a6a75fa4bac96e3e9d393f9a25d20363ce6 and intake receipt2146/hash2d13b175504ee9df7767a2787d968f8de5a12e271bfd6e63333066c96f4f6f9f. Four full P01 path identities plus opaque fixture-writer; initial bookkeeping assumption corrected without source changes. 14accepted byte identities/old46 declarations preserved;new29 plus old46=75actualnull/NOT_RUN. Core1043262/authority51228/newpackage+pair604996/history940046 within their distinct domains;no global1MiB saved-input or memory claim. Produced behavior evidence still ONE1MiB.\n\nExisting03 appturn01a11bcd-6dc9-71c0-9261-b57a2c1ee181 completed/errornull/idle observed; source statusREADY_FOR_REVIEW, ownerCORRECTED_PENDING_INDEPENDENT08. Existing 리뷰 exactR2activation10225/hash914fa3f1e061f4c5c1bda72cc1453f9f16d46658df74ca3c29dc606c409b922a sent successfully; fresh08turn01a11c00-4473-7d61-aeac-6c1cc35ddf46 inProgress/errornull/start1791471142 independently observed. r2-review-dispatch-receipt.json stores tool delivery and separate appturn snapshots. Requested 상/gpt-6.1-sol/high,actualunverified; finite001002/affectedconsumer review, completed support reused/no new support.\n\n5a2fa6/exit0 delivery metadata saved;4feb4f/exit0 shared4equal/66IDs/historypreserved. Current08IN_PROGRESS, bothfindingsOPEN; oldR1 CHANGES_REQUESTED and originalR3/source-only acceptance unchanged. This checkpoint supersedes earlier R2pending/BLOCKED progress paragraphs without rewriting history. Next exactNEW08pair intake -> scopedsource disposition or finitefix routing. No new runtime/fake/usercommand/VM/query/probe/copy/build/commit/push/security/deletion; allbehaviorNOT_RUN,FullQ0NO_GO/12ACNOT_RUN/PROOFBLOCKED/grantsCONSUMED/fullbehaviorCLOSED preserved.\n'),(handoff,'\n\n'+marker+'\n\nCurrent03READY_FOR_REVIEW after finalR2source exactPM570ea4intake and observedappturncompleted/errornull. Current08IN_PROGRESS: exact10225activation914fa3f1e061f4c5c1bda72cc1453f9f16d46658df74ca3c29dc606c409b922a delivered; newturn01a11c00-4473-7d61-aeac-6c1cc35ddf46/start1791471142/errornull observed separately. r2-review-dispatch-receipt.json is delivery/start evidence;5a2fa6/4feb4f exit0 savedstate/common4equal/66IDs/historypreserved. Requestedsol6.1/highactualunverified; reuse completedsupport/no new chat/task/support. R08-WRAP-001/002 remainOPEN pending independentNEW08pair; owner correction is not closure. NextPM exactpair intake and finite source disposition; runtimeidentity/resultfit/executedcaseIDs/behavior/userchoice stilldefaultclosed/NO_GO. Earlier R2IN_PROGRESS/BLOCKED sections are historical. Phase1-2ACCEPTED3IN_PROGRESS and all runtime/VM/query/copy/build/push/deletion prohibitions retained.\n')]
    plans=[]
    for path,note in additions:
        old=path.read_bytes();old.decode('utf-8-sig');assert marker not in old.decode('utf-8-sig')
        plans.append((path,old,old+note.encode('utf-8')))
    assert sum(len(v[2]) for v in plans)<=32768
    for path,old,data in plans:assert path.read_bytes()==old
    for path,old,data in plans:path.write_bytes(data);assert path.read_bytes()==data
    evidence=dict(status='PASS_PM_SAVED_STATE_AND_CURRENT_REPORT_CHECKPOINT_ONLY',common_records_equal=True,task_count=66,report_pair_bytes=sum(len(v[2]) for v in plans),requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',behavior='NOT_RUN',runtime_authorized=False,files=[dict(path=str(p.relative_to(ROOT)),bytes=len(d),sha256=hashlib.sha256(d).hexdigest()) for p,o,d in plans])
    with (DIR/'r2-review-checkpoint-receipt.json').open('xb') as f:f.write((json.dumps(evidence,separators=(',',':'))+'\n').encode())
    print(json.dumps(evidence,separators=(',',':')))
if __name__=='__main__':main()
