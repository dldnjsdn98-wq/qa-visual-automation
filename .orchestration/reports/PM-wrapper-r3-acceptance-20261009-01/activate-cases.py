"""PM saved-data revision activation only; accepted sources remain immutable."""
import copy,json,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-wrapper-r3-acceptance-20261009-01'
RECORD=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
def main():
    sys.path.insert(0,str(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'))
    from intake_wrapper import read,pin
    raw=read(RECORD);r=json.loads(raw)
    assert r['status']=='WRAPPER_R3_ACCEPTED_STATIC_SOURCE_ONLY_WITH_BEHAVIOR_NOT_RUN'
    with (DIR/'record-before-case-readiness.json').open('xb') as f:f.write(raw)
    ids=('PREP-DESKTOP-ISOLATION-CAPABILITY-001','REVIEW-DESKTOP-ISOLATION-PREPARATION-001')
    r['history']['wrapper_r3_accepted_rows_20261009']=copy.deepcopy({i:r['tasks'][i] for i in ids})
    activation=pin(ROOT/'.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-exact-cases-20261009-01.md')
    rev='management-exact-case-readiness-20261009-01'
    r['tasks'][ids[0]]=dict(owner='03',status='READY',revision=rev,review_result=None,goal='Sealed exact expected future runner case-ID inventory from immutable saved plaintext/data',scope='Finite new sidecar inventory/integrity/README/ownpair only; accepted wrapperR3 unchanged',dependency='Satisfied independent08 immutableR3 source acceptance and PM0bc053 exact intake; existing03 idle',completion='Exact unique case set, order/groups/literal lineage/pins/digest or honest finite unresolved list; owner pair READY_FOR_REVIEW',verification='Saveddata identity/list/hash/UTF8 checks; no target parser/import/registration execution; actualcases NOT_RUN',difficulty='high',reason='Nested registrations/skip predicates/provenance can silently misstate expected completeness',requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',activation=activation['path'],activation_sha256=activation['sha256'],activation_bytes=activation['bytes'],delivery='NOT_SENT',execution='NOT_STARTED',test_status='NOT_RUN; inventory transcription is not assertion testing',prior_accepted_revision='management-wrapper-preparation-20261009-03',prior_review_result='ACCEPTED',support_status='No new support/chat/TaskID; completed source/support reused as history')
    r['tasks'][ids[1]]=dict(owner='08',status='BLOCKED',revision=rev,review_result=None,goal='Independent new exact-case inventory derivation/source binding/completeness review only',scope='Future new03sidecar after PM exact intake; no accepted wrapper/source001002/10116/architecture repeat',dependency='03 formal sidecar submission and PM exact pin/finite completeness intake required',completion='Finite independent COMPLETE or CHANGES_REQUESTED disposition; no behavior/runtime/usercommand grant',verification='Independent plaintext/saveddata set comparison/pins; no target execution',difficulty='high',reason='Independent expected-case coverage and false-completeness risk',requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',delivery='NOT_SENT',execution='NOT_STARTED',test_status='NOT_RUN',transmission_restriction='Localpair/ownfinal only;no outgoingreviewermessages',last_completed_revision='management-wrapper-preparation-20261009-03',last_completed_review_result='ACCEPTED')
    r.update(status='EXACT_CASE_STATIC_READINESS_PREP_READY',current_stage='EXACT_CASE_STATIC_READINESS_PREP_READY_BEHAVIOR_NOT_RUN',current_revision=rev,next='Existing03newfinite sidecar -> PM exact intake -> existing08newindependent inventory review; runtime/userchoice/behavior remain closed')
    r['project_state_updates'].update(current_milestone=r['current_stage'],active_roles=['01','03'],waiting_roles=['02','04','05','06','07','08','09'])
    r['next_source_review']=dict(task_id=ids[1],owner='08',revision=rev,status='BLOCKED',dependency=r['tasks'][ids[1]]['dependency'],requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',delivery='NOT_SENT')
    r['static_case_readiness_20261009']=dict(status='PREPARATION_READY_ONLY',assessment='Genuinely missing completeness.caseIds sidecar; finite static registration-domain transcription possible without executing source',distinct_from='101wrapper declarations and16wire NOT_RUN; no repetition or acceptance reopening',activation=activation,runtime_authorized=False,user_command_activated=False,accepted_source_immutable=True)
    r['coordination_notice']='WrapperR3 independent source adoption complete; new finite static exact-case sidecar preparation ready; no duplicate source review or execution'
    assert read(RECORD)==raw
    with RECORD.open('wb') as f:f.write((json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n').encode())
    print(json.dumps(dict(status='PASS_FINITE_STATIC_READINESS_READY',activation=activation,review='BLOCKED',runtime_authorized=False)))
if __name__=='__main__':main()
