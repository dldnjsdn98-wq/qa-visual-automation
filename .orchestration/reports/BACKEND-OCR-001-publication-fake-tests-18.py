"""PROPOSED_NOT_RUN. Pure publication policy only; no helper/runtime imports.

The fixed import loader reads one sibling pure module. All remaining activity is
in-memory data and event calls: no filesystem mutation, threads, sleeps, native
helpers, subprocesses, environment mutation, DB, Docker or network.
"""
import importlib.util
from pathlib import Path
import sys
from dataclasses import replace
import base64
import hashlib
import json
import unittest


_PATH = Path(__file__).with_name("BACKEND-OCR-001-publication-policy-18.py")
_SPEC = importlib.util.spec_from_file_location("publication_pure_policy_18", _PATH)
policy = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = policy
_SPEC.loader.exec_module(policy)


def qualification():
    anchor = b"synthetic-preprovisioned-anchor"
    return policy.Qualification(
        capability=policy.Capability.PROCESS_INTERRUPTION,
        approval_sha256="a" * 64, adapter_sha256="b" * 64,
        bridge_identity="synthetic-bridge", ipc_identity="synthetic-live-ipc",
        qualification_sha256="c" * 64,
        endpoints=(policy.Endpoint("producer", "windows", "synthetic-store-w",
                                   "synthetic-volume-w", "synthetic-rights-w"),
                   policy.Endpoint("consumer", "linux", "synthetic-store-l",
                                   "synthetic-volume-l", "synthetic-rights-l")),
        anchor_name="synthetic-anchor", anchor_bytes=anchor,
        anchor_sha256=hashlib.sha256(anchor).hexdigest())


def record(sequence=1):
    return policy.Record("synthetic-run", "synthetic-operation", sequence,
                         "CREATE_INTENT", "a" * 64, b"synthetic-intent")


def completion(request, status):
    return policy.Completion(request, status, raw=request.raw,
                             file_identity="synthetic-retained-file")


