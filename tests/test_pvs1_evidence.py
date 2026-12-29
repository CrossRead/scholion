"""A measured LoF criterion stays allele-, transcript- and condition-bound."""
import unittest
from unittest import mock

import support  # noqa: F401
from scholion import pvs1, panel_reference


class Pvs1Evidence(unittest.TestCase):
    @staticmethod
    def reading(pos=11110756, ref='C', alt='T', **extra):
        return dict(chrom='19', pos=pos, ref=ref, alt=alt, **extra)

    def test_published_grades_and_refusals(self):
        results = []
        for gene, records in pvs1.core._read_knowledge(pvs1.BOOK)['genes'].items():
            for record in records:
                for assembly, chrom, pos, ref, alt in record['alleles']:
                    row = dict(chrom=chrom, pos=pos, ref=ref, alt=alt)
                    evidence = pvs1.evaluate(gene,row,assembly)
                    self.assertEqual(record['condition_id'],evidence['condition_id'])
                    if 'expert_code' in record:
                        self.assertEqual(record['expert_code'], evidence.get('criterion'))
                    else:
                        self.assertEqual('lof_unconfirmed', evidence['reason'])
                    self.assertTrue(evidence['knowledge']['record_digest'])
                    self.assertTrue(evidence['evidence_source'])
                    self.assertIsInstance(evidence['condition'],str)
                    results.append(evidence.get('criterion'))
        self.assertEqual({None, *pvs1.GRADES.values()}, set(results))

    def test_identity_and_scope_refusals(self):
        self.assertEqual('identity_unconfirmed',pvs1.evaluate('LDLR',self.reading())['reason'])
        self.assertEqual('allele_unreviewed',pvs1.evaluate('LDLR',self.reading(alt='A'),'GRCh38')['reason'])
        self.assertEqual('gene_disease_unreviewed',pvs1.evaluate('OTHER',self.reading(),'GRCh38')['reason'])
        self.assertEqual('transcript_conflict',pvs1.evaluate('LDLR',self.reading(transcript='NM_000527.4'),'GRCh38')['reason'])
        self.assertEqual('condition_unresolved',pvs1.evaluate('LDLR',self.reading(condition_id='MONDO:123'),'GRCh38')['reason'])

    def test_catalogue_position_must_resolve_the_same_allele(self):
        from scholion import genome
        locus = dict(gene='LDLR', chrom='19', pos=11110756, ref='C', alt='T')
        with mock.patch.object(genome, 'locus', return_value=locus):
            answer = pvs1.catalogue_reference('LDLR','rs-test')
            self.assertEqual('PVS1',answer.get('criterion'))
            locus['alt'] = 'A'
            self.assertEqual('allele_unreviewed',pvs1.catalogue_reference('LDLR','rs-test')['reason'])

    def test_classification_and_expert_grade_remain_independent(self):
        row = self.reading(gene='LDLR',clnsig='Uncertain_significance')
        panel_reference.attach_finding_biology([row],'GRCh38')
        self.assertEqual('Uncertain_significance',row['clnsig'])
        self.assertEqual('PVS1',row['pvs1'][0]['criterion'])
        self.assertEqual(row['pvs1'][0]['criterion'],row['gene_contexts'][0]['reference_context']['pvs1']['criterion'])
        self.assertTrue(any('PVS1' in line for line in panel_reference.reference_lines(row['gene_contexts'][0])))

    def test_revised_source_invalidates_incompatible_rule(self):
        base = pvs1.core._read_knowledge(pvs1.BOOK)['genes']['LDLR'][0]
        revised = {**base,'expert_code':'PVS1_Strong'}
        with mock.patch.object(pvs1.core, '_read_knowledge', return_value={'genes':{'LDLR':[revised]}}):
            result = pvs1.evaluate('LDLR',self.reading(),'GRCh38')
        self.assertEqual('expert_rule_conflict',result['reason'])
        self.assertNotIn('criterion',result)
