"""Exact r2 publication intake and NEW independent-review manifest; saved data only."""
import hashlib,json,pathlib,runpy
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
read=runpy.run_path(str(D/'update_state.py'))['read']
oldraw=read(D/'review-inputs-01.json')
assert hashlib.sha256(oldraw).hexdigest()=='dc5f22d0907aba624dca439f677a8c048f1162d129be3563fd5eef723bb797df'
rows=json.loads(oldraw)['inputs']
new=[('docs/architecture/q0-management-admission-amendment-r2.md','7573fb3110d3a9b9cd1d596cf25cd65a191e19b24bd9a96d36a85a6085b157dc',75680),('.orchestration/reports/ARCH-DESKTOP-Q0-SPEC-001-02-management-20261005-02/input-pins.md','531c8df2cbe77cc8e8bec137fb922e9f2cff45fe0b2a756470b9e6bca633f0f1',4903),('.orchestration/reports/ARCH-DESKTOP-Q0-SPEC-001-02-management-20261005-02.md','88fbb9fbd3f378a242730d1f8a909c3280e6c8e0a0544e25eda2b8dfd350aa50',11757),('.orchestration/handoffs/ARCH-DESKTOP-Q0-SPEC-001-02-management-20261005-02.md','b7a5a86b0ef8874bd55e58183a99055b832a6a7a73ea41ecd44dc59b49a90c68',7308)]
extra=[('.orchestration/reports/REVIEW-DESKTOP-Q0-SPEC-001-08-management-20261005-01.md','47517c3d6bac1d6d8fd004da9b4f193f303c370be9c9e3c171ae0c103d653af0',22631),('.orchestration/handoffs/REVIEW-DESKTOP-Q0-SPEC-001-08-management-20261005-01.md','0901a3ecf7db2fff5a7b62619f6ec96221b28fe442d75917d607840f1e9aa8a1',7421),('.orchestration/handoffs/ARCH-DESKTOP-Q0-SPEC-001-management-corrections-20261005-02.md','5720a531d44ee030f0028530f9baf8c73cdebf5b2ecf07ce332accb1abccf22d',6679),('.orchestration/reports/PM-q0-management-preparation-20261005-01/review-inputs-01.json','dc5f22d0907aba624dca439f677a8c048f1162d129be3563fd5eef723bb797df',2871)]
rows=rows+[{'path':p,'sha256':h,'bytes':s} for p,h,s in extra+new]
assert len(rows)==len({r['path'] for r in rows})==25
for r in rows:
 b=read(ROOT/r['path']);b.decode('utf-8-sig',errors='strict')
 assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'],r['path']
total=sum(r['bytes'] for r in rows);assert sum(s for _,_,s in new)==99648
manifest={'scope':'EXACT_STATIC_R2_REVIEW_INPUTS_NOT_Q0_RUNTIME_ENVELOPE','revision':'management-admission-20261005-02','inputs':rows,'input_bytes':total,'required_findings':['R08-Q0-MGMT-001','R08-Q0-MGMT-002','R08-Q0-MGMT-003','R08-Q0-MGMT-004'],'nonblocking_comment':'C01','source_tests':'NOT_RUN','real_query':'NOT_RUN'}
raw=json.dumps(manifest,ensure_ascii=False,separators=(',',':')).encode()+b'\n'
assert total+len(raw)<=1048576
dest=D/'review-inputs-02.json';assert not dest.exists()
with dest.open('xb') as f:f.write(raw)
assert read(dest)==raw
print(json.dumps({'status':'PASS','scope':'SAVED_DATA_R2_PUBLICATION_INTAKE_ONLY','files':25,'input_bytes':total,'new_publication_bytes':99648,'manifest_bytes':len(raw),'total_packet_bytes':total+len(raw),'manifest_sha256':hashlib.sha256(raw).hexdigest(),'strict_utf8_regular_no_link_hash_size_read_consistency':True,'runtime_tests':0,'real_queries':0},separators=(',',':')))
