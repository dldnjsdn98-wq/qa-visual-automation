"""Author utility: AST and saved matrix only; never import a candidate."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    path = ROOT / 'readonly_handle_probe.py'
    raw = path.read_bytes()
    tree = ast.parse(raw.decode('utf-8'), filename=path.name)
    allowed = {'argparse', 'hashlib', 'json', 'os', 'pathlib', 're', 'time', 'ctypes'}
    imports = sorted({a.name.split('.')[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
                     | {(n.module or '').split('.')[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)})
    if set(imports) - allowed:
        raise ValueError('UNEXPECTED_IMPORT')
    top_calls = [n for n in tree.body if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)]
    if top_calls:
        raise ValueError('TOP_LEVEL_CALL')
    forbidden = {'Popen', 'CreateProcessW', 'SetSecurityInfo', 'SetFileSecurityW',
                 'AdjustTokenPrivileges', 'FSCTL_SET_REPARSE_POINT', 'WriteFile'}
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    if names & forbidden:
        raise ValueError('UNEXPECTED_MUTATION_OR_CHILD_API')
    data_path = ROOT / 'case-matrix.json'
    data_raw = data_path.read_bytes()
    data = json.loads(data_raw)
    ids = [c['id'] for c in data['cases']]
    if len(ids) != len(set(ids)) or any(c['status'] != 'NOT_RUN' for c in data['cases']):
        raise ValueError('CASE_ID_OR_FALSE_EXECUTION_CLAIM')
    if len(data['probe_allowlist']) != 1 or data['caps']['live_file_handles'] != 1:
        raise ValueError('SAMPLE_SCOPE_CHANGED')
    print(json.dumps({'scope': 'STATIC_AST_JSON_ONLY', 'status': 'PASS', 'candidate_import': 'NOT_RUN',
                      'native_execution': 'NOT_RUN', 'cases': len(ids), 'imports': imports,
                      'files': [{'path': p.name, 'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}
                                for p, b in [(path, raw), (data_path, data_raw)]]}, indent=2))


if __name__ == '__main__':
    main()
