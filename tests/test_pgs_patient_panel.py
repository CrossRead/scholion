"""Patient cards distinguish a model review from a missing personal reading."""
from unittest.mock import patch
import unittest

import support  # noqa: F401
from scholion import pgs_applicability, pgs_validation


class PatientPanel(unittest.TestCase):
    def test_expanded_cancer_traits_use_the_oncology_group_before_and_after_scoring(self):
        from scholion import core, engine, i18n

        terms = {"colorectal carcinoma", "female breast carcinoma", "prostate carcinoma diagnosis"}
        original_lang = i18n.lang()
        self.addCleanup(i18n.set_lang, original_lang)
        for lang, category in (("ru", "Онко-скрининг"), ("en", "Cancer screening")):
            i18n.set_lang(lang)
            for sex, omitted in (("female", "prostate carcinoma diagnosis"),
                                 ("male", "female breast carcinoma")):
                with self.subTest(lang=lang, sex=sex), patch.object(core, "profile_sex", return_value=sex):
                    applicable = terms - {omitted}
                    pending = [row for row in pgs_applicability.pending_models([]) if row["term"] in terms]
                    self.assertEqual({row["term"] for row in pending}, applicable)
                    self.assertTrue(all(row["category"] == category for row in pending))
                    stored = [dict(row, category="Additional conditions") for row in pending]
                    with patch.object(core, "prs_results", return_value={"traits": stored}):
                        findings = engine.prs_findings()
                    visible = {r["term"] for c in findings["categories"] if c["category"] == category
                               for r in c["traits"] if r["term"] in terms}
                    self.assertEqual(visible, applicable)

    def test_scoped_model_tiers_and_paused_source(self):
        catalog = {"_meta": {"evidence_tiers": {}}, "traits": [
            {"term": "example", "model_evidence": {"PGS900001": {"evidence": "supportive"},
                                                   "PGS900002": {"evidence": "research"}}}]}
        registry = {"paused_source_reviews": {"PGS900002": {"unresolved_rows": 1}}}
        def knowledge(name):
            return catalog if name == "prs_traits.json" else registry
        with patch("scholion.core._read_knowledge", side_effect=knowledge):
            row = {"term": "example", "pgs_id": "PGS900001", "reliable": True, "percentile": 55,
                   "models": {"pgs_ids": ["PGS900002", "PGS900001"]}}
            only = {"term": "example", "pgs_id": "PGS900002"}
            low = {"term": "example", "pgs_id": "PGS900001", "reliable": False,
                   "reading": {"sufficient": False}}
            pgs_applicability.annotate_trait_evidence([row, only, low])
            self.assertEqual(["supportive"], [m["evidence"] for m in row["patient_models"]])
            self.assertEqual(["PGS900002"], [m["pgs_id"] for m in row["paused_models"]])
            self.assertTrue(only["panel_paused"])
            self.assertFalse(low["panel_paused"])
            self.assertFalse(low["patient_models"])
            self.assertEqual(["PGS900001"], [m["pgs_id"] for m in low["unavailable_models"]])
            self.assertEqual("catalogue_orientation", pgs_validation.source_conflict(only))

    def test_sufficient_personal_reads_cannot_override_a_paused_source(self):
        from pgs_support import calibrated
        registry = {"paused_source_reviews": {"PGS999010": {"unresolved_rows": 1}}}
        score = calibrated({"pgs_id": "PGS999010", "percentile": 98})
        with patch("scholion.core._read_knowledge", return_value=registry):
            checked = pgs_validation.validate(score, expected_build="GRCh38", expected_ancestry="EUR")
            pgs_applicability.annotate_trait_evidence([checked])
        self.assertFalse(checked["reliable"])
        self.assertIsNone(checked["percentile"])
        self.assertFalse(checked["patient_models"])
        self.assertTrue(checked["panel_paused"])

    def test_scoped_panel_rules_on_different_profiles(self):
        from pgs_support import calibrated
        from scholion import core
        pins = core._read_knowledge("prs_models.json")["models"]

        def panel_row(term, scores, sex):
            policy = pins[term]["panel_policy"]
            rows = [calibrated({"pgs_id": pid, "percentile": rank}) for pid, rank in scores]
            source = dict(rows[0], term=term, models={"comparison_rows": rows,
                                                      "pgs_ids": [pid for pid, _ in scores]})
            selected = pgs_validation.panel_input(source, policy, sex, "EUR")
            row = pgs_validation.validate(selected, expected_ancestry="EUR")
            pgs_validation.annotate_model_comparisons(row, "EUR", policy)
            return row

        waist = [("PGS000827", 70), ("PGS001983", 93)]
        for sex, rank in (("male", 70), ("female", 93), (None, 93)):
            row = panel_row("waist circumference", waist, sex)
            self.assertTrue(row["reliable"])
            self.assertEqual(row["percentile"], rank)
        self.assertFalse(panel_row("waist circumference", waist[:1], None)["reliable"])
        t2d = panel_row("type 2 diabetes", [("PGS000031", 27), ("PGS000033", 18)], None)
        self.assertEqual(t2d["component_model"], "PGS000033")
        self.assertEqual(t2d["percentile"], 27)
        self.assertFalse(panel_row("type 2 diabetes", [("PGS000033", 18)], None)["reliable"])
        for ranks, expected in (((73, 83), True), ((28, 17), True), ((83, 12), False)):
            result = panel_row("celiac disease", list(zip(("PGS001856", "PGS002067"), ranks)), None)
            self.assertEqual(result["reliable"], expected)
            self.assertEqual(bool(result.get("panel_summary")), expected)
            self.assertFalse(pgs_validation.supports_high_rank(result))
