"""PROPOSED_NOT_RUN: reusable pure wire subset, not core20 qualification.

Fixed sibling loader only. No policy/helper/product import or I/O effect tests.
Only the test loader reads source; test cases use synthetic bytes and times.
"""
import base64
import hashlib
import importlib.util
from pathlib import Path
import unittest

_SOURCE = Path(__file__).resolve().with_name('BACKEND-OCR-001-publication-core-wire-20.py')
_SPEC = importlib.util.spec_from_file_location('publication_core_wire20_subset', _SOURCE)
wire = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(wire)


class PrimitiveTests(unittest.TestCase):
    def rejects(self, spec, value):
        with self.assertRaises(wire.WireError):
            wire.validate_value(spec, value)

    def test_integer_exact_types_and_bounds(self):
        for value in (0, (1 << 63) - 1):
            wire.validate_value('u63', value)
        for value in (True, False, 1.0, -1, 1 << 63, '1', None):
            with self.subTest(value=value):
                self.rejects('u63', value)
        self.rejects('pos', 0)
        wire.validate_value('pos', 1)
        wire.validate_value('count', 1000000)
        self.rejects('count', 1000001)

    def test_bool_and_literal_are_not_integer_aliases(self):
        wire.validate_value('bool', True)
        self.rejects('bool', 1)
        self.rejects(wire.literal(True), 1)
        self.rejects(wire.literal(0), False)
        wire.validate_value(wire.literal(None), None)

    def test_closed_records_missing_extra_and_wrong_type(self):
        spec = {'counter': 'u63', 'nested': {'ready': 'bool'}}
        wire.validate_value(spec, {'counter': 0, 'nested': {'ready': True}})
        for value in ({'counter': 0}, {'counter': 0, 'nested': {'ready': True, 'extra': 1}},
                      {'counter': 0, 'nested': {'ready': 1}}, [], None):
            with self.subTest(value=value):
                self.rejects(spec, value)

    def test_unknown_descriptors_and_values_fail(self):
        for spec in ('arbitrary', ('unsupported',), (), ('int',), ('enum', []),
                     ('base64', True), ('array', 'name', False), [], object()):
            with self.subTest(spec=repr(spec)):
                self.rejects(spec, {})
        self.rejects({}, object())

    def test_hash_case_length_and_digest_prefix(self):
        wire.validate_value('hash', 'a' * 64)
        wire.validate_value('digest', 'sha256:' + '0' * 64)
        for value in ('A' * 64, 'a' * 63, 'a' * 65, 'g' * 64):
            self.rejects('hash', value)
        self.rejects('digest', 'SHA256:' + '0' * 64)

    def test_ascii_names_and_text_boundaries(self):
        wire.validate_value('name', 'a._-0')
        wire.validate_value('name_empty', '')
        wire.validate_value('text', 'x' * 512)
        for value in ('.', '..', '', '../x', 'a/b', 'a\\b', '한글'):
            self.rejects('name', value)
        for value in ('', 'x' * 513, 'a\x00b', 'é'):
            self.rejects('text', value)
        self.rejects('id', 'a.b')

    def test_base64_canonical_padding_bits_and_limits(self):
        spec = wire.b64(2)
        for raw in (b'', b'a', b'ab'):
            wire.validate_value(spec, base64.b64encode(raw).decode('ascii'))
        for value in ('YQ', 'YQ===', 'YR==', 'YQ==\n', '____', 'YWJj', 4):
            with self.subTest(value=value):
                self.rejects(spec, value)
        wire.validate_value('secret', base64.b64encode(b'x' * 32).decode('ascii'))
        self.rejects('secret', base64.b64encode(b'x' * 31).decode('ascii'))

    def test_arrays_unique_and_capped(self):
        spec = ('array', 'name', 2)
        wire.validate_value(spec, ['one', 'two'])
        for value in (['one', 'one'], ['one', 'two', 'three'], ('one',)):
            self.rejects(spec, value)

    def test_finite_exception_explicit_only(self):
        wire.validate_value('finite', 0.25)
        for value in (True, -0.5, float('nan'), float('inf'), 10 ** 400):
            self.rejects('finite', value)
        self.rejects({'deadline_ns': 'u63'}, {'deadline_ns': 0.25})


