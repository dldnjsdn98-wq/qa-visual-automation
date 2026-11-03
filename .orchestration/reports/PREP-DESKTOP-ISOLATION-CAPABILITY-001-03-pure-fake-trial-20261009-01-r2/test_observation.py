"""Finding001 full-output mutation oracles; all actual=null / NOT_RUN.

High, requested gpt-6.1-sol/high, actual unverified. No tests were executed
during static authoring. C wires run_tests(check); IDs use R001- exclusively.
Each mutation starts from a fresh complete output and changes one coordinate.
Unexpected exceptions are not accepted as a successful rejection oracle.
"""
from copy import deepcopy
from shared import (bounded_json, gap, CATALOGUE, OBSERVATION_SCHEMA,
                    REJECTION_SCHEMA)
from fixtures import envelope, source
from core import run_model, base_observation, evaluate_operation
from validation import rejection
from observation import validate_output, FULL_KEYS, REJECTION_KEYS


def _complete(kind='OBSERVER_ARCH_RESULT'):
    env=envelope(kind,'R001')
    return env,run_model(bounded_json(env,65536))


def _settled(env):
    # A supplied negative operation may be deliberately unsuitable for decode
    # admission. Construct its full modeled claim without altering its facts.
    result,status,loss=evaluate_operation(env['operations'][0],env['scenario']['results'][0],env)
    out=base_observation(env)
    out['operations']=[result]
    out['admission'].update(preparationStatus='MODEL_ADMITTED',reasons=deepcopy(result['reasonCodes']))
    out['execution']['modelState']='SEALED'
    out['counts']['modeledDispatch']=1
    out['stop']['ownedStatus']='COMPLETION_OBSERVED'
    out['timing'].update(lastElapsedMs=3,coverage='MODELED')
    out['gaps'].append(gap('PROVENANCE_UNVERIFIED','timing.originRef','03','Injected clock has no real clock attestation.'))
    out['primaryError']=deepcopy(result['primaryError'])
    out['secondaryErrors']=deepcopy(result['secondaryErrors'])
    out['result']=status
    if loss: out['evidence']['completeness']='EVIDENCE_INCOMPLETE'
    return env,out


def _negative(kind):
    env=envelope(fixture_id='R001-negative')
    result=env['scenario']['results'][0]
    if kind=='mismatch':
        next(f for f in result['facts'] if f['key']=='nativeMachine')['valueOrNull']=332
    elif kind=='null':
        result['facts'][0].update(status='OBSERVED_STOPPED',valueOrNull=None)
        result['reasonCodes']=['REQUIRED_UNKNOWN']
    elif kind=='denial':
        for fact in result['facts']: fact.update(status='ACCESS_DENIED',valueOrNull=None)
        result['reasonCodes']=['ACCESS_DENIED']
        result['primaryError']=dict(domain='PROVIDER',operationId='o:sample',codeKind='HRESULT',
                                   codeOrNull=-2147024891,categoryOrNull='PermissionDenied',
                                   messagePrefix='Access denied.',messageComplete=True,sourceRef='s:observed')
    elif kind=='stale':
        env['sources'][0]['validUntil']='2026-10-05T00:00:00.5Z'
        result['provenance']=deepcopy(env['sources'])
    elif kind=='guest-unqualified':
        env=envelope('GUEST_EFFECTIVE_RESULT','R001-negative')
        env['guest']=None
    else:
        raise ValueError('Unknown finite negative case')
    return _settled(env)


def _rejection(status='SCHEMA_INVALID'):
    codes=['SCHEMA_INVALID'] if status=='SCHEMA_INVALID' else ['MISSING_TARGET','MISSING_LICENSE']
    gaps=[gap(code,'operations','03','Supplied negative input cannot be admitted.') for code in codes]
    out=rejection(dict(status=status,inputRef=None,gaps=gaps),
                  mode=None if status=='SCHEMA_INVALID' else 'REAL_REQUEST')
    # Both rejection arms are legitimate even when an envelope is retained.
    return envelope(),out


