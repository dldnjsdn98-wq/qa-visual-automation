"""Distinct operation and integrated supplied-fixture risks."""
from copy import deepcopy
from shared import bounded_json, capture_error, DOMAINS, CATALOGUE, utc_order
from fixtures import envelope, empty, source
from core import evaluate_operation, run_model, terminal_summary, preflight_worst_case, publish_model
from ledger import preflight_terminal
from observation import validate_output

def evaluate(env):
    return evaluate_operation(env['operations'][0],env['scenario']['results'][0],env)

def guest_change(key,value=None,status='OBSERVED',source_kind=None):
    env=envelope('GUEST_EFFECTIVE_RESULT','O02-O03')
    fact=next(f for f in env['scenario']['results'][0]['facts'] if f['key']==key)
    fact.update(valueOrNull=value,status=status)
    if value is None:
        env['scenario']['results'][0]['reasonCodes']=['REQUIRED_UNKNOWN']
    if source_kind:
        env['sources'][1]['sourceKind']=source_kind
        env['scenario']['results'][0]['provenance'][1]['sourceKind']=source_kind
    return env

def temporal_fixture(actual_stamp, expected_stamp='2026-10-05T00:00:00Z', expiry='2026-10-06T00:00:00Z'):
    env=envelope(fixture_id='R004-R005')
    env['sources'][0].update(observedAt=expected_stamp,validUntil=expiry)
    actual=deepcopy(env['sources'][1])
    actual.update(id='s:fact',documentRef='doc:fact',observedAt=actual_stamp)
    env['sources'].append(actual)
    next(f for f in env['scenario']['results'][0]['facts'] if f['key']=='nativeMachine')['sourceRef']='s:fact'
    env['scenario']['results'][0]['provenance']=deepcopy(env['sources'])
    return env

