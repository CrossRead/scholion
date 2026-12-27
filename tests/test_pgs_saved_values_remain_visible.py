"""Stored PGS remain visible without reinstating withdrawn clinical conclusions."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import support
from pgs_support import calibrated
from scholion import core, engine, format as fmt, i18n
from scholion.engine import genomics, system_panels
from scholion.format_system import _system_polygenic
from scholion.pgs_validation import retain_saved_value, validate


class SavedValues(unittest.TestCase):
    def test_legacy_numbers_survive_reading_on_all_shared_surfaces(self):
        rows = [{"term": "coronary artery disease", "label": "CAD", "pgs_id": "PGS000001",
                 "percentile": 99.86, "reliable": True},
                {"term": "lipoprotein(a) measurement", "label": "Lp(a)", "pgs_id": genomics._LPA_PGS,
                 "percentile": 91.2, "reliable": True}]
        with tempfile.TemporaryDirectory() as temp:
            profile = Path(temp)
            original = json.dumps({"traits": rows}).encode()
            target = profile / "prs_results.json"
            target.write_bytes(original)
            restore = support.pin_profile(profile)
            try:
                for lang in ("en", "ru"):
                    with mock.patch.object(i18n._state, "current", lang, create=True):
                        core.reset_cache()
                        findings = engine.prs_findings()
                        self.assertEqual([], findings["high"])
                        self.assertEqual(0, findings["stats"]["reliable"])
                        stored = [r for c in findings["categories"] for r in c["traits"]]
                        self.assertEqual([99.86, 91.2], [r["saved_result"]["value"] for r in stored])
                        text = fmt.prs_report(findings)
                        for row in stored:
                            self.assertIn(row["saved_result"]["label"], text)
                            self.assertIn(row["saved_result"]["note"], text)
                        with mock.patch.object(system_panels, "prs_system_map", return_value={"systems": {"test": {"traits": [rows[0]["term"]]}}}):
                            poly = system_panels._polygenic_block("test", findings)
                        self.assertEqual([], poly["high"])
                        for register in ("patient", "clinician"):
                            display = "\n".join(_system_polygenic(poly, register))
                            self.assertIn(stored[0]["saved_result"]["label"], display)
                            self.assertIn(stored[0]["saved_result"]["note"], display)
                        estimate = engine.lipid_genetics()["lpa"]["estimate"]
                        self.assertEqual(91.2, estimate["saved_result"]["value"])
                        self.assertIn(estimate["saved_result"]["note"], fmt.lipid_genetics_report(engine.lipid_genetics()))
                        self.assertEqual(original, target.read_bytes())
            finally:
                restore()
                core.reset_cache()

    def test_opposing_checked_tails_have_no_trait_percentile_on_any_surface(self):
        from scholion import prs
        low, high = [calibrated({"pgs_id": f"PGS99900{i}", "percentile": rank,
                                 "model_trait_id": "EFO_1"})
                     for i, rank in enumerate((20, 80), 1)]
        row = dict(high, term="coronary artery disease", label="CAD",
                   models=prs._models_summary({"rows": [high, low]}, 2))
        source = {"_meta": {"superpopulation": "EUR"}, "traits": [row]}
        with mock.patch.object(core, "prs_results", return_value=source), \
                mock.patch("scholion.prs_recompute.recalculation_status", return_value={"required": False}):
            findings = engine.prs_findings()
        actual = findings["categories"][0]["traits"][0]
        self.assertEqual("opposite_tails", actual["model_agreement"]["status"])
        self.assertIsNone(actual["percentile"])
        self.assertFalse(actual["reliable"])
        self.assertFalse(findings["high"])
        self.assertNotIn("saved_result", actual)
        self.assertIn("P80", fmt.prs_report(findings))
        self.assertEqual([20, 80], [m["percentile"] for m in actual["model_agreement"]["models"]])
        with mock.patch.object(system_panels, "prs_system_map",
                               return_value={"systems": {"test": {"traits": [row["term"]]}}}):
            system = system_panels._polygenic_block("test", findings)
        self.assertFalse(system["high"])
        self.assertEqual(actual["model_agreement"], system["rows"][0]["model_agreement"])
        self.assertEqual(80, row["percentile"])

    def test_aneurysm_patient_note_follows_verified_scores_in_each_profile(self):
        from scholion import prs
        original_lang = i18n.lang()
        self.addCleanup(i18n.set_lang, original_lang)
        for lang, two_high, general in (("ru", "Две модели", "Одни модели"),
                                         ("en", "Two models", "The models")):
            i18n.set_lang(lang)
            for ranks, expected in (((20, 80, 90), two_high), ((5, 10, 95), general),
                                    ((40, 45, 50), None)):
                with self.subTest(lang=lang, ranks=ranks):
                    rows = [calibrated({"pgs_id": f"PGS99900{i}", "percentile": rank,
                                        "model_trait_id": "EFO_1"})
                            for i, rank in enumerate(ranks, 1)]
                    row = dict(rows[0], term="abdominal aortic aneurysm", label="AAA",
                               models=prs._models_summary({"rows": rows}, 3))
                    source = {"_meta": {"superpopulation": "EUR"}, "traits": [row]}
                    with mock.patch.object(core, "prs_results", return_value=source), mock.patch(
                            "scholion.prs_recompute.recalculation_status", return_value={"required": False}):
                        findings = engine.prs_findings()
                    actual = findings["categories"][0]["traits"][0]
                    note = actual["model_agreement"].get("patient_note")
                    if expected:
                        self.assertIn(expected, note)
                        self.assertIn("EUR", note)
                        self.assertIn(note, fmt.prs_report(findings))
                        self.assertIsNone(actual["percentile"])
                        self.assertFalse(findings["high"])
                    else:
                        self.assertIsNone(note)

    def test_same_side_thresholds_and_distinct_outcomes_are_separate(self):
        from scholion import prs
        from scholion.pgs_validation import annotate_model_comparisons, model_agreement
        base = calibrated({"pgs_id": "PGS999001", "percentile": 75, "model_trait_id": "EFO_1"})
        alt = calibrated({"pgs_id": "PGS999002", "percentile": 84, "model_trait_id": "EFO_1"})
        def compare(model):
            row = dict(base, models=prs._models_summary({"rows": [base, model]}, 2))
            return model_agreement(row, "EUR")["status"]
        self.assertEqual("different_bands", compare(alt))
        shared = dict(base, models=prs._models_summary({"rows": [base, alt]}, 2))
        annotate_model_comparisons(shared, "EUR")
        self.assertIsNone(shared["percentile"])
        self.assertFalse(shared["reliable"])
        self.assertEqual("distinct_outcomes", compare(dict(alt, model_trait_id="EFO_2")))

    def test_scientific_scope_and_withdrawals_survive_language_and_interface_changes(self):
        from scholion import prs
        from scholion.pgs_validation import model_agreement, agreement_note, supports_high_rank
        def row(pid, rank):
            return calibrated({"pgs_id": pid, "percentile": rank, "model_trait_id": "EFO_1"})
        def agreement(first, second):
            return model_agreement(dict(first, models=prs._models_summary({"rows": [first, second]}, 2)), "EUR")
        for lang in ("en", "ru"):
            with mock.patch.object(i18n._state, "current", lang, create=True):
                left, right = row("PGS000128", 85), row("PGS002171", 95)
                a = agreement(left, right)
                self.assertEqual("distinct_outcomes", a["status"])
                self.assertIn("HbA1c", agreement_note(a))
                self.assertTrue(a["withheld_label"])
                self.assertFalse(supports_high_rank(dict(left, reliable=True, model_agreement=a)))
                high, central = row("PGS999001", 88), row("PGS999002", 79)
                self.assertFalse(supports_high_rank(dict(high, reliable=True, model_agreement=agreement(high, central))))
                stale = row("PGS003376", 85)
                self.assertIn("alcohol_effect_direction_conflict", validate(stale)["calibration"]["reasons"])

    def test_checked_product_refusal_can_replace_an_obsolete_personal_rank(self):
        from scholion.pgs_results import merge
        row = calibrated({"pgs_id": "PGS000159", "percentile": 40,
                          "variants_matched": 9, "variants_total": 9})
        row["scoring_validation"].update(variants_total=9, variants_matched=9)
        held = validate(row)
        raw = {"ok": True, "traits": [{"term": "trait", "status": "ok", "chosen": held}]}
        pin = {"trait": {"pgs_id": "PGS000159"}}
        old = {"traits": [dict(row, term="trait")]}
        saved = merge(raw, old, pin)["traits"][0]
        self.assertIsNone(saved["percentile"])
        self.assertFalse(saved["reliable"])
        self.assertEqual(40, saved["previous_result"]["percentile"])
        held["scoring_validation"]["checked"] = False
        with self.assertRaisesRegex(ValueError, "unverified scoring calculation"):
            merge(raw, old, pin)

    def test_joint_formula_refusal_is_saved_but_an_unverified_sum_is_rejected(self):
        from scholion.pgs_results import merge
        pid = "PGS999999"
        row = calibrated({"pgs_id": pid, "percentile": 82, "variants_matched": 9, "variants_total": 10})
        witness = row["scoring_validation"]
        witness.update(checked=False, variants_total=10, variants_matched=9,
                       absent_positions_imputed=0, counts={"carried": 9, "unsupported_weight": 1},
                       source_formula_flags={"is_haplotype": 1}, unsupported_formula_rows=1)
        held = validate(row)
        self.assertIn("reference_manifest_formula_mismatch", held["calibration"]["reasons"])
        raw = {"ok": True, "traits": [{"term": "trait", "status": "ok", "chosen": held}]}
        old = {"traits": [dict(calibrated({"pgs_id": pid, "percentile": 82}), term="trait")]}
        pin = {"trait": {"pgs_id": pid}}
        saved = merge(raw, old, pin)["traits"][0]
        self.assertIsNone(saved["percentile"])
        self.assertEqual(82, saved["previous_result"]["percentile"])
        for key, value in (("unsupported_formula_rows", 0), ("variants_total", 11),
                           ("source_formula_flags", {}), ("absent_positions_imputed", 1)):
            with self.subTest(key=key):
                corrupted = copy.deepcopy(raw)
                corrupted["traits"][0]["chosen"]["scoring_validation"][key] = value
                with self.assertRaisesRegex(ValueError, "unverified scoring calculation"):
                    merge(corrupted, old, pin)

    def test_changed_input_removes_current_confirmation_but_preserves_the_number(self):
        row = calibrated({"term": "coronary artery disease", "label": "CAD",
                          "pgs_id": "PGS000001", "percentile": 97})
        original = copy.deepcopy(row)
        with mock.patch.object(core, "prs_results", return_value={"traits": [row]}), \
             mock.patch("scholion.prs_recompute.recalculation_status", return_value={"required": True, "traits": 1, "reason": "input_changed"}):
            findings = engine.prs_findings()
        current = findings["categories"][0]["traits"][0]
        self.assertEqual(97, current["saved_result"]["value"])
        self.assertTrue(current["saved_result"]["recalculation_required"])
        self.assertIsNone(current["percentile"])
        self.assertEqual([], findings["high"])
        self.assertEqual(original, row)

    def test_successful_confirmed_result_does_not_display_previous_history_as_current(self):
        row = calibrated({"pgs_id": "PGS000001", "percentile": 50,
                          "previous_result": {"percentile": 100}})
        current = validate(row)
        retain_saved_value(current)
        self.assertNotIn("saved_result", current)
        self.assertEqual(50, current["percentile"])
        self.assertEqual(100, current["previous_result"]["percentile"])

    def test_invalid_stored_values_are_not_fabricated(self):
        for value in (None, float("nan"), float("inf"), -1, 101, True):
            row = {"reliable": False, "diagnostic_percentile": value}
            retain_saved_value(row)
            self.assertNotIn("saved_result", row)
