"""Offline verification of accepted current and a separate fresh provision seed.

There is no updater, downloader, cache writer, environment/CLI anchor override,
or custom TUF implementation here. The pinned python-tuf TrustedMetadataSet
performs the TUF workflow, including threshold verification and root rotation.
Expired metadata and a clock earlier than the retained high-water are rejected.

Installed layout (paths relative to the native-selected control root):
  control/active-current.json, control/installed-current.json,
  trust/high-water.json, trust/metadata/{N.root,timestamp,snapshot,targets}.json.
The component target is cached at installation_dir/catalogs/<sha256>.json.
The installation/provisioning boundary must protect the accepted record and
high-water against rollback; an unsigned checksum is not that protection.
Fresh verification only reads the native-protected installation bundle. The
locked-current entry additionally delegates authorized same-bytes durability
I/O to its real owner; it never rewrites or repairs a registration/record.

Native contract: built-in _qa_bootstrap.validate_evidence(evidence) authenticates
its own evidence and returns policy_bytes, installation_dir, root_path, root_id,
bootstrap_version and bootstrap_relative_path.  Python caller fields confer no
authority.  Windows OwnerLease retains that evidence plus protected files and
ancestors.  See revalidate_locked_current for the exact owner adapter methods.

Fixture seam: _verify_fixture_current takes explicit fixture policy, native
facts, UTC time, cached-file reader and artifact observer. It executes the same
_verify_cached_current body and real TUF/crypto. Production never calls the seam;
no CLI/env/host selector reaches it. Fixture publisher observations prove no
Win32/Authenticode qualification. Missing pinned dependencies raise
DependencyUnavailable, never a fake success or a test skip.
"""
from __future__ import annotations

import base64
import ctypes
import hashlib
import hmac
import importlib
import importlib.metadata
from importlib.machinery import BuiltinImporter
import json
import os
import re
import stat
import threading
import types
import uuid
from contextlib import contextmanager
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Mapping


PROFILE = "closed-startup/1"
METADATA_LIMIT = 1024 * 1024
MAX_ARTIFACTS = 4096
MAX_ROOT_ROTATIONS = 128
_HEX = re.compile(r"[0-9a-f]{64}\Z", re.ASCII)
_ROLES = frozenset({"B_HOST", "M_RUNTIME", "M_MAIN", "M_ADDON",
                    "PYTHON_RUNTIME", "PYTHON_STDLIB", "BOOTSTRAP_ARCHIVE",
                    "VERIFIER", "RUNTIME_LIBRARY", "RESOURCE"})
_NATIVE_SUFFIXES = frozenset({".exe", ".dll", ".pyd", ".node"})
SEED_LIMIT = 65536
_PLATFORM = {"os": "windows", "version": "11", "architecture": "x64", "filesystem": "NTFS"}
_SEED_KEYS = frozenset({"schema_version", "profile", "product", "channel", "version",
    "component_id", "platform", "component_target", "component_digest", "release_digest",
    "active_slot_digest", "release_sequence", "minimum_bootstrap", "root_location_policy_sha256",
    "operator_identity_mode", "initial_epoch", "initial_root_state"})


@dataclass(frozen=True)
class DistributionPin:
    distribution: str
    version: str
    filename: str
    sha256: str
    length: int


# Public PyPI JSON inspected 2026-10-31, never downloaded/installed here.
# These are supply artifact pins, not hashes of unpacked installed files.
# The host's verification-lock must also bind the unpacked import closure.
VERIFICATION_DEPENDENCIES = (
    DistributionPin("tuf", "6.0.0", "tuf-6.0.0-py3-none-any.whl",
                    "458f663a233d95cc76dde0e1a3d01796516a05ce2781fefafebe037f7729601a", 54774),
    DistributionPin("securesystemslib", "1.3.1", "securesystemslib-1.3.1-py3-none-any.whl",
                    "2e5414bbdde33155a91805b295cbedc4ae3f12b48dccc63e1089093537f43c81", 871380),
    DistributionPin("cryptography", "46.0.3", "cryptography-46.0.3-cp311-abi3-win_amd64.whl",
                    "a9a3008438615669153eb86b26b61e09993921ebdd75385ddd748702c5adfddb", 3514451),
    DistributionPin("cffi", "2.0.0", "cffi-2.0.0-cp312-cp312-win_amd64.whl",
                    "da68248800ad6320861f129cd9c1bf96ca849a2771a59e0344e88681905916f5", 183557),
    DistributionPin("pycparser", "2.23", "pycparser-2.23-py3-none-any.whl",
                    "e5c6e8d3fbad53479cab09ac03729e0a9faf2bee3db8208a550daf5af81a5934", 118140),
    DistributionPin("urllib3", "2.6.3", "urllib3-2.6.3-py3-none-any.whl",
                    "bf272323e553dfb2e87d9bfd225ca7b0f467b919d7bbd355436d3fd37cb0acd4", 131584),
)

# Public supply metadata only; incorporation into the sealed build lock and
# unpacked importer closure remains the build owner's responsibility.
RFC8785_SUPPLY_PIN = DistributionPin("rfc8785", "0.1.4", "rfc8785-0.1.4-py3-none-any.whl",
    "520d690b448ecf0703691c76e1a34a24ddcd4fc5bc41d589cb7c58ec651bcd48", 9240)


class VerificationError(RuntimeError):
    """Only bounded safe subreasons escape; never file contents or paths."""


class DependencyUnavailable(VerificationError):
    pass


@dataclass(frozen=True)
class Artifact:
    relative_path: str
    digest: str
    length: int
    role: str
    lifetime: str  # self, child, shared -- owner must retain the latter twice
    publisher_sha256: str | None = None

    @property
    def shared(self) -> bool:
        return self.lifetime == "shared"


@dataclass(frozen=True)
class VerifiedInstallation:
    installation_dir: Path
    root_path: Path
    root_id: str
    release_digest: str
    component_digest: str
    active_slot_digest: str
    bootstrap_version: int
    artifacts: tuple[Artifact, ...]
    policy: Mapping
    current_record: Mapping


@dataclass(frozen=True)
class _Facts:
    installation_dir: Path
    root_path: Path
    root_id: str
    bootstrap_version: int
    bootstrap_relative_path: str
    seed_target: str | None = None


@dataclass(frozen=True)
class NativeProvisionFacts:
    """Authenticated fresh facts; deliberately has no root UUID/current record."""
    installation_dir: Path
    root_path: Path
    bootstrap_version: int
    bootstrap_relative_path: str
    seed_target: str
    bundle_relative_path: str
    operator_sid: str
    installation_identity: Mapping
    parent_identity: Mapping
    platform: Mapping
    parent_lease: object
    operation: object


@dataclass(frozen=True, init=False, eq=False)
class VerifiedProvisionSeed:
    """Only V-issued instances can be consumed; construction is no authority.

    All borrowed native handles remain owned by the native operation through
    publication/commit and UNKNOWN cleanup. This object never closes them.
    """
    seed: Mapping
    policy: Mapping
    native_evidence: object
    operation: object
    metadata: Mapping
    metadata_versions: Mapping
    metadata_sha256: Mapping
    verified_atUTC: datetime
    artifacts: tuple[Artifact, ...]
    seed_bytes: bytes
    component_bytes: bytes
    installation_dir: Path
    root_path: Path
    facts: NativeProvisionFacts

    def __init__(self, *args, **kwargs):
        raise TypeError("V_ISSUED_PROVISION_SEED_REQUIRED")

    @property
    def verified_at(self):
        return self.verified_atUTC


@dataclass(frozen=True)
class _ProvisionVerification:
    """Data-only body result/fixture result. It is not a production ticket."""
    seed: Mapping
    policy: Mapping
    facts: NativeProvisionFacts
    metadata: Mapping
    metadata_versions: Mapping
    metadata_sha256: Mapping
    verified_atUTC: datetime
    artifacts: tuple[Artifact, ...]
    seed_bytes: bytes
    component_bytes: bytes
    metadata_expires: Mapping

    @property
    def verified_at(self):
        return self.verified_atUTC


