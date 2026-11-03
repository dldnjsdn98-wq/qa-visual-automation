"""Finite management contract data; no operational imports or side effects."""
import json
import re
from datetime import date

TASK = 'ARCH-DESKTOP-Q0-SPEC-001'
REVISION = 'management-admission-20261005-02'
INPUT_SCHEMA = 'q0-management-input/3'
OBSERVATION_SCHEMA = 'q0-management-observation/3'
REJECTION_SCHEMA = 'q0-management-rejection/1'
DOMAINS = ('LAUNCHER', 'CONTROLLER', 'RUNTIME', 'LOADER', 'WORKER', 'PROVIDER', 'KERNEL_HYPERVISOR')
REASONS = ('SCHEMA_INVALID', 'MISSING_EXPECTED_SOURCE', 'MISSING_TARGET', 'MISSING_VERSION_BINDING', 'MISSING_LICENSE', 'MISSING_ROOT', 'MISSING_RUNTIME_CLOSURE', 'MISSING_EXECUTION_GRANT', 'REAL_TRANSPORT_UNAVAILABLE', 'EXPECTED_OBSERVED_SOURCE_REUSE', 'TARGET_MISMATCH', 'PROVENANCE_UNVERIFIED', 'STALE_EVIDENCE', 'COVERAGE_GAP', 'DECLARATION_ONLY', 'REQUIRED_UNKNOWN', 'ACCESS_DENIED', 'UNSUPPORTED_BINDING', 'EXPECTATION_MISMATCH', 'SYNTHETIC_REAL_MIX', 'CONTROL_ERROR', 'BINDING_ERROR', 'CLOCK_ERROR', 'REQUEST_CUTOFF', 'CANCEL_TIMING_ERROR', 'STOP_UNCONFIRMED', 'WRITER_ERROR', 'EVIDENCE_INCOMPLETE')
FACT_STATUSES = ('OBSERVED', 'DECLARED_ONLY', 'MISSING_INPUT', 'OBSERVED_ABSENT', 'OBSERVED_STOPPED', 'UNKNOWN', 'ACCESS_DENIED', 'UNSUPPORTED', 'TIMEOUT', 'TRUNCATED_OUTPUT', 'NOT_CREATED_UNOBSERVED', 'NOT_RUN')
CATALOGUE = {
    'OBSERVER_ARCH_RESULT': {'processMachine':'U16', 'nativeMachine':'U16', 'wow64Interpretation':'WOW64'},
    'HOST_VERSION_RESULT': {**dict.fromkeys(('product','edition','version','build'),'ID'), 'architecture':'ARCH'},
    'IMAGE_METADATA_RESULT': {'fileIdentity':'ID','sizeBytes':'U64','format':'ID','architecture':'ARCH'},
    'ARTIFACT_ATTESTATION_RESULT': {'issuer':'ID','subjectRef':'ID','artifactDigest':'SHA','scope':'SCOPE','validity':'VALIDITY'},
    'LICENSE_ATTESTATION_RESULT': {'issuer':'ID','imageRef':'ID','useScope':'ID','entitlement':'ENTITLEMENT','validity':'VALIDITY'},
    'RUNTIME_SUPPORT_RESULT': {'driverRef':'ID','runtimeRef':'ID','closureRef':'ID','supportCoverageKeys':'ID_LIST','bindingStatus':'BINDING_STATUS'},
    'GUEST_EFFECTIVE_RESULT': {**dict.fromkeys(('guestCount','vCpu','fixedMemoryBytes','systemDiskBytes','evidenceDiskBytes'),'U64'), **dict.fromkeys(('network','clipboard','sharedFolders','driveRedirect','deviceRedirect','socketBroker','hostProjectMap','hostStoreMap','hostUserdataMap','stoppedEvidenceRetained','originalsPreserved'),'BOOL')},
    'MANAGEMENT_DOMAIN_RESULT': {'domain':'DOMAIN','metric':'METRIC','value':'U64','attribution':'ATTRIBUTION','coverage':'COVERAGE','measuredAt':'STAMP','peak':'U64'},
}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def utc_order(stamp):
    """Order supplied UTC instants with every fractional digit preserved.

    Date validates only the calendar. No datetime microseconds or host clock.
    Removing trailing zeroes makes equivalent fractional spellings equal;
    decimal digit strings then retain exact order within the same second.
    """
    require(type(stamp) is str and len(stamp) <= 48 and stamp.isascii(), 'timestamp bound')
    parts = re.fullmatch(r'(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.(\d+))?(?:Z|\+00:00)', stamp)
    require(parts is not None, 'UTC timestamp syntax')
    year, month, day, hour, minute, second = (int(x) for x in parts.groups()[:6])
    ordinal = date(year, month, day).toordinal()
    require(hour <= 23 and minute <= 59 and second <= 59, 'timestamp time')
    return ordinal, hour, minute, second, (parts.group(7) or '').rstrip('0')

def diagnostic_field(field):
    """Total schema location: preserve safe finite coordinates, never truncate."""
    if type(field) is not str:
        return '$raw'
    field = field.removeprefix('$.')
    if len(field) <= 128 and field.isascii() and re.fullmatch(r'[A-Za-z0-9_.$*]+', field):
        return field
    return '$raw'

def gap(code, field, owner, reason):
    require(code in REASONS and owner in ('PM','ENVIRONMENT','IMAGE_LICENSE','03','08'), 'invalid gap')
    require(len(field.encode('utf-8')) <= 128 and len(reason.encode('utf-8')) <= 1024, 'gap bound')
    return dict(code=code, field=field, owner=owner, reason=reason)

def contract_error(code, message, operation_id=None):
    require(code in REASONS, 'invalid contract code')
    return dict(domain='CONTROLLER', operationId=operation_id, codeKind='CONTRACT', codeOrNull=code, categoryOrNull='Contract', messagePrefix=message, messageComplete=True, sourceRef=None)

def bounded_json(value, limit=1048576):
    """Bound UTF8 staging incrementally; never emit or retain an oversized record."""
    chunks=[]
    total=0
    for text in json.JSONEncoder(ensure_ascii=True, allow_nan=False, separators=(',', ':')).iterencode(value):
        data=text.encode('utf-8')
        total += len(data)
        require(total <= limit, 'serialized quota')
        chunks.append(data)
    return b''.join(chunks)

def capture_error(fn):
    try:
        fn()
    except Exception as exc:
        return type(exc).__name__
    return None
