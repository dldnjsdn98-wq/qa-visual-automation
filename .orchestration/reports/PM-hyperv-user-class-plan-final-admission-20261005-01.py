"""Named metadata-only UNUSED human identity admission, never source execution."""
import hashlib,json,os,stat,sys
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
assert Path(sys.executable)==Path('C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')
for revision in ('01','02'):
    directory=ROOT/('.orchestration/reports/PM-hyperv-user-class-probe-20261005-'+revision)
    for node in (directory,)+tuple(directory.parents):
        info=node.lstat();assert stat.S_ISDIR(info.st_mode) and not stat.S_ISLNK(info.st_mode) and not(getattr(info,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT)
    for leaf in ('attempt-reservation.txt','evidence.json'):
        try:(directory/leaf).lstat()
        except FileNotFoundError:pass
        else:raise AssertionError('Attempt/evidence exists; no activation/retry/reset')
source=ROOT/'.orchestration/reports/PM-hyperv-user-class-probe-20261005-02/probe-user-context.ps1'
info=source.lstat();assert stat.S_ISREG(info.st_mode) and not(getattr(info,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT) and info.st_size==10982
with source.open('rb') as stream:
    opened=os.fstat(stream.fileno());raw=stream.read(16385);after=os.fstat(stream.fileno())
sig=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
assert sig(info)==sig(opened)==sig(after)==sig(source.stat()) and len(raw)==10982
assert hashlib.sha256(raw).hexdigest()=='2b215d776f591bc9168e5f067294e69f27a74689dfdf61938d19e979f64bd017'
print(json.dumps(dict(result='PASS_UNUSED_IDENTITY_AND_EXACT_SOURCE_METADATA_ONLY',identity='PM-USER-CLASS-METADATA-20261005/one',candidate_default_and_run='NOT_RUN',native_queries='NOT_RUN',reservation='NOT_CREATED_AT_CHECK',evidence='ABSENT_AT_CHECK',continuous_monitor=False,human_only=True,commit_push='NOT_RUN'),indent=2))
