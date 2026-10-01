"""Independent in-memory lifecycle checks. Parent+Mill approval required to run.

Only the adjacent stdlib-only pure core is loaded; never fixture/runtime adapters.
The import loader reads that one module. Test fakes perform no filesystem writes,
subprocess, network, database, environment, sleep or native operations.
"""
import importlib.util
import json
from pathlib import Path
import sys
import unittest


_CORE_PATH = Path(__file__).with_name("BACKEND-OCR-001-realrunner-core-17.py")
_SPEC = importlib.util.spec_from_file_location("realrunner_pure_core_17", _CORE_PATH)
core = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = core
_SPEC.loader.exec_module(core)


class FakeClock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


class MemoryJournal:
    def __init__(self, events):
        self.events = events
        self.fail_event = None
        self.saved = []

    def publish(self, event, payload):
        self.events.append(("publish", event))
        if event == self.fail_event:
            raise RuntimeError("synthetic publication failure")
        self.saved.append((event, dict(payload)))


class MemoryAdapter:
    def __init__(self, identity, events):
        self.identity = dict(identity)
        self.events = events
        self.created = dict(name=identity["name"], oid=731,
                            owner=identity["role"], nonce=identity["nonce"],
                            server=identity["server"])
        self.present = False
        self.attested = True
        self.verifications = []
        self.fenced = True
        self.absence_confirmed = True
        self.create_reply_lost = False
        self.create_takes_effect = True
        self.drop_reply_lost = False
        self.drop_takes_effect = True
        self.reply = None
        self.errors = {}
        self.timeouts = []
        self.after = {}

    def call(self, name, timeout=None):
        self.events.append(("adapter", name))
        if timeout is not None:
            self.timeouts.append(timeout)
        if name in self.errors:
            raise self.errors[name]
        if name in self.after:
            self.after[name]()

    def attest(self, identity, timeout):
        self.call("attest", timeout)
        return identity == self.identity and self.attested

    def exists(self, name, timeout):
        self.call("exists", timeout)
        assert name == self.identity["name"]
        return self.present

    def create(self, name, timeout):
        self.call("create", timeout)
        assert name == self.identity["name"]
        self.present = self.create_takes_effect
        if self.create_reply_lost:
            raise RuntimeError("synthetic CREATE acknowledgement lost")
        return dict(self.created) if self.reply is None else self.reply

    def verify(self, owned, timeout):
        self.call("verify", timeout)
        return self.verifications.pop(0) if self.verifications else owned == self.created

    def fence_writers(self, owned, timeout):
        self.call("fence_writers", timeout)
        assert owned == self.created
        return self.fenced

    def drop(self, owned, timeout):
        self.call("drop", timeout)
        assert owned == self.created
        if self.drop_takes_effect:
            self.present = False
        if self.drop_reply_lost:
            raise RuntimeError("synthetic DROP acknowledgement lost")

    def absent(self, name, timeout):
        self.call("absent", timeout)
        assert name == self.identity["name"]
        return self.absence_confirmed and not self.present

    def release(self):
        self.call("release")


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        self.events = []
        self.identity = dict(name="qa_backend_test_" + "a" * 32,
                             nonce="a" * 32, server="synthetic-server", role="synthetic-role")
        self.clock = FakeClock()
        self.deadline = core.Deadline(self.clock)
        self.deadline.enter("setup")
        self.adapter = MemoryAdapter(self.identity, self.events)
        self.journal = MemoryJournal(self.events)
        self.db = core.OwnedDatabase(self.adapter, self.journal, self.deadline, self.identity)

    def calls(self, name):
        return self.events.count(("adapter", name))

    def assert_no_mutation(self):
        self.assertEqual(self.calls("create"), 0)
        self.assertEqual(self.calls("drop"), 0)

    def begin_owned(self):
        self.db.begin()
        self.assertEqual(self.db.state, "OWNED")
        self.assertEqual(self.db.owned, self.adapter.created)
        self.deadline.enter("teardown")

    def test_confirmed_lifecycle_orders_durable_intents_and_exact_cleanup(self):
        self.assertEqual(self.db.state, "NEW")
        self.assertIsNone(self.db.owned)
        self.begin_owned()
        self.db.finish()
        self.assertEqual(self.db.state, "DROPPED")
        expected = [("publish", "PREPUBLISH"), ("adapter", "attest"),
                    ("adapter", "exists"), ("publish", "CREATE_INTENT"),
                    ("adapter", "create"), ("adapter", "verify"),
                    ("adapter", "fence_writers"), ("adapter", "verify"),
                    ("publish", "DROP_INTENT"), ("adapter", "drop"),
                    ("adapter", "absent"), ("publish", "DROPPED")]
        # Allow additional confirmation journal events; require ordering of the
        # contractual safety boundaries, not a mirror of internal transitions.
        cursor = 0
        for event in self.events:
            if cursor < len(expected) and event == expected[cursor]:
                cursor += 1
        self.assertEqual(cursor, len(expected), self.events)
        self.assertEqual(self.calls("create"), 1)
        self.assertEqual(self.calls("drop"), 1)
        self.assertFalse(self.adapter.present)
        self.assertTrue(all(0 < value <= 15 for value in self.adapter.timeouts))

    def test_prepublish_failure_prevents_even_resource_inspection(self):
        self.journal.fail_event = "PREPUBLISH"
        with self.assertRaises(core.Quarantined):
            self.db.begin()
        self.assert_no_mutation()
        self.assertEqual(self.calls("attest"), 0)
        self.assertEqual(self.calls("exists"), 0)
        self.assertEqual(self.db.state, "QUARANTINED")

    def test_create_intent_failure_prevents_create(self):
        self.journal.fail_event = "CREATE_INTENT"
        with self.assertRaises(core.Quarantined):
            self.db.begin()
        self.assert_no_mutation()
        self.assertEqual(self.db.state, "QUARANTINED")

    def test_confirmed_publication_failure_never_grants_ownership(self):
        self.journal.fail_event = "CREATE_CONFIRMED"
        with self.assertRaises(core.Quarantined):
            self.db.begin()
        self.assertEqual(self.calls("create"), 1)
        self.assertEqual(self.calls("drop"), 0)
        self.assertIsNone(self.db.owned)
        self.assertEqual(self.db.state, "QUARANTINED")
        self.assertTrue(self.adapter.present)

    def test_quarantine_publication_failure_still_blocks_mutation(self):
        self.adapter.attested = False
        self.journal.fail_event = "QUARANTINED"
        with self.assertRaises(core.Quarantined):
            self.db.begin()
        self.assertEqual(self.db.state, "QUARANTINED")
        self.assert_no_mutation()

    def test_unconfirmed_ownership_cannot_be_finished_or_recreated(self):
        self.adapter.create_reply_lost = True
        with self.assertRaises(core.Quarantined):
            self.db.begin()
        for method in (self.db.begin, self.db.finish):
            with self.assertRaises(core.GateError):
                method()
        self.assertEqual(self.calls("create"), 1)
        self.assertEqual(self.calls("drop"), 0)

    def test_collision_is_never_adopted_or_dropped(self):
        self.adapter.present = True
        with self.assertRaises(core.Quarantined):
            self.db.begin()
        self.assert_no_mutation()
        self.assertIsNone(self.db.owned)
        self.assertTrue(self.adapter.present)

    def test_attestation_rejection_prevents_create(self):
        self.adapter.attested = False
        with self.assertRaises(core.Quarantined):
            self.db.begin()
        self.assert_no_mutation()

    def test_create_reply_loss_never_infers_outcome_or_compensates(self):
        for took_effect in (False, True):
            with self.subTest(took_effect=took_effect):
                self.setUp()
                self.adapter.create_takes_effect = took_effect
                self.adapter.create_reply_lost = True
                with self.assertRaises(core.Quarantined):
                    self.db.begin()
                self.assertEqual(self.db.state, "QUARANTINED")
                self.assertEqual(self.calls("create"), 1)
                self.assertEqual(self.calls("drop"), 0)
                self.assertEqual(self.adapter.present, took_effect)

    def test_create_reply_identity_mismatch_quarantines_without_drop(self):
        for key in ("name", "oid", "owner", "nonce", "server"):
            with self.subTest(field=key):
                self.setUp()
                reply = dict(self.adapter.created)
                reply[key] = 0 if key == "oid" else "foreign-identity"
                self.adapter.reply = reply
                with self.assertRaises(core.Quarantined):
                    self.db.begin()
                self.assertEqual(self.db.state, "QUARANTINED")
                self.assertEqual(self.calls("create"), 1)
                self.assertEqual(self.calls("drop"), 0)

    def test_first_ownership_drift_blocks_writer_fence_and_drop(self):
        self.begin_owned()
        self.adapter.verifications = [False]
        with self.assertRaises(core.Quarantined):
            self.db.finish()
        self.assertEqual(self.calls("fence_writers"), 0)
        self.assertEqual(self.calls("drop"), 0)

    def test_ownership_drift_after_writer_fence_blocks_drop(self):
        self.begin_owned()
        self.adapter.verifications = [True, False]
        with self.assertRaises(core.Quarantined):
            self.db.finish()
        self.assertEqual(self.calls("fence_writers"), 1)
        self.assertEqual(self.calls("drop"), 0)

    def test_writer_stop_unconfirmed_blocks_drop(self):
        self.begin_owned()
        self.adapter.fenced = False
        with self.assertRaises(core.Quarantined):
            self.db.finish()
        self.assertEqual(self.calls("drop"), 0)
        self.assertEqual(self.db.state, "QUARANTINED")

    def test_interrupted_writer_fence_blocks_drop(self):
        self.begin_owned()
        self.adapter.errors["fence_writers"] = RuntimeError("synthetic writer interruption")
        with self.assertRaises(core.Quarantined):
            self.db.finish()
        self.assertEqual(self.calls("drop"), 0)

    def test_drop_intent_failure_retains_database(self):
        self.begin_owned()
        self.journal.fail_event = "DROP_INTENT"
        with self.assertRaises(core.Quarantined):
            self.db.finish()
        self.assertEqual(self.calls("drop"), 0)
        self.assertTrue(self.adapter.present)

    def test_writer_fence_intent_failure_prevents_fence_and_drop(self):
        self.begin_owned()
        self.journal.fail_event = "FENCE_WRITERS_INTENT"
        with self.assertRaises(core.Quarantined):
            self.db.finish()
        self.assertEqual(self.calls("fence_writers"), 0)
        self.assertEqual(self.calls("drop"), 0)

    def test_drop_reply_loss_never_retries_or_claims_cleanup(self):
        for took_effect in (False, True):
            with self.subTest(took_effect=took_effect):
                self.setUp()
                self.begin_owned()
                self.adapter.drop_takes_effect = took_effect
                self.adapter.drop_reply_lost = True
                with self.assertRaises(core.Quarantined):
                    self.db.finish()
                self.assertEqual(self.calls("drop"), 1)
                self.assertEqual(self.db.state, "QUARANTINED")
                self.assertEqual(self.adapter.present, not took_effect)
                with self.assertRaises(core.GateError):
                    self.db.finish()
                self.assertEqual(self.calls("drop"), 1)

    def test_absence_not_confirmed_does_not_report_dropped(self):
        self.begin_owned()
        self.adapter.absence_confirmed = False
        with self.assertRaises(core.Quarantined):
            self.db.finish()
        self.assertEqual(self.calls("drop"), 1)
        self.assertEqual(self.db.state, "QUARANTINED")

    def test_dropped_publication_failure_does_not_fabricate_success(self):
        self.begin_owned()
        self.journal.fail_event = "DROPPED"
        with self.assertRaises(core.Quarantined):
            self.db.finish()
        self.assertEqual(self.calls("drop"), 1)
        self.assertEqual(self.db.state, "QUARANTINED")
        self.assertNotIn("DROPPED", [event for event, _ in self.journal.saved])

    def test_expiry_during_inspection_prevents_create(self):
        self.adapter.after["exists"] = lambda: setattr(self.clock, "now", 1120.0)
        with self.assertRaises(core.GateError):
            self.db.begin()
        self.assert_no_mutation()

    def test_expiry_after_fencing_prevents_drop(self):
        self.begin_owned()
        self.adapter.after["fence_writers"] = lambda: setattr(self.clock, "now", 1060.0)
        with self.assertRaises(core.GateError):
            self.db.finish()
        self.assertEqual(self.calls("drop"), 0)

    def test_secret_in_adapter_error_is_not_published(self):
        sentinel = "synthetic-secret-not-for-evidence"
        self.adapter.errors["create"] = RuntimeError("password=" + sentinel)
        with self.assertRaises(core.Quarantined) as caught:
            self.db.begin()
        self.assertNotIn(sentinel, str(caught.exception))
        self.assertNotIn(sentinel, json.dumps(self.journal.saved))
        self.assertEqual(self.calls("drop"), 0)

    def test_release_preserves_quarantine_without_mutation(self):
        self.adapter.create_reply_lost = True
        with self.assertRaises(core.Quarantined):
            self.db.begin()
        self.db.release()
        self.assertEqual(self.calls("release"), 1)
        self.assertEqual(self.db.state, "QUARANTINED")
        self.assertEqual(self.calls("create"), 1)
        self.assertEqual(self.calls("drop"), 0)