class CanonicalTests(unittest.TestCase):
    def test_exact_sorted_compact_ascii_encoding(self):
        self.assertEqual(wire.canonical({'z': True, 'a': [None, 0]}), b'{"a":[null,0],"z":true}')

    def test_duplicate_keys_and_noncanonical_forms_rejected(self):
        for raw in (b'{"a":1,"a":2}', b'{ "a":1}', b'{"z":0,"a":1}',
                    b'{"a":NaN}', b'{"a":01}', b'{"a":"\\u0061"}', b'\xff'):
            with self.subTest(raw=raw), self.assertRaises(wire.WireError):
                wire._parse(raw, 4096)

    def test_parse_size_and_exact_boundary(self):
        raw = b'{"a":1}'
        self.assertEqual(wire._parse(raw, len(raw)), {'a': 1})
        for data, cap in ((raw, len(raw) - 1), (b'', 4096)):
            with self.assertRaises(wire.WireError):
                wire._parse(data, cap)

    def test_ordinary_string_and_explicit_base64_caps(self):
        wire.canonical('x' * 4096)
        with self.assertRaises(wire.WireError):
            wire.canonical('x' * 4097)
        raw = b'x' * 16000
        wire.validate_value({'payload_base64': wire.b64(16000)},
                            {'payload_base64': base64.b64encode(raw).decode('ascii')})
        with self.assertRaises(wire.WireError):
            wire.validate_value({'payload_base64': wire.b64(16000)},
                                {'payload_base64': base64.b64encode(raw + b'x').decode('ascii')})

    def test_depth_limit(self):
        value = 0
        for _ in range(12):
            value = [value]
        wire.canonical(value)
        with self.assertRaises(wire.WireError):
            wire.canonical([value])

    def test_node_limit_includes_container(self):
        wire.canonical([0] * 2047)
        with self.assertRaises(wire.WireError):
            wire.canonical([0] * 2048)

    def test_non_json_types_and_nonfinite_rejected(self):
        for value in ({1: 'x'}, (1,), b'x', object(), float('nan'), float('inf')):
            with self.subTest(value=repr(value)), self.assertRaises(wire.WireError):
                wire.canonical(value)

    def test_whole_record_digest_changes_for_each_field(self):
        original = {'alpha': 1, 'beta': {'nested': 'x'}, 'gamma': None}
        sealed = wire.seal(original)
        self.assertEqual(sealed['digest'], hashlib.sha256(b'{"alpha":1,"beta":{"nested":"x"},"gamma":null}').hexdigest())
        self.assertNotIn('digest', original)
        for changed in ({'alpha': 2, 'beta': {'nested': 'x'}, 'gamma': None},
                        {'alpha': 1, 'beta': {'nested': 'y'}, 'gamma': None},
                        {'alpha': 1, 'beta': {'nested': 'x'}, 'gamma': False}):
            self.assertNotEqual(wire.digest(changed), sealed['digest'])
        with self.assertRaises(wire.WireError):
            wire.seal(sealed)