def _at(out,path):
    for key in path: out=out[key]
    return out


def _mutation(factory,path,value=None,remove=False,append=False):
    env,out=factory()
    container=_at(out,path[:-1])
    key=path[-1]
    if remove:
        if type(container) is list: container.pop(key)
        else: del container[key]
    elif append:
        container[key].append(deepcopy(value))
    else:
        container[key]=deepcopy(value)
    try:
        validate_output(out,env)
    except ValueError:
        return 'REJECTED'
    return 'ACCEPTED'


def run_tests(check):
    def mutate(case_id,path,value=None,remove=False,append=False,factory=_complete):
        check('R001-'+case_id,'REJECTED',
              lambda:_mutation(factory,path,value,remove,append))

    for kind in ('OBSERVER_ARCH_RESULT','GUEST_EFFECTIVE_RESULT','MANAGEMENT_DOMAIN_RESULT'):
        def original(kind=kind):
            env,out=_complete(kind)
            op=out['operations'][0]
            return (validate_output(out,env),out['schema'],out['result'],
                    out['counts']['modeledDispatch'],len(out['operations']),
                    op['facts']==env['scenario']['results'][0]['facts'],
                    set(f['key'] for f in op['facts'])==set(CATALOGUE[kind]),
                    op['comparisons']==[dict(key=e['key'],outcome='MATCH') for e in op['expected']])
        check('R001-original-'+kind,(True,OBSERVATION_SCHEMA,'INFORMATION_ONLY',1,1,True,True,True),original)
    for kind,status in (('mismatch','FAIL_EXPECTATION'),('null','NOT_ESTABLISHED'),
                        ('denial','NOT_ESTABLISHED'),('stale','NOT_ESTABLISHED'),
                        ('guest-unqualified','NOT_ESTABLISHED')):
        def original_negative(kind=kind):
            env,out=_negative(kind)
            return validate_output(out,env),out['result']
        check('R001-original-negative-'+kind,(True,status),original_negative)
        mutate('negative-'+kind+'-forged-information',('result',),'INFORMATION_ONLY',
               factory=lambda kind=kind:_negative(kind))
    for status in ('SCHEMA_INVALID','MISSING_INPUT'):
        def valid_rejection(status=status):
            env,out=_rejection(status)
            return validate_output(out),validate_output(out,env),out['schema'],out['result']
        check('R001-original-rejection-'+status,(True,True,REJECTION_SCHEMA,'NO_GO'),valid_rejection)

    # Every top-level/operation key: independent omission and malformed value.
    for key in sorted(FULL_KEYS):
        mutate('full-omit-'+key,(key,),remove=True)
        mutate('full-malformed-'+key,(key,),{} if key=='primaryError' else None)
    operation_bad=dict(operationId='o:absent',kind='HOST_VERSION_RESULT',targetRef='t:absent',
                       mode='REAL_REQUEST',execution='UNKNOWN',expected=[],facts=[],comparisons=[],
                       provenance=[],primaryError={},secondaryErrors=None,reasonCodes=['BOGUS'])
    for key,bad in operation_bad.items():
        mutate('operation-omit-'+key,('operations',0,key),remove=True)
        mutate('operation-malformed-'+key,('operations',0,key),bad)
    check('R001-operation-duplicate','REJECTED',_duplicate_operation)
    mutate('operation-extra-key',('operations',0,'extra'),False)

    # Required cells and all typed cell members, including zero-vs-boolean.
    for kind in ('OBSERVER_ARCH_RESULT','GUEST_EFFECTIVE_RESULT','MANAGEMENT_DOMAIN_RESULT'):
        for index,key in enumerate(CATALOGUE[kind]):
            mutate('fact-omit-'+kind+'-'+key,('operations',0,'facts',index),remove=True,
                   factory=lambda kind=kind:_complete(kind))
    for key,bad in dict(key='bogus',type='BOOL',status='BOGUS',valueOrNull=True,sourceRef='s:absent').items():
        mutate('fact-field-omit-'+key,('operations',0,'facts',0,key),remove=True)
        mutate('fact-field-malformed-'+key,('operations',0,'facts',0,key),bad)
    mutate('fact-extra-key',('operations',0,'facts',0,'extra'),False)
    mutate('fact-duplicate-key',('operations',0,'facts',1,'key'),'processMachine')
    mutate('fact-valid-but-not-supplied',('operations',0,'facts',0,'valueOrNull'),1)
    for key,bad in dict(key='processMachine',type='BOOL',value=True,sourceRef='s:observed',requirement='BOGUS').items():
        mutate('expected-field-omit-'+key,('operations',0,'expected',0,key),remove=True)
        mutate('expected-field-malformed-'+key,('operations',0,'expected',0,key),bad)
    mutate('expected-extra-key',('operations',0,'expected',0,'extra'),False)
    mutate('comparison-omit-cell',('operations',0,'comparisons',0),remove=True)
    for key,bad in dict(key='processMachine',outcome='BOGUS').items():
        mutate('comparison-field-omit-'+key,('operations',0,'comparisons',0,key),remove=True)
        mutate('comparison-field-malformed-'+key,('operations',0,'comparisons',0,key),bad)
    mutate('comparison-extra-key',('operations',0,'comparisons',0,'extra'),False)
    mutate('comparison-duplicate',('operations',0,'comparisons'),dict(key='nativeMachine',outcome='MATCH'),append=True)
    for outcome in ('MISMATCH','UNESTABLISHED','NOT_APPLICABLE'):
        mutate('comparison-unjustified-'+outcome,('operations',0,'comparisons',0,'outcome'),outcome)
    for kind in ('mismatch','denial','stale','guest-unqualified'):
        mutate('comparison-forged-MATCH-'+kind,('operations',0,'comparisons',0,'outcome'),'MATCH',
               factory=lambda kind=kind:_negative(kind))
    for result in ('NO_GO','FAIL_EXPECTATION','NOT_ESTABLISHED','STOP_UNCONFIRMED'):
        mutate('aggregate-unjustified-'+result,('result',),result)

    for key in ('preparationActivationSha256','baseSpecSha256','amendmentSha256',
                'reviewSha256','executionGrantSha256','inputEnvelopeSha256','implementationSha256'):
        mutate('pin-omit-'+key,('pins',key),remove=True)
        mutate('pin-malformed-'+key,('pins',key),'not-a-sha256')
        if key not in ('inputEnvelopeSha256','implementationSha256'):
            mutate('pin-not-retained-'+key,('pins',key),'f'*64)
    mutate('pin-extra-key',('pins','extra'),None)
    mutate('full-missing-origin-gap',('gaps',),[])

    # Full/rejection gap records: every member is required and bounded.
    for arm,factory,path in (('full',_complete,('gaps',0)),
                              ('schema-rejection',_rejection,('validation','gaps',0)),
                              ('missing-rejection',lambda:_rejection('MISSING_INPUT'),('validation','gaps',0))):
        mutate(arm+'-empty-gap',path,{},factory=factory)
        for key,bad in dict(code='BOGUS',field='',owner='BOGUS',reason=1).items():
            mutate(arm+'-gap-omit-'+key,path+(key,),remove=True,factory=factory)
            mutate(arm+'-gap-malformed-'+key,path+(key,),bad,factory=factory)
        mutate(arm+'-gap-extra-key',path+('extra',),False,factory=factory)
        mutate(arm+'-gap-overlong-field',path+('field',),'x'*129,factory=factory)
        mutate(arm+'-gap-overlong-reason',path+('reason',),'x'*1025,factory=factory)
    for key in sorted(REJECTION_KEYS):
        mutate('rejection-omit-'+key,(key,),remove=True,factory=_rejection)
        bad={} if key in ('mode','primaryError','inputEnvelopeSha256') else None
        mutate('rejection-malformed-'+key,(key,),bad,factory=_rejection)
    for key,bad in dict(status='BOGUS',inputRef='input:0',gaps=[]).items():
        mutate('rejection-validation-omit-'+key,('validation',key),remove=True,factory=_rejection)
        mutate('rejection-validation-malformed-'+key,('validation',key),bad,factory=_rejection)
    mutate('rejection-wrong-schema-code',('validation','gaps',0,'code'),'MISSING_TARGET',factory=_rejection)
    mutate('rejection-wrong-admission-reasons',('admission','reasons'),[],factory=_rejection)
    mutate('missing-rejection-wrong-mode',('mode',),None,factory=lambda:_rejection('MISSING_INPUT'))

    domain_bad=dict(domain='BOGUS',name='',identityRef='t:absent',membershipReason=1,metrics=None,lifetime='STOPPED')
    for key,bad in domain_bad.items():
        mutate('domain-omit-'+key,('domains',0,key),remove=True)
        mutate('domain-malformed-'+key,('domains',0,key),bad)
    mutate('domain-extra-key',('domains',0,'extra'),False)
    mutate('domain-duplicate',('domains',1,'domain'),'LAUNCHER')
    mutate('domain-omit-participant',('domains',0),remove=True)
    mutate('domain-unbound-lifetime',('domains',0,'lifetime'),'OWNED_COMPLETION_OBSERVED')
    mutate('domain-unbound-reason',('domains',0,'membershipReason'),'')
    mutate('domain-wrong-retained-participant',('domains',0,'identityRef'),'t:subject')
    mutate('domain-wrong-target-kind',('domains',0,'identityRef'),'t:subject',
           factory=lambda:_complete('GUEST_EFFECTIVE_RESULT'))
    metric_bad=dict(kind='BOGUS',value=True,unit='BYTES',attribution='BOGUS',coverage='BOGUS',
                    measuredAt='2026-02-30T00:00:00Z',peak=-1,reason=1)
    for key,bad in metric_bad.items():
        mutate('metric-omit-'+key,('domains',0,'metrics',0,key),remove=True)
        mutate('metric-malformed-'+key,('domains',0,'metrics',0,key),bad)
    mutate('metric-extra-key',('domains',0,'metrics',0,'extra'),False)
    mutate('metric-duplicate',('domains',0,'metrics',1,'kind'),'HANDLE_COUNT')

    for object_name,bads in (
        ('counts',dict(modeledDispatch=True,realDispatch=1,cancelAttempts=2,realCancelAttempts=1,confirmationPolls=1)),
        ('execution',dict(modelState='BOGUS',realState='ACTIVE')),
        ('admission',dict(preparationStatus='BOGUS',realStatus='GO',reasons=None)),
        ('timing',dict(originRef='s:absent',requestCutoffMs=True,cancelTargetMs=29999,
                       lastElapsedMs=-1,cancelElapsedMs=True,overshootMs=1,coverage='BOGUS')),
        ('stop',dict(requestStatus='SENT',ownedStatus='BOGUS',providerStatus='STOPPED',
                     scope='FULL_PROVIDER',ackSourceRef='s:absent')),
        ('evidence',dict(completeness='BOGUS',ordinaryAllocatedBytes=True,terminalAllocatedBytes=0,
                         ordinaryReservedBytes=-1,terminalReservedBytes=16385,totalChargedBytes=1,
                         confirmedPublishedBytes=1,totalPublishedBytes=1,rawSourceBytes=True,
                         omittedBytes=-1,truncated=1,writerState='BOGUS'))):
        for key,bad in bads.items():
            mutate(object_name+'-omit-'+key,(object_name,key),remove=True)
            mutate(object_name+'-malformed-'+key,(object_name,key),bad)
        mutate(object_name+'-extra-key',(object_name,'extra'),False)
    mutate('dispatch-count-missing-operation',('counts','modeledDispatch'),0)
    mutate('information-with-active-execution',('execution','modelState'),'ACTIVE')
    mutate('information-with-records-only-admission',('admission','preparationStatus'),'RECORDS_VALIDATED')
    mutate('information-with-incomplete-evidence',('evidence','completeness'),'EVIDENCE_INCOMPLETE')
    mutate('complete-with-truncation',('evidence','truncated'),True)
    mutate('complete-with-failed-writer',('evidence','writerState'),'FAILED')
    mutate('clock-observed-without-source',('timing','coverage'),'OBSERVED')
    mutate('clock-malformed-reference-object',('timing','originRef'),{})
    mutate('ACK-malformed-reference-array',('stop','ackSourceRef'),[])
    for reason in ('CONTROL_ERROR','BINDING_ERROR','CLOCK_ERROR','CANCEL_TIMING_ERROR','WRITER_ERROR','EVIDENCE_INCOMPLETE'):
        mutate('information-with-fatal-reason-'+reason,('admission','reasons'),[reason])

    for index,label in ((0,'expected'),(1,'observed')):
        mutate('provenance-omit-'+label,('operations',0,'provenance',index),remove=True)
    mutate('provenance-changed-source',('operations',0,'provenance',0,'sha256'),'f'*64)
    mutate('provenance-extra-source-key',('operations',0,'provenance',0,'extra'),False)
    source_bad=dict(id='s:absent',mode='REAL_REQUEST',sourceKind='BOGUS',issuer=1,
                    documentRef='wrong',sha256='bad',subjectRef='t:absent',coverageKeys=None,
                    versionRef='wrong',observedAt='invalid',validUntil='invalid',validity='BOGUS',fixtureId='wrong')
    for key,bad in source_bad.items():
        mutate('provenance-field-omit-'+key,('operations',0,'provenance',0,key),remove=True)
        mutate('provenance-field-malformed-'+key,('operations',0,'provenance',0,key),bad)
    error_bad=dict(domain='BOGUS',operationId='o:absent',codeKind='BOGUS',codeOrNull=True,
                   categoryOrNull=1,messagePrefix=1,messageComplete=1,sourceRef='s:absent')
    for key,bad in error_bad.items():
        mutate('operation-error-omit-'+key,('operations',0,'primaryError',key),remove=True,
               factory=lambda:_negative('denial'))
        mutate('operation-error-malformed-'+key,('operations',0,'primaryError',key),bad,
               factory=lambda:_negative('denial'))
        mutate('top-error-omit-'+key,('primaryError',key),remove=True,factory=lambda:_negative('denial'))
        mutate('top-error-malformed-'+key,('primaryError',key),bad,factory=lambda:_negative('denial'))
    mutate('denial-lost-top-primary',('primaryError',),None,factory=lambda:_negative('denial'))
    mutate('denial-lost-admission-reason',('admission','reasons'),[],factory=lambda:_negative('denial'))
    mutate('guest-canonical-qualification-source-omitted',('operations',0,'provenance',2),remove=True,
           factory=lambda:_complete('GUEST_EFFECTIVE_RESULT'))
    check('R001-exact-extra-retained-provenance',True,_extra_provenance)
    check('R001-domain-qualified-retained-participant',True,_bound_domain)
    check('R001-issued-completion-after-cutoff',(True,'INFORMATION_ONLY',True,None,1),_cutoff_completion)
    check('R001-honest-management-null',(True,'INFORMATION_ONLY',None,'UNKNOWN'),_management_null)
    check('R001-active-unestablished-observation',True,_active_unestablished)
    _residual003_tests(check)


