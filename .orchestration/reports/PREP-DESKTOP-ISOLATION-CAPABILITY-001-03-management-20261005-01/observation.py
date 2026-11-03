"""Pure strict output-union checks, including reference retention and real denial."""
from shared import *
from validation import validate_error_state

FULL_KEYS={'schema','taskId','revision','mode','pins','admission','execution','counts','operations','domains','timing','stop','primaryError','secondaryErrors','gaps','evidence','result','executionGo'}
REJECTION_KEYS={'schema','taskId','revision','mode','inputEnvelopeSha256','validation','admission','execution','counts','primaryError','secondaryErrors','result','executionGo'}
EVIDENCE_KEYS={'completeness','ordinaryAllocatedBytes','terminalAllocatedBytes','ordinaryReservedBytes','terminalReservedBytes','totalChargedBytes','confirmedPublishedBytes','totalPublishedBytes','rawSourceBytes','omittedBytes','truncated','writerState'}

def _exact(value, keys):
    require(type(value) is dict and set(value)==set(keys),'output exact keys')

def _int(value, maximum=18446744073709551615):
    require(type(value) is int and 0<=value<=maximum,'output integer')

def _bounds(value,depth=1):
    if isinstance(value,(dict,list)):
        require(depth<=8,'output depth')
        if isinstance(value,list):
            require(len(value)<=64,'output array bound')
            children=value
        else:
            children=value.values()
        for child in children:
            _bounds(child,depth+1)
    elif isinstance(value,str):
        require(len(value.encode('utf-8'))<=1024,'output string bound')
    elif value is not None:
        require(type(value) in (int,bool),'output primitive')