@dataclass
class _SeedTicket:
    issued: VerifiedProvisionSeed
    body: _ProvisionVerification
    policy_digest: str
    last_checked: datetime
    state: str = "ISSUED"


_V_LOCK = threading.RLock()
_SEED_TICKETS: dict[int, _SeedTicket] = {}
_ISSUED_PROVISION_OPERATIONS: dict[int, object] = {}
_LOCKED_VERIFICATIONS: dict[int, dict] = {}


@dataclass(frozen=True)
class _Observation:
    digest: str
    length: int
    publisher_sha256: str | None


def _reject(code: str) -> None:
    raise VerificationError(code)


def _object(value, keys=None):
    if not isinstance(value, Mapping) or (keys is not None and set(value) != set(keys)):
        _reject("RECORD_SCHEMA")
    return value


def _integer(value, minimum=1):
    if type(value) is not int or not minimum <= value <= (1 << 63) - 1:
        _reject("INTEGER_ENCODING")
    return value


def _digest(value):
    if not isinstance(value, str) or not _HEX.fullmatch(value):
        _reject("DIGEST_ENCODING")
    return value


def _equal_digest(left, right):
    if not hmac.compare_digest(_digest(left), _digest(right)):
        _reject("DIGEST_MISMATCH")


def _uuid(value):
    try:
        if not isinstance(value, str) or str(uuid.UUID(value)) != value or uuid.UUID(value).int == 0:
            _reject("ROOT_ID_ENCODING")
    except (ValueError, AttributeError):
        _reject("ROOT_ID_ENCODING")
    return value


