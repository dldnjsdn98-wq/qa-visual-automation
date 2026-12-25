"""M4-1b — Background batch QA jobs: per-device mutex, durable snapshots, SSE events.

Isolated building blocks (each independently testable):

- ``DeviceMutexRegistry``: one active job per device serial (``409 DEVICE_BUSY``).
- ``JobStore``: atomic JSON snapshots under ``<QA_RUNS_ROOT>[/projects/<slug>]/_jobs/<job_id>.json``.
  A persisted QUEUED/RUNNING/CANCELLING job that is not owned by this process
  (server restart) is surfaced as ``INTERRUPTED``.
- ``_Job`` + ``format_sse``: in-memory snapshot and an append-only event log guarded by a
  ``threading.Condition``; SSE readers follow the log with a cursor.
- ``QaJobManager``: validation, daemon worker thread and the public API.

``qa_runner`` stays decoupled: the worker only calls ``qa_runner.execute_qa_run`` with
``cancel_check``/``on_step_progress`` callbacks. No DB access.
"""
from __future__ import annotations

import contextlib
import copy
import inspect
import json
import logging
import os
import re
import threading
import uuid
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

from backend.app.errors import DomainError
from backend.app.services import device_manager, qa_run_store, qa_runner

log = logging.getLogger(__name__)

JOB_ID_RE = re.compile(r"^[0-9a-f]{32}$")
GROUP_ID_RE = re.compile(r"^[0-9a-f]{32}$")
JOBS_DIRNAME = "_jobs"
ACTIVE_STATUSES = frozenset({"QUEUED", "RUNNING", "CANCELLING"})
TERMINAL_STATUSES = frozenset({"SUCCEEDED", "FAILED", "CANCELLED", "INTERRUPTED"})
MAX_SCENARIOS_PER_JOB = 50
MAX_TARGETS_PER_MULTI_JOB = 16
VALID_ON_BUSY_MODES = frozenset({"skip_busy", "fail_all"})
MAX_JOB_FILE_BYTES = 2 * 1024 * 1024
MAX_LISTED_JOBS = 200
MAX_MEMORY_TERMINAL_JOBS = 100
MAX_EVENTS_PER_JOB = 4000
DEFAULT_KEEPALIVE_S = 15.0
INTERRUPTED_ERROR = "Server stopped while the job was active"

ExecuteFn = Callable[..., dict[str, Any]]


def _not_found() -> DomainError:
    return DomainError(404, "RESOURCE_NOT_FOUND", "QA job not found", field="job_id", reason="job not found")


def check_job_id(job_id: Any) -> str:
    if not isinstance(job_id, str) or not JOB_ID_RE.fullmatch(job_id):
        raise DomainError(400, "INVALID_JOB_ID", "Invalid job_id", field="job_id", reason="must be 32 lowercase hex chars")
    return job_id


def check_group_id(group_id: Any) -> str:
    if not isinstance(group_id, str) or not GROUP_ID_RE.fullmatch(group_id):
        raise DomainError(400, "INVALID_GROUP_ID", "Invalid group_id", field="group_id", reason="must be 32 lowercase hex chars")
    return group_id


def format_sse(event: str, data: Any) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False, separators=(',', ':'))}\n\n"


SSE_PING = ": ping\n\n"


# ---------------------------------------------------------------------------
# Device mutex
# ---------------------------------------------------------------------------

