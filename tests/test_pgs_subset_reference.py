"""A fixed public research subset must never masquerade as a full PGS scale."""
import base64
import hashlib
import unittest
import zlib
from unittest.mock import patch

from scholion import pgs_subset_reference as subset


class FixedSubsetReference(unittest.TestCase):
    def setUp(self):
        bitmap = b"\xff\x03"
        self.descriptor = {"method": subset.METHOD, "source_sha256": "a" * 64,
                           "manifest_sha256": "b" * 64, "model_rows": 10, "subset_rows": 10,
                           "row_bitmap_zlib": base64.b64encode(zlib.compress(bitmap)).decode(),
                           "row_bitmap_sha256": hashlib.sha256(bitmap).hexdigest(),
                           "mean": 10.0, "std": 2.0, "samples": 489, "weight_coverage": 1.0,
                           "source": "synthetic public reference"}
        self.manifest = {"sha256": "b" * 64, "scoring_source_sha256": "a" * 64}

    def test_reference_and_bitmap_identity(self):
        accumulator = subset.FixedSubset(self.descriptor, self.manifest)
        self.assertFalse(accumulator.includes(-1))
        self.assertTrue(all(accumulator.includes(i) for i in range(10)))
        self.assertFalse(accumulator.includes(10))
        for key, value in (("method", "unknown"), ("row_bitmap_sha256", "0" * 64),
                           ("source_sha256", "0" * 64), ("subset_rows", 9)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                subset.FixedSubset(dict(self.descriptor, **{key: value}), self.manifest)
        with self.assertRaises(ValueError):
            accumulator.receipt(10)

    def test_missing_calls_bound_the_subset_and_keep_it_research_only(self):
        accumulator = subset.FixedSubset(self.descriptor, self.manifest)
        for _ in range(9):
            accumulator.observe(1.0, 1, True)
        accumulator.observe(-1.0, None, False)
        proof = accumulator.receipt(10)
        self.assertEqual([7.0, 9.0], proof["bounds"])
        row = {"pgs_id": "PGS999999", "scoring_validation": {"genome_build": "GRCh38", "input_sha256": "c" * 64,
               "model_sha256": "a" * 64, "variants_total": 10, "fixed_subset_reference": proof}}
        with patch("scholion.pgs_reference_revision.model", return_value={"fixed_subset_reference": self.descriptor}):
            result = subset.displayed(row, "EUR")
            self.assertEqual("bounded", result["status"])
            self.assertLess(result["percentile_bounds"][0], result["percentile_bounds"][1])
            self.assertNotIn("reliable", result)
            self.assertIsNone(subset.displayed(row, "EAS"))
            row["scoring_validation"].pop("input_sha256")
            self.assertIsNone(subset.displayed(row, "EUR"))
            row["scoring_validation"]["input_sha256"] = "c" * 64
            proof["called"] = 8
            self.assertEqual("insufficient", subset.displayed(row, "EUR")["status"])
            proof["manifest_sha256"] = "0" * 64
            self.assertIsNone(subset.displayed(row, "EUR"))
