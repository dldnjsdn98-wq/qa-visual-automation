"""Explicit, read-only Hyper-V receipt intake; no discovery or contract review.

Usage: python PM-hyperv-artifact-intake-20261003-01.py < receipt.json
Input: {"files": [{"path": "relative/forward-slash/path", "sha256": "64 hex",
                   "bytes": 123}]}. Output is JSON metadata or a concrete error.
Limits: 32 files, 1 MiB/file, 8 MiB total, 256 KiB UTF-8 input JSON.
Requested model: gpt-6.1-sol/medium (difficulty: medium); actual: unverified.
Owner intake is NOT_RUN until the parent supplies and reviews author pins.
"""

import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys


ROOT = Path("C:/Dev/qa-visual-automation")
MAX_FILES = 32
MAX_FILE_BYTES = 1024 * 1024
MAX_TOTAL_BYTES = 8 * MAX_FILE_BYTES
MAX_INPUT_BYTES = 256 * 1024
DOC_PATH = "docs/architecture/hyperv-readiness-amendment.md"
PREFIXES = (
    "ARCH-HYPERV-READINESS-001-02",
    "REVIEW-ARCH-HYPERV-READINESS-001-08",
    "PREP-HYPERV-READINESS-001-03",
    "REVIEW-HYPERV-READINESS-001-08",
    "HYPERV-READINESS-001-03",
)


class IntakeError(ValueError):
    """A concrete input or artifact mismatch."""


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise IntakeError("duplicate JSON key: " + key)
        result[key] = value
    return result


def reject_constant(value):
    raise IntakeError("invalid JSON constant: " + value)


def parse_input(raw):
    if len(raw) > MAX_INPUT_BYTES:
        raise IntakeError("input JSON exceeds 256 KiB")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object,
                          parse_constant=reject_constant)
    except (UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise IntakeError("invalid UTF-8 JSON: " + str(exc)) from exc


def validate_path(path):
    if not isinstance(path, str) or not path:
        raise IntakeError("path must be a nonempty string")
    parts = path.split("/")
    for part in parts:
        if (part in ("", ".", "..") or part.endswith((".", " "))
                or re.search(r'[\x00-\x1f\x7f<>:"\\|?*]', part)):
            raise IntakeError("noncanonical or unsafe relative path: " + repr(path))
        device = part.split(".", 1)[0].upper()
        if (device in {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$"}
                or re.fullmatch(r"(?:COM|LPT)[1-9¹²³]", device)):
            raise IntakeError("Windows device path rejected: " + repr(path))
    allowed = path == DOC_PATH or (
        len(parts) >= 3
        and parts[0] == ".orchestration"
        and parts[1] in ("reports", "handoffs")
        and parts[2].startswith(PREFIXES)
    )
    if not allowed:
        raise IntakeError("path outside Hyper-V artifact allowlist: " + repr(path))
    return path


def validate_manifest(payload):
    if not isinstance(payload, dict) or set(payload) != {"files"}:
        raise IntakeError("input must be an object containing only files")
    files = payload["files"]
    if not isinstance(files, list) or not 1 <= len(files) <= MAX_FILES:
        raise IntakeError("files must contain 1 to 32 explicit items")
    validated = []
    seen = set()
    total = 0
    for index, item in enumerate(files):
        if not isinstance(item, dict) or set(item) != {"path", "sha256", "bytes"}:
            raise IntakeError("files[%d] must contain only path, sha256, bytes" % index)
        path = validate_path(item["path"])
        key = path.casefold()
        if key in seen:
            raise IntakeError("duplicate path: " + repr(path))
        seen.add(key)
        digest = item["sha256"]
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", digest):
            raise IntakeError("invalid expected SHA256 for " + repr(path))
        size = item["bytes"]
        if type(size) is not int or not 0 <= size <= MAX_FILE_BYTES:
            raise IntakeError("expected bytes must be an integer from 0 to 1048576 for "
                              + repr(path))
        total += size
        if total > MAX_TOTAL_BYTES:
            raise IntakeError("expected aggregate bytes exceeds 8388608")
        validated.append({"path": path, "sha256": digest.lower(), "bytes": size})
    return validated


def verify_stream(stream, item):
    """One bounded read; also usable with in-memory byte streams."""
    data = stream.read(item["bytes"] + 1)
    actual_size = len(data)
    if actual_size != item["bytes"]:
        qualifier = "at least " if actual_size > item["bytes"] else ""
        raise IntakeError("size mismatch for %r: expected %d, read %s%d bytes"
                          % (item["path"], item["bytes"], qualifier, actual_size))
    digest = hashlib.sha256(data).hexdigest()
    if digest != item["sha256"]:
        raise IntakeError("SHA256 mismatch for %r: expected %s, actual %s"
                          % (item["path"], item["sha256"], digest))
    return {"path": item["path"], "sha256": digest, "bytes": actual_size}


def artifact_path(relative):
    """Reject links/junctions before opening a fixed-root explicit artifact."""
    candidate = ROOT
    for part in (None, *relative.split("/")):
        if part is not None:
            candidate = candidate / part
        if candidate.is_symlink() or getattr(os.path, "isjunction", lambda p: False)(candidate):
            raise IntakeError("link or junction rejected for " + repr(relative))
        # Windows reparse points include junctions on Python without isjunction.
        info = candidate.lstat()
        if getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400):
            raise IntakeError("reparse point rejected for " + repr(relative))
    resolved = candidate.resolve(strict=True)
    if not resolved.is_relative_to(ROOT.resolve(strict=True)):
        raise IntakeError("resolved path escapes fixed root: " + repr(relative))
    if not stat.S_ISREG(candidate.stat().st_mode):
        raise IntakeError("artifact is not a regular file: " + repr(relative))
    return candidate


def main():
    try:
        if len(sys.argv) != 1:
            raise IntakeError("no command-line arguments accepted; supply JSON on stdin")
        files = validate_manifest(parse_input(sys.stdin.buffer.read(MAX_INPUT_BYTES + 1)))
        receipts = []
        for item in files:
            try:
                with artifact_path(item["path"]).open("rb") as stream:
                    if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                        raise IntakeError("opened artifact is not a regular file: "
                                          + repr(item["path"]))
                    receipts.append(verify_stream(stream, item))
            except OSError as exc:
                raise IntakeError("cannot read %r: %s" % (item["path"], exc)) from exc
        print(json.dumps({"status": "PASS", "files": receipts,
                          "total_bytes": sum(item["bytes"] for item in receipts)},
                         ensure_ascii=True))
        return 0
    except (IntakeError, OSError, ValueError, RecursionError) as exc:
        print(json.dumps({"status": "MISMATCH", "error": str(exc)}, ensure_ascii=True))
        return 1


if __name__ == "__main__":
    sys.exit(main())