class DeadlineTests(unittest.TestCase):
    def test_each_phase_expires_at_equality(self):
        for phase, cap in (("setup", 120), ("productive", 300), ("teardown", 60),
                           ("evidence", 30), ("recovery", 90)):
            with self.subTest(phase=phase):
                clock = FakeClock()
                deadline = core.Deadline(clock)
                if phase == "productive":
                    deadline.enter("setup")
                deadline.enter(phase)
                self.assertEqual(deadline.remaining(), cap)
                clock.now += cap - 0.25
                self.assertEqual(deadline.remaining(), 0.25)
                self.assertLessEqual(deadline.control_timeout(), 0.25)
                clock.now += 0.25
                with self.assertRaises(core.GateError):
                    deadline.remaining()
                with self.assertRaises(core.GateError):
                    deadline.control_timeout()

    def test_phase_transition_cannot_extend_absolute_six_hundred_seconds(self):
        clock = FakeClock()
        deadline = core.Deadline(clock)
        deadline.enter("setup")
        clock.now += 119
        deadline.enter("productive")
        clock.now += 299
        deadline.enter("teardown")
        clock.now += 59
        deadline.enter("evidence")
        clock.now += 29
        deadline.enter("recovery")
        clock.now += 89
        self.assertLessEqual(deadline.remaining(), 5)
        clock.now = 1600.0
        with self.assertRaises(core.GateError):
            deadline.remaining()

    def test_control_timeout_is_bounded_without_sleep(self):
        clock = FakeClock()
        deadline = core.Deadline(clock)
        deadline.enter("setup")
        deadline.enter("productive")
        self.assertGreater(deadline.control_timeout(), 0)
        self.assertLessEqual(deadline.control_timeout(), 15)

    def test_late_phase_entry_uses_only_absolute_remainder(self):
        clock = FakeClock()
        deadline = core.Deadline(clock)
        clock.now += 599.5
        deadline.enter("recovery")
        self.assertEqual(deadline.remaining(), 0.5)
        self.assertEqual(deadline.control_timeout(), 0.5)
        clock.now += 0.5
        with self.assertRaises(core.GateError):
            deadline.remaining()

    def test_reentry_reverse_order_and_unknown_phase_cannot_reset_budget(self):
        for invalid in ("productive", "setup", "unknown"):
            with self.subTest(phase=invalid):
                clock = FakeClock()
                deadline = core.Deadline(clock)
                deadline.enter("setup")
                deadline.enter("productive")
                clock.now += 12
                before = deadline.remaining()
                with self.assertRaises(core.GateError):
                    deadline.enter(invalid)
                self.assertEqual(deadline.remaining(), before)

    def test_productive_requires_setup_and_rejects_expired_setup(self):
        for elapsed in (None, 120, 120.001):
            with self.subTest(setup_elapsed=elapsed):
                clock = FakeClock()
                deadline = core.Deadline(clock)
                if elapsed is not None:
                    deadline.enter("setup")
                    clock.now += elapsed
                with self.assertRaises(core.GateError):
                    deadline.enter("productive")
                self.assertNotEqual(deadline.phase, "productive")
        clock = FakeClock()
        deadline = core.Deadline(clock)
        deadline.enter("setup")
        clock.now += 119.999
        deadline.enter("productive")
        self.assertAlmostEqual(deadline.remaining(), 300)

    def test_cleanup_can_follow_expired_phase_without_extending_absolute_limit(self):
        for phase, cap in (("teardown", 60), ("recovery", 90)):
            with self.subTest(next_phase=phase):
                clock = FakeClock()
                deadline = core.Deadline(clock)
                deadline.enter("setup")
                clock.now += 121
                deadline.enter(phase)
                self.assertEqual(deadline.remaining(), cap)
        clock = FakeClock()
        deadline = core.Deadline(clock)
        deadline.enter("setup")
        clock.now += 600
        with self.assertRaises(core.GateError):
            deadline.enter("recovery")


