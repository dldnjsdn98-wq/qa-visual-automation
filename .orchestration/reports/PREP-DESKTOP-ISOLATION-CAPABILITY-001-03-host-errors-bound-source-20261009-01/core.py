"""Reusable supplied-record evaluation and modeled integration; no real route."""
from copy import deepcopy
from shared import *
from validation import decode_input, rejection, validate_error_state, validate_operation_result, selected_guest_gaps
from ledger import Ledger, preflight_terminal, serialize_record, serialize_to_sink
from control import Controller, FakeTransport, UnavailableRealTransport

def _append_once(items, value):
    if value not in items:
        items.append(value)

def evaluate_operation(request, supplied_result, envelope):
    """Ignore caller comparison claims; compare independently supplied expectations."""
    keys={'operationId','kind','targetRef','mode','execution','expected','facts','comparisons','provenance','primaryError','secondaryErrors','reasonCodes'}
    require(type(supplied_result) is dict and set(supplied_result)==keys,'operation result shape')
    validate_operation_result(supplied_result,envelope,request['id'])
    result=deepcopy(supplied_result)
    require(result['operationId']==request['id'] and result['kind']==request['kind'] and result['targetRef']==request['targetRef'] and result['mode']==envelope['mode'],'result subject identity')
    require(result['expected']==request['expected'],'immutable expected cells')
    validate_error_state(result['primaryError'],result['secondaryErrors'],envelope,request['id'])
    facts={f['key']:f for f in result['facts']}
    require(len(facts)==len(result['facts']) and set(facts)==set(CATALOGUE[request['kind']]),'exact fact coverage')
    sources={s['id']:s for s in envelope['sources']}
    reasons=[]
    comparisons=[]
    required_gap=False
    mismatch=False
    incomplete=False
    for fact in facts.values():
        require(set(fact)=={'key','type','status','valueOrNull','sourceRef'},'fact shape')
        require(fact['type']==CATALOGUE[request['kind']][fact['key']] and fact['status'] in FACT_STATUSES,'typed fact')
        src=sources.get(fact['sourceRef'])
        trustworthy=src is not None and src['subjectRef']==request['targetRef'] and src['validity']=='QUALIFIED' and fact['key'] in src['coverageKeys'] and src['sourceKind']!='DECLARATION'
        informational=request['kind']=='MANAGEMENT_DOMAIN_RESULT'
        if not trustworthy:
            _append_once(reasons,'PROVENANCE_UNVERIFIED' if src is None or src['validity']!='QUALIFIED' else 'TARGET_MISMATCH' if src['subjectRef']!=request['targetRef'] else 'DECLARATION_ONLY' if src['sourceKind']=='DECLARATION' else 'COVERAGE_GAP')
            required_gap |= not informational
        # Availability is independent of status; zero remains a supplied value.
        if fact['valueOrNull'] is None or fact['status'] not in ('OBSERVED','OBSERVED_STOPPED'):
            if not informational:
                required_gap=True
                _append_once(reasons,'ACCESS_DENIED' if fact['status']=='ACCESS_DENIED' else 'DECLARATION_ONLY' if fact['status']=='DECLARED_ONLY' else 'REQUIRED_UNKNOWN')
            if fact['status']=='TRUNCATED_OUTPUT':
                incomplete=True
                _append_once(reasons,'EVIDENCE_INCOMPLETE')
    for expected in request['expected']:
        fact=facts[expected['key']]
        exp_src=sources.get(expected['sourceRef'])
        obs_src=sources.get(fact['sourceRef'])
        reason=None
        if exp_src is None or obs_src is None:
            reason='MISSING_EXPECTED_SOURCE'
        elif exp_src['id']==obs_src['id'] or exp_src['sourceKind']=='API_OBSERVATION':
            reason='EXPECTED_OBSERVED_SOURCE_REUSE'
        elif exp_src['subjectRef']!=request['targetRef'] or obs_src['subjectRef']!=request['targetRef']:
            reason='TARGET_MISMATCH'
        elif exp_src['validity']=='STALE' or obs_src['validity']=='STALE':
            reason='STALE_EVIDENCE'
        elif exp_src['validity']!='QUALIFIED' or obs_src['validity']!='QUALIFIED':
            reason='PROVENANCE_UNVERIFIED'
        elif any(s[k] is None for s in (exp_src,obs_src) for k in ('issuer','documentRef','versionRef','observedAt','validUntil')):
            reason='PROVENANCE_UNVERIFIED'
        elif expected['key'] not in exp_src['coverageKeys'] or expected['key'] not in obs_src['coverageKeys']:
            reason='COVERAGE_GAP'
        elif utc_order(exp_src['observedAt'])>=utc_order(obs_src['observedAt']):
            reason='EXPECTED_OBSERVED_SOURCE_REUSE'
        elif utc_order(exp_src['validUntil'])<=utc_order(obs_src['observedAt']) or utc_order(obs_src['validUntil'])<=utc_order(obs_src['observedAt']):
            reason='STALE_EVIDENCE'
        if reason:
            outcome='UNESTABLISHED'
            _append_once(reasons,reason)
        elif fact['valueOrNull'] is None or fact['status'] not in ('OBSERVED','OBSERVED_STOPPED') or obs_src['sourceKind']=='DECLARATION':
            outcome='UNESTABLISHED'
        else:
            outcome='MATCH' if type(fact['valueOrNull']) is type(expected['value']) and fact['valueOrNull']==expected['value'] else 'MISMATCH'
        if outcome=='UNESTABLISHED' and expected['requirement']!='MANAGEMENT_INFORMATIONAL':
            required_gap=True
        if outcome=='MISMATCH':
            mismatch=True
            _append_once(reasons,'EXPECTATION_MISMATCH')
        comparisons.append(dict(key=expected['key'],outcome=outcome))
    if result['primaryError'] is not None:
        required_gap=True
        if result['primaryError']['codeOrNull'] is None or result['primaryError']['categoryOrNull'] is None or not result['primaryError']['messageComplete']:
            incomplete=True
            _append_once(reasons,'EVIDENCE_INCOMPLETE')
    if request['kind']=='IMAGE_METADATA_RESULT':
        image=envelope['image']
        if image is None or image['provenanceRef'] is None:
            required_gap=True
            _append_once(reasons,'MISSING_EXPECTED_SOURCE')
        if image is None or image['licenseRef'] is None:
            required_gap=True
            _append_once(reasons,'MISSING_LICENSE')
        if image is not None:
            for key,coverage in (('provenanceRef',('artifactDigest','scope')),('licenseRef',('entitlement','useScope'))):
                authority=sources.get(image[key])
                if authority is None or authority['subjectRef']!=request['targetRef'] or authority['validity']!='QUALIFIED' or not set(coverage)<=set(authority['coverageKeys']):
                    required_gap=True
                    _append_once(reasons,'PROVENANCE_UNVERIFIED')
    if request['kind']=='GUEST_EFFECTIVE_RESULT':
        qualification_gaps=selected_guest_gaps(envelope,request)
        for item in qualification_gaps:
            required_gap=True
            _append_once(reasons,item['code'])
        if qualification_gaps or envelope['guest'] is not None and envelope['guest']['mode']=='PLANNED_GUEST':
            required_gap=True
            if not qualification_gaps: _append_once(reasons,'REQUIRED_UNKNOWN')
            for comparison in comparisons:
                comparison['outcome']='UNESTABLISHED'
    # Retain original statuses/values and every selected provenance; no lookup.
    result['expected']=deepcopy(request['expected'])
    result['comparisons']=comparisons
    result['reasonCodes']=reasons
    used={request['sourceRef']}|{e['sourceRef'] for e in request['expected']}|{f['sourceRef'] for f in result['facts'] if f['sourceRef'] is not None}|{e['sourceRef'] for e in [result['primaryError']]+result['secondaryErrors'] if e is not None and e['sourceRef'] is not None}
    if request['kind']=='GUEST_EFFECTIVE_RESULT' and envelope['guest'] is not None:
        qualification=next((b for b in envelope['bindingRecords'] if b['id']==envelope['guest']['configurationRef']),None)
        if qualification is not None: used.add(qualification['sourceRef'])
    result['provenance']=[deepcopy(s) for s in envelope['sources'] if s['id'] in used]
    aggregate='NOT_ESTABLISHED' if required_gap or incomplete else 'FAIL_EXPECTATION' if mismatch else 'INFORMATION_ONLY'
    return result,aggregate,incomplete

