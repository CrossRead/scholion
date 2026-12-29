"""Current public reference moments and old-scale invalidation."""
import math
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scholion import pgs_reference_revision as review


class ReferenceRevision(unittest.TestCase):
    def row(self, pid="PGS000059"):
        record = review.model(pid)
        mean, sd, _, _ = record["ordinary"]["EUR"]
        _, _, total = record["quality"]
        return {"pgs_id": pid, "reference_panel": "1000g", "reference_panel_ancestry": "EUR",
                "reference_mean": mean, "reference_std": sd, "score": mean,
                "reference_validation": {"checked": True, "library": "just-prs==0.4.12"},
                "variants_total": total, "match_rate": 1.0, "weight_mass_coverage": 1.0,
                "genome_build": "GRCh38", "detected_genome_build": "GRCh38",
                "model_harmonized_build": "GRCh38"}

    def with_manifest(self, row, record=None):
        from scholion.pgs_manifest import POLICY
        record = record or review.model(row["pgs_id"])
        m = record["manifest"]
        matched, total = record["quality"][1:]
        row = dict(row, variants_matched=matched, match_rate=matched / total)
        row["scoring_validation"] = {"model_sha256": m["scoring_source_sha256"], "variants_matched": matched,
            "variants_total": total, "absent_positions_imputed": 0, "matched_reference": {"policy": POLICY, **{k:m[k] for k in
                ("sha256", "scoring_source_sha256", "scoring_file_sha256", "scores_version", "matched_rows_version")},
                "scored_rows": matched, "manifest_records": m["n_rows"], "read_records": m["n_rows"],
                "read_scored_rows": matched, "read_rows_sha256": "a" * 64, "strand_flipped": m["variants_strand_flipped"],
                "sex_ploidy_unverified": 0, "missing_score_bounds": [row["score"], row["score"]]}}
        return row

    def test_invalid_reference_receipts_do_not_define_a_curve_or_coverage(self):
        self.assertIsNone(review._coverage({'quality': ['ok', 1, 10]}))
        self.assertIsNone(review._coverage({'quality': ['ok', True, 1]}))
        self.assertIsNone(review._curve({}, {'reference_validation': ['invalid']}, 'EUR'))

    def test_corrected_reference_has_row_coverage_not_catalogue_count(self):
        record = review.model("PGS000059")
        self.assertEqual(record["quality"], ["ok", 45, 46])
        p = review.model("PGS003429")
        self.assertEqual(p["quality"][1:], [832326, 833480])

    def test_quality_audit_exclusions_hold_ordinary_and_sex_curves(self):
        models = review.release()["models"]
        self.assertEqual(sum(bool(m.get("audit_error_codes")) for m in models.values()), 853)
        pid = next(pid for pid, m in models.items() if m.get("audit_error_codes") and review._coverage(m) is not None)
        row = dict(self.row(), pgs_id=pid, variants_total=models[pid]["quality"][2])
        self.assertEqual(review.issue(row), "reference_quality_excluded")
        # A plausible curve must not bypass an explicit provider exclusion.
        curve = [row["reference_mean"], row["reference_std"], 503, row["variants_total"]]
        mocked = dict(review.release(), models={pid: dict(models[pid], ordinary={"EUR": curve})})
        with patch.object(review, "release", return_value=mocked), \
                patch("scholion.pgs_validation.scoring_verified", return_value=True):
            self.assertIsNone(review.calibration(row, "EUR"))
        row["reference_validation"] = {"kind": "independent_called_reference"}
        self.assertIsNone(review.issue(row))

    def test_quality_exclusion_remains_visible_in_history_and_catalogue(self):
        from pgs_support import calibrated
        from scholion import pgs_catalog, pgs_validation
        pid = next(pid for pid, m in review.release()["models"].items()
                   if m.get("audit_error_codes") and not pgs_validation.source_conflict({"pgs_id": pid})
                   and pid in pgs_catalog.index()["models"])
        row = calibrated({"pgs_id": pid, "term": "synthetic", "reliable": True, "percentile": 65})
        row["reference_panel"] = "1000g"
        row["reference_validation"].update(library="just-prs==0.4.12",
                                          snapshot_sha256=pgs_validation.reference_snapshot(row))
        result = pgs_validation.validate(row, stored=True)
        self.assertIn("reference_quality_excluded", result["calibration"]["reasons"])
        self.assertIsNone(result["percentile"])
        pgs_validation.retain_saved_value(result)
        self.assertEqual(result["saved_result"]["value"], 65)
        self.assertFalse(result["saved_result"]["recalculation_required"])
        self.assertTrue(pgs_validation.recalculation_status([row])["source_review_required"])
        catalog = pgs_catalog.record(pid)
        self.assertTrue(catalog["reference_review"]["audit_error_codes"])
        self.assertFalse(catalog["reference_review"]["ordinary_available"])
        self.assertTrue(catalog["reference_note"])

    def test_revision_requires_a_new_rank_for_a_comparison_model(self):
        from pgs_support import calibrated
        from scholion import pgs_validation
        primary = calibrated({"pgs_id": "PGS999998", "term": "synthetic", "reliable": True})
        alternative = calibrated({"pgs_id": "PGS999999", "reliable": True, "percentile": 65})
        primary["models"] = {"comparison_rows": [alternative]}
        with patch.object(review, "issue", side_effect=lambda r: "reference_revision_changed"
                          if r["pgs_id"] == alternative["pgs_id"] else None):
            status = pgs_validation.recalculation_status([primary])
            self.assertEqual(status["reason"], "reference_revision_changed")
            self.assertEqual(status["affected_terms"], ["synthetic"])
            validated = pgs_validation.validate(alternative, stored=True)
            pgs_validation.retain_saved_value(validated)
            self.assertEqual(validated["saved_result"]["value"], 65)
            self.assertTrue(validated["saved_result"]["recalculation_required"])

    def test_quality_exclusion_without_population_keeps_source_review(self):
        from pgs_support import calibrated
        from scholion import pgs_validation
        row = calibrated({"pgs_id": "PGS999998", "term": "synthetic", "reliable": True})
        row.pop("reference_panel_ancestry", None)
        with patch.object(review, "issue", return_value="reference_quality_excluded"), \
                patch("scholion.pgs_reference.has_independent_reference") as independent:
            status = pgs_validation.recalculation_status([row])
        self.assertTrue(status["source_review_required"])
        self.assertFalse(status["required"])
        independent.assert_not_called()

    def test_current_coverage_refusal_without_legacy_fingerprint(self):
        from pgs_support import calibrated
        from scholion import pgs_validation
        row = calibrated({"pgs_id": "PGS999998", "term": "synthetic", "reliable": True})
        with patch.object(review, "issue", return_value="reference_coverage_invalid"), \
                patch.object(pgs_validation, "reference_coverage_issue", return_value=None):
            validated = pgs_validation.validate(row, stored=True)
            self.assertIn("reference_coverage_invalid", validated["calibration"]["reasons"])
            self.assertTrue(pgs_validation.recalculation_status([row])["source_review_required"])

    def test_catalogue_distinguishes_par_review_and_missing_reference(self):
        from scholion import pgs_catalog, i18n
        row = pgs_catalog.record("PGS001248")
        self.assertFalse(row["reference_review"]["sex_reference_review_required"])
        self.assertEqual(row["reference_review"]["matched_rows"]["scores_version"], 4)
        with patch.object(review, "release", return_value={"models": {}}):
            row = pgs_catalog.record("PGS001248")
            self.assertEqual(row["reference"], "cached_quarantine")
            self.assertEqual(row["reference_note"], i18n.t("prs.catalog.reference_absent"))

    def test_affected_old_result_is_held_even_if_mean_happens_to_match(self):
        row = self.row()
        self.assertEqual(review.issue(row), "reference_revision_changed")

    def test_calibration_current_reference_provenance(self):
        row = self.row()
        with patch("scholion.pgs_validation.scoring_verified", return_value=True):
            result = review.calibration(row, "EUR")
        self.assertIsNone(result)
        row = self.with_manifest(row)
        with patch("scholion.pgs_validation.scoring_verified", return_value=True):
            result = review.calibration(row, "EUR")
        self.assertIsNotNone(result)
        self.assertAlmostEqual(result["percentile"], 50.0)
        self.assertTrue(result["reliable"])
        row["reference_validation"] = result["validation"]
        self.assertIsNone(review.issue(row))
        row["reference_validation"]["revision"] = "old"
        self.assertEqual(review.issue(row), "reference_revision_changed")

    def test_additive_legacy_receipt_cannot_validate_a_different_formula(self):
        from scholion.pgs_scoring import DOSAGE_FORMULA
        row = self.with_manifest(self.row())
        self.assertIsNotNone(review.matched_reference(row))
        row["scoring_validation"]["score_formula"] = DOSAGE_FORMULA
        self.assertIsNone(review.matched_reference(row))

    def test_corrected_sex_table_cannot_cover_unreviewed_par_change(self):
        data = review.release()["models"]
        pid = next(pid for pid, row in data.items()
                   if row.get("ordinary") and row.get("sex_specific"))
        record = data[pid]
        group = next(iter(record["ordinary"]))
        curve = record["ordinary"][group]
        row = {"pgs_id": pid, "reference_panel": "1000g",
               "reference_panel_ancestry": group, "reference_mean": curve[0],
               "reference_std": curve[1], "variants_total": record["quality"][2],
               "reference_validation": {"library": "just-prs==0.12.1",
                                        "reference_sex": "all", "reference_x_coding": "copies"}}
        self.assertEqual(review.issue(row), "reference_revision_changed")

    def test_no_recalibration_without_checked_raw_score(self):
        self.assertIsNone(review.calibration(self.row(), "EUR"))

    def test_current_reference_has_no_coverage_over_one(self):
        for row in review.release()["models"].values():
            status, matched, total = row["quality"]
            if matched is not None and total is not None:
                self.assertLessEqual(matched, total)
            for curve in row.get("ordinary", {}).values():
                self.assertTrue(math.isfinite(curve[0]) and curve[1] > 0)

    def test_exact_complete_sum_can_use_new_scale_without_scoring_again(self):
        from scholion.pgs_orientation import ALGORITHM
        from scholion.pgs_scoring import _sha
        pid = next(pid for pid, m in review.release()["models"].items()
                   if m.get("ordinary", {}).get("EUR") and m.get("ordinary_changed")
                   and not m.get("sex_specific") and m["quality"][0] == "ok"
                   and m["quality"][1] == m["quality"][2])
        row = self.row(pid)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "synthetic-model.txt"
            path.write_text("model fixture", encoding="utf-8")
            source = SimpleNamespace(sha256="1" * 64, sample="synthetic")
            total = row["variants_total"]
            row.update(variants_matched=total, scoring_validation={
                "algorithm": ALGORITHM, "genome_build": "GRCh38", "input_sha256": source.sha256,
                "sample": source.sample, "model_sha256": _sha(path), "variants_matched": total,
                "variants_total": total, "absent_positions_imputed": 0})
            with patch("scholion.pgs_validation.scoring_verified", return_value=True), \
                    patch("scholion.pgs_validation.validate", side_effect=lambda r, **_: r):
                self.assertIsNone(review.reuse_complete_score(row, source, path, "GRCh38", "EUR"))
                registry = review.release()
                record = dict(registry["models"][pid])
                record["manifest"] = dict(record["manifest"], scoring_source_sha256=_sha(path))
                record["formula_review"] = {"source_sha256": _sha(path), "formula": "additive_dosage_v1", "reference_compatible": True}
                synthetic = dict(registry, models={pid: record})
                updated = self.with_manifest(row, record)
                updated["scoring_validation"].update(algorithm=ALGORITHM, genome_build="GRCh38",
                    input_sha256=source.sha256, sample=source.sample, absent_positions_imputed=0)
                with patch.object(review, "release", return_value=synthetic):
                    result = review.reuse_complete_score(updated, source, path, "GRCh38", "EUR")
                    self.assertTrue(result["reference_validation"]["score_reused"])
                    for change in ({"sample": "different"}, {"variants_matched": total - 1},
                                   {"absent_positions_imputed": 1}, {"algorithm": "scholion-called-alleles-v3"}):
                        altered = dict(updated, scoring_validation=dict(updated["scoring_validation"], **change))
                        self.assertIsNone(review.reuse_complete_score(altered, source, path, "GRCh38", "EUR"))

    def test_catalogue_and_source_hold_use_current_release(self):
        from scholion import pgs_catalog, pgs_validation
        row = pgs_catalog.record("PGS003429")
        self.assertTrue(row["supported"])
        self.assertIsNone(pgs_validation.source_conflict(row))
        self.assertEqual(review.issue(self.row("PGS003429")), "reference_revision_changed")
        self.assertEqual(row["reference_review"]["revision"], review.release()["_meta"]["reference_revision"])
        result = pgs_catalog.search("PGS000059")
        self.assertEqual(result["snapshot"]["reference_revision"], review.release()["_meta"]["reference_revision"])
        self.assertIn("reference_note", result["items"][0])

    def test_pinned_sidecar_uses_called_sites_and_waits_for_trait_report(self):
        from scholion import prs
        from unittest.mock import Mock
        client = object.__new__(prs._MCP)
        client.timeout = 20
        report = {"rows": [{"pgs_id": "PGS000059"}]}
        client._call = Mock(side_effect=[{"job_id": "synthetic", "status": "running"},
                                        {"job_id": "synthetic", "status": "done", "result": {"reports": [report]}}])
        result = client.call("compute_prs_by_trait", {"vcf_path": "fixture.vcf", "trait_id": "EFO_0001645"})
        self.assertEqual(result, report)
        args = client._call.call_args_list[0].args[1]
        self.assertEqual(args["samples"], ["sample=fixture.vcf"])
        self.assertEqual(args["reference_restoration"], "off")
        self.assertEqual(args["genotype_input_mode"], "all_sites")
        self.assertEqual(client._call.call_args_list[1].args[0], "prs_job_status")

    def test_running_job_envelope_is_not_unwrapped_as_empty_result(self):
        from scholion import prs
        from unittest.mock import Mock
        client = object.__new__(prs._MCP)
        client._id = 0
        client._send = Mock()
        running = {"job_id": "synthetic", "status": "running", "result": None}
        client._read_id = Mock(return_value={"structuredContent": running})
        self.assertEqual(client._call("compute_prs_by_trait", {}), running)

    def test_exact_model_survives_sidecar_parquet_conversion(self):
        import gzip
        from scholion import prs, prs_recompute
        with tempfile.TemporaryDirectory() as tmp, patch.object(prs, "_cache_root", return_value=Path(tmp)):
            old = Path(tmp) / "scores" / "PGS000059_hmPOS_GRCh38.txt.gz"
            old.parent.mkdir()
            with gzip.open(old, "wt", encoding="utf-8") as f:
                f.write("#pgs_id=PGS000059\n#HmPOS_build=GRCh38\n"
                        "hm_chr\thm_pos\teffect_allele\teffect_weight\n1\t1\tG\t0.1\n")
            original = old.read_bytes()
            model = prs_recompute._model_file("PGS000059", "GRCh38", None)
            self.assertNotEqual(model, old)
            self.assertEqual(original, model.read_bytes())
            self.assertEqual(original, old.read_bytes())
            old.unlink()
            self.assertEqual(prs_recompute._model_file("PGS000059", "GRCh38", None), model)
            self.assertEqual(prs._model_build("PGS000059", "GRCh38", require_identity=True)["model_harmonized_build"], "GRCh38")

    def test_reference_change_does_not_report_a_different_alternative_model(self):
        from pgs_support import calibrated
        from scholion.pgs_results import _checked_alternative
        candidate = calibrated({"pgs_id": "PGS999998", "reliable": True,
                                "model_trait_id": "EFO_1", "percentile": 65})
        primary = calibrated({"pgs_id": "PGS999999", "percentile_reliable": False})
        pin = {"pgs_id": primary["pgs_id"], "alternatives": [
            {"pgs_id": candidate["pgs_id"], "trait_id": "EFO_1", "populations": ["EUR"]}]}
        for row in (candidate, primary):
            row["scoring_validation"]["input_vcf"] = "synthetic.vcf"
        with patch.object(review, "issue", side_effect=lambda r: "reference_revision_changed"
                          if r["pgs_id"] == candidate["pgs_id"] else None):
            self.assertFalse(_checked_alternative(candidate, primary, pin, "EUR"))
            self.assertTrue(_checked_alternative(candidate, primary, pin, "EUR", allow_reference_refresh=True))
            candidate["scoring_validation"]["input_sha256"] = "2" * 64
            self.assertFalse(_checked_alternative(candidate, primary, pin, "EUR", allow_reference_refresh=True))

    def test_reference_refresh_targets_only_affected_traits_by_default(self):
        from scholion import core, prs_recompute
        affected = ["synthetic affected trait"]
        with patch.object(core, "prs_results", return_value={"traits": [{}]}), \
                patch.object(prs_recompute, "recalculation_status", return_value={
                    "reason": "reference_revision_changed", "affected_terms": affected}):
            self.assertEqual(prs_recompute._update_selection(None), affected)
            self.assertEqual(prs_recompute._update_selection(["explicit"]), ["explicit"])
        with patch.object(core, "prs_results", return_value={"traits": [{}]}), \
                patch.object(prs_recompute, "recalculation_status", return_value={"reason": "input_changed"}):
            self.assertIsNone(prs_recompute._update_selection(None))

    def test_reference_snapshot_is_shared_only_within_one_reading(self):
        from scholion import core
        first = {"models": {"PGS000059": {"quality": ["ok", 45, 46]}}}
        second = {"models": {"PGS000059": {"quality": ["ok", 44, 46]}}}
        with patch.object(review, "_read_release", side_effect=[first, second]) as load:
            with core.reading_session():
                self.assertEqual(review.model("PGS000059")["quality"], first["models"]["PGS000059"]["quality"])
                self.assertIs(review.release(), first)
                self.assertEqual(load.call_count, 1)
            with core.reading_session():
                self.assertIs(review.release(), second)
                self.assertEqual(load.call_count, 2)


