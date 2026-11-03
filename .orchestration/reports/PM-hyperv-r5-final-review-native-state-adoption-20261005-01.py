"""PM-only targeted text metadata adoption; no owner imports/tests/native work."""
import json
import re
import sys
from pathlib import Path

ROOT = Path('C:/Dev/qa-visual-automation')
PYTHON = Path('C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')
assert Path(sys.executable) == PYTHON and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
MANIFEST = '.orchestration/reports/PM-hyperv-r5-review-inputs-20261005-01.json'
ACTIVATION = '.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-r5-implementation-01.md'
RUN = '.orchestration/reports/PM-hyperv-r5-pure-verification-20261005-01/run-20261005T083921787Z-19fdd579510146cfa10ec073d6bbf93c'

def field(block, key, value):
    pattern = r'^  ' + re.escape(key) + r':[^\n]*(?:\n|$)'
    line = '  ' + key + ': ' + value + '\n'
    result, count = re.subn(pattern, lambda _: line, block, flags=re.M)
    assert count <= 1, key
    return result if count else block.rstrip('\n') + '\n' + line

def block_edit(text, header, values):
    pattern = r'^' + re.escape(header) + r'\n(?:(?!^[^\s#]).*\n?)*'
    matches = list(re.finditer(pattern, text, flags=re.M))
    assert len(matches) == 1, header
    match = matches[0]
    block = match.group()
    for key, value in values.items():
        block = field(block, key, value)
    return text[:match.start()] + block + '\n' + text[match.end():]

