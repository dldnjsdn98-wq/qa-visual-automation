"""Materialize only observed ZIP-member facts in this owned report directory."""
import ctypes
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

root = Path("C:/Dev/qa-visual-automation")
own = root / ".orchestration/reports/BACKEND-OCR-001-03-cpython-members-20261031-01"
plan = json.loads((own / "materialize-selection-plan.json").read_text(encoding="utf-8-sig"))
source = root / "desktop/bootstrap/build_bootstrap.py"
if hashlib.sha256(source.read_bytes()).hexdigest() != plan["builder_sha256"]:
    raise RuntimeError("SOURCE_DRIFT")
sys.dont_write_bytecode = True
sys.pycache_prefix = str(own / "unused-pycache")

def forbidden(*args, **kwargs):
    raise RuntimeError("MATERIALIZER_REAL_EFFECT")

def audit(event, args):
    if event.startswith(("socket.", "ctypes.dlopen")):
        forbidden()

sys.addaudithook(audit)
ctypes.CDLL = ctypes.WinDLL = forbidden
subprocess.Popen = subprocess.run = os.system = forbidden
spec = importlib.util.spec_from_file_location("_qa_cpython_intake", source)
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)
for name in ("prepare", "pin_host", "collect", "output_file", "authenticode", "native_build_inputs"):
    setattr(builder, name, forbidden)
value = builder.expected_build_lock()
data = builder.canonical(value) + b"\n"
with (own / "candidate-verification-lock-selection-correction.json").open("xb") as output:
    output.write(data)
print(json.dumps({"status": "OBSERVATION_ONLY", "candidate_length": len(data),
                  "candidate_sha256": hashlib.sha256(data).hexdigest(),
                  "runtime_members": len(value["cpython"]["distribution_artifact"]["runtime_members"]),
                  "stdlib_members": len(value["cpython"]["distribution_artifact"]["stdlib_members"])}))

