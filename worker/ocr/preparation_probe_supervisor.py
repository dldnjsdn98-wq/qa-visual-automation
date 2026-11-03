"""Designated NEW probe supervision SOURCE + FAKE ONLY; no live capability.

No imports/default OS effects. Explicit dependencies are test seams, not a
Python sandbox or authenticated execution permission. No existing binding is
integrated. Native definitions are prospective Windows x64 source only.
"""

SUPERVISOR_ID = "ocr31210-probe-supervisor-v1-20261011-01"
P = "C:/Dev/qa-visual-automation"
LAUNCHER = P + "/.venv/Scripts/python.exe"
PROBE_CODE = (
    "import json,sys,struct,platform;"
    "sys.stdout.write(json.dumps({'executable':sys.executable.replace(chr(92),'/'),"
    "'implementation':'CPython' if sys.implementation.name=='cpython' else sys.implementation.name,"
    "'version':'.'.join(str(n) for n in sys.version_info[:3]),"
    "'system':'Windows' if sys.platform=='win32' else sys.platform,"
    "'machine':platform.machine(),'pointer_bits':struct.calcsize('P')*8},ensure_ascii=True))"
)
MAX_POLLS = 512


class LiveSupervisorUnbound(RuntimeError):
    """A later independently reviewed packet/executor is still required."""


def _cycle(value):
    return (type(value) is str and 0 < len(value) <= 64
            and value[0] in "abcdefghijklmnopqrstuvwxyz0123456789"
            and all(c in "abcdefghijklmnopqrstuvwxyz0123456789._-" for c in value))


def runtime_request(cycle_id):
    if not _cycle(cycle_id):
        return None
    return {"request_id": "windows-precreate-runtime:" + cycle_id,
            "executable": LAUNCHER, "argv": [LAUNCHER, "-I", "-S", "-c", PROBE_CODE],
            "cwd": P, "timeout_ms": 5000, "max_output_bytes": 4096}


def _copy_request(request):
    return None if request is None else {**request, "argv": list(request["argv"])}


def _receipt(session, cycle, operation, ok=True, **data):
    return {"session": session, "cycle_id": cycle, "operation": operation, "ok": ok, **data}


def _error_code(error):
    try:
        value = getattr(error, "winerror", None)
    except Exception:
        return None
    return value if type(value) is int else None


class FakeSupervisorServices:
    """Explicit fake API, clock and nonblocking lock; no default OS fallback."""

    def __init__(self, api, clock, lock):
        self.api, self.clock, self.lock = api, clock, lock