def main():
    import hashlib
    manifest_rel='.orchestration/reports/PM-hyperv-r5-native-admission-inputs-20261005-01.json'
    manifest_raw=(ROOT/manifest_rel).read_bytes()
    assert hashlib.sha256(manifest_raw).hexdigest()=='d62472d66bb1230d1936c5d733a0c8681b7923710f0cb7e2a52312c4b1e32e89'
    manifest=json.loads(manifest_raw)
    act=manifest['activation'];act_hash=manifest['activation_sha256']
    assert hashlib.sha256((ROOT/act).read_bytes()).hexdigest()==act_hash
    report='.orchestration/reports/REVIEW-HYPERV-READINESS-001-08-r5-implementation-01.md'
    handoff='.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-08-r5-implementation-01.md'
    report_hash='a9c2e5c19ea6f90d8098bd42faf924f1ac2e03f21ca6e8ecc144831a5fc191d6'
    handoff_hash='02ab49137bc1cd6b497fe66fbc98ced9157e78a792f93f951d7bd1aab5077b8a'
    native=dict(task_id='HYPERV-READINESS-001',identity='HYPERV-READINESS-001/r3/one',attempt_id='HYPERV-READINESS-001/r3/one',owner='03',status='READY',purpose='INFORMATION_ONLY',activation=act,activation_sha256=act_hash,activation_bytes=manifest['activation_bytes'],input_manifest=manifest_rel,input_manifest_sha256=hashlib.sha256(manifest_raw).hexdigest(),input_manifest_bytes=len(manifest_raw),input_count=52,input_bytes=932757,input_intake='PASS_DATA_ONLY_693a71_EXIT0_52_INPUTS_932757_BYTES',policy_sha256=manifest['admission_store_plan']['policy_sha256'],payload_sha256=manifest['admission_store_plan']['payload_sha256'],agent_sha256=manifest['admission_store_plan']['agent_sha256'],invocation_sha256=manifest['admission_store_plan']['invocation_sha256'],review_report_sha256=report_hash,review_handoff_sha256=handoff_hash,difficulty='medium',difficulty_reason='Fixed reviewed one-shot execution and conservative evidence recording;no design change',requested_model='gpt-6.1-sol',requested_reasoning_effort='medium',actual_model='unverified',delivery_status='NOT_DISPATCHED',execution_status='NOT_STARTED',observed_turn=None,launch_observed=0,actual_read_attempts=0,management_reads=0,grant='UNCONSUMED',store_population='NOT_PERFORMED_BY_PM_OWNER03_ONLY_AFTER_LOCAL_PINS',independent_native_evidence_review='NOT_ACTIVATED_PENDING_ACTUAL_RESULT')
    planned=[]
    for rel in ('.orchestration/PROJECT_STATE.yaml','.orchestration/TASKS.yaml','.orchestration/ACCEPTANCE.yaml'):
        path=ROOT/rel;raw=path.read_bytes();assert len(raw)<=2*1024*1024
        text=raw.decode('utf-8-sig').replace('\r\n','\n')
        text=text.replace('BLOCKED_PENDING_R5_INDEPENDENT_IMPLEMENTATION_REVIEW','EXACT_R5_EXECUTABLE_ONE_SHOT_PM_ACTIVATED')
        match=re.search(r'^hyperv_r5_implementation_review_20261005: (.+)$',text,flags=re.M)
        assert match
        review=json.loads(match.group(1))
        review.update(status='DONE',result='ACCEPTED',executable='EXECUTABLE',report=report,report_sha256=report_hash,report_bytes=22472,handoff=handoff,handoff_sha256=handoff_hash,handoff_bytes=2059,closed_findings=['HYI08-%03d'%n for n in range(1,8)],required_findings=[],remaining_required_findings=[],reviewed_findings=['HYI08-002','HYI08-005','HYI08-006'],execution_status='COMPLETED_R5_REVIEW_ERROR_NULL_IDLE',completed_turn='01a10b47-827b-7c91-817d-1aff438324b5',latest_cursor='895e42e3-93e3-4dab-a3d8-3158e8aea10e:11',pm_adoption='FULL_PAIR_SOURCE_READ_AND_EXACT_CURRENT_HASH_SIZE_MATCH_693a71',management_reads=0,grant='UNCONSUMED')
        text=text[:match.start()]+'hyperv_r5_implementation_review_20261005: '+json.dumps(review,ensure_ascii=True)+text[match.end():]
        text=block_edit(text,'hyperv_r5_submission_20261005:',{'status':'INDEPENDENTLY_ACCEPTED_EXECUTABLE_EXACT_INFORMATION_ONLY','independent_rereview':'COMPLETED_ACCEPTED_EXECUTABLE','independent_findings_status':'ALL_SEVEN_CLOSED_ZERO_REQUIRED','executable':'EXECUTABLE'})
        text=block_edit(text,'hyperv_r5_correction_20261004:',{'status':'DONE_INDEPENDENT_ACCEPTED_EXECUTABLE_EXACT_R5','independent_rereview':'COMPLETED_ACCEPTED_EXECUTABLE','next':'Exact_PM_native_one_shot_activated_to_existing03;actual_results_require_separate_evidence_review'})
        text=block_edit(text,'hyperv_internal_read_policy_r3_20261004:',{'current_implementation':'R5_INDEPENDENT_ACCEPTED_EXECUTABLE_EXACT_PM_ONE_SHOT_ACTIVATION_NATIVE_NOT_STARTED'})
        text=block_edit(text,'guest_setup_next_step_20261003:',{'current_delivery':'R5_03PREP_DONE_08REVIEW_DONE;03_NATIVE_ONE_SHOT_READY_NOT_DISPATCHED','plan_only':'R5_accepted_implementation_and_exact_one_shot_active;native_not_started;fullQ0_not_qualified'})
        if rel!='.orchestration/TASKS.yaml':
            text=block_edit(text,'guest_setup_next_step_20261003:',{'pm_disposition':'R5_ACCEPTED_EXECUTABLE;all7CLOSED;exactnative1attemptACTIVE_notstarted;read0_unconsumed'})
        if rel=='.orchestration/PROJECT_STATE.yaml':
            text=text.replace('R5_BOUND_HUMAN_EXTERNAL_492PASS_INDEPENDENT_REVIEW_IN_PROGRESS_NATIVE_READ_BLOCKED0','R5_ACCEPTED_EXECUTABLE_EXACT_NATIVE_ONE_SHOT_READY_NOT_STARTED')
            text=text.replace("active_roles:\n- '01'\n- '08'\n","active_roles:\n- '01'\n- '03'\n",1)
            start,end=text.index('waiting_roles:\n'),text.index('conditional_roles:')
            block=text[start:end].replace("- '03'\n",'')
            if "- '08'\n" not in block:block+="- '08'\n"
            text=text[:start]+block+text[end:]
        if rel=='.orchestration/TASKS.yaml':
            text=block_edit(text,'- id: PREP-HYPERV-READINESS-001',{'status':'DONE','blocker':'null','review_result':'ACCEPTED','execution_status':'COMPLETED_R5_PREP_INDEPENDENTLY_ACCEPTED_EXECUTABLE','final_source_verification':'Bound_current_external492PASS_and_independent_r5_ACCEPTED_EXECUTABLE;native_NOT_RUN'})
            text=block_edit(text,'- id: REVIEW-HYPERV-READINESS-001',{'status':'DONE','review_result':'ACCEPTED','executable_result':'EXECUTABLE','execution_status':'COMPLETED_R5_REVIEW_ERROR_NULL_IDLE','latest_cursor':"'895e42e3-93e3-4dab-a3d8-3158e8aea10e:11'",'report':report,'report_sha256':report_hash,'report_bytes':'22472','handoff':handoff,'handoff_sha256':handoff_hash,'handoff_bytes':'2059','report_scope':'CURRENT_R5_FINAL_ACCEPTED_EXECUTABLE_EXACT_INFORMATION_ONLY','required_findings':'[]','closed_findings':'[HYI08-001, HYI08-002, HYI08-003, HYI08-004, HYI08-005, HYI08-006, HYI08-007]'})
            text=block_edit(text,'- id: HYPERV-READINESS-001',{'status':'READY','blocker':'null','requested_model':'gpt-6.1-sol','requested_reasoning_effort':'medium','delivery_status':'NOT_DISPATCHED','execution_status':'NOT_STARTED','activation_handoff':act,'activation_handoff_sha256':act_hash,'current_input_manifest':manifest_rel,'current_input_manifest_sha256':native['input_manifest_sha256'],'launch_observed':'0','actual_read_attempts':'0','grant':'UNCONSUMED'})
        assert 'hyperv_native_one_shot_activation_20261005:' not in text
        text=text.rstrip()+'\n\nhyperv_native_one_shot_activation_20261005: '+json.dumps(native,ensure_ascii=True)+'\n'
        planned.append((path,raw,text.encode('utf-8')))
    assert all(path.read_bytes()==raw for path,raw,_ in planned)
    for path,_,data in planned:path.write_bytes(data)
    print(json.dumps(dict(result='ADOPTED_FINAL_R5_ACCEPTED_EXECUTABLE_NATIVE_READY',files=3,management_launch=0,grant='UNCONSUMED',store_population='NOT_PERFORMED_BY_PM')))
if __name__=='__main__': main()