class ControllerTests(unittest.TestCase):
    def controller(self, phase=100, absolute=600):
        return policy.Controller(qualification(), "synthetic-run", "synthetic-controller", phase, absolute)

    def boot(self, controller):
        requests = controller.bootstrap(0, ("producer", "consumer"))
        for request in requests:
            controller.accept(completion(request, policy.Status.VALIDATED), 1)
        self.assertEqual(controller.state, "IDLE")
        return requests

    def publishing(self, controller):
        self.boot(controller)
        return controller.begin(record(), "producer", "consumer", 2)

    def ready(self, controller):
        request = self.publishing(controller)
        consumer = controller.accept(completion(request, policy.Status.PUBLISHED), 3)
        controller.accept(completion(consumer, policy.Status.VALIDATED), 4)
        self.assertEqual(controller.state, "READY")
        return request, consumer

    def assert_revoked(self, controller):
        self.assertEqual(controller.state, "REVOKED")
        with self.assertRaises(policy.ProtocolError):
            controller.take_authority(5)

    def test_bootstrap_requires_both_exact_endpoint_validations(self):
        controller = self.controller()
        requests = controller.bootstrap(0, ("producer", "consumer"))
        self.assertEqual(len(requests), 2)
        self.assertEqual({r.endpoint for r in requests}, {"producer", "consumer"})
        self.assertEqual({r.action for r in requests}, {"PREPARE"})
        self.assertEqual({r.raw for r in requests}, {qualification().anchor_bytes})
        controller.accept(completion(requests[0], policy.Status.VALIDATED), 1)
        self.assertEqual(controller.state, "PREPARING")
        controller.accept(completion(requests[1], policy.Status.VALIDATED), 2)
        self.assertEqual(controller.state, "IDLE")
        self.assertEqual(controller.cleanup_status, "UNCONFIRMED")

    def test_begin_before_bootstrap_cannot_issue_publication(self):
        controller = self.controller()
        with self.assertRaises(policy.ProtocolError):
            controller.begin(record(), "producer", "consumer", 0)
        self.assertEqual(controller.issued_tickets, set())
        self.assert_revoked(controller)

    def test_published_is_not_authority_until_consumer_validates(self):
        controller = self.controller()
        request = self.publishing(controller)
        consumer = controller.accept(completion(request, policy.Status.PUBLISHED), 3)
        self.assertEqual(consumer.action, "CONSUME")
        self.assertEqual(consumer.raw, request.raw)
        self.assertEqual(consumer.sha256, hashlib.sha256(request.raw).hexdigest())
        self.assertEqual(controller.state, "CONSUMING")
        with self.assertRaises(policy.ProtocolError):
            controller.take_authority(4)
        self.assert_revoked(controller)

    def test_exact_receipts_yield_single_use_bound_grant(self):
        controller = self.controller()
        request, _ = self.ready(controller)
        grant = controller.take_authority(5)
        self.assertEqual((grant.controller, grant.run, grant.operation, grant.sequence),
                         ("synthetic-controller", "synthetic-run", "synthetic-operation", 1))
        self.assertEqual(grant.record_sha256, hashlib.sha256(request.raw).hexdigest())
        self.assertLessEqual(grant.deadline, request.deadline)
        with self.assertRaises(policy.ProtocolError):
            controller.take_authority(6)
        self.assert_revoked(controller)

    def test_collision_never_commands_overwrite_or_adopts_existing_target(self):
        for old in (b"synthetic-foreign-old", record().encode()):
            with self.subTest(same_bytes=old == record().encode()):
                controller = self.controller()
                request = self.publishing(controller)
                # This store models retained evidence only, not helper semantics.
                store = {request.name: old}
                snapshot = dict(store)
                next_request = controller.accept(policy.Completion(
                    request, policy.Status.COLLISION, raw=old,
                    file_identity="synthetic-existing-file"), 3)
                self.assertIsNone(next_request)
                self.assertEqual(store, snapshot)
                self.assert_revoked(controller)
                self.assertEqual(controller.cleanup_status, "UNCONFIRMED")

    def test_failed_flush_or_missing_ack_revokes_even_if_bytes_exist(self):
        for raw in (b"", b"partial", record().encode()):
            with self.subTest(raw_length=len(raw)):
                controller = self.controller()
                request = self.publishing(controller)
                result = controller.accept(policy.Completion(
                    request, policy.Status.UNCERTAIN, raw=raw,
                    error_type="synthetic-flush-or-reply-loss"), 3)
                self.assertIsNone(result)
                self.assert_revoked(controller)

    def test_partial_foreign_or_missing_file_identity_receipt_revokes(self):
        variants = (dict(raw=b"partial"), dict(raw=b"foreign"),
                    dict(file_identity=None), dict(file_identity=""))
        for changes in variants:
            with self.subTest(changes=changes):
                controller = self.controller()
                request = self.publishing(controller)
                controller.accept(replace(completion(request, policy.Status.PUBLISHED), **changes), 3)
                self.assert_revoked(controller)

    def test_all_retained_request_bindings_reject_foreign_completion(self):
        variants = dict(controller="foreign-controller", run="foreign-run", ticket=999,
                        action="CONSUME", endpoint="consumer", name="foreign-name",
                        raw=b"foreign", sha256="d" * 64, deadline=99,
                        capabilities=frozenset({"evidence_io", "docker"}))
        for field, value in variants.items():
            with self.subTest(field=field):
                controller = self.controller()
                request = self.publishing(controller)
                foreign = replace(request, **{field: value})
                if field == "capabilities":
                    with self.assertRaises(policy.ProtocolError):
                        controller.accept(completion(foreign, policy.Status.PUBLISHED), 3)
                else:
                    self.assertIsNone(controller.accept(
                        completion(foreign, policy.Status.PUBLISHED), 3))
                self.assert_revoked(controller)

    def test_consumer_raw_must_match_exact_published_record(self):
        controller = self.controller()
        request = self.publishing(controller)
        consumer = controller.accept(completion(request, policy.Status.PUBLISHED), 3)
        controller.accept(replace(completion(consumer, policy.Status.VALIDATED),
                                  raw=record(2).encode()), 4)
        self.assert_revoked(controller)

    def test_unsupported_or_collision_or_uncertain_status_revokes(self):
        for status in (policy.Status.UNSUPPORTED, policy.Status.COLLISION, policy.Status.UNCERTAIN):
            with self.subTest(status=status):
                controller = self.controller()
                requests = controller.bootstrap(0)
                controller.accept(completion(requests[0], status), 1)
                self.assert_revoked(controller)

    def test_late_publication_cannot_resurrect_timeout(self):
        controller = self.controller()
        request = self.publishing(controller)
        with self.assertRaises(policy.ProtocolError):
            controller.tick(request.deadline)
        self.assertIsNone(controller.accept(completion(request, policy.Status.PUBLISHED), 30))
        self.assert_revoked(controller)
        self.assertEqual(controller.cleanup_status, "UNCONFIRMED")

    def test_late_consumer_receipt_cannot_resurrect_revocation(self):
        controller = self.controller()
        request = self.publishing(controller)
        consumer = controller.accept(completion(request, policy.Status.PUBLISHED), 3)
        controller.revoke("CHANNEL_LOSS")
        self.assertIsNone(controller.accept(completion(consumer, policy.Status.VALIDATED), 4))
        self.assert_revoked(controller)

    def test_revocation_is_local_even_without_quarantine_publication(self):
        controller = self.controller()
        request = self.publishing(controller)
        count = len(controller.issued_tickets)
        controller.revoke("QUARANTINE_PUBLISH_FAILED")
        self.assertEqual(len(controller.issued_tickets), count)
        controller.accept(completion(request, policy.Status.PUBLISHED), 4)
        self.assert_revoked(controller)

    def test_unresponsive_helper_does_not_block_controller_event_progress(self):
        controller = self.controller()
        request = self.publishing(controller)
        # No thread/helper exists; unanswered request remains an in-memory value.
        for now in (3, 4, 8, 16):
            controller.tick(now)
            self.assertEqual(controller.state, "PUBLISHING")
        with self.assertRaises(policy.ProtocolError):
            controller.tick(request.deadline)
        self.assertEqual(controller.state, "REVOKED")

    def test_request_wait_is_bounded_by_control_phase_and_absolute_limits(self):
        for phase, absolute, expected in ((100, 600, 15), (10, 600, 10), (100, 8, 8)):
            with self.subTest(phase=phase, absolute=absolute):
                controller = self.controller(phase, absolute)
                requests = controller.bootstrap(0)
                self.assertEqual({r.deadline for r in requests}, {expected})

    def test_invalid_or_reversing_clock_revokes(self):
        for now in (-1, True, float("inf"), float("nan"), 0):
            with self.subTest(now=now):
                controller = self.controller()
                self.boot(controller)
                with self.assertRaises(policy.ProtocolError):
                    controller.tick(now)
                self.assertEqual(controller.state, "REVOKED")

    def test_helper_requests_have_evidence_io_only(self):
        controller = self.controller()
        requests = list(self.boot(controller))
        publication = controller.begin(record(), "producer", "consumer", 2)
        requests.append(publication)
        requests.append(controller.accept(completion(publication, policy.Status.PUBLISHED), 3))
        for request in requests:
            self.assertEqual(request.capabilities, frozenset({"evidence_io"}))
            self.assertIn(request.action, {"PREPARE", "PUBLISH", "CONSUME"})
        # Declarative capability scope only, not an OS sandbox proof.

    def test_completion_does_not_count_as_helper_exit(self):
        controller = self.controller()
        self.ready(controller)
        self.assertEqual(controller.cleanup_status, "UNCONFIRMED")
        tickets = sorted(controller.issued_tickets)
        for ticket in tickets[:-1]:
            controller.note_helper_exit(ticket)
        self.assertEqual(controller.cleanup_status, "UNCONFIRMED")
        controller.note_helper_exit(tickets[-1])
        self.assertEqual(controller.cleanup_status, "CONFIRMED")

    def test_unknown_helper_exit_does_not_confirm_cleanup(self):
        controller = self.controller()
        self.publishing(controller)
        with self.assertRaises(policy.ProtocolError):
            controller.note_helper_exit(999)
        self.assertEqual(controller.cleanup_status, "UNCONFIRMED")

    def test_unacknowledged_mutation_revokes_no_replay(self):
        controller = self.controller()
        self.ready(controller)
        controller.take_authority(5)
        controller.settle(False, 6)
        self.assert_revoked(controller)
        with self.assertRaises(policy.ProtocolError):
            controller.begin(record(2), "producer", "consumer", 7)

    def test_acknowledged_mutation_requires_next_sequence(self):
        controller = self.controller()
        self.ready(controller)
        controller.take_authority(5)
        controller.settle(True, 6)
        self.assertEqual(controller.state, "IDLE")
        with self.assertRaises(policy.ProtocolError):
            controller.begin(record(), "producer", "consumer", 7)
        self.assertEqual(controller.state, "REVOKED")

    def test_default_bootstrap_enrolls_only_windows_then_linux_explicitly(self):
        controller = self.controller()
        initial = controller.bootstrap(0)
        self.assertEqual([r.endpoint for r in initial], ["producer"])
        controller.accept(completion(initial[0], policy.Status.VALIDATED), 1)
        self.assertEqual(controller.prepared, {"producer"})
        later = controller.bootstrap(2, ("consumer",))
        self.assertEqual([r.endpoint for r in later], ["consumer"])
        controller.accept(completion(later[0], policy.Status.VALIDATED), 3)
        self.assertEqual(controller.prepared, {"producer", "consumer"})
        with self.assertRaises(policy.ProtocolError):
            controller.bootstrap(4, ("producer",))
        self.assert_revoked(controller)

    def test_unenrolled_consumer_forbids_cross_endpoint_publication(self):
        controller = self.controller()
        initial = controller.bootstrap(0)
        controller.accept(completion(initial[0], policy.Status.VALIDATED), 1)
        with self.assertRaises(policy.ProtocolError):
            controller.begin(record(), "producer", "consumer", 2)
        self.assert_revoked(controller)

    def test_local_publication_still_requires_separate_consumer_task(self):
        controller = self.controller()
        initial = controller.bootstrap(0)
        controller.accept(completion(initial[0], policy.Status.VALIDATED), 1)
        request = controller.begin(record(), "producer", "producer", 2)
        consumer = controller.accept(completion(request, policy.Status.PUBLISHED), 3)
        self.assertNotEqual(consumer.ticket, request.ticket)
        self.assertEqual(consumer.endpoint, request.endpoint)
        self.assertEqual(consumer.action, "CONSUME")
        self.assertEqual(controller.state, "CONSUMING")
        controller.accept(completion(consumer, policy.Status.VALIDATED), 4)
        self.assertEqual(controller.state, "READY")

    def test_queued_gate_consumes_only_at_actual_dispatch_boundary(self):
        controller = self.controller()
        request, _ = self.ready(controller)
        gate = controller.dispatch(5)
        self.assertEqual(controller.state, "ARMED")
        self.assertFalse(gate.used)
        grant = gate.consume_once(6)
        self.assertTrue(gate.used)
        self.assertEqual(controller.state, "ISSUED")
        self.assertEqual(grant.record_sha256, hashlib.sha256(request.raw).hexdigest())
        self.assertEqual(grant.sequence, 1)

    def test_revocation_between_queue_and_dispatch_blocks_consumption(self):
        controller = self.controller()
        self.ready(controller)
        gate = controller.dispatch(5)
        controller.revoke("PARENT_REVOKED")
        with self.assertRaises(policy.ProtocolError):
            gate.consume_once(6)
        self.assertFalse(gate.used)
        self.assert_revoked(controller)

    def test_expiry_at_actual_dispatch_cannot_use_earlier_ready_receipt(self):
        controller = self.controller()
        request, _ = self.ready(controller)
        gate = controller.dispatch(5)
        with self.assertRaises(policy.ProtocolError):
            gate.consume_once(request.deadline)
        self.assertFalse(gate.used)
        self.assertEqual(controller.state, "REVOKED")

    def test_duplicate_dispatch_consumption_revokes(self):
        controller = self.controller()
        self.ready(controller)
        gate = controller.dispatch(5)
        gate.consume_once(6)
        with self.assertRaises(policy.ProtocolError):
            gate.consume_once(7)
        self.assert_revoked(controller)

    def test_old_gate_cannot_consume_new_operation_authority(self):
        controller = self.controller()
        self.ready(controller)
        old_gate = controller.dispatch(5)
        old_gate.consume_once(6)
        controller.settle(True, 7)
        request = controller.begin(record(2), "producer", "consumer", 8)
        consumer = controller.accept(completion(request, policy.Status.PUBLISHED), 9)
        controller.accept(completion(consumer, policy.Status.VALIDATED), 10)
        new_gate = controller.dispatch(11)
        self.assertEqual(controller.state, "ARMED")
        with self.assertRaises(policy.ProtocolError):
            old_gate.consume_once(12)
        self.assertFalse(new_gate.used)
        self.assertEqual(controller.state, "REVOKED")

    def test_gate_record_identity_mismatch_blocks_actual_dispatch(self):
        controller = self.controller()
        self.ready(controller)
        gate = controller.dispatch(5)
        # Same value but a different record object is not the retained operation.
        gate.record = replace(gate.record)
        with self.assertRaises(policy.ProtocolError):
            gate.consume_once(6)
        self.assertFalse(gate.used)
        self.assert_revoked(controller)

    def test_uncertain_dispatch_revokes_without_cleanup_confirmation(self):
        controller = self.controller()
        self.ready(controller)
        gate = controller.dispatch(5)
        gate.consume_once(6)
        gate.uncertain()
        self.assert_revoked(controller)
        self.assertEqual(controller.cleanup_status, "UNCONFIRMED")

    def test_malformed_completion_or_request_or_status_revokes(self):
        for variant in ("completion", "request", "status"):
            with self.subTest(variant=variant):
                controller = self.controller()
                request = self.publishing(controller)
                value = completion(request, policy.Status.PUBLISHED)
                if variant == "completion":
                    value = None
                elif variant == "request":
                    value = replace(value, request=None)
                else:
                    value = replace(value, status=policy.Status.PUBLISHED.value)
                with self.assertRaises(policy.ProtocolError):
                    controller.accept(value, 3)
                self.assert_revoked(controller)

    def test_success_with_error_type_is_not_success_or_secret_evidence(self):
        controller = self.controller()
        request = self.publishing(controller)
        sentinel = "synthetic-private-error-detail"
        controller.accept(replace(completion(request, policy.Status.PUBLISHED),
                                  error_type=sentinel), 3)
        self.assert_revoked(controller)
        self.assertNotIn(sentinel, controller.reason)


