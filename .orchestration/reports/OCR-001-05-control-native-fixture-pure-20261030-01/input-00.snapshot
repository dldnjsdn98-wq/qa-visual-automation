"""Benign control-provider fixture harness source; native default DISABLED.

Import/construction does no DLL/OS/host/file work. collect_injected explicitly
uses supplied FFI/kernel ports. Only main's exact native flag loads Windows
ctypes/kernel32 and three pinned sources. This source is not an authorization.
All observations remain unqualified; no native collect, payload or capability.
"""

P = "C:/Dev/qa-visual-automation"
REPORT = P + "/.orchestration/reports/OCR-001-05-control-native-fixture-20261030-01"
FIXTURE = REPORT + "/fixture.md"
MISSING = REPORT + "/missing-fixture.md"
BODY = b"OCR-001 control provider benign fixture v1\r\nNo application data. Read-only ABI probe.\r\n"
NATIVE_FLAG = "--native-benign-fixture-v1"
SOURCE_PINS = (
    ("preparation_native_entry", 48646, "f6b842381ade66e2140560f6e7358fc69ee24ad1fe5e333d5e899f4a23ef986e"),
    ("preparation_windows_binding", 27063, "9338f17a131131448faa6971c980d3dc6195fdc891dd4a0d9c6b05a91b7ba3be"),
    ("preparation_control_os_provider", 13475, "8f017ad596acbb77080594b386ff1cc0549290ce8e03e69a9e98b6e793ba1ea8"))
CALL_BUDGET = {"CreateFileW": 2, "GetFileInformationByHandle": 2,
               "GetFileInformationByHandleEx": 2, "GetFinalPathNameByHandleW": 2,
               "GetFileSizeEx": 2, "ReadFile": 2, "CloseHandle": 1}


def disabled(reason="NATIVE_DISABLED"):
    return {"status": reason, "mapping_match": False, "native_status": "NOT_READY",
            "execute": False, "authority": False, "provenance": "NO_NATIVE_EXECUTION"}