def unknown_domains():
    return [dict(domain=d,name='fixture-'+d,identityRef=None,membershipReason='Named management participant; no host measurement performed.',metrics=[dict(kind=k,value=None,unit='EXECUTIVE_TABLE_ENTRIES' if k=='HANDLE_COUNT' else 'BYTES',attribution='UNKNOWN',coverage='UNKNOWN',measuredAt=None,peak=None,reason='Not measured by supplied fixture.') for k in ('HANDLE_COUNT','COMMIT_BYTES')],lifetime='UNKNOWN') for d in DOMAINS]

def terminal_summary(observation):
    return {k:deepcopy(observation[k]) for k in ('schema','taskId','revision','mode','pins','admission','execution','counts','timing','stop','primaryError','evidence','result','executionGo')}

def preflight_worst_case(observation):
    """Measure max admitted finite summary variants before any modeled entry.

    Arbitrary provider objects/gaps are excluded. Bound-driven extremes exercise
    worst-case control escaping; original code identity is never shortened.
    """
    summary=terminal_summary(observation)
    summary['pins']={k:'f'*64 for k in summary['pins']}
    summary['admission']['reasons']=list(REASONS)
    summary['execution']['modelState']='STOP_REQUESTED'
    summary['counts'].update(modeledDispatch=64,cancelAttempts=1)
    summary['timing'].update(originRef='s:'+'x'*126,lastElapsedMs=9007199254740991,cancelElapsedMs=9007199254740991,overshootMs=9007199254740991,coverage='UNKNOWN')
    summary['stop'].update(requestStatus='ATTEMPTED',ownedStatus='ACK_OBSERVED',ackSourceRef='s:'+'x'*126)
    summary['result']='STOP_UNCONFIRMED'
    summary['evidence'].update(completeness='EVIDENCE_INCOMPLETE',ordinaryReservedBytes=1032192,terminalReservedBytes=16384,totalChargedBytes=1048576,confirmedPublishedBytes=1048576,totalPublishedBytes=None,rawSourceBytes=18446744073709551615,omittedBytes=18446744073709551615,truncated=True,writerState='PARTIAL')
    maximum=0
    for kind,code in (('HRESULT',-2147483648),('WIN32',4294967295),('ERROR_RECORD','\x00'*128),('CONTRACT','REAL_TRANSPORT_UNAVAILABLE')):
        summary['primaryError']=dict(domain='KERNEL_HYPERVISOR' if kind!='CONTRACT' else 'CONTROLLER',operationId='o:'+'x'*126,codeKind=kind,codeOrNull=code,categoryOrNull='\x00'*128,messagePrefix='\x00'*1024,messageComplete=True,sourceRef='s:'+'x'*126 if kind!='CONTRACT' else None)
        maximum=max(maximum,len(preflight_terminal(summary)))
    return maximum