class PartialFrameTests(unittest.TestCase):
    @staticmethod
    def packet(payload):
        return len(payload).to_bytes(4, 'big') + payload

    def reader(self, **kwargs):
        return wire.PartialFrame(deadline_ns=kwargs.pop('deadline_ns', 10 * wire.NS), **kwargs)

    def test_every_header_and_body_split(self):
        packet = self.packet(b'abcdef')
        for split in range(1, len(packet)):
            with self.subTest(split=split):
                reader = self.reader()
                self.assertEqual(reader.feed(packet[:split], 0), (None, split))
                self.assertEqual(reader.buffered_bytes, split)
                self.assertEqual(reader.feed(packet[split:], 1), (b'abcdef', len(packet) - split))
                self.assertTrue(reader.complete)
                self.assertEqual(reader.buffered_bytes, 0)

    def test_bytewise_trickle_does_not_extend_deadline(self):
        reader = self.reader()
        for byte, now in zip(self.packet(b'ab')[:4], (0, 500000000, 1000000000, 1500000000)):
            self.assertEqual(reader.feed(bytes([byte]), now), (None, 1))
        self.assertEqual(reader.expires_ns, 2 * wire.NS)
        self.assertEqual(reader.feed(b'a', 2 * wire.NS - 1), (None, 1))
        with self.assertRaises(wire.WireError) as caught:
            reader.feed(b'b', 2 * wire.NS)
        self.assertEqual(caught.exception.code, 'EXPIRED')
        self.assertTrue(reader.failed)
        self.assertEqual(reader.buffered_bytes, 0)

    def test_partial_header_expires_from_first_byte(self):
        reader = self.reader()
        reader.feed(b'\x00', wire.NS)
        reader.feed(b'\x00', 3 * wire.NS - 1)
        with self.assertRaises(wire.WireError) as caught:
            reader.tick(3 * wire.NS)
        self.assertEqual(caught.exception.code, 'EXPIRED')

    def test_completion_just_before_timeout(self):
        reader = self.reader()
        packet = self.packet(b'x')
        reader.feed(packet[:1], 0)
        self.assertEqual(reader.feed(packet[1:], 2 * wire.NS - 1), (b'x', 4))

    def test_absolute_deadline_clips_frame_budget(self):
        reader = self.reader(deadline_ns=wire.NS)
        reader.feed(b'\x00', wire.NS - 1)
        self.assertEqual(reader.expires_ns, wire.NS)
        with self.assertRaises(wire.WireError) as caught:
            reader.feed(b'\x00\x00\x01x', wire.NS)
        self.assertEqual(caught.exception.code, 'EXPIRED')

    def test_empty_input_does_not_start_or_refresh_timer(self):
        reader = self.reader()
        self.assertEqual(reader.feed(b'', wire.NS), (None, 0))
        self.assertIsNone(reader.first_byte_ns)
        reader.feed(b'\x00', 2 * wire.NS)
        reader.feed(b'', 3 * wire.NS)
        self.assertEqual(reader.expires_ns, 4 * wire.NS)

    def test_deadline_applies_before_any_byte(self):
        reader = self.reader(deadline_ns=1)
        with self.assertRaises(wire.WireError) as caught:
            reader.tick(1)
        self.assertEqual(caught.exception.code, 'EXPIRED')

    def test_zero_overmax_and_huge_length_before_body(self):
        for length in (0, 131073, (1 << 32) - 1):
            with self.subTest(length=length):
                reader = self.reader()
                with self.assertRaises(wire.WireError) as caught:
                    reader.feed(length.to_bytes(4, 'big') + b'not retained', 0)
                self.assertEqual(caught.exception.code, 'LIMIT')
                self.assertEqual(reader.buffered_bytes, 0)

    def test_one_and_maximum_payload(self):
        for size in (1, 131072):
            reader = self.reader()
            payload = b'x' * size
            self.assertEqual(reader.feed(self.packet(payload), 0), (payload, size + 4))
            self.assertEqual(reader.buffered_bytes, 0)

    def test_smaller_configured_cap(self):
        reader = self.reader(max_payload=2)
        self.assertEqual(reader.feed(self.packet(b'ab'), 0), (b'ab', 6))
        reader = self.reader(max_payload=2)
        with self.assertRaises(wire.WireError):
            reader.feed(self.packet(b'abc'), 0)

    def test_coalesced_frame_is_not_copied_or_consumed(self):
        reader = self.reader()
        first, second = self.packet(b'a'), self.packet(b'bc')
        payload, used = reader.feed(first + second, 0)
        self.assertEqual((payload, used), (b'a', len(first)))
        self.assertEqual(reader.buffered_bytes, 0)
        self.assertEqual((first + second)[used:], second)
        with self.assertRaises(wire.WireError) as caught:
            reader.feed(second, 1)
        self.assertEqual(caught.exception.code, 'STATE')

    def test_eof_is_truncation_for_empty_header_or_body(self):
        for partial in (b'', b'\x00', b'\x00\x00\x00\x02', b'\x00\x00\x00\x02a'):
            reader = self.reader()
            reader.feed(partial, 0)
            with self.assertRaises(wire.WireError) as caught:
                reader.eof(1)
            self.assertEqual(caught.exception.code, 'BAD_FRAME')
            self.assertTrue(reader.failed)

    def test_invalid_time_and_clock_rollback_poison(self):
        for now in (True, -1, 1.0, 1 << 63):
            reader = self.reader()
            with self.assertRaises(wire.WireError):
                reader.tick(now)
            self.assertTrue(reader.failed)
        reader = self.reader()
        reader.tick(5)
        with self.assertRaises(wire.WireError):
            reader.tick(4)
        self.assertTrue(reader.failed)

    def test_failure_cannot_be_reset_by_late_bytes(self):
        reader = self.reader()
        with self.assertRaises(wire.WireError):
            reader.feed(b'\x00\x00\x00\x00', 0)
        with self.assertRaises(wire.WireError) as caught:
            reader.feed(self.packet(b'x'), 1)
        self.assertEqual(caught.exception.code, 'STATE')

    def test_constructor_and_input_exact_types(self):
        for kwargs in ({'deadline_ns': True}, {'deadline_ns': -1},
                       {'max_payload': True}, {'max_payload': 0}, {'max_payload': 131073}):
            with self.assertRaises(wire.WireError):
                self.reader(**kwargs)
        for value in (bytearray(b'a'), 'a', None):
            reader = self.reader()
            with self.assertRaises(wire.WireError):
                reader.feed(value, 0)
            self.assertTrue(reader.failed)


if __name__ == '__main__':
    unittest.main()
