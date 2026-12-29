"""A real recalculation, not a read-only probe, preserves input and trust boundaries."""
from __future__ import annotations

import gzip
import io
import json
import math
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import support
from scholion import cli, core, pgs_results, prs, prs_recompute, recompute
from scholion.pgs_validation import recalculation_status, scoring_verified
from scholion.prs import _MCP as MCPClient


class Sidecar:
    reference_contract_verified = True
    def call(self, name, args):
        if name == "compute_prs":
            return {"pgs_id": args["pgs_id"], "score": 100, "percentile": 100}
        if name == "percentile":
            score = args["prs_score"]
            return {"percentile": 50 * math.erfc(-score / math.sqrt(2)),
                    "method": "reference_panel", "reliable": True,
                    "reference_mean": 0, "reference_std": 1, "z_score": score,
                    "reference_panel": "synthetic", "reference_panel_ancestry": "EUR"}
        raise AssertionError(name)
    def close(self):
        pass


class Recalculation(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.profile = self.root / 'profile'
        self.profile.mkdir()
        self.addCleanup(support.pin_profile(self.profile))
        self.vcf = self.root / 'calls.vcf'
        self.vcf.write_text('##fileformat=VCFv4.2\n##reference=GRCh38\n'
                            '#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSYNTHETIC\n'
                            '1\t1\t.\tA\tG\t50\tPASS\t.\tGT:DP\t0/1:30\n'
                            '1\t2\t.\tA\t.\t50\tPASS\t.\tGT:DP\t0/0:30\n', encoding='utf-8')
        cache = self.root / 'cache' / 'scholion-models'
        cache.mkdir(parents=True)
        self.model = cache / 'PGS000001_hmPOS_GRCh38.txt.gz'
        with gzip.open(self.model, 'wt', encoding='utf-8') as stream:
            stream.write('#HmPOS_build=GRCh38\n#genome_build=GRCh37\n'
                         'hm_chr\thm_pos\teffect_allele\tother_allele\teffect_weight\n'
                         '1\t1\tG\tA\t0.2\n1\t2\tG\tA\t0.8\n')
        self.old = {'traits': [{'term': 'synthetic', 'label': 'Synthetic',
                               'pgs_id': 'PGS000001', 'percentile': 100, 'reliable': True}]}
        self.path = self.profile / 'prs_results.json'
        self.path.write_text(json.dumps(self.old), encoding='utf-8')
        self.original = self.path.read_bytes()
        for patch in (
            mock.patch.dict(os.environ, {'SCHOLION_PRS_VCF': str(self.vcf), 'PRS_MCP_CACHE_DIR': str(cache.parent)}),
            mock.patch('scholion.pgs_reference_revision.release', return_value={'models': {}, '_meta': {}, 'artifacts': {}}),
            mock.patch.object(prs, '_load_traits', return_value=[{'term': 'synthetic', 'label': 'Synthetic'}]),
            mock.patch.object(prs, '_pinned_models', return_value={'synthetic': {'pgs_id': 'PGS000001'}}),
            mock.patch.object(prs, 'resolve_superpopulation', return_value={'value': 'EUR', 'source': 'stated'}),
            mock.patch.object(prs, '_MCP', return_value=Sidecar()),
            mock.patch.object(prs_recompute.shutil, 'which', return_value='/synthetic/uvx'),
            mock.patch('scholion.genome.vcf_path', return_value=self.vcf),
            mock.patch('scholion.gene_region.bam_path', return_value=None),
            mock.patch('scholion.updates.last_used', return_value=None),
        ):
            patch.start()
            self.addCleanup(patch.stop)
        core.reset_cache()
        self.addCleanup(core.reset_cache)

    def run_calculation(self, **kwargs):
        return prs_recompute.calculate(confirm=True, **kwargs)

    def test_confirmation_is_required_and_reading_starts_no_work(self):
        with mock.patch.object(prs_recompute, '_models') as prepare:
            r = prs_recompute.calculate()
            self.assertEqual('not_confirmed', r['status'])
            prepare.assert_not_called()
        self.assertEqual(self.original, self.path.read_bytes())

    def test_scan_and_score_share_one_private_index_then_discard_it(self):
        from scholion.pgs_scoring import ScoringVCF
        built = []
        def make(*args, **kwargs):
            result = ScoringVCF(*args, **kwargs)
            built.append(Path(result.temp.name))
            return result
        progress = mock.Mock()
        with mock.patch.object(prs_recompute, "ScoringVCF", side_effect=make), \
             mock.patch.object(prs, "ScoringVCF", side_effect=AssertionError("index rebuilt")):
            result = self.run_calculation(progress=progress)
        self.assertTrue(result["ok"], result)
        self.assertEqual(1, len(built))
        self.assertFalse(built[0].exists())
        self.assertTrue(any(not c.args[1] and c.args[2] for c in progress.call_args_list))
        self.assertEqual(0.2, json.loads(self.path.read_bytes())["traits"][0]["score"])

    def test_cancel_during_indexing_preserves_the_original_report(self):
        cancelled = False
        def tick(done, total, item):
            nonlocal cancelled
            if not total:
                cancelled = True
        result = self.run_calculation(progress=tick, stop=lambda: cancelled)
        self.assertEqual("stopped", result["status"])
        self.assertEqual(self.original, self.path.read_bytes())

    def test_new_snapshot_replaces_index_and_same_path_change_aborts(self):
        run = prs_recompute._ScoringRun(None, None)
        self.addCleanup(run.close)
        a = run.get(self.vcf)
        self.assertIs(a, run.get(self.vcf))
        snapshot = self.root / "augmented.vcf"
        snapshot.write_bytes(self.vcf.read_bytes().replace(b'0/1', b'1/1'))
        b = run.get(snapshot)
        self.assertFalse(Path(a.temp.name).exists())
        self.assertEqual([1, 1], b.get("1", "1")[0][2])
        stamp = snapshot.stat()
        replacement = self.root / "replacement"
        replacement.write_bytes(self.vcf.read_bytes())
        os.utime(replacement, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))
        os.replace(replacement, snapshot)
        with self.assertRaises(ValueError):
            run.get(snapshot)

    def test_full_operation_scores_flattens_backs_up_and_does_not_repeat_on_update(self):
        with mock.patch.object(prs_recompute, '_augment') as augment:
            result = self.run_calculation()
            augment.assert_not_called()
        self.assertTrue(result['ok'], result)
        self.assertEqual(self.original, Path(result['backup']).read_bytes())
        stored = json.loads(self.path.read_text(encoding='utf-8'))
        row = stored['traits'][0]
        self.assertAlmostEqual(0.2, row['score'])
        self.assertTrue(row['reliable'], row)
        self.assertNotIn('chosen', row)
        self.assertFalse(recalculation_status(stored['traits'])['required'])
        self.assertEqual(self.old['traits'][0]['percentile'], row['previous_result']['percentile'])
        self.assertFalse(any(s.get('key') == 'scholion prs' for s in recompute.plan(text='')['steps']))

    def test_completed_model_checkpoint_is_reused_without_publishing_partial_report(self):
        stop = False
        original_record = prs_recompute._CompletedScores.record
        def record(cache, row):
            nonlocal stop
            original_record(cache, row)
            stop = True
        with mock.patch.object(prs_recompute._CompletedScores, "record", record):
            first = self.run_calculation(stop=lambda: stop)
        self.assertEqual("stopped", first["status"])
        self.assertEqual(self.original, self.path.read_bytes())
        self.assertTrue((self.profile / ".pgs-completed-scores.json").is_file())
        with mock.patch.object(prs, "_score_row", side_effect=AssertionError("completed model re-scored")):
            second = self.run_calculation()
        self.assertTrue(second["ok"], second)
        self.assertEqual(0.2, json.loads(self.path.read_text(encoding="utf-8"))["traits"][0]["score"])

    def test_verified_result_on_update_needs_no_index_scan_or_scoring(self):
        first = self.run_calculation()
        self.assertTrue(first["ok"], first)
        before = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertFalse(prs_recompute.recalculation_status(before)["required"])
        # Exercise the real release journal across a version update. The
        # current scientific witness, not the previous engine version, wins.
        for version in ("0.7.19", "0.7.20"):
            before["_meta"]["engine"] = version
            self.path.write_text(json.dumps(before), encoding="utf-8")
            core.reset_cache()
            plan = recompute.plan(since=version, prs_only=True)
            self.assertEqual([], plan["steps"])
        with mock.patch.object(prs_recompute, "ScoringVCF", side_effect=AssertionError("existing input re-indexed")), \
             mock.patch.object(prs, "_score_row", side_effect=AssertionError("existing model re-scored")), \
             mock.patch.object(prs_recompute, "_augment", side_effect=AssertionError("BAM read again")):
            second = self.run_calculation()
        self.assertTrue(second["ok"], second)
        self.assertEqual(1, second["reused_traits"])
        after = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(before["traits"][0]["score"], after["traits"][0]["score"])
        self.assertEqual(before["traits"][0]["percentile"], after["traits"][0]["percentile"])

    def test_unavailable_calibration_keeps_scored_diagnostics_and_never_p100(self):
        sidecar = Sidecar()
        original = sidecar.call
        def fallback(name, args):
            if name == 'percentile':
                return {'method': 'auroc_fallback', 'percentile': 100, 'reliable': True}
            return original(name, args)
        with mock.patch.object(sidecar, 'call', side_effect=fallback), mock.patch.object(prs, '_MCP', return_value=sidecar):
            result = self.run_calculation()
        self.assertTrue(result['ok'], result)
        row = json.loads(self.path.read_text(encoding='utf-8'))['traits'][0]
        self.assertFalse(row['reliable'])
        self.assertIsNone(row['percentile'])
        self.assertTrue(scoring_verified(row))

    def test_calibration_refusal_keeps_allele_evidence_and_the_historical_rank(self):
        sidecar = Sidecar()
        original = sidecar.call
        def call(name, args):
            if name == 'percentile':
                raise prs.PrsToolError('No reference available for this model')
            return original(name, args)
        with mock.patch.object(sidecar, 'call', side_effect=call), mock.patch.object(prs, '_MCP', return_value=sidecar):
            result = self.run_calculation()
        self.assertTrue(result['ok'], result)
        row, = json.loads(self.path.read_text(encoding='utf-8'))['traits']
        self.assertTrue(scoring_verified(row))
        self.assertIsNone(row['percentile'])
        self.assertEqual(100, row['historical_percentile']['percentile'])
        self.assertEqual('No reference available for this model', row['calibration_error'])

    def test_reviewed_alternative_restores_rank_and_preserves_previous_scale(self):
        with gzip.open(self.model, 'wt', encoding='utf-8') as stream:
            stream.write('#HmPOS_build=GRCh38\n#genome_build=GRCh37\n'
                         'hm_chr\thm_pos\teffect_allele\tother_allele\teffect_weight\n'
                         '1\t2\tT\tA\t0.4\n')
        alternative = self.model.with_name('PGS000002_hmPOS_GRCh38.txt.gz')
        with gzip.open(alternative, 'wt', encoding='utf-8') as stream:
            stream.write('#HmPOS_build=GRCh38\n#genome_build=GRCh37\n#trait_efo=EFO_0000001\n'
                         'hm_chr\thm_pos\teffect_allele\tother_allele\teffect_weight\n'
                         '1\t1\tG\tA\t0.2\n')
        pins = {'synthetic': {'pgs_id': 'PGS000001', 'alternatives': [
            {'pgs_id': 'PGS000002', 'trait_id': 'EFO_0000001', 'populations': ['EUR']},
            {'pgs_id': 'PGS000003', 'trait_id': 'EFO_0000001', 'populations': ['EUR']}]}}
        with mock.patch.object(prs, '_pinned_models', return_value=pins):
            self.assertEqual(2, prs_recompute.preflight()['reviewed_alternatives'])
            for run in range(3):
                if run == 2:
                    legacy_save = json.loads(self.path.read_text(encoding='utf-8'))
                    legacy_row, = legacy_save['traits']
                    del legacy_row['model_changed_from']
                    self.path.write_text(json.dumps(legacy_save), encoding='utf-8')
                    core.reset_cache()
                result = self.run_calculation()
                self.assertTrue(result['ok'], result)
                saved = json.loads(self.path.read_text(encoding='utf-8'))
                row, = saved['traits']
                self.assertEqual('PGS000002', row['pgs_id'])
                self.assertEqual('PGS000001', row['primary_model']['pgs_id'])
                self.assertEqual(100, row['historical_percentile']['percentile'])
                self.assertEqual('PGS000001', row['model_changed_from'])
                self.assertEqual(['model_unavailable'], row['alternative_attempts']['PGS000003'])
                self.assertFalse(prs_recompute.recalculation_status(saved)['required'])
            from scholion.engine.genomics import prs_findings
            finding = prs_findings()['categories'][0]['traits'][0]
            self.assertIn('PGS000002', finding['model_selection_note'])
            self.assertIn('PGS000001', finding['history_note'])
            self.assertTrue(finding['reliable'])
            with gzip.open(alternative, 'rt', encoding='utf-8') as stream:
                wrong = stream.read().replace('EFO_0000001', 'EFO_0000002')
            with gzip.open(alternative, 'wt', encoding='utf-8') as stream:
                stream.write(wrong)
            result = self.run_calculation()
        self.assertTrue(result['ok'], result)
        row, = json.loads(self.path.read_text(encoding='utf-8'))['traits']
        self.assertEqual('PGS000001', row['pgs_id'])
        self.assertIsNone(row['percentile'])
        self.assertEqual(['trait_mismatch'], row['alternative_attempts']['PGS000002'])
        self.assertEqual('PGS000002', row['historical_percentile']['pgs_id'])

    def test_missing_vcf_calls_are_not_imputed_and_vcf_only_is_usable_input(self):
        text = self.vcf.read_text(encoding='utf-8')
        self.vcf.write_text(text[:text.rfind('1\t2\t')], encoding='utf-8')
        result = self.run_calculation()
        self.assertTrue(result['ok'], result)
        self.assertEqual('vcf_only', result['preparation'])
        row = json.loads(self.path.read_text(encoding='utf-8'))['traits'][0]
        self.assertEqual(0.5, row['match_rate'])
        self.assertFalse(row['reliable'])
        self.assertEqual(0, row['scoring_validation']['absent_positions_imputed'])

    def test_failure_and_cancellation_preserve_original_bytes(self):
        with mock.patch.object(prs, 'report', side_effect=RuntimeError('synthetic scorer failed')):
            result = self.run_calculation()
        self.assertEqual('failed', result['status'])
        self.assertEqual(self.original, self.path.read_bytes())
        result = self.run_calculation(stop=lambda: True)
        self.assertEqual('stopped', result['status'])
        self.assertEqual(self.original, self.path.read_bytes())

    def test_failed_or_empty_nested_results_never_replace_the_profile(self):
        for bad in [{'ok': False, 'traits': []}, {'ok': True, 'traits': []},
                    {'ok': True, 'traits': [{'term': 'synthetic', 'status': 'error'}]}]:
            with mock.patch.object(prs, 'report', return_value=bad):
                self.assertEqual('failed', self.run_calculation()['status'])
            self.assertEqual(self.original, self.path.read_bytes())

    def test_moved_report_without_input_is_readable_and_plan_names_the_gap(self):
        self.vcf.unlink()
        plan = prs_recompute.preflight()
        self.assertEqual(('needs_input', 'no_input'), (plan['status'], plan['reason']))
        self.assertEqual(self.original, self.path.read_bytes())
        self.assertIn('VCF', plan['message'])

    def test_wrong_assembly_and_sample_are_refused_before_scoring(self):
        text = self.vcf.read_text(encoding='utf-8')
        self.vcf.write_text(text.replace('##reference=GRCh38\n', ''), encoding='utf-8')
        self.assertEqual('build_unknown', prs_recompute.preflight()['reason'])
        self.vcf.write_text(text, encoding='utf-8')
        from scholion import genome
        genome.assembly_evidence.cache_clear()
        with mock.patch.object(core, 'ancestry_check', return_value={'samples': ['OTHER']}):
            self.assertEqual('sample_mismatch', prs_recompute.preflight()['reason'])
        self.assertEqual(self.original, self.path.read_bytes())

    def test_automatic_input_skips_a_derived_file_for_another_sample(self):
        from scholion import genome
        wrong = self.root / "scoring_sites.recomputed.vcf.gz"
        good = self.root / "scoring_sites.vcf.gz"
        text = self.vcf.read_text(encoding="utf-8")
        for path, data in ((wrong, text.replace("SYNTHETIC", "OTHER")), (good, text)):
            with gzip.open(path, "wt", encoding="utf-8") as stream:
                stream.write(data)
        with mock.patch.object(genome, "sites_directory", return_value=self.root), \
                mock.patch.object(core, "patient_source_env", return_value=None):
            self.assertEqual(good, prs_recompute._input())
        with mock.patch.object(core, "patient_source_env", return_value=str(wrong)), \
                mock.patch.object(genome, "assembly_evidence") as evidence:
            evidence.return_value = {"assembly": "GRCh38"}
            self.assertEqual("sample_mismatch", prs_recompute.preflight()["reason"])
        self.assertEqual(self.original, self.path.read_bytes())

    def test_a_partial_bam_recalculation_preserves_other_scoring_inputs(self):
        from scholion import fastalite, gene_region, genome, population, sites
        directory = self.root / 'derived'
        ref_size = next(size for size, build in sites._CHR1.items() if build == 'GRCh38')
        fasta = mock.Mock(index={'chr1': (ref_size,)})
        alignment = {'assembly': 'GRCh38', 'prefix': 'chr', 'contigs': {'chr1'}}

        def run_with(output):
            def run(commands):
                for command in commands:
                    if command[1] == 'index':
                        Path(command[-1] + '.tbi').write_text('index ' + output, encoding='utf-8')
                    elif command[1] == 'query':
                        Path(command[command.index('-o') + 1]).write_text('10' if output == 'first' else '20', encoding='ascii')
                    elif '-o' in command:
                        Path(command[command.index('-o') + 1]).write_text(output, encoding='utf-8')
                return {'rc': 0}
            return run

        with mock.patch.object(gene_region, 'bam_path', return_value=self.root / 'sample.bam'), \
                mock.patch.object(gene_region, 'reference_path', return_value=self.root / 'ref.fa'), \
                mock.patch.object(fastalite, 'Fasta', return_value=fasta), \
                mock.patch.object(sites, 'refusal', return_value=None), \
                mock.patch.object(sites, 'alignment_build', return_value=alignment), \
                mock.patch.object(genome, 'sites_directory', return_value=directory), \
                mock.patch.object(population, 'samples', return_value=['SYNTHETIC']):
            first, _ = prs_recompute._augment(self.vcf, {('1', 10)}, 'GRCh38', None, None, run=run_with('first'))
            stamp = prs_recompute._stamp(first)
            second, _ = prs_recompute._augment(self.vcf, {('1', 20)}, 'GRCh38', None, None, run=run_with('second'))
            duplicate, _ = prs_recompute._augment(self.vcf, {('1', 10)}, 'GRCh38', None, None, run=run_with('first'))
        self.assertNotEqual(first, second)
        self.assertEqual(stamp, prs_recompute._stamp(first))
        self.assertEqual('first', first.read_text(encoding='utf-8'))
        self.assertEqual('index first', first.with_suffix('.gz.tbi').read_text(encoding='utf-8'))
        self.assertEqual(first, duplicate)

    def test_unknown_population_is_not_an_implicit_eur_default(self):
        with mock.patch.object(prs, 'resolve_superpopulation', return_value={'value': 'EUR', 'source': 'default'}):
            self.assertEqual('population_unknown', prs_recompute.preflight()['reason'])

    def test_the_new_runner_is_executable_and_records_failed_and_stopped_states(self):
        plan = recompute.plan(prs_only=True, force_prs=True)
        self.assertEqual(1, plan['ready'])
        self.assertEqual('scholion prs --recalculate --yes', plan['steps'][0]['command'])
        with mock.patch.object(prs_recompute, 'calculate', return_value={'ok': False, 'status': 'stopped'}):
            result = recompute.run(confirm=True, prs_only=True, force_prs=True)
        self.assertEqual('stopped', result['job']['status'])
        self.assertEqual(self.original, self.path.read_bytes())

    def test_status_is_a_successful_read_even_when_a_job_is_running(self):
        with mock.patch.object(recompute, 'status', return_value={'status': 'running', 'started': '2026-01-01'}), \
             mock.patch('sys.stdout', new_callable=io.StringIO):
            self.assertEqual(0, cli.main(['recompute', '--status', '--json']))

    def test_per_call_host_uses_a_separate_pgs_worker(self):
        from scholion import prs_worker
        with mock.patch.dict(os.environ, {'SCHOLION_MANAGED_BY': 'Synthetic per-call host'}), \
             mock.patch.object(prs_worker, 'start', return_value={'started': True, 'steps': 1}) as start:
            self.assertTrue(recompute.start_in_background()['started'])
        start.assert_called_once()

    def test_cli_calls_the_packaged_operation_and_reports_nonzero_failure(self):
        with mock.patch.object(prs_recompute, 'calculate', return_value={'ok': False, 'status': 'failed'}), \
             mock.patch('sys.stdout', new_callable=io.StringIO) as out:
            status = cli.main(['prs', '--recalculate', '--yes', '--json'])
        self.assertEqual(1, status)
        self.assertEqual('failed', json.loads(out.getvalue())['job']['status'])

    def test_mcp_plan_has_same_executable_runner_as_cli_and_web(self):
        from scholion import ouroboros_tools as ot
        ot.unpin_session()
        self.addCleanup(ot.unpin_session)
        tools = {t.name: t for t in ot.get_tools()}
        text = tools['sch_recompute'].handler(ot.ToolContext())
        self.assertIn('scholion prs --recalculate --yes', text)
        self.assertNotIn('src/ingest', text)

    def test_changed_input_and_population_request_work_but_version_alone_does_not(self):
        self.assertTrue(self.run_calculation()['ok'])
        stored = json.loads(self.path.read_text(encoding='utf-8'))
        self.assertFalse(prs_recompute.recalculation_status(stored)['required'])
        stored['_meta']['engine'] = '0.0.0'
        self.assertFalse(prs_recompute.recalculation_status(stored)['required'])
        with mock.patch.object(prs, 'resolve_superpopulation', return_value={'value': 'AFR', 'source': 'stated'}):
            self.assertEqual('population_changed', prs_recompute.recalculation_status(stored)['reason'])
        self.vcf.write_text(self.vcf.read_text(encoding='utf-8') + '\n', encoding='utf-8')
        self.assertEqual('input_changed', prs_recompute.recalculation_status(stored)['reason'])

    def test_catalogue_addition_requests_calculation_without_withdrawing_old_result(self):
        self.assertTrue(self.run_calculation()['ok'])
        stored = json.loads(self.path.read_text(encoding='utf-8'))
        old = stored['traits'][0]
        with mock.patch.object(prs, '_load_traits', return_value=[
            {'term': 'synthetic'}, {'term': 'new trait'}, {'term': 'unpinned'}
        ]), mock.patch.object(prs, '_pinned_models', return_value={
            'synthetic': {'pgs_id': 'PGS000001'}, 'new trait': {'pgs_id': 'PGS000002'},
        }):
            status = prs_recompute.recalculation_status(stored)
        self.assertTrue(status['required'])
        self.assertEqual('new_traits', status['reason'])
        self.assertEqual(['new trait'], status['affected_terms'])
        self.assertEqual([], status['stale_terms'])
        self.assertTrue(old['reliable'])

    def test_unpinned_diagnostics_do_not_request_an_unfinishable_repeat_job(self):
        with mock.patch.object(prs, '_pinned_models', return_value={}):
            self.assertFalse(prs_recompute.recalculation_status(self.old)['required'])

    def test_model_file_change_requires_recalculation(self):
        self.assertTrue(self.run_calculation()['ok'])
        stored = json.loads(self.path.read_text(encoding='utf-8'))
        stamp = self.model.stat()
        os.utime(self.model, ns=(stamp.st_atime_ns, stamp.st_mtime_ns + 2_000_000_000))
        self.assertFalse(prs_recompute.recalculation_status(stored)['required'])
        with gzip.open(self.model, 'at', encoding='utf-8') as stream:
            stream.write('1\t1\tG\tA\t0.1\n')
        self.assertEqual('model_changed', prs_recompute.recalculation_status(stored)['reason'])

    def test_mcp_stop_calls_the_same_operation(self):
        from scholion import ouroboros_tools as ot
        ot.unpin_session()
        self.addCleanup(ot.unpin_session)
        tool = {t.name: t for t in ot.get_tools()}['sch_recompute']
        with mock.patch.object(recompute, 'stop', return_value={'ok': True, 'status': 'no_job'}) as stop:
            tool.handler(ot.ToolContext(), stop=True)
        stop.assert_called_once()

    def test_waiting_scorer_can_be_cancelled_and_timed_out(self):
        import queue
        client = MCPClient.__new__(MCPClient)
        client._lines = queue.Queue()
        client.timeout = 1
        client.cancelled = lambda: True
        with self.assertRaises(prs.PrsCancelled):
            client._read_id(1)
        client.cancelled = None
        client.timeout = 0.001
        with self.assertRaises(prs.PrsUnavailable):
            client._read_id(1)

    def test_model_identity_and_old_schema_are_checked_before_storage(self):
        with mock.patch.object(prs, '_pinned_models', return_value={'synthetic': {'pgs_id': 'PGS999999'}}):
            result = self.run_calculation()
        self.assertFalse(result['ok'])
        self.assertEqual(self.original, self.path.read_bytes())
        with self.assertRaises(ValueError):
            pgs_results.merge({'ok': True, 'traits': [{}]}, self.old, {})
        self.assertEqual(self.original, self.path.read_bytes())


if __name__ == '__main__':
    unittest.main()