def validate_output(out,envelope=None):
    _bounds(out)
    bounded_json(out,1048576)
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
    require(all(r in REASONS for r in out['admission']['reasons']),'admission reasons')
    validate_error_state(out['primaryError'],out['secondaryErrors'],envelope)
    if is_rejection:
        require(out['mode'] in (None,'SYNTHETIC_FIXTURE','REAL_REQUEST'),'rejection mode')
        _exact(out['validation'],{'status','inputRef','gaps'})
        require(out['validation']['status'] in ('SCHEMA_INVALID','MISSING_INPUT') and out['validation']['inputRef'] is None,'rejection validation')
        require(bool(out['validation']['gaps']) and out['result']=='NO_GO' and out['execution']['modelState']=='BLOCKED','rejection status')
        require(all(v==0 for v in out['counts'].values()) and out['primaryError'] is None and out['secondaryErrors']==[],'rejection no inferred provider')
        require(out['mode'] is None if out['validation']['status']=='SCHEMA_INVALID' else out['mode'] is not None,'raw mode trust')
        return True
    require(out['schema']==OBSERVATION_SCHEMA and out['mode'] in ('SYNTHETIC_FIXTURE','REAL_REQUEST'),'full observation arm')
    require(out['result'] in ('NO_GO','INFORMATION_ONLY','FAIL_EXPECTATION','NOT_ESTABLISHED','STOP_UNCONFIRMED'),'result enum')
    require(envelope is not None,'retained input required for output references')
    sources={s['id']:s for s in envelope['sources']}
    operations={o['id']:o for o in envelope['operations']}
    retained={}
    expected_count=fact_count=0
    seen=set()
    for op in out['operations']:
        _exact(op,{'operationId','kind','targetRef','mode','execution','expected','facts','comparisons','provenance','primaryError','secondaryErrors','reasonCodes'})
        require(op['operationId'] in operations and op['operationId'] not in seen,'output operation reference')
        seen.add(op['operationId'])
        request=operations[op['operationId']]
        require(op['kind']==request['kind'] and op['targetRef']==request['targetRef'] and op['mode']==envelope['mode'] and op['expected']==request['expected'],'bound operation expected identity')
        require(op['execution'] in ('NOT_RUN','ENTRY_OBSERVED','UNKNOWN'),'operation execution')
        require(all(r in REASONS for r in op['reasonCodes']),'operation reasons')
        validate_error_state(op['primaryError'],op['secondaryErrors'],envelope,op['operationId'])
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
    refs.extend([out['timing']['originRef'],out['stop']['ackSourceRef']])
    refs.extend(e['sourceRef'] for e in [out['primaryError']]+out['secondaryErrors'] if e is not None)
    require(all(ref is None or ref in retained for ref in refs),'no dangling output source')
    require(len(out['domains'])==7 and {d['domain'] for d in out['domains']}==set(DOMAINS),'seven named domains')
    for domain in out['domains']:
        _exact(domain,{'domain','name','identityRef','membershipReason','metrics','lifetime'})
        require(domain['lifetime'] in ('UNKNOWN','NOT_STARTED_OBSERVED','OWNED_COMPLETION_OBSERVED'),'no full-provider-stop claim')
        seen_metrics=set()
        for metric in domain['metrics']:
            _exact(metric,{'kind','value','unit','attribution','coverage','measuredAt','peak','reason'})
            require(metric['kind'] in ('HANDLE_COUNT','COMMIT_BYTES') and metric['kind'] not in seen_metrics,'domain metric')
            seen_metrics.add(metric['kind'])
            require(metric['unit']==('EXECUTIVE_TABLE_ENTRIES' if metric['kind']=='HANDLE_COUNT' else 'BYTES'),'metric unit')
            require(metric['attribution'] in ('ATTRIBUTED','SHARED_UNATTRIBUTABLE','UNKNOWN') and metric['coverage'] in ('SAMPLED_ONLY','UNKNOWN'),'metric informational')
            for k in ('value','peak'):
                if metric[k] is not None: _int(metric[k])
    _exact(out['timing'],{'originRef','requestCutoffMs','cancelTargetMs','lastElapsedMs','cancelElapsedMs','overshootMs','coverage'})
    require(out['timing']['requestCutoffMs']==25000 and out['timing']['cancelTargetMs']==30000,'fixed timing origin gates')
    for k in ('lastElapsedMs','cancelElapsedMs','overshootMs'):
        if out['timing'][k] is not None: _int(out['timing'][k],9007199254740991)
    _exact(out['stop'],{'requestStatus','ownedStatus','providerStatus','scope','ackSourceRef'})
    require(out['stop']['providerStatus']=='UNKNOWN' and out['stop']['scope']=='OWNED_INTERACTION_ONLY','stop limited scope')
    require(out['stop']['requestStatus'] in ('NOT_ATTEMPTED','ATTEMPTED','SENT','ERROR') and out['stop']['ownedStatus'] in ('NOT_ISSUED','COMPLETION_OBSERVED','ACK_OBSERVED','UNKNOWN'),'stop enums')
    require(out['stop']['ownedStatus']!='ACK_OBSERVED' or out['stop']['ackSourceRef'] is not None,'ACK trusted source required')
    evidence=out['evidence'];_exact(evidence,EVIDENCE_KEYS)
    require(evidence['ordinaryAllocatedBytes']==1032192 and evidence['terminalAllocatedBytes']==16384,'fixed allocations')
    for k in ('ordinaryReservedBytes','terminalReservedBytes','totalChargedBytes','confirmedPublishedBytes'):
        _int(evidence[k],1048576)
    require(evidence['ordinaryReservedBytes']<=1032192 and evidence['terminalReservedBytes']<=16384 and evidence['totalChargedBytes']==evidence['ordinaryReservedBytes']+evidence['terminalReservedBytes'],'separate charge predicate')
    require(evidence['confirmedPublishedBytes']<=evidence['totalChargedBytes'],'confirmed not charged')
    require(evidence['totalPublishedBytes'] is None or type(evidence['totalPublishedBytes']) is int and evidence['totalPublishedBytes']==evidence['confirmedPublishedBytes'],'publication exact or unknown')
    require(evidence['completeness'] in ('RETURNED_RECORDS_COMPLETE','EVIDENCE_INCOMPLETE') and evidence['writerState'] in ('NOT_STARTED','OPEN','SEALED','FAILED','PARTIAL') and type(evidence['truncated']) is bool,'evidence enums')
    return True
