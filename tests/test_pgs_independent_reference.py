"""A separately checked reference must not become a blanket quarantine bypass."""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import unittest
from unittest import mock

import support  # noqa: F401
from scholion import core, prs
from scholion.pgs_reference import calibration_for
from scholion.pgs_validation import recalculation_status, reference_snapshot, retain_saved_value, validate
from pgs_support import calibrated


class IndependentReference(unittest.TestCase):
    def setUp(self):
        self.ref = {"pgs_id": "PGS999999", "population": "EUR", "panel": "synthetic-EUR",
                    "mean": 3.0, "std": 2.0, "samples": 503, "model_variants": 32,
                    "minimum_called_positions": 32, "reference_coordinate_build": "GRCh37",
                    "estimation": "normal_mean_sd", "source": "https://example.org/reference",
                    "validation": "All synthetic positions checked",
                    "allele_orientation": {"status": "verified_forward", "scope": "all_scoring_alleles",
                                           "checked_on": "2026-11-15", "source": "Synthetic independent orientation review"},
                    "reference_sample_list_sha256": "2" * 64,
                    "reference_called_sites_sha256": "3" * 64,
                    "model_sha256_by_build": {"GRCh37": "1" * 64, "GRCh38": "1" * 64}}
        self.patch = mock.patch.object(core, "_read_knowledge", return_value={"references": [self.ref]})
        self.patch.start()
        self.addCleanup(self.patch.stop)
        self.row = calibrated({"pgs_id": "PGS999999", "percentile": 50.0})
        self.row["score"] = 7.0
        self.row["scoring_validation"].update(genome_build="GRCh38", variants_total=32, variants_matched=32)

    def test_histogram_calibration_is_reproduced_and_binds_the_saved_receipt(self):
        from scholion.pgs_reference import HISTOGRAM_ESTIMATION, independent_receipt
        from scholion.engine.prs_quality import _annotate_prs_calibration
        from scholion import i18n
        bins = [[-1000, 100], [2000, 203], [5000, 200]]
        digest = hashlib.sha256(json.dumps(bins, separators=(",", ":")).encode()).hexdigest()
        self.ref.update(estimation=HISTOGRAM_ESTIMATION, histogram=bins, distribution_sha256=digest)
        scale = calibration_for(self.row, "EUR")
        self.assertAlmostEqual(scale["percentile"], 100 * (100 + 203 / 2) / 503)
        result = dict(self.row, **{k: scale[k] for k in (
            "percentile", "z_score", "reference_mean", "reference_std", "reference_panel", "reference_panel_ancestry")},
            reference_validation=scale["validation"])
        result["reference_validation"]["snapshot_sha256"] = reference_snapshot(result)
        checked = validate(result, expected_ancestry="EUR")
        self.assertTrue(checked["reliable"], checked)
        self.assertIsNotNone(independent_receipt(result, "EUR"))
        _annotate_prs_calibration(checked)
        self.assertIn(i18n.t("prs.independent_empirical"), checked["reference_note"])
        self.ref["distribution_sha256"] = "0" * 64
        self.assertIsNone(calibration_for(self.row, "EUR"))
        self.assertIsNone(independent_receipt(result, "EUR"))
        self.assertIn("reference_not_checked", validate(result)["calibration"]["reasons"])

    def test_recalculation_requires_the_reviewed_exact_reference_and_population(self):
        from scholion.pgs_reference import has_independent_reference
        from scholion import pgs_reference_revision
        self.assertTrue(has_independent_reference("PGS999999", "GRCh38", "EUR", "1" * 64))
        self.assertFalse(has_independent_reference("PGS999999", "GRCh38", "EUR", "0" * 64))
        self.assertFalse(has_independent_reference("PGS999999", "GRCh38", "AFR", "1" * 64))
        with mock.patch.object(pgs_reference_revision, "issue", return_value="reference_quality_excluded"):
            status = recalculation_status([self.row])
            self.assertTrue(status["required"])
            self.assertEqual("reference_superseded", status["reason"])
            self.ref["review_required"] = True
            self.assertTrue(recalculation_status([self.row])["source_review_required"])

    def test_additive_model_refuses_product_scale(self):
        from scholion.pgs_scoring import PRODUCT_FORMULA
        self.ref["score_formula"] = PRODUCT_FORMULA
        self.assertIsNone(calibration_for(self.row, "EUR"))

    def test_product_migration_requires_matching_receipt(self):
        from scholion.pgs_reference import has_product_reference
        from scholion.pgs_scoring import PRODUCT_FORMULA
        from scholion.engine.prs_quality import _annotate_prs_calibration
        from scholion import i18n
        self.ref.update(pgs_id="PGS000159", score_formula=PRODUCT_FORMULA)
        row = calibrated({"pgs_id": "PGS000159", "model_weight_type": "Odds Ratio over expected risk"})
        row.update(variants_total=32, variants_matched=32)
        row["scoring_validation"].update(variants_total=32, variants_matched=32)
        self.assertFalse(has_product_reference(dict(row, scoring_validation="invalid")))
        self.assertFalse(has_product_reference(dict(row, scoring_validation={"model_sha256": "invalid"})))
        self.assertTrue(has_product_reference(row))
        self.assertEqual("scoring_unverified", recalculation_status([row])["reason"])
        row["scoring_validation"]["score_formula"] = PRODUCT_FORMULA
        self.assertEqual("reference_superseded", recalculation_status([row])["reason"])
        self.ref["review_required"] = True
        self.assertTrue(recalculation_status([row])["source_review_required"])
        self.ref["review_required"] = False
        scale = calibration_for(row, "EUR")
        self.assertIsNotNone(scale)
        row.update({k: scale[k] for k in (
            "percentile", "z_score", "reference_mean", "reference_std", "reference_panel", "reference_panel_ancestry")})
        row["reference_validation"] = scale["validation"]
        row["reference_validation"]["snapshot_sha256"] = reference_snapshot(row)
        checked = validate(row, expected_ancestry="EUR")
        self.assertTrue(checked["reliable"], checked)
        _annotate_prs_calibration(checked)
        self.assertIn(i18n.t("prs.independent_product"), checked["reference_note"])

    def test_lifted_reference_needs_review_of_the_exact_harmonized_file_and_second_call_set(self):
        self.ref.update(model_original_build="NCBI36", reviewed_harmonized_build="GRCh38",
                        original_file_sha256="b" * 64, crosscheck_called_sites_sha256="c" * 64)
        self.row["model_original_build"] = "NCBI36"
        self.assertIsNotNone(calibration_for(self.row, "EUR"))
        for key in ("original_file_sha256", "crosscheck_called_sites_sha256", "reviewed_harmonized_build"):
            with self.subTest(key=key), mock.patch.dict(self.ref, {key: None}):
                self.assertIsNone(calibration_for(self.row, "EUR"))
        self.assertIsNone(calibration_for(self.row, "AFR"))

    def test_both_checked_builds_use_same_original_model_scale(self):
        for build in ("GRCh37", "GRCh38"):
            row = copy.deepcopy(self.row)
            row.update(genome_build=build, detected_genome_build=build, model_harmonized_build=build)
            row["scoring_validation"]["genome_build"] = build
            got = calibration_for(row, "EUR")
            self.assertAlmostEqual(97.724986805, got["percentile"], places=8)
            self.assertEqual(2.0, got["z_score"])
            self.assertEqual(503, got["validation"]["samples"])

    def test_reference_letter_matching_alone_cannot_resolve_palindromic_orientation(self):
        self.row['scoring_validation'].update(genome_build='GRCh38')
        self.ref.pop('allele_orientation')
        self.assertIsNone(calibration_for(self.row,'EUR'))

    def test_unknown_changed_or_wrong_population_models_are_not_promoted(self):
        for key, value in (("pgs_id", "PGS888888"), ("score", float("nan")),
                           ("score", True), ("detected_genome_build", "GRCh37"),
                           ("model_harmonized_build", None), ("model_original_build", "GRCh38"),
                           ("build_mismatch", True)):
            self.assertIsNone(calibration_for(dict(self.row, **{key: value}), "EUR"), key)
        self.assertIsNone(calibration_for(self.row, "AFR"))
        for key, value in (("checked", False), ("algorithm", "old-scorer"),
                           ("model_sha256", "4" * 64), ("variants_total", 31), ("variants_matched", 31),
                           ("genome_build", None)):
            row = copy.deepcopy(self.row)
            row["scoring_validation"][key] = value
            self.assertIsNone(calibration_for(row, "EUR"), key)

    def test_incomplete_or_malformed_reference_cannot_calibrate(self):
        original = dict(self.ref)
        for key, value in (("std", 0), ("mean", float("inf")), ("samples", 10),
                           ("minimum_called_positions", 31), ("estimation", "auroc_approx"),
                           ("source", None), ("reference_called_sites_sha256", None)):
            self.ref.clear()
            self.ref.update(original, **{key: value})
            self.assertIsNone(calibration_for(self.row, "EUR"), key)

    def test_unknown_original_build_and_orientation_need_their_exact_witnesses(self):
        from scholion.pgs_orientation import ModelOrientation
        from scholion.pgs_reference import superseded_scale
        self.ref.update(model_original_build="NR", supersedes_other_scales=True)
        self.row["model_original_build"] = "NR"
        self.assertIsNone(calibration_for(self.row, "EUR"))
        self.ref["original_file_sha256"] = "4" * 64
        with mock.patch.dict(self.ref, reference_coordinate_build="NR"):
            self.assertIsNone(calibration_for(self.row, "EUR"))
        self.ref["orientation_signature"] = ModelOrientation("1" * 64, "GRCh38", "PGS999999").signature
        calibrated_result = calibration_for(self.row, "EUR")
        self.row.update(reference_validation=calibrated_result["validation"],
                        reference_mean=calibrated_result["reference_mean"],
                        reference_std=calibrated_result["reference_std"])
        self.assertFalse(superseded_scale(self.row, "EUR"))
        self.row["reference_validation"]["orientation_signature"] = "5" * 64
        self.assertTrue(superseded_scale(self.row, "EUR"))

    def test_sex_specific_scale_requires_matching_profile_and_all_components(self):
        from scholion.pgs_reference import superseded_scale
        from scholion.pgs_validation import model_matches_outcome
        self.ref.update(applies_to_sex="female", supersedes_other_scales=True)
        self.row["scoring_validation"]["genome_build"] = "GRCh38"
        for sex in ("male", None, "female"):
            with self.subTest(sex=sex), mock.patch.object(core, "profile_sex", return_value=sex):
                self.assertEqual(calibration_for(self.row, "EUR") is not None, sex == "female")
                self.assertTrue(superseded_scale(self.row, "EUR"))
                self.assertTrue(superseded_scale(self.row, "AFR"))
        with mock.patch.object(core, "profile_sex", return_value="female"):
            self.row["scoring_validation"]["variants_matched"] -= 1
            self.assertIsNone(calibration_for(self.row, "EUR"))
        header = {"model_trait_id": "PATO_0000383|EFO_0005056"}
        self.assertTrue(model_matches_outcome(header, "EFO_0005056|PATO_0000383"))
        self.assertFalse(model_matches_outcome(header, "EFO_0005056"))
        self.assertFalse(model_matches_outcome(header, "EFO_0005056|PATO_0000384"))

    def test_verified_reference_works_when_sidecar_is_unavailable_and_does_not_clear_manual_withdrawal(self):
        sidecar = mock.Mock()
        sidecar.call.side_effect = RuntimeError("No upstream reference")
        headers = {"model_original_build": "GRCh37", "model_harmonized_build": "GRCh38"}
        with mock.patch.object(prs, "_model_build", return_value=headers):
            got = prs._verify_row(sidecar, self.row, self.row, "GRCh38", "EUR")
            self.assertTrue(got["reliable"], got)
            self.assertTrue(got["calibration"]["valid"])
            self.assertEqual("independent_called_reference", got["reference_validation"]["kind"])
            self.assertFalse(prs._verify_row(sidecar, dict(self.row, reliable=False), self.row,
                                            "GRCh38", "EUR")["reliable"])
        sidecar.call.assert_not_called()

    def test_complete_reference_does_not_replace_missing_person_calls(self):
        with mock.patch.object(prs, "_model_build", return_value={
                "model_original_build": "GRCh37", "model_harmonized_build": "GRCh38"}):
            got = prs._verify_row(mock.Mock(), dict(self.row, match_rate=0.8), self.row,
                                  "GRCh38", "EUR")
        self.assertTrue(got["calibration"]["valid"])
        self.assertFalse(got["reading"]["sufficient"])
        self.assertFalse(got["reliable"])
        self.assertFalse(validate(got)["reliable"])

    def test_reference_checks_the_witness_build_after_the_score_is_verified(self):
        row = copy.deepcopy(self.row)
        row["scoring_validation"]["genome_build"] = "GRCh37"
        with mock.patch("scholion.pgs_reference.scoring_verified", return_value=True):
            self.assertIsNone(calibration_for(row, "EUR"))

    def test_pre_split_scoring_witness_requires_refresh_even_with_reviewed_orientation(self):
        witness = self.row["scoring_validation"]
        witness["allele_orientation"]["model_forward_verified"] = True
        for algorithm in ("scholion-called-alleles-v2", "scholion-called-alleles-v3"):
            with self.subTest(algorithm=algorithm):
                witness.update(algorithm=algorithm, counts={"zero": 32})
                self.assertIsNone(calibration_for(self.row, "EUR"))
                self.assertTrue(recalculation_status([self.row])["required"])