class DeviceMutexRegistry:
    """Serial -> owning job_id. Acquire is atomic; release only by the owner."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._owners: dict[str, str] = {}

    def try_acquire(self, serial: str, job_id: str) -> bool:
        with self._lock:
            if serial in self._owners:
                return False
            self._owners[serial] = job_id
            return True

    def try_acquire_many(self, pairs: list[tuple[str, str]]) -> list[str]:
        """Atomically acquire locks for all ``(serial, job_id)`` pairs or none.

        Returns the list of already-busy (or duplicate) serials (empty list means all acquired).
        """
        with self._lock:
            seen: set[str] = set()
            busy: list[str] = []
            for serial, _ in pairs:
                if serial in self._owners or serial in seen:
                    if serial not in busy:
                        busy.append(serial)
                seen.add(serial)
            if busy:
                return busy
            for serial, job_id in pairs:
                self._owners[serial] = job_id
            return []

    def release(self, serial: str, job_id: str) -> None:
        with self._lock:
            if self._owners.get(serial) == job_id:
                del self._owners[serial]

    def is_busy(self, serial: str) -> bool:
        with self._lock:
            return serial in self._owners

    def active_serials(self) -> list[str]:
        with self._lock:
            return sorted(self._owners)


# ---------------------------------------------------------------------------
# Disk persistence
# ---------------------------------------------------------------------------

class JobStore:
    """Atomic per-job JSON files, namespaced like QA runs (legacy root or project slug)."""

    def __init__(self, runs_root: str | Path | None = None) -> None:
        self._runs_root = runs_root

    def jobs_dir(self, project_slug: str | None, *, create: bool) -> Path:
        if self._runs_root is not None:
            base = qa_run_store.checked_dir(Path(self._runs_root), create=create, code="QA_RUNS_ROOT_INVALID")
            root = qa_run_store.resolve_slug_root(base, project_slug, create=create)
        else:
            root = qa_run_store.root_for(None, project_slug, kind="QA_RUNS", create=create)
        return qa_run_store.checked_dir(root / JOBS_DIRNAME, create=create, code="QA_JOBS_ROOT_INVALID")

    def save(self, snapshot: dict[str, Any]) -> None:
        directory = self.jobs_dir(snapshot.get("project_slug"), create=True)
        data = json.dumps(snapshot, ensure_ascii=False, indent=2).encode("utf-8")
        qa_run_store.atomic_write(directory / f"{check_job_id(snapshot['job_id'])}.json", data)

    def _read(self, path: Path, job_id: str) -> dict[str, Any] | None:
        st = qa_run_store.regular_file(path)
        if st is None or st.st_size > MAX_JOB_FILE_BYTES:
            return None
        try:
            doc = json.loads(path.read_bytes().decode("utf-8"))
        except (OSError, UnicodeDecodeError, ValueError):
            return None
        if not isinstance(doc, dict) or doc.get("job_id") != job_id:
            return None
        return doc

    def load(self, job_id: str, project_slug: str | None) -> dict[str, Any] | None:
        directory = self.jobs_dir(project_slug, create=False)
        if not directory.is_dir():
            return None
        return self._read(directory / f"{job_id}.json", job_id)

    def load_all(self, project_slug: str | None) -> list[dict[str, Any]]:
        directory = self.jobs_dir(project_slug, create=False)
        if not directory.is_dir():
            return []
        out: list[dict[str, Any]] = []
        for name in os.listdir(directory):
            stem, dot, ext = name.partition(".")
            if dot and ext == "json" and JOB_ID_RE.fullmatch(stem):
                doc = self._read(directory / name, stem)
                if doc is not None:
                    out.append(doc)
        return out


def surface_persisted(doc: dict[str, Any]) -> dict[str, Any]:
    """A persisted active job not owned by this process was interrupted by a restart."""
    snap = dict(doc)
    if snap.get("status") in ACTIVE_STATUSES:
        snap["status"] = "INTERRUPTED"
        snap["error"] = snap.get("error") or INTERRUPTED_ERROR
    return snap


# ---------------------------------------------------------------------------
# In-memory job + event log
# ---------------------------------------------------------------------------

class _Job:
    def __init__(self, snapshot: dict[str, Any], launch_wait_s: float) -> None:
        self.snapshot = snapshot
        self.launch_wait_s = launch_wait_s
        self.installed_apps: list[str] | None = None  # looked up once, when a scenario first needs it
        self.cancel_event = threading.Event()
        self.cond = threading.Condition()  # RLock-backed: update() may nest under ``with cond``
        self.persist_lock = threading.Lock()
        self.events: list[tuple[str, dict[str, Any]]] = []
        self.event_base = 0  # absolute sequence number of events[0]

    @property
    def job_id(self) -> str:
        return self.snapshot["job_id"]

    def copy_snapshot(self) -> dict[str, Any]:
        with self.cond:
            return copy.deepcopy(self.snapshot)

    def update(self, event: str | None = None, data: dict[str, Any] | None = None, **fields: Any) -> dict[str, Any]:
        """Apply snapshot fields and optionally append an event atomically; wakes readers."""
        with self.cond:
            self.snapshot.update(fields)
            if event is not None:
                self.events.append((event, copy.deepcopy(data if data is not None else self.snapshot)))
                if len(self.events) > MAX_EVENTS_PER_JOB:
                    drop = len(self.events) // 2
                    del self.events[:drop]
                    self.event_base += drop
            self.cond.notify_all()
            return copy.deepcopy(self.snapshot)

    def is_terminal(self) -> bool:
        return self.snapshot.get("status") in TERMINAL_STATUSES


# ---------------------------------------------------------------------------
# Manager
# ---------------------------------------------------------------------------

class QaJobManager:
    def __init__(
        self,
        *,
        execute_fn: ExecuteFn | None = None,
        runs_root: str | Path | None = None,
        keepalive_s: float = DEFAULT_KEEPALIVE_S,
    ) -> None:
        self._execute_fn = execute_fn  # None -> qa_runner.execute_qa_run resolved per call
        self._runs_root = runs_root
        self._store = JobStore(runs_root)
        self._mutex = DeviceMutexRegistry()
        self._jobs: dict[str, _Job] = {}
        self._group_jobs: dict[tuple[str | None, str], set[str]] = {}
        self._jobs_lock = threading.Lock()
        self._keepalive_s = keepalive_s

    # -- device mutex -------------------------------------------------------
    def is_device_busy(self, serial: str) -> bool:
        return isinstance(serial, str) and self._mutex.is_busy(serial)

    def ensure_device_idle(self, serial: str) -> None:
        if self.is_device_busy(serial):
            raise DomainError(
                409,
                "DEVICE_BUSY",
                "Device is locked by an active QA job",
                field="serial",
                reason="device_busy",
            )

    @contextlib.contextmanager
    def acquire_device(self, serial: str, owner_id: str | None = None) -> Iterator[str]:
        token = owner_id or f"sync-{uuid.uuid4().hex}"
        if not self._mutex.try_acquire(serial, token):
            raise DomainError(
                409,
                "DEVICE_BUSY",
                "Device is locked by an active QA job",
                field="serial",
                reason="device_busy",
            )
        try:
            yield token
        finally:
            self._mutex.release(serial, token)

    def active_serials(self) -> list[str]:
        return self._mutex.active_serials()

    # -- create ---------------------------------------------------------------
    def _validate_shared_options(
        self,
        *,
        scenario_filenames: list[str],
        project_slug: str | None,
        mode: str,
        repeat_count: int,
    ) -> str | None:
        slug = qa_run_store.normalize_project_slug(project_slug)
        if mode not in ("baseline", "compare"):
            raise DomainError(400, "INVALID_MODE", "mode must be 'baseline' or 'compare'", field="mode", reason="invalid mode")
        if not isinstance(repeat_count, int) or not 1 <= repeat_count <= 20:
            raise DomainError(400, "INVALID_REQUEST", "repeat_count must be 1..20", field="repeat_count", reason="out of range")
        if (
            not isinstance(scenario_filenames, list)
            or not scenario_filenames
            or len(scenario_filenames) > MAX_SCENARIOS_PER_JOB
        ):
            raise DomainError(
                400, "INVALID_REQUEST", f"scenario_filenames must contain 1..{MAX_SCENARIOS_PER_JOB} items",
                field="scenario_filenames", reason="invalid length",
            )
        # Fail fast (before 202) on unknown/invalid scenarios; the worker re-resolves per run.
        scenarios_root = qa_run_store.root_for(None, slug, kind="SCENARIOS", create=False)
        for name in scenario_filenames:
            qa_run_store.resolve_scenario(name, scenarios_root)
        return slug

    def _start_job_locked(
        self,
        *,
        job_id: str,
        serial: str,
        run_platform: str,
        slug: str | None,
        group_id: str | None,
        scenario_filenames: list[str],
        mode: str,
        baseline_run_id: str | None,
        package_name: str | None,
        use_scenario_app: bool,
        restart_app: bool,
        dismiss_popups: bool,
        run_ocr: bool,
        ocr_language: str,
        repeat_count: int,
        launch_wait_s: float,
    ) -> dict[str, Any]:
        """Persist, register, and spawn worker thread for a job whose device mutex is already held."""
        try:
            snapshot: dict[str, Any] = {
                "job_id": job_id,
                "group_id": group_id,
                "status": "QUEUED",
                "serial": serial,
                "platform": run_platform,
                "project_slug": slug,
                "scenario_filenames": list(scenario_filenames),
                "mode": mode,
                "baseline_run_id": baseline_run_id if mode == "compare" else None,
                "package_name": package_name,
                "use_scenario_app": bool(use_scenario_app),
                "restart_app": bool(restart_app),
                "dismiss_popups": bool(dismiss_popups),
                "run_ocr": bool(run_ocr),
                "ocr_language": ocr_language,
                "repeat_count": repeat_count,
                "total_scenarios": len(scenario_filenames),
                "completed_scenarios": 0,
                "current_scenario": None,
                "current_step_index": None,
                "current_step_total": None,
                "current_step_name": None,
                "run_ids": [],
                "results": [],
                "error": None,
                "created_at": qa_run_store.now_iso(),
                "started_at": None,
                "finished_at": None,
            }
            job = _Job(snapshot, float(launch_wait_s))
            self._store.save(snapshot)  # durable before 202; failure -> no orphan job
            with self._jobs_lock:
                self._jobs[job_id] = job
                if group_id is not None:
                    self._group_jobs.setdefault((slug, group_id), set()).add(job_id)
                self._evict_locked()
            thread = threading.Thread(target=self._run, args=(job,), name=f"qa-job-{job_id[:8]}", daemon=True)
            thread.start()
        except BaseException:
            with self._jobs_lock:
                self._jobs.pop(job_id, None)
                if group_id is not None:
                    members = self._group_jobs.get((slug, group_id))
                    if members is not None:
                        members.discard(job_id)
                        if not members:
                            self._group_jobs.pop((slug, group_id), None)
            self._mutex.release(serial, job_id)
            raise
        return job.copy_snapshot()

    def create_job(
        self,
        *,
        serial: str,
        scenario_filenames: list[str],
        platform: str | None = None,
        project_slug: str | None = None,
        group_id: str | None = None,
        mode: str = "compare",
        baseline_run_id: str | None = None,
        package_name: str | None = None,
        use_scenario_app: bool = False,
        restart_app: bool = False,
        dismiss_popups: bool = True,
        run_ocr: bool = True,
        ocr_language: str = "ko",
        repeat_count: int = 1,
        launch_wait_s: float = 2.0,
    ) -> dict[str, Any]:
        serial = device_manager.validate_serial(serial)
        if package_name is not None:
            device_manager.validate_package(package_name)
        run_platform = qa_run_store.validate_run_platform(platform)
        validated_group_id = check_group_id(group_id) if group_id is not None else None
        slug = self._validate_shared_options(
            scenario_filenames=scenario_filenames,
            project_slug=project_slug,
            mode=mode,
            repeat_count=repeat_count,
        )
        if baseline_run_id is not None:
            # A baseline belongs to exactly one scenario; pinning it across a batch would mismatch.
            if len(scenario_filenames) != 1:
                raise DomainError(
                    400, "INVALID_REQUEST", "baseline_run_id requires exactly one scenario",
                    field="baseline_run_id", reason="multi-scenario job",
                )
            qa_run_store.check_run_id(baseline_run_id)

        job_id = uuid.uuid4().hex
        if not self._mutex.try_acquire(serial, job_id):
            raise DomainError(
                409, "DEVICE_BUSY", "Device is locked by an active batch QA job",
                field="serial", reason="device_busy",
            )
        return self._start_job_locked(
            job_id=job_id,
            serial=serial,
            run_platform=run_platform,
            slug=slug,
            group_id=validated_group_id,
            scenario_filenames=scenario_filenames,
            mode=mode,
            baseline_run_id=baseline_run_id,
            package_name=package_name,
            use_scenario_app=use_scenario_app,
            restart_app=restart_app,
            dismiss_popups=dismiss_popups,
            run_ocr=run_ocr,
            ocr_language=ocr_language,
            repeat_count=repeat_count,
            launch_wait_s=launch_wait_s,
        )

    def create_multi_job(
        self,
        *,
        targets: list[dict[str, Any]],
        scenario_filenames: list[str],
        project_slug: str | None = None,
        mode: str = "compare",
        on_busy: str = "skip_busy",
        restart_app: bool = False,
        dismiss_popups: bool = True,
        run_ocr: bool = True,
        ocr_language: str = "ko",
        repeat_count: int = 1,
        launch_wait_s: float = 2.0,
    ) -> dict[str, Any]:
        """Fan out one batch scenario list across multiple devices in parallel under one ``group_id``."""
        if on_busy not in VALID_ON_BUSY_MODES:
            raise DomainError(
                400, "INVALID_REQUEST", "on_busy must be 'skip_busy' or 'fail_all'",
                field="on_busy", reason="invalid on_busy policy",
            )
        if not isinstance(targets, list) or not targets or len(targets) > MAX_TARGETS_PER_MULTI_JOB:
            raise DomainError(
                400, "INVALID_REQUEST", f"targets must contain 1..{MAX_TARGETS_PER_MULTI_JOB} devices",
                field="targets", reason="invalid length",
            )
        validated_targets: list[dict[str, Any]] = []
        seen_serials: set[str] = set()
        for raw in targets:
            if not isinstance(raw, dict):
                raise DomainError(400, "INVALID_REQUEST", "Each target must be an object", field="targets", reason="invalid target")
            serial = device_manager.validate_serial(raw.get("serial", ""))
            if serial in seen_serials:
                raise DomainError(
                    400, "DUPLICATE_SERIAL", f"Duplicate device serial in targets: {serial}",
                    field="targets", reason="duplicate serial",
                )
            seen_serials.add(serial)
            pkg = raw.get("package_name")
            if pkg is not None:
                pkg = device_manager.validate_package(pkg)
            run_platform = qa_run_store.validate_run_platform(raw.get("platform"))
            validated_targets.append({"serial": serial, "platform": run_platform, "package_name": pkg,
                                      "use_scenario_app": bool(raw.get("use_scenario_app"))})

        slug = self._validate_shared_options(
            scenario_filenames=scenario_filenames,
            project_slug=project_slug,
            mode=mode,
            repeat_count=repeat_count,
        )
        if mode == "baseline":
            seen_platforms: set[str] = set()
            for target in validated_targets:
                plat = target["platform"]
                if plat in seen_platforms:
                    raise DomainError(
                        400,
                        "BASELINE_PLATFORM_CONFLICT",
                        f"mode='baseline' allows at most one device per platform (duplicate: {plat})",
                        field="targets",
                        reason="duplicate platform in baseline mode",
                    )
                seen_platforms.add(plat)

        group_id = uuid.uuid4().hex
        jobs: list[dict[str, Any]] = []
        rejected: list[dict[str, Any]] = []

        def _cancel_started() -> None:
            for started in jobs:
                try:
                    self.cancel_job(started["job_id"], project_slug=slug)
                except Exception:  # noqa: BLE001 - best-effort rollback on partial failure
                    log.exception("Failed to cancel started job %s during rollback", started.get("job_id"))

        if on_busy == "fail_all":
            planned = [(t, uuid.uuid4().hex) for t in validated_targets]
            busy = self._mutex.try_acquire_many([(t["serial"], jid) for t, jid in planned])
            if busy:
                raise DomainError(
                    409, "DEVICE_BUSY", f"Device(s) locked by active QA jobs: {', '.join(busy)}",
                    field="targets", reason="device_busy",
                )
            started_idx = 0
            try:
                for target, job_id in planned:
                    snap = self._start_job_locked(
                        job_id=job_id,
                        serial=target["serial"],
                        run_platform=target["platform"],
                        slug=slug,
                        group_id=group_id,
                        scenario_filenames=scenario_filenames,
                        mode=mode,
                        baseline_run_id=None,
                        package_name=target["package_name"],
                        use_scenario_app=target["use_scenario_app"],
                        restart_app=restart_app,
                        dismiss_popups=dismiss_popups,
                        run_ocr=run_ocr,
                        ocr_language=ocr_language,
                        repeat_count=repeat_count,
                        launch_wait_s=launch_wait_s,
                    )
                    jobs.append(snap)
                    started_idx += 1
            except BaseException:
                # Release mutexes for targets that never reached _start_job_locked and cancel started jobs.
                for target, job_id in planned[started_idx + 1:]:
                    self._mutex.release(target["serial"], job_id)
                _cancel_started()
                raise
            return {"group_id": group_id, "jobs": jobs, "rejected": rejected}

        # on_busy == "skip_busy": start every idle device, report busy devices in rejected.
        try:
            for target in validated_targets:
                job_id = uuid.uuid4().hex
                if not self._mutex.try_acquire(target["serial"], job_id):
                    rejected.append({
                        "serial": target["serial"],
                        "code": "DEVICE_BUSY",
                        "message": "Device is locked by an active batch QA job",
                    })
                    continue
                snap = self._start_job_locked(
                    job_id=job_id,
                    serial=target["serial"],
                    run_platform=target["platform"],
                    slug=slug,
                    group_id=group_id,
                    scenario_filenames=scenario_filenames,
                    mode=mode,
                    baseline_run_id=None,
                    package_name=target["package_name"],
                    use_scenario_app=target["use_scenario_app"],
                    restart_app=restart_app,
                    dismiss_popups=dismiss_popups,
                    run_ocr=run_ocr,
                    ocr_language=ocr_language,
                    repeat_count=repeat_count,
                    launch_wait_s=launch_wait_s,
                )
                jobs.append(snap)
        except BaseException:
            _cancel_started()
            raise

        if not jobs and rejected:
            busy_serials = ", ".join(r["serial"] for r in rejected)
            raise DomainError(
                409, "DEVICE_BUSY", f"All requested devices are busy: {busy_serials}",
                field="targets", reason="device_busy",
            )
        return {"group_id": group_id, "jobs": jobs, "rejected": rejected}

    def _evict_locked(self) -> None:
        terminal = [j for j in self._jobs.values() if j.is_terminal()]
        excess = len(terminal) - MAX_MEMORY_TERMINAL_JOBS
        if excess > 0:
            terminal.sort(key=lambda j: str(j.snapshot.get("created_at") or ""))
            affected_groups: set[tuple[str | None, str]] = set()
            for j in terminal[:excess]:
                self._jobs.pop(j.job_id, None)  # remains readable from disk
                group_id = j.snapshot.get("group_id")
                if isinstance(group_id, str) and group_id:
                    affected_groups.add((j.snapshot.get("project_slug"), group_id))
            # Prune a group's index entry only once all of its members have been evicted from memory
            # so partially-evicted groups still reload evicted members from disk via list_jobs().
            for key in affected_groups:
                members = self._group_jobs.get(key)
                if members is not None and not any(jid in self._jobs for jid in members):
                    self._group_jobs.pop(key, None)

    # -- worker -----------------------------------------------------------------
    def _persist(self, job: _Job) -> None:
        # Copy inside the per-job persist lock so the last write always carries the newest state.
        try:
            with job.persist_lock:
                self._store.save(job.copy_snapshot())
        except Exception:
            log.exception("Failed to persist QA job %s", job.job_id)

    def _run(self, job: _Job) -> None:
        snap = job.snapshot
        final_status, final_error = "FAILED", None
        try:
            with job.cond:
                if job.cancel_event.is_set() or job.snapshot.get("status") != "QUEUED":
                    final_status = "CANCELLED"
                    return
                job.snapshot["status"] = "RUNNING"
                job.snapshot["started_at"] = qa_run_store.now_iso()
                job.cond.notify_all()
            self._persist(job)
            execute = self._execute_fn or qa_runner.execute_qa_run
            failures = 0
            for index, filename in enumerate(snap["scenario_filenames"]):
                if job.cancel_event.is_set():
                    break
                job.update(
                    "scenario_started",
                    {"job_id": job.job_id, "scenario_index": index, "scenario_filename": filename,
                     "total_scenarios": snap["total_scenarios"]},
                    current_scenario=filename, current_step_index=None, current_step_total=None, current_step_name=None,
                )
                result = self._run_scenario(job, execute, index, filename)
                if result["status"] in ("ERROR", "FAILED"):
                    failures += 1
                with job.cond:
                    results = [*snap["results"], result]
                    run_ids = [*snap["run_ids"], *([result["run_id"]] if result["run_id"] else [])]
                job.update(
                    "scenario_finished",
                    {"job_id": job.job_id, "scenario_index": index, "result": result,
                     "completed_scenarios": index + 1, "total_scenarios": snap["total_scenarios"]},
                    results=results, run_ids=run_ids, completed_scenarios=index + 1,
                )
                self._persist(job)
                if result["status"] == "CANCELLED":
                    break
            if job.cancel_event.is_set():
                final_status = "CANCELLED"
            elif failures:
                final_status, final_error = "FAILED", f"{failures} of {snap['total_scenarios']} scenarios failed"
            else:
                final_status = "SUCCEEDED"
        except Exception as exc:  # pragma: no cover - defensive: worker must always finalize
            log.exception("QA job %s crashed", job.job_id)
            final_status, final_error = "FAILED", f"{type(exc).__name__}: {exc}"[:500]
        finally:
            # Release the per-device mutex before exposing terminal status / job_finished
            # so callers reacting immediately to completion never hit a spurious 409 DEVICE_BUSY.
            self._mutex.release(snap["serial"], job.job_id)
            job.update(
                status=final_status, error=final_error, finished_at=qa_run_store.now_iso(),
                current_step_index=None, current_step_total=None, current_step_name=None,
            )
            self._persist(job)
            job.update("job_finished")  # data = final snapshot; readers exit on it

    def _package_for(self, job: _Job, filename: str) -> str | None:
        """App to open for one scenario: the one it was recorded in, or the job's ``package_name``.

        ``package_name`` wins unless the job asked for ``use_scenario_app``; it is then only the
        fallback for scenarios without a recorded app or whose app is not on this device.
        """
        snap = job.snapshot
        fallback = snap["package_name"]
        if not snap["use_scenario_app"]:
            return fallback
        scenarios_root = qa_run_store.root_for(None, snap["project_slug"], kind="SCENARIOS", create=False)
        app_id = qa_run_store.resolve_scenario(filename, scenarios_root)[1].for_device(snap["platform"]).app_id
        if not app_id or app_id == fallback:
            return fallback
        # iOS lists only user-installed apps, so Apple's own apps are taken as present there.
        if snap["platform"] == "ios" and app_id.startswith("com.apple."):
            return app_id
        if job.installed_apps is None:
            try:
                job.installed_apps = device_manager.list_packages(snap["serial"], platform=snap["platform"])["packages"]
            except Exception:  # noqa: BLE001 - opening the app then reports the real device problem
                log.warning("Could not list apps on %s; opening %s anyway", snap["serial"], app_id, exc_info=True)
                return app_id
        return app_id if app_id in job.installed_apps else fallback

    def _run_scenario(self, job: _Job, execute: ExecuteFn, index: int, filename: str) -> dict[str, Any]:
        snap = job.snapshot

        def on_step_progress(payload: dict[str, Any]) -> None:
            data = {"job_id": job.job_id, "scenario_index": index, "scenario_filename": filename, **payload}
            job.update(
                "step_progress", data,
                current_step_index=payload.get("step_index"),
                current_step_total=payload.get("total_steps"),
                current_step_name=payload.get("step_name"),
            )

        result: dict[str, Any] = {"scenario_filename": filename, "run_id": None, "status": "ERROR",
                                  "headline": None, "error": None}
        try:
            exec_kwargs: dict[str, Any] = {
                "serial": snap["serial"],
                "scenario_filename": filename,
                "package_name": self._package_for(job, filename),
                "launch_wait_s": job.launch_wait_s,
                "mode": snap["mode"],
                "baseline_run_id": snap.get("baseline_run_id"),
                "run_ocr": snap["run_ocr"],
                "ocr_language": snap["ocr_language"],
                "repeat_count": snap["repeat_count"],
                "project_slug": snap["project_slug"],
                "platform": snap["platform"],
                "restart_app": snap["restart_app"],
                "dismiss_popups": snap["dismiss_popups"],
                "cancel_check": job.cancel_event.is_set,
                "on_step_progress": on_step_progress,
            }
            if self._runs_root is not None:
                try:
                    params = inspect.signature(execute).parameters
                except (TypeError, ValueError):
                    params = {}
                if "runs_root" in params or any(p.kind is inspect.Parameter.VAR_KEYWORD for p in params.values()):
                    exec_kwargs["runs_root"] = self._runs_root
            report = execute(**exec_kwargs)
            summary = report.get("summary") or {}
            result.update(run_id=report.get("run_id"), status=summary.get("status") or "ERROR",
                          headline=summary.get("headline"))
        except DomainError as exc:
            result["error"] = f"{exc.code}: {exc.message}"[:500]
            # Nothing to compare with yet is not a failure; a baseline the caller named but is gone is.
            if exc.code == "BASELINE_NOT_FOUND" and not snap.get("baseline_run_id"):
                result["status"] = "NO_BASELINE"
        except Exception as exc:
            log.exception("QA job %s scenario %s failed", job.job_id, filename)
            result["error"] = f"{type(exc).__name__}: {exc}"[:500]
        return result

    # -- read -------------------------------------------------------------------
    def _memory_job(self, job_id: str, slug: str | None) -> _Job | None:
        with self._jobs_lock:
            job = self._jobs.get(job_id)
        if job is None or job.snapshot.get("project_slug") != slug:
            return None  # namespaces are isolated exactly like QA run reports
        return job

    def get_job(self, job_id: str, project_slug: str | None = None) -> dict[str, Any]:
        check_job_id(job_id)
        slug = qa_runner.normalize_project_slug(project_slug)
        job = self._memory_job(job_id, slug)
        if job is not None:
            return job.copy_snapshot()
        doc = self._store.load(job_id, slug)
        if doc is None:
            raise _not_found()
        return surface_persisted(doc)

    def list_jobs(self, project_slug: str | None = None, *, group_id: str | None = None) -> dict[str, Any]:
        slug = qa_runner.normalize_project_slug(project_slug)
        validated_group_id = check_group_id(group_id) if group_id is not None else None
        if validated_group_id is not None:
            # Fast path for active/known groups in this process: avoid full `_jobs/` disk scans on 1.5s polling.
            with self._jobs_lock:
                indexed_ids = set(self._group_jobs.get((slug, validated_group_id), ()))
                memory_group = {jid: self._jobs[jid] for jid in indexed_ids if jid in self._jobs}
            if indexed_ids:
                items = [j.copy_snapshot() for j in memory_group.values()]
                for missing_id in indexed_ids - memory_group.keys():
                    doc = self._store.load(missing_id, slug)
                    if doc is not None and doc.get("group_id") == validated_group_id:
                        items.append(surface_persisted(doc))
                items.sort(key=lambda s: str(s.get("created_at") or ""), reverse=True)
                return {"items": items[:MAX_LISTED_JOBS], "active_serials": self.active_serials()}
        with self._jobs_lock:
            memory = {jid: j for jid, j in self._jobs.items() if j.snapshot.get("project_slug") == slug}
        items = [j.copy_snapshot() for j in memory.values()]
        items += [surface_persisted(d) for d in self._store.load_all(slug) if d["job_id"] not in memory]
        if validated_group_id is not None:
            items = [s for s in items if s.get("group_id") == validated_group_id]
        items.sort(key=lambda s: str(s.get("created_at") or ""), reverse=True)
        return {"items": items[:MAX_LISTED_JOBS], "active_serials": self.active_serials()}

    # -- cancel -----------------------------------------------------------------
    def cancel_job(self, job_id: str, project_slug: str | None = None) -> dict[str, Any]:
        check_job_id(job_id)
        slug = qa_runner.normalize_project_slug(project_slug)
        job = self._memory_job(job_id, slug)
        if job is None:
            return self.get_job(job_id, slug)  # 404, or an idempotent terminal/INTERRUPTED snapshot
        with job.cond:
            if job.snapshot["status"] not in ("QUEUED", "RUNNING"):
                return copy.deepcopy(job.snapshot)  # already cancelling or terminal: idempotent
            job.cancel_event.set()
            snapshot = job.update("job_cancelling", {"job_id": job_id, "status": "CANCELLING"}, status="CANCELLING")
        self._persist(job)
        return snapshot

    def cancel_job_group(self, group_id: str, project_slug: str | None = None) -> dict[str, Any]:
        """Request cooperative cancellation for every job belonging to ``group_id``."""
        validated_group_id = check_group_id(group_id)
        slug = qa_runner.normalize_project_slug(project_slug)
        group_items = self.list_jobs(project_slug=slug, group_id=validated_group_id)["items"]
        if not group_items:
            raise DomainError(
                404, "RESOURCE_NOT_FOUND", "QA job group not found",
                field="group_id", reason="group not found",
            )
        snapshots: list[dict[str, Any]] = []
        cancelled_count = 0
        for item in group_items:
            was_active = item.get("status") in ("QUEUED", "RUNNING")
            try:
                snap = self.cancel_job(item["job_id"], project_slug=slug)
                snapshots.append(snap)
                if was_active and snap.get("status") in ("CANCELLING", "CANCELLED"):
                    cancelled_count += 1
            except DomainError:
                log.warning("Skipping missing/unreadable job %s during group cancel %s", item.get("job_id"), validated_group_id)
        return {"group_id": validated_group_id, "jobs": snapshots, "cancelled_count": cancelled_count}

    # -- SSE --------------------------------------------------------------------
    def stream_job_events(self, job_id: str, project_slug: str | None = None) -> Iterator[str]:
        """Validate eagerly (404 before the response starts), then return the SSE iterator."""
        check_job_id(job_id)
        slug = qa_runner.normalize_project_slug(project_slug)
        job = self._memory_job(job_id, slug)
        if job is None:
            snapshot = self.get_job(job_id, slug)
            return iter([format_sse("job_snapshot", snapshot), format_sse("job_finished", snapshot)])
        return self._follow(job)

    def _follow(self, job: _Job) -> Iterator[str]:
        with job.cond:
            snapshot = copy.deepcopy(job.snapshot)
            cursor = job.event_base + len(job.events)
            terminal = job.is_terminal() and any(e == "job_finished" for e, _ in job.events)
        yield format_sse("job_snapshot", snapshot)
        if terminal:
            yield format_sse("job_finished", snapshot)
            return
        while True:
            with job.cond:
                job.cond.wait_for(lambda: job.event_base + len(job.events) > cursor, timeout=self._keepalive_s)
                resync = None
                if cursor < job.event_base:  # reader fell behind a trimmed log
                    resync = copy.deepcopy(job.snapshot)
                    cursor = job.event_base
                start = cursor - job.event_base
                pending = list(job.events[start:])
                cursor = job.event_base + len(job.events)
            if resync is not None:
                yield format_sse("job_snapshot", resync)
            if not pending:
                yield SSE_PING
                continue
            for event, data in pending:
                yield format_sse(event, data)
                if event == "job_finished":
                    return


_MANAGER = QaJobManager()


def get_manager() -> QaJobManager:
    return _MANAGER


def create_job(**kwargs: Any) -> dict[str, Any]:
    return _MANAGER.create_job(**kwargs)


def create_multi_job(**kwargs: Any) -> dict[str, Any]:
    return _MANAGER.create_multi_job(**kwargs)


def list_jobs(project_slug: str | None = None, *, group_id: str | None = None) -> dict[str, Any]:
    return _MANAGER.list_jobs(project_slug, group_id=group_id)


def get_job(job_id: str, project_slug: str | None = None) -> dict[str, Any]:
    return _MANAGER.get_job(job_id, project_slug)


def cancel_job(job_id: str, project_slug: str | None = None) -> dict[str, Any]:
    return _MANAGER.cancel_job(job_id, project_slug)


def cancel_job_group(group_id: str, project_slug: str | None = None) -> dict[str, Any]:
    return _MANAGER.cancel_job_group(group_id, project_slug)


def stream_job_events(job_id: str, project_slug: str | None = None) -> Iterator[str]:
    return _MANAGER.stream_job_events(job_id, project_slug)


def is_device_busy(serial: str) -> bool:
    return _MANAGER.is_device_busy(serial)


def ensure_device_idle(serial: str) -> None:
    _MANAGER.ensure_device_idle(serial)


def acquire_device(serial: str, owner_id: str | None = None):
    return _MANAGER.acquire_device(serial, owner_id=owner_id)


def active_serials() -> list[str]:
    return _MANAGER.active_serials()