def _residual003_claim(source_kind):
    """Independently claim MATCH, never derive it from producer evaluation.

    base_observation supplies only the common empty observation scaffold;
    operation facts/provenance are copied from input, comparisons and aggregate
    are explicit positive claims. Medium/sol-medium requested, actual unverified;
    residual003 actual=null/status NOT_RUN. No authoring-time execution.
    """
    from test_core import residual003_guest
    _,env=residual003_guest(source_kind)
    out=base_observation(env)
    operation=deepcopy(env['scenario']['results'][0])
    operation['comparisons']=[dict(key=e['key'],outcome='MATCH') for e in env['operations'][0]['expected']]
    operation['provenance']=deepcopy(env['sources'])
    operation['reasonCodes']=[]
    out['operations']=[operation]
    out['admission'].update(preparationStatus='MODEL_ADMITTED',reasons=[])
    out['execution']['modelState']='SEALED'
    out['counts']['modeledDispatch']=1
    out['stop']['ownedStatus']='COMPLETION_OBSERVED'
    out['timing'].update(lastElapsedMs=3,coverage='MODELED')
    out['gaps'].append(gap('PROVENANCE_UNVERIFIED','timing.originRef','03','Injected clock has no real clock attestation.'))
    out['result']='INFORMATION_ONLY'
    return env,out


