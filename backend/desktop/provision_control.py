"""Explicit fresh-root provisioning, driven only by the sealed PROVISION entry.

The seed verifier and native operation own authority. This actor never opens a
path, changes permissions, repairs an old root or creates an extra done marker.
Registration publication starts a commit attempt; positive native namespace
durability and readback establish commit. Delivery of the result is separate.
"""
from __future__ import annotations

import json
import re
import uuid
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timezone
from types import MappingProxyType

from .coordinator import StartupResult


_RECOVERY_PROVISIONS: list[object] = []
_ROLES = frozenset({"root", "timestamp", "snapshot", "targets"})
_HASH = re.compile(r"[0-9a-f]{64}\Z", re.ASCII)
_METADATA = re.compile(r"metadata/(?:[1-9][0-9]{0,18}\.root|timestamp|snapshot|targets)\.json\Z", re.ASCII)


@dataclass(frozen=True)
class ProvisionResult(StartupResult):
    commit_state: str = "NOT_ATTEMPTED"


@dataclass(frozen=True)
class InitialRecords:
    records: Mapping
    registration: bytes


def _plain(value):
    if isinstance(value, Mapping):
        return {key: _plain(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_plain(item) for item in value]
    return value


def _encode(record):
    return json.dumps(_plain(record), sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("utf-8")


def _initial_records(verified_seed, created) -> InitialRecords:
    """Derive records after native exclusive creation supplies actual identity."""
    from .windows_owner import EPOCH_RECORD_COUNT, encode_epoch_record, FileIdentity
    if not isinstance(created, Mapping) or set(created) != {"root_id", "identities"}:
        raise RuntimeError("PROVISION_CREATED_FACTS")
    root_id = created["root_id"]
    if not isinstance(root_id, str) or str(uuid.UUID(root_id)) != root_id:
        raise RuntimeError("PROVISION_ROOT_UUID")
    identities = created["identities"]
    if not isinstance(identities, Mapping) or set(identities) != {"root", "control", "trust", "installation"}:
        raise RuntimeError("PROVISION_IDENTITIES")
    for identity in identities.values():
        if not isinstance(identity, Mapping) or set(identity) != {"volume_serial", "file_id"}:
            raise RuntimeError("PROVISION_IDENTITY")
        FileIdentity(identity["volume_serial"], identity["file_id"])
    seed = verified_seed.seed
    versions = dict(verified_seed.metadata_versions)
    hashes = dict(verified_seed.metadata_sha256)
    if set(versions) != _ROLES or set(hashes) != _ROLES:
        raise RuntimeError("PROVISION_METADATA_ROLES")
    if any(type(value) is not int or not 1 <= value <= (1 << 63) - 1 for value in versions.values()):
        raise RuntimeError("PROVISION_METADATA_VERSION")
    if any(not isinstance(value, str) or not _HASH.fullmatch(value) for value in hashes.values()):
        raise RuntimeError("PROVISION_METADATA_DIGEST")
    verified_at = verified_seed.verified_at
    if (not isinstance(verified_at, datetime) or verified_at.tzinfo is None
            or verified_at.utcoffset().total_seconds() != 0):
        raise RuntimeError("PROVISION_VERIFIED_TIME")
    accepted_at = verified_at.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    current = dict(profile="closed-startup/1", state="ACCEPTED_CURRENT", root_id=root_id,
                   component_target=seed["component_target"], component_digest=seed["component_digest"],
                   release_digest=seed["release_digest"], active_slot_digest=seed["active_slot_digest"],
                   release_sequence=seed["release_sequence"], metadata_versions=versions,
                   accepted_at=accepted_at)
    active = {key: current[key] for key in ("root_id", "component_digest", "active_slot_digest")}
    high = dict(root_id=root_id, metadata_versions=versions, metadata_sha256=hashes,
                release_sequence=seed["release_sequence"],
                accepted_component_digest=seed["component_digest"],
                accepted_release_digest=seed["release_digest"],
                accepted_slot_digest=seed["active_slot_digest"], last_trusted_time=accepted_at)
    records = {
        "control/installed-current.json": _encode(current),
        "control/active-current.json": _encode(active),
        "trust/high-water.json": _encode(high),
        "control/epoch.journal": encode_epoch_record(root_id=root_id) * EPOCH_RECORD_COUNT,
        "trust/provision-seed.json": verified_seed.seed_bytes,
    }
    for relative, data in verified_seed.metadata.items():
        if (not isinstance(relative, str) or not _METADATA.fullmatch(relative)
                or type(data) is not bytes or not 0 < len(data) <= 1024 * 1024):
            raise RuntimeError("PROVISION_METADATA_RECORD")
        records["trust/" + relative] = data
    required = {"trust/metadata/timestamp.json", "trust/metadata/snapshot.json", "trust/metadata/targets.json"}
    if not required <= records.keys() or not any(key.endswith(".root.json") for key in records):
        raise RuntimeError("PROVISION_METADATA_INCOMPLETE")
    if type(verified_seed.seed_bytes) is not bytes or not 0 < len(verified_seed.seed_bytes) <= 65536:
        raise RuntimeError("PROVISION_SEED_RECORD")
    registration = _encode({"v": 1, "root_id": root_id, "identities": identities})
    return InitialRecords(MappingProxyType(records), registration)


def _safe_reason(exc):
    value = str(exc)
    return value if re.fullmatch(r"[A-Z][A-Z0-9_]{0,79}", value, re.ASCII) else "PROVISION_REJECTED"


class ProvisionCoordinator:
    """Single-use production actor with in-process seams for source fixtures."""
    def __init__(self, *, verifier, owner_factory):
        self.verifier, self.owner_factory = verifier, owner_factory
        self.owner = self.seed = None
        self.started = False
        self.creation_attempted = False
        self.commit_state = "NOT_ATTEMPTED"

    def _result(self, status, reason):
        return ProvisionResult(status=status, subreason=reason, commit_state=self.commit_state)

    def _hold_recovery(self, reason):
        _RECOVERY_PROVISIONS.append(self)
        try:
            self.owner.retain_recovery(reason)
        except BaseException:
            pass  # Actor/native operation references stay alive; never retry cleanup.
        return self._result("RECOVERY_REQUIRED", reason)

    def run(self, native_evidence):
        if self.started:
            raise RuntimeError("PROVISION_ACTOR_REUSE")
        self.started = True
        try:
            self.seed = self.verifier.verify_installed_for_provision(native_evidence)
            self.owner = self.owner_factory(native_evidence, self.seed)
            # Unsupported rights/OS/namespace qualification must stop before
            # mutation. This is not a test Boolean or a caller-supplied claim.
            self.owner.require_supported()
            self.verifier.consume_provision_seed(self.seed)
            self.verifier.revalidate_provision_seed(self.seed)
            self.creation_attempted = True
            created = self.owner.create_absent()
            prepared = _initial_records(self.seed, created)
            for relative, data in prepared.records.items():
                self.owner.write_record(relative, data)
            self.owner.prepare_records()
            # The final semantic authorization is BEFORE registration publish.
            self.verifier.revalidate_provision_seed(self.seed)
            self.owner.revalidate_before_publish()
            self.commit_state = "COMMIT_ATTEMPTED"
            self.owner.commit(prepared.registration)
            self.commit_state = "COMMITTED"
            # Only owned I/O/handle closure and result delivery remain. No late
            # time/lease check can retroactively change the committed state.
            self.owner.close_committed()
            return self._result("PROVISIONED", "COMMITTED")
        except BaseException as exc:
            reason = _safe_reason(exc)
            if self.owner is None:
                return self._result("PROVISION_HOLD", reason)
            if not self.creation_attempted:
                try:
                    self.owner.close_unstarted()
                    return self._result("PROVISION_HOLD", reason)
                except BaseException:
                    return self._hold_recovery("PROVISION_UNSTARTED_CLOSE_UNKNOWN")
            if self.commit_state == "COMMITTED":
                return self._hold_recovery("COMMITTED_CLEANUP_UNKNOWN")
            if self.commit_state == "COMMIT_ATTEMPTED":
                self.commit_state = "COMMIT_UNKNOWN"
                return self._hold_recovery("COMMIT_UNKNOWN")
            return self._hold_recovery("PROVISION_INCOMPLETE")


def provision(native_evidence):
    from . import installed_verifier
    from .windows_owner import ProvisionOwner
    return ProvisionCoordinator(verifier=installed_verifier, owner_factory=ProvisionOwner).run(native_evidence)
