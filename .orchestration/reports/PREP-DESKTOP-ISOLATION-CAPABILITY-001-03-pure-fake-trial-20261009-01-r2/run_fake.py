"""Authored runner, NOT_RUN; launch requires separate reviewed authorization."""
import sys
from pathlib import Path
# Only the pre-import bootstrap supplies this marker after the full binding.
PACKAGE=Path(__file__).parent
if globals().get('_WRAPPER_BINDING', {}).get('schema') != 'wrapper-preimport-binding/1':
    raise SystemExit('WRAPPER_BINDING_REQUIRED')
import json
import hashlib
from copy import deepcopy
from shared import bounded_json, require, capture_error, OBSERVATION_SCHEMA
from fixtures import empty, envelope, positive_observation_expected
from validation import decode_input, evaluate_binding
from core import evaluate_operation, run_model
from observation import validate_output
import test_validation
import test_ledger
import test_control
import test_core
import test_observation

def comparable(value):
    if isinstance(value,(tuple,list)):
        return [comparable(v) for v in value]
    if isinstance(value,set):
        return sorted(comparable(v) for v in value)
    if isinstance(value,dict):
        return {k:comparable(v) for k,v in value.items()}
    return value

def exact_match(actual, expected):
    """Same complete-object comparator used by check and mutation oracles."""
    return comparable(actual)==comparable(expected)

def positive_observation(out, env, expected):
    """Require the complete successful observation, returning all retained facts."""
    require(type(out) is dict and out.get('schema')==OBSERVATION_SCHEMA,'positive observation arm')
    require(out.get('result')=='INFORMATION_ONLY','positive aggregate')
    require(out.get('counts',{}).get('modeledDispatch')==1,'positive dispatch')
    require(type(out.get('operations')) is list and len(out['operations'])==1,'positive single operation')
    op=out['operations'][0];request=env['operations'][0]
    require(all(op.get(key)==value for key,value in (('operationId',request['id']),('kind',request['kind']),('targetRef',request['targetRef']),('mode',env['mode']))),'positive bound operation')
    require(exact_match(out,expected),'positive complete expected object and supplied facts')
    require(validate_output(out,env) is True,'positive output schema')
    return out