def synthetic_inputs():
    # Independent fixture data, not built from implementation KEYS or defaults.
    # These strings are never resolved, opened or passed to a real adapter.
    return dict(schema_version=1, nonce="a" * 32,
                new_image_id="sha256:" + "b" * 64,
                source_manifest_sha256="c" * 64,
                model_source="/synthetic/models", model_manifest_sha256="d" * 64,
                network="synthetic-network", db_host="synthetic-db", db_port=5432,
                db_role="synthetic_role", db_server_id="123456789",
                approval_sha256="e" * 64, architect_sha256="f" * 64,
                evidence_dir="/synthetic/evidence", docker_executable="/synthetic/bin/docker",
                credential_env_name="POSTGRES_PASSWORD")


class InputTests(unittest.TestCase):
    def encode(self, value):
        return json.dumps(value).encode("utf-8")

    def test_valid_synthetic_input_and_inclusive_size_bound(self):
        value = synthetic_inputs()
        raw = self.encode(value)
        self.assertEqual(core.parse_inputs(raw), value)
        padded = raw + b" " * (16384 - len(raw))
        self.assertEqual(core.parse_inputs(padded), value)
        with self.assertRaises(core.GateError):
            core.parse_inputs(padded + b" ")

    def test_nonbytes_and_invalid_json_are_rejected(self):
        for raw in ("{}", bytearray(b"{}"), None, b"", b"\xff", b"{", b"[]", b"null", b"true"):
            with self.subTest(kind=type(raw).__name__, value=repr(raw)):
                with self.assertRaises(core.GateError):
                    core.parse_inputs(raw)

    def test_duplicate_key_is_rejected_even_if_values_match(self):
        raw = self.encode(synthetic_inputs())
        raw = b'{"schema_version":1,' + raw[1:]
        with self.assertRaises(core.GateError):
            core.parse_inputs(raw)

    def test_unknown_missing_and_null_fields_are_rejected(self):
        value = synthetic_inputs()
        extra = dict(value, unreviewed_option="synthetic")
        with self.assertRaises(core.GateError):
            core.parse_inputs(self.encode(extra))
        for key in value:
            with self.subTest(field=key, variant="missing"):
                candidate = dict(value)
                del candidate[key]
                with self.assertRaises(core.GateError):
                    core.parse_inputs(self.encode(candidate))
            with self.subTest(field=key, variant="null"):
                candidate = dict(value)
                candidate[key] = None
                with self.assertRaises(core.GateError):
                    core.parse_inputs(self.encode(candidate))

    def test_version_and_port_require_exact_integer_types_and_ranges(self):
        cases = [("schema_version", v) for v in (True, 1.0, "1", 0, 2)]
        cases += [("db_port", v) for v in (True, 5432.0, "5432", 0, -1, 65536)]
        for key, invalid in cases:
            with self.subTest(field=key, value=invalid):
                value = synthetic_inputs()
                value[key] = invalid
                with self.assertRaises(core.GateError):
                    core.parse_inputs(self.encode(value))
        for port in (1, 65535):
            value = synthetic_inputs()
            value["db_port"] = port
            self.assertEqual(core.parse_inputs(self.encode(value))["db_port"], port)

    def test_digest_nonce_image_and_server_format(self):
        cases = [("source_manifest_sha256", "A" * 64), ("model_manifest_sha256", "a" * 63),
                 ("approval_sha256", "g" * 64), ("architect_sha256", "a" * 65),
                 ("nonce", "a" * 31), ("nonce", "A" * 32),
                 ("new_image_id", "mutable:latest"),
                 ("new_image_id", "sha256:932ae646c7e8873083724512859bfa89ce0e3c3c7ee1093c6260788d76d66d51"),
                 ("db_server_id", "server-name"), ("db_server_id", "1" * 25)]
        for key, invalid in cases:
            with self.subTest(field=key, value=invalid):
                value = synthetic_inputs()
                value[key] = invalid
                with self.assertRaises(core.GateError):
                    core.parse_inputs(self.encode(value))

    def test_strings_reject_controls_nonstring_and_oversize(self):
        for invalid in (False, 1, [], {}, "", "x" * 1025, "valid\nunsafe", "valid\x00unsafe"):
            with self.subTest(value=repr(invalid)[:40]):
                value = synthetic_inputs()
                value["model_source"] = invalid
                with self.assertRaises(core.GateError):
                    core.parse_inputs(self.encode(value))

    def test_identifiers_and_secret_channel_are_closed(self):
        for key in ("network", "db_host", "db_role"):
            for invalid in ("-leading", "a b", "a;b", "a/b", "x" * 128):
                with self.subTest(field=key, value=invalid):
                    value = synthetic_inputs()
                    value[key] = invalid
                    with self.assertRaises(core.GateError):
                        core.parse_inputs(self.encode(value))
        value = synthetic_inputs()
        value["credential_env_name"] = "UNREVIEWED_PASSWORD"
        with self.assertRaises(core.GateError):
            core.parse_inputs(self.encode(value))

    def test_path_traversal_relative_and_mount_syntax_rejected_without_probes(self):
        for key in ("model_source", "evidence_dir", "docker_executable"):
            for invalid in ("relative/path", "/safe/../escape", "C:\\safe\\..\\escape", "/path,ro=false"):
                with self.subTest(field=key, value=invalid):
                    value = synthetic_inputs()
                    value[key] = invalid
                    with self.assertRaises(core.GateError):
                        core.parse_inputs(self.encode(value))
        value = synthetic_inputs()
        value["evidence_dir"] = value["model_source"].upper()
        with self.assertRaises(core.GateError):
            core.parse_inputs(self.encode(value))


