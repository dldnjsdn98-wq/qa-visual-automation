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
    manifest_bytes = (ROOT / MANIFEST).read_bytes()
    manifest = json.loads(manifest_bytes)
    activation_bytes = (ROOT / ACTIVATION).read_bytes()
    manifest_hash = hashlib.sha256(manifest_bytes).hexdigest()
    activation_hash = hashlib.sha256(activation_bytes).hexdigest()
    review = dict(task_id='REVIEW-HYPERV-READINESS-001', revision='r5', owner='08',
                  status='READY', result=None, executable=None,
                  required_findings=['HYI08-002','HYI08-005','HYI08-006'],
                  preserved_closed_findings=['HYI08-001','HYI08-003','HYI08-004','HYI08-007'],
                  input_manifest=MANIFEST, input_manifest_sha256=manifest_hash,
                  input_manifest_bytes=len(manifest_bytes), input_count=manifest['input_count'],
                  input_bytes=manifest['input_bytes'], activation=ACTIVATION,
                  activation_sha256=activation_hash, activation_bytes=len(activation_bytes),
                  difficulty='high', difficulty_reason='Cross-language supported grammar and cumulative evidence loss affect one-shot admission',
                  requested_model='gpt-6.1-sol', requested_reasoning_effort='high', actual_model='unverified',
                  delivery_status='NOT_DISPATCHED', execution_status='NOT_STARTED', observed_turn=None,
                  management_reads=0, grant='UNCONSUMED')
    planned = []
    for rel in ('.orchestration/PROJECT_STATE.yaml','.orchestration/TASKS.yaml','.orchestration/ACCEPTANCE.yaml'):
        path = ROOT / rel
        raw = path.read_bytes()
        assert len(raw) <= 2*1024*1024
        text = raw.decode('utf-8-sig').replace('\r\n','\n')
        text = text.replace('BLOCKED_R4_OPEN_FINDINGS_AND_R5_VERIFICATION_AND_REREVIEW','BLOCKED_PENDING_R5_INDEPENDENT_IMPLEMENTATION_REVIEW')
        text = block_edit(text, 'hyperv_r5_correction_20261004:', {
            'status':'STATIC_SOURCE_COMPLETE_CURRENT_EXTERNAL_VERIFICATION_PASS_REREVIEW_READY',
            'independent_rereview':'READY_EXPLICIT_PM_R5_ACTIVATION',
            'current_external_verification':'HUMAN_EXTERNAL_492PASS_BOUND_R5_NOT_OWNER_TEST_EXECUTION',
            'next':'Existing08_r5_independent_verdict_then_exact_PM_native_admission_if_EXECUTABLE'})
        text = block_edit(text, 'hyperv_r5_submission_20261005:', {
            'status':'VERIFIED_HUMAN_EXTERNAL_EXECUTION_PENDING_INDEPENDENT_R5_REVIEW',
            'behavior':'HUMAN_EXTERNAL_492PASS_BOUND_EXECUTION_EVIDENCE',
            'passed':'492','failed':'0','errors':'0','skipped':'0','collected':'null','exit_code':'0',
            'execution_receipt':RUN+'/receipt.json',
            'execution_receipt_sha256':'f1251da01dc39221e8777784fb7fc790af922b4a1126ef185d2e7e4d101af0be',
            'execution_receipt_bytes':'42399',
            'execution_start_utc':"'2026-10-05T08:39:22.1717736Z'",
            'execution_end_utc':"'2026-10-05T08:39:25.1211325Z'",
            'execution_attempts':'1','execution_testcases':'492',
            'external_evidence_intake':'PASS_DATA_ONLY_154193_EXIT0_59_FILES_1403923_BYTES',
            'external_evidence_intake_result':'.orchestration/reports/PM-hyperv-r5-successful-external-intake-result-20261005-01.json',
            'independent_rereview':'READY_EXPLICIT_PM_R5_ACTIVATION',
            'current_map_summary':'.orchestration/reports/PM-hyperv-r5-junit-map-summary-20261005-01.md'})
        # Nested preparation reflects its author-time snapshot; append a separate actual disposition.
        text = block_edit(text, 'hyperv_r5_submission_20261005:', {
            'verifier_execution_disposition':'ACTUAL_HUMAN_EXTERNAL_ONE_RUN_COMPLETED_EXIT0_INTAKE_PASS_NO_RETRY',
            'verifier_preparation_semantics':'Historical_preparation_fields_preserved_actual_execution_recorded_separately'})
        text = block_edit(text, 'hyperv_internal_read_policy_r3_20261004:', {
            'current_implementation':'R5_EXTERNAL_492PASS_BOUND_CURRENT_INDEPENDENT_REVIEW_PENDING_NATIVE_BLOCKED'})
        if rel != '.orchestration/TASKS.yaml':
            text = block_edit(text, 'guest_setup_next_step_20261003:', {
                'pm_disposition':'R5_EXTERNAL_492PASS_BOUND;PREP_READY_FOR_REVIEW;08_R5_READY;native_read0_grantUNCONSUMED'})
        if rel == '.orchestration/PROJECT_STATE.yaml':
            text = text.replace('R5_HUMAN_EXTERNAL_ONE_RUN_AUTHORIZED_AWAITING_ACTUAL_RECEIPT_CURRENT_BEHAVIOR_NOT_RUN_NATIVE_READ_BLOCKED0',
                                'R5_BOUND_HUMAN_EXTERNAL_492PASS_INDEPENDENT_REVIEW_READY_NATIVE_READ_BLOCKED0')
            assert "active_roles:\n- '01'\n" in text
            text = text.replace("active_roles:\n- '01'\n", "active_roles:\n- '01'\n- '08'\n", 1)
            start, end = text.index('waiting_roles:\n'), text.index('conditional_roles:')
            text = text[:start] + text[start:end].replace("- '08'\n", '') + text[end:]
        if rel == '.orchestration/TASKS.yaml':
            text = block_edit(text, '- id: PREP-HYPERV-READINESS-001', {
                'status':'READY_FOR_REVIEW','blocker':'INDEPENDENT_R5_REVIEW_PENDING',
                'execution_status':'COMPLETED_STATIC_R5_SOURCE_AND_BOUND_HUMAN_EXTERNAL_EVIDENCE_PENDING_REVIEW',
                'verification':'PM_savedDATA_intake_PASS_current45plus5pins_492JUnitPASS;owner_runtime_NOT_RUN;independent08_pending',
                'fake_verification':'R5_HUMAN_EXTERNAL_492PASS_BOUND;NOT_AGENT_EXECUTED;R4_480PASS_PRESERVED_HISTORY',
                'final_source_verification':'Current_source_pins_and_exact_external492cases_PASS;adequacy_pending08'})
            # Preserve superseded live r4 properties as explicit historical aliases.
            pattern = r'^- id: REVIEW-HYPERV-READINESS-001\n(?:(?!^[^\s#]).*\n?)*'
            match = re.search(pattern,text,flags=re.M)
            assert match
            block = match.group()
            for key in ('observed_turn','latest_cursor','scope_recovery','dispatch_clock_observed_utc',
                        'activation_handoff','activation_handoff_sha256','current_input_manifest',
                        'current_input_manifest_sha256','report','report_sha256','handoff','handoff_sha256'):
                line = re.search(r'^  '+key+r':([^\n]*)',block,flags=re.M)
                if line:
                    block = field(block,'historical_r4_'+key,line.group(1).strip())
            text = text[:match.start()] + block + text[match.end():]
            text = block_edit(text, '- id: REVIEW-HYPERV-READINESS-001', {
                'status':'READY','blocker':'null','current_revision':'r5','review_result':'null','executable_result':'null',
                'delivery_status':'NOT_DISPATCHED','execution_status':'NOT_STARTED','observed_turn':'null','latest_cursor':'null',
                'dispatch_clock_observed_utc':'null','scope_recovery':'EXACT_R5_BOUND_EXECUTION_NEW_INDEPENDENT_REVIEW',
                'activation_handoff':ACTIVATION,'activation_handoff_sha256':activation_hash,
                'current_input_manifest':MANIFEST,'current_input_manifest_sha256':manifest_hash,
                'current_report_expected':'.orchestration/reports/REVIEW-HYPERV-READINESS-001-08-r5-implementation-01.md',
                'current_handoff_expected':'.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-08-r5-implementation-01.md',
                'report_scope':'CURRENT_R5_PENDING_FINAL_VERDICT;R4_COMMON_HISTORY_PRESERVED',
                'report':'null','report_sha256':'null','handoff':'null','handoff_sha256':'null',
                'required_findings':'[HYI08-002, HYI08-005, HYI08-006]',
                'verification':'Static_fidelity_and_saved_exact_JUnit_evidence;no_owner_runtime_rerun',
                'difficulty_reason':'Three_localized_P2_cross_language_and_prior_loss_fidelity_defects_with_bound_current_execution'})
            text = block_edit(text,'- id: HYPERV-READINESS-001',{
                'blocker':'Current_R5_independent_EXECUTABLE_verdict_and_exact_PM_native_one_shot_admission_pending;read0_unconsumed'})
        assert 'hyperv_r5_implementation_review_20261005:' not in text
        text = text.rstrip() + '\n\nhyperv_r5_implementation_review_20261005: ' + json.dumps(review,ensure_ascii=True) + '\n'
        planned.append((path, raw, text.encode('utf-8')))
    # Reject any concurrent metadata edit before writing the prepared changes.
    assert all(path.read_bytes() == raw for path,raw,_ in planned)
    for path,_,data in planned:
        path.write_bytes(data)
    print(json.dumps({'result':'ADOPTED_R5_EXTERNAL_EVIDENCE_REVIEW_READY','files':len(planned),
                      'manifest_sha256':manifest_hash,'activation_sha256':activation_hash,
                      'native_reads':0,'grant':'UNCONSUMED','tests_run':False}))

if __name__ == '__main__':
    main()
