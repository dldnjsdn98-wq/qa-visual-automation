"""Exact one-shot application authorized by PHASE-3-observer-application-01.md."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path('C:/Dev/qa-visual-automation')
REPORTS = ROOT / '.orchestration/reports'
EVIDENCE = REPORTS / 'BACKEND-OCR-001-observer-application-evidence-11'
MAPPING = [
    ('backend/app/workers/ocr_child_environment.py', None,
     'BACKEND-OCR-001-observer-environment-proposed-09.py', '4329d761e0885c40635abe4eba7c1f99114b7dd5ccfc6bb2a52492cad4d757eb'),
    ('backend/app/workers/ocr.py', '115cbbf2d685f4d637b2f4a352cb0ba67e064058583b460b48218bf580622a82',
     'BACKEND-OCR-001-observer-runner-proposed-09.py', 'b2fed1ebec25069821e3ddcd3f7c7368375dbf810575c232dad005b55a4fd314'),
    ('tests/backend/test_ocr_containment.py', 'e72c2fb79a9bc3b0c0e08f155b5c78f16173d8e02ecc9f8349f2ecab3674af45',
     'BACKEND-OCR-001-observer-test-prospective-10.py', '06a18c444f3013e3f0779c7281a0479f9648a158d562dc14c30bdbb021777a09'),
    ('tests/backend/test_ocr_child_environment.py', '66ee202f0843064138f87456d54002062ad6fa752d4e9e755c1d603a00dcc85b',
     'BACKEND-OCR-001-observer-focused-tests-candidate-10.py', '9af76bb156d689ce2b10361f7d689ce08bfcd50a63028e15b9a62f3b55a87068'),
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    if not path.exists():
        return {'exists': False}
    raw = path.read_bytes()
    return {'exists': True, 'bytes': len(raw), 'sha256': sha(raw),
            'lf_sha256': sha(raw.replace(b'\r\n', b'\n'))}


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def main():
    EVIDENCE.mkdir(exist_ok=False)
    record = {'status': 'PRECHECK', 'script_sha256': sha(Path(__file__).read_bytes()),
              'argv': sys.argv, 'interpreter': sys.executable,
              'interpreter_sha256': sha(Path(sys.executable).read_bytes()),
              'version': sys.version, 'flags': str(sys.flags),
              'tool_approval': 'require_escalated execution reached; tool outcome recorded separately',
              'writes': [], 'tests_imports_collection': 'NOT_RUN'}
    def save():
        (EVIDENCE / 'application-record.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    save()
    try:
        manifest = REPORTS / 'BACKEND-OCR-001-observer-refactor-manifest-10.json'
        require(sha(manifest.read_bytes()) == 'f8852ddd3df44c469360fa5b861c5fc594608c10e0a4b174d1bea3d3a87133da', 'manifest10 drift')
        artifacts = json.loads(manifest.read_text())['artifacts']
        for item in artifacts:
            raw = (ROOT / item['path']).read_bytes()
            require(len(raw) == item['bytes'] and sha(raw) == item['sha256'], 'artifact drift: ' + item['path'])
        containment = ROOT / 'backend/app/workers/ocr_containment.py'
        require(sha(containment.read_bytes()) == '9a47c3348980b4f5d25afafce5407ed067cd974caff2b60b87d2dc5f8228dbd9', 'containment drift')
        inputs = []
        for index, (target, baseline, proposal, expected) in enumerate(MAPPING):
            path = ROOT / target
            raw = (REPORTS / proposal).read_bytes()
            require(sha(raw) == expected, 'proposal drift: ' + proposal)
            before = identity(path)
            require((not before['exists']) if baseline is None else before.get('sha256') == baseline, 'target drift: ' + target)
            if baseline is not None:
                (EVIDENCE / ('before-' + str(index) + '.bin')).write_bytes(path.read_bytes())
                require(sha((EVIDENCE / ('before-' + str(index) + '.bin')).read_bytes()) == baseline, 'snapshot drift')
            inputs.append((path, baseline, raw, expected))
            record['writes'].append({'target': target, 'proposal': proposal, 'before': before, 'state': 'NOT_REACHED'})
        record['prechecked_artifacts'] = len(artifacts)
        record['status'] = 'PRECHECK_PASS'
        save()
        for index, (path, baseline, raw, expected) in enumerate(inputs):
            current = identity(path)
            require((not current['exists']) if baseline is None else current.get('sha256') == baseline, 'immediate target drift')
            row = record['writes'][index]
            row['state'] = 'OPEN_REACHED'
            save()
            with path.open('xb' if baseline is None else 'r+b') as stream:
                row['state'] = 'WRITE_REACHED'
                save()
                written = stream.write(raw)
                require(written == len(raw), 'short write')
                if baseline is not None:
                    stream.truncate()
                stream.flush()
            row['after'] = identity(path)
            require(row['after']['sha256'] == expected, 'postwrite mismatch')
            row['state'] = 'APPLIED_EXACT_RAW'
            save()
        require(sha(containment.read_bytes()) == '9a47c3348980b4f5d25afafce5407ed067cd974caff2b60b87d2dc5f8228dbd9', 'containment changed')
        record['status'] = 'APPLIED_4_EXACT_RAW'
    except Exception as error:
        record['status'] = 'STOPPED_FIRST_FAILURE_NO_RETRY_NO_ROLLBACK'
        record['error_type'] = type(error).__name__
        record['error'] = str(error)
    finally:
        record['final_targets'] = {}
        for target, _, _, _ in MAPPING:
            try:
                record['final_targets'][target] = identity(ROOT / target)
            except Exception as error:
                record['final_targets'][target] = {'read_error_type': type(error).__name__}
        save()
        print(json.dumps(record, indent=2))
    return 0 if record['status'] == 'APPLIED_4_EXACT_RAW' else 1


if __name__ == '__main__':
    sys.exit(main())