def _residual003_tests(check):
    def forged():
        env,out=_residual003_claim('DECLARATION')
        try:
            validate_output(out,env)
        except ValueError as error:
            return type(error).__name__,str(error)
        return 'ACCEPTED',None
    check('R003-residual-observation-forged-positive',
          ('ValueError','canonical operation comparisons'),forged)
    for source_kind in ('API_OBSERVATION','CERTIFICATE'):
        def positive(source_kind=source_kind):
            env,out=_residual003_claim(source_kind)
            operation=out['operations'][0]
            return (validate_output(out,env),out['schema'],out['result'],
                    out['counts']['modeledDispatch'],len(out['operations']),
                    operation['facts']==env['scenario']['results'][0]['facts'],
                    operation['provenance']==env['sources'],env['sources'][0]['sourceKind'])
        check('R003-residual-observation-positive-'+source_kind,
              (True,OBSERVATION_SCHEMA,'INFORMATION_ONLY',1,1,True,True,'DECLARATION'),positive)


def _duplicate_operation():
    env,out=_complete()
    out['operations'].append(deepcopy(out['operations'][0]))
    try:
        validate_output(out,env)
    except ValueError:
        return 'REJECTED'
    return 'ACCEPTED'


def _extra_provenance():
    env=envelope(fixture_id='R001-extra')
    env['sources'].append(source('s:extra','t:subject',['clockOrigin'],'R001-extra'))
    out=run_model(bounded_json(env,65536))
    return validate_output(out,env) and env['sources'][-1] in out['operations'][0]['provenance']


def _bound_domain():
    env,out=_complete('MANAGEMENT_DOMAIN_RESULT')
    domain=next(d for d in out['domains'] if d['domain']=='PROVIDER')
    domain.update(name='fixture-subject',identityRef='t:subject')
    return validate_output(out,env)


def _cutoff_completion():
    env=envelope(fixture_id='R001-cutoff')
    env['scenario']['events'][2]['timeMs']=25001
    env['scenario']['events'][3]['timeMs']=25002
    out=run_model(bounded_json(env,65536))
    return (validate_output(out,env),out['result'],'REQUEST_CUTOFF' in out['admission']['reasons'],
            out['primaryError'],out['counts']['modeledDispatch'])


def _management_null():
    env,out=_complete('MANAGEMENT_DOMAIN_RESULT')
    peak=next(f for f in out['operations'][0]['facts'] if f['key']=='peak')
    return validate_output(out,env),out['result'],peak['valueOrNull'],peak['status']


def _active_unestablished():
    env,out=_complete()
    out['execution']['modelState']='ACTIVE'
    out['result']='NOT_ESTABLISHED'
    return validate_output(out,env)