class FixtureHarness:
    """Single-use explicit ports; live session and uncertain leases are retained.

    Positive closure is separate from the negative invalid-handle observation.
    The provider deliberately retains that negative lease as UNCERTAIN; this
    harness never erases it, resets the stopped session or retries/closes it.
    """
    def __init__(self, entry, binding, provider, ffi, kernel, sha256):
        self.entry, self.binding, self.provider = entry, binding, provider
        self.ffi, self.kernel, self.sha256 = ffi, kernel, sha256
        self.used = False
        self.session = None
        self.last_result = None

    def collect_injected(self):
        if self.used:
            raise ValueError("FixtureHarness is single-use")
        self.used = True
        result = disabled("STOPPED")
        self.last_result = result
        result.update({"provenance": "INJECTED_FFI_UNQUALIFIED", "stage": "SCOPE",
                       "reason": None, "exception_type": None, "positive": None, "negative": None,
                       "counts": None, "errors": [], "leases": [], "unresolved_leases": 0,
                       "fixture": {"path": FIXTURE, "bytes": len(BODY), "sha256": None},
                       "missing": MISSING, "api_budget": dict(CALL_BUDGET)})
        positive = None
        try:
            e = self.entry
            if e.P != P or type(e.SOURCE_PATHS) is not tuple or len(e.SOURCE_PATHS) != 5:
                raise ValueError("Accepted fixed source scope required")
            body_sha = self.sha256(BODY)
            if not e._sha(body_sha):
                raise ValueError("Fixture digest port invalid")
            result["fixture"]["sha256"] = body_sha
            scope = [{"path": e.PACKET_PATH, "cap": 32768}]
            scope += [{"path": path, "cap": 262144} for path in e.SOURCE_PATHS]
            scope += [{"path": FIXTURE, "cap": len(BODY)}, {"path": MISSING, "cap": 1}]
            result["stage"] = "SESSION"
            owner = object()
            self.session = self.provider.ControlOSSession(e, self.binding, self.ffi, self.kernel, scope, owner)
            result["abi"] = {"pointer_bytes": self.ffi.sizeof(self.ffi.c_void_p),
                             "wchar_bytes": self.ffi.sizeof(self.ffi.c_wchar),
                             "information_bytes": self.ffi.sizeof(self.session.base.Information),
                             "identity_bytes": self.ffi.sizeof(self.session.base.Identity)}
            result["signatures"] = {name: {
                "argtypes": [getattr(kind, "__name__", repr(kind)) for kind in getattr(self.session.kernel, name).argtypes],
                "restype": getattr(getattr(self.session.kernel, name).restype, "__name__", "UNKNOWN")}
                for name in CALL_BUDGET}
            result["stage"] = "POSITIVE_OPEN"
            positive = self.session.open(FIXTURE, owner)["handle"]
            result["stage"] = "POSITIVE_READ"
            before = self.session.inspect(positive)
            result["before"] = {"path": before["path"], "size": before["size"],
                                "identity_ascii": before["identity"].decode("ascii"),
                                "regular": before["regular"], "reparse": before["reparse"]}
            if before["size"] != len(BODY):
                raise ValueError("Fixture size mismatch")
            raw = self.session.read(positive, len(BODY))
            eof = self.session.read(positive, 1) if raw == BODY else None
            after = self.session.inspect(positive) if eof == b"" else None
            result["after"] = None if after is None else {"path": after["path"], "size": after["size"],
                "identity_ascii": after["identity"].decode("ascii"), "regular": after["regular"], "reparse": after["reparse"]}
            result["positive"] = {"bytes": len(raw), "sha256": self.sha256(raw), "exact_body": raw == BODY,
                                  "eof": eof == b"", "same_identity": before == after,
                                  "identity_ascii": before["identity"].decode("ascii"), "closed": False}
            if raw != BODY or eof != b"" or before != after:
                raise ValueError("Fixture content/EOF/identity mismatch")
            result["stage"] = "POSITIVE_CLOSE"
            if self.session.close(positive) is not True:
                raise ValueError("Positive close unconfirmed")
            result["positive"]["closed"] = True
            result["stage"] = "NEGATIVE_OPEN"
            try:
                unexpected = self.session.open(MISSING, owner)["handle"]
            except self.provider.ProviderError:
                lease = self.session.leases[-1]
                error = self.session.errors[-1]
                expected = (lease.path == MISSING and lease.acquisition == "UNCERTAIN"
                            and type(lease.handle) is int and lease.handle == 2**64 - 1
                            and not lease.close_attempted and error.get("operation") == "CreateFileW"
                            and error.get("reason") == "INVALID_HANDLE" and error.get("winerror") == 2
                            and self.session.diagnostic_calls == 1)
                result["negative"] = {"expected_file_not_found": expected, "winerror": error.get("winerror"),
                                      "returned_handle": lease.handle, "acquisition": lease.acquisition,
                                      "uncertainty_retained": True, "close_attempted": lease.close_attempted}
                if not expected:
                    raise ValueError("Negative API failure is not scoped FILE_NOT_FOUND2")
            else:
                # Unexpected existing negative file: read no bytes; explicit one
                # close only for the definitely owned returned lease, then fail.
                closed = self.session.close(unexpected)
                result["negative"] = {"expected_file_not_found": False, "unexpected_owned": True, "closed": closed}
                raise ValueError("Negative path unexpectedly opened")
            result["stage"] = "RECONCILIATION"
            if (self.session.counts != CALL_BUDGET or len(self.session.leases) != 2
                    or not positive.closed or len(self.session.unresolved_leases) != 1
                    or self.session.requested_bytes != len(BODY) + 1
                    or self.session.returned_bytes != len(BODY)):
                raise ValueError("Fixture call/lifetime accounting mismatch")
            result.update(status="OBSERVED_FIXTURE_MAPPING_ONLY", mapping_match=True, stage="COMPLETE")
        except Exception as error:
            result["reason"], result["exception_type"] = str(error), type(error).__name__
        finally:
            # Owned positive cleanup only; never retry close or guess acquisition.
            if positive is not None and not positive.close_attempted:
                try:
                    closed = self.session.close(positive)
                    if result["positive"] is not None:
                        result["positive"]["closed"] = closed
                except Exception as error:
                    result["cleanup_exception_type"] = type(error).__name__
            if self.session is not None:
                s = self.session
                result.update(counts=dict(s.counts), errors=[dict(error) for error in s.errors],
                              unresolved_leases=len(s.unresolved_leases), diagnostic_calls=s.diagnostic_calls,
                              requested_bytes=s.requested_bytes, returned_bytes=s.returned_bytes,
                              leases=[{"path": lease.path, "acquisition": lease.acquisition,
                                       "handle": lease.handle, "close_attempted": lease.close_attempted,
                                       "closed": lease.closed, "reads": [
                                           {"requested": read["requested"], "received": read["received"],
                                            "confirmed": read["confirmed"], "raw_hex": read["raw"].hex()}
                                           for read in lease.reads]} for lease in s.leases])
        return result


