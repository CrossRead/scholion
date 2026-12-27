"""Switch the active patient in one process with deliberately conflicting sources."""
import json
import os
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import support
from test_a_file_without_an_index_is_still_a_file import bgzf
from scholion import container, core, engine, genome, ingest_labs, reconcile, sites, store


class PatientPanelSources(unittest.TestCase):
    def test_selected_path_expands_only_the_current_account(self):
        with patch.object(Path, 'home', return_value=self.root / 'home'):
            self.assertEqual(self.root / 'home' / 'genome', core.user_selected_path('~/genome'))
            self.assertEqual(self.root / 'external', core.user_selected_path(str(self.root / 'external')))
            self.assertEqual(Path('relative/input.vcf.gz'), core.user_selected_path('relative/input.vcf.gz'))
            for invalid in ('~someone/genome', '', 'folder\x00/file'):
                with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                    core.user_selected_path(invalid)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.a, self.b, self.empty = ids = ['p-' + c * 6 for c in 'abc']
        self.addCleanup(support.workstation(self.root, {cid: {} for cid in ids}))
        self.addCleanup(support.pin_cache(self.root / "test-cache"))
        self.files = {}
        for cid, gt, value in [(self.a, '0/1', 75), (self.b, '1/1', 150)]:
            container.use(cid)
            folder = self.root / ('external-' + cid)
            folder.mkdir()
            path = folder / 'calls.vcf.gz'
            path.write_bytes(bgzf(('##fileformat=VCFv4.2\n##reference=GRCh38\n'
                        '##contig=<ID=2,length=242193529>\n'
                        '#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\t' + cid + '\n'
                        '2\t210678331\trs715\tT\tC\t99\tPASS\t.\tGT:DP\t' + gt + ':45\n').encode()))
            self.files[cid] = path
            self.assertTrue(store.set_genome_vcf(str(path), prepare_population=False)['ok'])
            self.assertTrue(store.set_source_folder('labs', str(folder))['ok'])
            (folder / 'labs.json').write_text(json.dumps({'markers': {'aa_leucine': {'name': 'Leucine',
                'unit': 'µmol/L', 'series': [{'date': '2025-01-01', 'value': value}]}}}), encoding='utf-8')

    def test_each_lab_result_follows_its_patient(self):
        numeric = set(core.lab_markers()['markers']) | set(core.lab_test_meta()['tests'])
        observations = core._read_knowledge('lab_observations.json')['markers']
        expected = {}
        for idx, cid in enumerate((self.a, self.b)):
            values = {key: (idx + 1) * 1000 + n for n, key in enumerate(sorted(numeric))}
            codes = {key: ('detected', 'not_detected')[idx] for key in observations}
            expected[cid] = (values, codes)
            data = {
                'markers': {key: {'name': key, 'unit': 'synthetic', 'series': [
                    {'date': '2025-01-01', 'value': value}]} for key, value in values.items()},
                'observations': {key: {'series': [
                    {'date': '2025-01-01', 'kind': 'qualitative', 'code': code}]}
                    for key, code in codes.items()},
            }
            (self.files[cid].parent / 'labs.json').write_text(json.dumps(data), encoding='utf-8')
        expected[self.empty] = ({}, {})
        with patch.dict(os.environ, SCHOLION_LABS_DIR=str(self.files[self.a].parent)):
            for cid in (self.a, self.b, self.empty, self.a):
                container.use(cid)
                with self.subTest(patient=cid), container.pinned(), core.reading_session():
                    labs = engine.analyze_labs()
                    values, codes = expected[cid]
                    self.assertEqual(values, {row['key']: row['value'] for row in labs['markers']})
                    self.assertEqual(codes, {row['key']: row['code'] for row in labs['observations']})

    def test_shared_folder_cannot_supply_another_patients_sidecars(self):
        from scholion import prs_recompute

        common = self.root / 'shared-inputs'
        common.mkdir()
        connected = {}
        for cid, original in self.files.items():
            container.use(cid)
            path = common / (cid + '.vcf.gz')
            path.write_bytes(original.read_bytes())
            connected[cid] = path
            self.assertTrue(store.set_genome_vcf(str(path), prepare_population=False)['ok'])
        old = common / 'scoring_sites.vcf.gz'
        old.write_bytes(connected[self.a].read_bytes())
        Path(str(old) + '.tbi').touch()
        for cid in (self.a, self.b):
            container.use(cid)
            self.assertNotIn(str(old), genome._sites_vcfs())
            self.assertEqual(connected[cid], prs_recompute._input())
            directory = genome.sites_directory(connected[cid])
            self.assertTrue(directory.is_relative_to(core.repo_dir()))
            directory.mkdir(parents=True, exist_ok=True)
            generated = directory / old.name
            generated.write_bytes(old.read_bytes())
            Path(str(generated) + '.tbi').touch()
            self.assertEqual(cid == self.a, str(generated) in genome._sites_vcfs())
            self.assertEqual(generated if cid == self.a else connected[cid], prs_recompute._input())
            self.assertEqual(directory, sites.out_path(str(connected[cid])).parent)

    def test_saved_bam_reading_follows_its_patient_and_source(self):
        rsid = 'rs72552780'
        for cid, vcf in self.files.items():
            container.use(cid)
            bam = vcf.with_suffix('.bam')
            bam.write_bytes(cid.encode())
            self.assertTrue(store.set_genome_bam(str(bam), prepare_population=False)['ok'])
        container.use(self.a)
        loc = genome.resolve_rsid(rsid, allow_network=False)
        assembly = 'GRCh38'
        alleles = genome.locus_alleles(loc, assembly)
        pos = genome.locus_position(loc, assembly)
        ref = alleles['ref']
        result = {'source': 'bam', 'confidence': 'confirmed_ref', 'raw_genotype': '0/0',
                  'assembly': assembly, 'depth': 31, 'genotype_quality': 50, 'genotype': ref * 2,
                  'read_pos': pos, 'source_identity': sites._reference_binding()['bam'],
                  'variant_identity': {'assembly': assembly, 'chrom': alleles['chrom'], 'pos': pos,
                                       'ref': ref, 'alt': ','.join(alleles.get('reading_alternatives')
                                                                    or [alleles['alt']])}}
        with patch.dict(os.environ, SCHOLION_GENOME_ENGINE='linear'), patch.object(
                sites, 'verify_position', return_value=result):
            self.assertTrue(sites.save_verified_references([rsid])['ok'])
        stored = (core.profile_dir() / sites.CONFIRMED_REFERENCES).read_bytes()
        for cid in (self.b, self.empty, self.a):
            container.use(cid)
            with self.subTest(patient=cid):
                if cid == self.b:
                    (core.profile_dir() / sites.CONFIRMED_REFERENCES).write_bytes(stored)
                saved = sites.saved_reference(loc)
                self.assertEqual(ref * 2 if cid == self.a else None, (saved or {}).get('genotype'))
        self.files[self.a].with_suffix('.bam').write_bytes(b'changed synthetic alignment')
        self.assertIsNone(sites.saved_reference(loc))

    def test_registry_ignores_files_beside_patient_folders(self):
        root = Path(container.workstation()['root'])
        root.mkdir(parents=True, exist_ok=True)
        (root / 'readme.txt').write_text('Synthetic fixture', encoding='utf-8')
        self.assertIn(self.empty, container.registry())

    def test_switch_with_an_inherited_genome_and_labs_directory(self):
        first = self.files[self.a]
        with patch.dict(os.environ, SCHOLION_GENOME_VCF=str(first), SCHOLION_GENOME_DIR=str(first.parent),
                        SCHOLION_LABS_DIR=str(first.parent), SCHOLION_GENOME_ENGINE='linear'):
            for cid, genotype, value in [(self.a, 'TC', 75), (self.b, 'CC', 150),
                                         (self.empty, None, None), (self.a, 'TC', 75)]:
                container.use(cid)
                with self.subTest(cid=cid), container.pinned(), core.reading_session():
                    self.assertEqual(self.files.get(cid), genome.vcf_path())
                    self.assertIsNone(reconcile._default_lab_dir())
                    card = engine.system('amino_acids', 'clinician')
                    pos = next(x for x in card['genetics']['positions'] if x['rsid'] == 'rs715')
                    self.assertEqual(genotype, (pos.get('genotype') or {}).get('genotype'))
                    markers = {m['key']: m['value'] for m in card['labs']['panel']['markers']}
                    self.assertEqual(value, markers.get('aa_leucine'))

    def test_worker_pinned_by_profile_alone_uses_its_own_root(self):
        container.use(self.empty)
        home = core.repo_dir()
        container.use(self.a)
        with patch.dict(os.environ, SCHOLION_PROFILE_DIR=str(home / 'profile'),
                        SCHOLION_GENOME_VCF=str(self.files[self.a])):
            self.assertEqual(home, core.repo_dir())
            self.assertEqual(str(home), container.identity()['repo'])
            with container.pinned():
                self.assertEqual(home, core.repo_dir())
                self.assertIsNone(genome.vcf_path())
                self.assertEqual({}, core.labs()['markers'])

    def test_command_file_does_not_follow_a_switch(self):
        container.use(self.a)
        with core.command_genome_input(str(self.files[self.a]), None):
            self.assertEqual(self.files[self.a], genome.vcf_path())
            container.use(self.empty)
            self.assertIsNone(genome.vcf_path())
            container.use(self.b)
            self.assertEqual(self.files[self.b], genome.vcf_path())

    def test_another_request_does_not_inherit_the_command_patient(self):
        container.use(self.b)
        container.for_one_command(self.a)
        try:
            self.assertEqual(self.files[self.a], genome.vcf_path())
            with ThreadPoolExecutor(max_workers=1) as pool:
                self.assertEqual(self.files[self.b], pool.submit(genome.vcf_path).result())
        finally:
            container.for_one_command(None)

    def test_moving_labs_cannot_copy_a_foreign_link(self):
        container.use(self.empty)
        source = core.profile_dir() / 'labs.json'
        try:
            source.symlink_to(self.files[self.a].parent / 'labs.json')
        except OSError as exc:
            self.skipTest(str(exc))
        target = self.root / 'fresh-labs'
        target.mkdir()
        self.assertFalse(core.labs()['markers'])
        self.assertEqual('source_claimed_by_another_patient', store.set_source_folder('labs', str(target))['reason'])
        self.assertFalse((target / 'labs.json').exists())

    def test_duplicate_sources_refused_and_legacy_bindings_cannot_supply_data(self):
        container.use(self.empty)
        first = self.files[self.a]
        for result in (store.set_genome_vcf(str(first), prepare_population=False),
                       store.set_source_folder('labs', str(first.parent)),
                       ingest_labs.ingest(str(first.parent))):
            self.assertEqual('source_claimed_by_another_patient', result.get('reason'))
        cfg = core.profile_dir() / 'sources.json'
        self.assertFalse(cfg.exists())
        cfg.write_text(json.dumps({'genome_vcf': str(first), 'folders': {'labs': str(first.parent)}}), encoding='utf-8')
        self.assertIsNone(genome.vcf_path())
        self.assertEqual({}, core.labs()['markers'])
        self.assertTrue(core.conflicting_source('labs'))
        self.assertTrue(core.conflicting_source('genome_vcf'))
        # Neither external binding proves ownership in an old, ambiguous pair.
        container.use(self.a)
        self.assertIsNone(genome.vcf_path())
        self.assertEqual({}, core.labs()['markers'])
        container.use(self.empty)
        self.assertTrue(store.set_genome_vcf('', prepare_population=False)['ok'])
        replacement = self.root / 'replacement'
        replacement.mkdir()
        self.assertTrue(store.set_source_folder('labs', str(replacement))['ok'])
        container.use(self.a)
        self.assertEqual(first, genome.vcf_path())
        self.assertEqual(75, core.labs()['markers']['aa_leucine']['series'][0]['value'])

    def test_genome_link_to_another_patient_is_refused(self):
        container.use(self.empty)
        folder = self.root / 'empty-patient-input'
        folder.mkdir()
        link = folder / 'calls.vcf.gz'
        try:
            link.symlink_to(self.files[self.a])
        except OSError as error:
            self.skipTest(str(error))
        result = store.set_genome_vcf(str(link), prepare_population=False)
        self.assertFalse(result['ok'])
        self.assertEqual('source_claimed_by_another_patient', result.get('reason'))
        self.assertIsNone(genome.vcf_path())
        self.assertFalse((core.profile_dir() / 'sources.json').exists())
        container.use(self.a)
        self.assertEqual(self.files[self.a], genome.vcf_path())
        self.assertEqual(75, core.labs()['markers']['aa_leucine']['series'][0]['value'])

    def test_reference_can_be_shared_but_not_taken_from_another_patient(self):
        from scholion import gene_region

        container.use(self.a)
        private = core.profile_dir().parent / 'reference.fa'
        private.write_text('>1\nA\n', encoding='utf-8')
        Path(str(private) + '.fai').write_text('1\t1\t3\t1\t2\n', encoding='utf-8')
        shared = self.root / 'reference.fa'
        shared.write_text('>1\nA\n', encoding='utf-8')
        index = Path(str(shared) + '.fai')
        index.write_text('1\t1\t3\t1\t2\n', encoding='utf-8')
        for cid in (self.a, self.b):
            container.use(cid)
            self.assertTrue(store.set_genome_reference(str(shared), prepare_population=False)['ok'])
            with patch.dict(os.environ, {'SCHOLION_GENOME_REFERENCE': ''}):
                self.assertEqual(gene_region.reference_path(), shared)
        container.use(self.b)
        result = store.set_genome_reference(str(private), prepare_population=False)
        self.assertEqual(result['reason'], 'source_claimed_by_another_patient')
        with patch.dict(os.environ, {'SCHOLION_GENOME_REFERENCE': str(private)}):
            self.assertIsNone(gene_region.reference_path())
        config = core.profile_dir() / 'sources.json'
        old_config = json.loads(config.read_bytes())
        config.write_text(json.dumps({**old_config, 'genome_reference': str(private)}), encoding='utf-8')
        core.reset_cache()
        with patch.dict(os.environ, {'SCHOLION_GENOME_REFERENCE': ''}):
            self.assertTrue(core.conflicting_source('genome_reference'))
            self.assertIsNone(gene_region.reference_path())
        config.write_text(json.dumps(old_config), encoding='utf-8')
        core.reset_cache()
        index.unlink()
        try:
            index.symlink_to(Path(str(private) + '.fai'))
        except OSError as error:
            self.skipTest(str(error))
        result = store.set_genome_reference(str(shared), prepare_population=False)
        self.assertEqual(result['reason'], 'source_claimed_by_another_patient')
        with patch.dict(os.environ, {'SCHOLION_GENOME_REFERENCE': ''}):
            self.assertIsNone(gene_region.reference_path())