def run_tests(check):
    env=envelope()
    check('O01-zero-is-observed',('INFORMATION_ONLY',0,'OBSERVED','NOT_WOW64',None,[]),lambda:(lambda v:(v[1],v[0]['facts'][0]['valueOrNull'],v[0]['facts'][0]['status'],v[0]['facts'][2]['valueOrNull'],v[0]['primaryError'],v[0]['secondaryErrors']))(evaluate(env)))
    check('O02-preserve-vcpu-mismatch',(3,'MISMATCH','FAIL_EXPECTATION'),lambda:(lambda v:(next(f['valueOrNull'] for f in v[0]['facts'] if f['key']=='vCpu'),next(c['outcome'] for c in v[0]['comparisons'] if c['key']=='vCpu'),v[1]))(evaluate(guest_change('vCpu',3))))
    check('O03-unknown-channel',(None,'UNKNOWN','NOT_ESTABLISHED'),lambda:(lambda v:(next(f['valueOrNull'] for f in v[0]['facts'] if f['key']=='socketBroker'),next(f['status'] for f in v[0]['facts'] if f['key']=='socketBroker'),v[1]))(evaluate(guest_change('socketBroker',None,'UNKNOWN'))))
    check('O03-declared-never-effective','NOT_ESTABLISHED',lambda:evaluate(guest_change('network',False,'DECLARED_ONLY','DECLARATION'))[1])
    check('O03-planned-unobserved',(None,'NOT_CREATED_UNOBSERVED','UNESTABLISHED','NOT_ESTABLISHED'),lambda:(lambda v:(next(f['valueOrNull'] for f in v[0]['facts'] if f['key']=='vCpu'),next(f['status'] for f in v[0]['facts'] if f['key']=='vCpu'),next(c['outcome'] for c in v[0]['comparisons'] if c['key']=='vCpu'),v[1]))(evaluate(guest_change('vCpu',None,'NOT_CREATED_UNOBSERVED'))))
    check('O04-metadata-not-entitlement',('NOT_ESTABLISHED',True,True),lambda:(lambda v:(v[1],'MISSING_LICENSE' in v[0]['reasonCodes'],'MISSING_EXPECTED_SOURCE' in v[0]['reasonCodes']))(evaluate(envelope('IMAGE_METADATA_RESULT','O04'))))
    def denied():
        env=envelope()
        for f in env['scenario']['results'][0]['facts']:
            f.update(status='ACCESS_DENIED',valueOrNull=None)
        error=dict(domain='PROVIDER',operationId='o:sample',codeKind='HRESULT',codeOrNull=-2147024891,categoryOrNull='PermissionDenied',messagePrefix='Access denied.',messageComplete=True,sourceRef='s:observed')
        env['scenario']['results'][0]['primaryError']=error
        env['scenario']['results'][0]['reasonCodes']=['ACCESS_DENIED']
        result,status,incomplete=evaluate(env)
        return result['primaryError']['codeOrNull'],status,incomplete,{f['status'] for f in result['facts']},result['comparisons'][0]['outcome']
    check('O05-denial-not-absence',(-2147024891,'NOT_ESTABLISHED',False,{'ACCESS_DENIED'},'UNESTABLISHED'),denied)
    check('O06-honest-management-unknown',('INFORMATION_ONLY',False,47,None),lambda:(lambda v:(v[1],v[2],next(f['valueOrNull'] for f in v[0]['facts'] if f['key']=='value'),next(f['valueOrNull'] for f in v[0]['facts'] if f['key']=='peak')))(evaluate(envelope('MANAGEMENT_DOMAIN_RESULT','O06'))))
    def incomplete():
        env=envelope()
        env['scenario']['results'][0]['facts'][0].update(status='TRUNCATED_OUTPUT',valueOrNull=None)
        env['scenario']['results'][0]['reasonCodes']=['EVIDENCE_INCOMPLETE']
        result,status,loss=evaluate(env)
        return status,loss,'EVIDENCE_INCOMPLETE' in result['reasonCodes']
    check('E04-core-truncated-source',('NOT_ESTABLISHED',True,True),incomplete)
    def malformed():
        env=envelope()
        env['scenario']['results'][0]['facts'].pop()
        try:
            evaluate(env)
        except ValueError:
            return True
        return False
    check('O05-empty-malformed-not-absence',True,malformed)
    def reused():
        env=envelope()
        env['operations'][0]['expected'][0]['sourceRef']='s:observed'
        env['scenario']['results'][0]['expected']=deepcopy(env['operations'][0]['expected'])
        v=evaluate(env)
        return v[1],'EXPECTED_OBSERVED_SOURCE_REUSE' in v[0]['reasonCodes']
    check('I03-core-source-reuse',('NOT_ESTABLISHED',True),reused)
    def source_gap():
        env=envelope('GUEST_EFFECTIVE_RESULT','coverage')
        env['sources'][1]['coverageKeys'].remove('deviceRedirect')
        env['scenario']['results'][0]['provenance'][1]['coverageKeys'].remove('deviceRedirect')
        return evaluate(env)[1]
    check('O03-effective-coverage-not-defaulted','NOT_ESTABLISHED',source_gap)
    def retained():
        env=envelope()
        v=evaluate(env)[0]
        return v['expected']==env['operations'][0]['expected'],v['provenance']==env['sources'],set(v)
    check('O01-complete-scoped-output',(True,True,{'operationId','kind','targetRef','mode','execution','expected','facts','comparisons','provenance','primaryError','secondaryErrors','reasonCodes'}),retained)
    def full():
        out=run_model(bounded_json(envelope(),65536))
        return out['schema'],out['result'],out['counts'],out['executionGo'],[d['domain'] for d in out['domains']],len(preflight_terminal(terminal_summary(out)))<=16384
    check('O01-integrated-full-model',('q0-management-observation/3','INFORMATION_ONLY',dict(modeledDispatch=1,realDispatch=0,cancelAttempts=0,realCancelAttempts=0,confirmationPolls=0),False,list(DOMAINS),True),full)
    check('I01-integrated-rejection',(None,'q0-management-rejection/1','NO_GO',0),lambda:(lambda o:(o['mode'],o['schema'],o['result'],o['counts']['modeledDispatch']))(run_model(b'{"schema":')))
    check('I02-integrated-real-missing',('REAL_REQUEST','q0-management-rejection/1','NO_GO',0,False),lambda:(lambda o:(o['mode'],o['schema'],o['result'],o['counts']['realDispatch'],o['executionGo']))(run_model(bounded_json(empty('REAL_REQUEST'),65536))))
    def output_schema():
        env=envelope()
        return validate_output(run_model(bounded_json(env,65536)),env),validate_output(run_model(b'{"schema":'))
    check('r2-output-union-schema',(True,True),output_schema)
    def invalid_real_count():
        env=envelope();out=run_model(bounded_json(env,65536));out['counts']['realDispatch']=1
        return capture_error(lambda:validate_output(out,env))
    check('r2-output-reject-fabricated-real-count','ValueError',invalid_real_count)
    check('E03-integrated-worstcase-preflight',True,lambda:preflight_worst_case(run_model(bounded_json(envelope(),65536)))<=16384)
    def published():
        import json
        env=envelope();out=run_model(bounded_json(env,65536));calls=[]
        def sink(raw):
            calls.append(raw)
            return 'COMPLETE',len(raw)
        settled=publish_model(out,env,sink)
        terminal=json.loads(calls[-1])
        return len(calls),settled['ordinaryComplete'],settled['terminalComplete'],terminal['evidence']['totalPublishedBytes'],terminal['evidence']['confirmedPublishedBytes']==sum(map(len,calls[:-1])),settled['settledEvidence']['confirmedPublishedBytes']==sum(map(len,calls)),settled['settledEvidence']['totalChargedBytes']==sum(map(len,calls)),json.loads(calls[0])==env
    check('E02-integrated-publisher-no-self-confirm',(3,True,True,None,True,True,True,True),published)
    def dead_publisher():
        env=envelope();out=run_model(bounded_json(env,65536));calls=[]
        def sink(raw):
            calls.append(len(raw))
            return 'UNCERTAIN',0
        result=publish_model(out,env,sink)
        return len(calls),result['ordinaryComplete'],result['terminalComplete'],result['settledEvidence']['totalPublishedBytes'],result['settledEvidence']['totalChargedBytes']==calls[0]
    check('E03-integrated-dead-no-fallback',(1,False,False,None,True),dead_publisher)
    def late_return():
        env=envelope()
        env['scenario']['events'][2]['event']='SEAL'
        env['scenario']['events'][2]['operationId']=None
        env['scenario']['events'][2]['resultRef']=None
        env['scenario']['events'][3].update(event='RESULT_RETURN',operationId='o:sample',resultRef='o:sample')
        out=run_model(bounded_json(env,65536))
        return out['counts']['modeledDispatch'],len(out['operations']),out['result']
    check('T06-integrated-no-result-after-seal',(1,0,'STOP_UNCONFIRMED'),late_return)
    def qualified_ack():
        env=envelope()
        env['bindingSubjects']=[dict(id='t:interaction',kind='OWNED_INTERACTION',identity='fixture-owned')]
        src=source('s:owned','t:interaction',['interactionIdentity','cancelBinding','ownedAck'],'O01')
        env['sources'].append(src)
        env['bindingRecords']=[dict(id='b:owned',mode='SYNTHETIC_FIXTURE',kind='QUALIFICATION',subjectRef='t:interaction',sourceRef='s:owned',status='QUALIFIED',coverageKeys=['interactionIdentity','cancelBinding'],role='OWNED_INTERACTION')]
        events=env['scenario']['events'][:2]
        for seq,name,time,op,ref in [(2,'CANCEL_TARGET',30000,None,None),(3,'OWNED_ACK',30000,None,None),(4,'RESULT_RETURN',30001,'o:sample','o:sample'),(5,'SEAL',30002,None,None)]:
            events.append(dict(sequence=seq,timeMs=time,event=name,operationId=op,resultRef=ref,interactionRef='b:owned' if name in ('CANCEL_TARGET','OWNED_ACK') else None))
        env['scenario']['events']=events
        out=run_model(bounded_json(env,65536))
        return out['stop']['ownedStatus'],out['stop']['ackSourceRef'],out['stop']['providerStatus'],out['counts']['cancelAttempts'],out['counts']['confirmationPolls'],validate_output(out,env)
    check('T04-integrated-bound-ACK-source',('ACK_OBSERVED','s:owned','UNKNOWN',1,0,True),qualified_ack)
    _correction_tests(check)
    _residual003_tests(check)


