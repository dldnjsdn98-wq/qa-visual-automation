"""One conditionally authorized frozen-stdin build and restricted metadata only."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def save(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(json.dumps(value, indent=2) + '\n')


def main():
    parser = argparse.ArgumentParser()
    for name in ('pins', 'context', 'review', 'parent'):
        parser.add_argument('--' + name + '-sha256', required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    reports = root / '.orchestration/reports'
    inputs = reports / 'BACKEND-OCR-001-observer-build-inputs-13'
    out = reports / 'BACKEND-OCR-001-observer-build-evidence-13'
    pins_path = inputs / 'source-pins.json'
    context_path = inputs / 'context-manifest.json'
    review = reports / 'BACKEND-OCR-001-observer-build-prereview-13.md'
    parent = inputs / 'parent-verification.json'
    for path, digest in ((pins_path,args.pins_sha256),(context_path,args.context_sha256),
                         (review,args.review_sha256),(parent,args.parent_sha256)):
        require(sha(path.read_bytes()) == digest, 'gate identity drift: ' + path.name)
    require('PASS_EXACT_BUILD_INPUTS' in review.read_text(), 'independent gate not PASS')
    require(json.loads(parent.read_text())['status'] == 'PASS_PARENT_EXACT_INPUTS', 'parent gate not PASS')
    capture = reports / 'BACKEND-OCR-001-observer-capture-proposed-10.py'
    require(sha(capture.read_bytes()) == '7f77286aa437b977bb1d8d6b99157b28b841b51ec4853071aa7cadf1889b073c', 'capture drift')
    pins = json.loads(pins_path.read_text())['files']
    context = json.loads(context_path.read_text())
    archive = inputs / 'context.tar'
    require(sha(archive.read_bytes()) == context['archive_sha256'], 'archive drift')
    def sources():
        actual = {}
        for entry in context['members']:
            p = root / entry['path']
            require(p.resolve().is_relative_to(root), 'path escape')
            raw = p.read_bytes()
            pair = dict(sha256=sha(raw),lf_sha256=sha(raw.replace(b'\r\n',b'\n')))
            require(len(raw) == entry['bytes'] and pair == {k:entry[k] for k in pair}, 'host source drift: '+entry['path'])
            actual[entry['path']] = pair
        for name, pair in pins.items():
            require(actual[name] == pair, 'pins/context drift')
        return actual
    before = sources()
    with tarfile.open(archive,'r') as tf:
        members = tf.getmembers()
        require(len(members) == len(context['members']), 'archive count')
        for member,entry in zip(members,context['members']):
            require(member.isfile() and member.name == entry['path'] and member.size == entry['bytes'], 'archive membership')
            require(sha(tf.extractfile(member).read()) == entry['sha256'], 'archive bytes')
    docker = shutil.which('docker')
    require(docker is not None, 'docker unavailable')
    out.mkdir(exist_ok=False)
    tag = 'qa-backend-ocr-l1:20260926-observer13-' + args.pins_sha256[:12]
    argv = [docker,'build','--platform','linux/amd64','--pull=false','--progress=plain',
            '-f','backend/Dockerfile.test','-t',tag,'-']
    fmt = '{{json .Id}}|{{json .RepoDigests}}|{{json .Os}}|{{json .Architecture}}'
    record = dict(status='PRECHECK_PASS',argv=argv,tag=tag,stdin_archive=str(archive),
                  script_sha256=sha(Path(__file__).read_bytes()),interpreter=sys.executable,
                  interpreter_sha256=sha(Path(sys.executable).read_bytes()),version=sys.version,flags=str(sys.flags),
                  docker_path=docker,docker_sha256=sha(Path(docker).read_bytes()),
                  pins_sha256=args.pins_sha256,context_sha256=args.context_sha256,
                  review_sha256=args.review_sha256,parent_sha256=args.parent_sha256,
                  source_before=before,build_attempts=0,native_container_execution='NOT_RUN',
                  image_internal_source_equality='NOT_RUN',started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    save(out/'build-before.json',record)
    try:
        base_argv=[docker,'image','inspect','python:3.12.14-slim-trixie','--format',fmt]
        base=subprocess.run(base_argv,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        (out/'base-inspect-stdout.log').write_bytes(base.stdout)
        (out/'base-inspect-stderr.log').write_bytes(base.stderr)
        record['base_preinspect']=dict(argv=base_argv,exit_code=base.returncode)
        require(base.returncode == 0 or b'No such image' in base.stderr, 'base inspect failed; no retry')
        record['build_attempts']=1
        save(out/'build-attempt.json',dict(argv=argv,attempt=1,started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
        with archive.open('rb') as source,(out/'build.log').open('xb') as log:
            result=subprocess.run(argv,cwd=root,stdin=source,stdout=log,stderr=subprocess.STDOUT)
        record['build_exit_code']=result.returncode
        lograw=(out/'build.log').read_bytes()
        record['build_log_sha256']=sha(lograw)
        record['actual_from_lines']=[line for line in lograw.decode('utf-8',errors='replace').splitlines()
                                    if 'FROM ' in line or 'resolve docker.io/library/python' in line]
        require(result.returncode == 0,'build failed; no retry')
        inspect_argv=[docker,'image','inspect',tag,'--format',fmt]
        metadata=subprocess.run(inspect_argv,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        (out/'image-inspect-stdout.log').write_bytes(metadata.stdout)
        (out/'image-inspect-stderr.log').write_bytes(metadata.stderr)
        record['image_inspect']=dict(argv=inspect_argv,exit_code=metadata.returncode)
        require(metadata.returncode == 0,'image inspect failed; no retry')
        fields=[json.loads(value) for value in metadata.stdout.decode().strip().split('|')]
        record['image_id'],record['repo_digests'],record['os'],record['architecture']=fields
        require(re.fullmatch('sha256:[0-9a-f]{64}',fields[0]) and fields[2:] == ['linux','amd64'],'image identity/platform invalid')
        require(fields[0] not in ['sha256:a1337c5556ab00f01dac45075f6bbf71ba9198c1b179a83d0210e5879a426d0a',
          'sha256:dc9828b1c1984044900b45a2d46e96dd2a2a3fb851f0d1bee631e6e0f271e99e',
          'sha256:56c45fb0dac074888d84484e414107c95342ab325e148c916fe55e454f1df662'],'old image identity')
        record['status']='BUILD_AND_RESTRICTED_METADATA_PASS'
    except Exception as error:
        record['status']='STOPPED_FAILURE_NO_RETRY'
        record['error']=dict(type=type(error).__name__,message=str(error))
    finally:
        try:
            record['source_after']=sources()
            record['source_unchanged']=record['source_after'] == before
        except Exception as error:
            record['status']='SOURCE_DRIFT_HOLD'
            record['source_unchanged']=False
            record['source_error']=str(error)
        record['ended_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
        save(out/'build-result.json',record)
    print(json.dumps({k:record[k] for k in ('status','build_attempts','build_exit_code','image_id','source_unchanged') if k in record}))
    return 0 if record['status']=='BUILD_AND_RESTRICTED_METADATA_PASS' and record['source_unchanged'] else 1


if __name__ == '__main__':
    sys.exit(main())
