"""One authorized stdlib runner; only named owned source/fixture reads and stdout."""
import sys
from pathlib import Path
# -I removes cwd/script imports. Install only this exclusive package directory.
PACKAGE=Path(__file__).parent
sys.path.insert(0,str(PACKAGE))
import json
import hashlib
from copy import deepcopy
from shared import bounded_json, require
from fixtures import empty, envelope
from validation import decode_input, evaluate_binding
from core import evaluate_operation, run_model
from observation import validate_output
import test_validation
import test_ledger
import test_control
import test_core

def comparable(value):
    if isinstance(value,(tuple,list)):
        return [comparable(v) for v in value]
    if isinstance(value,set):
        return sorted(comparable(v) for v in value)
    if isinstance(value,dict):
        return {k:comparable(v) for k,v in value.items()}
    return value

def main():
    # Static implementation packet is distinct from each <=65536 runtime envelope.
    manifest_path=Path('.orchestration/reports/PM-q0-management-preparation-20261005-01/implementation-inputs-01.json')
    packet_raw=manifest_path.read_bytes()
    require(len(packet_raw)==5218 and hashlib.sha256(packet_raw).hexdigest()=='859346de3b28fa3881fccc9b56f82b7ae924d7ed25fe77a0361451a46866d377','static manifest pin')
    packet=json.loads(packet_raw.decode('utf-8','strict'))
    require(len(packet['inputs'])==29,'static manifest count')
    static_bytes=0
    for pin in packet['inputs']:
        path=Path(pin['path']);data=path.read_bytes()
        require(len(data)==pin['bytes'] and hashlib.sha256(data).hexdigest()==pin['sha256'],'static input pin')
        data.decode('utf-8','strict')
        require(path.read_bytes()==data,'static sequential read consistency')
        static_bytes+=len(data)
    require(static_bytes==389550 and static_bytes+len(packet_raw)==394768,'static packet bytes')
    cases={}
    def check(cid,expected,actual_fn):
        require(cid not in cases,'duplicate case ID')
        expected=comparable(expected)
        try:
            actual=comparable(actual_fn())
            status='PASS' if actual==expected else 'FAIL'
        except Exception as exc:
            actual={'exception':type(exc).__name__,'message':str(exc)[:200]}
            status='FAIL'
        # Bounded summaries, not full oversize test stimuli or hidden log files.
        bounded_json({'expected':expected,'actual':actual},8192)
        cases[cid]=dict(caseId=cid,expected=expected,actual=actual,status=status)
    for module in (test_validation,test_ledger,test_control,test_core):
        module.run_tests(check)
    raw=(PACKAGE/'contract-fixtures.json').read_bytes()
    require(len(raw)<=65536,'static fixture source bound')
    fixture=json.loads(raw.decode('utf-8'))
    p=fixture['P01']
    for case in p['cases']:
        env=empty(fixture_id='P01')
        env['bindingSubjects']=deepcopy(p['subjects']); env['sources']=deepcopy(p['sources']); env['bindingRecords']=deepcopy(case['bindings'])
        expected=(case['expected']['status'],[g['code'] for g in case['expected']['gaps']])
        def binding(env=env,case=case):
            outcome=evaluate_binding(env,case['request'])
            return outcome['status'],[g['code'] for g in outcome['gaps']]
        check('r2-'+case['caseId'],expected,binding)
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
        check('schema-retained-'+kind,True,lambda out=out,env=env:validate_output(out,env))
        retained.append(dict(inputEnvelope=env,inputEnvelopeSha256=digest,observation=out))
    names=['shared.py','validation.py','ledger.py','control.py','core.py','observation.py','fixtures.py','test_validation.py','test_ledger.py','test_control.py','test_core.py','run_fake.py','interfaces.md','contract-fixtures.json','README.md']
    source_pins=[]
    for name in names:
        data=(PACKAGE/name).read_bytes()
        source_pins.append(dict(path=name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
    failed=[cid for cid,c in cases.items() if c['status']=='FAIL']
    result=dict(schema='management-fake-results/1',scope='PURE_SAME_CODE_SYNTHETIC_ONLY',caseResults=cases,summary=dict(total=len(cases),passed=len(cases)-len(failed),failed=len(failed),failedIds=failed),retainedInvocations=retained,scopedOperationInputs=scoped_inputs,sourcePins=source_pins,staticInputCheck=dict(status='PASS',files=29,inputBytes=static_bytes,manifestBytes=5218,packetBytes=394768,strictUTF8=True,sequentialReadConsistency=True),realNativeStatus='NOT_RUN',realDispatch=0,realCancel=0,executionGo=False,actualQ0='NO_GO_NOT_RUN',independentReview='PENDING',sourceFixtureSha256=hashlib.sha256((PACKAGE/'contract-fixtures.json').read_bytes()).hexdigest())
    sys.stdout.write(bounded_json(result,196608).decode('utf-8')+'\n')
    return 1 if failed else 0

if __name__=='__main__':
    raise SystemExit(main())
