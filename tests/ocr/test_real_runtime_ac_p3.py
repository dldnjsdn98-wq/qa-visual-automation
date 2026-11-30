"""Real PaddleOCR + RapidFuzz acceptance verification for Phase 3 (AC-P3-01..03).

Runs against the local cached Windows PaddleOCR runtime and official models when
both ``QA_OCR_MODEL_ROOT`` and the native runtime packages (``paddleocr``,
``rapidfuzz``, ``cv2``) are available in the active interpreter. Skips cleanly
otherwise so non-runtime ``.venv`` pytest runs stay green.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import unicodedata
import unittest
from pathlib import Path
from typing import Any

from worker.ocr import load_profile_document, ocr_execute
from worker.ocr.schemas import validate_schema_instance
from worker.verification import (
    MATCHING_VERSION,
    NORMALIZATION_VERSION,
    normalize_v1,
    verify_execute,
)


ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = ROOT / "tests" / "ocr" / "fixtures" / "runtime" / "fixture-manifest.json"
UNIFIED_PROFILE_ID = "paddleocr-unified-medium-windows-amd64-cpython312-v1"
KOREAN_PROFILE_ID = "paddleocr-korean-medium-windows-amd64-cpython312-v1"


def _runtime_skip_reason() -> str | None:
    model_root = os.environ.get("QA_OCR_MODEL_ROOT")
    if not model_root or not Path(model_root).is_dir():
        return "QA_OCR_MODEL_ROOT is not set to an existing model directory"
    for module_name in ("paddleocr", "paddle", "cv2", "rapidfuzz", "rfc8785"):
        try:
            __import__(module_name)
        except ImportError:
            return f"real OCR runtime package '{module_name}' is not installed"
    return None


def _make_config(
    pass_threshold: int | float = 95,
    review_threshold: int | float = 85,
) -> dict[str, object]:
    tag = f"ac-p3-cfg-{pass_threshold}-{review_threshold}".encode("utf-8")
    return {
        "configuration_sha256": hashlib.sha256(tag).hexdigest(),
        "pass_threshold": pass_threshold,
        "review_threshold": review_threshold,
        "normalization_version": NORMALIZATION_VERSION,
        "matching_version": MATCHING_VERSION,
    }


def _make_snapshot(
    tag: str,
    entries: list[tuple[str | None, str]],
) -> dict[str, object]:
    return {
        "snapshot_version": 1,
        "sha256": hashlib.sha256(tag.encode("utf-8")).hexdigest(),
        "items": [
            {
                "position": idx,
                "string_key_id": f"{tag}-key-{idx}",
                "string_id": f"{tag}-str-{idx}",
                "entry_id": None if status == "missing" else f"{tag}-entry-{idx}",
                "expected_text": expected_text,
                "translation_status": status,
            }
            for idx, (expected_text, status) in enumerate(entries)
        ],
    }


def _synthetic_region(index: int, text: str) -> dict[str, object]:
    return {
        "region_index": index,
        "text": text,
        "confidence": 0.99,
        "confidence_semantics": "recognition",
        "detection_confidence": None,
        "detection_confidence_unavailable_reason": "NOT_EXPOSED_BY_PROFILE",
        "polygon": [[0, 0], [100, 0], [100, 20], [0, 20]],
        "bbox": {"x": 0, "y": 0, "width": 100, "height": 20},
        "clipped": False,
        "engine_region_index": index,
    }


_SKIP_REASON = _runtime_skip_reason()


@unittest.skipIf(_SKIP_REASON is not None, _SKIP_REASON or "")
class RealRuntimePhase3AcceptanceTests(unittest.TestCase):
    fixtures: list[dict[str, Any]]
    ocr_outputs: dict[str, dict[str, Any]]
    profiles: dict[str, Any]

    @classmethod
    def setUpClass(cls) -> None:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.fixtures = list(manifest["fixtures"])
        unified = load_profile_document(UNIFIED_PROFILE_ID)
        korean = load_profile_document(KOREAN_PROFILE_ID)
        cls.profiles = {
            "en": unified,
            "ko": korean,
            "ja": unified,
            "zh-Hans": unified,
            "zh-Hant": unified,
        }
        cls.ocr_outputs = {}
        for fixture in cls.fixtures:
            locale = fixture["locale"]
            raw = (ROOT / fixture["relative_path"]).read_bytes()
            facts = {
                "source_sha256": hashlib.sha256(raw).hexdigest(),
                "size": len(raw),
                "width": fixture["width"],
                "height": fixture["height"],
                "mime_type": "image/png",
                "locale_code": locale,
                "ocr_language": locale,
            }
            cls.ocr_outputs[locale] = ocr_execute(raw, facts, cls.profiles[locale].manifest)

    def test_ac_p3_01_five_locales_geometry_confidence_schema_and_determinism(self) -> None:
        self.assertEqual(len(self.fixtures), 5)
        for fixture in self.fixtures:
            locale = fixture["locale"]
            width = fixture["width"]
            height = fixture["height"]
            output = self.ocr_outputs[locale]

            # Schema conformance
            validate_schema_instance("ocr-adapter-output", output, stage="OCR")
            regions = output["regions"]
            self.assertGreaterEqual(len(regions), 1, f"{locale}: expected >=1 region")

            # Verify text, confidence, bbox, and polygon bounds for every region
            for idx, region in enumerate(regions):
                self.assertEqual(region["region_index"], idx)
                self.assertIsInstance(region["text"], str)
                self.assertTrue(region["text"].strip(), f"{locale}: empty OCR text")
                conf = region["confidence"]
                self.assertIsInstance(conf, (int, float))
                self.assertGreaterEqual(conf, 0.0)
                self.assertLessEqual(conf, 1.0)
                self.assertEqual(region["confidence_semantics"], "recognition")

                bbox = region["bbox"]
                self.assertGreaterEqual(bbox["x"], 0)
                self.assertGreaterEqual(bbox["y"], 0)
                self.assertGreater(bbox["width"], 0)
                self.assertGreater(bbox["height"], 0)
                self.assertLessEqual(bbox["x"] + bbox["width"], width)
                self.assertLessEqual(bbox["y"] + bbox["height"], height)

                polygon = region["polygon"]
                self.assertGreaterEqual(len(polygon), 3)
                xs = [pt[0] for pt in polygon]
                ys = [pt[1] for pt in polygon]
                for x, y in polygon:
                    self.assertGreaterEqual(x, 0)
                    self.assertLessEqual(x, width)
                    self.assertGreaterEqual(y, 0)
                    self.assertLessEqual(y, height)
                # Polygon must enclose positive area and align within bbox envelope
                self.assertGreater(max(xs) - min(xs), 0)
                self.assertGreater(max(ys) - min(ys), 0)
                self.assertGreaterEqual(min(xs), bbox["x"])
                self.assertGreaterEqual(min(ys), bbox["y"])
                self.assertLessEqual(max(xs), bbox["x"] + bbox["width"])
                self.assertLessEqual(max(ys), bbox["y"] + bbox["height"])

            # Expected fixture text observed cleanly
            observed_texts = [r["text"] for r in regions]
            self.assertIn(fixture["expected_text"], observed_texts)

            # Determinism: second real run matches pixel_sha256, regions, raw_output_sha256
            raw = (ROOT / fixture["relative_path"]).read_bytes()
            facts = {
                "source_sha256": hashlib.sha256(raw).hexdigest(),
                "size": len(raw),
                "width": width,
                "height": height,
                "mime_type": "image/png",
                "locale_code": locale,
                "ocr_language": locale,
            }
            repeat = ocr_execute(raw, facts, self.profiles[locale].manifest)
            self.assertEqual(output["pixel_sha256"], repeat["pixel_sha256"], locale)
            self.assertEqual(output["regions"], repeat["regions"], locale)
            self.assertEqual(
                output["raw_audit"]["raw_output_sha256"],
                repeat["raw_audit"]["raw_output_sha256"],
                locale,
            )

    def test_ac_p3_02_exact_normalized_and_fuzzy_per_locale(self) -> None:
        import rapidfuzz

        self.assertEqual(rapidfuzz.__version__, "3.14.6")
        config = _make_config(95, 85)

        normalized_inputs = {
            # Whitespace/CRLF/NBSP/ideographic space + NFD Hangul/combining marks
            "en": "  HELLO\u00a0\tSETTINGS\r\n  123  ",
            "ko": unicodedata.normalize("NFD", "안녕하세요") + "\u3000설정\r\n123 ",
            "ja": "\u3000こんにちは設定123\r\n",
            "zh-Hans": "\u3000你好  \t设置\u00a0123\n",
            "zh-Hant": "  你好\u3000設定\r\n 123\t",
        }
        fuzzy_inputs = {
            # 1-char perturbations (typo, case, punctuation) -> REVIEW (85 <= score < 95)
            "en": [
                ("HELLO SETTINGS 124", 17, 18),      # typo
                ("HElLO SETTINGS 123", 17, 18),      # case sensitivity under norm-v1
                ("HELLO SETTINGS 123!", 18, 19),     # punctuation sensitivity under norm-v1
            ],
            "ko": [
                ("안녕하세요 설정 124", 11, 12),
                ("안녕하세요 설정 123!", 12, 13),
            ],
            "ja": [
                ("こんにちは設定124", 9, 10),
                ("こんにちは設定123。", 10, 11),
            ],
            "zh-Hans": [
                ("你好 设置 124", 8, 9),
                ("你好 设置 123。", 9, 10),
            ],
            "zh-Hant": [
                ("你好 設定 124", 8, 9),
                ("你好 設定 123。", 9, 10),
            ],
        }

        for fixture in self.fixtures:
            locale = fixture["locale"]
            regions = self.ocr_outputs[locale]["regions"]

            # 1) EXACT
            exact_res = verify_execute(
                _make_snapshot(f"exact-{locale}", [(fixture["expected_text"], "present")]),
                regions,
                config,
            )
            validate_schema_instance("verification-adapter-output", exact_res, stage="VERIFY")
            self.assertEqual(exact_res["summary"]["verification_status"], "PASS", locale)
            self.assertEqual(exact_res["items"][0]["match_method"], "EXACT", locale)
            self.assertEqual(exact_res["items"][0]["match_score"], 100.0, locale)

            # 2) NORMALIZED (raw differs, normalized matches -> NORMALIZED / PASS)
            norm_text = normalized_inputs[locale]
            self.assertNotEqual(norm_text, fixture["expected_text"], locale)
            norm_res = verify_execute(
                _make_snapshot(f"norm-{locale}", [(norm_text, "present")]),
                regions,
                config,
            )
            validate_schema_instance("verification-adapter-output", norm_res, stage="VERIFY")
            self.assertEqual(norm_res["summary"]["verification_status"], "PASS", locale)
            self.assertEqual(norm_res["items"][0]["match_method"], "NORMALIZED", locale)
            self.assertEqual(norm_res["items"][0]["match_score"], 100.0, locale)

            # 3) FUZZY variants (typo / case / punctuation)
            for idx, (candidate, exp_num, exp_den) in enumerate(fuzzy_inputs[locale]):
                fuzzy_res = verify_execute(
                    _make_snapshot(f"fuzzy-{locale}-{idx}", [(candidate, "present")]),
                    regions,
                    config,
                )
                validate_schema_instance("verification-adapter-output", fuzzy_res, stage="VERIFY")
                item = fuzzy_res["items"][0]
                self.assertEqual(item["match_method"], "FUZZY", (locale, candidate))
                self.assertEqual(item["verification_status"], "REVIEW", (locale, candidate))
                self.assertEqual(item["score_numerator"], 100 * exp_num, (locale, candidate))
                self.assertEqual(item["score_denominator"], exp_den, (locale, candidate))

        # Additional NFC/NFD check covering Latin accent + Japanese dakuten (か + combining ゛ == が)
        self.assertEqual(normalize_v1("e\u0301 か\u3099"), "é が")
        nfd_res = verify_execute(
            _make_snapshot("nfd-extra", [("e\u0301 か\u3099", "present")]),
            [_synthetic_region(0, "é が")],
            config,
        )
        validate_schema_instance("verification-adapter-output", nfd_res, stage="VERIFY")
        self.assertEqual(nfd_res["items"][0]["match_method"], "NORMALIZED")
        self.assertEqual(nfd_res["items"][0]["verification_status"], "PASS")

    def test_ac_p3_03_rapidfuzz_threshold_boundaries_custom_and_unverified(self) -> None:
        import rapidfuzz

        self.assertEqual(rapidfuzz.__version__, "3.14.6")
        default_cfg = _make_config(95, 85)

        # 1) Exact rational boundary tests with real RapidFuzz (95.0, >95, 94.xx, 85.0, 84.xx, NO_MATCH, UNVERIFIED)
        boundary_pairs = [
            # Exact 95.00% (19/20) -> PASS
            ("A" * 20, "A" * 19 + "X", "PASS", "FUZZY", 1900, 20),
            # >95.00% (20/21 = 95.238095%) -> PASS
            ("B" * 21, "B" * 20 + "X", "PASS", "FUZZY", 2000, 21),
            # 94.xx% (18/19 = 94.736842%) -> REVIEW
            ("C" * 19, "C" * 18 + "X", "REVIEW", "FUZZY", 1800, 19),
            # Exact 85.00% (17/20) -> REVIEW
            ("D" * 20, "D" * 17 + "XYZ", "REVIEW", "FUZZY", 1700, 20),
            # 84.xx% (16/19 = 84.210526% < 85.0) -> FAIL / NO_MATCH
            ("E" * 19, "E" * 16 + "XYZ", "FAIL", "NONE", 0, 1),
            # Completely unrelated -> FAIL / NO_MATCH
            ("ZZZZZZZZZZZZZZZZZZZZ", "WWWWWWWWWWWWWWWWWWWW", "FAIL", "NONE", 0, 1),
        ]
        for idx, (exp_text, obs_text, exp_status, exp_method, exp_num, exp_den) in enumerate(
            boundary_pairs
        ):
            res = verify_execute(
                _make_snapshot(f"boundary-{idx}", [(exp_text, "present")]),
                [_synthetic_region(0, obs_text)],
                default_cfg,
            )
            validate_schema_instance("verification-adapter-output", res, stage="VERIFY")
            item = res["items"][0]
            self.assertEqual(item["verification_status"], exp_status, (idx, item))
            self.assertEqual(item["match_method"], exp_method, (idx, item))
            self.assertEqual(item["score_numerator"], exp_num, (idx, item))
            self.assertEqual(item["score_denominator"], exp_den, (idx, item))

        # 2) Real OCR `en` ('HELLO SETTINGS 123', len=18) for 84.xx FAIL + NO_MATCH + UNVERIFIED + custom thresholds
        en_regions = self.ocr_outputs["en"]["regions"]

        # 84.210526% (16/19) against real OCR 'HELLO SETTINGS 123' -> FAIL / NO_MATCH
        fail_84 = verify_execute(
            _make_snapshot("en-84", [("HELLO SETTINGS 999!", "present")]),
            en_regions,
            default_cfg,
        )
        validate_schema_instance("verification-adapter-output", fail_84, stage="VERIFY")
        self.assertEqual(fail_84["items"][0]["verification_status"], "FAIL")
        self.assertEqual(fail_84["items"][0]["match_method"], "NONE")
        self.assertEqual(fail_84["items"][0]["reason"], "NO_MATCH")

        # Mixed with UNVERIFIED (MISSING_TRANSLATION) on real OCR regions
        mix_unverified = verify_execute(
            _make_snapshot(
                "en-unverified-mix",
                [
                    ("HELLO SETTINGS 123", "present"),
                    (None, "missing"),
                ],
            ),
            en_regions,
            default_cfg,
        )
        validate_schema_instance("verification-adapter-output", mix_unverified, stage="VERIFY")
        self.assertEqual(mix_unverified["items"][0]["verification_status"], "PASS")
        self.assertEqual(mix_unverified["items"][1]["verification_status"], "UNVERIFIED")
        self.assertEqual(mix_unverified["items"][1]["reason"], "MISSING_TRANSLATION")
        self.assertIsNone(mix_unverified["items"][1]["match_method"])
        self.assertIsNone(mix_unverified["items"][1]["match_score"])
        self.assertEqual(mix_unverified["summary"]["verification_status"], "UNVERIFIED")
        self.assertEqual(mix_unverified["summary"]["evaluation_reason"], "PARTIAL_UNVERIFIED")
        self.assertTrue(mix_unverified["summary"]["incomplete"])
        self.assertEqual(mix_unverified["summary"]["pass_count"], 1)
        self.assertEqual(mix_unverified["summary"]["unverified_count"], 1)

        # Custom thresholds on real OCR 'HELLO SETTINGS 123' vs 'HELLO SETTINGS 124' (17/18 = 94.444444%)
        snap_94 = _make_snapshot("en-custom-94", [("HELLO SETTINGS 124", "present")])
        # Custom 90/70 -> PASS
        custom_pass = verify_execute(snap_94, en_regions, _make_config(90, 70))
        validate_schema_instance("verification-adapter-output", custom_pass, stage="VERIFY")
        self.assertEqual(custom_pass["items"][0]["verification_status"], "PASS")
        self.assertEqual(custom_pass["summary"]["pass_threshold"], 90.0)
        self.assertEqual(custom_pass["summary"]["review_threshold"], 70.0)

        # Custom 98/95 -> FAIL (94.44% < 95)
        custom_fail = verify_execute(snap_94, en_regions, _make_config(98, 95))
        validate_schema_instance("verification-adapter-output", custom_fail, stage="VERIFY")
        self.assertEqual(custom_fail["items"][0]["verification_status"], "FAIL")
        self.assertEqual(custom_fail["items"][0]["reason"], "NO_MATCH")

        # Decimal custom thresholds: 94.45 / 80.25 -> REVIEW (17/18 = 94.444444% < 94.45)
        custom_dec_review = verify_execute(snap_94, en_regions, _make_config(94.45, 80.25))
        validate_schema_instance("verification-adapter-output", custom_dec_review, stage="VERIFY")
        self.assertEqual(custom_dec_review["items"][0]["verification_status"], "REVIEW")

        # Decimal custom thresholds: 94.44 / 80.25 -> PASS (17/18 = 94.444444% >= 94.44)
        custom_dec_pass = verify_execute(snap_94, en_regions, _make_config(94.44, 80.25))
        validate_schema_instance("verification-adapter-output", custom_dec_pass, stage="VERIFY")
        self.assertEqual(custom_dec_pass["items"][0]["verification_status"], "PASS")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    unittest.main()
