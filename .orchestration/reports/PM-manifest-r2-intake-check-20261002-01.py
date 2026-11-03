"""PM saved-file integrity checks only; owner generators and validators are not run."""
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path('C:/Dev/qa-visual-automation').resolve()
PKG = ROOT / '.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04-r2'
OLD = ROOT / '.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04'
pins = {
 ROOT / '.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04-r2.md': ('9518ec0e526da3ce05ab53f0e7151c586a5b70d70b601b46d20e02cb90e3194c', 14032),
 ROOT / '.orchestration/handoffs/PREP-DESKTOP-ISOLATION-MANIFEST-001-04-r2.md': ('a7b676bc99eeacea5044fac812e55eadfa10183a8b102d0003915bcaf47e4926', 9991),
 PKG / 'package-index.json': ('09ffa65c2e4da9c0190a2ee8462b68271df208b644685f070334d9efa15c0e44', 10728),
 PKG / 'manifest.json': ('61b811f293973c3d52de6c1960fa6a7011b93e41c2af1530d60a7acc21c3b9ad', 15172020),
 PKG / 'schema.json': ('c0c941c0b10f8f90458686f54c1d69e230a7ddce4c35903b0bc926bf2a35706d', 22418),
 PKG / 'validation.json': ('087211c99f5822b8207feeab1def60029db882468bc548741d23b9f43de22d99', 24170),
}
def check(path, digest, size=None, base=ROOT):
    p = Path(path).resolve(strict=True)
    assert p.is_relative_to(base.resolve()), ('scope', str(p))
    if size is not None:
        assert p.stat().st_size == size, ('size', str(p))
    assert p.stat().st_size <= 64 * 1024 * 1024, ('read_cap', str(p))
    h = hashlib.sha256()
    with p.open('rb') as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    assert h.hexdigest() == digest, ('hash', str(p))
def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))
for p, (digest, size) in pins.items():
    check(p, digest, size)
index = read(PKG / 'package-index.json')
assert index['executionGo'] is False and index['status'] == 'NOT_MATERIALIZED'
assert Path(index['outputRoot']).resolve() == PKG
assert len(index['entries']) == len({e['file'].casefold() for e in index['entries']}) == 21
assert sum(e['size'] for e in index['entries']) == 15385013
for e in index['entries']:
    assert Path(e['file']).name == e['file']
    check(PKG / e['file'], e['sha256'], e['size'], PKG)
inputs = index['inputPins']
assert len(inputs) == 25
for e in inputs:
    check(e['path'], e['sha256'], e['size'])
old_index = read(OLD / 'package-index.json')
check(OLD / 'package-index.json', '42b97a5ebb72ce936b8123af3d73a07cc5845783b034583ad61ad730985d34c2')
assert len(old_index['entries']) == 26 and len(old_index['inputPins']) == 25
for e in old_index['entries']:
    check(OLD / e['file'], e['sha256'], e['size'], OLD)
for e in old_index['inputPins']:
    check(e['path'], e['sha256'], e['size'])
validation = read(PKG / 'validation.json')
assert validation['status'] == 'PASS_STATIC_ONLY'
assert validation['manifestSha256'] == pins[PKG / 'manifest.json'][0]
assert validation['schemaSha256'] == pins[PKG / 'schema.json'][0]
assert len(validation['cases']) == 76
counts = Counter(c['result'] for c in validation['cases'])
assert sum(counts.values()) == 76 and sorted(counts.values()) == [1, 6, 69], counts
assert all(k.startswith('PASS') for k in counts), counts
raw = read(PKG / 'validate-command-output-01.txt')
assert raw['status'] == 'PASS_STATIC_ONLY'
print(json.dumps({'result': 'PASS_ARTIFACT_INTEGRITY_AND_SAVED_RECORDS_ONLY', 'primary_pins': 6, 'new_leaf_artifacts': 21, 'new_bytes': 15385013, 'new_input_pins': 25, 'old_leaf_artifacts': 26, 'old_input_pins': 25, 'owner_saved_cases': dict(counts), 'raw_status': raw['status'], 'owner_scripts': 'NOT_RERUN', 'runtime_and_finding_closure': 'NOT_CLAIMED'}))
