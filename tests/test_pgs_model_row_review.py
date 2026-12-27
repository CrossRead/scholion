"""One file, multiple people and builds: row evidence and reference calibration."""
import base64
from copy import deepcopy
import gzip
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import support  # noqa: F401
from scholion.pgs_scoring import ScoringVCF
from scholion.pgs_orientation import ModelOrientation
from scholion.pgs_validation import orientation_unresolved, scoring_verified, validate
from scholion import i18n, prs
from scholion.pgs_reference import calibration_for
from scholion.prs_recompute import _missing


class RowReview(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.model = root / "weights"
        self.vcf = root / "patient.vcf"
        self.header = "#HmPOS_build=GRCh38\n#pgs_id=PGS999001\nhm_chr\thm_pos\teffect_allele\tother_allele\t"
        self.model.write_text(self.header + "effect_weight\n1\t10\tA\tT\t2\n1\t20\tC\tG\t3\n", encoding="utf-8")
        self.registry = {"row_orientation_reviews": []}
        mock = patch("scholion.core._read_knowledge", return_value=self.registry)
        mock.start()
        self.addCleanup(mock.stop)

    def proof(self, first, last, direction):
        return dict(pgs_id="PGS999001", genome_build="GRCh38",
                    model_sha256=hashlib.sha256(self.model.read_bytes()).hexdigest(),
                    direction=direction, rows=[[first, last]],
                    source="Synthetic author allele map", checked_on="2026-12-04")

    def score(self, gt1="0/0", gt2="0/1", pos1=("A", "T"), pos2=("C", "G")):
        self.vcf.write_text("#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSYNTHETIC\n"
                            + "".join(f"1\t{pos}\t.\t{ref}\t{alt}\t.\tPASS\t.\tGT\t{gt}\n"
                                      for pos, (ref, alt), gt in [(10, pos1, gt1), (20, pos2, gt2)]), encoding="utf-8")
        source = ScoringVCF(self.vcf)
        try:
            return dict(source.score(self.model, "GRCh38", expected_id="PGS999001"), pgs_id="PGS999001")
        finally:
            source.close()

    def test_reverse_source_effect_with_a_verified_target_strand_other_allele(self):
        self.model.write_text(self.header.replace("other_allele", "hm_inferOtherAllele")
                              + "effect_weight\n1\t10\tT\tC\t2\n", encoding="utf-8")
        proof = self.proof(1, 1, "reverse")
        self.registry["row_orientation_reviews"] = [proof]
        self.assertEqual(self.score(pos1=("C", "."))["variants_matched"], 0)
        proof["inferred_other_on_target_rows"] = [1]
        zero = self.score(pos1=("C", "."))
        self.assertEqual((zero["variants_matched"], zero["score"]), (1, 0))
        self.assertEqual(self.score(gt1="0/1", pos1=("C", "A"))["score"], 2)

    def test_per_person_per_row_and_independent_reference(self):
        unknown = self.score()
        self.assertTrue(orientation_unresolved(unknown))
        self.assertEqual(unknown["scoring_validation"]["allele_orientation"]["measured_score_bounds"],
                         {"lower":3, "upper":7, "measured_rows":2, "model_rows":2})
        self.assertIn("between 3 and 7", validate(unknown)["orientation_note"])
        self.assertEqual(unknown["scoring_validation"]["allele_orientation"]["unresolved_examples"],
                         [{"model_row":1, "chromosome":"1", "position":10, "effect_allele":"A",
                           "other_allele":"T", "reason":"model_pair_unresolved", "effect_copies_by_strand":[2,0]}])
        self.assertEqual(_missing(self.vcf, [self.model], "GRCh38", None), set())
        invariant = self.score("0/1")
        self.assertEqual(invariant["score"], 5)
        self.assertTrue(scoring_verified(invariant))
        self.registry["row_orientation_reviews"].append(self.proof(1, 1, "reverse"))
        reviewed = self.score()
        self.assertTrue(scoring_verified(reviewed))
        self.assertEqual(reviewed["score"], 3)
        self.assertEqual(_missing(self.vcf, [self.model], "GRCh38", None), set())
        self.assertEqual(self.score("1/1")["score"], 7)
        self.assertTrue(orientation_unresolved(self.score(gt2="0/0")))
        self.assertIsNone(validate(reviewed)["percentile"])
        self.registry["references"] = [dict(pgs_id="PGS999001", population="EUR", model_variants=2,
            minimum_called_positions=2, samples=503, panel="synthetic", mean=3.0, std=2.0,
            reference_coordinate_build="GRCh37", model_sha256_by_build={"GRCh38":self.proof(1,1,"reverse")["model_sha256"]},
            estimation="normal_mean_sd", source="Synthetic reference", validation="Independent genotypes",
            reference_sample_list_sha256="2"*64, reference_called_sites_sha256="3"*64)]
        reviewed["model_original_build"] = "GRCh37"
        self.assertIsNone(calibration_for(reviewed, "EUR"))
        source_hash = reviewed["scoring_validation"]["allele_orientation"]["review_signature"]
        self.registry["references"][0]["orientation_signature"] = source_hash
        calibration = calibration_for(reviewed, "EUR")
        self.assertEqual(calibration["percentile"], 50)
        self.assertEqual(calibration["validation"]["orientation_signature"], source_hash)
        self.assertIn("reference_orientation_unverified", validate(reviewed)["calibration"]["reasons"])
        anchored = dict(reviewed, reference_validation=calibration["validation"])
        self.assertNotIn("reference_orientation_unverified", validate(anchored)["calibration"]["reasons"])
        stale = dict(anchored, reference_validation=dict(calibration["validation"], orientation_signature="0"*64))
        self.assertIn("reference_orientation_unverified", validate(stale)["calibration"]["reasons"])
        self.assertIsNone(calibration_for(reviewed, "AFR"))
        self.registry["row_orientation_reviews"].clear()
        self.assertFalse(scoring_verified(reviewed))
        self.assertIsNone(calibration_for(reviewed, "EUR"))

    def test_published_source_conflict_holds_rank_even_for_a_fully_called_profile(self):
        from scholion.pgs_validation import recalculation_status, retain_saved_value
        self.registry["row_orientation_reviews"] = [self.proof(1, 2, "forward")]
        row = dict(self.score(), percentile=95, percentile_reliable=True)
        self.assertTrue(scoring_verified(row))
        reason = "tg_effect_direction_conflict"
        self.registry["source_conflicts"] = {row["pgs_id"]: {"reason": reason}}
        held = validate(row)
        self.assertFalse(held["reliable"])
        self.assertIsNone(held["percentile"])
        self.assertEqual(held["calibration"]["reasons"][0], reason)
        self.assertNotIn("diagnostic_percentile", held)
        held = validate(row, stored=True)
        self.assertEqual(held["diagnostic_percentile"], 95)
        retain_saved_value(held)
        self.assertTrue(held["saved_result"]["withdrawn"])
        self.assertFalse(held["saved_result"]["recalculation_required"])
        self.assertFalse(recalculation_status([row])["required"])
        self.registry["source_conflicts"].clear()
        self.assertNotIn(reason, validate(row)["calibration"]["reasons"])

    def test_sparse_bitmap_matches_ranges_and_fails_closed_for_invalid_evidence(self):
        record = self.proof(1, 1, "forward")
        del record["rows"]
        bits = bytes([129, 2])
        record.update(row_bitmap=base64.b64encode(bits).decode(), model_rows=10,
                      row_bitmap_sha256=hashlib.sha256(bits).hexdigest())
        def reviewed(**changes):
            self.registry["row_orientation_reviews"] = [dict(record, **changes), self.proof(8, 8, "reverse")]
            return ModelOrientation(record["model_sha256"], "GRCh38", record["pgs_id"])
        self.assertEqual([reviewed().direction(i) for i in (0, 1, 2, 8, 9, 10, 11)],
                         [None, "forward", None, "conflict", None, "forward", None])
        for bad in ({"row_bitmap": "!!!!"}, {"row_bitmap": "AA"}, {"model_rows": 9}, {"rows": [[1, 1]]},
                    {"model_rows": False}, {"row_bitmap_sha256": "0"*64}):
            self.assertIsNone(reviewed(**bad).direction(1))
        self.assertEqual(reviewed().direction(10), "forward")

    def test_scope_conflicts_and_malformed_ranges(self):
        proof = self.proof(1, 1, "forward")
        for change in ({"pgs_id":"PGS999002"}, {"genome_build":"GRCh37"}, {"model_sha256":"0"*64},
                       {"rows":[[2,1]]}, {"rows":[[False,1]]}, {"direction":"unknown"}, {"source":""}, {"rows":[[2,2]]},
                       {"rows":[]}, {"inferred_other_on_target_rows":[1]}, {"review_required":True}):
            self.registry["row_orientation_reviews"] = [dict(proof, **change)]
            self.assertTrue(orientation_unresolved(self.score()), change)
        self.registry["row_orientation_reviews"] = [proof, dict(proof, direction="reverse")]
        self.assertTrue(orientation_unresolved(self.score()))
        self.registry["row_orientation_reviews"] = [proof]
        row = self.score()
        self.assertEqual(row["score"], 7)
        other = deepcopy(row)
        other["pgs_id"] = "PGS999002"
        self.assertFalse(scoring_verified(other))
        self.assertEqual(ModelOrientation("0"*64, "GRCh38", "PGS999001").direction(1), None)
        self.registry["row_orientation_reviews"] = [dict(proof, rows=[[3, 4], [1, 3], [5, 5]])]
        review = ModelOrientation(proof["model_sha256"], "GRCh38", "PGS999001")
        self.assertEqual([review.direction(i) for i in range(1, 7)], ["forward"] * 5 + [None])

    def test_equal_nonlinear_contributions_and_different_third_allele(self):
        self.model.write_text(self.header + "dosage_0_weight\tdosage_1_weight\tdosage_2_weight\n1\t10\tA\tT\t2\t3\t2\n", encoding="utf-8")
        self.assertEqual(self.score()["score"], 2)
        self.assertTrue(scoring_verified(self.score()))
        self.assertTrue(orientation_unresolved(self.score("0/2", pos1=("A","T,C"))))
        self.assertEqual(self.score("./.")["variants_matched"], 0)
        self.model.write_text(self.header + "effect_weight\n1\t10\tC\tA\t2\n", encoding="utf-8")
        homo = self.score()
        self.assertEqual(homo["score"], 0)
        self.assertTrue(scoring_verified(homo))
        self.assertTrue(scoring_verified(self.score("1/1")))
        self.assertEqual(homo["scoring_validation"]["allele_orientation"]["decisions"], {"invariant_contribution":1})

    def test_indel_uses_its_own_alleles_at_a_shared_anchor(self):
        self.model.write_text(self.header + "effect_weight\n1\t10\tA\tAT\t2\n",
                              encoding="utf-8")
        snp = self.score("0/1", pos1=("A", "T"))
        self.assertEqual(0, snp["variants_matched"])
        self.assertEqual({"allele_mismatch": 1}, snp["scoring_validation"]["counts"])
        self.assertEqual({("1", 10)}, _missing(self.vcf, [self.model], "GRCh38", None))
        indel = self.score("0/1", pos1=("A", "AT"))
        self.assertEqual(2, indel["score"])
        self.assertTrue(scoring_verified(indel))
        reference = self.score("0/0", pos1=("A", "."))
        self.assertEqual(0, reference["variants_matched"])
        complete_reference = self.score("0/0", pos1=("AT", "."))
        self.assertEqual(1, complete_reference["variants_matched"])

    def test_quality_report_shows_allele_uncertainty_and_measured_coverage(self):
        from scholion.engine import prs_quality
        raw = self.score()
        row = validate(raw)
        prs_quality._annotate_prs_calibration(row)
        prs_quality._annotate_prs_reading(row)
        self.assertIn(i18n.t("prs.orientation.model_pair_unresolved", count=1), row["calibration_note"])
        self.assertEqual(i18n.t("prs.orientation.coverage", positions=50.0, weights=60.0),
                         row["reading_note"])
        self.assertIsNone(row.get("percentile"))

    def test_quality_report_attributes_references_and_rejects_another_models_spread(self):
        from scholion.engine import prs_quality
        from pgs_support import calibrated

        row = calibrated({"pgs_id": "PGS999001", "term": "example", "effect_size": "OR=1.5",
                          "percentile": 50})
        row["reference_validation"].update(kind="independent_called_reference", samples=503)
        old_ancestry = {"pgs_id": "PGS999002", "term": "example",
                        "spread": 25, "pct_by_pop": {"EUR": 50, "AFR": 25}}
        reported = validate(row, expected_ancestry="EUR")
        with patch.object(prs_quality.core, "prs_ancestry_sensitivity",
                          return_value={"traits": [old_ancestry]}):
            prs_quality.annotate_measurement([reported])
        prs_quality._annotate_prs_calibration(reported)
        self.assertIsNone(reported["stability"]["ancestry_spread_pp"])
        self.assertEqual(prs_quality.effect_size("OR=1.5")["per_sd"], reported["informativeness"]["per_sd"])
        self.assertEqual(i18n.t("prs.independent_reference", count=503, population="EUR"),
                         reported["reference_note"])
        reported["effect_size"] = "Beta=-0.5"
        prs_quality.annotate_measurement([reported])
        self.assertEqual(-1.28, reported["informativeness"]["p90_vs_p10_shift"])

    def test_conflicting_model_ranks_and_damaged_reference_metadata_are_withheld(self):
        from pgs_support import calibrated
        from scholion.pgs_validation import history_note, model_comparison_note

        current = calibrated({"pgs_id": "PGS999001", "percentile": 75})
        lower = calibrated({"pgs_id": "PGS999002", "percentile": 25})
        self.assertIsNotNone(model_comparison_note(
            dict(current, models={"comparison_rows": [current, lower]}), "EUR"))
        conflict = calibrated({"pgs_id": "PGS999002", "percentile": 80})
        self.assertIsNone(model_comparison_note(
            dict(current, models={"comparison_rows": [current, lower, conflict]}), "EUR"))
        invalid_reference = validate(dict(current, reference_panel=object(), validity_note="old note",
                                          models={"percentiles": [75]}), expected_ancestry="EUR")
        self.assertIn("reference_not_checked", invalid_reference["calibration"]["reasons"])
        self.assertEqual("old note", invalid_reference["diagnostic_validity_note"])
        self.assertEqual([75], invalid_reference["models"]["diagnostic_percentiles"])
        self.assertEqual([], invalid_reference["models"]["percentiles"])
        self.assertIsNone(history_note(
            dict(current, historical_percentile={"pgs_id": "PGS999002", "percentile": 101})))

    def test_invalid_saved_orientation_fields_do_not_certify_the_score(self):
        reviewed = self.score("0/1")
        for invalid in ({"unresolved_rows": -1}, {"decisions": {"reviewed_rows_forward": -1}}):
            with self.subTest(invalid=invalid):
                row = deepcopy(reviewed)
                row["scoring_validation"]["allele_orientation"].update(invalid)
                self.assertFalse(scoring_verified(row))

    def test_history_keeps_extreme_ranks_and_omits_duplicate_values(self):
        from scholion.pgs_validation import history_note, percentile_label

        model = "PGS999001"
        previous = {"pgs_id": model, "diagnostic_percentile": 100}
        row = {"pgs_id": model, "reliable": True, "percentile": 55, "previous_result": previous}
        self.assertEqual(i18n.t("prs.history.same_model", value="≥P99.99", model=model),
                         history_note(row))
        self.assertIsNone(history_note(dict(row, percentile=100)))
        other = dict(row, pgs_id="PGS999002")
        self.assertEqual(i18n.t("prs.history.different_model", value="≥P99.99", model=model),
                         history_note(other))
        self.assertEqual(i18n.t("prs.history.withheld", value="≥P99.99", model=model),
                         history_note(dict(other, reliable=False)))
        self.assertEqual("≤P0.01", percentile_label(0))
        self.assertEqual("—", percentile_label(None))

    def test_opposite_interpretations_survive_storage_without_a_spurious_personal_percentile(self):
        from pgs_support import calibrated
        from scholion import pgs_results
        raw = self.score()
        base = calibrated({"pgs_id":"PGS999001", "percentile":50})
        row = dict(base, **raw)
        model_folder = self.model.parent / "scores"
        model_folder.mkdir()
        with gzip.open(model_folder / "PGS999001_hmPOS_GRCh38.txt.gz", "wb") as stream:
            stream.write(self.model.read_bytes())
        reader = ScoringVCF(self.vcf)
        self.addCleanup(reader.close)
        from unittest.mock import Mock
        sidecar = Mock(reference_contract_verified=True)
        sidecar.call.return_value = {"method":"reference_panel", "reliable":True, "percentile":50, "z_score":0,
                                     "reference_mean":3, "reference_std":1, "reference_panel":"synthetic",
                                     "reference_panel_ancestry":"EUR"}
        lang = i18n.lang()
        self.addCleanup(i18n.set_lang, lang)
        with patch.object(prs, "_cache_root", return_value=self.model.parent):
            result = prs._score_row(sidecar, row, reader, "GRCh38", "EUR")
        self.assertIsNone(result["percentile"])
        self.assertIsNone(result.get("diagnostic_percentile"))
        stored, verified = pgs_results.build_row({"term":"example", "status":"ok", "chosen":result}, "2026-12-04")
        self.assertFalse(verified)
        for code in ("en", "ru"):
            i18n.set_lang(code)
            display = validate(stored, expected_ancestry="EUR")
            self.assertIn(i18n.t("prs.orientation.bounds", low="3", high="7", measured=2, total=2),
                          display["orientation_note"])
            self.assertIn("chr1:10", display["orientation_note"])
            self.assertIn(i18n.t("prs.orientation.spans"), display["orientation_note"])
            self.assertNotIn(i18n.t("prs.orientation.spans"), validate(stored, expected_ancestry="AFR")["orientation_note"])
        self.assertIsNone(validate(stored)["percentile"])

    def test_negative_weights_and_partial_coverage_bound_only_measured_sites(self):
        self.model.write_text(self.header + "effect_weight\n1\t10\tA\tT\t-2\n1\t20\tC\tG\t3\n1\t30\tG\tA\t5\n", encoding="utf-8")
        row = self.score()
        bounds = row["scoring_validation"]["allele_orientation"]["measured_score_bounds"]
        self.assertEqual(bounds, {"lower":-1, "upper":3, "measured_rows":2, "model_rows":3})

    def test_model_id_mismatch_and_migration(self):
        row = self.score("0/1")
        row["scoring_validation"]["algorithm"] = "scholion-called-alleles-v2"
        self.assertFalse(scoring_verified(row))
        self.model.write_text(self.model.read_text(encoding="utf-8").replace("PGS999001","PGS999002"), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "ID"):
            self.score()
