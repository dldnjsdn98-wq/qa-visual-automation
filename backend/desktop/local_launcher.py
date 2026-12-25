"""Lightweight local/desktop development launcher for Backend API + OCR worker.

Preserves the sealed native host path (`backend/desktop/api_supervisor.py` and
`desktop/bootstrap/`) untouched while giving local developers and the desktop
shell a single fail-closed entry point that:
  1. Builds and self-verifies a temporary fail-closed OCR admission manifest
     (JSON + SHA256) from `worker/ocr/profiles/registered/` for the active OS.
  2. Injects validated `QA_OCR_PYTHON` / `QA_OCR_MODEL_ROOT` / `QA_OCR_ADMISSION_*`
     into the API (`uvicorn`) and optional `OCRRunner` worker subprocesses.
  3. Supervises both child processes with clean shutdown and temp cleanup.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from typing import Callable, Mapping, Sequence
from urllib.error import URLError
from urllib.request import urlopen

from backend.app import runtime_paths
from backend.app.workers.ocr import resolve_ocr_python
from backend.app.workers.ocr_admission import load_admission_snapshot


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8001
ALLOWED_LOCAL_HOSTS = frozenset({"127.0.0.1", "::1", "localhost"})
DEFAULT_RELEASE_ID = "local-dev"
# Legacy cache locations (kept for backward-compatible imports; resolution is
# delegated to backend.app.runtime_paths).
DEFAULT_CACHED_WINDOWS_VENV = runtime_paths.legacy_ocr_python_path()
DEFAULT_CACHED_MODEL_ROOT = runtime_paths.legacy_ocr_model_root()


class LauncherConfigError(ValueError):
    """Raised when launcher configuration violates local safety/fail-closed rules."""


@dataclass(frozen=True, slots=True)
class LocalAdmission:
    path: Path
    sha256: str
    worker_target: str
    release_id: str
    profile_ids: tuple[str, ...]

    def env_vars(self) -> dict[str, str]:
        return {
            "QA_OCR_ADMISSION_PATH": str(self.path),
            "QA_OCR_ADMISSION_SHA256": self.sha256,
            "QA_OCR_WORKER_TARGET": self.worker_target,
            "QA_OCR_RELEASE_ID": self.release_id,
        }


def default_worker_target(system_name: str | None = None) -> str:
    system = (system_name or platform.system()).lower()
    if system == "windows":
        return "windows-amd64-cpython312"
    if system == "linux":
        return "linux-x86_64"
    return f"{system}-local"


def validate_local_host(host: str) -> str:
    if not isinstance(host, str) or host not in ALLOWED_LOCAL_HOSTS:
        raise LauncherConfigError(
            f"Local launcher only permits loopback hosts {sorted(ALLOWED_LOCAL_HOSTS)}, got {host!r}"
        )
    return host


def validate_port(port: int) -> int:
    if type(port) is not int or not (1 <= port <= 65535):
        raise LauncherConfigError(f"Invalid TCP port: {port!r}")
    return port


def _profile_platform_system(manifest: Mapping[str, object]) -> str | None:
    options = manifest.get("engine_options")
    if not isinstance(options, list):
        return None
    for option in options:
        if (
            isinstance(option, Mapping)
            and option.get("name") == "platform_system"
            and isinstance(option.get("value"), str)
        ):
            return option["value"]
    return None


def build_local_admission_payload(
    *,
    worker_target: str | None = None,
    release_id: str = DEFAULT_RELEASE_ID,
    platform_system: str | None = None,
    profile_ids: Sequence[str] | None = None,
) -> dict[str, object]:
    """Select qualified registered OCR profiles and build an admission payload."""
    from worker.ocr.profiles import iter_profile_documents

    target_platform = platform.system() if platform_system is None else platform_system
    resolved_target = worker_target or default_worker_target(target_platform)
    wanted = set(profile_ids) if profile_ids is not None else None

    entries: list[dict[str, str]] = []
    for doc in sorted(iter_profile_documents(), key=lambda d: d.profile_id):
        if not doc.production_eligible:
            continue
        qual = doc.manifest.get("qualification")
        if not isinstance(qual, Mapping) or qual.get("status") != "QUALIFIED":
            continue
        doc_platform = _profile_platform_system(doc.manifest)
        if target_platform and doc_platform != target_platform:
            continue
        if wanted is not None and doc.profile_id not in wanted:
            continue
        entries.append({"profile_id": doc.profile_id, "profile_digest": doc.sha256})

    if not entries:
        raise LauncherConfigError(
            f"No qualified registered OCR profiles found for platform={target_platform!r}"
        )

    return {
        "schema_version": 1,
        "worker_target": resolved_target,
        "release_id": release_id,
        "profiles": entries,
    }


def write_local_admission_file(
    directory: Path,
    *,
    worker_target: str | None = None,
    release_id: str = DEFAULT_RELEASE_ID,
    platform_system: str | None = None,
    profile_ids: Sequence[str] | None = None,
) -> LocalAdmission:
    """Write a fail-closed admission JSON file and verify it with ocr_admission."""
    payload = build_local_admission_payload(
        worker_target=worker_target,
        release_id=release_id,
        platform_system=platform_system,
        profile_ids=profile_ids,
    )
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    digest = hashlib.sha256(raw).hexdigest()

    directory.mkdir(parents=True, exist_ok=True)
    target_path = directory / "local-ocr-admission.json"
    tmp_path = directory / f".local-ocr-admission.{os.getpid()}.tmp"
    tmp_path.write_bytes(raw)
    os.replace(tmp_path, target_path)

    admission = LocalAdmission(
        path=target_path.resolve(),
        sha256=digest,
        worker_target=str(payload["worker_target"]),
        release_id=str(payload["release_id"]),
        profile_ids=tuple(entry["profile_id"] for entry in payload["profiles"]),  # type: ignore[index]
    )
    snapshot = load_admission_snapshot(admission.env_vars())
    if snapshot is None:
        raise LauncherConfigError("Generated local admission failed fail-closed verification")
    for entry in payload["profiles"]:  # type: ignore[union-attr]
        if not snapshot.admitted(entry["profile_id"], entry["profile_digest"]):
            raise LauncherConfigError(f"Profile {entry['profile_id']} not admitted after verification")
    return admission


def _auto_detect(
    resolver: Callable[..., tuple[Path | None, str]],
    env: Mapping[str, str],
    explicit_key: str,
) -> tuple[Path | None, str]:
    """Run a runtime_paths auto-detection resolver without the explicit env key."""
    scoped = {k: v for k, v in env.items() if k != explicit_key}
    try:
        return resolver(scoped, auto_detect=True)
    except ValueError as exc:  # NUL bytes in QA_APP_DATA_DIR / QA_BUNDLE_ROOT
        raise LauncherConfigError(str(exc)) from exc


def resolve_optional_local_paths(
    *,
    ocr_python: str | None = None,
    ocr_model_root: str | None = None,
    base_env: Mapping[str, str] | None = None,
    auto_detect: bool = True,
) -> tuple[str | None, str | None]:
    """Resolve QA_OCR_PYTHON and QA_OCR_MODEL_ROOT with explicit precedence."""
    env = os.environ if base_env is None else base_env

    # Auto-detection (bundle -> app data -> legacy cache) is delegated to the
    # runtime_paths SSOT; explicit args/env values keep precedence and are
    # validated below exactly as before. auto_detect=False disables all
    # auto-detection (bundle/app-data/legacy) to keep the launcher fail-closed.
    chosen_python = ocr_python if ocr_python is not None else env.get("QA_OCR_PYTHON")
    if chosen_python is None and auto_detect:
        detected, _source = _auto_detect(runtime_paths.resolve_ocr_python_path, env, "QA_OCR_PYTHON")
        if detected is not None:
            chosen_python = str(detected)
    if chosen_python is not None:
        try:
            resolve_ocr_python({"QA_OCR_PYTHON": chosen_python})
        except RuntimeError as exc:
            raise LauncherConfigError(f"Invalid QA_OCR_PYTHON: {chosen_python!r}") from exc

    chosen_model_root = ocr_model_root if ocr_model_root is not None else env.get("QA_OCR_MODEL_ROOT")
    if chosen_model_root is None and auto_detect:
        detected_root, _source = _auto_detect(runtime_paths.resolve_ocr_model_root_path, env, "QA_OCR_MODEL_ROOT")
        if detected_root is not None:
            chosen_model_root = str(detected_root)
    if chosen_model_root is not None:
        if not isinstance(chosen_model_root, str) or not chosen_model_root or "\x00" in chosen_model_root:
            raise LauncherConfigError(f"Invalid QA_OCR_MODEL_ROOT: {chosen_model_root!r}")
        model_path = Path(chosen_model_root)
        if not model_path.is_dir():
            raise LauncherConfigError(f"QA_OCR_MODEL_ROOT directory not found: {chosen_model_root!r}")
        chosen_model_root = str(model_path.resolve())

    return chosen_python, chosen_model_root


def build_runtime_env(
    admission: LocalAdmission,
    *,
    ocr_python: str | None = None,
    ocr_model_root: str | None = None,
    base_env: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Compose subprocess environment preserving base env plus verified OCR vars."""
    env = dict(os.environ if base_env is None else base_env)
    env.update(admission.env_vars())
    if ocr_python is not None:
        resolve_ocr_python({"QA_OCR_PYTHON": ocr_python})
        env["QA_OCR_PYTHON"] = ocr_python
    else:
        env.pop("QA_OCR_PYTHON", None)
    if ocr_model_root is not None:
        env["QA_OCR_MODEL_ROOT"] = os.path.abspath(ocr_model_root)
    return env