class ProbeSupervisor:
    """One attempt per instance, stepwise nonblocking observations, no reset.

    No background reader, automatic cancellation, destructor or global tree
    lookup. The injected lock serializes begin/poll/cancel/release. Busy callers
    get a detached UNKNOWN receipt, never an unlocked read of mutable state.
    Timeout stops output reads; subsequent bounded polls may query owned-tree
    termination. API calls themselves have no proven hard wall-clock bound.
    """

    def __init__(self, services=None):
        self._services = services
        self._session = None
        self._start = None
        self._last_clock = None
        self._lock_uncertain = False
        self._polls = 0
        self._cancel_attempted = False
        self._close_attempted = False
        self._eof = False
        self._assigned = False
        self._resumed = False
        self._state = self._empty()

    @staticmethod
    def _empty():
        return {"supervisor_id": SUPERVISOR_ID, "cycle_id": None, "request": None,
                "provenance": "FAKE_JOB_API_TEST_ONLY", "live_authority": False,
                "real_observations": False, "status": "DISABLED", "stage": "IDLE",
                "attempted": False, "pending": False, "ownership": "UNKNOWN",
                "termination": "UNKNOWN", "stdout": b"", "exit_code": None,
                "output_complete": False, "elapsed_ms": 0, "timed_out": False,
                "cancellation": {"requested": False, "sent": "NOT_SENT", "accepted": "UNKNOWN"},
                "issues": [], "history": [], "observations": [], "errors": []}

    def _copy(self):
        state = self._state
        return {**state, "request": _copy_request(state["request"]),
                "cancellation": dict(state["cancellation"]),
                "issues": list(state["issues"]), "history": list(state["history"]),
                "observations": [dict(item) for item in state["observations"]],
                "errors": [dict(item) for item in state["errors"]]}

    def _unknown_observation(self):
        # Keep historical observations; invalidate current proof so a failed
        # query cannot authorize release using a stale CONFIRMED receipt.
        self._state["termination"] = "UNKNOWN"
        self._state["exit_code"] = None
        self._eof = False

    def _issue(self, code):
        if code not in self._state["issues"]:
            self._state["issues"].append(code)
        self._state["status"] = "UNKNOWN"
        self._state["output_complete"] = False

    def _bound(self, receipt, operation, extra=()):
        return (type(receipt) is dict and set(receipt) == {
            "session", "cycle_id", "operation", "ok", *extra}
            and receipt["session"] is self._session
            and type(receipt["cycle_id"]) is str and receipt["cycle_id"] == self._state["cycle_id"]
            and type(receipt["operation"]) is str and receipt["operation"] == operation
            and type(receipt["ok"]) is bool)

    def _call(self, operation, *args, extra=()):
        self._state["history"].append(operation)
        try:
            receipt = getattr(self._services.api, operation)(self._session, *args)
        except Exception as error:
            self._state["errors"].append({"operation": operation, "winerror": _error_code(error)})
            self._issue(operation.upper() + "_UNKNOWN")
            return None
        if not self._bound(receipt, operation, extra):
            self._issue("RESULT_BINDING_INVALID")
            return None
        if not receipt["ok"]:
            self._issue(operation.upper() + "_FAILED")
        return receipt

    def _tick(self):
        try:
            now = self._services.clock.monotonic()
            if type(now) not in (int, float) or not 0 <= now <= 10**12:
                raise ValueError("Invalid monotonic clock")
            elapsed = now - self._start
            if elapsed < 0 or now < self._last_clock:
                raise ValueError("Regressing monotonic clock")
            self._last_clock = now
            self._state["elapsed_ms"] = int(elapsed * 1000)
            if elapsed >= 5:
                self._state["timed_out"] = True
                self._issue("TIME_LIMIT")
            return True
        except Exception:
            self._issue("CLOCK_UNKNOWN")
            return False

    def _dispatch(self, operation, cycle):
        if self._services is None:
            return self._empty()
        if type(self._services) is not FakeSupervisorServices:
            state = self._empty()
            state.update(status="UNKNOWN", issues=["SERVICES_INVALID"])
            return state
        if self._lock_uncertain:
            state = self._empty()
            state.update(status="UNKNOWN", issues=["LOCK_STATE_UNKNOWN"])
            return state
        try:
            acquired = self._services.lock.acquire(False)
        except Exception:
            self._lock_uncertain = True
            acquired = False
        if acquired is not True:
            if acquired is not False:
                self._lock_uncertain = True
            state = self._empty()
            state.update(status="UNKNOWN", issues=["BUSY_OR_LOCK_UNKNOWN"])
            return state
        try:
            if operation == "snapshot":
                result = self._copy()
            elif not _cycle(cycle):
                result = self._copy()
                result.update(status="UNKNOWN", issues=result["issues"] + ["INPUT_INVALID"])
            elif operation != "begin" and cycle != self._state["cycle_id"]:
                result = self._copy()
                result.update(status="UNKNOWN", issues=result["issues"] + ["CYCLE_MISMATCH"])
            else:
                getattr(self, "_" + operation)(cycle)
                result = self._copy()
        finally:
            try:
                released = self._services.lock.release()
            except Exception:
                released = False
            # threading.Lock.release returns None; True is the fake seam's
            # optional explicit acknowledgement. Other values are unconfirmed.
            if released is not None and released is not True:
                self._lock_uncertain = True
                self._issue("LOCK_RELEASE_UNKNOWN")
                result = self._copy()
        return result

    def begin(self, cycle_id):
        return self._dispatch("begin", cycle_id)

    def poll(self, cycle_id):
        return self._dispatch("poll", cycle_id)

    def cancel(self, cycle_id):
        return self._dispatch("cancel", cycle_id)

    def release(self, cycle_id):
        return self._dispatch("release", cycle_id)

    def snapshot(self):
        return self._dispatch("snapshot", None)

    def _begin(self, cycle):
        if self._state["attempted"]:
            self._issue("ATTEMPT_CONSUMED")
            return
        self._state.update(attempted=True, cycle_id=cycle, request=runtime_request(cycle),
                           status="ACTIVE", stage="SETUP")
        try:
            self._start = self._services.clock.monotonic()
            if type(self._start) not in (int, float) or not 0 <= self._start <= 10**12:
                raise ValueError("Invalid initial clock")
            self._last_clock = self._start
            self._session = self._services.api.new_session(cycle, _copy_request(self._state["request"]))
            if self._session is None:
                raise ValueError("Missing owned-session token")
        except Exception:
            self._issue("SESSION_UNKNOWN")
            return
        # Retain the inert session BEFORE first resource creation, including
        # partial create failures. No retry or implicit close in any finally.
        self._state["pending"] = True
        for operation in ("create_job", "create_suspended", "assign", "resume"):
            if not self._tick() or self._state["timed_out"]:
                return
            receipt = self._call(operation)
            if receipt is None or not receipt["ok"]:
                return
            if operation == "assign":
                self._assigned = True
                self._state["ownership"] = "CONFIRMED"
            if operation == "resume":
                self._resumed = True
        self._state["stage"] = "RUNNING"
        self._tick()

    def _poll(self, cycle):
        if self._close_attempted:
            self._issue("OBSERVATION_AFTER_CLOSE_REFUSED")
            return
        if self._session is None or not self._state["pending"] or not self._assigned:
            self._issue("OWNED_JOB_UNCONFIRMED")
            return
        if self._polls >= MAX_POLLS:
            self._issue("POLL_LIMIT")
            return
        self._polls += 1
        clock_ok = self._tick()
        allowance = (4097 - len(self._state["stdout"]) if clock_ok
                     and not self._state["issues"] and not self._state["timed_out"] else 0)
        receipt = self._call("observe", allowance, extra=(
            "chunk", "eof", "root_exited", "exit_code", "active_processes"))
        if receipt is None or not receipt["ok"]:
            self._unknown_observation()
            return
        chunk, exited, code, active = (receipt[k] for k in (
            "chunk", "root_exited", "exit_code", "active_processes"))
        if not (type(chunk) is bytes and len(chunk) <= allowance
                and type(receipt["eof"]) is bool and type(exited) is bool
                and type(active) is int and 0 <= active <= 2**32 - 1
                and ((exited and type(code) is int and 0 <= code <= 2**32 - 1)
                     or (not exited and code is None))):
            self._issue("OBSERVATION_INVALID")
            self._unknown_observation()
            return
        # EOF is irreversible on this owned anonymous pipe; no later bytes.
        if self._eof and (chunk or not receipt["eof"]):
            self._issue("OUTPUT_AFTER_EOF")
            self._unknown_observation()
            return
        if self._state["termination"] == "CONFIRMED" and (not exited or active != 0
                                                         or code != self._state["exit_code"]):
            self._unknown_observation()
            self._issue("TERMINATION_CONTRADICTION")
            return
        self._state["observations"].append({"ordinal": self._polls, "chunk": chunk,
            "eof": receipt["eof"], "root_exited": exited, "exit_code": code,
            "active_processes": active, "allowance": allowance})
        data = self._state["stdout"] + chunk
        self._state["stdout"] = data[:4096]
        if len(data) > 4096:
            self._issue("OUTPUT_LIMIT")
        self._eof = receipt["eof"]
        self._state["exit_code"] = code
        if exited and code != 0:
            self._issue("PROBE_EXIT_NONZERO")
        if exited and active == 0:
            self._state["termination"] = "CONFIRMED"
            self._state["stage"] = "TERMINATED"
        # Account for time consumed inside the explicit API call too.
        self._tick()
        complete = (self._resumed and self._eof and exited and active == 0 and code == 0
                    and not self._state["issues"] and not self._cancel_attempted)
        self._state["output_complete"] = complete
        if complete:
            self._state["status"] = "COMPLETE"

    def _cancel(self, cycle):
        if self._cancel_attempted:
            self._issue("CANCEL_ALREADY_ATTEMPTED")
            return
        if self._session is None or not self._state["pending"] or not self._assigned:
            self._issue("OWNED_JOB_UNCONFIRMED")
            return
        if self._state["termination"] == "CONFIRMED":
            self._issue("ALREADY_TERMINATED")
            return
        self._cancel_attempted = True
        cancellation = self._state["cancellation"]
        cancellation.update(requested=True, sent="UNKNOWN", accepted="UNKNOWN")
        self._issue("CANCELLATION_REQUESTED")
        receipt = self._call("cancel", extra=("sent",))
        if receipt is not None and type(receipt["sent"]) is bool:
            cancellation["sent"] = "SENT" if receipt["sent"] else "NOT_SENT"
            if receipt["sent"]:
                cancellation["accepted"] = "ACCEPTED" if receipt["ok"] else "REJECTED"
            elif receipt["ok"]:
                self._issue("CANCEL_RECEIPT_INVALID")
        elif receipt is not None:
            self._issue("CANCEL_RECEIPT_INVALID")
        # A BOOL from TerminateJobObject is NOT a termination observation.

    def _release(self, cycle):
        if self._close_attempted:
            self._issue("CLOSE_ALREADY_ATTEMPTED")
            return
        if (not self._state["pending"] or not self._assigned
                or self._state["termination"] != "CONFIRMED"):
            self._issue("RELEASE_UNSAFE")
            return
        self._close_attempted = True
        receipt = self._call("close")
        if receipt is not None and receipt["ok"]:
            self._state.update(pending=False, stage="RELEASED")
        # No EOF prerequisite: after root + whole owned Job are observed empty,
        # closing our pipe may discard unread output but cannot kill a process.
        # Incomplete/error output stays incomplete. Keep all history/session.


