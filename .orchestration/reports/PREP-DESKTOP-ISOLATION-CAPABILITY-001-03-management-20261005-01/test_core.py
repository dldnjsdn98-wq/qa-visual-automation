"""Distinct operation and integrated supplied-fixture risks."""
from copy import deepcopy
from shared import bounded_json, capture_error, DOMAINS, CATALOGUE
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
