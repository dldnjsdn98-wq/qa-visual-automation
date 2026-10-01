"""Evidence-only observer, permitted solely for exact collect-only selection."""
import json
from pathlib import Path
import sys

NODE = 'tests/backend/test_ocr_containment.py::test_native_pressure_and_owned_tree_cleanup[shortpeak]'


def pytest_configure(config):
    if not config.option.collectonly or config.args != [NODE]:
        raise RuntimeError('observer requires exact collect-only selection')


def pytest_collection_finish(session):
    names = sorted(sys.modules)
    if len(names) > 4096 or any(len(name) > 512 for name in names):
        raise RuntimeError('module inventory bound exceeded')
    blocked = ('backend.app.db', 'backend.app.config', 'backend.app.workers.ocr',
               'sqlalchemy', 'psycopg', 'fastapi', 'paddle', 'paddleocr', 'torch',
               'onnxruntime', 'transformers')
    forbidden = [name for name in names if name == 'conftest' or name.endswith('.conftest')
                 or any(name == prefix or name.startswith(prefix + '.') for prefix in blocked)]
    result = {'module_names': names, 'forbidden_module_names': forbidden,
              'nodeids': [item.nodeid for item in session.items],
              'item_count': len(session.items), 'collect_only': True}
    raw = (json.dumps(result, indent=2) + '\n').encode('utf-8')
    if len(raw) > 262144:
        raise RuntimeError('inventory output bound exceeded')
    output = Path(__file__).resolve().parents[1] / 'BACKEND-OCR-001-observer-validation-evidence-12' / 'collection' / 'modules.json'
    with output.open('xb') as stream:
        stream.write(raw)
    if forbidden or len(session.items) != 1 or session.items[0].nodeid != NODE:
        raise RuntimeError('collection inventory or exact node mismatch')
