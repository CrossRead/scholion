"""A reviewed study comparison is distinct from the person's recorded genotype."""
from io import BytesIO
import unittest
from unittest.mock import patch
from xml.etree import ElementTree
from zipfile import ZipFile

import support  # noqa: F401
from scholion import core, genome, gene_review_table, gene_review_xlsx, panel_reference, variant_annotations
from scholion.engine import system_panels
from scholion.format_system import system_report
from scholion.i18n import t


class GeneReviewTable(unittest.TestCase):
    def test_catalogue_coordinates_and_systems_exist_for_every_review_row(self):
        rows = gene_review_table.reference_rows()
        domains = {row['key'] for row in core._read_knowledge('radar_domains.json')['domains']}
        refs = core.loci()
        self.assertTrue(refs['review_loci'].keys().isdisjoint(refs['loci']))
        from scholion import sites
        batch = sites.catalogue()
        for rsid, loc in refs['review_loci'].items():
            self.assertEqual(not bool(loc.get('repeat_call')), rsid in batch['loci'])
            for assembly in ('GRCh37', 'GRCh38'):
                if not loc.get('repeat_call'):
                    self.assertTrue(genome._literal_snp_identity(loc, assembly), (rsid, assembly))
        from scholion.genotype_reference import describe
        for rsid, loc in refs['review_loci'].items():
            guide = describe(rsid, loc['gene'])
            if not loc.get('repeat_call'):
                self.assertTrue(guide.get('frames'), (rsid, 'missing genotype reference'))
                self.assertTrue(all(frame['source'] for frame in guide['frames']), rsid)
        self.assertEqual(len({row['rsid'] for row in rows}), 36)
        for row in rows:
            locus = genome.resolve_rsid(row['rsid'], allow_network=False)
            self.assertEqual(locus['gene'], row['gene'])
            self.assertTrue(locus['pos'] and locus.get('pos_grch37'), row['rsid'])
            self.assertTrue(set(row['systems']) <= domains and row['sources'], row['rsid'])
        chosen, unknown = gene_review_table._selected('BCMO1 rs2736654 notacuratedgene')
        self.assertEqual({row['rsid'] for row in chosen}, {'rs12934922', 'rs7501331', 'rs4746'})
        self.assertEqual(unknown, ['NOTACURATEDGENE'])

    def test_scoped_review_notes_are_shared_and_stale_options_are_withheld(self):
        with patch('scholion.gene_review_table.source_refresh_status', return_value='current'):
            context = panel_reference.genome_context('ABCB4', 'rs72552780')
            model = next(m for m in variant_annotations.reference('ABCB4', 'rs72552780')['models']
                         if m['id'] == 'review-table:rs72552780')
            notes = context['reference_context']['review_notes']
            self.assertEqual(notes, model['review_notes'])
            self.assertEqual(notes['option']['evidence'], 'guideline')
            self.assertIn('low-phospholipid-associated cholelithiasis', notes['option']['text'])
            self.assertIn(notes['measurements'], panel_reference.reference_lines(context))
            self.assertEqual(panel_reference.reference_lines(context).count(notes['option']['text']), 1)
            self.assertNotIn('review_notes', panel_reference.genome_context('ABCB4')['reference_context'])
            self.assertFalse(model['clinical_eligibility_upgrade'])
        with patch('scholion.gene_review_table.source_refresh_status', return_value='due'):
            ref = gene_review_table.reference_row('ABCB4', 'rs72552780')
            self.assertNotIn('option', gene_review_table.review_notes(ref))
            self.assertIn('measurements', gene_review_table.review_notes(ref))

    def test_new_promoter_context_preserves_the_comparison(self):
        row = panel_reference.genome_context('NOS3', 'rs3918226')
        self.assertEqual(row['level'], 'C')
        context = row['reference_context']
        self.assertIn('CT and CC', context['variant_context'])
        self.assertIn('creatinine', context['review_notes']['measurements'])
        self.assertNotIn('option', context['review_notes'])
        evidence = next(item for item in context['scientific_review'] if item['scope'] == 'variant')
        self.assertEqual(evidence['status'], 'reviewed_study_context')
        self.assertIn(context['variant_source'], evidence['sources'])
        model = next(m for m in variant_annotations.reference('NOS3', 'rs3918226')['models']
                     if m['id'] == 'review-table:rs3918226')
        self.assertIn('TT compared with CT and CC', model['comparator'])

    def test_refusal_is_not_a_reference_genotype_and_workbook_keeps_scope(self):
        call = {'result': {'genotype': 'GG', 'confidence': 'assumed_ref', 'assembly': 'GRCh38'}}
        with patch('scholion.genome.lookup', return_value=call):
            data = variant_annotations.reference('REVIEW', query='rs72552780')
        row = data['rows'][0]
        self.assertIsNone(row['reading']['genotype'])
        self.assertIsNone(row['copies'])
        self.assertFalse(row['clinical_eligibility_upgrade'])
        with ZipFile(BytesIO(gene_review_xlsx.workbook(data))) as archive:
            self.assertIsNone(archive.testzip())
            sheet = ElementTree.fromstring(archive.read('xl/worksheets/sheet1.xml'))
        ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
        self.assertEqual(sheet.findtext('.//m:c[@r="A1"]/m:is/m:t', namespaces=ns), t('gene_review.selection'))
        self.assertEqual(sheet.findtext('.//m:c[@r="C3"]/m:is/m:t', namespaces=ns), 'rs72552780')
        self.assertEqual(sheet.findtext('.//m:c[@r="E3"]/m:is/m:t', namespaces=ns), t('gene_review.no_reading'))
        self.assertIn('RCV003485521.1', sheet.findtext('.//m:c[@r="L3"]/m:is/m:t', namespaces=ns))
        self.assertIn('SGC-105031', sheet.findtext('.//m:c[@r="M3"]/m:is/m:t', namespaces=ns))

    def test_literal_sequence_can_supply_copies_without_upgrading_clinical_eligibility(self):
        call = {'result': {'genotype': 'GA', 'confidence': 'called', 'source': 'vcf', 'assembly': 'GRCh38',
                           'depth': 24, 'interpretation_applicable': False,
                           'interpretation_restriction': 'literal_catalogue_only'}}
        with patch('scholion.genome.lookup', return_value=call), patch(
                'scholion.gene_review_table.source_refresh_status', return_value='current'):
            report = gene_review_table.report('rs72552780')
        row = report['rows'][0]
        self.assertEqual(row['copies'], 1)
        self.assertFalse(row['clinical_eligibility_upgrade'])
        cells = gene_review_table.grid(report)['rows'][0]
        self.assertEqual(cells[4], 'G/A')
        self.assertEqual(cells[6], t('gene_review.allele_one', allele='A'))
        row['reading'].update(genotype='GG', alleles=['G', 'G'])
        row['copies'] = 0
        cells = gene_review_table.grid(report)['rows'][0]
        self.assertEqual(cells[4], 'G/G')
        self.assertEqual(cells[6], t('gene_review.allele_absent', allele='A'))

    @patch('scholion.genome.lookup', return_value={})
    def test_every_review_position_is_reachable_from_its_systems(self, _lookup):
        rows = gene_review_table.reference_rows()
        systems = {key for row in rows for key in row['systems']}
        index = system_panels.genes_index()
        curated = core._read_knowledge('system_gene_panels.json')['systems']
        for key in sorted(systems):
            expected = {(row['gene'], row['rsid']) for row in rows if key in row['systems']}
            base = {(row['gene'], row['rsid']) for row in curated.get(key, {}).get('positions', [])}
            references = gene_review_table.system_positions(key, base)
            extra = {(row['gene'], row['rsid']) for row in references}
            self.assertEqual(extra, expected - base, key)
            self.assertTrue(all(key in index[gene] for gene, _ in expected), key)
            self.assertTrue(all(not row['clinical_eligibility_upgrade'] for row in references), key)

    def test_reference_positions_keep_failed_reads_out_of_system_conclusions(self):
        call = {'result': {'genotype': 'GG', 'confidence': 'assumed_ref', 'assembly': 'GRCh38'}}
        with core.reading_session(), patch('scholion.genome.lookup', return_value=call):
            card = system_panels.system('liver')
            with patch.object(gene_review_table, 'system_positions', return_value=[]):
                before = system_panels.system('liver')
        row = next(r for r in card['genetics']['reference_positions'] if r['rsid'] == 'rs72552780')
        self.assertFalse(row['reading']['read'])
        self.assertIsNone(row['reading']['genotype'])
        self.assertNotIn('rs72552780', {r.get('rsid') for r in card['genetics']['rows']})
        for field in ('verdict', 'questions', 'correction_routes'):
            self.assertEqual(card[field], before[field])
        self.assertIn('ABCB4 rs72552780', system_report(card))

    def test_existing_panel_card_gets_one_comparison_for_its_displayed_genotype(self):
        with patch.object(gene_review_table, 'system_positions', return_value=[]), patch(
                'scholion.genome.lookup', return_value={'result': {
                    'genotype': 'TC', 'confidence': 'called', 'assembly': 'GRCh38', 'depth': 35}}), patch(
                'scholion.gene_review_table.source_refresh_status', return_value='current'):
            for genotype, expected in (
                    ('CT', t('gene_review.allele_one', allele='C')),
                    ('TT', t('gene_review.unconfirmed'))):
                row = {'gene': 'PPM1K', 'rsid': 'rs1440581', 'read': True,
                       'genotype': {'genotype': genotype}, 'level': 'B'}
                state = {'positions': [row]}
                gene_review_table.attach_system_positions('amino_acids', state)
                self.assertEqual(state['reference_positions'], [])
                self.assertEqual(row['study_match'], expected)
                self.assertEqual(row['level'], 'B')
                self.assertEqual(row['study_level'], 'C')