def publish_model(observation,envelope,sink,ledger=None):
    """Count retained input+observation and finite terminal through one fake sink.

    The terminal contains a pending ledger snapshot. A settled report is returned
    in memory; publishing that report needs a separate approved charged write.
    """
    ledger=ledger if ledger is not None else Ledger()
    # Separate strict JSON lines keep each retained input/observation depth-bound.
    input_ok=serialize_to_sink(ledger,deepcopy(envelope),sink)
    observation_ok=serialize_to_sink(ledger,deepcopy(observation),sink) if input_ok else False
    ok=input_ok and observation_ok
    terminal=terminal_summary(observation)
    if not ok:
        terminal['evidence']['completeness']='EVIDENCE_INCOMPLETE'
        if terminal['result'] not in ('NO_GO','STOP_UNCONFIRMED'): terminal['result']='NOT_ESTABLISHED'
    terminal_ok=serialize_to_sink(ledger,terminal,sink,kind='TERMINAL')
    return dict(ordinaryComplete=ok,terminalComplete=terminal_ok,settledEvidence=ledger.snapshot())

def base_observation(envelope,input_digest=None,implementation_digest=None):
    return dict(schema=OBSERVATION_SCHEMA,taskId=TASK,revision=REVISION,mode=envelope['mode'],pins={**deepcopy(envelope['authority']),'inputEnvelopeSha256':input_digest,'implementationSha256':implementation_digest},admission=dict(preparationStatus='RECORDS_VALIDATED',realStatus='NO_GO_CURRENT_ADMISSION',reasons=[]),execution=dict(modelState='BLOCKED',realState='NOT_RUN'),counts=dict(modeledDispatch=0,realDispatch=0,cancelAttempts=0,realCancelAttempts=0,confirmationPolls=0),operations=[],domains=unknown_domains(),timing=dict(originRef=None,requestCutoffMs=25000,cancelTargetMs=30000,lastElapsedMs=None,cancelElapsedMs=None,overshootMs=None,coverage='UNKNOWN'),stop=dict(requestStatus='NOT_ATTEMPTED',ownedStatus='NOT_ISSUED',providerStatus='UNKNOWN',scope='OWNED_INTERACTION_ONLY',ackSourceRef=None),primaryError=None,secondaryErrors=[],gaps=deepcopy(envelope['gaps']),evidence=Ledger().snapshot(),result='NO_GO',executionGo=False)

