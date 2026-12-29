"""An exact reference subset and the directional, ploidy and provenance gates."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import support  # noqa: F401
from scholion import pgs_manifest as manifest, pgs_reference_revision as revision
from scholion.pgs_scoring import ScoringVCF, _sha
from scholion.pgs_validation import validate, reference_snapshot


class Manifest(unittest.TestCase):
    pid = 'PGS999999'

    def test_model_cache_paths_validate_every_entry_point(self):
        from scholion import prs, prs_recompute

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            cache = root / 'cache'
            cache.mkdir()
            with patch.object(prs, '_cache_root', return_value=cache):
                expected = cache / 'scholion-models' / 'PGS000001_hmPOS_GRCh38.txt.gz'
                self.assertEqual(prs._model_path('PGS000001', 'GRCh38'), expected)
                for model, build in (('../PGS000001', 'GRCh38'), ('/PGS000001', 'GRCh38'),
                                     ('PGS000001', '../GRCh38'), ('PGS１２３', 'GRCh38')):
                    with self.subTest(model=model, build=build):
                        with self.assertRaises(ValueError):
                            prs._model_path(model, build)
                        with self.assertRaises(ValueError):
                            prs_recompute._model_file(model, build, None)
                outside = root / 'outside'
                outside.mkdir()
                try:
                    (cache / 'scholion-models').symlink_to(outside, target_is_directory=True)
                except OSError as error:
                    self.skipTest(str(error))
                with self.assertRaises(ValueError):
                    prs._model_path('PGS000001', 'GRCh38')
                with self.assertRaises(ValueError):
                    prs_recompute._model_file('PGS000001', 'GRCh38', None)
                self.assertEqual([], list(outside.iterdir()))
                (cache / 'scholion-models').unlink()
                expected.parent.mkdir()
                foreign_file = outside / 'model.txt.gz'
                foreign_file.write_bytes(b'synthetic')
                expected.symlink_to(foreign_file)
                with self.assertRaises(ValueError):
                    prs._model_path('PGS000001', 'GRCh38')
                expected.unlink()
                legacy = cache / 'scores'
                legacy.mkdir()
                (legacy / expected.name).symlink_to(foreign_file)
                with self.assertRaises(ValueError):
                    prs._model_path('PGS000001', 'GRCh38')
                (expected.parent / 'history').symlink_to(outside, target_is_directory=True)
                with self.assertRaises(ValueError):
                    prs._cache_child(expected.parent, 'history', 'model.txt.gz')

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.model = model = root / 'model.txt'
        self.vcf = root / 'calls.vcf'
        model.write_text(f'#pgs_id={self.pid}\n#HmPOS_build=GRCh38\n#genome_build=GRCh37\n'
                         'hm_chr\thm_pos\teffect_allele\tother_allele\teffect_weight\n'
                         '1\t1\tT\tC\t0.2\n1\t2\tC\tA\t0.4\n1\t3\tG\tA\t0.01\n', encoding='utf-8')
        self.vcf.write_text('##fileformat=VCFv4.2\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSYNTHETIC\n'
                            '1\t1\t.\tA\tG\t50\tPASS\t.\tGT\t0/1\n'
                            '1\t2\t.\tC\tA,T\t50\tPASS\t.\tGT\t1/2\n'
                            '1\t3\t.\tA\tG\t50\tPASS\t.\tGT\t0/1\n', encoding='utf-8')
        self.manifest = {'sha256': 'a' * 64, 'scoring_file_sha256': 'b' * 64, 'scoring_source_sha256': _sha(model),
                         'matched_rows_version': 2, 'scores_version': 4, 'variants_strand_flipped': 1,
                         'n_rows': 3, 'just_prs_version': '0.12.5', 'just_prs_commit': 'c' * 40,
                         'path_in_repo': f'data/matched_rows/1000g/{self.pid[:6]}/{self.pid}.parquet', 'bytes': 1}
        self.record = {'quality': ['ok', 2, 3], 'manifest': self.manifest, 'ordinary': {'EUR': [0.2, 0.1, 500, 3]}}
        self.registry = {'_meta': {'reference_revision': 'a' * 40, 'source': 'https://example.test'}, 'models': {self.pid: self.record},
                         'artifacts': {name: {'sha256': 'd' * 64} for name in ('1000g_distributions.parquet', '1000g_quality.parquet', '1000g_distribution_quality_issues.parquet', '1000g_matched_rows_index.parquet')}}
        registry = patch.object(revision, 'release', return_value=self.registry)
        registry.start()
        self.addCleanup(registry.stop)

    def row(self, index, effect, ref, alt, is_alt, weight, *, flipped=False, role='scored'):
        return {'pgs_id': self.pid, 'scoring_row': str(index), 'hm_chr': '1', 'hm_pos': str(index + 1),
                'effect_allele': effect, 'other_allele': '', 'strand_flipped': str(flipped), 'panel_chrom': '1',
                'panel_ref': ref, 'panel_alt': alt, 'effect_is_alt': str(is_alt), 'effect_weight': str(weight), 'role': role}

    def rows(self):
        return [self.row(0, 'T', 'A', 'G', False, 0.2, flipped=True),
                self.row(1, 'C', 'C', 'A', False, 0.4),
                self.row(1, 'C', 'C', 'T', True, -0.4, role='other_alt_subtracted')]

    def score(self, rows=None):
        source = ScoringVCF(self.vcf)
        try:
            result = manifest.score(source, self.model, 'GRCh38', self.pid, self.manifest,
                                    self.rows() if rows is None else rows, self.record['quality'])
        finally:
            source.close()
        return dict(result, pgs_id=self.pid)

    def test_genotype_specific_weight_file_cannot_use_additive_manifest(self):
        self.model.write_text(f"#pgs_id={self.pid}\n#HmPOS_build=GRCh38\n"
                              "hm_chr\thm_pos\teffect_allele\tother_allele\tdosage_0_weight\tdosage_1_weight\tdosage_2_weight\n"
                              "1\t1\tG\tA\t0\t1\t3\n", encoding="utf-8")
        self.manifest["scoring_source_sha256"] = _sha(self.model)
        with self.assertRaisesRegex(manifest.UnsupportedReferenceFormula, "additive effect weight"):
            self.score()
        source = ScoringVCF(self.vcf)
        try:
            local = source.score(self.model, "GRCh38", expected_id=self.pid)
        finally:
            source.close()
        self.assertEqual(1, local["variants_total"])
        self.assertNotIn("matched_reference", local["scoring_validation"])

    def test_genotype_specific_manifest_uses_three_exact_weights_and_quality_bounds(self):
        from scholion.pgs_scoring import DOSAGE_FORMULA
        self.model.write_text(f"#pgs_id={self.pid}\n#HmPOS_build=GRCh38\n"
                              "hm_chr\thm_pos\teffect_allele\tother_allele\tdosage_0_weight\tdosage_1_weight\tdosage_2_weight\n"
                              "1\t1\tG\tA\t-0.1\t0.2\t0.9\n"
                              "1\t3\tG\tA\t0.1\t0.3\t0.6\n", encoding="utf-8")
        self.manifest.update(scoring_source_sha256=_sha(self.model), n_rows=2, variants_strand_flipped=0)
        self.record["quality"] = ["ok", 2, 2]
        rows = [self.row(0, 'G', 'A', 'G', True, 0), self.row(1, 'G', 'A', 'G', True, 0)]
        rows[1]["hm_pos"] = "3"
        for row, weights in zip(rows, [(-0.1, 0.2, 0.9), (0.1, 0.3, 0.6)]):
            del row['effect_weight']
            row.update({f'dosage_{d}_weight': str(w) for d, w in enumerate(weights)})
        result = self.score(rows)
        self.assertAlmostEqual(result['score'], 0.5)
        self.assertEqual(DOSAGE_FORMULA, result['scoring_validation']['matched_reference']['score_formula'])
        self.assertIsNotNone(revision.matched_reference(result))
        self.vcf.write_text(self.vcf.read_text(encoding="utf-8").replace('GT\t0/1\n', 'GT:DP\t0/1:8\n', 1), encoding="utf-8")
        result = self.score(rows)
        self.assertAlmostEqual(result['score'], 0.3)
        proof = result['scoring_validation']['matched_reference']
        self.assertAlmostEqual(proof['missing_score_bounds'][0], 0.2)
        self.assertAlmostEqual(proof['missing_score_bounds'][1], 1.2)
        self.assertEqual(1, result['variants_matched'])
        rows[0]['dosage_1_weight'] = '0.21'
        with self.assertRaisesRegex(ValueError, 'weight differs'):
            self.score(rows)

    def test_omitted_haplotype_is_not_a_complete_original_model(self):
        text = self.model.read_text(encoding="utf-8").replace('effect_weight\n', 'effect_weight\tis_haplotype\n')
        text = text.replace('0.2\n', '0.2\tFalse\n').replace('0.4\n', '0.4\tFalse\n').replace('0.01\n', '0.01\tTrue\n')
        self.model.write_text(text, encoding="utf-8")
        self.manifest['scoring_source_sha256'] = _sha(self.model)
        with self.assertRaisesRegex(manifest.UnsupportedReferenceFormula, 'Original model contains terms'):
            self.score()

    def test_exact_reverse_and_split_site_exclude_unscored_author_row(self):
        result = self.score()
        self.assertAlmostEqual(result['score'], 0.2)
        self.assertEqual(result['variants_matched'], 2)
        self.assertEqual(result['variants_total'], 3)
        self.assertEqual(result['scoring_validation']['matched_reference']['manifest_records'], 3)
        self.assertGreater(result['weight_mass_coverage'], 0.9)
        self.assertIsNotNone(revision.matched_reference(result))
        result['scoring_validation']['matched_reference']['sha256'] = '0' * 64
        self.assertIsNone(revision.matched_reference(result))

    def test_wrong_alleles_weights_or_row_count_are_refused(self):
        for change in ({'panel_ref': 'T'}, {'effect_weight': '0.3'}, {'scoring_row': '2'}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                rows = self.rows()
                rows[0].update(change)
                self.score(rows)
        with self.assertRaises(ValueError):
            self.score(self.rows()[:2])

    def test_missing_position_has_bounds_without_imputing_reference(self):
        self.vcf.write_text(self.vcf.read_text(encoding="utf-8").replace('1\t1\t.\tA\tG\t50\tPASS\t.\tGT\t0/1\n', ''), encoding="utf-8")
        result = self.score()
        proof = result['scoring_validation']['matched_reference']
        self.assertAlmostEqual(proof['missing_score_bounds'][0], 0.0)
        self.assertAlmostEqual(proof['missing_score_bounds'][1], 0.4)
        self.assertEqual(result['scoring_validation']['absent_positions_imputed'], 0)
        self.assertEqual(proof['read_records'], 2)

    def test_exact_witness_withdraws_stale_scale_and_detects_tampering(self):
        self.record['quality'] = ['ok', 3, 3]
        self.manifest['n_rows'] = 4
        rows = self.rows() + [self.row(2, 'G', 'A', 'G', True, 0.01)]
        result = self.score(rows)
        calibration = revision.calibration(result, 'EUR')
        self.assertIsNotNone(calibration)
        self.assertTrue(calibration['reliable'])
        for name in ('percentile', 'z_score', 'reference_mean', 'reference_std', 'reference_panel', 'reference_panel_ancestry'):
            result[name] = calibration[name]
        result['percentile_method'] = calibration['method']
        result['percentile_reliable'] = True
        result['reference_validation'] = dict(calibration['validation'], snapshot_sha256=reference_snapshot(result))
        self.assertTrue(validate(result)['reliable'])
        result['reference_validation']['personal_matched_rows_sha256'] = '0' * 64
        self.assertFalse(validate(result)['reliable'])

    def test_haploid_genotype_and_par_are_distinct(self):
        self.assertEqual(manifest._ploidy('X', 10001, 'male'), (2, False))
        self.assertEqual(manifest._ploidy('X', 5000000, 'male'), (1, True))
        self.assertEqual(manifest._ploidy('X', 5000000, 'female'), (2, True))
        self.assertEqual(manifest._panel_dosage('A', 'G', [('A', ['G'], [1])], 1), (1, 'read'))
        self.assertEqual(manifest._panel_dosage('A', 'G', [('A', ['G'], [1, 1])], 1)[0], None)

    def test_other_complete_snp_is_zero_only_for_the_exact_anchor(self):
        records = [('A', ['T'], [0, 1])]
        self.assertEqual(manifest._panel_dosage('A', 'G', records, 2, allow_other_snp=True)[0], 0)
        self.assertIsNone(manifest._panel_dosage('A', 'G', records, 2)[0])
        self.assertIsNone(manifest._panel_dosage('A', 'G', records + [('A', ['C'], [0, 1])], 2, allow_other_snp=True)[0])

    def test_unknown_alt_does_not_count_as_reference_effect(self):
        self.vcf.write_text(self.vcf.read_text(encoding="utf-8").replace('C\tA,T\t50\tPASS\t.\tGT\t1/2', 'C\tA,G\t50\tPASS\t.\tGT\t1/2'), encoding="utf-8")
        result = self.score()
        self.assertEqual(result['scoring_validation']['counts']['unsupported_personal_alt'], 2)
        self.assertEqual(result['variants_matched'], 1)

    def test_palindrome_requires_direction_or_invariant_contribution(self):
        original = {'hm_chr': '1', 'hm_pos': '1', 'effect_allele': 'A', 'other_allele': 'T'}
        from scholion.pgs_orientation import ModelOrientation
        review = ModelOrientation('a' * 64, 'GRCh38', self.pid)
        entry = manifest._entry(self.row(0, 'A', 'T', 'A', True, 0.2), original, self.pid, 0.2, review, 0)
        self.assertTrue(entry[4])
        self.assertFalse(entry[-1])

    def test_pinned_cache_checks_hash_and_refuses_tampering_offline(self):
        import hashlib
        self.manifest['sha256'] = hashlib.sha256(b'public fixture').hexdigest()
        self.manifest['bytes'] = len(b'public fixture')
        path = self.model.parent / 'scholion-manifests' / ('a' * 40) / (self.pid + '.parquet')
        path.parent.mkdir(parents=True)
        path.write_bytes(b'public fixture')
        self.assertEqual(manifest.local_file(self.pid, self.manifest, self.model.parent), path)
        path.write_bytes(b'public corrupt')
        with self.assertRaisesRegex(ValueError, 'unavailable offline'):
            manifest.local_file(self.pid, self.manifest, self.model.parent)

    def test_manifest_rejects_invalid_revision_before_download(self):
        self.registry['_meta']['reference_revision'] = '../other-reference'
        with patch.object(manifest, 'download_public') as download:
            with self.assertRaisesRegex(ValueError, 'Invalid PGS reference revision'):
                manifest.local_file(self.pid, self.manifest, self.model.parent)
            download.assert_not_called()
        self.assertFalse((self.model.parent / 'scholion-manifests').exists())

    def test_manifest_rejects_invalid_model_and_repository_path_before_io(self):
        with patch.object(manifest, 'download_public') as download:
            for pid in ('../PGS000001', 'PGS１２３４５６', 'PGS999999/elsewhere'):
                with self.subTest(pid=pid):
                    with self.assertRaisesRegex(ValueError, 'Invalid PGS manifest ID'):
                        manifest.local_file(pid, self.manifest, self.model.parent)
            incorrect = dict(self.manifest, path_in_repo='data/../another.parquet')
            with self.assertRaisesRegex(ValueError, 'path does not match'):
                manifest.local_file(self.pid, incorrect, self.model.parent)
            download.assert_not_called()
        self.assertFalse((self.model.parent / 'scholion-manifests').exists())

    def test_manifest_rejects_outside_cache_symlink(self):
        root = self.model.parent.resolve()
        cache = root / 'cache'
        outside = root / 'outside'
        cache.mkdir()
        outside.mkdir()
        try:
            (cache / 'scholion-manifests').symlink_to(outside, target_is_directory=True)
        except OSError as error:
            self.skipTest(str(error))
        with patch.object(manifest, 'download_public') as download:
            with self.assertRaisesRegex(ValueError, 'outside the configured cache'):
                manifest.local_file(self.pid, self.manifest, cache)
            download.assert_not_called()
        self.assertEqual(list(outside.iterdir()), [])

    def test_manifest_download_rejects_same_size_corruption(self):
        import hashlib

        payload = b'checked manifest'
        corrupted = b'changed manifest'
        self.assertEqual(len(payload), len(corrupted))
        self.manifest.update(bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest())

        def download(url, output, check, expected_size):
            self.assertEqual(expected_size, len(payload))
            output.write(corrupted)

        with patch.object(manifest.net, 'offline', return_value=False), \
                patch.object(manifest, 'download_public', side_effect=download):
            with self.assertRaisesRegex(ValueError, 'Reference manifest checksum mismatch'):
                manifest.local_file(self.pid, self.manifest, self.model.parent)
        cache = self.model.parent / 'scholion-manifests' / ('a' * 40)
        self.assertEqual(list(cache.iterdir()), [])

    def test_targeted_manifest_missing_scan_ignores_outside_rows(self):
        from contextlib import contextmanager
        @contextmanager
        def decoded(_path, _receipt, _check=None, *, preparation=False):
            yield iter(self.rows())
        self.vcf.write_text(self.vcf.read_text(encoding="utf-8").replace('1\t1\t.\tA\tG\t50\tPASS\t.\tGT\t0/1\n', '').replace('1\t3\t.\tA\tG\t50\tPASS\t.\tGT\t0/1\n', ''), encoding="utf-8")
        source = ScoringVCF(self.vcf)
        try:
            with patch.object(manifest, 'local_file', return_value=self.model), patch.object(manifest, 'decoded', side_effect=decoded):
                self.assertEqual(manifest.missing_targets(source, self.model, 'GRCh38', self.pid, self.model.parent), {('1', 1)})
                result = manifest.score_model(source, self.model, 'GRCh38', self.pid, self.model.parent)
                self.assertEqual(result['variants_matched'], 1)
        finally:
            source.close()

    def test_complete_exact_manifest_witness_does_not_require_new_preparation(self):
        from scholion.prs_recompute import _complete_preparation_witness
        from scholion.pgs_orientation import ModelOrientation
        row = self.score()
        witness = row["scoring_validation"]
        digest = _sha(self.model)
        review = ModelOrientation(digest, "GRCh38", self.pid)
        args = (witness["input_sha256"], witness["sample"], "GRCh38", digest, self.manifest, review, None)
        self.assertEqual(witness["matched_reference"]["read_records"], self.manifest["n_rows"])
        self.assertTrue(_complete_preparation_witness(row, *args))
        row["scoring_validation"]["matched_reference"]["read_records"] -= 1
        self.assertFalse(_complete_preparation_witness(row, *args))
        row = self.score()
        row["scoring_validation"]["matched_reference"]["sha256"] = "0" * 64
        self.assertFalse(_complete_preparation_witness(row, *args))

    def test_previous_comparison_values_survive_reference_change(self):
        from scholion.pgs_results import _historical_models
        from scholion.pgs_validation import annotate_model_history
        old = {'pgs_id': self.pid, 'percentile': 70, 'reliable': True, 'reference_validation': {'revision': 'old'},
               'models': {'comparison_rows': [{'pgs_id': 'PGS999998', 'percentile': 85, 'percentile_reliable': True, 'reference_validation': {'revision': 'old'}}]}}
        new = {'pgs_id': self.pid, 'percentile': 60, 'reliable': True, 'reference_validation': {'revision': 'new'}}
        new['model_history'] = _historical_models(old, new, '2026-01-01')
        self.assertEqual(len(new['model_history']), 2)
        annotate_model_history(new)
        self.assertTrue(all(item.get('note') for item in new['model_history']))
        self.assertEqual(len(_historical_models(dict(old, model_history=new['model_history']), new, '2026-01-02')), 2)

    def test_cross_build_requires_exact_original_rows_and_mapped_alleles(self):
        rows = self.rows()
        base = self.model.read_text(encoding="utf-8").splitlines()
        base[3] = 'rsID\t' + base[3]
        for i in range(4, len(base)):
            base[i] = f'rs{i}\t' + base[i]
        self.model.write_text('\n'.join(base) + '\n', encoding="utf-8")
        self.manifest['scoring_source_sha256'] = _sha(self.model)
        local = self.model.with_name('model37.txt')
        mapped = list(base)
        mapped[1] = '#HmPOS_build=GRCh37'
        for index in range(4, len(mapped)):
            fields = mapped[index].split('\t'); fields[2] = str(int(fields[2]) + 100); mapped[index] = '\t'.join(fields)
        local.write_text('\n'.join(mapped) + '\n', encoding="utf-8")
        vcf = self.vcf.read_text(encoding="utf-8")
        for pos in (1, 2, 3):
            vcf = vcf.replace(f'1\t{pos}\t.', f'1\t{pos + 100}\t.')
        self.vcf.write_text(vcf, encoding="utf-8")
        source = ScoringVCF(self.vcf)
        try:
            result = manifest.score(source, local, 'GRCh37', self.pid, self.manifest, rows, self.record['quality'], reference_model=self.model)
            result['pgs_id'] = self.pid
            self.assertAlmostEqual(result['score'], 0.2)
            self.assertEqual(result['scoring_validation']['model_sha256'], _sha(local))
            self.assertIsNotNone(revision.matched_reference(result))
            local.write_text(local.read_text(encoding="utf-8").replace('0.2', '0.3'), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, 'Cross-build original scoring row differs'):
                manifest.score(source, local, 'GRCh37', self.pid, self.manifest, rows, self.record['quality'], reference_model=self.model)
        finally:
            source.close()

    def test_download_size_digest_and_atomic_cache(self):
        import hashlib
        import io
        payload = b'public manifest'
        self.manifest.update(bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest())
        with patch.object(manifest.net, 'offline', return_value=False), patch.object(manifest.urllib.request, 'urlopen', return_value=io.BytesIO(payload)) as fetch:
            path = manifest.local_file(self.pid, self.manifest, self.model.parent)
            self.assertEqual(path.read_bytes(), payload)
            self.assertIn('resolve/' + 'a' * 40, fetch.call_args.args[0].full_url)
        path.unlink()
        with patch.object(manifest.net, 'offline', return_value=False), patch.object(manifest.urllib.request, 'urlopen', return_value=io.BytesIO(payload + b'x')):
            with self.assertRaisesRegex(ValueError, 'size mismatch'):
                manifest.local_file(self.pid, self.manifest, self.model.parent)
        self.assertFalse(path.exists())

    def test_decoder_is_local_and_checked_before_use(self):
        archive = self.model.with_name('public.parquet'); archive.write_bytes(b'fixture')
        self.manifest['sha256'] = _sha(archive)
        code = 'import sys; open(sys.argv[2], "w").write("scoring_row\\n1\\n")'
        with patch.object(manifest, '_DECODER', code), patch.object(manifest.importlib.util, 'find_spec', return_value=True), \
                patch.object(manifest, '_native_reader', return_value=None):
            with manifest.decoded(archive, self.manifest) as rows:
                self.assertEqual(list(rows), [{'scoring_row': '1'}])
            self.manifest['sha256'] = '0' * 64
            with self.assertRaisesRegex(ValueError, 'changed while decoding'):
                with manifest.decoded(archive, self.manifest):
                    self.fail('Tampered manifest was accepted')

    def test_native_parquet_batches_match_the_isolated_decoder(self):
        try:
            import pyarrow as pa
            import pyarrow.parquet as pq
        except ImportError:
            self.skipTest("optional PyArrow is unavailable")
        archive = self.model.with_name("exact.parquet")
        row = dict(pgs_id=self.pid, scoring_row=0, hm_chr="1", hm_pos=10,
                   effect_allele="A", other_allele=None, strand_flipped=False,
                   panel_chrom="1", panel_ref="G", panel_alt="A", effect_is_alt=True,
                   effect_weight=0.125, role="scored")
        pq.write_table(pa.Table.from_pylist([row, {**row, "scoring_row": 1}]), archive)
        receipt = dict(self.manifest, sha256=_sha(archive))
        with manifest.decoded(archive, receipt) as rows:
            direct = list(rows)
        with patch.object(manifest, "_native_reader", return_value=None):
            with manifest.decoded(archive, receipt) as rows:
                isolated = list(rows)
        self.assertEqual(direct, isolated)
        expected = [{key: row[key] for key in manifest._PREPARATION_COLUMNS} for row in direct]
        for native in (True, False):
            from contextlib import nullcontext
            context = nullcontext() if native else patch.object(manifest, "_native_reader", return_value=None)
            with context, manifest.decoded(archive, receipt, preparation=True) as rows:
                self.assertEqual(list(rows), expected)
        with self.assertRaisesRegex(ValueError, "changed while decoding"):
            with manifest.decoded(archive, dict(receipt, sha256="0" * 64)):
                self.fail("unverified public manifest was accepted")

    def test_explicit_recalculation_refreshes_the_checked_model_file(self):
        import gzip
        import hashlib
        import io
        from scholion import prs, prs_recompute
        cache = self.model.parent / 'cache'; modeldir = cache / 'scholion-models'; modeldir.mkdir(parents=True)
        old = modeldir / f'{self.pid}_hmPOS_GRCh38.txt.gz'
        old.write_bytes(gzip.compress(self.model.read_bytes() + b'\n'))
        old_hash = _sha(old)
        newer = gzip.compress(self.model.read_bytes())
        self.manifest['scoring_source_sha256'] = hashlib.sha256(newer).hexdigest()
        with patch.object(prs, '_cache_root', return_value=cache), patch.object(manifest.net, 'offline', return_value=False), patch.object(manifest.urllib.request, 'urlopen', return_value=io.BytesIO(newer)):
            self.assertEqual(prs_recompute._model_file(self.pid, 'GRCh38', None), old)
        self.assertEqual(old.read_bytes(), newer)
        self.assertEqual(_sha(modeldir / 'history' / f'{self.pid}_GRCh38_{old_hash}.txt.gz'), old_hash)

    def test_missing_weight_range_crossing_a_screening_band_is_explained(self):
        from scholion.pgs_validation import refusal_note
        self.record['quality'] = ['ok', 3, 3]
        self.manifest['n_rows'] = 4
        rows = self.rows() + [self.row(2, 'G', 'A', 'G', True, 0.01)]
        result = self.score(rows)
        result['scoring_validation']['matched_reference']['missing_score_bounds'] = [0.0, 0.4]
        cal = revision.calibration(result, 'EUR')
        self.assertFalse(cal['reliable'])
        for name in ('percentile', 'z_score', 'reference_mean', 'reference_std', 'reference_panel', 'reference_panel_ancestry'):
            result[name] = cal[name]
        result['percentile_method'] = cal['method']
        result['reference_validation'] = dict(cal['validation'], snapshot_sha256=reference_snapshot(result))
        validated = validate(result)
        self.assertIn('reference_missing_contribution', validated['calibration']['reasons'])
        self.assertIsNone(validated['percentile'])
        self.assertIn('P', refusal_note(validated))

    def test_failed_manifest_attempt_and_unverified_ploidy_have_explicit_reasons(self):
        from scholion.pgs_validation import recalculation_status
        result = self.score()
        for status in ('unavailable', 'source_mismatch', 'build_mismatch', 'formula_mismatch'):
            with self.subTest(status=status):
                row = dict(result, term='Synthetic', reference_manifest_attempt={'status': status, 'revision': 'a' * 40})
                self.assertIn('reference_manifest_' + status, validate(row)['calibration']['reasons'])
                check = recalculation_status([row], 'EUR')
                self.assertFalse(check['required'])
                self.assertTrue(check['source_review_required'])
        # A new upstream release may replace an incompatible formula's reference.
        for status in ('unavailable', 'formula_mismatch'):
            changed = dict(result, term='Synthetic', reference_manifest_attempt={'status': status, 'revision': 'b' * 40})
            check = recalculation_status([changed], 'EUR')
            self.assertTrue(check['required'])
            self.assertEqual('reference_revision_changed', check['reason'])
        result['scoring_validation']['matched_reference']['sex_ploidy_unverified'] = 1
        self.assertIn('reference_sex_ploidy_unverified', validate(result)['calibration']['reasons'])

    def test_reference_note_reports_manifest_and_uncertainty(self):
        from scholion.engine.prs_quality import _annotate_prs_calibration
        from scholion.i18n import t
        for bounds in ([50.0, 50.0], [45.0, 55.0]):
            row = {'reliable': True, 'calibration': {'reasons': []},
                   'reference_validation': {'matched_rows_sha256': 'a' * 64, 'missing_percentile_bounds': bounds},
                   'scoring_validation': {'matched_reference': {'read_records': 8, 'manifest_records': 9, 'strand_flipped': 2}}}
            _annotate_prs_calibration(row)
            self.assertIn(t('prs.reference.manifest_counts', read=8, total=9, flips=2), row['reference_note'])

    def test_sex_specific_curve_is_bound_to_explicit_ploidy_and_profile(self):
        self.model.write_text(f'#pgs_id={self.pid}\n#HmPOS_build=GRCh38\n#genome_build=GRCh38\nhm_chr\thm_pos\teffect_allele\tother_allele\teffect_weight\nX\t5000000\tG\tA\t0.2\n', encoding="utf-8")
        self.vcf.write_text('##fileformat=VCFv4.2\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSYNTHETIC\nX\t5000000\t.\tA\tG\t50\tPASS\t.\tGT\t1\n', encoding="utf-8")
        source = ScoringVCF(self.vcf)
        self.manifest.update(scoring_source_sha256=_sha(self.model), n_rows=1, variants_strand_flipped=0)
        self.record['quality'] = ['ok', 1, 1]
        row = dict(self.row(0, 'G', 'A', 'G', True, 0.2), hm_chr='X', hm_pos='5000000', panel_chrom='X')
        self.registry['artifacts']['1000g_distributions_by_sex.parquet'] = {'sha256': 'e' * 64}
        try:
            with patch('scholion.core.profile_sex', return_value='male'):
                scored = manifest.score(source, self.model, 'GRCh38', self.pid, self.manifest, [row], self.record['quality'])
                scored['pgs_id'] = self.pid
                self.assertAlmostEqual(scored['score'], 0.2)
                with patch('scholion.core._read_json', return_value={'models': {self.pid: {'EUR': {'male/copies': [0.2, 0.1, 500]}}}}):
                    with patch('scholion.pgs_validation.scoring_verified', return_value=True):
                        cal = revision.calibration(scored, 'EUR')
                    self.assertEqual(cal['validation']['reference_sex'], 'male')
                    for key in ('percentile', 'z_score', 'reference_mean', 'reference_std', 'reference_panel', 'reference_panel_ancestry'):
                        scored[key] = cal[key]
                    scored['reference_validation'] = cal['validation']
                    self.assertIsNone(revision.issue(scored))
                with patch('scholion.core.profile_sex', return_value='female'):
                    self.assertEqual(revision.issue(scored), 'reference_revision_changed')
                    self.assertIsNone(revision.calibration(scored, 'EUR'))
        finally:
            source.close()

    def test_haploid_scale_requires_an_explicit_read_and_bounds_unread_duplicate_calls(self):
        self.model.write_text(f"#pgs_id={self.pid}\n#HmPOS_build=GRCh38\n#genome_build=GRCh38\nhm_chr\thm_pos\teffect_allele\tother_allele\teffect_weight\nX\t5000000\tG\tA\t0.2\nX\t5000001\tG\tA\t0.1\n", encoding="utf-8")
        self.manifest.update(scoring_source_sha256=_sha(self.model), n_rows=2, variants_strand_flipped=0)
        self.record["quality"] = ["ok", 2, 2]
        rows = [dict(self.row(0, "G", "A", "G", True, 0.2), hm_chr="X", hm_pos="5000000", panel_chrom="X"),
                dict(self.row(1, "G", "A", "G", True, 0.1), hm_chr="X", hm_pos="5000001", panel_chrom="X")]
        header = "##fileformat=VCFv4.2\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSYNTHETIC\n"
        for first, second, unread, unverified in (("1", "0/0", 1, 0), ("0/0", "1/1", 2, 1), ("1", "0/1", 0, 1)):
            with self.subTest(first=first,second=second):
                self.vcf.write_text(header + f"X\t5000000\t.\tA\tG\t50\tPASS\t.\tGT\t{first}\nX\t5000001\t.\tA\tG\t50\tPASS\t.\tGT\t{second}\n", encoding="utf-8")
                with patch("scholion.core.profile_sex", return_value="male"):
                    result = self.score(rows)
                proof = result["scoring_validation"]["matched_reference"]
                self.assertEqual(result["scoring_validation"]["counts"].get("sex_ploidy_unread", 0), unread)
                self.assertEqual(proof["sex_ploidy_unverified"], unverified)
                if first == "1" and second == "0/0":
                    self.assertEqual(result["variants_matched"], 1)
                    self.assertAlmostEqual(result["score"], 0.2)
                    self.assertAlmostEqual(proof["missing_score_bounds"][1], 0.3)

    def test_reference_par_chromosomes_map_to_diploid_x_calls(self):
        model = self.model.read_text(encoding="utf-8").replace("1\t1\tT\tC", "X\t20000\tT\tC")
        self.model.write_text(model, encoding="utf-8")
        self.vcf.write_text(self.vcf.read_text(encoding="utf-8").replace("1\t1\t.\tA\tG", "X\t20000\t.\tA\tG"), encoding="utf-8")
        self.manifest["scoring_source_sha256"] = _sha(self.model)
        rows = self.rows()
        rows[0].update(hm_chr="X", hm_pos="20000", panel_chrom="PAR1")
        with patch("scholion.core.profile_sex", return_value="male"):
            result = self.score(rows)
        self.assertAlmostEqual(result["score"], 0.2)
        self.assertEqual(result["scoring_validation"]["matched_reference"]["sex_records"], 0)
        self.assertEqual(result["variants_matched"], 2)
        self.assertEqual(manifest._reference_coordinate({"hm_chr":"X", "hm_pos":"155701383", "panel_chrom":"PAR2"}), ("X", "155701383"))
        for change in ({"panel_chrom":"PAR2"}, {"hm_chr":"Y"}, {"hm_pos":"10000"}, {"panel_chrom":"2"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                manifest._reference_coordinate(dict(rows[0], **change))

    def test_male_x_diploid_homozygote_is_a_recall_target_but_heterozygote_is_not(self):
        from contextlib import contextmanager
        self.model.write_text(self.model.read_text(encoding="utf-8").replace("1\t1\tT\tC", "X\t5000000\tT\tC"), encoding="utf-8")
        self.manifest["scoring_source_sha256"] = _sha(self.model)
        rows = self.rows()
        rows[0].update(hm_chr="X", hm_pos="5000000", panel_chrom="X")
        @contextmanager
        def decoded(_path, _receipt, _check=None, *, preparation=False):
            yield iter(rows)
        base = self.vcf.read_text(encoding="utf-8").replace("1\t1\t.\tA\tG", "X\t5000000\t.\tA\tG")
        for gt, expected in (("0/0", {("X", 5000000)}), ("0/1", set()), ("1", set())):
            with self.subTest(gt=gt):
                self.vcf.write_text(base.replace("X\t5000000\t.\tA\tG\t50\tPASS\t.\tGT\t0/1", f"X\t5000000\t.\tA\tG\t50\tPASS\t.\tGT\t{gt}"), encoding="utf-8")
                source = ScoringVCF(self.vcf)
                try:
                    with patch.object(manifest, "local_file", return_value=self.model), patch.object(manifest, "decoded", side_effect=decoded), patch("scholion.core.profile_sex", return_value="male"):
                        self.assertEqual(manifest.missing_targets(source, self.model, "GRCh38", self.pid, self.model.parent), expected)
                finally:
                    source.close()

    def test_alternate_contig_is_an_unread_contribution_not_a_model_failure(self):
        self.model.write_text(self.model.read_text(encoding="utf-8").replace("1\t1\tT\tC", "1_ALT\t1\tT\tC"), encoding="utf-8")
        self.manifest["scoring_source_sha256"] = _sha(self.model)
        rows = self.rows()
        rows[0].update(hm_chr="1_ALT", panel_chrom="1_ALT")
        result = self.score(rows)
        self.assertEqual(result["variants_matched"], 1)
        self.assertEqual(result["scoring_validation"]["counts"]["non_primary_contig"], 1)
        self.assertEqual(result["scoring_validation"]["matched_reference"]["sex_records"], 0)
        self.assertEqual(result["scoring_validation"]["matched_reference"]["missing_score_bounds"], [0.0, 0.4])

    def test_missing_reference_bounds_cannot_be_substituted(self):
        self.record['quality'] = ['ok', 3, 3]
        self.manifest['n_rows'] = 4
        result = self.score(self.rows() + [self.row(2, 'G', 'A', 'G', True, 0.01)])
        cal = revision.calibration(result, 'EUR')
        for name in ('percentile', 'z_score', 'reference_mean', 'reference_std', 'reference_panel', 'reference_panel_ancestry'):
            result[name] = cal[name]
        result['reference_validation'] = dict(cal['validation'], missing_percentile_bounds=[0.0, 100.0])
        self.assertEqual(revision.issue(result), 'reference_revision_changed')
        result['reference_validation'] = {'checked': True, 'source': 'other'}
        self.assertEqual(revision.issue(result), 'reference_revision_changed')

    def test_missing_download_is_not_retried_but_transient_failure_recovers(self):
        import io
        from urllib.error import HTTPError
        url = 'https://example.test/score'
        with patch.object(manifest.urllib.request, 'urlopen', side_effect=HTTPError(url, 404, '', {}, None)) as fetch:
            with self.assertRaisesRegex(ValueError, 'HTTP 404'):
                manifest.download_public(url, io.BytesIO())
            self.assertEqual(1, fetch.call_count)
        output = io.BytesIO()
        with patch.object(manifest.urllib.request, 'urlopen',
                          side_effect=[HTTPError(url, 503, '', {}, None), io.BytesIO(b'ab')]):
            manifest.download_public(url, output, expected_size=2)
        self.assertEqual(b'ab', output.getvalue())

    def test_partial_http_object_resumes_from_the_exact_byte(self):
        import io
        class Response(io.BytesIO):
            def __init__(self, value, start, end, total):
                super().__init__(value)
                self.status = 206
                self.headers = {'Content-Range': f'bytes {start}-{end}/{total}', 'Content-Length': str(len(value))}
        dst = io.BytesIO()
        with patch.object(manifest.urllib.request, 'urlopen', side_effect=[Response(b'ab', 0, 1, 4), Response(b'cd', 2, 3, 4)]) as fetch:
            manifest.download_public('https://example.test/score', dst, expected_size=4)
            self.assertEqual(dst.getvalue(), b'abcd')
            self.assertEqual(fetch.call_args_list[1].args[0].get_header('Range'), 'bytes=2-')
        with patch.object(manifest.urllib.request, 'urlopen', return_value=Response(b'ab', 1, 2, 4)):
            with self.assertRaisesRegex(ValueError, 'content range'):
                manifest.download_public('https://example.test/score', io.BytesIO(), expected_size=4)

    def test_public_download_restarts_when_server_ignores_range_and_checks_size(self):
        import io

        class Response(io.BytesIO):
            def __init__(self, value, status, headers):
                super().__init__(value)
                self.status, self.headers = status, headers

        partial = Response(b'ab', 206, {'Content-Range': 'bytes 0-1/4'})
        complete = Response(b'abcd', 200, {'Content-Length': '4'})
        output = io.BytesIO()
        callbacks = []
        with patch.object(manifest.urllib.request, 'urlopen', side_effect=[partial, complete]):
            manifest.download_public('https://example.test/score', output, check=lambda: callbacks.append(True), expected_size=4)
        self.assertEqual(b'abcd', output.getvalue())
        self.assertGreaterEqual(len(callbacks), 4)
        wrong = Response(b'ab', 200, {'Content-Length': '2'})
        with patch.object(manifest.urllib.request, 'urlopen', return_value=wrong):
            with self.assertRaisesRegex(ValueError, 'size mismatch'):
                manifest.download_public('https://example.test/score', io.BytesIO(), expected_size=4)
        with patch.object(manifest.urllib.request, 'urlopen', side_effect=OSError('synthetic unavailable')) as fetch:
            with self.assertRaisesRegex(ValueError, 'Incomplete public file download'):
                manifest.download_public('https://example.test/score', io.BytesIO(), check=lambda: callbacks.append(True), expected_size=4)
        self.assertEqual(fetch.call_count, 5)

    def test_partial_gzip_is_not_a_usable_scoring_file(self):
        import gzip
        from scholion.prs_recompute import _complete_model
        path = self.model.with_suffix('.gz'); content = gzip.compress(b'public model' * 100)
        path.write_bytes(content[:-5]); self.assertFalse(_complete_model(path))
        path.write_bytes(content); self.assertTrue(_complete_model(path))