def main():
    # Derivative binding retains all historical59, including the mapped policy.
    binding=_WRAPPER_BINDING
    manifest_path=PACKAGE/'wrapper-inputs.json'
    packet_raw=manifest_path.read_bytes()
    require(len(packet_raw)==binding['manifestBytes'] and hashlib.sha256(packet_raw).hexdigest()==binding['manifestSha256'],'derivative manifest pin')
    packet=json.loads(packet_raw.decode('utf-8','strict'))
    require(packet==binding['manifest'],'pre-import manifest retained')
    require(packet['historicalInputCount']==59 and len(packet['inputs'])==60,'59 historical plus live policy')
    static_bytes=0
    for pin in packet['inputs']:
        path=Path(pin['path']);data=path.read_bytes()
        require(len(data)==pin['bytes'] and hashlib.sha256(data).hexdigest()==pin['sha256'],'derivative input pin')
        data.decode('utf-8','strict')
        require(path.read_bytes()==data,'static sequential read consistency')
        static_bytes+=len(data)
    require(static_bytes==1021613 and static_bytes+len(packet_raw)<=1048576,'derivative packet bytes')
    cases={}
    def check(cid,expected,actual_fn,record_limit=8192):
        require(cid not in cases,'duplicate case ID')
        expected=comparable(expected)
        try:
            actual=comparable(actual_fn())
            status='PASS' if exact_match(actual,expected) else 'FAIL'
        except Exception as exc:
            actual={'exception':type(exc).__name__,'message':str(exc)[:200]}
            status='FAIL'
        # Bounded summaries, not full oversize test stimuli or hidden log files.
        # Full positive objects need a larger finite case record. Final stdout
        # remains capped at 196608; this is not a wrapper/capture change.
        bounded_json({'expected':expected,'actual':actual},record_limit)
        cases[cid]=dict(caseId=cid,expected=expected,actual=actual,status=status)
    for module in (test_validation,test_ledger,test_control,test_core):
        module.run_tests(check)
    test_observation.run_tests(check)
    raw=(PACKAGE/'contract-fixtures.json').read_bytes()
    require(len(raw)<=65536,'static fixture source bound')
    fixture=json.loads(raw.decode('utf-8'))
    p=fixture['P01']
    require(len(p['cases'])==9,'all nine declared P01 objects')
    for case in p['cases']:
        env=empty(fixture_id='P01')
        env['bindingSubjects']=deepcopy(p['subjects']); env['sources']=deepcopy(p['sources']); env['bindingRecords']=deepcopy(case['bindings'])
        expected=deepcopy(case['expected'])
        def binding(env=env,case=case):
            return evaluate_binding(env,case['request'])
        check('r2-'+case['caseId'],expected,binding)
        # Each mutant starts from the declared complete object, never from a
        # prior mutant. Gap-field mutations apply to the eight denial objects.
        for mutation in fixture['correctionOracles']['P01Mutations']:
            if mutation['path'].startswith('gaps.') and not expected['gaps']:
                continue
            mutant=deepcopy(expected)
            if mutation['path'].startswith('gaps.'):
                mutant['gaps'][0][mutation['path'].split('.')[-1]]=mutation['value']
            else:
                mutant[mutation['path']]=mutation['value']
            check('fix009-'+case['caseId']+'-'+mutation['id'],False,lambda mutant=mutant,expected=expected:exact_match(mutant,expected))
    opfix=fixture['O01O05']
    scoped_inputs=[]
    for cid,golden in opfix['expectedOutputs'].items():
        env=empty(fixture_id='O01-O05');env['targets']=[deepcopy(opfix['target'])];env['sources']=deepcopy(opfix['sources']);env['operations']=[deepcopy(opfix['operation'])]
        # Strip claimed comparisons; implementation must compute them independently.
        supplied=deepcopy(golden); supplied['comparisons']=[]
        scoped_inputs.append(dict(caseId='r2-'+cid+'-complete-output',retainedInput=deepcopy(env),suppliedOperationResult=deepcopy(supplied)))
        check('r2-'+cid+'-complete-output',golden,lambda env=env,supplied=supplied:evaluate_operation(env['operations'][0],supplied,env)[0])
    retained=[]
    for kind in ('OBSERVER_ARCH_RESULT','GUEST_EFFECTIVE_RESULT','MANAGEMENT_DOMAIN_RESULT'):
        env=envelope(kind)
        raw=bounded_json(env,65536)
        digest=hashlib.sha256(raw).hexdigest()
        out=run_model(raw,input_digest=digest)
        expected=positive_observation_expected(env,digest,fixture['retainedPositiveExpected'])
        check('schema-retained-'+kind,expected,lambda out=out,env=env,expected=expected:positive_observation(out,env,expected),record_limit=32768)
        # A legitimate rejection stays legitimate, but cannot satisfy a positive.
        rejected=run_model(b'{"bad":true}')
        check('fix010-'+kind+'-rejection-schema',True,lambda rejected=rejected,env=env:validate_output(rejected,env))
        check('fix010-'+kind+'-rejection-substitution','ValueError',lambda rejected=rejected,env=env,expected=expected:capture_error(lambda:positive_observation(rejected,env,expected)))
        # Use the independent golden to isolate oracle sensitivity, even when
        # a producer regression makes the positive case fail. Every supplied
        # required fact is tested separately for loss and provenance misbinding.
        for index,fact in enumerate(expected['operations'][0]['facts']):
            lost=deepcopy(expected);del lost['operations'][0]['facts'][index]
            misbound=deepcopy(expected);misbound['operations'][0]['facts'][index]['sourceRef']='s:expected'
            check('fix010-'+kind+'-lost-'+fact['key'],'ValueError',lambda lost=lost,env=env,expected=expected:capture_error(lambda:positive_observation(lost,env,expected)))
            check('fix010-'+kind+'-misbound-'+fact['key'],'ValueError',lambda misbound=misbound,env=env,expected=expected:capture_error(lambda:positive_observation(misbound,env,expected)))
        retained.append(dict(inputEnvelope=env,inputEnvelopeSha256=digest,observation=out))
    names=['shared.py','validation.py','ledger.py','control.py','core.py','observation.py','fixtures.py','test_validation.py','test_ledger.py','test_control.py','test_core.py','test_observation.py','run_fake.py','interfaces.md','contract-fixtures.json','README.md','wrapper.ps1','preflight.py','wrapper-inputs.json','retained-input-goldens.json']
    source_pins=[]
    for name in names:
        data=(PACKAGE/name).read_bytes()
        source_pins.append(dict(path=name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
    failed=[cid for cid,c in cases.items() if c['status']=='FAIL']
    # Post-test publication hashes are metadata, never preexecution binding.
    result=dict(schema='management-fake-results/1',scope='PURE_SAME_CODE_SYNTHETIC_ONLY',caseResults=cases,summary=dict(total=len(cases),passed=len(cases)-len(failed),failed=len(failed),failedIds=failed),retainedInvocations=retained,scopedOperationInputs=scoped_inputs,sourcePins=source_pins,staticInputCheck=dict(status='PASS_RECHECK_AFTER_PREIMPORT',historicalFiles=59,files=60,inputBytes=static_bytes,manifestBytes=len(packet_raw),packetBytes=static_bytes+len(packet_raw),manifestSha256=binding['manifestSha256'],policyMapping=packet['policyMapping'],preImportBinding='SEQUENTIAL_NOT_ATOMIC',strictUTF8=True,sequentialReadConsistency=True),realNativeStatus='NOT_RUN',realDispatch=0,realCancel=0,executionGo=False,actualQ0='NO_GO_NOT_RUN',independentReview='PENDING',sourceFixtureSha256=hashlib.sha256((PACKAGE/'contract-fixtures.json').read_bytes()).hexdigest())
    wire=bounded_json(result,196607)+b'\n'  # whole JSON plus final LF <=196608
    sys.stdout.buffer.write(wire)
    sys.stdout.buffer.flush()
    return 1 if failed else 0

if __name__=='__main__':
    raise SystemExit(main())