def _require_live_packet(packet):
    raise LiveSupervisorUnbound("Owned probe live packet/execution capability is UNBOUND")


def native_services_from_reviewed_packet(packet):
    _require_live_packet(packet)
    # Unreachable: no environment, CLI flag or caller bool can authorize this.
    import ctypes
    import threading
    import time
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    return (_CtypesJobOps(ctypes, kernel), time, threading.Lock())


class _OwnedHandles:
    def __init__(self, owner, cycle, request):
        self.owner, self.cycle, self.request = owner, cycle, _copy_request(request)
        self.job = self.root = self.thread = self.read = self.write = self.stdin = None
        self.attributes = self.attribute_storage = self.handle_list = None
        self.attributes_initialized = False
        self.attempts = set()
        self.completed = set()
        self.assigned = self.resumed = self.empty = self.eof = False
        self.polls = 0
        self.closed = False


class _CtypesJobOps:
    """Concrete lazy Win32 source using NEW unnamed Job and suspended child.

    No KILL_ON_JOB_CLOSE and no BREAKAWAY_OK/SILENT_BREAKAWAY_OK limits. Only
    explicit TerminateJobObject requests cancellation; ordinary CloseHandle
    cannot silently kill a running tree. Descendants inherit Job membership
    under Windows Job semantics, still NOT native-certified in this revision.
    Handle inheritance is restricted by STARTUPINFOEX HANDLE_LIST to merged
    stdout/stderr and NUL stdin. No PID lookup/adoption/OpenProcess operation.
    Failed setup retains partially created handles, including suspended roots.
    Such unassigned roots have no safe Job cancellation/release in this cut.
    """

    def __init__(self, ffi, kernel):
        self.ffi, self.kernel = ffi, kernel
        self._sessions = set()
        if ffi.sizeof(ffi.c_void_p) != 8:
            raise ValueError("Prospective Windows x64 ABI required")
        u32, i32, u64, ptr = ffi.c_uint32, ffi.c_int32, ffi.c_uint64, ffi.c_void_p
        size = ffi.c_size_t

        class Security(ffi.Structure):
            _fields_ = [("length", u32), ("descriptor", ptr), ("inherit", i32)]

        class Startup(ffi.Structure):
            _fields_ = [("cb", u32), ("reserved", ptr), ("desktop", ptr), ("title", ptr),
                        ("x", u32), ("y", u32), ("xsize", u32), ("ysize", u32),
                        ("xchars", u32), ("ychars", u32), ("fill", u32), ("flags", u32),
                        ("show", ffi.c_uint16), ("reserved_size", ffi.c_uint16),
                        ("reserved_data", ptr), ("stdin", ptr), ("stdout", ptr), ("stderr", ptr)]

        class StartupEx(ffi.Structure):
            _fields_ = [("startup", Startup), ("attributes", ptr)]

        class ProcessInfo(ffi.Structure):
            _fields_ = [("process", ptr), ("thread", ptr), ("pid", u32), ("tid", u32)]

        class BasicLimits(ffi.Structure):
            _fields_ = [("process_time", ffi.c_int64), ("job_time", ffi.c_int64),
                        ("flags", u32), ("min_working", size), ("max_working", size),
                        ("active_limit", u32), ("affinity", size), ("priority", u32), ("scheduling", u32)]

        class IoCounters(ffi.Structure):
            _fields_ = [(name, u64) for name in ("read_ops", "write_ops", "other_ops",
                                                "read_bytes", "write_bytes", "other_bytes")]

        class ExtendedLimits(ffi.Structure):
            _fields_ = [("basic", BasicLimits), ("io", IoCounters), ("process_memory", size),
                        ("job_memory", size), ("peak_process", size), ("peak_job", size)]

        class Accounting(ffi.Structure):
            _fields_ = [(name, ffi.c_int64) for name in (
                "user_time", "kernel_time", "period_user", "period_kernel")]
            _fields_ += [(name, u32) for name in (
                "page_faults", "total_processes", "active_processes", "terminated_processes")]

        self.Security, self.StartupEx, self.ProcessInfo = Security, StartupEx, ProcessInfo
        self.ExtendedLimits, self.Accounting = ExtendedLimits, Accounting
        for structure, expected in ((Security, 24), (Startup, 104), (StartupEx, 112),
                                    (ProcessInfo, 24), (ExtendedLimits, 144), (Accounting, 48)):
            if ffi.sizeof(structure) != expected:
                raise ValueError("Unexpected Job/process structure layout")
        specs = {
            "CreateJobObjectW": ([ptr, ffi.c_wchar_p], ptr),
            "SetInformationJobObject": ([ptr, i32, ptr, u32], i32),
            "CreatePipe": ([ffi.POINTER(ptr), ffi.POINTER(ptr), ptr, u32], i32),
            "SetHandleInformation": ([ptr, u32, u32], i32),
            "CreateFileW": ([ffi.c_wchar_p, u32, u32, ptr, u32, u32, ptr], ptr),
            "InitializeProcThreadAttributeList": ([ptr, u32, u32, ffi.POINTER(size)], i32),
            "UpdateProcThreadAttribute": ([ptr, u32, size, ptr, size, ptr, ptr], i32),
            "DeleteProcThreadAttributeList": ([ptr], None),
            "CreateProcessW": ([ffi.c_wchar_p, ptr, ptr, ptr, i32, u32, ptr,
                                ffi.c_wchar_p, ptr, ffi.POINTER(ProcessInfo)], i32),
            "AssignProcessToJobObject": ([ptr, ptr], i32),
            "IsProcessInJob": ([ptr, ptr, ffi.POINTER(i32)], i32),
            "ResumeThread": ([ptr], u32),
            "WaitForSingleObject": ([ptr, u32], u32),
            "GetExitCodeProcess": ([ptr, ffi.POINTER(u32)], i32),
            "QueryInformationJobObject": ([ptr, i32, ptr, u32, ffi.POINTER(u32)], i32),
            "PeekNamedPipe": ([ptr, ptr, u32, ptr, ffi.POINTER(u32), ptr], i32),
            "ReadFile": ([ptr, ptr, u32, ffi.POINTER(u32), ptr], i32),
            "TerminateJobObject": ([ptr, u32], i32),
            "CloseHandle": ([ptr], i32),
        }
        for name, (args, result) in specs.items():
            function = getattr(kernel, name)
            function.argtypes, function.restype = args, result

    def _error(self):
        error = OSError("Owned Win32 Job operation failed")
        error.winerror = self.ffi.get_last_error()
        return error

    @staticmethod
    def _handle(handle):
        if type(handle) is not int or handle <= 0 or handle in (2**32 - 1, 2**64 - 1):
            raise ValueError("Invalid native handle")
        return handle

    def _owned(self, session):
        if (type(session) is not _OwnedHandles or session.owner is not self
                or session not in self._sessions or session.closed or "close" in session.attempts):
            raise ValueError("Foreign/closed session; no PID adoption")

    def _enter(self, session, operation):
        self._owned(session)
        if operation in session.attempts:
            raise ValueError("Consumed operation; no implicit retry")
        session.attempts.add(operation)

    def new_session(self, cycle, request):
        expected = runtime_request(cycle)
        if (expected is None or type(request) is not dict or request != expected
                or type(request.get("argv")) is not list
                or type(request.get("timeout_ms")) is not int
                or type(request.get("max_output_bytes")) is not int or self._sessions):
            raise ValueError("Only one exact designated NEW probe")
        session = _OwnedHandles(self, cycle, expected)
        self._sessions.add(session)
        return session

    def create_job(self, session):
        self._enter(session, "create_job")
        f, k = self.ffi, self.kernel
        session.job = self._handle(k.CreateJobObjectW(None, None))
        limits = self.ExtendedLimits()  # zero flags: no breakaway, NO kill-on-close
        if not k.SetInformationJobObject(session.job, 9, f.byref(limits), f.sizeof(limits)):
            raise self._error()
        session.completed.add("create_job")
        return _receipt(session, session.cycle, "create_job")

    def create_suspended(self, session):
        self._enter(session, "create_suspended")
        if "create_job" not in session.completed:
            raise ValueError("Job must precede child creation")
        f, k = self.ffi, self.kernel
        security = self.Security(f.sizeof(self.Security), None, 1)
        read, write = f.c_void_p(), f.c_void_p()
        ok = k.CreatePipe(f.byref(read), f.byref(write), f.byref(security), 4096)
        # Preserve any returned handles even if the API reports failure.
        session.read, session.write = read.value, write.value
        if not ok:
            raise self._error()
        self._handle(session.read)
        self._handle(session.write)
        if not k.SetHandleInformation(session.read, 1, 0):
            raise self._error()
        session.stdin = self._handle(k.CreateFileW("NUL", 0x80000000, 3,
                                                   f.byref(security), 3, 0, None))
        needed = f.c_size_t()
        ok = k.InitializeProcThreadAttributeList(None, 1, 0, f.byref(needed))
        if ok or f.get_last_error() != 122 or not 0 < needed.value <= 65536:
            raise self._error()
        session.attribute_storage = f.create_string_buffer(needed.value)
        session.attributes = f.cast(session.attribute_storage, f.c_void_p)
        if not k.InitializeProcThreadAttributeList(session.attributes, 1, 0, f.byref(needed)):
            raise self._error()
        session.attributes_initialized = True
        session.handle_list = (f.c_void_p * 2)(session.write, session.stdin)
        if not k.UpdateProcThreadAttribute(session.attributes, 0, 0x00020002,
                                           f.cast(session.handle_list, f.c_void_p),
                                           f.sizeof(session.handle_list), None, None):
            raise self._error()
        startup, process = self.StartupEx(), self.ProcessInfo()
        startup.startup.cb = f.sizeof(startup)
        startup.startup.flags = 0x100  # STARTF_USESTDHANDLES
        startup.startup.stdin = session.stdin
        startup.startup.stdout = startup.startup.stderr = session.write
        startup.attributes = session.attributes
        # Exact reviewed args contain neither quotes nor shell metacharacters
        # needing a shell. argv[0] and code are quoted for CreateProcess parsing.
        argv = session.request["argv"]
        command = f.create_unicode_buffer('"' + argv[0] + '" -I -S -c "' + argv[4] + '"')
        ok = k.CreateProcessW(LAUNCHER.replace("/", "\\"), command, None, None, 1,
                              0x4 | 0x00080000 | 0x08000000, None,
                              P.replace("/", "\\"), f.byref(startup), f.byref(process))
        session.root, session.thread = process.process, process.thread
        if not ok:
            raise self._error()
        self._handle(session.root)
        self._handle(session.thread)
        # Close only parent copies of child pipe/NUL endpoints. Close failure
        # retains them and blocks assignment/resume; it is NOT cancellation.
        for name in ("write", "stdin"):
            if not k.CloseHandle(getattr(session, name)):
                raise self._error()
            setattr(session, name, None)
        session.completed.add("create_suspended")
        return _receipt(session, session.cycle, "create_suspended")

    def assign(self, session):
        self._enter(session, "assign")
        if "create_suspended" not in session.completed:
            raise ValueError("Suspended creation/plumbing unconfirmed")
        f, k = self.ffi, self.kernel
        if not k.AssignProcessToJobObject(session.job, session.root):
            raise self._error()
        member = f.c_int32()
        if not k.IsProcessInJob(session.root, session.job, f.byref(member)) or member.value != 1:
            raise self._error()
        session.assigned = True
        return _receipt(session, session.cycle, "assign")

    def resume(self, session):
        self._enter(session, "resume")
        if not session.assigned or "cancel" in session.attempts:
            raise ValueError("Never execute before confirmed Job assignment")
        if self.kernel.ResumeThread(session.thread) != 1:
            raise self._error()
        session.resumed = True
        return _receipt(session, session.cycle, "resume")

    def observe(self, session, allowance):
        self._owned(session)
        if not session.assigned or type(allowance) is not int or not 0 <= allowance <= 4097:
            raise ValueError("Unassigned session or invalid output budget")
        if session.polls >= MAX_POLLS:
            raise ValueError("Consumed observation budget")
        session.polls += 1
        session.empty = False  # a failed query must not leave stale close proof
        f, k = self.ffi, self.kernel
        wait = k.WaitForSingleObject(session.root, 0)  # never blocking wait
        if wait not in (0, 258):
            raise self._error()
        exited, code = wait == 0, None
        if exited:
            value = f.c_uint32()
            if not k.GetExitCodeProcess(session.root, f.byref(value)):
                raise self._error()
            code = value.value  # even STILL_ACTIVE259 is an exit code after signaled
        info, returned = self.Accounting(), f.c_uint32()
        if not k.QueryInformationJobObject(session.job, 1, f.byref(info), f.sizeof(info), f.byref(returned)):
            raise self._error()
        if returned.value != f.sizeof(info):
            raise ValueError("Incomplete owned Job accounting")
        session.empty = exited and info.active_processes == 0
        chunk = b""
        if allowance and not session.eof:
            available = f.c_uint32()
            if not k.PeekNamedPipe(session.read, None, 0, None, f.byref(available), None):
                if f.get_last_error() != 109:  # ERROR_BROKEN_PIPE only
                    raise self._error()
                session.eof = True
            elif available.value:
                count = min(allowance, available.value)
                buffer, received = f.create_string_buffer(count), f.c_uint32()
                if not k.ReadFile(session.read, buffer, count, f.byref(received), None):
                    raise self._error()
                if not 0 < received.value <= count:
                    raise ValueError("Invalid bounded pipe read")
                chunk = buffer.raw[:received.value]
        return _receipt(session, session.cycle, "observe", chunk=chunk, eof=session.eof,
                        root_exited=exited, exit_code=code, active_processes=info.active_processes)

    def cancel(self, session):
        self._enter(session, "cancel")
        if not session.assigned or session.empty:
            raise ValueError("No owned running Job cancellation target")
        # Only this freshly created unnamed Job handle. No retry or PID kill.
        ok = bool(self.kernel.TerminateJobObject(session.job, 0xC000013A))
        return _receipt(session, session.cycle, "cancel", ok=ok, sent=True)

    def close(self, session):
        self._enter(session, "close")
        if not session.assigned or not session.empty:
            raise ValueError("Ordinary closure cannot stand in for cancellation")
        ok = True
        for name in ("thread", "root", "read", "write", "stdin", "job"):
            handle = getattr(session, name)
            if handle is not None:
                if self.kernel.CloseHandle(handle):
                    setattr(session, name, None)
                else:
                    ok = False  # keep unresolved handle; no second close attempt
        if session.attributes_initialized:
            self.kernel.DeleteProcThreadAttributeList(session.attributes)
            session.attributes_initialized = False
        if ok:
            session.closed = True
        return _receipt(session, session.cycle, "close", ok=ok)
