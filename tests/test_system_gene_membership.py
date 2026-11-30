"""Reviewed system memberships remain references, including with no personal call."""
import unittest
from unittest.mock import patch

import support  # noqa: F401
from scholion import core, system_gene_membership as memberships
from scholion.engine import system_panels
from scholion.format_system import _system_gene_row
from scholion.i18n import lang, set_lang


class SystemGeneMembership(unittest.TestCase):
    def test_catalogue_links_resolve_to_the_exact_gene_and_system(self):
        domains = {entry['key'] for entry in system_panels.domains()}
        annotations = core._read_knowledge('thematic_variant_annotations.json')['variants']
        index = system_panels.genes_index()
        for gene, spec in memberships.catalogue()['genes'].items():
            with self.subTest(gene=gene):
                self.assertTrue(spec['sources'] and spec['reason'])
                self.assertTrue(set(spec['systems']) <= domains)
                self.assertTrue(set(spec['systems']) <= set(index[gene]))
                for rsid, systems in spec['positions'].items():
                    self.assertEqual(annotations[rsid]['gene'], gene)
                    self.assertTrue(set(systems) <= set(spec['systems']))

    def test_every_membership_survives_without_a_genotype_in_both_languages(self):
        original = lang()
        self.addCleanup(set_lang, original)
        with patch.object(memberships.genome, 'available', return_value={'ready': False}), patch.object(
                core, 'profile_genotypes', return_value={}):
            for language in ('ru', 'en'):
                set_lang(language)
                book = memberships.catalogue()['genes']
                for system in {key for spec in book.values() for key in spec['systems']}:
                    gen = {'rows': [], 'finding_count': 0}
                    memberships.attach(system, gen)
                    expected = {(g, rs) for g, spec in book.items() if system in spec['systems']
                                for rs in ([k for k, systems in spec['positions'].items() if system in systems] or [''])}
                    actual = gen['membership_rows']
                    self.assertEqual(expected, {(r['gene'], r['rsid']) for r in actual})
                    self.assertEqual(len(actual), len(expected))
                    self.assertEqual([], gen['rows'])
                    self.assertEqual(0, gen['finding_count'])
                    for row in actual:
                        self.assertFalse((row.get('reading') or {}).get('read'))
                        self.assertIn(book[row['gene']]['reason'], _system_gene_row(row, 'patient'))

    def test_variant_scope_and_existing_cards(self):
        row = {'gene':'APRT', 'rsid':'rs104894507', 'genotype':{'genotype':'AG'}}
        gen = {'positions':[row]}
        memberships.attach('renal', gen)
        self.assertIn('system_membership', row)
        self.assertEqual('AG', row['genotype']['genotype'])
        self.assertNotIn('APRT', [r['gene'] for r in gen['membership_rows']])
        book = memberships.catalogue()['genes']
        self.assertIn('gonads', book['CYP1B1']['systems'])
        self.assertNotIn('rs28936700', book['CYP1B1']['positions'])

    def test_reassigned_position_falls_back_to_its_gene_reference(self):
        with patch.object(memberships, 'catalogue_records', return_value={'rs104894507': {'gene': 'OTHER'}}):
            genetics = {}
            memberships.attach('renal', genetics)
        rows = [r for r in genetics['membership_rows'] if r['gene'] == 'APRT']
        self.assertEqual([(r['unit'], r['rsid']) for r in rows], [('gene', '')])
        self.assertNotIn('reading', rows[0])
