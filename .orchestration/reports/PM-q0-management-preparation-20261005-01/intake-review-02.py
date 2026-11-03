"""Exact independent r2 verdict publication intake; saved data only."""
import hashlib,json,pathlib,runpy
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
read=runpy.run_path(str(D/'update_state.py'))['read']
p=D/'review-inputs-02.json';raw=read(p)
assert len(raw)==4478 and hashlib.sha256(raw).hexdigest()=='dc77ee45d9ebee083b3807215803e79c70718b9062ad0bf6c570aa8610a712e2'
manifest=json.loads(raw)
for r in manifest['inputs']:
 b=read(ROOT/r['path']);b.decode('utf-8-sig',errors='strict')
 assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'],r['path']
pair=[('.orchestration/reports/REVIEW-DESKTOP-Q0-SPEC-001-08-management-20261005-02.md','2285772b869274bc6538b7bdaf0c7a331363fc3c6211051d1fa9da8c61877c37',20132),('.orchestration/handoffs/REVIEW-DESKTOP-Q0-SPEC-001-08-management-20261005-02.md','141281424ee18a3376b8103a86c6303088b628a7836f32300cce0c09d2802b41',7374)]
for path,pin,size in pair:
 b=read(ROOT/path);b.decode('utf-8-sig',errors='strict')
 assert len(b)==size and hashlib.sha256(b).hexdigest()==pin,path
assert sum(s for _,_,s in pair)==27506<=32768
rows=manifest['inputs']+[{'path':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}]+[{'path':p,'sha256':h,'bytes':s} for p,h,s in pair]
activation='.orchestration/handoffs/REVIEW-DESKTOP-Q0-SPEC-001-management-r2-20261005-02.md'
b=read(ROOT/activation);b.decode('utf-8-sig',errors='strict')
rows.append({'path':activation,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
assert len(rows)==len({r['path'] for r in rows})==29
data={'scope':'EXACT_ACCEPTED_CONTRACT_IMPLEMENTATION_INPUTS_STATIC_PACKET_NOT_RUNTIME_ENVELOPE','contract_revision':'management-admission-20261005-02','inputs':rows,'input_bytes':sum(r['bytes'] for r in rows),'canonical_contract_review_result':'ACCEPTED','adoption':'PM_SHARED_STATE_ADOPTION_REQUIRED','actual_q0':'NO_GO_NOT_RUN','actual_query_grant':False}
out=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()+b'\n';assert data['input_bytes']+len(out)<=1048576
dest=D/'implementation-inputs-01.json';assert not dest.exists()
with dest.open('xb') as f:f.write(out)
assert read(dest)==out
print(json.dumps({'status':'PASS','scope':'SAVED_DATA_REVIEW_R2_INTAKE_ONLY','review_pair_bytes':27506,'original_inputs':25,'strict_utf8_regular_no_link_hash_size_read_consistency':True,'implementation_manifest_files':29,'implementation_input_bytes':data['input_bytes'],'implementation_manifest_bytes':len(out),'implementation_manifest_sha256':hashlib.sha256(out).hexdigest(),'runtime_tests':0,'real_queries':0},separators=(',',':')))
