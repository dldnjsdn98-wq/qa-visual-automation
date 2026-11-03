"""Pure strict output union over retained supplied data; no run_model calls.

Correction 001: high; requested gpt-6.1-sol/high; actual unverified.
Behavioral actual=null / NOT_RUN. Independent review remains required.
"""
from shared import *
from validation import (validate_error_state, validate_operation_result,
                        _array, _typed, _gaps, _ref)
from core import evaluate_operation

FULL_KEYS={'schema','taskId','revision','mode','pins','admission','execution','counts','operations','domains','timing','stop','primaryError','secondaryErrors','gaps','evidence','result','executionGo'}
REJECTION_KEYS={'schema','taskId','revision','mode','inputEnvelopeSha256','validation','admission','execution','counts','primaryError','secondaryErrors','result','executionGo'}
AUTHORITY_KEYS={'preparationActivationSha256','baseSpecSha256','amendmentSha256','reviewSha256','executionGrantSha256'}
EVIDENCE_KEYS={'completeness','ordinaryAllocatedBytes','terminalAllocatedBytes','ordinaryReservedBytes','terminalReservedBytes','totalChargedBytes','confirmedPublishedBytes','totalPublishedBytes','rawSourceBytes','omittedBytes','truncated','writerState'}

def _exact(value, keys):
    require(type(value) is dict and set(value)==set(keys),'output exact keys')

def _int(value, maximum=18446744073709551615):
    require(type(value) is int and 0<=value<=maximum,'output integer')

def _bounds(value,depth=1):
    if type(value) in (dict,list):
        require(depth<=8 and len(value)<=64,'output collection bound')
        if type(value) is list:
            children=value
        else:
            for key in value: _typed(key,'ID','output key')
            children=value.values()
        for child in children:
            _bounds(child,depth+1)
    elif type(value) is str:
        _typed(value,'TEXT','output string')
    elif value is not None:
        require(type(value) in (int,bool),'output primitive')

def _source_reference(ref,retained,field,coverage):
    if ref is None: return
    _ref(ref,'s',field)
    require(ref in retained,'no dangling output source')
    src=retained[ref]
    require(src['validity']=='QUALIFIED' and src['sourceKind']!='DECLARATION'
            and coverage in src['coverageKeys'],'qualified output source coverage')

def _outcome(out,envelope,statuses,incomplete):
    # Validate aggregate precedence from typed canonical operations and the
    # settled control claims, without dispatching or replaying run_model.
    count=out['counts']['modeledDispatch']
    require(len(out['operations'])<=count<=len(envelope['operations']),'operation dispatch cardinality')
    if out['mode']=='REAL_REQUEST' or out['execution']['modelState']=='BLOCKED':
        require(count==0 and not out['operations'] and out['counts']['cancelAttempts']==0
                and out['execution']['modelState']=='BLOCKED' and out['result']=='NO_GO','blocked denial')
        return
    unresolved=count>len(out['operations']) and out['stop']['ownedStatus']!='ACK_OBSERVED'
    if unresolved:
        expected='STOP_UNCONFIRMED' if out['execution']['modelState']=='SEALED' or out['counts']['cancelAttempts'] else 'NOT_ESTABLISHED'
    elif (out['primaryError'] is not None or incomplete
          or out['execution']['modelState'] not in ('QUIESCED','SEALED')
          or set(out['admission']['reasons']) & {'CONTROL_ERROR','BINDING_ERROR','CLOCK_ERROR','CANCEL_TIMING_ERROR','WRITER_ERROR','EVIDENCE_INCOMPLETE'}
          or out['evidence']['completeness']=='EVIDENCE_INCOMPLETE'
          or len(out['operations'])<len(envelope['operations'])
          or 'NOT_ESTABLISHED' in statuses):
        expected='NOT_ESTABLISHED' if count else 'NO_GO'
    elif 'FAIL_EXPECTATION' in statuses:
        expected='FAIL_EXPECTATION'
    else:
        expected='INFORMATION_ONLY'
    require(out['result']==expected,'canonical aggregate outcome')
    if expected in ('INFORMATION_ONLY','FAIL_EXPECTATION'):
        require(out['admission']['preparationStatus']=='MODEL_ADMITTED'
                and all(op['execution']=='ENTRY_OBSERVED' for op in out['operations']),
                'established outcome requires modeled entry')