def run_model(raw,input_digest=None,implementation_digest=None):
    validation,envelope=decode_input(raw)
    if validation['status']!='OK':
        return rejection(validation, mode=envelope['mode'] if envelope is not None and validation['status']=='MISSING_INPUT' else None,input_digest=input_digest)
    out=base_observation(envelope,input_digest,implementation_digest)
    if envelope['mode']=='REAL_REQUEST':
        denied=UnavailableRealTransport().admit(envelope)
        out['admission']['reasons']=['REAL_TRANSPORT_UNAVAILABLE']
        out['gaps'].append(gap('REAL_TRANSPORT_UNAVAILABLE','mode','03','Preparation real transport is unavailable even with complete supplied records.'))
        return out
    ledger=Ledger()
    try:
        preflight_worst_case(out)
    except ValueError:
        ledger.mark_incomplete()
        out['evidence']=ledger.snapshot()
        out['admission']['reasons']=['EVIDENCE_INCOMPLETE']
        return out
    scenario=envelope['scenario']
    owned=next((e['interactionRef'] for e in scenario['events'] if e['interactionRef'] is not None),None)
    ctrl=Controller(t0=0,owned_ref=owned,ledger=ledger)
    requests={r['id']:r for r in envelope['operations']}
    supplied={r['operationId']:r for r in scenario['results']}
    transport=FakeTransport(ctrl,supplied)
    usable=set()
    entered=set()
    aggregate='INFORMATION_ONLY'
    acked_source=None
    admission_rejected=False
    for event in scenario['events']:
        if ctrl.model_state=='SEALED':
            continue
        name=event['event']; now=event['timeMs']; opid=event['operationId']
        if name=='ADMISSION_REJECTED': admission_rejected=True
        if name=='REQUEST_ENTRY':
            request=requests[opid]
            if not set(request['dependencyIds'])<=usable:
                ctrl.entry(opid,now,dependencies_ok=False)
            else:
                dispatched=transport.dispatch(request,now)
                if dispatched is not None:
                    entered.add(opid)
        elif name=='RESULT_RETURN':
            if opid not in entered:
                ctrl.returned(opid,now)
                continue
            result,status,incomplete=evaluate_operation(requests[opid],supplied[event['resultRef']],envelope)
            if not ctrl.returned(opid,now,error=result['primaryError']):
                continue
            entered.remove(opid)
            for secondary in result['secondaryErrors']:
                ctrl.event('WRITER_ERROR' if secondary['codeKind']=='CONTRACT' and secondary['codeOrNull']=='WRITER_ERROR' else 'PAYLOAD_ERROR',now,error=secondary)
            out['operations'].append(result)
            if status=='NOT_ESTABLISHED' or aggregate=='NOT_ESTABLISHED': aggregate='NOT_ESTABLISHED'
            elif status=='FAIL_EXPECTATION': aggregate='FAIL_EXPECTATION'
            if status=='INFORMATION_ONLY' and ctrl.primary_error is None: usable.add(opid)
            if incomplete: ledger.mark_incomplete()
        elif name=='CANCEL_TARGET':
            transport.cancel(event['interactionRef'],now)
        elif name=='SEAL':
            ctrl.seal(now)
        else:
            ack_source=next((s for s in envelope['sources'] if s['validity']=='QUALIFIED' and s['sourceKind']!='DECLARATION' and 'ownedAck' in s['coverageKeys'] and any(b['id']==event['interactionRef'] and b['subjectRef']==s['subjectRef'] and b['kind']=='QUALIFICATION' and b['role']=='OWNED_INTERACTION' and b['status']=='QUALIFIED' for b in envelope['bindingRecords'])),None)
            ctrl.event(name,now,interaction_ref=event['interactionRef'],ack_qualified=name=='OWNED_ACK' and ack_source is not None)
            if name=='OWNED_ACK' and ack_source is not None and event['interactionRef']==owned:
                acked_source=ack_source['id']
    # Explicit local sealing settles the modeled state only; it makes no transport call.
    if ctrl.model_state!='SEALED':
        ctrl.seal(scenario['events'][-1]['timeMs'] if scenario['events'] else 0)
    snap=ctrl.snapshot()
    out['admission']['preparationStatus']='MODEL_ADMITTED'
    out['execution']['modelState']=ctrl.model_state
    out['counts']['modeledDispatch']=len(ctrl.entered)
    out['counts']['cancelAttempts']=ctrl.cancel_attempts
    out['primaryError']=deepcopy(ctrl.primary_error)
    out['secondaryErrors']=deepcopy(ctrl.secondary_errors)
    out['evidence']=ledger.snapshot()
    out['admission']['reasons']=list(snap.get('reasonCodes',[]))
    for operation in out['operations']:
        for reason in operation['reasonCodes']:
            _append_once(out['admission']['reasons'],reason)
    out['timing'].update(lastElapsedMs=scenario['events'][-1]['timeMs'] if scenario['events'] else 0,coverage='MODELED')
    for k in ('timing','stop'):
        if k in snap: out[k].update(snap[k])
    if out['timing']['originRef'] is None:
        out['gaps'].append(gap('PROVENANCE_UNVERIFIED','timing.originRef','03','Clock is injected for this model; no retained attestation of a real clock origin is supplied.'))
    if snap.get('result')=='STOP_UNCONFIRMED': aggregate='STOP_UNCONFIRMED'
    elif ctrl.primary_error is not None or ledger.snapshot()['completeness']=='EVIDENCE_INCOMPLETE': aggregate='NOT_ESTABLISHED'
    if len(out['operations'])<len(envelope['operations']) and aggregate!='STOP_UNCONFIRMED': aggregate='NOT_ESTABLISHED'
    if not ctrl.entered and (admission_rejected or aggregate=='NOT_ESTABLISHED'):
        aggregate='NO_GO'
        out['admission']['preparationStatus']='RECORDS_VALIDATED'
    out['result']=aggregate
    if out['stop']['ownedStatus']=='ACK_OBSERVED':
        out['stop']['ackSourceRef']=acked_source
    # Retain sources referenced by top-level facts in selected operation provenance.
    retained={s['id'] for op in out['operations'] for s in op['provenance']}
    extra=[deepcopy(s) for s in envelope['sources'] if s['id'] not in retained]
    if out['operations']: out['operations'][0]['provenance'].extend(extra)
    return out