def build_api_command(python_executable: str, host: str, port: int) -> list[str]:
    validate_local_host(host)
    validate_port(port)
    return [
        python_executable,
        "-m",
        "uvicorn",
        "backend.app.main:app",
        "--host",
        host,
        "--port",
        str(port),
    ]


def build_worker_command(python_executable: str) -> list[str]:
    return [python_executable, "-m", "backend.app.workers.ocr"]


def wait_for_health(url: str, *, timeout_s: float = 15.0, interval_s: float = 0.25) -> bool:
    deadline = time.monotonic() + max(0.0, timeout_s)
    while True:
        try:
            with urlopen(url, timeout=1.0) as response:
                if response.status == 200:
                    return True
        except (URLError, OSError, ValueError):
            pass
        if time.monotonic() >= deadline:
            return False
        time.sleep(interval_s)


class LocalStackSupervisor:
    """Supervise local FastAPI (uvicorn) and optional OCRRunner worker subprocesses."""

    def __init__(
        self,
        *,
        host: str = DEFAULT_HOST,
        port: int = DEFAULT_PORT,
        python_executable: str | None = None,
        ocr_python: str | None = None,
        ocr_model_root: str | None = None,
        worker_target: str | None = None,
        release_id: str = DEFAULT_RELEASE_ID,
        with_worker: bool = True,
        auto_detect: bool = True,
        base_env: Mapping[str, str] | None = None,
        popen_factory: Callable[..., subprocess.Popen] = subprocess.Popen,
        cwd: Path = ROOT,
        temp_root: Path | None = None,
    ) -> None:
        self.host = validate_local_host(host)
        self.port = validate_port(port)
        self.python_executable = python_executable or sys.executable
        self.ocr_python_arg = ocr_python
        self.ocr_model_root_arg = ocr_model_root
        self.worker_target = worker_target
        self.release_id = release_id
        self.with_worker = with_worker
        self.auto_detect = auto_detect
        self.base_env = base_env
        self.popen_factory = popen_factory
        self.cwd = cwd
        self.temp_root = temp_root

        self._temp_dir: Path | None = None
        self.admission: LocalAdmission | None = None
        self.ocr_degraded_reason: str | None = None
        self.runtime_env: dict[str, str] | None = None
        self.api_process: subprocess.Popen | None = None
        self.worker_process: subprocess.Popen | None = None
        self.resolved_ocr_python: str | None = None
        self.resolved_ocr_model_root: str | None = None

    def prepare(self) -> LocalAdmission | None:
        if self.runtime_env is not None:
            return self.admission
        ocr_py, model_root = resolve_optional_local_paths(
            ocr_python=self.ocr_python_arg,
            ocr_model_root=self.ocr_model_root_arg,
            base_env=self.base_env,
            auto_detect=self.auto_detect,
        )
        self.resolved_ocr_python = ocr_py
        self.resolved_ocr_model_root = model_root

        if self.temp_root is not None:
            self.temp_root.mkdir(parents=True, exist_ok=True)
        temp_dir = Path(
            tempfile.mkdtemp(
                prefix="qa-local-launcher-",
                dir=str(self.temp_root) if self.temp_root is not None else None,
            )
        )
        self._temp_dir = temp_dir
        try:
            admission = write_local_admission_file(
                temp_dir,
                worker_target=self.worker_target,
                release_id=self.release_id,
            )
            self.runtime_env = build_runtime_env(
                admission,
                ocr_python=ocr_py,
                ocr_model_root=model_root,
                base_env=self.base_env,
            )
            self.admission = admission
            self.ocr_degraded_reason = None
            return admission
        except LauncherConfigError as exc:
            if "No qualified registered OCR profiles found" in str(exc) and (
                not self.with_worker or ocr_py is None or model_root is None
            ):
                self._cleanup_temp()
                env = dict(os.environ if self.base_env is None else self.base_env)
                if ocr_py is not None:
                    resolve_ocr_python({"QA_OCR_PYTHON": ocr_py})
                    env["QA_OCR_PYTHON"] = ocr_py
                else:
                    env.pop("QA_OCR_PYTHON", None)
                if model_root is not None:
                    env["QA_OCR_MODEL_ROOT"] = os.path.abspath(model_root)
                self.runtime_env = env
                self.admission = None
                self.ocr_degraded_reason = str(exc)
                return None
            self._cleanup_temp()
            raise
        except BaseException:
            self._cleanup_temp()
            raise

    def start(self) -> None:
        self.prepare()
        assert self.runtime_env is not None
        api_cmd = build_api_command(self.python_executable, self.host, self.port)
        try:
            self.api_process = self.popen_factory(
                api_cmd,
                cwd=str(self.cwd),
                env=self.runtime_env,
            )
            if self.with_worker and self.admission is not None:
                worker_cmd = build_worker_command(self.python_executable)
                self.worker_process = self.popen_factory(
                    worker_cmd,
                    cwd=str(self.cwd),
                    env=self.runtime_env,
                )
        except BaseException:
            self.stop()
            raise

    def _terminate_process(self, proc: subprocess.Popen | None, timeout_s: float) -> None:
        if proc is None or proc.poll() is not None:
            return
        try:
            proc.terminate()
            proc.wait(timeout=timeout_s)
        except subprocess.TimeoutExpired:
            proc.kill()
            try:
                proc.wait(timeout=2.0)
            except subprocess.TimeoutExpired:
                pass
        except OSError:
            pass

    def _cleanup_temp(self) -> None:
        if self._temp_dir is not None:
            shutil.rmtree(self._temp_dir, ignore_errors=True)
            self._temp_dir = None

    def stop(self, timeout_s: float = 5.0) -> None:
        try:
            self._terminate_process(self.worker_process, timeout_s)
            self._terminate_process(self.api_process, timeout_s)
        finally:
            self.worker_process = None
            self.api_process = None
            self._cleanup_temp()
            self.admission = None
            self.ocr_degraded_reason = None
            self.runtime_env = None

    def run_until_stopped(self, *, poll_interval_s: float = 0.25) -> int:
        self.start()
        try:
            while True:
                api_rc = self.api_process.poll() if self.api_process is not None else 0
                if api_rc is not None:
                    return api_rc
                if self.worker_process is not None:
                    worker_rc = self.worker_process.poll()
                    if worker_rc is not None:
                        return worker_rc
                time.sleep(poll_interval_s)
        except KeyboardInterrupt:
            return 0
        finally:
            self.stop()

    def describe_plan(self) -> dict[str, object]:
        admission = self.prepare()
        worker_active = self.with_worker and admission is not None
        return {
            "host": self.host,
            "port": self.port,
            "api_url": f"http://{self.host}:{self.port}",
            "api_command": build_api_command(self.python_executable, self.host, self.port),
            "worker_enabled": worker_active,
            "worker_command": build_worker_command(self.python_executable) if worker_active else None,
            "ocr_python": self.resolved_ocr_python,
            "ocr_model_root": self.resolved_ocr_model_root,
            "ocr_degraded_reason": self.ocr_degraded_reason,
            "admission": (
                {
                    "worker_target": admission.worker_target,
                    "release_id": admission.release_id,
                    "profile_ids": list(admission.profile_ids),
                    "sha256": admission.sha256,
                }
                if admission is not None
                else None
            ),
        }


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run local Backend API (uvicorn) and OCR worker with fail-closed admission.",
    )
    parser.add_argument("--host", default=DEFAULT_HOST, help="Loopback bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="Bind TCP port (default: 8001)")
    parser.add_argument("--ocr-python", default=None, help="Absolute path to OCR venv/base python executable")
    parser.add_argument("--ocr-model-root", default=None, help="Absolute path to offline OCR model directory")
    parser.add_argument("--worker-target", default=None, help="Admission worker_target token")
    parser.add_argument("--release-id", default=DEFAULT_RELEASE_ID, help="Admission release_id token")
    parser.add_argument("--no-worker", action="store_true", help="Start FastAPI server only without OCRRunner")
    parser.add_argument("--no-auto-detect", action="store_true", help="Disable local cache auto-detection")
    parser.add_argument("--print-plan", action="store_true", help="Print resolved launch plan JSON and exit")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    supervisor = LocalStackSupervisor(
        host=args.host,
        port=args.port,
        ocr_python=args.ocr_python,
        ocr_model_root=args.ocr_model_root,
        worker_target=args.worker_target,
        release_id=args.release_id,
        with_worker=not args.no_worker,
        auto_detect=not args.no_auto_detect,
    )
    if args.print_plan:
        try:
            print(json.dumps(supervisor.describe_plan(), ensure_ascii=False, indent=2))
            return 0
        finally:
            supervisor.stop()

    def _handle_signal(_signum, _frame):
        raise KeyboardInterrupt()

    signal.signal(signal.SIGINT, _handle_signal)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _handle_signal)
    return supervisor.run_until_stopped()


if __name__ == "__main__":
    raise SystemExit(main())