class SplitReferenceDosage(unittest.TestCase):
    def test_reference_only_records_and_duplicate_records(self):
        from scholion.pgs_scoring import dosage
        reference = ("T", ["."], [0, 0])
        self.assertEqual(dosage("T", "G", [reference, ("T", ["G"], [0, 0])]), (2, "carried"))
        self.assertEqual(dosage("T", "G", [reference, ("T", ["G"], [0, 1])]), (None, "conflicting_calls"))
        self.assertEqual(dosage("T", "G", [("T", ["G"], [0, 1])] * 2), (1, "carried"))

    def test_two_distinct_alt_heterozygotes_have_no_ref_copies(self):
        from scholion.pgs_scoring import dosage
        records = [("T", ["G"], [0, 1]), ("T", ["TG"], [0, 1])]
        self.assertEqual(dosage("T", "", records, allow_flip=False), (0, "zero"))
        self.assertEqual(dosage("T", "G", records, allow_flip=False), (0, "zero"))

    def test_one_alt_and_one_reference_call(self):
        from scholion.pgs_scoring import dosage
        self.assertEqual(dosage("T", "", [("T", ["G"], [0, 1]), ("T", ["TG"], [0, 0])],
                                allow_flip=False), (1, "carried"))

    def test_overlapping_or_impossible_split_calls_refused(self):
        from scholion.pgs_scoring import dosage
        for records in (
            [("T", ["G"], [1, 1]), ("T", ["TG"], [0, 1])],
            [("T", ["G"], [0, 1]), ("T", ["G"], [1, 1])],
            [("T", ["G"], [0, 1]), ("T", ["TG"], [None, 1])],
        ):
            self.assertIsNone(dosage("T", "", records, allow_flip=False)[0])

    def test_par_uses_two_called_copies_and_never_imputes_partial_call(self):
        from scholion.pgs_scoring import ScoringVCF
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            vcf = root / "par.vcf"
            vcf.write_text("##fileformat=VCFv4.2\n"
                           "#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tsynthetic\n"
                           "chrX\t10001\t.\tA\tG\t.\tPASS\t.\tGT\t1/1\n"
                           "chrX\t10002\t.\tA\tG\t.\tPASS\t.\tGT\t1\n", encoding="utf-8")
            model = root / "par.txt"
            model.write_text("#HmPOS_build=GRCh38\n"
                             "hm_chr\thm_pos\teffect_allele\tother_allele\teffect_weight\n"
                             "X\t10001\tG\tA\t0.5\nX\t10002\tG\tA\t0.5\n", encoding="utf-8")
            source = ScoringVCF(vcf)
            try:
                result = source.score(model, "GRCh38")
            finally:
                source.close()
            self.assertEqual(result["score"], 1.0)
            self.assertEqual(result["variants_matched"], 1)
            self.assertEqual(result["variants_total"], 2)


if __name__ == "__main__":
    unittest.main()