class QualificationTests(unittest.TestCase):
    def test_unknown_bridge_ipc_or_qualification_identity_fails_closed(self):
        for field in ("bridge_identity", "ipc_identity", "approval_sha256",
                      "adapter_sha256", "qualification_sha256"):
            for value in (None, ""):
                with self.subTest(field=field, value=value):
                    with self.assertRaises(policy.Unavailable):
                        policy.Controller(replace(qualification(), **{field: value}), "run", "controller", 10, 20)

    def test_unknown_endpoint_store_volume_rights_fails_closed(self):
        for field in ("store_identity", "volume_identity", "rights_identity"):
            with self.subTest(field=field):
                q = qualification()
                endpoint = replace(q.endpoints[0], **{field: None})
                with self.assertRaises(policy.Unavailable):
                    policy.Controller(replace(q, endpoints=(endpoint, q.endpoints[1])), "run", "controller", 10, 20)

    def test_stronger_durability_and_missing_backend_are_rejected(self):
        with self.assertRaises(policy.Unavailable):
            replace(qualification(), capability=policy.Capability.HOST_CRASH).validate()
        q = qualification()
        with self.assertRaises(policy.Unavailable):
            replace(q, endpoints=(q.endpoints[0], replace(q.endpoints[1], backend="windows"))).validate()

    def test_bootstrap_anchor_must_be_exact_and_bounded(self):
        for changes in (dict(anchor_bytes=b""), dict(anchor_bytes=b"foreign"),
                        dict(anchor_bytes=b"x" * 32769), dict(anchor_sha256="d" * 64)):
            with self.subTest(changes=list(changes)):
                with self.assertRaises(policy.Unavailable):
                    replace(qualification(), **changes).validate()