def residual003_guest(source_kind='API_OBSERVATION'):
    """Residual003 only: one qualification field; supplied facts stay intact.

    Medium, requested gpt-6.1-sol/medium, actual unverified. Authored only;
    all residual003 checks have actual=null/status NOT_RUN until execution.
    """
    baseline=envelope('GUEST_EFFECTIVE_RESULT','residual003')
    candidate=deepcopy(baseline)
    candidate['sources'][2]['sourceKind']=source_kind
    return baseline,candidate


def _residual003_tests(check):
    def direct():
        baseline,env=residual003_guest('DECLARATION')
        snapshot=deepcopy(env)
        restored=deepcopy(env)
        restored['sources'][2]['sourceKind']='API_OBSERVATION'
        result,status,loss=evaluate(env)
        supplied=baseline['scenario']['results'][0]
        return (status,loss,result['reasonCodes'],
                result['comparisons']==[dict(key=e['key'],outcome='UNESTABLISHED') for e in env['operations'][0]['expected']],
                result['facts']==supplied['facts'],result['expected']==supplied['expected'],
                result['provenance']==env['sources'],
                {k:v for k,v in result['provenance'][2].items() if k!='sourceKind'}==
                {k:v for k,v in baseline['sources'][2].items() if k!='sourceKind'},
                result['operationId']==supplied['operationId'] and result['targetRef']==supplied['targetRef'],
                restored==baseline,env==snapshot)
    check('R003-residual-core-declaration-direct',
          ('NOT_ESTABLISHED',False,['DECLARATION_ONLY'],True,True,True,True,True,True,True,True),direct)
    def integrated():
        _,env=residual003_guest('DECLARATION')
        out=run_model(bounded_json(env,65536))
        return (out['schema'],out['validation']['status'],out['result'],
                out['counts']['modeledDispatch'],out['counts']['realDispatch'],
                [(g['code'],g['field'],g['owner']) for g in out['validation']['gaps']],
                out['admission']['reasons'],out['executionGo'],validate_output(out,env))
    check('R003-residual-core-declaration-predispatch',
          ('q0-management-rejection/1','MISSING_INPUT','NO_GO',0,0,
           [('DECLARATION_ONLY','guest.configurationRef','ENVIRONMENT')],['DECLARATION_ONLY'],False,True),integrated)
    for source_kind in ('API_OBSERVATION','CERTIFICATE'):
        def positive(source_kind=source_kind):
            _,env=residual003_guest(source_kind)
            result,status,loss=evaluate(env)
            out=run_model(bounded_json(env,65536))
            return (status,loss,result['reasonCodes'],
                    result['comparisons']==[dict(key=e['key'],outcome='MATCH') for e in env['operations'][0]['expected']],
                    result['facts']==env['scenario']['results'][0]['facts'],result['provenance']==env['sources'],
                    env['sources'][0]['sourceKind'],out['schema'],out['result'],
                    out['counts']['modeledDispatch'],len(out['operations']),validate_output(out,env))
        check('R003-residual-core-positive-'+source_kind,
              ('INFORMATION_ONLY',False,[],True,True,True,'DECLARATION',
               'q0-management-observation/3','INFORMATION_ONLY',1,1,True),positive)


