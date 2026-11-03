"""PM saved-data remaining authorized static consumer integration activation."""
import copy,json,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-exact-cases-acceptance-20261009-01'
def main():
    sys.path.insert(0,str(ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'))
    from intake_wrapper import read,pin
    path=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json';raw=read(path);r=json.loads(raw)
    assert r['status']=='EXACT_CASE_INVENTORY_ACCEPTED_STATIC_ONLY_BEHAVIOR_NOT_RUN'
    snapshot=DIR/'record-before-binding-ready.json'
    if snapshot.exists():assert read(snapshot)==raw
    else:
        with snapshot.open('xb') as f:f.write(raw)
    ids=('PREP-DESKTOP-ISOLATION-CAPABILITY-001','REVIEW-DESKTOP-ISOLATION-PREPARATION-001')
    assert all(r['tasks'][i]['status']=='DONE' and r['tasks'][i]['review_result']=='ACCEPTED' for i in ids)
    r['history']['exact_case_accepted_rows_20261009']=copy.deepcopy({i:r['tasks'][i] for i in ids})
    activation=pin(ROOT/'.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-case-binding-20261009-01.md')
    # Final domains use actual saved sizes, not simultaneous maximal allocations.
    final_manifest_cap=min(1048576-1021613,65536-28678-1379-activation['bytes'],27000)
    assert final_manifest_cap>=22776+512
    newpackage=ROOT/'.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-case-binding-20261009-01'
    assert not newpackage.exists()
    for folder in ('reports','handoffs'):assert not (ROOT/'.orchestration'/folder/'PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-case-binding-20261009-01.md').exists()
    rev='management-static-case-binding-20261009-01'
    r['tasks'][ids[0]]=dict(owner='03',status='READY',revision=rev,review_result=None,goal='Bind independently accepted static828expected-case sidecar to preimport and result consumers',scope='ExclusiveNEW24leaf derivative/ownpair;preserve16acceptedwholeleaves/runner/olddeclarations/currentR3manifest;no execution',dependency='Satisfied independent08finalinventoryACCEPTED and PM551124 exact30path/localpairadoption;03inactive;newclaimsabsent',completion='Exactexternalsealed sidecar/adoption/source-lineage binding in both consumers;finiteNOT_RUNoracles/caps/publicationpins/RFR',verification='Sourceplaintext/saveddata/hash/size/preservation only;syntax/import/runtime/behavior NOT_RUN',difficulty='high',reason='Trustboundary/preimport+result expectedidentity can falselyadmit omissions or source drift',requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',activation=activation['path'],activation_bytes=activation['bytes'],activation_sha256=activation['sha256'],delivery='NOT_SENT',execution='NOT_STARTED',prior_accepted_revision='management-exact-case-readiness-20261009-01',prior_review_result='ACCEPTED',test_status='Allbehavior NOT_RUN; no targetparser/runtime',support_status='No new support/chat/TaskID;acceptedwork reused as immutableinputs')
    r['tasks'][ids[1]]=dict(owner='08',status='BLOCKED',revision=rev,review_result=None,goal='Newchangedconsumer/sourcebinding-only independent review after03formalderivative+PMpins',scope='Bothnewexpectationconsumers/adoption/lineage/preservation/NOT_RUNoracles;no completed828inventory/privacy/architecture/supportrepeat',dependency='03 newimmutablederivativeformalRFR and PMexactsource/caps/preservation intake required',completion='Independentfinite staticbinding verdict; no behavior/runtime/usercommand approval',verification='Namedsource/saveddata only;actualbehaviorNOT_RUN',difficulty='high',reason='Independentfalsecomplete/admission and crossconsumer drift risk',requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified',delivery='NOT_SENT',execution='NOT_STARTED',last_completed_revision='management-exact-case-readiness-20261009-01',last_completed_review_result='ACCEPTED',transmission_restriction='Localpair/ownfinalonly;no outgoingreviewer messages/settings/permissionexpansion')
    r.update(status='STATIC_EXPECTED_CASE_BINDING_PREPARATION_READY',current_stage='STATIC_EXPECTED_CASE_BINDING_PREPARATION_READY_RUNTIME_CLOSED',current_revision=rev,next='Existing03finite staticbinding implementation -> PMexactintake -> existing08newchangedconsumerreview; runtime/userchoice/behavior remainclosed')
    r['project_state_updates'].update(current_milestone=r['current_stage'],active_roles=['01','03'],waiting_roles=['02','04','05','06','07','08','09'])
    r['next_source_review']=dict(task_id=ids[1],owner='08',revision=rev,status='BLOCKED',scope=r['tasks'][ids[1]]['scope'],delivery='NOT_SENT',requested_model='gpt-6.1-sol',requested_reasoning_effort='high',actual_model='unverified')
    r['static_case_binding_preparation_20261009']=dict(status='READY_STATIC_ONLY',authority='ExistingSTATIC_ONLY_AUTHORIZED preparation;routine finite representation choice, no gate/cap/policy/permission relaxation',assessment='Accepted828sidecar exists but actualpreimport/resultconsumers stillreference emptyembeddedcaseIds;newfiniteintegration possible without runtime',activation=activation,source_prerequisites_satisfied=True,original_manifest_immutable=True,actual_runtime_caseIds=[],runtime_authorized=False,user_command_activated=False,final_manifest_cap_from_current_domain_sizes=final_manifest_cap,pm_bookkeeping_error='46f814exit1: unnecessary worstcase guard demanded entireactivation+receipt fit whenmanifestmax simultaneously allocated;no sharedmutation;unchangedsnapshotpreserved,actualsavedsize feasiblebound used;not permission/model/runtime failure')
    r['operational_control_20261008']['role_execution_claim']='03/08inventoryDONE/ACCEPTED history;newfinite03staticexpectedcasebindingREADY;08dependentBLOCKED;no repeatedcompletedreview/runtime'
    r['coordination_notice']='Exactinventory statically adopted; genuinely missing consumerintegration allocated as newstaticrevision within existingprep; no execution or new policy question'
    assert read(path)==raw
    with path.open('wb') as f:f.write((json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n').encode())
    print(json.dumps(dict(status='PASS_FINITE_BINDING_READY_ONLY',activation=activation,final_manifest_cap_from_domains=final_manifest_cap,role03='READY',role08='BLOCKED',runtime_authorized=False)))
if __name__=='__main__':main()
