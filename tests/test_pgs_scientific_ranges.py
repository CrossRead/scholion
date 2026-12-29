"""Scientific selection, exact outcomes, and model-specific ranges."""
import unittest
from copy import deepcopy

from pgs_support import calibrated
from scholion import core, prs
from scholion.pgs_validation import annotate_model_comparisons, reviewed_model_range, supports_high_rank


class ScientificRanges(unittest.TestCase):
    def setUp(self):
        self.pin = prs._pinned_models()["colorectal carcinoma"]
        self.main = self.pin["scientific_review"]["main"]
        self.research = self.pin["scientific_review"]["research"]

    def row(self, pid, percentile, outcome=None):
        return calibrated({"term": "colorectal carcinoma", "pgs_id": pid,
                           "model_trait_id": outcome or self.pin["scientific_review"]["outcomes"].get(pid, "EFO_0005842"),
                           "percentile": percentile, "reliable": True})

    def combined(self, ranks, history=98):
        rows = [self.row(pid, rank) for pid, rank in zip(self.main, ranks)]
        result = dict(rows[0], models={"comparison_rows": rows + [self.row(self.research[0], history)]})
        return result

    def test_scientific_set_is_complete_and_explicit(self):
        pins = prs._pinned_models()
        self.assertEqual(93, len(pins))
        evidence = core._read_knowledge_raw("pgs_population_evidence.json")["models"]
        for term, pin in pins.items():
            with self.subTest(term=term):
                review = pin["scientific_review"]
                configured = {pin["pgs_id"], *(a["pgs_id"] for a in pin.get("alternatives", []))}
                main, research = set(review["main"]), set(review["research"])
                self.assertEqual(configured, main | research)
                self.assertFalse(main & research)
                self.assertEqual(main, set(review["outcomes"]))
                self.assertTrue(configured <= set(evidence))
                self.assertTrue(review["reviewed_on"])

    def test_research_high_rank_does_not_change_main_range(self):
        row = self.combined([56, 73, 78])
        annotate_model_comparisons(row, "EUR")
        result = row["model_range"]
        self.assertEqual((56, 78, 3, 3), (result["min"], result["max"], result["available"], result["planned"]))
        self.assertEqual("same_band", result["status"])
        self.assertFalse(supports_high_rank(row))
        self.assertEqual(98, next(m["percentile"] for m in result["models"] if m["pgs_id"] == self.research[0]))
        self.assertEqual("research", next(m["role"] for m in result["models"] if m["pgs_id"] == self.research[0]))
        self.assertIsInstance(next(m["reason"] for m in result["models"] if m["pgs_id"] == self.research[0]), str)

    def test_source_conflict_excludes_comparison_without_erasing_the_saved_rank(self):
        from unittest.mock import patch
        row = self.combined([56])
        pid = self.main[1]
        row['models']['pgs_ids'] = [*row['models'].get('pgs_ids', []), pid]
        with patch('scholion.pgs_validation.source_conflict',
                   side_effect=lambda model: 'reference_coverage_invalid' if model.get('pgs_id')==pid else None):
            annotate_model_comparisons(row, 'EUR')
        self.assertTrue(any(model['pgs_id']==pid for model in row['withdrawn_comparisons']))
        self.assertEqual('model', next(model['exclusion_kind'] for model in row['model_range']['models']
                                       if model['pgs_id']==pid))

    def test_unavailable_selected_models_explain_why_range_is_smaller(self):
        row = self.combined([56])
        insufficient = self.row(self.main[1], 73)
        insufficient["match_rate"] = .7
        row["models"]["refused_rows"] = [insufficient]
        annotate_model_comparisons(row, "EUR")
        result = row["model_range"]
        self.assertEqual((1, 3), (result["available"], result["planned"]))
        self.assertEqual({"model": 0, "reading": 1, "pending": 1}, result["excluded"])
        self.assertTrue(result["exclusion_label"])
        self.assertEqual("reading", next(m["exclusion_kind"] for m in result["models"] if m["pgs_id"] == self.main[1]))

    def test_patient_panel_has_only_verified_applicable_models(self):
        from scholion.pgs_validation import patient_panel
        row = self.combined([56, 89])
        annotate_model_comparisons(row, "EUR")
        result = patient_panel({"categories": [{"category": "Test", "traits": [
            row, {"term": "unavailable", "label": "Unavailable", "pgs_id": "PGS999999"}]}]})
        visible = result["categories"][0]["traits"][0]
        self.assertEqual(1, result["stats"]["total"])
        self.assertEqual(2, result["stats"]["calculated_models"])
        self.assertEqual(2, visible["model_range"]["available"])
        self.assertEqual(2, len(visible["model_range"]["models"]))
        self.assertTrue(all(m["percentile"] is not None and m["role"] == "main" for m in visible["model_range"]["models"]))
        self.assertFalse("exclusion_label" in visible["model_range"])
        self.assertEqual(3, row["model_range"]["planned"])

    def test_range_crossing_band_retains_each_rank_and_withholds_flag(self):
        row = self.combined([56, 73, 89])
        annotate_model_comparisons(row, "EUR")
        self.assertIsNone(row["percentile"])
        self.assertFalse(row["reliable"])
        result = row["model_range"]
        self.assertEqual((56, 89), (result["min"], result["max"]))
        self.assertEqual("different_bands", result["status"])
        self.assertFalse(supports_high_rank(row))

    def test_mismatched_sample_or_phenotype_does_not_enter_range(self):
        row = self.combined([56, 73, 78])
        row["models"]["comparison_rows"][1]["scoring_validation"]["input_sha256"] = "f" * 64
        row["models"]["comparison_rows"][2]["model_trait_id"] = "EFO_999999"
        result, agreement = reviewed_model_range(row, self.pin, "EUR")
        self.assertIsNone(agreement)
        self.assertEqual((56, 56, 1, 3, "single"), (result["min"], result["max"], result["available"], result["planned"], result["status"]))
        missing, _ = reviewed_model_range(row, self.pin, "AFR")
        self.assertEqual(0, missing["available"])

    def test_conflicting_duplicates_are_not_selected(self):
        row = self.combined([56, 73, 78])
        row["models"]["comparison_rows"].append(self.row(self.main[1], 90))
        result, _ = reviewed_model_range(row, deepcopy(self.pin), "EUR")
        self.assertEqual(2, result["available"])
        self.assertEqual((56, 78), (result["min"], result["max"]))

    def test_old_research_primary_stays_visible_without_screening_flag(self):
        row = self.row(self.research[0], 98, "EFO_0005842")
        annotate_model_comparisons(row, "EUR")
        self.assertFalse(row["reliable"])
        self.assertIsNone(row["percentile"])
        result = row["model_range"]
        self.assertEqual(0, result["available"])
        self.assertEqual(98, next(m["percentile"] for m in result["models"] if m["pgs_id"] == self.research[0]))

    def test_system_patient_and_clinician_share_the_same_range(self):
        from scholion.engine.system_panels import _project
        row = self.combined([56, 73, 78])
        annotate_model_comparisons(row, "EUR")
        genetics = {"polygenic": {"rows": [row], "high": []}}
        self.assertEqual(row["model_range"], _project(genetics, "patient")["polygenic"]["rows"][0]["model_range"])
        self.assertEqual(row["model_range"], _project(genetics, "clinician")["polygenic"]["rows"][0]["model_range"])

    def test_measurement_spread_uses_only_selected_models(self):
        from scholion.engine.prs_quality import annotate_measurement
        row = self.combined([56, 73, 78])
        annotate_model_comparisons(row, "EUR")
        annotate_measurement([row])
        self.assertEqual(22, row["stability"]["models_spread_pp"])
        self.assertEqual(3, row["stability"]["models_scored"])
        partial = self.combined([56, 73, 78])
        partial["models"]["comparison_rows"] = []
        annotate_model_comparisons(partial, "EUR")
        annotate_measurement([partial])
        self.assertIsNone(partial["stability"]["models_spread_pp"])
        self.assertEqual(1, partial["stability"]["models_scored"])

    def test_missing_model_has_specific_reason_and_zero_range_is_displayable(self):
        from scholion.pgs_validation import displayed_rank
        row = self.row(self.research[0], 98, "EFO_0005842")
        row["alternative_attempts"] = {pid: ["model_unavailable"] for pid in self.main}
        annotate_model_comparisons(row, "EUR")
        result = row["model_range"]
        self.assertEqual(result["label"], displayed_rank(row))
        self.assertTrue(all(model["reason"] for model in result["models"] if model["role"] == "main"))

    def test_legacy_primary_can_stand_alone_when_other_model_is_unusable(self):
        row = self.row(self.main[0], 56)
        row.pop("model_trait_id")
        candidate = self.row(self.main[1], 73)
        candidate["scoring_validation"]["input_sha256"] = "f" * 64
        row["models"] = {"comparison_rows": [candidate]}
        result, agreement = reviewed_model_range(row, self.pin, "EUR")
        self.assertEqual(1, result["available"])
        self.assertIsNone(agreement)

    def test_selected_high_range_supports_screening(self):
        row = self.combined([83, 87, 91])
        annotate_model_comparisons(row, "EUR")
        self.assertTrue(supports_high_rank(row))
        self.assertFalse(supports_high_rank(row, 90))

    def test_proportional_weight_family_counts_once_but_preserves_both_ids(self):
        term = "peripheral arterial disease"
        pin = prs._pinned_models()[term]
        first, second = pin["scientific_review"]["main"]
        outcome = pin["scientific_review"]["outcomes"][first]
        a, b = [dict(self.row(pid, 51, outcome), term=term) for pid in (first, second)]
        row = dict(a, models={"comparison_rows": [a, b]})
        result, agreement = reviewed_model_range(row, pin, "EUR")
        self.assertEqual((1, 1, 51, 51), (result["planned"], result["available"], result["min"], result["max"]))
        self.assertIsNone(agreement)
        self.assertEqual({first, second}, {m["pgs_id"] for m in result["models"]})
        self.assertEqual(51, result["models"][1]["percentile"])
        self.assertEqual("research", result["models"][1]["role"])
        row["models"]["comparison_rows"][1] = dict(b, percentile=70)
        from unittest.mock import patch
        with patch("scholion.pgs_validation.validate", return_value={"reliable": True}):
            conflict, _ = reviewed_model_range(row, pin, "EUR")
        self.assertEqual(0, conflict["available"])

    def test_population_specific_science_preserves_east_asian_eligibility(self):
        from scholion.pgs_validation import scientific_selection
        pin = prs._pinned_models()["automated diastolic blood pressure"]
        self.assertIn("PGS002362", scientific_selection(pin, "EUR")[1])
        self.assertNotIn("PGS002362", prs.alternative_models(pin, "EUR", replacements_only=True))
        self.assertIn("PGS002362", prs.alternative_models(pin, "EAS", replacements_only=True))

    def test_sex_specific_waist_models_are_not_combined(self):
        pin = prs._pinned_models()["waist circumference"]
        male, other = pin["scientific_review"]["main"]
        outcomes = pin["scientific_review"]["outcomes"]
        row = self.row(male, 70, outcomes[male])
        row["term"] = "waist circumference"
        alternate = self.row(other, 90, outcomes[other])
        row["models"] = {"comparison_rows": [alternate, None]}
        result, agreement = reviewed_model_range(row, pin, "EUR")
        self.assertEqual((1, 1, 70, 70), (result["available"], result["planned"], result["min"], result["max"]))
        self.assertIsNone(agreement)