def _correction_tests(check):
    for status in ('OBSERVED_STOPPED','UNKNOWN'):
        def required_null(status=status):
            env=envelope()
            fact=env['scenario']['results'][0]['facts'][0]
            fact.update(status=status,valueOrNull=None)
            env['scenario']['results'][0]['reasonCodes']=['REQUIRED_UNKNOWN']
            evaluated,aggregate,_=evaluate(env)
            retained=next(f for f in evaluated['facts'] if f['key']=='processMachine')
            return aggregate,retained==fact,'REQUIRED_UNKNOWN' in evaluated['reasonCodes'],evaluated['provenance']==env['sources']
        check('R002-required-null-'+status,('NOT_ESTABLISHED',True,True,True),required_null)
    def zero():
        result,status,_=evaluate(envelope())
        return status,result['facts'][0]['valueOrNull'],'REQUIRED_UNKNOWN' in result['reasonCodes']
    check('R002-required-zero-available',('INFORMATION_ONLY',0,False),zero)
    def missing_guest():
        env=envelope('GUEST_EFFECTIVE_RESULT','R003');env['guest']=None
        result,status,_=evaluate(env)
        return status,'MISSING_TARGET' in result['reasonCodes'],{c['outcome'] for c in result['comparisons']}
    check('R003-core-selected-missing',('NOT_ESTABLISHED',True,{'UNESTABLISHED'}),missing_guest)
    for label,stamp,wanted in (
        ('after-expiry','2026-10-05T00:00:20Z',('NOT_ESTABLISHED','UNESTABLISHED',True)),
        ('at-expiry','2026-10-05T00:00:10Z',('NOT_ESTABLISHED','UNESTABLISHED',True)),
        ('in-window','2026-10-05T00:00:02Z',('INFORMATION_ONLY','MATCH',False)),
    ):
        def fact_time(stamp=stamp):
            result,status,_=evaluate(temporal_fixture(stamp,expiry='2026-10-05T00:00:10Z'))
            return status,result['comparisons'][0]['outcome'],'STALE_EVIDENCE' in result['reasonCodes']
        check('R004-core-fact-'+label,wanted,fact_time)
    def wrong_source_subject():
        env=temporal_fixture('2026-10-05T00:00:02Z')
        target=deepcopy(env['targets'][0]);target['id']='t:other';env['targets'].append(target)
        env['sources'][-1]['subjectRef']='t:other'
        env['scenario']['results'][0]['provenance']=deepcopy(env['sources'])
        result,status,_=evaluate(env)
        return status,'TARGET_MISMATCH' in result['reasonCodes'],result['comparisons'][0]['outcome']
    check('R004-core-fact-provenance-subject',('NOT_ESTABLISHED',True,'UNESTABLISHED'),wrong_source_subject)
    for label,expected,actual,wanted in (
        ('fraction-after','2026-10-05T00:00:00Z','2026-10-05T00:00:00.1Z',('INFORMATION_ONLY','MATCH')),
        ('fraction-before','2026-10-05T00:00:00.1Z','2026-10-05T00:00:00Z',('NOT_ESTABLISHED','UNESTABLISHED')),
        ('equivalent','2026-10-05T00:00:00Z','2026-10-05T00:00:00.000+00:00',('NOT_ESTABLISHED','UNESTABLISHED')),
        ('fine-after','2026-10-05T00:00:00.0000001Z','2026-10-05T00:00:00.0000002Z',('INFORMATION_ONLY','MATCH')),
        ('fine-before','2026-10-05T00:00:00.0000002Z','2026-10-05T00:00:00.0000001Z',('NOT_ESTABLISHED','UNESTABLISHED')),
    ):
        def precise(expected=expected,actual=actual):
            result,status,_=evaluate(temporal_fixture(actual,expected_stamp=expected))
            return status,result['comparisons'][0]['outcome']
        check('R005-core-'+label,wanted,precise)
    def duplicate():
        env=envelope()
        duplicate=deepcopy(env['scenario']['events'][2]);duplicate.update(sequence=3,timeMs=3)
        env['scenario']['events'].insert(3,duplicate)
        env['scenario']['events'][-1].update(sequence=4,timeMs=4)
        out=run_model(bounded_json(env,65536))
        return out['counts']['modeledDispatch'],len(out['operations']),out['result'],out['primaryError']['codeOrNull'],validate_output(out,env)
    check('R008-integrated-duplicate-return',(1,1,'NOT_ESTABLISHED','CONTROL_ERROR',True),duplicate)
    def no_entry():
        env=envelope();env['scenario']['events'].pop(1)
        out=run_model(bounded_json(env,65536))
        return out['counts']['modeledDispatch'],len(out['operations']),out['result'],out['primaryError']['codeOrNull'],validate_output(out,env)
    check('R008-integrated-return-no-entry',(0,0,'NO_GO','CONTROL_ERROR',True),no_entry)
    def regressing():
        env=envelope();env['scenario']['events'][1]['timeMs']=10
        env['scenario']['events'][2]['timeMs']=5;env['scenario']['events'][3]['timeMs']=11
        out=run_model(bounded_json(env,65536))
        return out['counts']['modeledDispatch'],len(out['operations']),out['primaryError']['codeOrNull'],validate_output(out,env)
    check('R008-integrated-regressing-return',(1,0,'CLOCK_ERROR',True),regressing)
    def after_seal():
        env=envelope()
        returned=env['scenario']['events'][2]
        seal=env['scenario']['events'][3]
        seal.update(sequence=2,timeMs=2);returned.update(sequence=3,timeMs=3)
        env['scenario']['events'][2:]=[seal,returned]
        out=run_model(bounded_json(env,65536))
        return out['counts']['modeledDispatch'],len(out['operations']),out['result'],validate_output(out,env)
    check('R008-integrated-return-after-seal',(1,0,'STOP_UNCONFIRMED',True),after_seal)
    check('R008-integrated-single-accepted',(1,1,'INFORMATION_ONLY'),
          lambda:(lambda o:(o['counts']['modeledDispatch'],len(o['operations']),o['result']))(run_model(bounded_json(envelope(),65536))))
    for elapsed,aggregate,code in ((29999,'INFORMATION_ONLY',None),(30001,'NOT_ESTABLISHED','CANCEL_TIMING_ERROR'),(35000,'NOT_ESTABLISHED','CANCEL_TIMING_ERROR')):
        def owned_completion(elapsed=elapsed):
            env=envelope(fixture_id='R007')
            env['bindingSubjects']=[dict(id='t:interaction',kind='OWNED_INTERACTION',identity='fixture-owned')]
            env['sources'].append(source('s:owned','t:interaction',['interactionIdentity','cancelBinding','ownedAck'],'R007'))
            env['bindingRecords']=[dict(id='b:owned',mode='SYNTHETIC_FIXTURE',kind='QUALIFICATION',subjectRef='t:interaction',sourceRef='s:owned',status='QUALIFIED',coverageKeys=['interactionIdentity','cancelBinding'],role='OWNED_INTERACTION')]
            env['scenario']['events'][1].update(timeMs=0,interactionRef='b:owned')
            env['scenario']['events'][2]['timeMs']=elapsed
            env['scenario']['events'][3]['timeMs']=elapsed
            out=run_model(bounded_json(env,65536))
            return out['result'],out['primaryError']['codeOrNull'] if out['primaryError'] else None,out['counts']['cancelAttempts'],len(out['operations']),validate_output(out,env)
        check('R007-integrated-owned-completion-'+str(elapsed),(aggregate,code,0,1,True),owned_completion)
