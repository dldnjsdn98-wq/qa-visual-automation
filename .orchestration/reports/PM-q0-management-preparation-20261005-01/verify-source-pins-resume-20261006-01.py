"""Saved-data pin check only; never import or execute reviewed source."""
import hashlib, json, pathlib, stat
root = pathlib.Path('C:/Dev/qa-visual-automation')
manifest = root / '.orchestration/reports/PM-q0-management-preparation-20261005-01/source-review-inputs-01.json'
def read(path):
    assert root == path or root in path.parents
    for p in (path, *path.parents):
        s = p.lstat()
        assert not stat.S_ISLNK(s.st_mode) and not getattr(s, 'st_file_attributes', 0) & 0x400
    s = path.stat()
    assert stat.S_ISREG(s.st_mode) and s.st_size <= 1048576
    data = path.read_bytes()
    t = path.stat()
    assert (s.st_ino, s.st_size, s.st_mtime_ns) == (t.st_ino, t.st_size, t.st_mtime_ns)
    data.decode('utf-8-sig', errors='strict')
    return data
raw = read(manifest)
assert len(raw) == 9984 and hashlib.sha256(raw).hexdigest() == 'f66f7835708505e8a954339a67ad219fe1da47e8db93e1a6f40e1a8ee2c15eb8'
packet = json.loads(raw)
assert len(packet['inputs']) == 53
for item in packet['inputs']:
    data = read(root / item['path'])
    assert len(data) == item['bytes'] and hashlib.sha256(data).hexdigest() == item['sha256'], item['path']
print(json.dumps({'status':'PASS','scope':'SAVED_DATA_53_FROZEN_PINS_ONLY','behavioral_tests':'NOT_RUN','source_execution':False}))
