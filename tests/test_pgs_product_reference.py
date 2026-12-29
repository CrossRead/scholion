"""A normalized product requires its own reproduced reference, even with full reads."""
import math
import hashlib
import base64
import gzip
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import support  # noqa: F401
from scholion import core, prs_recompute
from scholion.pgs_reference import calibration_for, histogram_percentile
from scholion.pgs_reference_revision import calibration as upstream_calibration
from scholion.pgs_scoring import ScoringVCF, PRODUCT_FORMULA, model_contributions
from scholion.pgs_validation import reference_snapshot, validate


class ProductReference(unittest.TestCase):
    def test_missing_or_ambiguous_weight_columns_are_refused(self):
        from scholion.pgs_scoring import weight_formula, DOSAGE_COLUMNS
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            weight_formula([DOSAGE_COLUMNS[0], 'effect_weight'])
        with self.assertRaisesRegex(ValueError, "Missing"):
            weight_formula(['hm_chr', 'hm_pos'])

    def test_exact_formula_for_each_dose_and_missing_row(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            vcf = root / 'calls.vcf'
            model = root / 'model.txt'
            odds, freq = 1.4, .2
            denominator = (1 - freq + freq * odds) ** 2
            weights = f'{odds / denominator:.12f}'
            model.write_text('#pgs_id=PGS000159\n#genome_build=GRCh38\n#HmPOS_build=GRCh38\n'
                             '#weight_type=Odds Ratio over expected risk\n'
                             'hm_chr\thm_pos\teffect_allele\tother_allele\teffect_weight\tOR\tallelefrequency_effect\n'
                             f'1\t1\tG\tA\t{weights}\t{odds}\t{freq}\n', encoding='utf-8')
            for dose, gt in enumerate(('0/0', '0/1', '1/1', './.')):
                vcf.write_text('##fileformat=VCFv4.2\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSYNTHETIC\n'
                               f'1\t1\t.\tA\tG\t.\tPASS\t.\tGT\t{gt}\n', encoding='utf-8')
                source = ScoringVCF(vcf)
                try:
                    result = source.score(model, 'GRCh38', expected_id='PGS000159')
                finally:
                    source.close()
                witness = result['scoring_validation']
                self.assertEqual(PRODUCT_FORMULA, witness['score_formula'])
                if dose == 3:
                    self.assertFalse(witness['checked'])
                    continue
                self.assertAlmostEqual(math.exp(result['score']), odds ** dose / denominator)
                self.assertTrue(witness['checked'])
                result.update(pgs_id='PGS000159', model_weight_type='Odds Ratio over expected risk')
                self.assertIsNone(upstream_calibration(result, 'EUR'))
                self.assertIsNone(validate(result)['percentile'])
                ref = {'pgs_id': 'PGS000159', 'population': 'EUR', 'panel': 'synthetic',
                       'reference_coordinate_build': 'GRCh38', 'model_original_build': 'GRCh38',
                       'mean': 0.0, 'std': 0.5, 'samples': 200, 'model_variants': 1,
                       'minimum_called_positions': 1, 'estimation': 'normal_mean_sd',
                       'score_formula': PRODUCT_FORMULA, 'model_sha256_by_build': {'GRCh38': witness['model_sha256']},
                       'source': 'https://example.org/public-test', 'validation': 'synthetic',
                       'reference_called_sites_sha256': 'a' * 64, 'reference_sample_list_sha256': 'b' * 64}
                with patch.object(core, '_read_knowledge', side_effect=lambda name: {'references': [ref]}
                                  if name == 'prs_references.json' else {}):
                    scale = calibration_for(result, 'EUR')
                    self.assertIsNotNone(scale)
                    result.update({k: scale[k] for k in ('percentile', 'z_score', 'reference_mean', 'reference_std',
                                                         'reference_panel', 'reference_panel_ancestry')},
                                  percentile_method='reference_panel', percentile_reliable=True,
                                  reference_validation=scale['validation'])
                    result['reference_validation']['snapshot_sha256'] = reference_snapshot(result)
                    self.assertTrue(validate(result, expected_ancestry='EUR')['reliable'])
                    result['reference_validation'].pop('score_formula')
                    self.assertFalse(validate(result)['reliable'])
                    ref.pop('score_formula')
                    self.assertIsNone(calibration_for(result, 'EUR'))

    def test_exact_indel_anchor_bitmap_binds_only_reviewed_rows(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "PGS999999_hmPOS_GRCh38.txt.gz"
            with gzip.open(path, "wt", encoding="utf-8") as stream:
                stream.write("#pgs_id=PGS999999\n#HmPOS_build=GRCh38\n"
                             "hm_chr\thm_pos\teffect_allele\tother_allele\teffect_weight\n"
                             "1\t10\tA\tAT\t0.2\n1\t20\tTAA\tT\t0.3\n")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            bits = b"\x01"
            review = {"pgs_id": "PGS999999", "genome_build": "GRCh38", "model_sha256": digest,
                      "source": "https://example.org", "checked_on": "2026-01-01",
                      "reference_allele_field": "other_allele", "model_rows": 2,
                      "row_bitmap": base64.b64encode(bits).decode(), "row_bitmap_sha256": hashlib.sha256(bits).hexdigest()}
            registry = {"indel_anchor_reviews": [review]}
            with patch.object(core, "_read_knowledge", return_value=registry):
                self.assertEqual({("1", 10): ("AT", "A")},
                                 prs_recompute._reviewed_indel_targets([path], "GRCh38", {("1", 10), ("1", 20)}))
                review["row_bitmap_sha256"] = "0" * 64
                self.assertEqual({}, prs_recompute._reviewed_indel_targets([path], "GRCh38", {("1", 10)}))

    def test_histogram_rank_counts_ties_and_rejects_tampering(self):
        bins = [[-1000, 20], [0, 60], [1000, 20]]
        digest = hashlib.sha256(json.dumps(bins, separators=(",", ":")).encode()).hexdigest()
        reference = {"histogram": bins, "samples": 100, "distribution_sha256": digest}
        self.assertEqual((50.0, digest), histogram_percentile(reference, 0.0))
        self.assertEqual((0.0, digest), histogram_percentile(reference, -1e308))
        self.assertEqual((100.0, digest), histogram_percentile(reference, 1e308))
        self.assertIsNone(histogram_percentile(dict(reference, histogram=[[-1000, 21], [0, 59], [1000, 20]]), 0.0))
        self.assertIsNone(histogram_percentile(dict(reference, samples=99), 0.0))
        for invalid in (dict(reference, samples=0), dict(reference, histogram=[]),
                        dict(reference, histogram=[[0, -1]]), dict(reference, histogram=[[0, 50], [0, 50]])):
            with self.subTest(reference=invalid):
                self.assertIsNone(histogram_percentile(invalid, 0.0))

    def test_inheritance_weights_are_distinct_from_the_product_model(self):
        self.assertEqual(((0.0, 0.3, 0.3), 0.3),
                         model_contributions({"effect_weight": "0.3", "is_dominant": "true"}))
        self.assertEqual(((0.0, 0.0, 0.3), 0.3),
                         model_contributions({"effect_weight": "0.3", "is_recessive": "true"}))
        with self.assertRaisesRegex(ValueError, "Conflicting inheritance modes"):
            model_contributions({"effect_weight": "0.3", "is_dominant": "true", "is_recessive": "true"})
        with self.assertRaisesRegex(ValueError, "joint-genotype"):
            model_contributions({"effect_weight": "0.3", "is_interaction": "true"})

    def test_scoring_targets_refuse_missing_non_primary_and_invalid_coordinates(self):
        from scholion.pgs_scoring import model_coordinate
        self.assertEqual((None, "missing_coordinate"), model_coordinate({"hm_chr": "1"}, "synthetic"))
        self.assertEqual((None, "non_primary_contig"), model_coordinate(
            {"hm_chr": "GL000220.1", "hm_pos": "10"}, "synthetic"))
        with self.assertRaisesRegex(ValueError, "invalid model coordinate"):
            model_coordinate({"hm_chr": "1", "hm_pos": "0"}, "synthetic")

    def test_unknown_product_header_and_missing_columns_are_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            vcf = root / "calls.vcf"
            vcf.write_text("##fileformat=VCFv4.2\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSYNTHETIC\n"
                           "1\t1\t.\tA\tG\t.\tPASS\t.\tGT\t0/1\n", encoding="utf-8")
            model = root / "model.txt"
            source = ScoringVCF(vcf)
            self.addCleanup(source.close)
            for content, reason in (
                    ("#pgs_id=PGS999999\n#weight_type=Odds Ratio over expected risk\n#HmPOS_build=GRCh38\n"
                     "hm_chr\thm_pos\teffect_allele\n", "Unreviewed product score formula"),
                    ("#pgs_id=PGS999999\n#HmPOS_build=GRCh38\nhm_chr\thm_pos\n", "Missing harmonized scoring columns")):
                with self.subTest(reason=reason):
                    model.write_text(content, encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, reason):
                        source.score(model, "GRCh38", expected_id="PGS999999")

    def test_invalid_source_parameters_are_refused(self):
        for row in ({'OR': '1.4', 'allelefrequency_effect': '.2', 'effect_weight': '1.4'},
                    {'OR': '0', 'allelefrequency_effect': '.2', 'effect_weight': '0'},
                    {'OR': '1.4', 'allelefrequency_effect': '1.1', 'effect_weight': '1'}):
            with self.subTest(row=row), self.assertRaises(ValueError):
                model_contributions(row, product=True)