class ResultTests(unittest.TestCase):
    DIGEST = "89d587ee744e52a53593eae177366efe9b72079d6c0eacecad91c0ec916221ed"

    def test_scoped_success_requires_one_clean_case_and_profile(self):
        result = core.safe_result(1, 0, 0, 0, self.DIGEST, True)
        self.assertEqual(result["status"], "PASS_SCOPED_REALRUNNER")
        for counts in ((0, 0, 0, 0), (1, 1, 0, 0), (1, 0, 1, 0), (1, 0, 0, 1)):
            with self.subTest(counts=counts):
                result = core.safe_result(*counts, self.DIGEST, True)
                self.assertNotEqual(result["status"], "PASS_SCOPED_REALRUNNER")
        result = core.safe_result(1, 0, 0, 0, self.DIGEST, False)
        self.assertNotEqual(result["status"], "PASS_SCOPED_REALRUNNER")
        with self.assertRaises(core.GateError):
            core.safe_result(1, 0, 0, 0, "a" * 64, True)

    def test_result_counts_reject_bool_negative_or_multiple_cases(self):
        for counts in ((True, 0, 0, 0), (1, False, 0, 0), (-1, 0, 0, 0), (2, 0, 0, 0)):
            with self.subTest(counts=counts):
                with self.assertRaises(core.GateError):
                    core.safe_result(*counts, self.DIGEST, True)

    def test_numeric_cleanup_is_not_positive_boolean_attestation(self):
        # Static review currently finds numeric1 equals True in core's tuple
        # comparison. Preserve the safety expectation; parent must reconcile
        # before the one approved execution rather than weakening this oracle.
        for cleanup in (1, 1.0):
            with self.subTest(cleanup_type=type(cleanup).__name__):
                try:
                    result = core.safe_result(1, 0, 0, 0, self.DIGEST, cleanup)
                except core.GateError:
                    continue
                self.assertNotEqual(result["status"], "PASS_SCOPED_REALRUNNER")


if __name__ == "__main__":
    unittest.main()
