"""The finite longevity set has reference context without manufactured benefits."""
from __future__ import annotations

import unittest
from unittest.mock import patch

import support  # noqa: F401
from scholion import core, i18n
from scholion.engine import genomics
from scholion.panel_reference import genome_context, longevity_interpretation

EXPECTED={'rs429358','rs7412','rs2802292','rs12206094','rs2253310','rs4946935','rs2764264','rs13217795','rs2075650'}


class TestNinePositions(unittest.TestCase):
    def test_source_passports_and_no_additive_score(self):
        book=core._read_knowledge_raw('longevity_directions.json')
        self.assertEqual(set(book['_meta']['reviewed_positions_228']),EXPECTED)
        for rs in EXPECTED:
            row=book['directions'][rs]
            self.assertIn(row['level'],'ABCDE');self.assertTrue(row['source'])
            self.assertTrue(row['source_passport']['sources']);self.assertTrue(row['source_passport']['license'])
            self.assertTrue(row['population_caveat']['ru']);self.assertTrue(row['mechanism']['en'])
        self.assertNotIn('29255262',book['directions']['rs12206094']['pmids'])
        self.assertIn('29234056',book['directions']['rs12206094']['pmids'])
        self.assertFalse(book['directions']['rs2075650']['personal_effect_permitted'])

    def test_reference_is_available_before_a_legacy_report_exists(self):
        with patch.object(core,'longevity_data',return_value={}), \
             patch.object(core,'genotype_status',return_value={}), \
             patch.object(genomics,'apoe',return_value={'status':'no_genome'}):
            result=genomics.longevity_findings()
        self.assertTrue(result['available'])
        reviewed = core._read_knowledge_raw('longevity_directions.json')['_meta'].get('source_review_positions', [])
        triglyceride_positions = ['rs268', 'rs116843064']
        self.assertEqual(result['health_context']['triglyceride_positions'], triglyceride_positions)
        self.assertEqual({r['rsid'] for r in result['known']}, EXPECTED | set(reviewed) | set(triglyceride_positions))
        self.assertTrue(all(not r.get('read') and r.get('genotype') is None for r in result['known']))
        self.assertNotIn('score',result)
        pointers=[r['rsid'] for r in result['known'] if r.get('joint_interpretation_pointer')=='apoe']
        self.assertEqual(set(pointers),{'rs429358','rs7412'})

    def test_lpl_study_allele_does_not_create_a_longevity_verdict(self):
        spec = core._read_knowledge('longevity_directions.json')['directions']['rs268']
        locus = core.loci()['loci']['rs268']
        self.assertEqual((locus['pos'], locus['pos_grch37'], locus['ref'], locus['alt']),
                         (19956018, 19813529, 'A', 'G'))
        for assembly in ('GRCh37', 'GRCh38', None):
            for genotype, state in [('AA', 'absent'), ('AG', 'het'), ('GG', 'hom'), ('AT', None)]:
                identity = {'assembly': assembly, 'pos': locus['pos_grch37'] if assembly == 'GRCh37' else locus['pos'],
                            'chrom': '8', 'ref': 'A', 'alt': 'G'}
                reading = {'confidence': 'called', 'genotype': genotype, 'depth': 30,
                           'assembly': assembly, 'variant_identity': identity}
                with self.subTest(assembly=assembly, genotype=genotype), \
                     patch.object(core, 'genotype_status', return_value=reading):
                    result = longevity_interpretation({'gene': 'LPL', 'rsid': 'rs268'}, spec)
                    expected = spec['text'][state] if assembly and state else spec['label']
                    self.assertEqual(result['interpretation']['summary'], expected)
                    self.assertIsNone(result['verdict_token'])

    def test_angptl4_reference_and_alternate_reads_keep_the_lipid_endpoint(self):
        spec = core._read_knowledge('longevity_directions.json')['directions']['rs116843064']
        reference = genome_context('ANGPTL4', 'rs116843064')['reference_context']
        self.assertEqual(reference['gene_source'], 'https://www.ncbi.nlm.nih.gov/gene/51129')
        self.assertIn('LPL', reference['gene_function'])
        for assembly, pos in [('GRCh37', 8429323), ('GRCh38', 8364439)]:
            for genotype, state in [('GG', 'absent'), ('GA', 'het'), ('AA', 'hom')]:
                reading = {'confidence': 'called', 'genotype': genotype, 'depth': 20, 'assembly': assembly,
                           'variant_identity': {'assembly': assembly, 'pos': pos, 'chrom': '19', 'ref': 'G', 'alt': 'A'}}
                with self.subTest(assembly=assembly, genotype=genotype), \
                     patch.object(core, 'genotype_status', return_value=reading):
                    result = longevity_interpretation({'gene': 'ANGPTL4', 'rsid': 'rs116843064'}, spec)
                    self.assertEqual(result['interpretation']['summary'], spec['text'][state])
                    self.assertIsNone(result['verdict_token'])

    def test_positive_reading_does_not_imply_an_effect_or_independent_benefit(self):
        spec=core._read_knowledge('longevity_directions.json')['directions']['rs2075650']
        observed={'confidence':'called','genotype':'AG','depth':30,'assembly':'GRCh38','interpretation_applicable':False}
        with patch.object(core,'genotype_status',return_value=observed):
            result=longevity_interpretation({'gene':'TOMM40','rsid':'rs2075650','genotype':'AA','verdict_token':'plus'},spec)
        self.assertEqual(result['genotype'],'AG');self.assertTrue(result['read'])
        self.assertFalse(result['interpretation']['personalized'])
        self.assertIsNone(result['verdict_token']);self.assertIsNone(result['carries_named_allele'])
        self.assertEqual(result['ld_group'],'APOE_region')
        self.assertEqual(result['stored_genotype'],'AA')

    def test_low_quality_never_gets_a_genotype_specific_longevity_sentence(self):
        spec=core._read_knowledge('longevity_directions.json')['directions']['rs2802292']
        for flag in ({'low_depth':True},{'filtered':True},{'imputed':True},{'depth_unverified':True},{'conflict':True}):
            with patch.object(core,'genotype_status',return_value={'confidence':'called','genotype':'GG','depth':30,**flag}):
                r=longevity_interpretation({'gene':'FOXO3','rsid':'rs2802292'},spec)
            self.assertFalse(r['interpretation']['personalized'],flag)
            self.assertEqual(r['genotype'],'GG')

    def test_both_languages_keep_source_retraction_and_phase_limits(self):
        previous=i18n.lang();self.addCleanup(i18n.set_lang,previous)
        for language in ('en','ru'):
            i18n.set_lang(language)
            spec=core._read_knowledge('longevity_directions.json')['directions']['rs12206094']
            with patch.object(core,'genotype_status',return_value={}):
                row=longevity_interpretation({'gene':'FOXO3','rsid':'rs12206094'},spec)
            self.assertIn('29234056',row['interpretation']['source'])
            self.assertIsNone(row['genotype'])
