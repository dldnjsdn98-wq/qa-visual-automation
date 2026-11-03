"""Hash only known configuration-selected launcher files; never start Python target."""
import hashlib,json,os,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
OUT=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
assert pathlib.Path.cwd()==ROOT
def identity(p,ref):
 assert p.is_absolute()
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not (getattr(s,'st_file_attributes',0)&0x400)
 s=p.stat();assert stat.S_ISREG(s.st_mode) and 0<s.st_size<=33554432
 h=hashlib.sha256();count=0
 with p.open('rb') as f:
  a=os.fstat(f.fileno())
  while True:
   b=f.read(65536)
   if not b:break
   count+=len(b);assert count<=33554432;h.update(b)
  z=os.fstat(f.fileno())
 t=p.stat();sig=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns)
 assert sig(s)==sig(a)==sig(z)==sig(t) and count==s.st_size
 return {'ref':ref,'bytes':count,'sha256':h.hexdigest(),'observation':'SAVED_FILE_ONLY_NOT_STARTUP_OR_CLOSURE_PROOF'}
cfg=ROOT/'.venv/pyvenv.cfg'
cfgpin=identity(cfg,'.venv/pyvenv.cfg')
raw=cfg.read_bytes();assert hashlib.sha256(raw).hexdigest()==cfgpin['sha256']
settings={}
for line in raw.decode('utf-8-sig').splitlines():
 if '=' in line:
  k,v=line.split('=',1);k=k.strip();assert k not in settings;settings[k]=v.strip()
base=pathlib.Path(settings['executable']);assert base.is_absolute() and base.name.lower()=='python.exe'
pins=[identity(ROOT/'.venv/Scripts/python.exe','.venv/Scripts/python.exe'),cfgpin,identity(base,'pyvenv.cfg:executable')]
result={'schema':'pm-known-launcher-static-identities/1','date_kst':'2026-10-09','root':'C:/Dev/qa-visual-automation','pins':pins,'configured_version':settings.get('version'),'base_absolute_path_withheld':True,'scope':'ONLY_NAMED_KNOWN_EXECUTABLE_AND_CONFIGURATION_SAVED_BYTES','candidate_launches':0,'runtime_discovery_performed':False,'transitive_closure':'UNKNOWN','controller_identity':'UNKNOWN','dynamic_versions_prefixes_modules':'NOT_RUN','no_readiness_or_startup_success_claim':True}
with (OUT/'known-launcher-inputs.json').open('xb') as f:f.write((json.dumps(result,separators=(',',':'))+'\n').encode())
print(json.dumps(result,separators=(',',':')))