class RecordTests(unittest.TestCase):
    def test_envelope_binds_exact_payload_and_identity(self):
        value = record()
        raw = value.encode()
        decoded = json.loads(raw)
        self.assertEqual(decoded["run"], value.run)
        self.assertEqual(decoded["operation"], value.operation)
        self.assertEqual(decoded["sequence"], value.sequence)
        self.assertEqual(decoded["approval_sha256"], value.approval_sha256)
        self.assertEqual(decoded["payload_length"], len(value.payload))
        self.assertEqual(decoded["payload_sha256"], hashlib.sha256(value.payload).hexdigest())
        self.assertEqual(base64.b64decode(decoded["payload_base64"]), value.payload)
        self.assertEqual(decoded["capability"], "PROCESS_INTERRUPTION")
        self.assertEqual(raw, value.encode())

    def test_invalid_record_types_and_bounds_are_rejected(self):
        for changes in (dict(sequence=True), dict(sequence=0), dict(sequence=1000001),
                        dict(payload="not-bytes"), dict(payload=b"x" * 16001),
                        dict(run="foreign/path"), dict(approval_sha256="invalid")):
            with self.subTest(changes=list(changes)):
                with self.assertRaises(policy.ProtocolError):
                    replace(record(), **changes).encode()


if __name__ == "__main__":
    unittest.main()
