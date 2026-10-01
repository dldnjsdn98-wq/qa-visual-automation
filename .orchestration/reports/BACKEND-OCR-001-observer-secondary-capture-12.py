"""One-shot authorized non-native selections; no application imports."""
import datetime
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

ROOT = Path.cwd()
OUT = ROOT / '.orchestration/reports/BACKEND-OCR-001-observer-validation-evidence-12'
MANIFEST = ROOT / '.orchestration/reports/BACKEND-OCR-001-observer-application-manifest-11.json'
expected = json.loads(MANIFEST.read_text())['actual_sources']

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def sources():
    result = {}
    for name, pin in expected.items():
        raw = (ROOT / name).read_bytes()
        result[name] = dict(sha256=hashlib.sha256(raw).hexdigest(),
                           lf_sha256=hashlib.sha256(raw.replace(b'\r\n', b'\n')).hexdigest())
        assert result[name]['sha256'] == pin['sha256'], name
        assert result[name]['lf_sha256'] == pin['lf_sha256'], name
    return result

def save(path, data):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(data, stream, indent=2)

env = os.environ.copy()
removed = ['QA_OCR_NATIVE_CONTAINMENT_TEST', 'QA_OCR_NATIVE_PRESSURE_TEST',
           'PYTEST_ADDOPTS', 'PYTEST_PLUGINS']
for key in removed:
    env.pop(key, None)
env.update(PYTEST_DISABLE_PLUGIN_AUTOLOAD='1', PYTHONDONTWRITEBYTECODE='1')
metadata = dict(executable=sys.executable, executable_sha256=digest(Path(sys.executable)),
                python_version=sys.version,
                installed={name: importlib.metadata.version(name) for name in
                           ['pytest', 'SQLAlchemy', 'psycopg', 'pydantic-settings']},
                lock_sha256=digest(ROOT / 'backend/requirements.lock'),
                lock_relevant_lines=[line for line in (ROOT / 'backend/requirements.lock').read_text().splitlines()
                                     if line.lower().startswith(('sqlalchemy==', 'psycopg==', 'psycopg['))])
preflight = dict(sources=sources(), metadata=metadata,
                guard='Fresh pytest; psycopg.connect denied and synthetic get_settings installed before runner import. Config defines lazy Settings; db creates lazy engine/sessionmaker. No runner instance, provider invocation, native launch, DB connection or profile read in selected bodies.',
                oracle='12 source-discovered parameter cases call only pure _l1_oracle. Containment module defines helpers without launching at import.',
                env_set={key:env[key] for key in ['PYTEST_DISABLE_PLUGIN_AUTOLOAD','PYTHONDONTWRITEBYTECODE']},
                env_removed=removed, actual_model='unverified')
results = []
for lane, node in [('reexport', 'tests/backend/test_ocr_child_environment.py::test_runner_reexport_separate_process'),
                   ('oracle', 'tests/backend/test_ocr_containment.py::test_l1_shortpeak_oracle')]:
    directory = OUT / lane
    directory.mkdir(parents=True, exist_ok=False)
    temp = directory / 'temp'
    temp.mkdir()
    child_env = dict(env, TEMP=str(temp), TMP=str(temp))
    argv = [sys.executable, '-B', '-m', 'pytest', '--noconftest', '-p', 'no:cacheprovider',
            '-o', 'addopts=', node, '--basetemp', str(directory / 'pytest-temp'),
            '--junitxml', str(directory / 'junit.xml')]
    record = dict(preflight, argv=argv, cwd=str(ROOT), sources_before=sources(),
                  started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    save(directory / 'command.json', record)
    start = time.monotonic()
    with (directory / 'stdout.log').open('xb') as stdout, (directory / 'stderr.log').open('xb') as stderr:
        try:
            process = subprocess.run(argv, cwd=ROOT, env=child_env, stdout=stdout, stderr=stderr, timeout=90)
            code = process.returncode
        except subprocess.TimeoutExpired:
            code = 'TIMEOUT_NO_RETRY'
    result = dict(exit_code=code, elapsed_seconds=time.monotonic()-start,
                  ended_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), sources_after=sources())
    xml = directory / 'junit.xml'
    if xml.exists():
        tree = ET.parse(xml)
        cases = tree.findall('.//testcase')
        result['counts'] = dict(tests=len(cases), failures=len(tree.findall('.//failure')),
                                errors=len(tree.findall('.//error')), skipped=len(tree.findall('.//skipped')))
        result['properties'] = [p.attrib for p in tree.findall('.//property')]
    result['artifacts'] = {p.name:digest(p) for p in directory.iterdir() if p.is_file()}
    save(directory / 'result.json', result)
    results.append(dict(lane=lane, **result))
    print(json.dumps(dict(lane=lane, **result)), flush=True)
save(OUT / 'secondary-summary.json', results)
