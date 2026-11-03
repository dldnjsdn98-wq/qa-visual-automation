"""PM one named saved-final metadata API diagnostic, no candidate execution."""
import json,os,pathlib
p=pathlib.Path('C:/Dev/qa-visual-automation/.orchestration/reports/PM-first-execution-route-20261009-01/expected-review-final-host-errors-bound-source.json')
fields=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_file_attributes')
before=p.lstat()
with p.open('rb') as f:
 opened=os.fstat(f.fileno())
 closed=os.fstat(f.fileno())
after=p.lstat()
values=lambda s:{k:getattr(s,k,None) for k in fields}
print(json.dumps(dict(path=str(p),before=values(before),opened=values(opened),descriptor_after=values(closed),after=values(after),path_stable=values(before)==values(after),descriptor_stable=values(opened)==values(closed),cross_api_differences=[k for k in fields if getattr(before,k,None)!=getattr(opened,k,None)])))
