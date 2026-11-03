"""Record successful r2 review delivery, independently of start."""
import json,os,pathlib,runpy
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01'
read=runpy.run_path(str(D/'update_state.py'))['read'];p=D/'record.json';raw=read(p);r=json.loads(raw)
with (D/'record-before-r2-review-delivery.json').open('xb') as f:f.write(raw)
r['status']='MANAGEMENT_AMENDMENT_R2_REVIEW_DELIVERED';r['current_stage']='R2_REVIEW_DELIVERED_START_NOT_YET_OBSERVED'
r['tasks']['REVIEW-DESKTOP-Q0-SPEC-001']['delivery']='Matchingexisting리뷰threadId/isErrorfalse; exactr2prompt delivered; startnotyetobserved'
r['project_state_updates']['current_milestone']='Q0_MANAGEMENT_AMENDMENT_R2_REVIEW_DELIVERED'
new=json.dumps(r,ensure_ascii=False,separators=(',',':')).encode()+b'\n';assert read(p)==raw
tmp=D/'record.r2-review-delivery.tmp'
with tmp.open('xb') as f:f.write(new);f.flush();os.fsync(f.fileno())
os.replace(tmp,p);assert read(p)==new
print('R2_REVIEW_DELIVERY_RECORDED; shared updater required')
