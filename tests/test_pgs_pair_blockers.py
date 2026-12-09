"""Model-specific refusals must survive storage and remain local to the same input."""
from __future__ import annotations

import unittest

import support  # noqa: F401
from pgs_support import calibrated
from scholion import i18n, pgs_compare, prs
from scholion.pgs_results import build_row
from scholion.pgs_validation import annotate_model_comparisons, validate


class PairBlockers(unittest.TestCase):
    def test_pair_and_main_card_give_the_same_explanation_in_both_languages(self):
        primary = calibrated({"pgs_id": "PGS999999", "percentile": 55})
        other = calibrated({"pgs_id": "PGS999998", "percentile": 60})
        other.update(variants_matched=9, variants_total=10, weight_mass_coverage=0.61)
        models = prs._models_summary({"rows": [primary, other]}, 2)
        card, _ = build_row({"status": "ok", "chosen": primary, "models": models}, "2026-01-01")
        original = i18n.lang()
        self.addCleanup(i18n.set_lang, original)
        for language in ("ru", "en"):
            i18n.set_lang(language)
            item = pgs_compare._summary(validate(other), "EUR")
            annotate_model_comparisons(card, "EUR")
            self.assertEqual(item["message"], card["comparison_blockers"][0]["note"])
            self.assertIn("61.00%", item["message"])
            self.assertIn("90%", item["message"])
            self.assertIsNone(item["percentile"])
            self.assertEqual(card["percentile"], 55)
        card.pop("comparison_blockers")
        other_witness = card["models"]["refused_rows"][0]["scoring_validation"]
        other_witness["input_sha256"] = "9" * 64
        annotate_model_comparisons(card, "EUR")
        self.assertNotIn("comparison_blockers", card)

    def test_population_coverage_is_bound_to_matching_model_and_scale(self):
        from unittest.mock import patch
        from scholion import core
        from scholion.pgs_validation import reference_coverage_issue, reference_snapshot, refusal_note
        row = calibrated({"pgs_id": "PGS999998", "percentile": 60})
        row["reference_panel"] = "1000g"
        row["reference_validation"]["snapshot_sha256"] = reference_snapshot(row)
        review = {"reference_coverage_review": {"source": "https://example.org/quality", "models": {
            row["pgs_id"]: {"total": 25, "matched": 22, "scales": {"EUR": reference_snapshot(row)}}}}}
        with patch.object(core, "_read_knowledge", return_value=review):
            checked = validate(row, expected_ancestry="EUR")
            self.assertIn("reference_coverage_invalid", checked["calibration"]["reasons"])
            self.assertFalse(checked["reliable"])
            self.assertIsNone(checked["percentile"])
            self.assertIn("22", refusal_note(checked))
            for changes in ({"pgs_id": "PGS999997"}, {"reference_panel_ancestry": "AFR"}, {"reference_mean": 1.234}):
                self.assertIsNone(reference_coverage_issue(dict(row, **changes)))
