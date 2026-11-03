"""Pure cleanup bookkeeping only; no native APIs, imports or resource acquisition.

Callbacks take no arguments and signal release failure by raising Exception.
Separately authorized wrappers may use OperationFailure or retain the original
operation-bearing exception, including OSError and its subclasses.
"""


class OperationFailure(Exception):
    """Preserve an operation's original code and unprefixed message."""

    def __init__(self, operation, code, message):
        self.operation = operation
        self.code = code
        self.message = message
        super().__init__(message)


class CleanupStop(Exception):
    """Control-flow sentinel after an already recorded cleanup failure."""


def error_record(error, operation=None):
    """Keep the exception type name, original code type and str(error) text."""
    if operation is None:
        operation = getattr(error, "operation", None)
    code = getattr(error, "winerror", None)
    if code is None:
        code = getattr(error, "errno", None)
    if code is None:
        code = getattr(error, "code", None)
    return {
        "operation": operation,
        "type": type(error).__name__,
        "code": code,
        "message": str(error),
    }


class ReleaseLedger:
    """Register unique resources once; attempt each registered release at most once.

    Resources are compared by equality and must have stable, non-raising equality.
    Snapshots omit callbacks and retain acquisition order. Cleanup errors retain
    attempt order, including errors from explicit early descriptor releases.
    """

    def __init__(self):
        self._items = []
        self._cleanup_errors = []

    def _find(self, resource):
        for item in self._items:
            if item["resource"] == resource:
                return item
        return None

    @property
    def cleanup_errors(self):
        return [dict(error) for error in self._cleanup_errors]

    @property
    def resources(self):
        return [
            {key: (dict(value) if key == "cleanup_error" and value is not None else value)
             for key, value in item.items() if key != "callback"}
            for item in self._items
        ]

    def obtain(self, resource, release_operation, callback):
        if self._find(resource) is not None:
            raise OperationFailure(
                "obtain", "RESOURCE_ALREADY_OBTAINED", "Resource already obtained"
            )
        if not callable(callback):
            raise OperationFailure(
                "obtain", "CALLBACK_NOT_CALLABLE", "Release callback is not callable"
            )
        self._items.append({
            "resource": resource,
            "release_operation": release_operation,
            "obtained": True,
            "release_attempted": False,
            "release_succeeded": False,
            "release_attempts": 0,
            "cleanup_error": None,
            "callback": callback,
        })
        return resource

    def release(self, resource):
        item = self._find(resource)
        if item is None:
            self._cleanup_errors.append(error_record(OperationFailure(
                "release", "RESOURCE_NOT_OBTAINED", "Resource was not obtained"
            )))
            return False
        if item["release_attempted"]:
            return item["release_succeeded"]
        # Set before callback: even reentrant release cannot invoke it again.
        item["release_attempted"] = True
        item["release_attempts"] = 1
        try:
            item["callback"]()
        except Exception as error:
            item["cleanup_error"] = error_record(error, item["release_operation"])
            self._cleanup_errors.append(item["cleanup_error"])
            return False
        item["release_succeeded"] = True
        return True

    def stop_if_cleanup_failed(self):
        if self._cleanup_errors:
            raise CleanupStop()

    def release_all(self):
        # Reverse acquisition order; explicitly released items are never retried.
        for item in reversed(self._items):
            if not item["release_attempted"]:
                self.release(item["resource"])


def run_policy(body):
    """Separate primary failure from cleanup; return policy evidence, not a probe."""
    ledger = ReleaseLedger()
    primary = None
    value = None
    try:
        value = body(ledger)
    except CleanupStop:
        if not ledger.cleanup_errors:
            primary = error_record(OperationFailure(
                "run_policy", "CLEANUP_SENTINEL_WITHOUT_FAILURE",
                "CleanupStop raised without recorded cleanup failure"
            ))
    except Exception as error:
        primary = error_record(error)
    finally:
        ledger.release_all()
    cleanup = ledger.cleanup_errors
    stopped = primary is not None or bool(cleanup)
    return {
        "status": "STOP" if stopped else "PASS",
        "qualification": "NOT_ESTABLISHED" if stopped else "POLICY_ONLY",
        "primary_error": primary,
        "cleanup_errors": cleanup,
        "resources": ledger.resources,
        "value": None if stopped else value,
    }