def _relative(value):
    if not isinstance(value, str) or not value or len(value) > 240:
        _reject("ARTIFACT_PATH")
    path = PurePosixPath(value)
    if (not re.fullmatch(r"[A-Za-z0-9_./-]+", value, re.ASCII)
            or path.is_absolute() or str(path) != value
            or any(p in (".", "..") or p.endswith((".", " ")) for p in path.parts)):
        _reject("ARTIFACT_PATH")
    for part in path.parts:
        if part.split(".", 1)[0].upper() in {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$", *[f"COM{i}" for i in range(10)], *[f"LPT{i}" for i in range(10)]}:
            _reject("ARTIFACT_PATH")
    return value


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            _reject("DUPLICATE_JSON_KEY")
        result[key] = value
    return result


def _json(data, *, limit=METADATA_LIMIT, depth=32, lexical_integers=False):
    if not isinstance(data, bytes) or not 0 < len(data) <= limit or data.startswith(b"\xef\xbb\xbf"):
        _reject("METADATA_BOUND")
    try:
        options = {}
        if lexical_integers:
            options = {"parse_int": _lexical_u63,
                       "parse_float": lambda _: _reject("SEED_INTEGER_ENCODING")}
        value = json.loads(data.decode("utf-8", "strict"), object_pairs_hook=_pairs,
                           parse_constant=lambda _: _reject("JSON_NONFINITE"), **options)
        _check_depth(value, 0, depth)
        return _object(value)
    except (UnicodeError, ValueError, RecursionError):
        _reject("JSON_ENCODING")


def _lexical_u63(token):
    if not re.fullmatch(r"0|[1-9][0-9]{0,18}", token, re.ASCII):
        _reject("SEED_INTEGER_ENCODING")
    return _integer(int(token), 0)


def _check_depth(value, depth, maximum=32):
    if depth > maximum:
        _reject("METADATA_DEPTH")
    if isinstance(value, dict):
        for key, child in value.items():
            if not isinstance(key, str):
                _reject("JSON_ENCODING")
            _check_depth(child, depth + 1, maximum)
    elif isinstance(value, list):
        for child in value:
            _check_depth(child, depth + 1, maximum)
    elif isinstance(value, str):
        value.encode("utf-8", "strict")


def _frozen(value):
    if isinstance(value, Mapping):
        return types.MappingProxyType({k: _frozen(v) for k, v in value.items()})
    if isinstance(value, list):
        return tuple(_frozen(v) for v in value)
    return value


def _utc(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z", value, re.ASCII):
        _reject("TRUST_TIME_ENCODING")
    try:
        return datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError:
        _reject("TRUST_TIME_ENCODING")


def _load_tuf():
    missing = []
    for pin in VERIFICATION_DEPENDENCIES:
        try:
            if importlib.metadata.version(pin.distribution) != pin.version:
                missing.append(pin.distribution)
        except importlib.metadata.PackageNotFoundError:
            missing.append(pin.distribution)
    if missing:
        # Static distribution names only, no untrusted version/path in errors.
        raise DependencyUnavailable("PINNED_DEPENDENCY_UNAVAILABLE")
    try:
        # v6.0.0 source inspected without importing/executing it:
        # tuf/ngclient/_internal/trusted_metadata_set.py defines
        # update_targets(self, data: bytes) -> Targets (top-level targets).
        from tuf.ngclient._internal.trusted_metadata_set import TrustedMetadataSet
        from tuf.ngclient.config import EnvelopeType
        # Explicitly require the real crypto backend before processing metadata.
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        return TrustedMetadataSet, EnvelopeType, Ed25519PublicKey
    except (ImportError, OSError):
        raise DependencyUnavailable("PINNED_CRYPTO_UNAVAILABLE") from None


def _certificate_pins(constraints):
    values = _object(constraints, {"certificate_sha256"})["certificate_sha256"]
    if not isinstance(values, (list, tuple)) or not 1 <= len(values) <= 32:
        _reject("PUBLISHER_POLICY")
    pins = tuple(_digest(v) for v in values)
    if len(set(pins)) != len(pins):
        _reject("PUBLISHER_POLICY")
    return pins


def _policy(value):
    policy = _object(value)
    if (policy.get("schema_version") != 1 or type(policy.get("schema_version")) is not int
            or policy.get("profile") != PROFILE or policy.get("status") != "CONFIGURED"
            or policy.get("production_build_and_launch_authorized") is not True
            or not policy.get("custodian") or not isinstance(policy.get("root_location_policy"), Mapping)):
        _reject("TRUST_POLICY_UNCONFIGURED")
    for name in ("product", "channel"):
        if not isinstance(policy.get(name), str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", policy[name]):
            _reject("TRUST_POLICY_IDENTITY")
    anchor = _object(policy.get("tuf_root_anchor"), {"metadata_base64", "sha256", "version"})
    _integer(anchor["version"])
    try:
        root_data = base64.b64decode(anchor["metadata_base64"], validate=True)
    except (ValueError, TypeError):
        _reject("ROOT_ANCHOR_ENCODING")
    _json(root_data)
    _equal_digest(hashlib.sha256(root_data).hexdigest(), anchor["sha256"])
    _certificate_pins(policy.get("publisher_constraints"))
    return policy, root_data


def _native_facts(native_evidence):
    try:
        if BuiltinImporter.find_spec("_qa_bootstrap") is None:
            _reject("NATIVE_EVIDENCE_UNAVAILABLE")
        module = importlib.import_module("_qa_bootstrap")
        if (module.__spec__ is None or module.__spec__.origin != "built-in"
                or module.__spec__.loader is not BuiltinImporter):
            _reject("NATIVE_EVIDENCE_ORIGIN")
        validate = module.validate_evidence
        if (not isinstance(validate, types.BuiltinFunctionType)
                or validate.__self__ is not module or validate.__module__ != "_qa_bootstrap"):
            _reject("NATIVE_EVIDENCE_ORIGIN")
        # C++ validates capsule/object provenance; this is not a trusted bool.
        snapshot = _object(validate(native_evidence))
    except VerificationError:
        raise
    except (ImportError, AttributeError, TypeError, RuntimeError):
        _reject("NATIVE_EVIDENCE_UNAVAILABLE")
    try:
        policy = _json(snapshot["policy_bytes"])
        facts = _facts(snapshot)
    except (KeyError, TypeError, ValueError):
        _reject("NATIVE_EVIDENCE_SCHEMA")
    return facts, policy


def _facts(snapshot):
    installation = Path(snapshot["installation_dir"])
    root = Path(snapshot["root_path"])
    if not installation.is_absolute() or not root.is_absolute() or installation == root:
        _reject("INSTALLATION_ROOT_MAPPING")
    # The trust/high-water control root cannot roll back with a component slot.
    if root.is_relative_to(installation) or installation.is_relative_to(root):
        _reject("INSTALLATION_ROOT_OVERLAP")
    return _Facts(installation, root, _uuid(snapshot["root_id"]),
                  _integer(snapshot["bootstrap_version"]),
                  _relative(snapshot["bootstrap_relative_path"]),
                  _relative(snapshot["seed_target"]) if "seed_target" in snapshot else None)


def _safe_file(base: Path, relative: str):
    relative = _relative(relative)
    current = base
    for part in (None, *PurePosixPath(relative).parts):
        if part is not None:
            current = current / part
        info = current.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            _reject("REPARSE_PATH")
    if not stat.S_ISREG(info.st_mode):
        _reject("INSTALLATION_FILE_TYPE")
    return current


def _read_file(facts, area, relative, limit):
    base = facts.root_path if area == "root" else facts.installation_dir
    with _safe_file(base, relative).open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        _reject("METADATA_BOUND")
    return data


def _native_method(name):
    """Require an actual built-in host function, never a filesystem adapter."""
    try:
        if BuiltinImporter.find_spec("_qa_bootstrap") is None:
            _reject("NATIVE_EVIDENCE_UNAVAILABLE")
        module = importlib.import_module("_qa_bootstrap")
        method = getattr(module, name)
        if (module.__spec__ is None or module.__spec__.origin != "built-in"
                or module.__spec__.loader is not BuiltinImporter
                or not isinstance(method, types.BuiltinFunctionType)
                or method.__self__ is not module or method.__module__ != "_qa_bootstrap"):
            _reject("NATIVE_EVIDENCE_ORIGIN")
        return method
    except (ImportError, AttributeError):
        _reject("NATIVE_EVIDENCE_UNAVAILABLE")


def _identity(value):
    value = _object(value, {"volume_serial", "file_id"})
    if (type(value["volume_serial"]) is not int or not 0 <= value["volume_serial"] < 1 << 64
            or not isinstance(value["file_id"], str)
            or not re.fullmatch(r"[0-9a-f]{32}", value["file_id"], re.ASCII)):
        _reject("NATIVE_FILE_IDENTITY")
    return _frozen(value)


def _provision_facts(snapshot, *, fixture=False):
    snapshot = _object(snapshot)
    if "root_id" in snapshot or "current_record" in snapshot:
        _reject("FRESH_FACTS_MUST_NOT_READ_CURRENT")
    installation, root = Path(snapshot["installation_dir"]), Path(snapshot["root_path"])
    if (not installation.is_absolute() or not root.is_absolute()
            or root.is_relative_to(installation) or installation.is_relative_to(root)
            or ".." in installation.parts or ".." in root.parts):
        _reject("INSTALLATION_ROOT_MAPPING")
    sid = snapshot["operator_sid"]
    if not isinstance(sid, str) or len(sid) > 184 or not re.fullmatch(r"S-1-[0-9]+(?:-[0-9]+){1,15}", sid, re.ASCII):
        _reject("NATIVE_OPERATOR_SID")
    platform = _object(snapshot["platform"], set(_PLATFORM))
    if platform != _PLATFORM:
        _reject("NATIVE_PLATFORM_UNSUPPORTED")
    operation, parent_lease = snapshot.get("operation"), snapshot.get("parent_lease")
    if not fixture and (type(operation).__name__ != "PyCapsule" or type(parent_lease).__name__ != "PyCapsule"):
        _reject("NATIVE_PROVISION_CAPSULE_REQUIRED")
    return NativeProvisionFacts(installation, root, _integer(snapshot["bootstrap_version"]),
        _relative(snapshot["bootstrap_relative_path"]), _relative(snapshot["seed_target"]),
        _relative(snapshot["bundle_relative_path"]), sid, _identity(snapshot["installation_identity"]),
        _identity(snapshot["parent_identity"]), _frozen(platform), parent_lease, operation)


def _native_provision_snapshot(candidate, *, revalidate=False):
    name = "revalidate_provision_evidence" if revalidate else "validate_provision_evidence"
    try:
        snapshot = _object(_native_method(name)(candidate))
        facts = _provision_facts(snapshot)
        raw_policy = snapshot["policy_bytes"]
        return facts, _json(raw_policy), raw_policy
    except VerificationError:
        raise
    except (KeyError, TypeError, ValueError, RuntimeError, OSError):
        raise VerificationError("NATIVE_PROVISION_EVIDENCE_REJECTED") from None


def _production_provision_body(facts, policy):
    read = _native_method("provision_read_file")
    borrow = _native_method("provision_artifact_handle")
    api = _Win32()
    def observe(artifact):
        # Native owns the exact file and ancestor protections through commit.
        handle = borrow(facts.operation, artifact.relative_path)
        path = facts.installation_dir.joinpath(*PurePosixPath(artifact.relative_path).parts)
        return api.observe(handle, path, artifact, policy["publisher_constraints"])
    body = _verify_provision_body(facts, policy, datetime.now(timezone.utc),
        lambda area, relative, limit: read(facts.operation, area, relative, limit), observe,
        finish_time=lambda: datetime.now(timezone.utc))
    # Hashing can be long. Reobserve the actual token/parent/operation after the
    # last artifact read, rather than returning an old native lease observation.
    final_facts, final_policy, _ = _native_provision_snapshot(facts.operation, revalidate=True)
    completed_at = datetime.now(timezone.utc)
    if (final_facts != facts or final_policy != policy or completed_at < body.verified_atUTC
            or any(expiry <= completed_at for expiry in body.metadata_expires.values())):
        _reject("PROVISION_FINAL_FRESHNESS_OR_NATIVE_CHANGED")
    return replace(body, verified_atUTC=completed_at)


def verify_installed_for_provision(native_evidence) -> VerifiedProvisionSeed:
    """Verify a protected installation seed without reading/creating a root.

    Native observation supplies SID/platform/parent identity and stable capsules.
    There is no UUID, registration, current, high-water or epoch read here.
    Missing/unqualified native support or dependencies are HOLD, not substitutes.
    """
    facts, policy, raw_policy = _native_provision_snapshot(native_evidence)
    with _V_LOCK:
        if id(facts.operation) in _ISSUED_PROVISION_OPERATIONS:
            _reject("PROVISION_OPERATION_REISSUE")
        # Failure is terminal for this operation. A second V call cannot issue
        # another start ticket for the same capsule or reset a failed attempt.
        _ISSUED_PROVISION_OPERATIONS[id(facts.operation)] = facts.operation
    body = _production_provision_body(facts, policy)
    issued = object.__new__(VerifiedProvisionSeed)
    values = {"seed": body.seed, "policy": body.policy, "native_evidence": native_evidence,
        "operation": facts.operation, "metadata": body.metadata,
        "metadata_versions": body.metadata_versions, "metadata_sha256": body.metadata_sha256,
        "verified_atUTC": body.verified_atUTC, "artifacts": body.artifacts,
        "seed_bytes": body.seed_bytes, "component_bytes": body.component_bytes,
        "installation_dir": facts.installation_dir, "root_path": facts.root_path, "facts": facts}
    for name, value in values.items():
        object.__setattr__(issued, name, value)
    ticket = _SeedTicket(issued, body, hashlib.sha256(raw_policy).hexdigest(), body.verified_atUTC)
    with _V_LOCK:
        _SEED_TICKETS[id(issued)] = ticket
    return issued


def _begin_seed_check(seed, *, consume):
    with _V_LOCK:
        ticket = _SEED_TICKETS.get(id(seed))
        if type(seed) is not VerifiedProvisionSeed or ticket is None or ticket.issued is not seed:
            _reject("V_ISSUED_PROVISION_SEED_REQUIRED")
        required = "ISSUED" if consume else "STARTED"
        if ticket.state != required:
            _reject("PROVISION_SEED_START_OR_STATE")
        # An overlapping call or a failed check cannot reset or replay the start.
        ticket.state = "CHECKING"
        return ticket


def _recheck_seed(ticket):
    seed, previous = ticket.issued, ticket.body
    facts, policy, policy_bytes = _native_provision_snapshot(seed.operation, revalidate=True)
    if facts != previous.facts or hashlib.sha256(policy_bytes).hexdigest() != ticket.policy_digest:
        _reject("PROVISION_OPERATOR_PARENT_OR_POLICY_CHANGED")
    if datetime.now(timezone.utc) < ticket.last_checked:
        _reject("TRUST_CLOCK_ROLLBACK")
    current = _production_provision_body(facts, policy)
    if (current.seed_bytes != previous.seed_bytes or current.component_bytes != previous.component_bytes
            or current.metadata != previous.metadata or current.artifacts != previous.artifacts
            or current.metadata_versions != previous.metadata_versions
            or current.metadata_sha256 != previous.metadata_sha256
            or current.verified_atUTC < ticket.last_checked):
        _reject("PROVISION_VERIFIED_BYTES_CHANGED")
    ticket.last_checked = current.verified_atUTC


def consume_provision_seed(seed) -> None:
    """One-shot start; revalidation does not consume this start again."""
    ticket = _begin_seed_check(seed, consume=True)
    try:
        _recheck_seed(ticket)
    except BaseException:
        with _V_LOCK:
            ticket.state = "FAILED"
        raise
    with _V_LOCK:
        ticket.state = "STARTED"


def revalidate_provision_seed(seed) -> None:
    """Actual UTC/native/crypto recheck before create and before publication.

    Never call after publication/commit to retroactively decide commit status.
    Success preserves STARTED; no authority is reissued and no handles close.
    """
    ticket = _begin_seed_check(seed, consume=False)
    try:
        _recheck_seed(ticket)
    except BaseException:
        with _V_LOCK:
            ticket.state = "FAILED"
        raise
    with _V_LOCK:
        ticket.state = "STARTED"


def _verify_fixture_provision(*, policy, native_facts, now, read_file, observe_artifact):
    """Same TUF/seed/closure body; data only, never issues/starts a native ticket.

    read_file('bundle', 'metadata/1.root.json', limit), etc.; seed bytes at
    'targets/'+seed_target; component at installation/catalogs/<digest>.json.
    A missing optional next root must raise FileNotFoundError, not return None.
    Fixture facts include SID/identity/platform but need no native capsules.
    """
    return _verify_provision_body(_provision_facts(native_facts, fixture=True), policy,
                                  now, read_file, observe_artifact)


def _location_digest(policy):
    try:
        if importlib.metadata.version("rfc8785") != RFC8785_SUPPLY_PIN.version:
            raise DependencyUnavailable("PINNED_RFC8785_UNAVAILABLE")
        import rfc8785
    except (ImportError, importlib.metadata.PackageNotFoundError):
        raise DependencyUnavailable("PINNED_RFC8785_UNAVAILABLE") from None
    def plain(value):
        if isinstance(value, Mapping):
            return {key: plain(child) for key, child in value.items()}
        if isinstance(value, (list, tuple)):
            return [plain(child) for child in value]
        return value
    try:
        return hashlib.sha256(rfc8785.dumps(plain(policy["root_location_policy"]))).hexdigest()
    except (ValueError, TypeError, OverflowError):
        raise VerificationError("LOCATION_CANONICALIZATION_REJECTED") from None


def _identity_text(value):
    if not isinstance(value, str) or not value or len(value.encode("utf-8", "strict")) > 128:
        _reject("COMPONENT_IDENTITY")
    if any(ord(c) < 32 or 127 <= ord(c) <= 159 for c in value):
        _reject("COMPONENT_IDENTITY")
    return value


def _target_bound(target, data, maximum):
    if target is None:
        _reject("SIGNED_TARGET_MISSING")
    if not 1 <= _integer(target.length) <= maximum or len(data) != target.length:
        _reject("SIGNED_TARGET_LENGTH")
    _digest(target.hashes.get("sha256"))
    target.verify_length_and_hashes(data)  # python-tuf, not a signature substitute.


def _seed_target(trusted, selector, seed_bytes):
    selector = _relative(selector)
    target = trusted.targets.targets.get(selector)
    _target_bound(target, seed_bytes, SEED_LIMIT)
    if _object(target.custom, {"profile", "purpose"}) != {"profile": PROFILE, "purpose": "FRESH_PROVISION_SEED"}:
        _reject("SEED_TARGET_PURPOSE")
    seed = _object(_json(seed_bytes, limit=SEED_LIMIT, depth=4, lexical_integers=True), _SEED_KEYS)
    if (type(seed["schema_version"]) is not int or seed["schema_version"] != 1
            or seed["profile"] != PROFILE or type(seed["initial_epoch"]) is not int
            or seed["initial_epoch"] != 0 or seed["initial_root_state"] != "ABSENT_ONLY"
            or seed["operator_identity_mode"] != "CURRENT_OPERATOR"):
        _reject("SEED_SCHEMA")
    _integer(seed["release_sequence"])
    _integer(seed["minimum_bootstrap"])
    component_selector = _relative(seed["component_target"])
    if component_selector.casefold() == selector.casefold():
        _reject("SEED_COMPONENT_TARGET_ALIAS")
    for selected in (selector, component_selector):
        if sum(name.casefold() == selected.casefold() for name in trusted.targets.targets) != 1:
            _reject("SEED_COMPONENT_TARGET_ALIAS")
    for key in ("component_digest", "release_digest", "active_slot_digest", "root_location_policy_sha256"):
        _digest(seed[key])
    for key in ("version", "component_id"):
        _identity_text(seed[key])
    for key in ("product", "channel"):
        if not isinstance(seed[key], str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", seed[key], re.ASCII):
            _reject("SEED_PRODUCT_CHANNEL")
    if _object(seed["platform"], set(_PLATFORM)) != _PLATFORM:
        _reject("SEED_PLATFORM")
    return seed


def _cross_bind_seed(seed, custom, catalog, policy, facts, component_digest):
    if seed["product"] != policy["product"] or seed["channel"] != policy["channel"]:
        _reject("SEED_POLICY_IDENTITY")
    expected_platform = _object(policy.get("diagnostic_target"), set(_PLATFORM))
    if seed["platform"] != expected_platform:
        _reject("SEED_PLATFORM_POLICY")
    if isinstance(facts, NativeProvisionFacts) and facts.platform != expected_platform:
        _reject("NATIVE_PLATFORM_POLICY")
    for key in ("profile", "product", "channel", "version", "component_id", "release_sequence", "release_digest"):
        if seed[key] != custom[key] or seed[key] != catalog[key]:
            _reject("SEED_COMPONENT_BINDING")
    if (custom["os"] != seed["platform"]["os"]
            or custom["architecture"] != seed["platform"]["architecture"]
            or seed["minimum_bootstrap"] != _integer(custom["minimum_bootstrap"])
            or seed["minimum_bootstrap"] > facts.bootstrap_version):
        _reject("SEED_BOOTSTRAP_PLATFORM_BINDING")
    _equal_digest(seed["component_digest"], component_digest)
    _equal_digest(seed["active_slot_digest"], catalog["active_slot_digest"])
    _equal_digest(seed["root_location_policy_sha256"], _location_digest(policy))


def _fresh_component(trusted, seed, component_bytes, policy, facts):
    target = trusted.targets.targets.get(seed["component_target"])
    _target_bound(target, component_bytes, METADATA_LIMIT)
    _equal_digest(target.hashes["sha256"], seed["component_digest"])
    custom = _object(target.custom, {"profile", "product", "channel", "version", "release_sequence",
        "release_digest", "component_id", "os", "architecture", "minimum_bootstrap"})
    _integer(custom["release_sequence"])
    _integer(custom["minimum_bootstrap"])
    for key in ("version", "component_id"):
        _identity_text(custom[key])
    catalog = _object(_json(component_bytes), {"schema_version", "profile", "product", "channel", "version",
        "release_sequence", "release_digest", "component_id", "active_slot_digest", "artifacts"})
    if type(catalog["schema_version"]) is not int or catalog["schema_version"] != 1:
        _reject("CATALOG_SCHEMA")
    _integer(catalog["release_sequence"])
    _cross_bind_seed(seed, custom, catalog, policy, facts, target.hashes["sha256"])
    artifacts = _artifacts(catalog["artifacts"], facts.bootstrap_relative_path, policy)
    table = json.dumps(catalog["artifacts"], sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")
    _equal_digest(hashlib.sha256(table).hexdigest(), seed["active_slot_digest"])
    return artifacts


def _metadata_version(data):
    return _integer(_object(_json(data).get("signed"))["version"])


def _verify_provision_body(facts, policy, now, read_file, observe, *, finish_time=None):
    """Real offline fresh verification; neither creates nor reads a control root."""
    implementation, envelope_type, _ = _load_tuf()
    policy, root_data = _policy(policy)
    if policy.get("provisioning_authorized") is not True:
        _reject("PROVISIONING_POLICY_NOT_AUTHORIZED")
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset().total_seconds() != 0:
        _reject("TRUST_TIME_ENCODING")
    metadata = {}
    def read(area, relative, maximum=METADATA_LIMIT, *, optional=False):
        _relative(relative)
        try:
            data = read_file(area, relative, maximum)
        except FileNotFoundError:
            if optional:
                raise
            _reject("CACHE_INCOMPLETE_OR_UNREADABLE")
        except (OSError, KeyError):
            _reject("CACHE_INCOMPLETE_OR_UNREADABLE")
        _json(data, limit=maximum)
        if area == "bundle" and relative.startswith("metadata/"):
            metadata[relative] = data
        return data
    try:
        trusted = implementation(root_data, envelope_type.METADATA)
        trusted.reference_time = now
        anchor_version = _integer(policy["tuf_root_anchor"]["version"])
        if _integer(trusted.root.version) != anchor_version:
            _reject("ROOT_ANCHOR_VERSION")
        cached_root = read("bundle", f"metadata/{anchor_version}.root.json")
        if cached_root != root_data:
            _reject("ROOT_ANCHOR_CACHE_MISMATCH")
        for _ in range(MAX_ROOT_ROTATIONS):
            version = _integer(trusted.root.version)
            if version == (1 << 63) - 1:
                break
            try:
                next_root = read("bundle", f"metadata/{version + 1}.root.json", optional=True)
            except FileNotFoundError:
                break
            _metadata_version(next_root)
            trusted.update_root(next_root)
            cached_root = next_root
        else:
            if trusted.root.version < (1 << 63) - 1:
                try:
                    read("bundle", f"metadata/{trusted.root.version + 1}.root.json", optional=True)
                except FileNotFoundError:
                    pass
                else:
                    _reject("ROOT_ROTATION_BOUND")
        timestamp = read("bundle", "metadata/timestamp.json")
        snapshot = read("bundle", "metadata/snapshot.json")
        targets = read("bundle", "metadata/targets.json")
        for data in (timestamp, snapshot, targets):
            _metadata_version(data)
        trusted.update_timestamp(timestamp)
        _require_meta_binding(trusted.timestamp.snapshot_meta)
        if not 1 <= trusted.timestamp.snapshot_meta.length <= METADATA_LIMIT:
            _reject("TUF_HASH_LENGTH_REQUIRED")
        _integer(trusted.timestamp.snapshot_meta.version)
        trusted.update_snapshot(snapshot)
        _require_meta_binding(trusted.snapshot.meta.get("targets.json"))
        if not 1 <= trusted.snapshot.meta["targets.json"].length <= METADATA_LIMIT:
            _reject("TUF_HASH_LENGTH_REQUIRED")
        _integer(trusted.snapshot.meta["targets.json"].version)
        trusted.update_targets(targets)
        roles = ("root", "timestamp", "snapshot", "targets")
        for role in roles:
            _integer(trusted[role].version)
            if trusted[role].is_expired(now):
                _reject("TUF_VERSION_OR_EXPIRY")
        seed_bytes = read("bundle", "targets/" + facts.seed_target, SEED_LIMIT)
        seed = _seed_target(trusted, facts.seed_target, seed_bytes)
        component_bytes = read("installation", f"catalogs/{seed['component_digest']}.json")
        artifacts = _fresh_component(trusted, seed, component_bytes, policy, facts)
        for artifact in artifacts:
            actual = observe(artifact)
            if type(actual) is not _Observation or type(actual.length) is not int:
                _reject("ARTIFACT_OBSERVATION")
            _equal_digest(actual.digest, artifact.digest)
            if actual.length != artifact.length or actual.publisher_sha256 != artifact.publisher_sha256:
                _reject("ARTIFACT_LENGTH_OR_PUBLISHER")
        completed_at = now if finish_time is None else finish_time()
        if completed_at < now or any(trusted[role].is_expired(completed_at) for role in roles):
            _reject("TUF_EXPIRY_OR_CLOCK_CHANGED")
        versions = {role: _integer(trusted[role].version) for role in roles}
        hashes = {"root": hashlib.sha256(cached_root).hexdigest(),
            "timestamp": hashlib.sha256(timestamp).hexdigest(),
            "snapshot": hashlib.sha256(snapshot).hexdigest(), "targets": hashlib.sha256(targets).hexdigest()}
        return _ProvisionVerification(_frozen(seed), _frozen(policy), facts, _frozen(metadata),
            _frozen(versions), _frozen(hashes), completed_at, artifacts, seed_bytes, component_bytes,
            _frozen({role: trusted[role].expires for role in roles}))
    except VerificationError:
        raise
    except Exception:
        raise VerificationError("PROVISION_CHAIN_REJECTED") from None


def verify_installed_current(native_evidence) -> VerifiedInstallation:
    """Native-authenticated preflight; does not confer launch/lock authority."""
    facts, policy = _native_facts(native_evidence)
    api = _Win32()
    def observe(artifact):
        path = _safe_file(facts.installation_dir, artifact.relative_path)
        with api.open_file(path) as handle:
            return api.observe(handle, path, artifact, policy["publisher_constraints"])
    return _verify_cached_current(facts, policy, datetime.now(timezone.utc),
                                  lambda a, p, n: _read_file(facts, a, p, n), observe,
                                  finish_time=lambda: datetime.now(timezone.utc))


def revalidate_locked_current(owner_lease) -> VerifiedInstallation:
    """Reread *all* authority inputs under a real retained Windows root lock.

    OwnerLease contract: native_evidence, installed (the preflight result),
    require_verification_lock(), read_verification_file(area, relative, limit),
    artifact_handle(Artifact). The read method opens/retains metadata/catalog and
    ancestor protections; artifact_handle borrows a protected file handle whose
    lifetime belongs to the owner. Neither method may copy preflight bytes.
    require_verification_lock must check actual OS handle/identity ownership,
    not a caller-controlled Boolean. No owner handle is closed by this module.
    """
    from .windows_owner import OwnerLease
    if type(owner_lease) is not OwnerLease:
        _reject("ROOT_LOCK_OWNER")
    owner_lease.require_verification_lock()
    facts, policy = _native_facts(owner_lease.native_evidence)
    previous = owner_lease.installed
    if type(previous) is not VerifiedInstallation:
        _reject("PREFLIGHT_REQUIRED")
    if facts.seed_target is None:
        _reject("CURRENT_PRODUCER_SEED_SELECTOR_REQUIRED")
    api = _Win32()
    readback = {}
    clock_state = {}
    def observe(artifact):
        handle = owner_lease.artifact_handle(artifact)
        path = facts.installation_dir.joinpath(*PurePosixPath(artifact.relative_path).parts)
        return api.observe(handle, path, artifact, policy["publisher_constraints"])
    verified = _verify_cached_current(facts, policy, datetime.now(timezone.utc),
                                      owner_lease.read_verification_file, observe,
                                      finish_time=lambda: datetime.now(timezone.utc),
                                      seed_target=facts.seed_target, readback=readback,
                                      clock_state=clock_state)
    owner_lease.require_verification_lock()
    if verified != previous:
        _reject("CURRENT_CHANGED_DURING_LOCK")
    seed_bytes = readback[("root", "trust/provision-seed.json")]
    host = next(artifact for artifact in verified.artifacts if artifact.role == "B_HOST")
    material = _frozen({"root_id": facts.root_id, "release_digest": verified.release_digest,
        "component_digest": verified.component_digest, "active_slot_digest": verified.active_slot_digest,
        "component_target": verified.current_record["component_target"], "seed_target": facts.seed_target,
        "seed_sha256": hashlib.sha256(seed_bytes).hexdigest(), "seed_bytes": seed_bytes,
        "producer_host": {"relative_path": host.relative_path, "digest": host.digest, "length": host.length},
        "files": [{"name": area + "/" + relative, "digest": hashlib.sha256(data).hexdigest(),
                   "length": len(data), "bytes": data} for (area, relative), data in sorted(readback.items())]})
    with _V_LOCK:
        ticket = {"verified": verified, "owner": owner_lease, "material": material, "state": "READY",
                  "facts": facts, "checked_at": clock_state["verified_at"], "expires": clock_state["expires"]}
        _LOCKED_VERIFICATIONS[id(verified)] = ticket
    try:
        # This may perform same-bytes durability I/O. It is not a readonly
        # consistency claim, a file-flush Boolean, or permission to repair bytes.
        owner_lease.establish_current_commit(verified)
        with _V_LOCK:
            if ticket["state"] != "CONSUMED":
                _reject("CURRENT_COMMIT_V_BINDING_NOT_CONSUMED")
    except BaseException:
        with _V_LOCK:
            ticket["state"] = "FAILED"
        raise
    return verified


def consume_locked_verification(verified, owner_lease) -> Mapping:
    """One-use V material for OwnerLease.establish_current_commit only.

    files entries name root/<relative> or installation/<relative>. The owner
    compares their digest/length/bytes to its original retained handles and adds
    registration/epoch/parent/lock identities. Native rows remain exactly
    {name, handle, digest, length}; this material's bytes are not row fields.
    Native must authenticate the same seed/producer binding and mint an opaque
    same-file-set/owner-generation capsule after a qualified barrier. This
    mapping is neither CurrentCommitEvidence nor an epoch/launch grant.
    """
    with _V_LOCK:
        ticket = _LOCKED_VERIFICATIONS.get(id(verified))
        if (type(verified) is not VerifiedInstallation or ticket is None
                or ticket["verified"] is not verified or ticket["owner"] is not owner_lease
                or ticket["state"] != "READY"):
            _reject("LOCKED_V_ISSUER_BINDING_REQUIRED")
        ticket["state"] = "CHECKING"
    try:
        owner_lease.require_verification_lock()
        facts, policy = _native_facts(owner_lease.native_evidence)
        now = datetime.now(timezone.utc)
        if (facts != ticket["facts"] or policy != verified.policy or now < ticket["checked_at"]
                or any(expiry <= now for expiry in ticket["expires"].values())):
            _reject("CURRENT_V_NATIVE_OR_FRESHNESS_CHANGED")
        owner_lease.require_verification_lock()
    except BaseException:
        with _V_LOCK:
            ticket["state"] = "FAILED"
        raise
    with _V_LOCK:
        ticket["state"] = "CONSUMED"
        return ticket["material"]


def _verify_fixture_current(*, policy, native_facts, now, read_file, observe_artifact):
    """Explicit in-process fixture seam; real crypto dependencies are required.

    read_file(area: 'root'|'installation', relative: str, max_bytes: int)->bytes.
    observe_artifact(Artifact)->_Observation: hash the fixture's actual bytes;
    fixture publisher observations are explicitly not WinVerifyTrust evidence.
    No production callsite accepts these callbacks, policy or clock values.
    """
    facts = _facts(native_facts)
    return _verify_cached_current(facts, policy, now, read_file, observe_artifact,
                                  seed_target=facts.seed_target)


def _verify_cached_current(facts, policy, now, read_file, observe, *, finish_time=None,
                           seed_target=None, readback=None, clock_state=None):
    implementation, envelope_type, _ = _load_tuf()
    policy, root_data = _policy(policy)
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset().total_seconds() != 0:
        _reject("TRUST_TIME_ENCODING")

    def read(area, relative, maximum=METADATA_LIMIT):
        try:
            data = read_file(area, relative, maximum)
        except (OSError, KeyError):
            _reject("CACHE_INCOMPLETE_OR_UNREADABLE")
        _json(data, limit=maximum)  # Bound bytes before TUF parsing.
        if readback is not None:
            key = (area, relative)
            if key in readback and readback[key] != data:
                _reject("VERIFICATION_BYTES_CHANGED")
            readback[key] = data
        return data

    current = _json(read("root", "control/installed-current.json"))
    _object(current, {"profile", "state", "root_id", "component_target", "component_digest",
                      "release_digest", "active_slot_digest", "release_sequence",
                      "metadata_versions", "accepted_at"})
    if current["profile"] != PROFILE or current["state"] != "ACCEPTED_CURRENT" or current["root_id"] != facts.root_id:
        _reject("ACCEPTED_CURRENT_REQUIRED")
    target_name = _relative(current["component_target"])
    component_digest = _digest(current["component_digest"])
    release_digest = _digest(current["release_digest"])
    slot_digest = _digest(current["active_slot_digest"])
    release_sequence = _integer(current["release_sequence"])
    active = _json(read("root", "control/active-current.json"))
    _object(active, {"root_id", "component_digest", "active_slot_digest"})
    if active != {k: current[k] for k in active}:
        _reject("ACTIVE_CURRENT_MISMATCH")
    high = _json(read("root", "trust/high-water.json"))
    _object(high, {"root_id", "metadata_versions", "metadata_sha256", "release_sequence",
                   "accepted_component_digest", "accepted_release_digest", "accepted_slot_digest",
                   "last_trusted_time"})
    _integer(high["release_sequence"])
    if (high["root_id"] != facts.root_id or high["release_sequence"] != release_sequence
            or high["accepted_component_digest"] != component_digest
            or high["accepted_release_digest"] != release_digest or high["accepted_slot_digest"] != slot_digest):
        _reject("HIGH_WATER_CURRENT_MISMATCH")
    accepted_at, trusted_time = _utc(current["accepted_at"]), _utc(high["last_trusted_time"])
    if not accepted_at <= trusted_time <= now:
        _reject("TRUST_CLOCK_ROLLBACK")
    roles = {"root", "timestamp", "snapshot", "targets"}
    versions = _object(high["metadata_versions"], roles)
    hashes = _object(high["metadata_sha256"], roles)
    _object(current["metadata_versions"], roles)
    for role in roles:
        _integer(versions[role])
        _digest(hashes[role])
        if type(current["metadata_versions"][role]) is not int or current["metadata_versions"][role] != versions[role]:
            _reject("HIGH_WATER_VERSION_MISMATCH")
    anchor_version = policy["tuf_root_anchor"]["version"]
    if not anchor_version <= versions["root"] <= anchor_version + MAX_ROOT_ROTATIONS:
        _reject("ROOT_ROLLBACK_OR_ROTATION_BOUND")
    try:
        trusted = implementation(root_data, envelope_type.METADATA)
        # The production clock is UTC now; fixtures can fix it explicitly.
        trusted.reference_time = now
        if trusted.root.version != anchor_version:
            _reject("ROOT_ANCHOR_VERSION")
        cached_root = read("root", f"trust/metadata/{anchor_version}.root.json")
        if cached_root != root_data:
            _reject("ROOT_ANCHOR_CACHE_MISMATCH")
        for version in range(anchor_version + 1, versions["root"] + 1):
            cached_root = read("root", f"trust/metadata/{version}.root.json")
            trusted.update_root(cached_root)
        _equal_digest(hashlib.sha256(cached_root).hexdigest(), hashes["root"])
        timestamp = read("root", "trust/metadata/timestamp.json")
        snapshot = read("root", "trust/metadata/snapshot.json")
        targets = read("root", "trust/metadata/targets.json")
        for role, data in (("timestamp", timestamp), ("snapshot", snapshot), ("targets", targets)):
            _equal_digest(hashlib.sha256(data).hexdigest(), hashes[role])
        trusted.update_timestamp(timestamp)
        _require_meta_binding(trusted.timestamp.snapshot_meta)
        trusted.update_snapshot(snapshot)  # Never trusted=True: verify hash+length.
        _require_meta_binding(trusted.snapshot.meta.get("targets.json"))
        trusted.update_targets(targets)
        for role in roles:
            if trusted[role].version != versions[role] or trusted[role].is_expired(now):
                _reject("TUF_VERSION_OR_EXPIRY")
        # This narrow offline profile consumes a top-level component target.
        target = trusted.targets.targets.get(target_name)
        if target is None:
            _reject("COMPONENT_TARGET_MISSING")
        _integer(target.length, 0)
        _equal_digest(target.hashes.get("sha256"), component_digest)
        catalog_bytes = read("installation", f"catalogs/{component_digest}.json")
        target.verify_length_and_hashes(catalog_bytes)
        custom = _object(target.custom, {"profile", "product", "channel", "version", "release_sequence",
                                         "release_digest", "component_id", "os", "architecture", "minimum_bootstrap"})
        if (custom["profile"] != PROFILE or custom["product"] != policy["product"]
                or custom["channel"] != policy["channel"] or custom["os"] != "windows"
                or custom["architecture"] != "x64" or custom["release_sequence"] != release_sequence):
            _reject("COMPONENT_POLICY_MISMATCH")
        _integer(custom["release_sequence"])
        if _integer(custom["minimum_bootstrap"]) > facts.bootstrap_version:
            _reject("BOOTSTRAP_TOO_OLD")
        _equal_digest(custom["release_digest"], release_digest)
        if not isinstance(custom["version"], str) or not custom["version"] or not isinstance(custom["component_id"], str) or not custom["component_id"]:
            _reject("COMPONENT_IDENTITY")
    except VerificationError:
        raise
    except Exception:
        # Never leak library exceptions which can include attacker file values.
        raise VerificationError("TUF_CHAIN_REJECTED") from None
    catalog = _json(catalog_bytes)
    _object(catalog, {"schema_version", "profile", "product", "channel", "version", "release_sequence",
                      "release_digest", "component_id", "active_slot_digest", "artifacts"})
    if type(catalog["schema_version"]) is not int or catalog["schema_version"] != 1:
        _reject("CATALOG_SCHEMA")
    for key in ("profile", "product", "channel", "version", "release_sequence", "release_digest", "component_id"):
        if catalog[key] != custom[key]:
            _reject("CATALOG_TARGET_MISMATCH")
    _integer(catalog["release_sequence"])
    _equal_digest(catalog["active_slot_digest"], slot_digest)
    artifacts = _artifacts(catalog["artifacts"], facts.bootstrap_relative_path, policy)
    # A deterministic UTF-8 JSON encoding of the closed artifact table, with no
    # floats or arbitrary objects. This digest is identity, never authentication.
    table_bytes = json.dumps(catalog["artifacts"], sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")
    _equal_digest(hashlib.sha256(table_bytes).hexdigest(), slot_digest)
    if seed_target is not None:
        try:
            seed = _seed_target(trusted, seed_target, read("root", "trust/provision-seed.json", SEED_LIMIT))
            if seed["component_target"] != target_name:
                _reject("CURRENT_SEED_COMPONENT_TARGET")
            _cross_bind_seed(seed, custom, catalog, policy, facts, component_digest)
        except VerificationError:
            raise
        except Exception:
            raise VerificationError("CURRENT_PRODUCER_SEED_REJECTED") from None
    for artifact in artifacts:
        try:
            actual = observe(artifact)
        except (OSError, KeyError):
            _reject("ARTIFACT_VERIFICATION_UNAVAILABLE")
        if type(actual) is not _Observation:
            _reject("ARTIFACT_OBSERVATION")
        _equal_digest(actual.digest, artifact.digest)
        if type(actual.length) is not int or actual.length != artifact.length:
            _reject("ARTIFACT_LENGTH")
        if actual.publisher_sha256 != artifact.publisher_sha256:
            _reject("PUBLISHER_MISMATCH")
    # Large installed files must not turn a timestamp checked at the beginning
    # into permission after its expiry, or hide a clock rollback during hashing.
    completed_at = now if finish_time is None else finish_time()
    if completed_at < now or any(trusted[role].is_expired(completed_at) for role in roles):
        _reject("TUF_EXPIRY_OR_CLOCK_CHANGED")
    if clock_state is not None:
        clock_state.update(verified_at=completed_at,
                           expires=_frozen({role: trusted[role].expires for role in roles}))
    return VerifiedInstallation(facts.installation_dir, facts.root_path, facts.root_id,
                                release_digest, component_digest, slot_digest,
                                facts.bootstrap_version, artifacts, _frozen(policy), _frozen(current))


def _require_meta_binding(meta):
    if meta is None or meta.length is None or meta.hashes is None:
        _reject("TUF_HASH_LENGTH_REQUIRED")
    _integer(meta.length, 0)
    _digest(meta.hashes.get("sha256"))


def _artifacts(table, bootstrap_path, policy):
    if not isinstance(table, list) or not 5 <= len(table) <= MAX_ARTIFACTS:
        _reject("ARTIFACT_TABLE_BOUND")
    result, paths, special = [], set(), {}
    pins = _certificate_pins(policy["publisher_constraints"])
    for row in table:
        _object(row, {"relative_path", "digest", "length", "role", "lifetime", "publisher_sha256"})
        path = _relative(row["relative_path"])
        if path.casefold() in paths:
            _reject("ARTIFACT_PATH_COLLISION")
        paths.add(path.casefold())
        if (not isinstance(row["role"], str) or row["role"] not in _ROLES
                or not isinstance(row["lifetime"], str) or row["lifetime"] not in {"self", "child", "shared"}):
            _reject("ARTIFACT_ROLE_LIFETIME")
        publisher = row["publisher_sha256"]
        if PurePosixPath(path).suffix.lower() in _NATIVE_SUFFIXES:
            if _digest(publisher) not in pins:
                _reject("PUBLISHER_POLICY")
        elif publisher is not None:
            _reject("UNSUPPORTED_SIGNATURE_FORMAT")
        artifact = Artifact(path, _digest(row["digest"]), _integer(row["length"], 0),
                            row["role"], row["lifetime"], publisher)
        if artifact.role in {"B_HOST", "M_RUNTIME", "M_MAIN", "M_ADDON"}:
            if artifact.role in special:
                _reject("DUPLICATE_ARTIFACT_ROLE")
            special[artifact.role] = artifact
        result.append(artifact)
    if set(special) != {"B_HOST", "M_RUNTIME", "M_MAIN", "M_ADDON"}:
        _reject("INSTALLED_COMPONENT_CLOSURE")
    if (special["B_HOST"].relative_path != bootstrap_path
            or special["M_MAIN"].relative_path != "dist/main/index.cjs"
            or special["M_ADDON"].relative_path != "dist/native/qa_b_startup_peer.node"):
        _reject("INSTALLED_ENTRY_PATH")
    if (PurePosixPath(special["B_HOST"].relative_path).suffix.lower() != ".exe"
            or PurePosixPath(special["M_RUNTIME"].relative_path).suffix.lower() != ".exe"):
        _reject("INSTALLED_IMAGE_TYPE")
    if special["B_HOST"].lifetime not in {"self", "shared"} or any(special[r].lifetime not in {"child", "shared"} for r in ("M_RUNTIME", "M_MAIN", "M_ADDON")):
        _reject("ARTIFACT_ROLE_LIFETIME")
    helpers = [a for a in result if a.relative_path == "dist/main/control-request-boundary.js"]
    if (len(helpers) != 1 or helpers[0].role != "RESOURCE"
            or helpers[0].lifetime not in {"child", "shared"}):
        _reject("INSTALLED_M_HELPER_CLOSURE")
    for path in paths:
        if any(str(parent) in paths for parent in PurePosixPath(path).parents if str(parent) != "."):
            _reject("ARTIFACT_PATH_COLLISION")
    return tuple(result)


def verify_publisher(path: Path, constraints: dict) -> None:
    """Real offline WinVerifyTrust + signer leaf DER SHA256 allowlist.

    constraints has exactly certificate_sha256: a nonempty list of lowercase
    SHA256 strings. The caller retains its file/ancestor protection for every
    subsequent use of this result. This convenience call grants no file lease.
    Revocation information must already be cached; no network retrieval occurs.
    """
    api = _Win32()
    pins = _certificate_pins(constraints)
    with api.open_file(Path(path)) as handle:
        digest = api.publisher(handle, Path(path))
    if not any(hmac.compare_digest(digest, pin) for pin in pins):
        _reject("PUBLISHER_MISMATCH")


class _Win32:
    """Lazy read-only Win32 adapter. Construction happens only on invocation."""

    def __init__(self):
        if os.name != "nt":
            _reject("WINDOWS_REQUIRED")
        from ctypes import wintypes as w
        self.w = w
        self.kernel = ctypes.WinDLL("kernel32.dll", use_last_error=True, winmode=0x800)
        self.trust = ctypes.WinDLL("wintrust.dll", use_last_error=True, winmode=0x800)
        self.kernel.CreateFileW.argtypes = [w.LPCWSTR, w.DWORD, w.DWORD, w.LPVOID, w.DWORD, w.DWORD, w.HANDLE]
        self.kernel.CreateFileW.restype = w.HANDLE
        self.kernel.CloseHandle.argtypes = [w.HANDLE]
        self.kernel.CloseHandle.restype = w.BOOL
        self.kernel.GetFileSizeEx.argtypes = [w.HANDLE, ctypes.POINTER(ctypes.c_longlong)]
        self.kernel.GetFileSizeEx.restype = w.BOOL
        self.kernel.SetFilePointerEx.argtypes = [w.HANDLE, ctypes.c_longlong, ctypes.POINTER(ctypes.c_longlong), w.DWORD]
        self.kernel.SetFilePointerEx.restype = w.BOOL
        self.kernel.ReadFile.argtypes = [w.HANDLE, w.LPVOID, w.DWORD, ctypes.POINTER(w.DWORD), w.LPVOID]
        self.kernel.ReadFile.restype = w.BOOL

    @contextmanager
    def open_file(self, path):
        if not path.is_absolute():
            _reject("ARTIFACT_PATH")
        # OPEN_EXISTING, read only, share read only, open reparse point itself.
        handle = self.kernel.CreateFileW(str(path), 0x80000000, 1, None, 3, 0x00200000, None)
        if handle in (None, ctypes.c_void_p(-1).value):
            _reject("ARTIFACT_OPEN_FAILED")
        try:
            yield handle
        finally:
            if not self.kernel.CloseHandle(handle):
                _reject("ARTIFACT_CLOSE_UNKNOWN")

    def observe(self, handle, path, artifact, constraints):
        size, position = ctypes.c_longlong(), ctypes.c_longlong()
        if not self.kernel.GetFileSizeEx(handle, ctypes.byref(size)) or size.value != artifact.length:
            _reject("ARTIFACT_LENGTH")
        if not self.kernel.SetFilePointerEx(handle, 0, ctypes.byref(position), 1):
            _reject("ARTIFACT_SEEK_FAILED")
        digest, total = hashlib.sha256(), 0
        try:
            if not self.kernel.SetFilePointerEx(handle, 0, None, 0):
                _reject("ARTIFACT_SEEK_FAILED")
            buffer, count = ctypes.create_string_buffer(65536), self.w.DWORD()
            while total < artifact.length:
                amount = min(65536, artifact.length - total)
                if not self.kernel.ReadFile(handle, buffer, amount, ctypes.byref(count), None) or not 0 < count.value <= amount:
                    _reject("ARTIFACT_READ_FAILED")
                digest.update(buffer.raw[:count.value])
                total += count.value
            if not self.kernel.ReadFile(handle, buffer, 1, ctypes.byref(count), None) or count.value:
                _reject("ARTIFACT_LENGTH")
        finally:
            if not self.kernel.SetFilePointerEx(handle, position.value, None, 0):
                _reject("ARTIFACT_SEEK_RESTORE_FAILED")
        publisher = None
        if artifact.publisher_sha256 is not None:
            publisher = self.publisher(handle, path)
            if publisher not in _certificate_pins(constraints):
                _reject("PUBLISHER_MISMATCH")
        return _Observation(digest.hexdigest(), total, publisher)

    def publisher(self, handle, path):
        w = self.w
        class GUID(ctypes.Structure):
            _fields_ = [("a", w.DWORD), ("b", w.WORD), ("c", w.WORD), ("d", ctypes.c_ubyte * 8)]
        class FILE_INFO(ctypes.Structure):
            _fields_ = [("size", w.DWORD), ("path", w.LPCWSTR), ("handle", w.HANDLE), ("subject", ctypes.c_void_p)]
        class TRUST_DATA(ctypes.Structure):
            _fields_ = [("size", w.DWORD), ("policy", ctypes.c_void_p), ("sip", ctypes.c_void_p),
                        ("ui", w.DWORD), ("revocation", w.DWORD), ("choice", w.DWORD),
                        ("file", ctypes.POINTER(FILE_INFO)), ("action", w.DWORD), ("state", w.HANDLE),
                        ("url", w.LPCWSTR), ("flags", w.DWORD), ("context", w.DWORD), ("signature", ctypes.c_void_p)]
        class CERT_CONTEXT(ctypes.Structure):
            _fields_ = [("encoding", w.DWORD), ("encoded", ctypes.POINTER(ctypes.c_ubyte)),
                        ("length", w.DWORD), ("info", ctypes.c_void_p), ("store", w.HANDLE)]
        class PROVIDER_CERT(ctypes.Structure):
            # The documented prefix is sufficient to access its CERT_CONTEXT.
            _fields_ = [("size", w.DWORD), ("cert", ctypes.POINTER(CERT_CONTEXT))]
        class PROVIDER_SIGNER(ctypes.Structure):
            _fields_ = [("size", w.DWORD), ("verify_time", w.FILETIME), ("cert_count", w.DWORD),
                        ("certs", ctypes.POINTER(PROVIDER_CERT))]
        action = GUID(0x00AAC56B, 0xCD44, 0x11D0, (ctypes.c_ubyte * 8)(0x8C, 0xC2, 0, 0xC0, 0x4F, 0xC2, 0x95, 0xEE))
        file_info = FILE_INFO(ctypes.sizeof(FILE_INFO), str(path), handle, None)
        data = TRUST_DATA()
        data.size, data.ui, data.choice, data.action = ctypes.sizeof(TRUST_DATA), 2, 1, 1
        data.file = ctypes.pointer(file_info)
        # Revocation chain excluding root, cache-only retrieval, disable MD2/4.
        data.flags = 0x80 | 0x1000 | 0x2000
        verify = self.trust.WinVerifyTrust
        verify.argtypes = [w.HWND, ctypes.POINTER(GUID), ctypes.POINTER(TRUST_DATA)]
        verify.restype = w.LONG
        provider = self.trust.WTHelperProvDataFromStateData
        provider.argtypes, provider.restype = [w.HANDLE], ctypes.c_void_p
        signer = self.trust.WTHelperGetProvSignerFromChain
        signer.argtypes = [ctypes.c_void_p, w.DWORD, w.BOOL, w.DWORD]
        signer.restype = ctypes.POINTER(PROVIDER_SIGNER)
        try:
            if verify(None, ctypes.byref(action), ctypes.byref(data)) != 0:
                _reject("WINVERIFYTRUST_REJECTED")
            chain = provider(data.state)
            signing = signer(chain, 0, False, 0) if chain else None
            if not signing or signing.contents.cert_count < 1 or not signing.contents.certs:
                _reject("PUBLISHER_CERTIFICATE_MISSING")
            certificate = signing.contents.certs[0].cert
            if not certificate or not 0 < certificate.contents.length <= METADATA_LIMIT:
                _reject("PUBLISHER_CERTIFICATE_MISSING")
            encoded = ctypes.string_at(certificate.contents.encoded, certificate.contents.length)
            return hashlib.sha256(encoded).hexdigest()
        finally:
            data.action = 2  # WTD_STATEACTION_CLOSE, including failed verifies.
            if verify(None, ctypes.byref(action), ctypes.byref(data)) != 0:
                _reject("WINVERIFYTRUST_CLOSE_UNKNOWN")
