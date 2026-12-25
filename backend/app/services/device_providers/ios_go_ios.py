"""go-ios (MIT, danielpaulus/go-ios) CLI subprocess wrapper for iOS Black Box devices.

Security boundary:
- Every call is an argv vector run with ``shell=False``; values are never
  interpolated into a shell. UDIDs, bundle ids, ports, xctest names and IPA
  paths are strictly validated before any process is started.
- Every one-shot command has a bounded timeout. Long-running helpers
  (``ios forward`` / ``ios runwda``) are tracked as ``Popen`` handles and
  terminated on ``stop_*`` / :meth:`GoIosClient.close`.
- The tunnel-agent probe only talks to ``127.0.0.1`` with a short timeout and
  bypasses any configured HTTP proxy (``http.client`` direct connection).
- The client itself performs no privileged action. When an elevated
  ``ios tunnel start`` is required (Windows, iOS 17+), it only returns a
  copyable command for the user to run.

The provider wrapper that consumes this client lives in ``ios_wda.py`` (M3-2a).
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import http.client
import json
import logging
import os
from pathlib import Path
import platform
import re
import socket
import subprocess
import threading
from typing import Any, Callable, Mapping

from backend.app import runtime_paths
from backend.app.errors import DomainError

logger = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).resolve().parents[4]

UDID_RE = re.compile(r"^[A-Fa-f0-9-]{8,64}$")
IOS_UDID_HINT_RE = re.compile(r"^(?:[A-Fa-f0-9]{40}|[A-Fa-f0-9]{8}-[A-Fa-f0-9]{16})$")
# Every dot-separated segment must start with an alphanumeric (no leading '-' that
# could be mistaken for a CLI flag by go-ios argument parsing).
BUNDLE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]*(\.[A-Za-z0-9][A-Za-z0-9-]*)+$")
XCTEST_CONFIG_RE = re.compile(r"^[A-Za-z0-9_.-]{1,128}\.xctest$")

IPA_ALLOWED_DIRS = ("demo_game", "storage")
MAX_IPA_BYTES = 4 * 1024 * 1024 * 1024

DEFAULT_TUNNEL_INFO_PORT = 60105
DEFAULT_WDA_PORT = 8100
DEFAULT_WDA_XCTEST_CONFIG = "WebDriverAgentRunner.xctest"
LOOPBACK_HOST = "127.0.0.1"

_DEFAULT_TIMEOUT_S = 20.0
_INSTALL_TIMEOUT_S = 300.0
_MAX_TIMEOUT_S = 600.0
_PROBE_TIMEOUT_S = 0.5
_PROBE_MAX_BYTES = 256 * 1024
_STARTUP_GRACE_S = 0.3
_STOP_TIMEOUT_S = 5.0
_IOS_TUNNEL_MIN_MAJOR = 17
_CREATE_NO_WINDOW = 0x08000000

CommandRunner = Callable[..., "subprocess.CompletedProcess[bytes]"]
PopenFactory = Callable[..., Any]
PathResolver = Callable[[], "Path | str | None"]
HttpProbe = Callable[[str, int, str, float], "tuple[int, bytes] | None"]
TcpProbe = Callable[[str, int, float], bool]


# --------------------------------------------------------------------------- data


@dataclass(frozen=True)
class GoIosDevice:
    udid: str
    name: str | None
    product_type: str | None
    product_version: str | None
    connection_type: str | None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class IosTunnelStatus:
    os_name: str
    go_ios_available: bool
    go_ios_path: str | None
    wintun_available: bool
    wintun_path: str | None
    tunnel_running: bool
    tunnel_info_port: int
    requires_admin_tunnel: bool
    admin_command: str | None
    error: str | None
    tunnel_count: int = 0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ForwardedPortHandle:
    udid: str
    host_port: int
    device_port: int
    pid: int | None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class WdaSessionHandle:
    udid: str
    bundle_id: str
    host_port: int
    pid: int | None
    url: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# --------------------------------------------------------------------------- validation


def _bad(message: str, field: str | None = None, status: int = 400, code: str = "INVALID_REQUEST") -> DomainError:
    return DomainError(status, code, message, field=field, reason=message if field else None)


def validate_udid(udid: Any) -> str:
    if not isinstance(udid, str) or not UDID_RE.fullmatch(udid):
        raise _bad("Invalid udid", "udid")
    return udid


def looks_like_ios_udid(serial: Any) -> bool:
    """True for real Apple UDID shapes (40 hex legacy, or ``8hex-16hex`` on A12+).

    Used only as a routing hint; Android serials (e.g. ``R58M123ABC``,
    ``emulator-5554``, 16-hex) never match.
    """
    return isinstance(serial, str) and bool(IOS_UDID_HINT_RE.fullmatch(serial))


def validate_bundle_id(bundle_id: Any, field: str = "bundle_id") -> str:
    if not isinstance(bundle_id, str) or len(bundle_id) > 255 or not BUNDLE_ID_RE.fullmatch(bundle_id):
        raise _bad("Invalid bundle id", field)
    return bundle_id


def validate_port(port: Any, field: str) -> int:
    if type(port) is not int or not 0 < port < 65536:
        raise _bad(f"{field} must be an integer in 1..65535", field)
    return port


def _validate_timeout(timeout_s: Any) -> float:
    if isinstance(timeout_s, bool) or not isinstance(timeout_s, (int, float)) or not 0 < timeout_s <= _MAX_TIMEOUT_S:
        raise _bad(f"timeout_s must be in (0, {_MAX_TIMEOUT_S:g}]", "timeout_s")
    return float(timeout_s)


def validate_ipa_path(ipa_path: Any, *, repo_root: Path = REPO_ROOT) -> Path:
    """Mirror ``android_adb.validate_apk_path``: ``.ipa`` regular non-link file under allowed roots."""
    if not isinstance(ipa_path, str) or not ipa_path.strip() or "\x00" in ipa_path or len(ipa_path) > 1024:
        raise _bad("Invalid ipa_path", "ipa_path")
    root = repo_root.resolve()
    raw = Path(ipa_path)
    if raw.is_absolute():
        candidate = raw
    else:
        candidate = root / raw
        if not candidate.exists() and runtime_paths.is_managed_app_mode():
            managed_candidate = runtime_paths.default_app_data_dir() / raw
            if managed_candidate.exists():
                candidate = managed_candidate
    if candidate.suffix.lower() != ".ipa":
        raise _bad("ipa_path must end with .ipa", "ipa_path")
    try:
        resolved = candidate.resolve(strict=True)
    except (OSError, RuntimeError):
        raise _bad("ipa file not found", "ipa_path", 404, "RESOURCE_NOT_FOUND") from None
    allowed = [(root / d).resolve() for d in IPA_ALLOWED_DIRS]
    for extra in (runtime_paths.resolve_storage_root().parent, runtime_paths.default_app_data_dir() / "apps"):
        try:
            extra_resolved = extra.resolve()
        except OSError:
            continue
        if extra_resolved not in allowed:
            allowed.append(extra_resolved)
    if not any(resolved.is_relative_to(a) for a in allowed):
        raise _bad("ipa_path must be inside demo_game/, storage/, or app data apps/", "ipa_path")
    # Reject links at the file itself and at every component (resolve() must be identity).
    probe = Path(os.path.abspath(candidate))
    if runtime_paths.is_link_or_reparse(probe) or resolved != probe.resolve():
        raise _bad("ipa_path must not be a symlink", "ipa_path")
    if not runtime_paths._is_regular_file(resolved):
        raise _bad("ipa_path must be a regular file", "ipa_path")
    if resolved.stat().st_size > MAX_IPA_BYTES:
        raise _bad("ipa file too large", "ipa_path", 413, "PAYLOAD_TOO_LARGE")
    return resolved


# --------------------------------------------------------------------------- parsing helpers


def _first_line(text: str, limit: int = 200) -> str:
    for line in text.splitlines():
        line = line.strip()
        if line:
            return line[:limit]
    return ""


def _stderr_summary(raw: bytes | str | None) -> str:
    """Summarize go-ios stderr (JSON log lines ``{"level":..,"msg":..}`` or plain text)."""
    if not raw:
        return ""
    text = raw.decode("utf-8", errors="replace") if isinstance(raw, (bytes, bytearray)) else str(raw)
    for line in reversed(text.splitlines()):
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            return line[:200]
        if isinstance(obj, dict):
            parts = [str(obj[k]) for k in ("msg", "err", "error") if obj.get(k)]
            if parts:
                return ": ".join(parts)[:200]
        return line[:200]
    return ""


def _parse_json_output(raw: bytes | str) -> Any:
    """Parse go-ios stdout: whole-document JSON, else the last line that is valid JSON."""
    text = raw.decode("utf-8", errors="replace") if isinstance(raw, (bytes, bytearray)) else str(raw)
    text = text.strip()
    if not text:
        raise DomainError(502, "GO_IOS_OUTPUT_INVALID", "go-ios returned empty output")
    try:
        return json.loads(text)
    except ValueError:
        pass
    for line in reversed(text.splitlines()):
        line = line.strip()
        if not line or line[0] not in "[{":
            continue
        try:
            return json.loads(line)
        except ValueError:
            continue
    raise DomainError(502, "GO_IOS_OUTPUT_INVALID", f"go-ios returned non-JSON output: {_first_line(text, 120)}")


def _ci_get(obj: Mapping[str, Any], *keys: str) -> Any:
    lowered = {str(k).lower(): v for k, v in obj.items()}
    for key in keys:
        value = lowered.get(key.lower())
        if value not in (None, ""):
            return value
    return None


def _opt_str(value: Any, limit: int = 128) -> str | None:
    if value is None or isinstance(value, (dict, list)):
        return None
    text = str(value).strip()
    return text[:limit] if text else None


def parse_device_list(data: Any) -> list[GoIosDevice]:
    """Accept ``{"deviceList": [...]}`` or a bare list; entries are dicts or UDID strings."""
    if isinstance(data, dict):
        entries = _ci_get(data, "deviceList", "devices")
    else:
        entries = data
    if not isinstance(entries, list):
        return []
    devices: list[GoIosDevice] = []
    seen: set[str] = set()
    for entry in entries:
        if isinstance(entry, str):
            udid, info = entry.strip(), {}
        elif isinstance(entry, dict):
            props = entry.get("Properties")
            info: dict[str, Any] = dict(props) if isinstance(props, dict) else {}
            info.update(entry)
            udid = _opt_str(_ci_get(info, "Udid", "UDID", "SerialNumber", "UniqueDeviceID")) or ""
        else:
            continue
        if not UDID_RE.fullmatch(udid) or udid in seen:
            continue
        seen.add(udid)
        devices.append(
            GoIosDevice(
                udid=udid,
                name=_opt_str(_ci_get(info, "DeviceName", "Name")),
                product_type=_opt_str(_ci_get(info, "ProductType")),
                product_version=_opt_str(_ci_get(info, "ProductVersion")),
                connection_type=_opt_str(_ci_get(info, "ConnectionType")),
            )
        )
    return devices


def _major_version(version: str | None) -> int | None:
    if not version:
        return None
    match = re.match(r"^\s*(\d+)", str(version))
    return int(match.group(1)) if match else None


def _ps_single_quote(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def build_admin_tunnel_command(go_ios_path: str) -> str:
    """Copyable elevated PowerShell command that starts the go-ios tunnel agent."""
    return f"Start-Process -FilePath {_ps_single_quote(go_ios_path)} -ArgumentList 'tunnel','start' -Verb RunAs"


# --------------------------------------------------------------------------- default probes


def _default_http_probe(host: str, port: int, path: str, timeout_s: float) -> tuple[int, bytes] | None:
    if host != LOOPBACK_HOST:
        raise ValueError("tunnel probe only permits 127.0.0.1")
    conn = http.client.HTTPConnection(host, port, timeout=timeout_s)
    try:
        conn.request("GET", path, headers={"Accept": "application/json"})
        resp = conn.getresponse()
        return resp.status, resp.read(_PROBE_MAX_BYTES)
    except (OSError, http.client.HTTPException):
        return None
    finally:
        conn.close()


def _default_tcp_probe(host: str, port: int, timeout_s: float) -> bool:
    if host != LOOPBACK_HOST:
        raise ValueError("tunnel probe only permits 127.0.0.1")
    try:
        with socket.create_connection((host, port), timeout=timeout_s):
            return True
    except OSError:
        return False


# --------------------------------------------------------------------------- client


class GoIosClient:
    """Mockable wrapper around the go-ios ``ios`` CLI."""

    def __init__(
        self,
        *,
        path_resolver: PathResolver | None = None,
        runner: CommandRunner | None = None,
        popen_factory: PopenFactory | None = None,
        http_probe: HttpProbe | None = None,
        tcp_probe: TcpProbe | None = None,
        env: Mapping[str, str] | None = None,
        os_name: str | None = None,
        repo_root: Path = REPO_ROOT,
        default_timeout_s: float = _DEFAULT_TIMEOUT_S,
        startup_grace_s: float = _STARTUP_GRACE_S,
    ) -> None:
        self._env = env
        self._path_resolver = path_resolver or (lambda: runtime_paths.resolve_go_ios_path(self._env))
        self._runner = runner or subprocess.run
        self._popen_factory = popen_factory or subprocess.Popen
        self._http_probe = http_probe or _default_http_probe
        self._tcp_probe = tcp_probe or _default_tcp_probe
        self._os_name = os_name or platform.system() or os.name
        self._repo_root = repo_root
        self._default_timeout_s = _validate_timeout(default_timeout_s)
        self._startup_grace_s = max(0.0, float(startup_grace_s))
        # Re-entrant: start_wda() holds the lock across runwda spawn + forward_port().
        self._lock = threading.RLock()
        self._forwards: dict[tuple[str, int], tuple[ForwardedPortHandle, Any]] = {}
        self._wda: dict[str, tuple[WdaSessionHandle, Any]] = {}

    # ----- executable & process helpers ---------------------------------------

    @property
    def is_windows(self) -> bool:
        return self._os_name.lower() in ("windows", "nt")

    def resolve_path(self) -> str | None:
        try:
            found = self._path_resolver()
        except Exception as exc:  # noqa: BLE001 - resolver errors mean "unavailable"
            logger.debug("go-ios path resolution failed: %s", exc)
            return None
        return str(found) if found is not None else None

    def _require_go_ios(self) -> str:
        path = self.resolve_path()
        if path is None:
            raise DomainError(503, "GO_IOS_UNAVAILABLE", "go-ios executable not found (set QA_GO_IOS_PATH)")
        return path

    def _proc_kwargs(self) -> dict[str, Any]:
        kwargs: dict[str, Any] = {"shell": False, "stdin": subprocess.DEVNULL}
        if os.name == "nt":
            kwargs["creationflags"] = _CREATE_NO_WINDOW
        return kwargs

    def _run(self, args: list[str], *, timeout_s: float | None = None) -> bytes:
        exe = self._require_go_ios()
        timeout = _validate_timeout(timeout_s if timeout_s is not None else self._default_timeout_s)
        argv = [exe, *args]
        try:
            completed = self._runner(argv, capture_output=True, timeout=timeout, check=False, **self._proc_kwargs())
        except subprocess.TimeoutExpired:
            raise DomainError(504, "GO_IOS_TIMEOUT", f"go-ios '{args[0]}' timed out after {timeout:g}s") from None
        except OSError as exc:
            raise DomainError(503, "GO_IOS_UNAVAILABLE", f"go-ios could not be started: {type(exc).__name__}") from None
        if completed.returncode != 0:
            detail = _stderr_summary(completed.stderr) or _stderr_summary(completed.stdout) or "no output"
            raise DomainError(
                502, "GO_IOS_COMMAND_FAILED", f"go-ios '{args[0]}' failed (exit {completed.returncode}): {detail}"
            )
        out = completed.stdout
        if isinstance(out, str):
            return out.encode("utf-8")
        return bytes(out or b"")

    def _spawn(self, args: list[str], what: str) -> Any:
        exe = self._require_go_ios()
        try:
            proc = self._popen_factory(
                [exe, *args], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **self._proc_kwargs()
            )
        except OSError as exc:
            raise DomainError(503, "GO_IOS_UNAVAILABLE", f"go-ios could not be started: {type(exc).__name__}") from None
        if self._startup_grace_s > 0:
            try:
                code = proc.wait(timeout=self._startup_grace_s)
            except subprocess.TimeoutExpired:
                code = None
        else:
            code = proc.poll()
        if code is not None:
            raise DomainError(502, "GO_IOS_COMMAND_FAILED", f"go-ios {what} exited immediately (exit {code})")
        return proc

    @staticmethod
    def _terminate(proc: Any) -> None:
        try:
            if proc.poll() is not None:
                return
            proc.terminate()
            try:
                proc.wait(timeout=_STOP_TIMEOUT_S)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=_STOP_TIMEOUT_S)
        except Exception as exc:  # noqa: BLE001 - best-effort stop, never raise from cleanup
            logger.warning("failed to stop go-ios helper process: %s", exc)

    # ----- discovery -----------------------------------------------------------

    def list_devices(self) -> list[GoIosDevice]:
        return parse_device_list(_parse_json_output(self._run(["list", "--details"])))

    def detect_wintun(self) -> Path | None:
        """Locate ``wintun.dll`` (regular non-link file) used by go-ios' kernel TUN tunnel on Windows."""
        env = self._env if self._env is not None else os.environ
        candidates: list[Path] = []
        go_ios = self.resolve_path()
        if go_ios:
            candidates.append(Path(go_ios).parent / "wintun.dll")
        try:
            bundle = runtime_paths.bundle_root(env)
            if bundle is not None:
                candidates.append(bundle / "runtime" / "go-ios" / "wintun.dll")
            candidates.append(runtime_paths.default_app_data_dir(env) / "runtime" / "go-ios" / "wintun.dll")
        except ValueError:
            pass
        system_root = env.get("SystemRoot") or env.get("SYSTEMROOT") or env.get("windir") or "C:\\Windows"
        if "\x00" not in system_root:
            candidates.append(Path(system_root) / "System32" / "wintun.dll")
        for candidate in candidates:
            if runtime_paths._is_regular_file(candidate):
                return candidate
        return None

    def probe_tunnel_status(
        self,
        tunnel_info_port: int = DEFAULT_TUNNEL_INFO_PORT,
        *,
        ios_version: str | None = None,
    ) -> IosTunnelStatus:
        """PLAN-GAP-04: report tunnel-agent state without ever hanging or elevating.

        ``tunnel_running`` means the go-ios tunnel info agent answered
        ``GET http://127.0.0.1:<port>/tunnels``. If the HTTP probe fails a TCP
        connect fallback distinguishes "port open but not a tunnel agent".
        """
        port = validate_port(tunnel_info_port, "tunnel_info_port")
        go_ios = self.resolve_path()
        wintun = self.detect_wintun() if self.is_windows else None
        major = _major_version(ios_version)
        requires_admin = self.is_windows and (major is None or major >= _IOS_TUNNEL_MIN_MAJOR)

        errors: list[str] = []
        running = False
        tunnel_count = 0
        try:
            response = self._http_probe(LOOPBACK_HOST, port, "/tunnels", _PROBE_TIMEOUT_S)
        except Exception as exc:  # noqa: BLE001 - probe must never raise
            logger.debug("tunnel http probe failed: %s", exc)
            response = None
        if response is not None and response[0] == 200:
            running = True
            try:
                body = json.loads(response[1].decode("utf-8", errors="replace") or "null")
            except ValueError:
                body = None
            if isinstance(body, list):
                tunnel_count = len(body)
            elif isinstance(body, dict):
                tunnel_count = 1
        else:
            try:
                port_open = bool(self._tcp_probe(LOOPBACK_HOST, port, _PROBE_TIMEOUT_S))
            except Exception:  # noqa: BLE001
                port_open = False
            if port_open:
                errors.append(f"127.0.0.1:{port} is open but did not answer /tunnels like a go-ios tunnel agent")

        if go_ios is None:
            errors.append("go-ios executable not found (set QA_GO_IOS_PATH or run scripts/prepare-go-ios.ps1)")
        if self.is_windows and requires_admin and wintun is None and not running:
            errors.append("wintun.dll not found next to go-ios or in System32 (required for the Windows tunnel)")
        if requires_admin and not running and go_ios is not None and not errors:
            errors.append("go-ios tunnel agent is not running; start it from an elevated PowerShell")

        admin_command = build_admin_tunnel_command(go_ios) if (go_ios and self.is_windows and requires_admin) else None
        return IosTunnelStatus(
            os_name=self._os_name,
            go_ios_available=go_ios is not None,
            go_ios_path=go_ios,
            wintun_available=wintun is not None,
            wintun_path=str(wintun) if wintun is not None else None,
            tunnel_running=running,
            tunnel_info_port=port,
            requires_admin_tunnel=requires_admin,
            admin_command=admin_command,
            error="; ".join(errors) if errors else None,
            tunnel_count=tunnel_count,
        )

    # ----- port forwarding -----------------------------------------------------

    def forward_port(self, udid: str, host_port: int, device_port: int) -> ForwardedPortHandle:
        validate_udid(udid)
        validate_port(host_port, "host_port")
        validate_port(device_port, "device_port")
        key = (udid, host_port)
        with self._lock:
            existing = self._forwards.get(key)
            if existing is not None:
                handle, proc = existing
                if proc.poll() is None:
                    if handle.device_port == device_port:
                        return handle
                    raise DomainError(
                        409, "GO_IOS_FORWARD_CONFLICT", f"host port {host_port} is already forwarded for this device"
                    )
                self._forwards.pop(key, None)
            for (_, other_port), (_, other_proc) in self._forwards.items():
                if other_port == host_port and other_proc.poll() is None:
                    raise DomainError(409, "GO_IOS_FORWARD_CONFLICT", f"host port {host_port} is already in use")
            proc = self._spawn(
                ["forward", str(host_port), str(device_port), f"--udid={udid}"], f"forward {host_port}->{device_port}"
            )
            handle = ForwardedPortHandle(udid=udid, host_port=host_port, device_port=device_port, pid=getattr(proc, "pid", None))
            self._forwards[key] = (handle, proc)
            return handle

    def stop_forward(self, udid: str, host_port: int) -> bool:
        validate_udid(udid)
        validate_port(host_port, "host_port")
        with self._lock:
            entry = self._forwards.pop((udid, host_port), None)
        if entry is None:
            return False
        self._terminate(entry[1])
        return True

    def list_forwards(self) -> list[ForwardedPortHandle]:
        with self._lock:
            return [handle for handle, proc in self._forwards.values() if proc.poll() is None]

    # ----- apps ----------------------------------------------------------------

    def list_apps(self, udid: str) -> list[dict[str, str | None]]:
        validate_udid(udid)
        data = _parse_json_output(self._run(["apps", f"--udid={udid}"]))
        if isinstance(data, dict):
            data = _ci_get(data, "apps", "applications") or []
        if not isinstance(data, list):
            raise DomainError(502, "GO_IOS_OUTPUT_INVALID", "go-ios apps returned an unexpected payload")
        apps: dict[str, dict[str, str | None]] = {}
        for entry in data:
            if not isinstance(entry, dict):
                continue
            bundle_id = _opt_str(_ci_get(entry, "CFBundleIdentifier", "bundleId", "BundleID"), 255)
            if not bundle_id or not BUNDLE_ID_RE.fullmatch(bundle_id):
                continue
            apps[bundle_id] = {
                "bundle_id": bundle_id,
                "name": _opt_str(_ci_get(entry, "CFBundleDisplayName", "CFBundleName", "name")),
                "version": _opt_str(_ci_get(entry, "CFBundleShortVersionString", "CFBundleVersion", "version"), 64),
            }
        return [apps[k] for k in sorted(apps)]

    @staticmethod
    def _pid_from_output(raw: bytes) -> int | None:
        try:
            data = _parse_json_output(raw)
        except DomainError:
            return None
        if isinstance(data, dict):
            pid = _ci_get(data, "pid")
            if isinstance(pid, int) and not isinstance(pid, bool) and pid > 0:
                return pid
        return None

    def launch_app(self, udid: str, bundle_id: str) -> dict[str, Any]:
        validate_udid(udid)
        validate_bundle_id(bundle_id)
        out = self._run(["launch", bundle_id, f"--udid={udid}"])
        return {"udid": udid, "bundle_id": bundle_id, "action": "start", "pid": self._pid_from_output(out), "ok": True}

    def kill_app(self, udid: str, bundle_id: str) -> dict[str, Any]:
        validate_udid(udid)
        validate_bundle_id(bundle_id)
        self._run(["kill", bundle_id, f"--udid={udid}"])
        return {"udid": udid, "bundle_id": bundle_id, "action": "stop", "ok": True}

    def install_ipa(self, udid: str, ipa_path: str) -> dict[str, Any]:
        validate_udid(udid)
        path = validate_ipa_path(ipa_path, repo_root=self._repo_root)
        self._run(["install", f"--path={path}", f"--udid={udid}"], timeout_s=_INSTALL_TIMEOUT_S)
        return {"udid": udid, "artifact_path": str(path), "ipa_path": str(path), "ok": True}

    # ----- WebDriverAgent ------------------------------------------------------

    def start_wda(
        self,
        udid: str,
        bundle_id: str,
        port: int = DEFAULT_WDA_PORT,
        *,
        test_runner_bundle_id: str | None = None,
        xctest_config: str = DEFAULT_WDA_XCTEST_CONFIG,
        device_port: int = DEFAULT_WDA_PORT,
    ) -> WdaSessionHandle:
        """Run WDA via ``ios runwda`` and forward ``127.0.0.1:<port>`` to the device WDA port."""
        validate_udid(udid)
        validate_bundle_id(bundle_id)
        runner_id = validate_bundle_id(test_runner_bundle_id or bundle_id, "test_runner_bundle_id")
        if not isinstance(xctest_config, str) or not XCTEST_CONFIG_RE.fullmatch(xctest_config):
            raise _bad("Invalid xctest_config", "xctest_config")
        validate_port(port, "port")
        validate_port(device_port, "device_port")
        # Serialized end-to-end: two concurrent callers can no longer both pass the
        # "not running" check and leak a duplicate runwda process (TOCTOU).
        with self._lock:
            existing = self._wda.get(udid)
            if existing is not None:
                if existing[1].poll() is None:
                    if existing[0].bundle_id == bundle_id and existing[0].host_port == port:
                        return existing[0]
                    raise DomainError(409, "GO_IOS_WDA_CONFLICT", "WebDriverAgent is already running for this device")
                self._wda.pop(udid, None)
            proc = self._spawn(
                [
                    "runwda",
                    f"--bundleid={bundle_id}",
                    f"--testrunnerbundleid={runner_id}",
                    f"--xctestconfig={xctest_config}",
                    f"--udid={udid}",
                ],
                "runwda",
            )
            try:
                self.forward_port(udid, port, device_port)
            except BaseException:
                self._terminate(proc)
                raise
            handle = WdaSessionHandle(
                udid=udid,
                bundle_id=bundle_id,
                host_port=port,
                pid=getattr(proc, "pid", None),
                url=f"http://{LOOPBACK_HOST}:{port}",
            )
            self._wda[udid] = (handle, proc)
            return handle

    def get_wda(self, udid: str) -> WdaSessionHandle | None:
        """Return the live WDA session handle for ``udid`` (None if absent or exited)."""
        validate_udid(udid)
        with self._lock:
            entry = self._wda.get(udid)
        if entry is None or entry[1].poll() is not None:
            return None
        return entry[0]

    def stop_wda(self, udid: str) -> bool:
        validate_udid(udid)
        with self._lock:
            entry = self._wda.pop(udid, None)
        if entry is None:
            return False
        handle, proc = entry
        self.stop_forward(udid, handle.host_port)
        self._terminate(proc)
        return True

    def close(self) -> None:
        """Terminate every tracked helper process (forwards and WDA runners)."""
        with self._lock:
            procs = [proc for _, proc in self._wda.values()] + [proc for _, proc in self._forwards.values()]
            self._wda.clear()
            self._forwards.clear()
        for proc in procs:
            self._terminate(proc)