class BundledReferenceProvenance(unittest.TestCase):
    def test_complete_references_supersede_upstream_only_for_the_reviewed_build_and_population(self):
        from scholion.pgs_orientation import ModelOrientation
        refs = {r["pgs_id"]: r for r in core._read_knowledge("prs_references.json")["references"]}
        for pid, count, original in (("PGS000753", 29, "GRCh37"), ("PGS012563", 31, "NR")):
            with self.subTest(model=pid):
                ref = refs[pid]
                digest = ref["model_sha256_by_build"]["GRCh38"]
                upstream = calibrated({"pgs_id": pid, "percentile": 75.0})
                upstream["score"] = ref["mean"]
                upstream["reference_mean"] = upstream["score"] - upstream["z_score"]
                upstream["reference_validation"]["snapshot_sha256"] = reference_snapshot(upstream)
                upstream["model_original_build"] = original
                witness = upstream["scoring_validation"]
                witness.update(model_sha256=digest, variants_total=count, variants_matched=count)
                witness["allele_orientation"]["review_signature"] = ModelOrientation(digest, "GRCh38", pid).signature
                previous = validate(upstream, stored=True)
                self.assertIn("reference_superseded", previous["calibration"]["reasons"])
                retain_saved_value(previous)
                self.assertTrue(previous["saved_result"]["recalculation_required"])
                self.assertTrue(recalculation_status([upstream])["required"])
                self.assertEqual("reference_superseded", recalculation_status([upstream])["reason"])

                with mock.patch.object(prs, "_model_build", return_value={"model_original_build": original,
                                       "model_harmonized_build": "GRCh38"}):
                    client = mock.Mock()
                    result = prs._verify_row(client, upstream, upstream, "GRCh38", "EUR",
                                             calibration={"method": "reference_panel", "percentile": 75.0})
                    client.call.assert_not_called()
                self.assertTrue(result["reliable"], result)
                self.assertEqual(50.0, result["percentile"])
                self.assertEqual(count, result["reference_validation"]["variants"])
                self.assertEqual("GRCh37", result["reference_validation"]["reference_coordinate_build"])
                self.assertTrue(validate(result, stored=True)["reliable"])
                self.assertFalse(recalculation_status([result])["required"])
                self.assertIsNone(calibration_for(dict(upstream, model_original_build="GRCh38"), "EUR"))
                self.assertIsNone(calibration_for(upstream, "AFR"))
                self.assertNotIn("reference_superseded", validate(upstream, expected_ancestry="AFR")["calibration"]["reasons"])

                witness["variants_matched"] -= 1
                self.assertIsNone(calibration_for(upstream, "EUR"))
                self.assertIn("reference_superseded", validate(upstream)["calibration"]["reasons"])
                witness.update(variants_matched=count, model_sha256="b" * 64)
                self.assertIsNone(calibration_for(upstream, "EUR"))
                self.assertNotIn("reference_superseded", validate(upstream)["calibration"]["reasons"])

    def test_reviewed_artifacts_are_build_specific(self):
        from scholion.pgs_scoring import _forward_model_verified
        registry = core._read_knowledge("prs_references.json")
        reviewed = {r["pgs_id"]: r for r in [*registry["references"], *registry["orientation_reviews"]]}
        for pid, builds in (("PGS000646", {"GRCh37", "GRCh38"}),
                            ("PGS000445", {"GRCh37", "GRCh38"}), ("PGS000376", {"GRCh37"})):
            hashes = reviewed[pid]["model_sha256_by_build"]
            self.assertEqual(set(hashes), builds)
            for build, digest in hashes.items():
                self.assertTrue(_forward_model_verified(digest, build))
                self.assertFalse(_forward_model_verified(digest, "GRCh37" if build == "GRCh38" else "GRCh38"))
        self.assertFalse(_forward_model_verified("0" * 64, "GRCh38"))


    def test_only_aggregate_statistics_ship_with_sources_and_model_hashes(self):
        data = json.loads((Path(core.__file__).parent / "knowledge/prs_references.json")
                          .read_text(encoding="utf-8"))
        for ref in data["references"]:
            self.assertTrue(ref["source"].startswith("https://"))
            self.assertIn("PMID:", ref["model_publication"])
            self.assertIn("PMID:", ref["source_publication"])
            self.assertEqual(ref["model_variants"], ref["minimum_called_positions"])
            self.assertGreaterEqual(ref["samples"], 100)
            for digest in ref["model_sha256_by_build"].values():
                self.assertRegex(digest, r"^[0-9a-f]{64}$")
            self.assertFalse(set(ref) & {"weights", "effect_weight", "genotypes", "scores", "sample_ids"})
