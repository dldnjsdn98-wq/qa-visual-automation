"""r2 author check: text AST and JSON only, never import the sample/helper."""
import ast
import hashlib
import json
import platform
from pathlib import Path
import sys

ROOT = Path(__file__).absolute().parent


def main():
    checked = []
    sources = {}
    for name in ('readonly_handle_probe.py', 'cleanup_policy.py', 'test_cleanup_policy.py', 'static_validate.py'):
        raw = (ROOT / name).read_bytes()
        tree = ast.parse(raw.decode('utf-8'), filename=name)
        sources[name] = raw.decode('utf-8')
        imports = sorted({a.name.split('.')[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
                         | {(n.module or '').split('.')[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)})
        allowed = {'argparse', 'ast', 'hashlib', 'importlib', 'json', 'os', 'pathlib', 'platform', 're', 'sys', 'time', 'ctypes', 'typing', 'copy'}
        if set(imports) - allowed:
            raise ValueError('UNEXPECTED_IMPORT:' + name)
        if name != 'readonly_handle_probe.py' and 'ctypes' in imports:
            raise ValueError('NATIVE_IMPORT_OUTSIDE_UNEXECUTED_CANDIDATE')
        if name == 'readonly_handle_probe.py':
            names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
            assert not names & {'Popen', 'CreateProcessW', 'SetSecurityInfo', 'SetFileSecurityW', 'AdjustTokenPrivileges', 'WriteFile'}
            assert not any(isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) for n in tree.body)
            # All native imports/load declarations remain inside sample, not preparation.
            sample = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'sample')
            assert any(isinstance(n, ast.Import) and any(a.name == 'ctypes' for a in n.names) for n in ast.walk(sample))
            assert 'closed = ' not in sources[name]
            close_calls = [n for n in ast.walk(sample) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == 'CloseHandle']
            free_calls = [n for n in ast.walk(sample) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == 'LocalFree']
            assert len(close_calls) == len(free_calls) == 1
            for anchor in ("ledger.obtain('self_file'", 'ledger.obtain(resource,', 'ledger.release(resource)',
                           'ledger.stop_if_cleanup_failed()', 'policy.run_policy(body)', 'descriptor_native_allocation_bound', 'UNQUALIFIED'):
                assert anchor in sources[name], anchor
        checked.append({'path': name, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(), 'imports': imports})
    matrix_raw = (ROOT / 'case-matrix.json').read_bytes()
    matrix = json.loads(matrix_raw)
    assert len(matrix['cases']) == 14
    assert len({c['id'] for c in matrix['cases']}) == 14
    assert all(c['status'] == 'NOT_RUN' for c in matrix['cases'])
    assert matrix['caps']['descriptor_accepted_copied_bytes'] == 65536
    assert matrix['caps']['descriptor_native_allocation_bound'] == 'UNQUALIFIED'
    assert 'owner_dacl_bytes' not in matrix['caps']
    assert len(matrix['probe_allowlist']) == 1 and matrix['caps']['live_file_handles'] == 1
    checked.append({'path': 'case-matrix.json', 'bytes': len(matrix_raw), 'sha256': hashlib.sha256(matrix_raw).hexdigest()})
    print(json.dumps({'scope': 'R2_STATIC_AST_JSON_ONLY', 'status': 'PASS', 'candidate_import': 'NOT_RUN',
                      'native_execution': 'NOT_RUN', 'native_cases_not_run': 14, 'files': checked,
                      'environment': {'python': platform.python_version(), 'os': platform.system(),
                                      'isolated': sys.flags.isolated, 'no_site': sys.flags.no_site,
                                      'dont_write_bytecode': sys.dont_write_bytecode}}, sort_keys=True))


if __name__ == '__main__':
    main()
