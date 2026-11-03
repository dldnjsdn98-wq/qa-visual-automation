"""Caller-supplied synthetic records. Nothing resolves a real host or artifact."""
from copy import deepcopy
from shared import INPUT_SCHEMA, TASK, REVISION, CATALOGUE

def source(sid, subject, keys, fixture_id, expected=False):
    return dict(id=sid, mode='SYNTHETIC_FIXTURE', sourceKind='DECLARATION' if expected else 'API_OBSERVATION', issuer='fixture-expectation' if expected else 'fixture-observation', documentRef='doc:'+sid[2:], sha256=('b' if expected else 'a')*64, subjectRef=subject, coverageKeys=list(keys), versionRef='ver:fixture-1', observedAt='2026-10-05T00:00:00Z' if expected else '2026-10-05T00:00:01Z', validUntil='2026-10-06T00:00:00Z', validity='QUALIFIED', fixtureId=fixture_id)

def empty(mode='SYNTHETIC_FIXTURE', fixture_id='fixture'):
    return dict(schema=INPUT_SCHEMA, taskId=TASK, revision=REVISION, mode=mode, authority=dict(preparationActivationSha256='a'*64,baseSpecSha256='b'*64,amendmentSha256='c'*64,reviewSha256=None,executionGrantSha256=None), host=None,environment=None,guest=None,image=None,roots=None,binding=None,sources=[],targets=[],operations=[],bindingSubjects=[],bindingRecords=[],gaps=[],scenario=dict(fixtureId=fixture_id,events=[],results=[]) if mode=='SYNTHETIC_FIXTURE' else None)

def envelope(kind='OBSERVER_ARCH_RESULT', fixture_id='O01'):
    env=empty(fixture_id=fixture_id)
    keys=CATALOGUE[kind]
    target_kind={'OBSERVER_ARCH_RESULT':'OBSERVER','GUEST_EFFECTIVE_RESULT':'GUEST','MANAGEMENT_DOMAIN_RESULT':'MANAGEMENT_DOMAIN','IMAGE_METADATA_RESULT':'IMAGE','ARTIFACT_ATTESTATION_RESULT':'ARTIFACT','LICENSE_ATTESTATION_RESULT':'IMAGE','RUNTIME_SUPPORT_RESULT':'RUNTIME_CLOSURE','HOST_VERSION_RESULT':'HOST'}[kind]
    target='t:subject'
    observed=source('s:observed',target,list(keys)+['error.code','error.category','ownedAck','clockOrigin'],fixture_id)
    expected_keys=['nativeMachine'] if kind=='OBSERVER_ARCH_RESULT' else list(keys)
    expectation=source('s:expected',target,expected_keys,fixture_id,True)
    if kind=='OBSERVER_ARCH_RESULT':
        values=dict(processMachine=0,nativeMachine=34404,wow64Interpretation='NOT_WOW64')
    elif kind=='GUEST_EFFECTIVE_RESULT':
        values={**dict(guestCount=1,vCpu=2,fixedMemoryBytes=4294967296,systemDiskBytes=34359738368,evidenceDiskBytes=4294967296), **{k:False for k in keys if keys[k]=='BOOL'}, 'stoppedEvidenceRetained':True,'originalsPreserved':True}
    elif kind=='MANAGEMENT_DOMAIN_RESULT':
        # Management-only unknown peak remains an honest supplied fact.
        values=dict(domain='PROVIDER',metric='HANDLE_COUNT',value=47,attribution='SHARED_UNATTRIBUTABLE',coverage='SAMPLED_ONLY',measuredAt='2026-10-05T00:00:01Z',peak=None)
        expected_keys=['domain','metric']
        expectation['coverageKeys']=expected_keys
    elif kind=='IMAGE_METADATA_RESULT':
        values=dict(fileIdentity='fixture-image-id',sizeBytes=34359738368,format='VHDX',architecture='X64')
    else:
        raise ValueError('Use a supplied explicit fixture for this operation')
    operation=dict(id='o:sample',kind=kind,targetRef=target,expected=[dict(key=k,type=keys[k],value=values[k],sourceRef='s:expected',requirement='MANAGEMENT_INFORMATIONAL' if kind=='MANAGEMENT_DOMAIN_RESULT' else 'REQUIRED_GUEST_EFFECTIVE' if kind=='GUEST_EFFECTIVE_RESULT' else 'REQUIRED_FACT') for k in expected_keys],requiredKeys=list(keys),sourceRef='s:observed',dependencyIds=[])
    result=dict(operationId=operation['id'],kind=kind,targetRef=target,mode='SYNTHETIC_FIXTURE',execution='ENTRY_OBSERVED',expected=deepcopy(operation['expected']),facts=[dict(key=k,type=typ,status='UNKNOWN' if values[k] is None else 'OBSERVED',valueOrNull=values[k],sourceRef='s:observed') for k,typ in keys.items()],comparisons=[],provenance=deepcopy([expectation,observed]),primaryError=None,secondaryErrors=[],reasonCodes=[])
    env['sources']=[expectation,observed]
    if kind=='GUEST_EFFECTIVE_RESULT':
        coverage=['effectiveConfiguration','channelCoverage','lifecycleCoverage']
        qualification=source('s:guestConfiguration',target,coverage,fixture_id)
        env['sources'].append(qualification)
        env['guest']=dict(mode='EXISTING_STOPPED_GUEST',subjectRef=target,configurationRef='b:guestConfiguration')
        env['bindingRecords']=[dict(id='b:guestConfiguration',mode='SYNTHETIC_FIXTURE',kind='QUALIFICATION',role='GUEST_CONFIGURATION',subjectRef=target,sourceRef=qualification['id'],status='QUALIFIED',coverageKeys=coverage)]
    env['targets']=[dict(id=target,mode='SYNTHETIC_FIXTURE',kind=target_kind,identity='fixture-subject',expectedSourceRef='s:expected')]
    env['operations']=[operation]
    env['scenario']['results']=[result]
    env['scenario']['events']=[dict(sequence=0,timeMs=0,event='ADMISSION_OK',operationId=None,interactionRef=None,resultRef=None),dict(sequence=1,timeMs=1,event='REQUEST_ENTRY',operationId=operation['id'],interactionRef=None,resultRef=None),dict(sequence=2,timeMs=2,event='RESULT_RETURN',operationId=operation['id'],interactionRef=None,resultRef=operation['id']),dict(sequence=3,timeMs=3,event='SEAL',operationId=None,interactionRef=None,resultRef=None)]
    return env

def positive_observation_expected(env, input_digest, declared):
    """Full supplied golden, independent of producer and output validator.

    Only the declared retained positive fixtures use this helper. Preserve the
    complete supplied fact objects, expected cells and provenance, including
    guest qualification. No evaluate_operation/run_model/base_observation call.
    """
    expected=deepcopy(declared)
    expected['pins']={**deepcopy(env['authority']),'inputEnvelopeSha256':input_digest,'implementationSha256':None}
    operation=deepcopy(env['scenario']['results'][0])
    operation['expected']=deepcopy(env['operations'][0]['expected'])
    operation['comparisons']=[dict(key=cell['key'],outcome='MATCH') for cell in operation['expected']]
    operation['provenance']=deepcopy(env['sources'])
    expected['operations']=[operation]
    expected['gaps']=deepcopy(env['gaps'])+expected['gaps']
    return expected
