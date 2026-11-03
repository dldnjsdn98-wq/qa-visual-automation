"""Exact saved-publication intake only; no runtime/Q0 execution."""
import hashlib,json,pathlib,runpy
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
D=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
read=runpy.run_path(str(D/'update_state.py'))['read']
manifest_raw=read(D/'review-inputs-01.json')
assert hashlib.sha256(manifest_raw).hexdigest()=='dc5f22d0907aba624dca439f677a8c048f1162d129be3563fd5eef723bb797df'
manifest=json.loads(manifest_raw)
for row in manifest['inputs']:
 data=read(ROOT/row['path']);data.decode('utf-8-sig',errors='strict')
 assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256'],row['path']
rows=[('.orchestration/reports/REVIEW-DESKTOP-Q0-SPEC-001-08-management-20261005-01.md','47517c3d6bac1d6d8fd004da9b4f193f303c370be9c9e3c171ae0c103d653af0',22631),('.orchestration/handoffs/REVIEW-DESKTOP-Q0-SPEC-001-08-management-20261005-01.md','0901a3ecf7db2fff5a7b62619f6ec96221b28fe442d75917d607840f1e9aa8a1',7421)]
total=0
for path,pin,size in rows:
 data=read(ROOT/path);data.decode('utf-8-sig',errors='strict')
 assert len(data)==size and hashlib.sha256(data).hexdigest()==pin,path
 total+=len(data)
assert total<=32768
print(json.dumps({'status':'PASS','scope':'NAMED_SAVED_DATA_INTAKE_ONLY','frozen_input_count':len(manifest['inputs']),'review_pair_bytes':total,'pins_match':True,'regular_no_link_strict_utf8_consistent_read':True,'runtime_tests':0,'real_queries':0}))