def _native_once():
    # Reached only by the exact explicit CLI branch; never a default factory.
    import sys
    import ctypes
    import hashlib
    import json
    from types import ModuleType
    try:
        if sys.platform != "win32":
            raise RuntimeError("This candidate requires Windows")
        modules = []
        observed_pins = []
        for name, size, sha in SOURCE_PINS:
            path = P + "/worker/ocr/" + name + ".py"
            with open(path, "rb") as stream:
                raw = stream.read(size + 1)
            actual = hashlib.sha256(raw).hexdigest()
            if len(raw) != size or actual != sha:
                raise ValueError("Pinned dependency mismatch: " + name)
            module = ModuleType("fixture_native_" + name)
            exec(compile(raw, path, "exec"), module.__dict__)
            modules.append(module)
            observed_pins.append({"path": path, "bytes": size, "sha256": actual})
        # Exact explicit Windows loader target; use_last_error preserves immediate
        # ctypes per-thread Win32 error association. No host/DLL path discovery.
        kernel = ctypes.WinDLL("kernel32.dll", use_last_error=True)
        harness = FixtureHarness(*modules, ctypes, kernel, lambda raw: hashlib.sha256(raw).hexdigest())
        result = harness.collect_injected()
        envelope = {"origin": "EXPLICIT_WINDOWS_CTYPES_CHILD_UNQUALIFIED",
                    "binding": {"loader": "ctypes.WinDLL", "target": "kernel32.dll", "use_last_error": True,
                                "reported_name": kernel._name, "pointer_bytes": ctypes.sizeof(ctypes.c_void_p),
                                "runtime_version": list(sys.version_info[:3]), "platform": sys.platform},
                    "source_pins": observed_pins, "result": result}
        text = json.dumps(envelope, ensure_ascii=True, separators=(",", ":"), sort_keys=True)
        if len(text.encode("ascii")) > 16384:
            raise ValueError("Fixture evidence serialization limit")
        return (0 if result["mapping_match"] else 3), text
    except Exception as error:
        return 3, json.dumps({"status": "NATIVE_FIXTURE_INFRASTRUCTURE_FAILURE", "exception_type": type(error).__name__,
                              "native_status": "NOT_READY", "authority": False, "execute": False}, separators=(",", ":"))


def main(args=()):
    if args == ():
        return 0, '{"status":"NATIVE_DISABLED","native_status":"NOT_READY","authority":false,"execute":false}'
    if type(args) is not tuple or args != (NATIVE_FLAG,):
        return 2, '{"status":"INVALID_ARGUMENTS","native_status":"NOT_READY","authority":false,"execute":false}'
    return _native_once()


if __name__ == "__main__":
    import sys
    exit_code, output = main(tuple(sys.argv[1:]))
    sys.stdout.write(output + "\n")
    sys.exit(exit_code)