def validate_output(out,envelope=None):
    _bounds(out)
    bounded_json(out,1048576)
    require(type(out) is dict,'output object')
    is_rejection=out.get('schema')==REJECTION_SCHEMA
    _exact(out,REJECTION_KEYS if is_rejection else FULL_KEYS)
    require(out['taskId']==TASK and out['revision']==REVISION,'output contract')
    require(out['executionGo'] is False,'real execution denied')
    _exact(out['counts'],{'modeledDispatch','realDispatch','cancelAttempts','realCancelAttempts','confirmationPolls'})
    for k,v in out['counts'].items(): _int(v,64 if k=='modeledDispatch' else 1)
    require(out['counts']['realDispatch']==out['counts']['realCancelAttempts']==out['counts']['confirmationPolls']==0,'real counts zero')
    _exact(out['execution'],{'modelState','realState'})
    require(out['execution']['realState']=='NOT_RUN' and out['execution']['modelState'] in ('BLOCKED','ACTIVE','QUIESCED','STOP_REQUESTED','SEALED'),'execution states')
    _exact(out['admission'],{'preparationStatus','realStatus','reasons'})
    require(out['admission']['preparationStatus'] in ('INVALID_INPUT','MODEL_ADMITTED','RECORDS_VALIDATED') and out['admission']['realStatus'] in ('NO_GO_CURRENT_ADMISSION','NOT_EVALUATED'),'admission enums')
    _array(out['admission']['reasons'],'admission.reasons',True)
    require(all(r in REASONS for r in out['admission']['reasons']),'admission reasons')
    validate_error_state(out['primaryError'],out['secondaryErrors'],envelope)
    if is_rejection:
        # A valid negative-input rejection remains valid with a retained input.
        # Positive success must be checked by a separate full-observation oracle.
        require(out['mode'] in (None,'SYNTHETIC_FIXTURE','REAL_REQUEST'),'rejection mode')
        _typed(out['inputEnvelopeSha256'],'SHA','inputEnvelopeSha256',True)
        _exact(out['validation'],{'status','inputRef','gaps'})
        require(out['validation']['status'] in ('SCHEMA_INVALID','MISSING_INPUT') and out['validation']['inputRef'] is None,'rejection validation')
        _gaps(out['validation']['gaps'],'validation.gaps')
        require(bool(out['validation']['gaps']) and out['result']=='NO_GO' and out['execution']['modelState']=='BLOCKED','rejection status')
        require(all(v==0 for v in out['counts'].values()) and out['primaryError'] is None and out['secondaryErrors']==[],'rejection no inferred provider')
        require(out['mode'] is None if out['validation']['status']=='SCHEMA_INVALID' else out['mode'] is not None,'raw mode trust')
        schema_invalid=out['validation']['status']=='SCHEMA_INVALID'
        if schema_invalid:
            require(all(g['code']=='SCHEMA_INVALID' for g in out['validation']['gaps']),'schema rejection codes')
        reasons=['SCHEMA_INVALID'] if schema_invalid else list(dict.fromkeys(g['code'] for g in out['validation']['gaps']))
        require(out['admission']==dict(preparationStatus='INVALID_INPUT' if schema_invalid else 'RECORDS_VALIDATED',
                                      realStatus='NO_GO_CURRENT_ADMISSION',reasons=reasons),'rejection admission coherence')
        return True
    require(out['schema']==OBSERVATION_SCHEMA and out['mode'] in ('SYNTHETIC_FIXTURE','REAL_REQUEST'),'full observation arm')
    require(out['result'] in ('NO_GO','INFORMATION_ONLY','FAIL_EXPECTATION','NOT_ESTABLISHED','STOP_UNCONFIRMED'),'result enum')
    require(type(envelope) is dict,'retained input required for output references')
    require(out['mode']==envelope['mode'],'top mode bound to input')
    _exact(out['pins'],AUTHORITY_KEYS|{'inputEnvelopeSha256','implementationSha256'})
    for key in out['pins']:
        _typed(out['pins'][key],'SHA','pins.'+key,key not in ('preparationActivationSha256','baseSpecSha256','amendmentSha256'))
        if key in AUTHORITY_KEYS:
            require(out['pins'][key]==envelope['authority'][key],'retained authority pin')
    _gaps(out['gaps'],'gaps')
    require(all(g in out['gaps'] for g in envelope['gaps']),'retained input gaps')
    _exact(out['timing'],{'originRef','requestCutoffMs','cancelTargetMs','lastElapsedMs','cancelElapsedMs','overshootMs','coverage'})
    _exact(out['stop'],{'requestStatus','ownedStatus','providerStatus','scope','ackSourceRef'})
    _exact(out['evidence'],EVIDENCE_KEYS)
    sources={s['id']:s for s in envelope['sources']}
    operations={o['id']:o for o in envelope['operations']}
    supplied={r['operationId']:r for r in envelope['scenario']['results']} if envelope['scenario'] else {}
    retained={}
    statuses=[]
    incomplete=False
    expected_count=fact_count=0
    seen=set()
    _array(out['operations'],'operations')
    for op in out['operations']:
        _exact(op,{'operationId','kind','targetRef','mode','execution','expected','facts','comparisons','provenance','primaryError','secondaryErrors','reasonCodes'})
        _ref(op['operationId'],'o','operation.operationId')
        require(op['operationId'] in operations and op['operationId'] not in seen,'output operation reference')
        seen.add(op['operationId'])
        request=operations[op['operationId']]
        validate_operation_result(op,envelope,op['operationId'])
        canonical,status,loss=evaluate_operation(request,op,envelope)
        require(all(src in op['provenance'] for src in canonical['provenance']),
                'canonical needed provenance retained')
        for key in canonical:
            # Additional retained sources may carry top-level ACK/clock/errors.
            if key!='provenance':
                require(op[key]==canonical[key],'canonical operation '+key)
        if envelope['mode']=='SYNTHETIC_FIXTURE':
            require(op['operationId'] in supplied,'retained supplied result')
            for key in ('facts','execution','primaryError','secondaryErrors'):
                require(op[key]==supplied[op['operationId']][key],'supplied operation retention '+key)
        statuses.append(status)
        incomplete |= loss
        expected_count+=len(op['expected']);fact_count+=len(op['facts'])
        for src in op['provenance']:
            require(src['id'] in sources and src==sources[src['id']],'retained source equality')
            require(src['id'] not in retained or retained[src['id']]==src,'source identity conflict')
            retained[src['id']]=src
    require(expected_count<=64 and fact_count<=64,'output cells bound')
    refs=[]
    for op in out['operations']:
        refs.extend(e['sourceRef'] for e in op['expected'])
        refs.extend(f['sourceRef'] for f in op['facts'])
        refs.extend(e['sourceRef'] for e in [op['primaryError']]+op['secondaryErrors'] if e is not None)
    for ref in (out['timing']['originRef'],out['stop']['ackSourceRef']):
        if ref is not None: _ref(ref,'s','output source reference')
        refs.append(ref)
    refs.extend(e['sourceRef'] for e in [out['primaryError']]+out['secondaryErrors'] if e is not None)
    require(all(ref is None or ref in retained for ref in refs),'no dangling output source')
    for op in out['operations']:
        require(all(reason in out['admission']['reasons'] for reason in op['reasonCodes']),'operation admission reasons retained')
        errors=([op['primaryError']] if op['primaryError'] is not None else [])+op['secondaryErrors']
        published_errors=([out['primaryError']] if out['primaryError'] is not None else [])+out['secondaryErrors']
        require(all(error in published_errors for error in errors),'operation errors retained at top level')
    _array(out['domains'],'domains')
    for domain in out['domains']:
        _exact(domain,{'domain','name','identityRef','membershipReason','metrics','lifetime'})
        _typed(domain['domain'],'DOMAIN','domain.domain')
    require(len(out['domains'])==7 and {d['domain'] for d in out['domains']}==set(DOMAINS),'seven named domains')
    targets={t['id']:t for t in envelope['targets']}
    for domain in out['domains']:
        _exact(domain,{'domain','name','identityRef','membershipReason','metrics','lifetime'})
        _typed(domain['domain'],'DOMAIN','domain.domain')
        _typed(domain['name'],'ID','domain.name')
        _typed(domain['membershipReason'],'TEXT','domain.membershipReason')
        require(domain['lifetime'] in ('UNKNOWN','NOT_STARTED_OBSERVED','OWNED_COMPLETION_OBSERVED'),'no full-provider-stop claim')
        identity=domain['identityRef']
        if identity is None:
            require(domain['lifetime']=='UNKNOWN' and bool(domain['membershipReason']),'unbound domain unknown with reason')
        else:
            _ref(identity,'t','domain.identityRef')
            require(identity in targets,'retained domain identity')
            target=targets[identity]
            require(target['kind'] in ('MANAGEMENT_DOMAIN','OBSERVER','HOST')
                    and target['identity'] in (domain['name'],domain['domain']),
                    'domain participant relationship')
        seen_metrics=set()
        _array(domain['metrics'],'domain.metrics')
        for metric in domain['metrics']:
            _exact(metric,{'kind','value','unit','attribution','coverage','measuredAt','peak','reason'})
            require(metric['kind'] in ('HANDLE_COUNT','COMMIT_BYTES') and metric['kind'] not in seen_metrics,'domain metric')
            seen_metrics.add(metric['kind'])
            require(metric['unit']==('EXECUTIVE_TABLE_ENTRIES' if metric['kind']=='HANDLE_COUNT' else 'BYTES'),'metric unit')
            require(metric['attribution'] in ('ATTRIBUTED','SHARED_UNATTRIBUTABLE','UNKNOWN') and metric['coverage'] in ('SAMPLED_ONLY','UNKNOWN'),'metric informational')
            for k in ('value','peak'):
                _typed(metric[k],'U64','metric.'+k,True)
            _typed(metric['measuredAt'],'STAMP','metric.measuredAt',True)
            _typed(metric['reason'],'TEXT','metric.reason')
    _exact(out['timing'],{'originRef','requestCutoffMs','cancelTargetMs','lastElapsedMs','cancelElapsedMs','overshootMs','coverage'})
    require(out['timing']['requestCutoffMs']==25000 and out['timing']['cancelTargetMs']==30000,'fixed timing origin gates')
    for k in ('requestCutoffMs','cancelTargetMs'): _typed(out['timing'][k],'MS','timing.'+k)
    for k in ('lastElapsedMs','cancelElapsedMs','overshootMs'):
        if out['timing'][k] is not None: _int(out['timing'][k],9007199254740991)
    require(out['timing']['coverage'] in ('MODELED','OBSERVED','UNKNOWN'),'timing coverage')
    _source_reference(out['timing']['originRef'],retained,'timing.originRef','clockOrigin')
    require(out['timing']['coverage']!='OBSERVED' or out['timing']['originRef'] is not None,'observed origin required')
    if out['timing']['originRef'] is None and out['timing']['coverage']=='MODELED':
        require(any(g['field']=='timing.originRef' and g['code']=='PROVENANCE_UNVERIFIED' for g in out['gaps']),
                'unattested modeled origin gap retained')
    _exact(out['stop'],{'requestStatus','ownedStatus','providerStatus','scope','ackSourceRef'})
    require(out['stop']['providerStatus']=='UNKNOWN' and out['stop']['scope']=='OWNED_INTERACTION_ONLY','stop limited scope')
    require(out['stop']['requestStatus'] in ('NOT_ATTEMPTED','ATTEMPTED','SENT','ERROR') and out['stop']['ownedStatus'] in ('NOT_ISSUED','COMPLETION_OBSERVED','ACK_OBSERVED','UNKNOWN'),'stop enums')
    require(out['stop']['ownedStatus']!='ACK_OBSERVED' or out['stop']['ackSourceRef'] is not None,'ACK trusted source required')
    _source_reference(out['stop']['ackSourceRef'],retained,'stop.ackSourceRef','ownedAck')
    if out['stop']['ownedStatus']=='ACK_OBSERVED':
        src=retained[out['stop']['ackSourceRef']]
        interactions={e['interactionRef'] for e in envelope['scenario']['events'] if e['interactionRef'] is not None} if envelope['scenario'] else set()
        require(any(b['id'] in interactions and b['kind']=='QUALIFICATION' and b['role']=='OWNED_INTERACTION'
                    and b['status']=='QUALIFIED' and b['subjectRef']==src['subjectRef']
                    for b in envelope['bindingRecords']),'ACK owned interaction subject')
    else:
        require(out['stop']['ackSourceRef'] is None,'no unclaimed ACK source')
    if out['counts']['cancelAttempts']==0:
        require(out['stop']['requestStatus']=='NOT_ATTEMPTED' and out['timing']['cancelElapsedMs'] is None
                and out['timing']['overshootMs'] is None,'no fabricated cancellation')
    else:
        require(out['stop']['requestStatus']!='NOT_ATTEMPTED','attempted cancellation state')
        if out['timing']['cancelElapsedMs'] is not None:
            require(out['timing']['overshootMs']==max(0,out['timing']['cancelElapsedMs']-30000),'cancellation overshoot')
    evidence=out['evidence'];_exact(evidence,EVIDENCE_KEYS)
    require(evidence['ordinaryAllocatedBytes']==1032192 and evidence['terminalAllocatedBytes']==16384,'fixed allocations')
    for k in ('ordinaryAllocatedBytes','terminalAllocatedBytes'): _int(evidence[k],1048576)
    for k in ('ordinaryReservedBytes','terminalReservedBytes','totalChargedBytes','confirmedPublishedBytes'):
        _int(evidence[k],1048576)
    require(evidence['ordinaryReservedBytes']<=1032192 and evidence['terminalReservedBytes']<=16384 and evidence['totalChargedBytes']==evidence['ordinaryReservedBytes']+evidence['terminalReservedBytes'],'separate charge predicate')
    require(evidence['confirmedPublishedBytes']<=evidence['totalChargedBytes'],'confirmed not charged')
    require(evidence['totalPublishedBytes'] is None or type(evidence['totalPublishedBytes']) is int and evidence['totalPublishedBytes']==evidence['confirmedPublishedBytes'],'publication exact or unknown')
    require(evidence['completeness'] in ('RETURNED_RECORDS_COMPLETE','EVIDENCE_INCOMPLETE') and evidence['writerState'] in ('NOT_STARTED','OPEN','SEALED','FAILED','PARTIAL') and type(evidence['truncated']) is bool,'evidence enums')
    for k in ('rawSourceBytes','omittedBytes'): _typed(evidence[k],'U64','evidence.'+k,True)
    if evidence['truncated'] or evidence['writerState'] in ('FAILED','PARTIAL'):
        require(evidence['completeness']=='EVIDENCE_INCOMPLETE','lost evidence cannot claim complete')
    _outcome(out,envelope,statuses,incomplete)
    return True
