"""New checkpoint boundaries only; no disk spool, network or child processes."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from agent.screenshot_upload import runtime as runtime_module
from agent.screenshot_upload.ack import AckMismatch
from agent.screenshot_upload.client import HttpResult, UploadTransportError
from agent.screenshot_upload.jsonio import dumps_compact
from agent.screenshot_upload.state import QueueState, QueueStatus
from agent.screenshot_upload.worker import UploadCheckpointReached, UploadStopCheckError, UploadWorker

from conftest import BUILD, CATEGORY, CLIENT, LOCALE, PROJECT, REQUEST_ID, SCREENSHOT, SITUATION


def forbidden(*_args, **_kwargs):
    raise AssertionError("production filesystem/transport factory must not run")


@pytest.fixture(autouse=True)
def block_runtime_io(monkeypatch):
    # Patch before constructing a runtime, including pre-entry tests.
    monkeypatch.setattr(runtime_module, "ProcessLock", forbidden)
    monkeypatch.setattr(runtime_module, "UploadClient", forbidden)
    monkeypatch.setattr(runtime_module.UploadRuntime, "_components", forbidden)


class MemoryQueue:
    def __init__(self, state=None):
        self.stopped = False
        self.now = datetime(2026, 10, 30, tzinfo=timezone.utc)
        self.elapsed = 0.0
        self.events = []
        self.states = {} if state is None else {CLIENT: state}
        self.item = SimpleNamespace(
            item_dir="pending/" + CLIENT,
            client_upload_id=CLIENT, project_id=PROJECT,
            original_filename="synthetic.png", file_hash="a" * 64,
            size_bytes=9, media_type="image/png", width=1, height=1,
            manifest_sha256="b" * 64,
            request=dict(build_id=BUILD, locale_id=LOCALE, category_id=CATEGORY,
                         situation_id=SITUATION, source="agent", metadata_version=1,
                         metadata={"note": "e\u0301", "nested": {"kept": None}}),
        )
        self.second = SimpleNamespace(**vars(self.item))
        self.second.client_upload_id = "77777777-7777-4777-8777-777777777777"
        self.second.item_dir = "pending/" + self.second.client_upload_id
        self.guard = SimpleNamespace(check=lambda: None)
        self.store = SimpleNamespace(load=self.load, initialize=self.initialize,
                                     transition=self.transition)
        self.spool = SimpleNamespace(move=self.move, discover=self.discover,
                                    quarantine_path=forbidden)
        self.on_send = lambda: None
        self.on_sleep = lambda: None
        self.client = MemoryClient(self)
        self.response = self.success()

    def success(self):
        item = self.item
        detail = f"/api/v1/projects/{PROJECT}/screenshots/{SCREENSHOT}"
        body = dict(item.request)
        body.update(id=SCREENSHOT, project_id=PROJECT, client_upload_id=CLIENT,
                    original_filename=item.original_filename,
                    uploaded_at="2026-10-30T00:00:00Z", file_hash=item.file_hash,
                    size_bytes=9, media_type="image/png", width=1, height=1,
                    content_url=detail + "/content")
        return HttpResult(201, {"Location": detail, "Idempotency-Replayed": "false",
                              "X-Request-ID": REQUEST_ID}, dumps_compact(body), self.now)

    def stop(self):
        self.stopped = True

    def load(self, item):
        self.events.append(("load", item.client_upload_id))
        return self.states.get(item.client_upload_id)

    def initialize(self, item):
        state = QueueState.initial(item.client_upload_id, item.manifest_sha256)
        self.states[item.client_upload_id] = state
        self.events.append(("initialize", item.client_upload_id))
        return state

    def transition(self, item, previous, updated):
        assert self.states[item.client_upload_id] == previous
        assert updated.state_revision == previous.state_revision + 1
        # Exercise the actual v1 serializer without touching StateStore/files.
        self.states[item.client_upload_id] = QueueState.from_bytes(updated.to_bytes())
        self.events.append(("state", updated.state.value))
        return updated

    def move(self, item, destination):
        self.events.append(("move", destination))
        moved = SimpleNamespace(**vars(item))
        moved.item_dir = destination + "/" + item.client_upload_id
        return moved

    def discover(self):
        self.events.append(("discover",))
        return [(self.item, "pending"), (self.second, "pending")]

    def sleep(self, seconds):
        self.elapsed += seconds
        self.now += timedelta(seconds=seconds)
        self.on_sleep()

    def worker(self, **overrides):
        kwargs = dict(guard=self.guard, state_store=self.store, spool=self.spool,
                      client=self.client, validate_intent=lambda item: None,
                      validate_persisted_ack=lambda item, ack: None,
                      wall_clock=lambda: self.now, monotonic=lambda: self.elapsed,
                      sleep=self.sleep, uniform=lambda low, high: low,
                      stop_requested=lambda: self.stopped)
        kwargs.update(overrides)
        return UploadWorker(**kwargs)

    def install_runtime(self, monkeypatch):
        queue = self

        class MemoryLock:
            def __init__(self, root):
                assert root == "memory-only-root"

            def __enter__(self):
                queue.events.append(("lock-enter",))
                return self

            def __exit__(self, *_args):
                queue.events.append(("lock-exit",))

        monkeypatch.setattr(runtime_module, "ProcessLock", MemoryLock)
        monkeypatch.setattr(runtime_module, "UploadClient", lambda *_args: self.client)
        monkeypatch.setattr(runtime_module.UploadRuntime, "_components",
                            lambda runtime: (self.guard, self.spool, self.store))

        def make_worker(**kwargs):
            kwargs.update(validate_intent=lambda item: None,
                          validate_persisted_ack=lambda item, ack: None,
                          wall_clock=lambda: self.now, monotonic=lambda: self.elapsed,
                          sleep=self.sleep, uniform=lambda low, high: low)
            return UploadWorker(**kwargs)

        monkeypatch.setattr(runtime_module, "UploadWorker", make_worker)


class MemoryClient:
    def __init__(self, queue):
        self.queue = queue

    def __enter__(self):
        self.queue.events.append(("client-enter",))
        return self

    def __exit__(self, *_args):
        self.queue.events.append(("client-exit",))

    def send(self, item):
        self.queue.events.append(("send", item.client_upload_id))
        self.queue.on_send()
        if isinstance(self.queue.response, Exception):
            raise self.queue.response
        return self.queue.response


def retry_state(deadline_seconds):
    now = datetime(2026, 10, 30, tzinfo=timezone.utc)
    return QueueState(1, CLIENT, "b" * 64, QueueStatus.RETRY_WAIT, 9,
                      5, 2, 3, now, now + timedelta(seconds=deadline_seconds), None, None)


@pytest.mark.parametrize("entry", ["item", "worker", "runtime"])
def test_stop_pending_on_entry_has_no_load_init_lock_discovery_or_send(entry):
    queue = MemoryQueue()
    queue.stop()
    if entry == "runtime":
        runtime = runtime_module.UploadRuntime(SimpleNamespace(spool_root="memory-only-root"))
        assert runtime.run(stop_requested=lambda: True) == []
    else:
        worker = queue.worker()
        with pytest.raises(UploadCheckpointReached):
            if entry == "item":
                worker.run_item(queue.item)
            else:
                worker.run([(queue.item, "pending")])
    assert queue.events == []
    assert queue.states == {}


@pytest.mark.parametrize("deadline_seconds", [1, 3600])
def test_retry_wait_stop_preserves_exact_state_and_rechecks_deadline(deadline_seconds):
    original = retry_state(deadline_seconds)
    queue = MemoryQueue(original)
    queue.on_sleep = queue.stop
    with pytest.raises(UploadCheckpointReached):
        queue.worker().run_item(queue.item)
    assert queue.elapsed == 1.0
    assert queue.states[CLIENT].to_bytes() == original.to_bytes()
    assert queue.events == [("load", CLIENT)]


def test_stop_during_validation_is_checked_before_in_flight_write():
    original = QueueState.initial(CLIENT, "b" * 64)
    queue = MemoryQueue(original)
    with pytest.raises(UploadCheckpointReached):
        queue.worker(validate_intent=lambda item: queue.stop()).run_item(queue.item)
    assert queue.states[CLIENT].to_bytes() == original.to_bytes()
    assert queue.events == [("load", CLIENT)]


def test_stop_during_success_finishes_ack_move_and_stops_before_second_item():
    queue = MemoryQueue()
    identity = dumps_compact(vars(queue.item))
    queue.on_send = queue.stop
    with pytest.raises(UploadCheckpointReached):
        queue.worker().run([(queue.item, "pending"), (queue.second, "pending")])
    assert queue.events == [("load", CLIENT), ("initialize", CLIENT),
                            ("state", "IN_FLIGHT"), ("send", CLIENT),
                            ("state", "ACKED"), ("move", "uploaded"),
                            ("state", "UPLOADED")]
    state = queue.states[CLIENT]
    assert state.state is QueueStatus.UPLOADED
    assert state.attempt_count == state.epoch_attempt_count == 1
    assert state.ack.screenshot["client_upload_id"] == CLIENT
    assert state.ack.screenshot["metadata"] == queue.item.request["metadata"]
    assert state.ack.status == 201 and state.next_attempt_at is None
    assert dumps_compact(vars(queue.item)) == identity
    assert queue.second.client_upload_id not in queue.states


def test_stop_during_unknown_send_preserves_retry_outcome_no_next_attempt():
    original = retry_state(0)
    queue = MemoryQueue(original)
    queue.on_send = queue.stop
    queue.response = UploadTransportError("synthetic unknown outcome")
    with pytest.raises(UploadCheckpointReached):
        queue.worker().run_item(queue.item)
    assert queue.events == [("load", CLIENT), ("state", "IN_FLIGHT"),
                            ("send", CLIENT), ("state", "RETRY_WAIT")]
    state = queue.states[CLIENT]
    assert state.state is QueueStatus.RETRY_WAIT and state.ack is None
    assert state.client_upload_id == original.client_upload_id
    assert state.manifest_sha256 == original.manifest_sha256
    assert state.state_revision == original.state_revision + 2
    assert state.attempt_count == 6 and state.epoch_attempt_count == 4
    assert state.retry_epoch == original.retry_epoch == 2
    assert state.last_attempt_at == queue.now
    assert state.next_attempt_at == queue.now + timedelta(seconds=4)
    assert state.last_error.code == "TRANSPORT_ERROR"


def test_runtime_checkpoint_unwinds_contexts_without_quarantine(monkeypatch):
    queue = MemoryQueue(retry_state(3600))
    original = queue.states[CLIENT].to_bytes()
    queue.on_sleep = queue.stop
    queue.install_runtime(monkeypatch)
    runtime = runtime_module.UploadRuntime(SimpleNamespace(spool_root="memory-only-root"))
    assert runtime.run(stop_requested=lambda: queue.stopped) == []
    assert queue.states[CLIENT].to_bytes() == original
    assert queue.events == [("lock-enter",), ("discover",), ("client-enter",),
                            ("load", CLIENT), ("client-exit",), ("lock-exit",)]


def test_runtime_keeps_completed_result_on_stop_before_second_item(monkeypatch):
    queue = MemoryQueue()
    queue.on_send = queue.stop
    queue.install_runtime(monkeypatch)
    runtime = runtime_module.UploadRuntime(SimpleNamespace(spool_root="memory-only-root"))
    results = runtime.run(stop_requested=lambda: queue.stopped)
    assert len(results) == 1 and results[0].state is QueueStatus.UPLOADED
    assert queue.events[-2:] == [("client-exit",), ("lock-exit",)]
    assert ("load", queue.second.client_upload_id) not in queue.events


@pytest.mark.parametrize("predicate", [None, lambda: False])
def test_inactive_stop_retains_normal_worker_path(predicate):
    queue = MemoryQueue()
    assert queue.worker(stop_requested=predicate).run_item(queue.item).state is QueueStatus.UPLOADED
    assert queue.events[-3:] == [("state", "ACKED"), ("move", "uploaded"),
                                ("state", "UPLOADED")]


@pytest.mark.parametrize("entry", ["item", "runtime"])
def test_predicate_error_propagates_before_any_side_effect(entry):
    queue = MemoryQueue()

    def broken():
        raise ValueError("synthetic control failure")

    with pytest.raises(UploadStopCheckError) as error:
        if entry == "item":
            queue.worker(stop_requested=broken).run_item(queue.item)
        else:
            runtime = runtime_module.UploadRuntime(SimpleNamespace(spool_root="memory-only-root"))
            runtime.run(stop_requested=broken)
    assert isinstance(error.value.__cause__, ValueError)
    assert queue.events == [] and queue.states == {}


def test_runtime_predicate_error_unwinds_contexts_without_quarantine(monkeypatch):
    queue = MemoryQueue(retry_state(3600))
    queue.install_runtime(monkeypatch)
    original = queue.states[CLIENT].to_bytes()

    def broken_after_sleep():
        if queue.elapsed:
            # Same type as an item error: still must not be quarantined.
            raise AckMismatch("synthetic control failure")
        return False

    runtime = runtime_module.UploadRuntime(SimpleNamespace(spool_root="memory-only-root"))
    with pytest.raises(UploadStopCheckError) as error:
        runtime.run(stop_requested=broken_after_sleep)
    assert isinstance(error.value.__cause__, AckMismatch)
    assert queue.states[CLIENT].to_bytes() == original
    assert queue.events[-2:] == [("client-exit",), ("lock-exit",)]
