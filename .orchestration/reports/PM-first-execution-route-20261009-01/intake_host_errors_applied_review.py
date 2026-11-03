"""PM exact saved applied-source review pair intake, no candidate execution."""
import hashlib,json,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');DIR=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
assert pathlib.Path.cwd()==ROOT
def read(p):
 assert ROOT in p.parents
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&0x400)
 s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
 b=p.read_bytes();t=p.stat();assert(s.st_ino,s.st_size,s.st_mtime_ns)==(t.st_ino,t.st_size,t.st_mtime_ns)
 b.decode('utf-8-sig');return b
def pin(p):
 b=read(p);return dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def check(x):assert pin(ROOT/x['path'])==x,x['path']
intake_path=DIR/'host-errors-applied-source-intake-receipt.json'
assert pin(intake_path)==dict(path=intake_path.relative_to(ROOT).as_posix(),bytes=1497,sha256='dbef7a99f3b8516d8c17885003e2f91a819a747b7e8902be88b0a2814d6f9e7c')
owner=json.loads(read(intake_path))
for k in ['wrapper','report','handoff','reviewed_patch']:check(owner[k])
proposal=json.loads(read(DIR/'host-errors-r2-proposal-adoption-receipt.json'))
for x in [*proposal['owner_artifacts'],proposal['report'],proposal['handoff']]:check(x)
r=json.loads(read(ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'))
h=r['host_errors_source_application_20261009']
for k in ['authority','owner_intake','review_dispatch','optimal_choice_delegation']:check(h[k])
dispatch=json.loads(read(ROOT/h['review_dispatch']['path']));check(dispatch['activation'])
stem='REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-host-errors-source-20261009-01'
report=pin(ROOT/'.orchestration/reports'/(stem+'.md'));handoff=pin(ROOT/'.orchestration/handoffs'/(stem+'.md'));total=report['bytes']+handoff['bytes'];assert total<=16384
receipt=dict(status='PASS_PM_EXACT_APPLIED_SOURCE_REVIEW_PAIR_SAVED_IDENTITIES_ONLY',report=report,handoff=handoff,pair_bytes=total,wrapper=owner['wrapper'],owner_report=owner['report'],owner_handoff=owner['handoff'],reviewed_patch=owner['reviewed_patch'],source_intake=pin(intake_path),source_input_audit='Reused3c7a9d167pins3622635bytes preserved proof; current appliedsource/proposal/authority pins rechecked, no repeated full167 audit',candidate_execution='NOT_RUN',user_run_authorized=False,actual_q0_authorized=False,limitation='Full review verdict and external final seals separately required; no source behavior/syntax/host proof')
out=DIR/'host-errors-applied-review-pair-intake-receipt.json';b=(json.dumps(receipt,ensure_ascii=False,separators=(',',':'))+'\n').encode()
with out.open('xb') as f:f.write(b)
assert read(out)==b
print(json.dumps(dict(receipt=pin(out),intake=receipt)))
